"""Synthetic tests for mt.score.beat_fix (no dataset)."""

import numpy as np
import mir_eval
import pytest

from mt.score.beat_fix import dedupe, local_period, unify_level


def grid(n, period, t0=0.0):
    return [t0 + period * i for i in range(n)]


def fmeasure(truth, est):
    return mir_eval.beat.f_measure(np.asarray(truth), np.asarray(est), f_measure_threshold=0.07)


def test_local_period_two_tempi():
    b = grid(60, 0.5)  # 0..29.5 s
    b += [b[-1] + 0.75 * (i + 1) for i in range(80)]  # then 0.75 s
    t_a, t_b = 5.0, b[-1] - 5.0
    assert abs(local_period(b, t_a) - 0.5) < 1e-9
    assert abs(local_period(b, t_b) - 0.75) < 1e-9
    arr = local_period(b, [t_a, t_b])
    assert np.allclose(arr, [0.5, 0.75])


def test_local_period_ignores_doubled_runs():
    # every third beat of a 0.5 s grid is split in two (0.25 s + 0.25 s): a third of the time is at 0.25 s
    b = []
    for i in range(120):
        b.append(0.5 * i)
        if i % 3 == 0:
            b.append(0.5 * i + 0.25)
    for t in (5.0, 30.0, 55.0):
        assert abs(local_period(b, t) - 0.5) < 1e-9


def test_dedupe_removes_near_duplicates_only():
    base = grid(200, 0.6)
    dup = base[5::10]
    b = sorted(base + [x + 0.06 for x in dup])
    out_b, out_d = dedupe(b, base[::4])
    assert out_b == base
    assert out_d == base[::4]


def test_dedupe_downbeat_duplicate_keeps_downbeat():
    base = grid(100, 0.6)
    # a plain beat 60 ms BEFORE the downbeat at index 40 (the downbeat is the later one)
    b = sorted(base + [base[40] - 0.06])
    downs = base[::4]
    out_b, out_d = dedupe(b, downs)
    assert out_b == base and out_d == downs
    # a downbeat duplicate 60 ms AFTER a downbeat: the first (kept) one is a downbeat already
    b2 = sorted(base + [base[40] + 0.06])
    out_b2, out_d2 = dedupe(b2, downs + [base[40] + 0.06])
    assert out_b2 == base and out_d2 == downs


def test_dedupe_clean_grid_unchanged():
    b = grid(120, 0.6)
    out_b, out_d = dedupe(b, b[::4])
    assert out_b == b and out_d == b[::4]


def test_dedupe_accelerando_unchanged():
    # 80 -> 140 BPM over 60 s
    b, t = [0.0], 0.0
    while t < 60.0:
        bpm = 80 + 60 * t / 60.0
        t += 60.0 / bpm
        b.append(t)
    out_b, out_d = dedupe(b, b[::4])
    assert out_b == b and out_d == b[::4]


def test_unify_restores_missing_beats():
    truth = grid(120, 0.6)  # 72 s at 100 BPM
    lo, hi = 30.0, 42.0
    est = [t for i, t in enumerate(truth) if not (lo <= t < hi and i % 2 == 1)]
    assert len(est) < len(truth)
    out_b, out_d = unify_level(est, truth[::4])
    f = fmeasure(truth, out_b)
    print("unify (a) F =", f, "beats", len(out_b), "of", len(truth))
    assert f == 1.0
    assert set(out_d) <= set(truth[::4])  # inserted beats are never downbeats


def test_unify_reduces_double_tempo_keeps_downbeat_phase():
    truth = grid(120, 0.6)
    lo, hi = 30.0, 42.0
    est = list(truth)
    est += [lo + 0.6 * i + 0.3 for i in range(int((hi - lo) / 0.6))]  # half-beats inside the stretch
    est.sort()
    downs = truth[::4]
    out_b, out_d = unify_level(est, downs)
    f = fmeasure(truth, out_b)
    print("unify (b) F =", f, "beats", len(out_b), "of", len(truth))
    assert f == 1.0
    assert out_d == downs
    assert len(out_b) == len(truth)


def test_unify_double_tempo_phase_follows_downbeats():
    # the extra half beats carry the downbeats: the other phase must survive
    truth = grid(120, 0.6)
    lo, hi = 30.0, 42.0
    half = [lo + 0.6 * i + 0.3 for i in range(int((hi - lo) / 0.6))]
    est = sorted(truth + half)
    downs = [t for t in truth[::4] if not (lo <= t < hi)] + half[::4]
    out_b, out_d = unify_level(est, sorted(downs))
    inside = [t for t in out_b if lo + 0.5 < t < hi - 0.5]
    assert all(any(abs(t - h) < 1e-9 for h in half) for t in inside)
    assert set(half[::4]) <= set(out_d)


def test_unify_snaps_inserted_beats_to_onsets():
    rng = np.random.default_rng(3)
    truth = [0.6 * i + rng.uniform(-0.03, 0.03) for i in range(120)]
    truth = sorted(truth)
    lo, hi = 30.0, 42.0
    est = [t for i, t in enumerate(truth) if not (lo <= 0.6 * i < hi and i % 2 == 1)]
    out_plain, _ = unify_level(est, [])
    out_snap, _ = unify_level(est, [], onsets=truth)
    err_plain = max(min(abs(t - x) for x in out_plain) for t in truth)
    err_snap = max(min(abs(t - x) for x in out_snap) for t in truth)
    print("unify (c) max deviation from truth: plain", err_plain, "snapped", err_snap)
    assert err_snap < 1e-9
    assert err_plain > 0.005


def _rubato(period_s, lo=0.8, hi=1.4, mean_ibi=0.6, dur=90.0):
    c, a = 0.5 * (lo + hi), 0.5 * (hi - lo)
    b, t = [0.0], 0.0
    while t < dur:
        t += mean_ibi * (c + a * np.sin(2 * np.pi * t / period_s))
        b.append(float(t))
    return b


@pytest.mark.xfail(
    strict=True,
    reason="specified algorithm changes this input: sinusoidal IBI between 0.8 and 1.4 of 0.6 s with a 20 s period "
    "gives min IBI/L(t) = 0.653 < 0.75 for several consecutive IBIs, so the double-tempo rule removes 30 of 140 beats",
)
def test_unify_rubato_unchanged():
    b = _rubato(20.0)
    out_b, out_d = unify_level(b, b[::4])
    assert out_b == b and out_d == b[::4]


def test_unify_slow_rubato_unchanged():
    # not the brief's case: the same 0.8-1.4 range but varying over 60 s (L(t) can follow it)
    b = _rubato(60.0)
    out_b, out_d = unify_level(b, b[::4])
    print("slow rubato: beats", len(b), "->", len(out_b))
    assert out_b == b and out_d == b[::4]


def test_unify_documented_limitation_long_wrong_level():
    # 50 BPM for the first 60 s, 100 BPM afterwards: L follows the local level, so nothing is "corrected"
    # except around the transition (within the 15 s window of L(t)).
    slow = grid(50, 1.2)
    fast = [60.0 + 0.6 * i for i in range(100)]
    b = slow + fast
    out_b, out_d = unify_level(b, b[::4])
    changed = sorted(set(out_b) ^ set(b))
    print("unify (e) changed beats at t =", [round(x, 1) for x in changed])
    assert all(60.0 - 15.0 <= x <= 60.0 + 15.0 for x in changed)
