"""assign_voices (sustain rule) and the voice-aware to_events."""

import copy

import pytest

from mt.score.voices import assign_voices, to_events
from tests.score_helpers import make_doc


def voice_map(doc):
    return {(n["pitch"], n["onset_tick"], n["staff"]): n["voice"] for n in doc["notes"]}


def test_single_gives_everything_voice_one_and_does_not_mutate():
    doc = make_doc([(60, 0, 24, 1), (50, 0, 6, 1), (40, 0, 48, 2)])
    before = copy.deepcopy(doc)
    out = assign_voices(doc, "single")
    assert doc == before
    assert {n["voice"] for n in out["notes"]} == {1}
    assert [{k: v for k, v in n.items() if k != "voice"} for n in out["notes"]] == before["notes"]


def test_unknown_method():
    with pytest.raises(ValueError, match="voices"):
        assign_voices(make_doc([(60, 0, 12, 1)]), "sustain9")


def test_a_right_hand_half_note_melody_over_eighths():
    notes = []
    for t, p in ((0, 76), (24, 77)):
        notes.append((p, t, 24, 1))
    for k in range(8):
        notes.append((60 + k % 3, 6 * k, 6, 1))
    out = assign_voices(make_doc(notes), "sustain3")
    v = voice_map(out)
    assert v[(76, 0, 1)] == 1 and v[(77, 24, 1)] == 1
    assert all(v[(60 + k % 3, 6 * k, 1)] == 2 for k in range(8))
    ev = to_events(out)
    assert [(e["onset_tick"], e["dur_tick"]) for e in ev[(1, 1)]] == [(0, 24), (24, 24)]
    assert [e["dur_tick"] for e in ev[(1, 2)]] == [6] * 8


def test_b_left_hand_whole_note_bass_under_quarter_chords():
    notes = [(40, 0, 48, 2)]
    for k in range(4):
        notes += [(52 + k, 12 * k, 12, 2), (56 + k, 12 * k, 12, 2)]
    out = assign_voices(make_doc(notes), "sustain3")
    v = voice_map(out)
    assert v[(40, 0, 2)] == 2
    assert all(v[(p + k, 12 * k, 2)] == 1 for k in range(4) for p in (52, 56))
    ev = to_events(out)
    assert [(e["onset_tick"], e["dur_tick"]) for e in ev[(2, 2)]] == [(0, 48)]


def test_c_no_held_note_equals_single():
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1), (64, 24, 12, 1), (66, 24, 12, 1), (40, 0, 24, 2), (43, 24, 6, 2)])
    assert assign_voices(doc, "sustain3") == assign_voices(doc, "single")
    assert assign_voices(doc, "sustain6") == assign_voices(doc, "single")


def test_the_last_group_is_never_held():
    doc = make_doc([(60, 0, 12, 1), (62, 12, 48, 1)])
    assert {n["voice"] for n in assign_voices(doc, "sustain3")["notes"]} == {1}


def test_d_look_ahead_for_a_held_chord():
    chord_above = [(48, 0, 48, 1), (52, 0, 48, 1), (55, 0, 48, 1)]
    moving_above = [(72 + k % 2, 12 * k, 12, 1) for k in range(1, 4)]
    v = voice_map(assign_voices(make_doc(chord_above + moving_above), "sustain3"))
    assert {v[(p, 0, 1)] for p in (48, 52, 55)} == {2}  # held chord below the moving notes: voice 2
    assert {x for k, x in v.items() if k[1] > 0} == {1}

    chord_hi = [(60, 0, 48, 1), (64, 0, 48, 1), (67, 0, 48, 1)]
    moving_below = [(40 + k % 2, 12 * k, 12, 1) for k in range(1, 4)]
    v = voice_map(assign_voices(make_doc(chord_hi + moving_below), "sustain3"))
    assert {v[(p, 0, 1)] for p in (60, 64, 67)} == {1}  # moving notes below: they take voice 2
    assert {x for k, x in v.items() if k[1] > 0} == {2}


def test_e_both_voices_busy():
    # t=0 X (60, until 30) -> voice 1 (the notes that follow are lower); t=6 Y (50, until 51) -> voice 2;
    # t=12 Z: both busy, voice 1 frees first (30 < 51) -> voice 1
    doc = make_doc([(60, 0, 30, 1), (50, 6, 45, 1), (55, 12, 6, 1)])
    v = voice_map(assign_voices(doc, "sustain3"))
    assert (v[(60, 0, 1)], v[(50, 6, 1)], v[(55, 12, 1)]) == (1, 2, 1)
    # equal busy ticks: the tie goes to voice 2
    doc = make_doc([(60, 0, 30, 1), (50, 6, 24, 1), (55, 12, 6, 1)])
    v = voice_map(assign_voices(doc, "sustain3"))
    assert (v[(60, 0, 1)], v[(50, 6, 1)], v[(55, 12, 1)]) == (1, 2, 2)


def test_voice_is_free_again_after_a_group_without_held_notes():
    # melody held to 24; the eighth at 6 goes to voice 2 (not held: its voice frees at 6), the one at 12 too
    doc = make_doc([(76, 0, 24, 1), (60, 0, 6, 1), (61, 6, 6, 1), (62, 12, 6, 1), (77, 24, 24, 1), (60, 24, 12, 1), (61, 36, 12, 1)])
    v = voice_map(assign_voices(doc, "sustain3"))
    assert [v[(60, 0, 1)], v[(61, 6, 1)], v[(62, 12, 1)]] == [2, 2, 2]
    assert v[(76, 0, 1)] == 1 and v[(77, 24, 1)] == 1 and v[(60, 24, 1)] == 2 and v[(61, 36, 1)] == 2


def test_f_sustain6_does_not_hold_an_overlap_of_three_ticks():
    # melody 0..9, next onset 6: overlap 3 ticks
    doc = make_doc([(76, 0, 9, 1), (60, 0, 6, 1), (60, 6, 6, 1)])
    v3 = voice_map(assign_voices(doc, "sustain3"))
    v6 = voice_map(assign_voices(doc, "sustain6"))
    assert v3[(76, 0, 1)] == 1 and v3[(60, 0, 1)] == 2
    assert set(v6.values()) == {1}
    # an overlap of 6 ticks is held under both
    doc = make_doc([(76, 0, 12, 1), (60, 0, 6, 1), (60, 6, 6, 1)])
    assert voice_map(assign_voices(doc, "sustain6"))[(60, 0, 1)] == 2


def test_staves_are_independent():
    doc = make_doc([(76, 0, 24, 1), (60, 0, 6, 1), (60, 6, 6, 1), (40, 0, 6, 2), (41, 6, 6, 2)])
    v = voice_map(assign_voices(doc, "sustain3"))
    assert v[(40, 0, 2)] == 1 and v[(41, 6, 2)] == 1


def test_voice_keys_are_valid_for_the_model():
    from mt.score.model import validate_score

    doc = assign_voices(make_doc([(76, 0, 24, 1), (60, 0, 6, 1), (60, 6, 6, 1)]), "sustain3")
    validate_score(doc)
