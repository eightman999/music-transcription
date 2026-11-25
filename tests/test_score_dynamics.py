"""Stage 12a: levels measured on the audio and the velocities made from them."""

import numpy as np
import pytest

from mt.score.dynamics import dynamics_summary, measure_levels, velocities_from_levels


def _f(p):
    return 440.0 * 2 ** ((p - 69) / 12)


def _clip(sr, dur, tones):
    """tones: (pitch, start, length, amplitude)."""
    x = np.zeros(int(dur * sr))
    for p, t0, ln, a in tones:
        t = np.arange(int(ln * sr)) / sr
        s = a * np.sin(2 * np.pi * _f(p) * t)
        i = int(t0 * sr)
        x[i:i + len(s)] += s
    return x


def _note(p, on, off, **kw):
    return dict(pitch=p, onset=on, offset=off, velocity=64, **kw)


def test_same_pitch_two_amplitudes():
    x = _clip(44100, 3.0, [(60, 0.2, 1.0, 0.1), (60, 1.7, 1.0, 0.4)])
    lv = measure_levels(x, 44100, [_note(60, 0.2, 1.2), _note(60, 1.7, 2.7)])
    assert abs((lv[1] - lv[0]) - 12.04) < 0.5


def test_simultaneous_tones_a_twelfth_apart():
    x = _clip(44100, 2.0, [(48, 0.2, 1.5, 0.05), (67, 0.2, 1.5, 0.3)])
    lv = measure_levels(x, 44100, [_note(48, 0.2, 1.7), _note(67, 0.2, 1.7)])
    assert abs((lv[1] - lv[0]) - 20 * np.log10(6.0)) < 0.7


def test_same_pitch_twice_shares_the_energy():
    x = _clip(44100, 2.0, [(60, 0.2, 1.5, 0.2)])
    single = measure_levels(x, 44100, [_note(60, 0.2, 1.7)])[0]
    twice = measure_levels(x, 44100, [_note(60, 0.2, 1.7), _note(60, 0.2, 1.7)])
    assert all(abs((single - v) - 3.01) < 0.3 for v in twice)


def test_not_measured_cases():
    x = _clip(44100, 2.0, [(60, 0.2, 1.5, 0.2)])
    lv = measure_levels(x, 44100, [_note(60, 0.2, 1.7, is_drum=True), _note(60, 0.2, 1.7)])
    assert lv[0] is None and lv[1] is not None
    # a pitch above the Nyquist frequency (the brief's pitch 0 gives bin 1 at 44.1 kHz, which the stated rule accepts)
    x8 = _clip(8000, 2.0, [(60, 0.2, 1.5, 0.2)])
    assert measure_levels(x8, 8000, [_note(127, 0.2, 1.7)]) == [None]
    assert measure_levels(x, 44100, []) == []
    assert measure_levels(np.zeros(0), 44100, [_note(60, 0.0, 1.0)]) == [None]


def test_note_shorter_than_one_hop_is_measured():
    x = _clip(44100, 2.0, [(60, 0.2, 1.5, 0.2)])
    lv = measure_levels(x, 44100, [_note(60, 0.5, 0.505)])
    assert lv[0] is not None and np.isfinite(lv[0])


def test_amplitude_ratio_at_22050_hz():
    x = _clip(22050, 3.0, [(60, 0.2, 1.0, 0.1), (60, 1.7, 1.0, 0.4)])
    lv = measure_levels(x, 22050, [_note(60, 0.2, 1.2), _note(60, 1.7, 2.7)])
    assert abs((lv[1] - lv[0]) - 12.04) < 0.5


def test_velocity_mapping():
    # 20 notes with levels 0..19 dB offsets so that the 95th percentile is known
    levels = [float(i) for i in range(101)]  # p95 = 95
    v = velocities_from_levels(levels)
    assert v[95] == 112
    assert v[0] == 8  # (0-95)/40 dB -> 112 * 10^-2.375 = 0.47: clipped up to 8
    assert v[100] == 127  # 112 * 10^(5/40) = 149: clipped
    v = velocities_from_levels([50.0, 50.0 - 12.04, 50.0, 50.0])
    assert v[0] == 112 and v[1] == 56


def test_unmeasured_gets_median_and_nothing_gives_64():
    v = velocities_from_levels([50.0, None, 50.0 - 12.04, 50.0 - 12.04])
    assert v[1] == int(round(float(np.median([v[0], v[2], v[3]]))))
    assert velocities_from_levels([None, None]) == [64, 64]
    assert velocities_from_levels([]) == []


def test_summary_counts():
    lv = [50.0, None, 10.0, 80.0]
    s = dynamics_summary(lv, velocities_from_levels(lv))
    assert s["notes"] == 4 and s["measured"] == 3
    assert s["at_floor"] == 1 and s["at_ceiling"] == 1
    assert set(s["velocity_percentiles"]) == {"p5", "p25", "p50", "p75", "p95"}
