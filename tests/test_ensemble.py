"""Stage 12b: allowed instruments and merging of fragments of held notes."""

import copy

import numpy as np
import pytest

from mt.ensemble import add_notes, merge_fragments, restrict_instruments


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


def test_pieces_just_inside_the_gap_of_a_held_tone_are_merged():
    sr = 44100
    x = _tone(sr, [(F, 0.5, 4.0, 0.3)])
    out, merged = merge_fragments(x, sr, [_m(0.5, 2.0), _m(2.04, 4.0)])   # gap 0.04 s (default gap 0.05 s since stage 12d)
    assert merged == 1 and len(out) == 1 and out[0]["offset"] == 4.0


def test_pieces_0_1_s_apart_on_a_held_tone_are_not_merged():
    sr = 44100
    x = _tone(sr, [(F, 0.5, 4.0, 0.3)])
    out, merged = merge_fragments(x, sr, [_m(0.5, 2.0), _m(2.1, 4.0)])   # gap 0.1 s > 0.05 s (was merged with the gap 0.3 s of stage 12b)
    assert merged == 0 and len(out) == 2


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


# ---- stage 12c: notes of a second detector added

def _s(p, on, off, vel=None):
    d = dict(pitch=p, onset=on, offset=off)
    if vel is not None:
        d["velocity"] = vel
    return d


def _ref():
    return [_n(60, 0, 2, 48, "Strings"), _n(62, 0.1, 2, 48, "Strings"), _n(70, 10, 11, 71, "Reed"), _n(71, 30, 31, 71, "Reed"), _n(72, 31, 32, 71, "Reed")]


def test_add_skips_overlapping_same_pitch_and_adds_missing_with_nearest_instrument():
    out, rep = add_notes(_ref(), [_s(60, 1.9, 2.5), _s(65, 0.5, 1.0, 90), _s(66, 10.4, 10.9)])
    assert rep == {"already_present": 1, "added": 2, "added_to": {"Strings": 1, "Reed": 1}}
    added = [n for n in out if n.get("added_from")]
    assert [(n["pitch"], n["instrument"], n["program"], n["velocity"]) for n in added] == [(65, "Strings", 48, 90), (66, "Reed", 71, 64)]
    assert all(n["added_from"] == "second" and n["is_drum"] is False for n in added)
    assert [(n["onset"], n["pitch"]) for n in out] == sorted((n["onset"], n["pitch"]) for n in out)


def test_add_far_from_everything_goes_to_the_largest_instrument():
    out, rep = add_notes(_ref(), [_s(30, 100, 101)])
    assert [n["instrument"] for n in out if n.get("added_from")] == ["Reed"] and rep["added_to"] == {"Reed": 1}   # Reed 3 notes, Strings 2


def test_add_touching_notes_do_not_overlap():
    out, rep = add_notes(_ref(), [_s(60, 2.0, 3.0)])
    assert rep["added"] == 1 and rep["already_present"] == 0


def test_add_ignores_drum_events_of_the_second_detector():
    out, rep = add_notes(_ref(), [dict(_s(36, 1, 1.1), is_drum=True)])
    assert rep == {"already_present": 0, "added": 0, "added_to": {}} and len(out) == 5


def test_add_reference_set_is_fixed_and_inputs_not_modified():
    ref, sec = _ref(), [_s(65, 0.5, 1.0), _s(65, 0.6, 1.2), _s(66, 5, 6)]
    r0, s0 = copy.deepcopy(ref), copy.deepcopy(sec)
    out, rep = add_notes(ref, sec)
    assert ref == r0 and sec == s0
    assert rep["added"] == 3 and rep["already_present"] == 0   # an added note does not suppress a later overlapping one


def test_add_without_pitched_notes_raises():
    with pytest.raises(ValueError):
        add_notes([_n(36, 0, 0.1, 128, "Drums", True)], [_s(60, 0, 1)])
    with pytest.raises(ValueError):
        add_notes([], [_s(60, 0, 1)])


# --- stage 12e: split_strings ---

from mt.ensemble import split_strings  # noqa: E402


def _st(p, on, off, inst="Strings", prog=48, **kw):
    d = dict(pitch=p, onset=on, offset=off, velocity=64, program=prog, instrument=inst, is_drum=False)
    d.update(kw)
    return d


def test_split_by_register_and_other_instruments_pass_through():
    notes = [_st(100, 0.0, 1.0), _st(30, 0.0, 1.0), _st(64, 0.0, 1.0, inst="Reed", prog=64), _st(60, 0.0, 1.0, "strings")]
    out, rep = split_strings(notes)
    by = {n["pitch"]: n for n in out}
    assert by[100]["instrument"] == "Violin I" and by[100]["part"] == 0
    assert by[30]["instrument"] == "Contrabass" and by[30]["part"] == 4
    assert by[64]["instrument"] == "Reed" and "part" not in by[64] and "split_from" not in by[64]
    assert by[60]["split_from"] == "Strings" and by[60]["instrument"] in ("Viola", "Cello", "Violin II")
    assert [n["pitch"] for n in out] == sorted(n["pitch"] for n in out)
    assert rep["split"] == 3 and sum(rep["notes_per_part"].values()) == 3
    assert list(rep["notes_per_part"]) == ["Violin I", "Violin II", "Viola", "Cello", "Contrabass"]


def test_split_programs_and_errors_and_inputs_untouched():
    import copy
    notes = [_st(100, 0, 1), _st(80, 0, 1), _st(62, 0, 1), _st(50, 0, 1), _st(30, 0, 1)]
    keep = copy.deepcopy(notes)
    ens, _ = split_strings(notes)
    sol, _ = split_strings(notes, programs="solo")
    assert notes == keep
    assert [n["part"] for n in sol] == [4, 3, 2, 0, 0] and [n["instrument"] for n in sol][0] == "Contrabass"
    assert [n["program"] for n in ens] == [48] * 5
    assert [n["program"] for n in sol] == [43, 42, 41, 40, 40]
    with pytest.raises(ValueError):
        split_strings(notes, programs="x")


def test_split_chord_goes_to_non_decreasing_parts_and_continuity_keeps_a_line():
    out, _ = split_strings([_st(76, 0, 1), _st(64, 0, 1), _st(48, 0, 1), _st(36, 0, 1)])
    parts = [n["part"] for n in sorted(out, key=lambda n: -n["pitch"])]
    assert parts == sorted(parts) and len(set(parts)) == 4
    # a line of one part stays in it: a solo line around the border of two ranges does not jump between parts
    line = [_st(p, 0.5 * k, 0.5 * k + 0.4) for k, p in enumerate([60, 62, 61, 63, 62, 60, 61, 62])]
    out, _ = split_strings(line)
    assert len({n["part"] for n in out}) == 1
