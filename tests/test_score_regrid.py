"""Synthetic tests for mt.score.beat_fix.regrid (stage 8a). No dataset."""

import numpy as np
import pytest

from mt.score.beat_fix import dedupe, regrid

P = 0.32


def make_onsets(pulses, seed=0, p_silent=0.1):
    rng = np.random.default_rng(seed)
    out = []
    for t in pulses:
        if rng.random() < p_silent:
            continue
        out.append({"onset": float(t + rng.uniform(-0.01, 0.01)), "offset": float(t + 0.2), "pitch": 60, "velocity": 64})
    return out


def pulses_two_rates(slow_p=P, n=625):
    """True pulses: 0.32 s everywhere except the middle stretch (between the tracker's two anchors), played at `slow_p`."""
    t = [0.0]
    for i in range(1, n):
        t.append(t[-1] + (slow_p if A_END < i <= C_END + 5 else P))  # the stretch between the anchors
    return np.asarray(t)


A_END, B_END, C_END = 156, 296, 379  # pulse indices: every pulse up to A_END, every 2nd to B_END, every 3rd to C_END, then every pulse


def scenario(slow_p=P):
    """(true pulses, tracker beats, index of the last beat of the first anchor, index of the first beat of the second).
    The two switches have a 2.5-pulse interval: a beat half way between two pulses."""
    t = pulses_two_rates(slow_p)
    beats = [float(x) for x in t[:A_END + 1]] + [float(x) for x in t[A_END + 2:B_END + 1:2]]
    beats.append(float(0.5 * (t[B_END + 2] + t[B_END + 3])))  # 2.5 pulses after t[B_END]
    k = B_END + 3  # then the beat after that is 2.5 pulses later than the half beat? keep every 3rd from here
    beats += [float(x) for x in t[B_END + 5:C_END + 1:3]]
    beats.append(float(0.5 * (t[C_END + 2] + t[C_END + 3])))
    beats += [float(x) for x in t[C_END + 5:]]
    return t, beats, A_END, C_END + 5


def match(truth, est, tol=0.03):
    est = np.asarray(est)
    return all(np.min(np.abs(est - x)) <= tol for x in truth)


@pytest.mark.parametrize("slow_p", [P, 0.295])
def test_regrid_recovers_every_pulse(slow_p):
    t, beats, a, c = scenario(slow_p)
    notes = make_onsets(t, seed=1)
    out, downs, info = regrid(beats, [], notes)
    # one anchor before and one after the changed stretch
    assert len(info["anchors"]) == 2 and len(info["gaps"]) == 1
    assert len(out) == len(t)
    assert match(t, out) and match(out, t)
    # anchor beats unchanged
    for t0, t1, n in info["anchors"]:
        assert [x for x in beats if t0 <= x <= t1] == [x for x in out if t0 <= x <= t1]
    g = info["gaps"][0]
    assert g["n_after"] == c - a and g["n_before"] < g["n_after"] and g["phase_kept"] is None


def downbeats_of(beats, t, mod=3, phase=0):
    """Tracker downbeats on the beats that coincide with true pulse index = phase mod `mod` (anchors only)."""
    idx = {int(np.argmin(np.abs(t - x))): x for x in beats if np.min(np.abs(t - x)) < 0.02}
    return [x for i, x in idx.items() if i % mod == phase]


@pytest.mark.parametrize("shift", [0, 1, 2])
def test_regrid_phase_preference_does_not_override_clearly_better_path(shift):
    t, beats, a, c = scenario()
    notes = make_onsets(t, seed=2)
    # anchor 1 downbeats on pulse index = 0 mod 3; anchor 2 on index = shift mod 3 (shift 0: consistent with the truth,
    # shift 1 / 2: the phase would need one pulse more / less than the truth)
    d1 = [x for x in downbeats_of(beats, t, 3, 0) if x <= t[a] + 1e-6]
    d2 = [x for x in downbeats_of(beats, t, 3, shift) if x >= t[c] - 1e-6]
    out, downs, info = regrid(beats, d1 + d2, notes)
    assert len(out) == len(t) and match(t, out) and match(out, t)
    g = info["gaps"][0]
    assert g["nb"] == 3 and g["n_after"] == c - a
    assert g["phase_kept"] is (shift == 0)
    assert set(downs) == set(d1 + d2)  # anchor downbeats kept, nothing new


