import pytest

from mt.score.fixed import fixed_bpm_score
from mt.score.model import validate_score


def N(pitch, on, off, vel=80):
    return {"pitch": pitch, "onset": on, "offset": off, "velocity": vel}


def test_basic_quantisation():
    notes = [N(48, 0.0, 1.0), N(72, 0.5, 0.74), N(60, 1.26, 1.5)]
    doc = fixed_bpm_score(notes, bpm=120)
    validate_score(doc)
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 0 and doc["key_fifths"] == 0
    assert doc["beats"][:3] == pytest.approx([0.0, 0.5, 1.0])
    by_pitch = {n["pitch"]: n for n in doc["notes"]}
    assert by_pitch[48] == {"src": 0, "pitch": 48, "onset_tick": 0, "dur_tick": 24, "staff": 2}
    # 0.5 s = 1 beat = tick 12; end 0.74 s -> 17.8 ticks -> 18 (nearest multiple of 3)
    assert by_pitch[72]["onset_tick"] == 12 and by_pitch[72]["dur_tick"] == 6 and by_pitch[72]["staff"] == 1
    assert by_pitch[60]["staff"] == 1  # pitch >= split
    assert by_pitch[60]["onset_tick"] == 30


def test_min_duration_and_grid():
    doc = fixed_bpm_score([N(60, 0.0, 0.001)], bpm=120)
    assert doc["notes"][0]["dur_tick"] == 3
    doc = fixed_bpm_score([N(60 + i, 0.037 * i, 0.037 * i + 0.2) for i in range(30)], bpm=97)
    validate_score(doc)
    for n in doc["notes"]:
        assert n["onset_tick"] % 3 == 0 and n["dur_tick"] >= 3 and n["dur_tick"] % 3 == 0


def test_duplicate_same_pitch_same_tick_dropped():
    notes = [N(60, 0.00, 0.5), N(60, 0.01, 0.6), N(62, 0.0, 0.5)]
    doc = fixed_bpm_score(notes, bpm=120)
    assert [(n["pitch"], n["src"]) for n in doc["notes"]] == [(60, 0), (62, 1)]


def test_src_indexes_sorted_input():
    notes = [N(70, 1.0, 1.5), N(60, 0.0, 0.5)]
    doc = fixed_bpm_score(notes, bpm=120)
    assert {n["pitch"]: n["src"] for n in doc["notes"]} == {60: 0, 70: 1}


def test_beats_cover_notes_and_empty():
    doc = fixed_bpm_score([N(60, 3.0, 3.3)], bpm=120)
    validate_score(doc)
    assert doc["beats"][-1] >= 3.0
    doc = fixed_bpm_score([], bpm=120)
    validate_score(doc)
    assert doc["notes"] == []


def test_cli_on_synthetic_clip(tmp_path):
    import json
    import os
    import subprocess
    import sys
    from collections import Counter

    import music21

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    wav = os.path.join(root, "out", "synth", "test.wav")
    if not os.path.exists(wav):
        subprocess.run([sys.executable, "scripts/make_test_wav.py"], cwd=root, check=True, capture_output=True)
    gt = json.load(open(os.path.join(root, "out", "synth", "test.gt.json")))
    r = subprocess.run(
        [sys.executable, "-m", "mt.cli", "transcribe", wav, "--backend", "naive", "--bpm", "120", "-o", str(tmp_path)],
        cwd=root, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "check: OK" in r.stdout
    sc = music21.converter.parse(str(tmp_path / "out.musicxml"))
    got = Counter()
    n_elems = 0
    for el in sc.recurse().notes:
        n_elems += 1
        for p in (el.notes if hasattr(el, "notes") and len(el.pitches) > 1 else [el]):
            if p.tie is not None and p.tie.type in ("continue", "stop"):
                continue  # later piece of a tied note (standard durations only: 3.5 beats = 3 + 0.5)
            for pp in p.pitches:
                got[pp.midi] += 1
    assert got == Counter(n["pitch"] for n in gt["notes"])
    assert sum(got.values()) == 16
    for name in ("notes.json", "score.json", "out.mid"):
        assert (tmp_path / name).exists()
    assert not (tmp_path / "tmp_notes.json").exists()
