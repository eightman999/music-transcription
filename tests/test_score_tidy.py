"""tidy per (staff, voice) and the max_gap candidates."""

import copy

import pytest

from mt.score.tidy import tidy
from tests.score_helpers import make_doc

# voice 1 gaps after the notes at 0 / 12 / 24 / 36: 9, 6, 3, none
V1 = [(60, 0, 3, 1, 1), (62, 12, 6, 1, 1), (64, 24, 9, 1, 1), (65, 36, 12, 1, 1)]
# voice 2: a gap of 3 ahead of tick 6, and a gap of 9 (ticks 3..12) although voice 1 has an onset at 12
V2 = [(40, 0, 3, 1, 2), (41, 6, 3, 1, 2), (42, 18, 12, 1, 2)]


def durations(doc):
    return {(n["pitch"], n["onset_tick"]): n["dur_tick"] for n in doc["notes"]}


@pytest.mark.parametrize("max_gap,lengthened", [
    (3, {(40, 0), (64, 24)}),
    (6, {(40, 0), (64, 24), (62, 12)}),
    (12, {(40, 0), (64, 24), (62, 12), (60, 0), (41, 6)}),
])
def test_max_gap(max_gap, lengthened):
    doc = make_doc(V1 + V2, n_beats=8)
    before = copy.deepcopy(doc)
    out = tidy(doc, max_gap)
    assert doc == before
    old, new = durations(before), durations(out)
    assert {k for k in old if new[k] != old[k]} == lengthened
    for k in lengthened:
        nxt = min(o for (p, o) in old if o > k[1] and (p // 10 == 4) == (k[0] // 10 == 4))
        assert k[1] + new[k] == nxt
    assert [n["onset_tick"] for n in out["notes"]] == [n["onset_tick"] for n in before["notes"]]


def test_voices_do_not_close_gaps_across_each_other():
    # voice 1 has an onset at 6, but the voice-2 note at 0 is closed to ITS next onset (12), not to 6
    doc = make_doc([(60, 0, 3, 1, 2), (62, 12, 12, 1, 2), (72, 0, 12, 1, 1), (73, 6, 6, 1, 1)])
    out = durations(tidy(doc, 12))
    assert out[(60, 0)] == 12


def test_all_voice_one_equals_the_staff_wide_rule_and_default_gap_is_three():
    notes = [(60, 0, 9, 1), (62, 12, 12, 1), (64, 36, 6, 1), (50, 0, 6, 2), (52, 12, 12, 2)]
    plain = make_doc(notes, n_beats=8)
    voiced = make_doc([t + (1,) for t in notes], n_beats=8)
    a, b = tidy(plain), tidy(voiced)
    assert [n["dur_tick"] for n in a["notes"]] == [n["dur_tick"] for n in b["notes"]]
    assert tidy(plain) == tidy(plain, 3)
    assert durations(a)[(60, 0)] == 12 and durations(a)[(50, 0)] == 6


def test_never_shortens_and_never_moves_an_onset():
    doc = make_doc([(60, 0, 24, 1, 1), (62, 12, 12, 1, 1), (40, 0, 3, 1, 2)], n_beats=8)
    out = tidy(doc, 12)
    for a, b in zip(doc["notes"], out["notes"]):
        assert b["onset_tick"] == a["onset_tick"] and b["dur_tick"] >= a["dur_tick"]