def test_regrid_silent_gap_gives_even_pulses():
    t, beats, a, c = scenario()
    notes = [n for n in make_onsets(t, seed=3) if not (t[a] + 0.02 < n["onset"] < t[c] - 0.02)]
    out, _, info = regrid(beats, [], notes)
    g = info["gaps"][0]
    length = t[c] - t[a]
    assert g["n_after"] == round(length / P) and g["tau"] == pytest.approx(P, abs=0.011)
    mid = [x for x in out if t[a] + 1e-6 < x < t[c] - 1e-6]
    assert np.std(np.diff([t[a]] + mid + [t[c]])) < 0.02


def test_regrid_clean_and_rubato_trackers_unchanged():
    t = np.arange(0, 120, P)
    notes = make_onsets(t, seed=4)
    out, downs, info = regrid(list(t), list(t[::3]), notes)
    assert out == list(t) and downs == list(t[::3]) and info["gaps"] == []
    # rubato: IBIs vary smoothly by +-25 %
    ibi = P * (1 + 0.25 * np.sin(2 * np.pi * np.arange(300) / 100.0 + 0.3))
    r = np.concatenate([[0.0], np.cumsum(ibi)])
    out, _, info = regrid(list(r), [], make_onsets(r, seed=5))
    assert out == list(dedupe(list(r), [])[0]) and info["gaps"] == []


def test_regrid_no_anchor_returns_deduped_input():
    b = [0.0, 0.3, 1.0, 1.2, 2.5, 2.8, 4.0]
    out, _, info = regrid(b, [], make_onsets(np.asarray(b), seed=6))
    assert out == dedupe(b, [])[0] and info["anchors"] == [] and info["gaps"] == []


def test_regrid_one_ended_gaps():
    t = np.arange(0, 150 * P, P)
    notes = make_onsets(t, seed=7)
    # start: every second pulse for the first 12 s, then every pulse; end: every second pulse for the last 12 s
    n_pre, n_post = 24, 24
    beats = [float(x) for x in t[:n_pre:2]] + [float(x) for x in t[n_pre:len(t) - n_post]] + [float(x) for x in t[len(t) - n_post::2]]
    out, _, info = regrid(beats, [], notes)
    assert len(info["gaps"]) == 2
    head, tail = info["gaps"]
    assert head["t0"] == pytest.approx(beats[0]) and tail["t1"] == pytest.approx(beats[-1])
    assert head["n_after"] > head["n_before"] and tail["n_after"] > tail["n_before"]
    mid = np.asarray([x for x in out if t[n_pre] <= x <= t[len(t) - n_post]])
    assert np.array_equal(mid, np.asarray([x for x in beats if t[n_pre] <= x <= t[len(t) - n_post]]))
    # head: every pulse from the first onset on; tail: pulses up to the last tracker beat
    truth_head = [x for x in t if x <= t[n_pre]]
    truth_tail = [x for x in t if x >= t[len(t) - n_post] and x <= beats[-1] + 0.03]
    assert match(truth_head[1:], out) and match(truth_tail, out)
    assert np.all(np.diff(out) > 0.2) and np.all(np.diff(out) < 0.45)


# ---- stage 8b: the tracker's own beats inside a gap are waypoints ----

def onsets_at(times, seed=0, p_silent=0.0, jitter=0.01):
    rng = np.random.default_rng(seed)
    return [{"onset": float(x + rng.uniform(-jitter, jitter)), "offset": float(x + 0.2), "pitch": 60, "velocity": 64}
            for x in times if rng.random() >= p_silent]


