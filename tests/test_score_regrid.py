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


A_END, B_END, C_END = 156, 296, 377  # pulse indices: every pulse up to A_END, every 2nd to B_END, every 3rd to C_END, then every pulse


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
