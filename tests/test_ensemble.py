"""Stage 12b: allowed instruments and merging of fragments of held notes."""

import copy

import numpy as np
import pytest

from mt.ensemble import merge_fragments, restrict_instruments


def _n(p, on, off, prog, name, drum=False):
    return dict(pitch=p, onset=on, offset=off, velocity=64, program=prog, instrument=name, is_drum=drum)


ALLOWED = ["Strings", "Reed"]


def test_drums_dropped_and_duplicate_dropped():
    notes = [_n(60, 0, 2, 48, "Strings"), _n(36, 0, 0.1, 128, "Drums", True), _n(60, 1, 1.5, 0, "Piano"), _n(64, 0.5, 1, 0, "Piano")]
    out, rep = restrict_instruments(notes, ALLOWED)
    assert rep["drums_dropped"] == 1 and rep["duplicates_dropped"] == 1
    assert [(n["pitch"], n["instrument"]) for n in out] == [(60, "Strings"), (64, "Strings")]
    assert out[1]["reassigned_from"] == "Piano" and "reassigned_from" not in out[0]


def test_nearest_context_and_largest_fallback():
    notes = [_n(60, 0, 5, 48, "Strings"), _n(62, 0.1, 5, 48, "Strings"), _n(70, 10, 11, 71, "Reed"), _n(71, 30, 31, 71, "Reed"),
             _n(72, 10.5, 11, 0, "Piano"), _n(40, 100, 101, 0, "Piano"), _n(61, 1.0, 1.2, 0, "Piano")]
    out, rep = restrict_instruments(notes, ALLOWED)
    by = {n["pitch"]: n for n in out}
    assert by[72]["instrument"] == "Reed" and by[72]["program"] == 71      # next to the reed line
    assert by[40]["instrument"] == "Strings" and by[40]["program"] == 48   # far from everything: the largest (3 strings vs 2 reeds)
    assert by[61]["instrument"] == "Strings"
    assert rep["reassigned_context"] == 2 and rep["reassigned_largest"] == 1 and rep["reassigned_to"] == {"Reed": 1, "Strings": 2}


def test_context_tie_breaks():
    # equal onset distance: smaller pitch distance wins; then the earlier note of A
    notes = [_n(55, 0.0, 1, 48, "Strings"), _n(64, 0.0, 1, 71, "Reed"), _n(62, 0.0, 1, 0, "Piano")]
    out, _ = restrict_instruments(notes, ALLOWED)
    assert [n for n in out if n["pitch"] == 62][0]["instrument"] == "Reed"
    notes = [_n(59, 0.0, 1, 48, "Strings"), _n(65, 0.0, 1, 71, "Reed"), _n(62, 0.0, 1, 0, "Piano")]
    out, _ = restrict_instruments(notes, ALLOWED)
    assert [n for n in out if n["pitch"] == 62][0]["instrument"] == "Strings"   # same pitch distance: earlier in A (sorted input order)
    # nearest onset beats pitch distance
    notes = [_n(62, 1.0, 2, 48, "Strings"), _n(70, 0.2, 1, 71, "Reed"), _n(61, 0.0, 1, 0, "Piano")]
    out, _ = restrict_instruments(notes, ALLOWED)
    assert [n for n in out if n["pitch"] == 61][0]["instrument"] == "Reed"
    # largest instrument tie: lower program
    notes = [_n(60, 0, 1, 71, "Reed"), _n(60, 10, 11, 48, "Strings"), _n(20, 50, 51, 0, "Piano")]
    out, _ = restrict_instruments(notes, ALLOWED)
    assert [n for n in out if n["pitch"] == 20][0]["program"] == 48


def test_names_case_insensitive_and_errors_and_input_untouched():
    notes = [_n(60, 0, 1, 48, "Strings"), _n(62, 0.5, 1, 0, "Piano")]
    before = copy.deepcopy(notes)
    out, _ = restrict_instruments(notes, [" strings "])
    assert len(out) == 2 and notes == before
    out[0]["pitch"] = 1
    assert notes == before
    with pytest.raises(ValueError, match="Piano"):
        restrict_instruments(notes, ["Brass"])


def _tone(sr, segs, dur=6.0):
    x = np.zeros(int(dur * sr))
    for f, a, b, amp in segs:
        t = np.arange(int((b - a) * sr)) / sr
        x[int(a * sr):int(a * sr) + len(t)] += amp * np.sin(2 * np.pi * f * t)
    return x


F = 440.0
NOTE = dict(pitch=69, velocity=64, program=40, instrument="Strings", is_drum=False)


def _m(on, off, **kw):
    return dict(NOTE, onset=on, offset=off, **kw)


@pytest.mark.parametrize("sr", [44100, 22050])
def test_held_tone_in_three_pieces_is_one_note(sr):
    x = _tone(sr, [(F, 0.5, 4.0, 0.3)])
    notes = [_m(0.5, 1.5), _m(1.5, 2.5), _m(2.5, 4.0)]
    before = copy.deepcopy(notes)
    out, merged = merge_fragments(x, sr, notes)
    assert merged == 2 and len(out) == 1 and out[0]["fragments"] == 3 and out[0]["onset"] == 0.5 and out[0]["offset"] == 4.0
    assert notes == before and "fragments" not in notes[0]


@pytest.mark.parametrize("sr", [44100, 22050])
def test_two_tones_with_silence_between_are_two_notes(sr):
    x = _tone(sr, [(F, 0.5, 2.0, 0.3), (F, 2.1, 3.5, 0.3)])
    out, merged = merge_fragments(x, sr, [_m(0.5, 2.0), _m(2.1, 3.5)])
    assert merged == 0 and len(out) == 2 and all("fragments" not in n for n in out)


def test_overlapping_pieces_of_one_tone_are_one_note():
    sr = 44100
    x = _tone(sr, [(F, 0.5, 4.0, 0.3)])
    out, merged = merge_fragments(x, sr, [_m(0.5, 2.5), _m(2.0, 4.0)])
    assert merged == 1 and len(out) == 1 and out[0]["offset"] == 4.0 and out[0]["fragments"] == 2


def test_pieces_farther_than_gap_not_merged():
    sr = 44100
    x = _tone(sr, [(F, 0.5, 4.5, 0.3)])
    out, merged = merge_fragments(x, sr, [_m(0.5, 2.0), _m(2.5, 4.5)])   # gap 0.5 s
    assert merged == 0 and len(out) == 2


def test_different_programs_never_merged_and_drum_passes_through():
    sr = 44100
    x = _tone(sr, [(F, 0.5, 4.0, 0.3)])
    notes = [_m(0.5, 2.0), _m(2.0, 4.0, program=71, instrument="Reed"), _m(1.0, 1.05, program=128, instrument="Drums", is_drum=True)]
    out, merged = merge_fragments(x, sr, notes)
    assert merged == 0 and len(out) == 3
    assert any(n["is_drum"] for n in out) and [n["onset"] for n in out] == sorted(n["onset"] for n in out)
