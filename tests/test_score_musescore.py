"""Beat-contained notation: regression cases, random scores, and MuseScore loading."""

import json
import os
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from mt.score.check import check_musescore_loads, check_musicxml
from mt.score.write import write_musicxml
from tests.score_helpers import make_doc, random_beat_contained_doc

HAVE_MSCORE = shutil.which("mscore") is not None
needs_mscore = pytest.mark.skipif(not HAVE_MSCORE, reason="mscore not installed")


def check_case(doc, tmp_path, name="c.musicxml", musescore=True):
    p = tmp_path / name
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []
    if musescore and HAVE_MSCORE:
        assert check_musescore_loads(p) is True
    return p


CASES = {
    "a_tick4_14": ([(60, 4, 14, 1)], (4, 4)),
    "b_first_and_third_slot": ([(60, 0, 4, 1), (62, 8, 4, 1), (64, 12, 12, 1)], (4, 4)),
    "c_beat_to_tick8_next": ([(60, 0, 20, 1), (62, 20, 4, 1)], (4, 4)),
    "d_tick8_to_tick4_after_next": ([(60, 8, 28, 1), (62, 36, 12, 1)], (4, 4)),
    "f_triplet_across_barline": ([(60, 40, 16, 1), (62, 56, 4, 1)], (4, 4)),
    "g_2_4": ([(60, 4, 14, 1)], (2, 4)),
    "g_3_4": ([(60, 4, 14, 1)], (3, 4)),
    "g_3_4_bar_cross": ([(60, 28, 14, 1)], (3, 4)),
}


@pytest.mark.parametrize("name", sorted(CASES))
def test_regression_cases(tmp_path, name):
    notes, ts = CASES[name]
    check_case(make_doc(notes, time_signature=ts), tmp_path)


def test_triplet_against_sixteenths(tmp_path):
    notes = [(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 12, 1)]
    notes += [(40 + i, 3 * i, 3, 2) for i in range(8)]
    check_case(make_doc(notes), tmp_path)


@pytest.mark.parametrize("start", [0, 3, 6, 9])
@pytest.mark.parametrize("sixteenths", [5, 7, 9, 10, 11, 13, 14, 15])
def test_standard_durations(tmp_path, start, sixteenths):
    doc = make_doc([(60, start, 3 * sixteenths, 1), (62, start + 3 * sixteenths, 3, 2)])
    p = check_case(doc, tmp_path)
    root = ET.parse(p).getroot()
    for n in root.iter("note"):
        if n.find("rest") is not None and n.find("rest").get("measure") == "yes":
            continue  # whole-measure rest has no <type>
        assert n.findtext("type") in ("whole", "half", "quarter", "eighth", "16th")
        assert len(n.findall("dot")) <= 1


def test_triplet_beats_are_complete_groups(tmp_path):
    p = check_case(make_doc([(60, 4, 14, 1)]), tmp_path, musescore=False)
    root = ET.parse(p).getroot()
    starts = [t for t in root.iter("tuplet") if t.get("type") == "start"]
    stops = [t for t in root.iter("tuplet") if t.get("type") == "stop"]
    assert len(starts) == len(stops) == 1  # beat 0 is a triplet beat; the end at tick 18 is binary in beat 1


def test_random_300_files_pass_checker(tmp_path):
    for seed in range(300):
        doc = random_beat_contained_doc(seed, n_beats=8, time_signature=[(4, 4), (3, 4), (2, 4)][seed % 3],
                                        first_downbeat=seed % 2)
        p = tmp_path / f"r{seed}.musicxml"
        write_musicxml(doc, p)
        assert check_musicxml(p, doc) == [], f"seed {seed}"


@needs_mscore
def test_random_sample_loads_in_musescore(tmp_path):
    for seed in range(0, 300, 15):  # 20 files
        doc = random_beat_contained_doc(seed, n_beats=8, time_signature=[(4, 4), (3, 4), (2, 4)][seed % 3],
                                        first_downbeat=seed % 2)
        p = tmp_path / f"r{seed}.musicxml"
        write_musicxml(doc, p)
        assert check_musescore_loads(p) is True, f"seed {seed}"


@pytest.mark.parametrize("d", ["out/sample_smd_bach_beatthis", "out/sample_smd_bach_midibeats"])
def test_real_failing_cases(tmp_path, d):
    sj = Path(__file__).resolve().parent.parent / d / "score.json"
    if not sj.exists():
        pytest.skip(f"{sj} not present")
    doc = json.loads(sj.read_text())
    p = tmp_path / "real.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=True) == []


def test_title_and_no_default_composer(tmp_path):
    doc = make_doc([(60, 0, 12, 1)])
    p = check_case(doc, tmp_path, musescore=False)
    assert "Music21" not in p.read_text()
    assert ET.parse(p).getroot().findtext(".//movement-title") == "Transcription"
    doc["source"]["title"] = "My Piece"
    write_musicxml(doc, p)
    assert ET.parse(p).getroot().findtext(".//movement-title") == "My Piece"


# ---- two voices per staff (stage 6b) ----

from mt.score.voices import assign_voices
from tests.score_helpers import two_voice_doc


@needs_mscore
@pytest.mark.parametrize("ts", [(4, 4), (3, 4)])
def test_two_voice_pieces_load_in_musescore(tmp_path, ts):
    doc = two_voice_doc(ts)
    p = tmp_path / "v.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=True) == []
    assert check_musescore_loads(p) is True


def _with_held_notes(doc, seed):
    """Some notes are lengthened to end where a later note of their staff ends (so no new boundary appears)."""
    import random

    rng = random.Random(seed)
    out = {**doc, "notes": [dict(n) for n in doc["notes"]]}
    for n in out["notes"]:
        ends = sorted({m["onset_tick"] + m["dur_tick"] for m in doc["notes"] if m["staff"] == n["staff"]})
        later = [e for e in ends if e > n["onset_tick"] + n["dur_tick"]]
        if later and rng.random() < 0.3:
            n["dur_tick"] = rng.choice(later[:4]) - n["onset_tick"]
    return out


@needs_mscore
@pytest.mark.parametrize("method", ["sustain3", "sustain6"])
def test_random_pieces_with_assigned_voices_load_in_musescore(tmp_path, method):
    n_two = 0
    for seed in range(0, 60, 6):  # 10 files per method
        base = random_beat_contained_doc(seed, n_beats=8, time_signature=[(4, 4), (3, 4), (2, 4)][seed % 3],
                                         first_downbeat=seed % 2)
        doc = assign_voices(_with_held_notes(base, seed), method)
        n_two += any(n["voice"] == 2 for n in doc["notes"])
        p = tmp_path / f"r{seed}.musicxml"
        write_musicxml(doc, p)
        assert check_musicxml(p, doc, musescore=True) == [], f"seed {seed}"
    assert n_two > 0