def test_waypoints_two_steps_per_tracker_interval_despite_extra_onsets():
    p = 0.31
    t = np.arange(400) * p
    beats = [float(x) for x in t[:41]] + [float(x) for x in t[42:240:2]] + [float(x) for x in t[240:]]
    notes = onsets_at(t, seed=1, p_silent=0.1)
    tb = beats[41:41 + 99]  # the two-pulse tracker beats
    # extra onsets at one third and two thirds of every third tracker interval: three pulses per interval would align with as many onsets
    for a, b in list(zip(tb, tb[1:]))[::3]:
        for fr in (1 / 3, 2 / 3):
            notes.append({"onset": float(a + fr * (b - a)), "offset": float(a + fr * (b - a) + 0.1), "pitch": 62, "velocity": 64})
    out, _, info = regrid(beats, [], notes)
    assert len(out) == len(t) and match(t, out) and match(out, t)
    g = info["gaps"][0]
    assert g["fallback"] == 0 and g["skipped"] == 0 and g["waypoints"] >= 90 and g["n_after"] == 240 - 40
    o = np.asarray(out)
    for a, b in zip(tb, tb[1:]):
        assert int(((o > a + 1e-9) & (o < b - 1e-9)).sum()) == 1


def odd_interval_scenario():
    """Pulses 0.31 s; tracker on every second pulse, except: a beat at pulse 110, then one 2.5 pulses later (off the grid),
    then one at pulse 115 (2.5 later again); every second pulse from there."""
    p = 0.31
    t = np.arange(400) * p
    beats = [float(x) for x in t[:41]] + [float(x) for x in t[42:111:2]] + [float(t[110] + 2.5 * p), float(t[115])] \
        + [float(x) for x in t[117:240:2]] + [float(x) for x in t[240:]]
    return t, sorted(beats)


def test_waypoints_skip_a_two_and_a_half_pulse_interval():
    t, beats = odd_interval_scenario()
    out, _, info = regrid(beats, [], onsets_at(t, seed=2, p_silent=0.1))
    assert len(out) == len(t) and match(t, out) and match(out, t)
    g = info["gaps"][0]
    assert g["skipped"] == 1 and g["fallback"] == 0 and g["n_after"] == 239 - 40  # the second anchor starts at pulse 239
    o = np.asarray(out)
    inside = lambda a, b: int(((o > a + 1e-9) & (o < b - 1e-9)).sum())
    assert inside(t[110], t[115]) == 4  # the merged stretch has the truth's five steps
    assert inside(t[108], t[110]) == 1 and inside(t[115], t[117]) == 1  # the intervals around keep theirs
    assert np.min(np.abs(o - (t[110] + 2.5 * 0.31))) > 0.05  # the odd beat itself is not a pulse of the grid


def test_waypoint_downbeats_survive_skipped_ones_do_not():
    t, beats = odd_interval_scenario()
    odd = beats[[i for i, x in enumerate(beats) if abs(x - (t[110] + 2.5 * 0.31)) < 1e-9][0]]
    wp = float(t[104])
    anchor = float(t[10])
    out, downs, info = regrid(beats, [anchor, wp, odd], onsets_at(t, seed=3, p_silent=0.1))
    assert wp in downs and anchor in downs
    assert odd not in downs and not any(abs(d - odd) < 0.05 for d in downs)
    assert set(downs) == {anchor, wp}


def test_waypoints_one_missed_beat_inserts_exactly_one_pulse():
    ibi = 0.31 * (1 + 0.1 * np.sin(np.arange(200) / 12.0))
    pulses = np.concatenate([[0.0], np.cumsum(ibi)])
    m = 100
    beats = [float(x) for k, x in enumerate(pulses) if k != m]
    out, _, info = regrid(beats, [], onsets_at(pulses, seed=4))
    assert len(out) == len(pulses)
    o = np.asarray(out)
    new = [x for x in out if x not in set(beats)]
    assert len(new) == 1 and abs(new[0] - pulses[m]) < 0.03
    assert [x for x in out if x in set(beats)] == beats  # nothing else moved
    assert len(info["gaps"]) == 1 and info["gaps"][0]["waypoints"] == 0 and info["gaps"][0]["n_after"] == 2


# ---- stage 8c: an ambiguous count is decided by the bar phase on both sides ----

PL = 0.31
N_PULSES = 400


def build(rep_beats, flag_fn):
    """Tracker beats from (time in pulses, truth pulse represented) pairs; downbeats = beats for which flag_fn(truth pulse)."""
    beats = [(x * PL) for x, _ in rep_beats]
    downs = [x * PL for x, r in rep_beats if flag_fn(r)]
    return beats, downs


def odd_phase_scenario(second_flag=lambda r: r % 3 == 0):
    """Anchors on every pulse 0..40 and 239..; between them tracker beats on every second pulse. After pulse 60 the tracker
    beat is 2.5 pulses late (skipped), then a beat at 64.5 that stands for truth pulse 65 (count 5, nearest is the tie
    4); its followers sit 0.5 pulse early until pulse 101 (stands for 101, time 100.5); then a beat at time 103 (2.5
    after, skipped) and one at time 105 = truth 105 (count 4 from 101)."""
    rep = [(x, x) for x in range(41)]
    rep += [(x, x) for x in range(42, 61, 2)]
    rep += [(62.5, 63), (64.5, 65)]  # 62.5 is the skipped beat
    rep += [(65 + 2 * j - 0.5, 65 + 2 * j) for j in range(1, 19)]  # up to time 100.5 = truth 101
    rep += [(103.0, 103), (105.0, 105)]
    rep += [(x, x) for x in range(107, 240, 2)]
    rep += [(x, x) for x in range(240, N_PULSES)]
    return rep


def _truth():
    return np.arange(N_PULSES) * PL


def _run(rep, flag_fn, seed=11):
    beats, downs = build(rep, flag_fn)
    t = _truth()
    return regrid(beats, downs, onsets_at(t, seed=seed, p_silent=0.05)) + (beats,)


def test_phase_decides_the_ambiguous_counts():
    out, downs, info, _ = _run(odd_phase_scenario(), lambda r: r % 3 == 0)
    g = info["gaps"][0]
    st = g["stretches"]
    assert [s["chosen"] for s in st] == [5, 4] and [s["by"] for s in st] == ["phase", "phase"]
    assert all(s["before"] is not None and s["after"] is not None for s in st)
    assert len(out) == N_PULSES
    assert len({out.index(d) % 3 for d in downs}) == 1


def test_phase_rule_without_downbeats_in_the_gap_uses_the_nearest_count():
    rep = odd_phase_scenario()
    out, downs, info, _ = _run(rep, lambda r: r % 3 == 0 and (r <= 40 or r >= 239))
    st = info["gaps"][0]["stretches"]
    assert [s["by"] for s in st] == ["nearest", "nearest"] and all(s["chosen"] == s["candidates"][0] for s in st)
    assert st[1]["chosen"] != 4 or st[0]["chosen"] != 5  # the nearest counts are not both the truth's (5, 4)
    assert len(out) != N_PULSES or [s["chosen"] for s in st] == [5, 4]


def test_phase_evidence_below_70_percent_on_one_side_uses_the_nearest_count():
    # the anchors' downbeats sit on two residues in equal numbers: no dominant residue before the first stretch
    out, downs, info, _ = _run(odd_phase_scenario(), lambda r: (r % 3 in (0, 1)) if r <= 40 else r % 3 == 0)
    st = info["gaps"][0]["stretches"]
    assert st[0]["by"] == "nearest" and st[0]["before"] is None and st[0]["chosen"] == st[0]["candidates"][0]


def test_single_candidate_is_not_altered_by_contradicting_evidence():
    rep = [(x, x) for x in range(41)] + [(x, x) for x in range(42, 61, 2)]
    rep += [(61.3, 61), (62.2, 62)]  # 61.3 is skipped (neither one nor two pulses after 60); 62.2 stands for 62: the single candidate is 2
    rep += [(x, x) for x in range(64, 240, 2)] + [(x, x) for x in range(240, N_PULSES)]
    flag = lambda r: (r % 3 == 0) if (r <= 62 or r >= 239) else (r % 3 == 1)  # downbeats after the stretch contradict the phase
    out, downs, info, _ = _run(rep, flag)
    st = info["gaps"][0]["stretches"]
    assert [s["candidates"] for s in st] == [[2]] and st[0]["chosen"] == 2 and st[0]["by"] == "nearest"
    assert len(out) == N_PULSES
