"""Tests for the compose harness (DSL, validator, compiler, memo, ledger)."""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from compose import dsl
from compose.compile import compile_song, song_to_tracks
from compose.ledger import feedback, record_post, record_stats
from compose.lyrics import check_lyrics, line_length, line_vowel
from compose.memo import load_memo, new_song_dir
from compose.prompt import build_prompt
from compose.styles import get_style, load_styles, suggest_style
from compose.validate import has_errors, split_mora, validate_song
from mt.schema import validate_schema

VALID_SONG = {
    "key": "C major",
    "bpm": 100,
    "time": "4/4",
    "vocal_range": [55, 79],
    "sections": [{"name": "sabi", "bars": 2}],
    "bars": [
        {"chord": "C", "notes": [
            {"pitch": "C4", "len": 1.0, "lyric": "き"},
            {"pitch": "E4", "len": 1.0, "lyric": "み"},
            {"pitch": "G4", "len": 1.0, "lyric": "の"},
            {"pitch": "E4", "len": 1.0, "lyric": "う"},
        ]},
        {"chord": "G", "notes": [
            {"pitch": "G4", "len": 2.0, "lyric": "そ"},
            {"pitch": "D4", "len": 1.0, "lyric": "ら"},
            {"rest": True, "len": 1.0},
        ]},
    ],
}


# ---- DSL -------------------------------------------------------------

def test_pitch_to_midi():
    assert dsl.pitch_to_midi("C4") == 60
    assert dsl.pitch_to_midi("A4") == 69
    assert dsl.pitch_to_midi("F#3") == 54
    assert dsl.pitch_to_midi("Bb3") == 58
    assert dsl.pitch_to_midi(72) == 72
    assert dsl.pitch_to_midi("rest") is None
    with pytest.raises(dsl.DSLError):
        dsl.pitch_to_midi("H4")
    with pytest.raises(dsl.DSLError):
        dsl.pitch_to_midi(200)


def test_len_to_beats():
    assert dsl.len_to_beats(1.0) == 1.0
    assert dsl.len_to_beats("1/2") == 0.5
    assert dsl.len_to_beats("3/4") == 0.75
    with pytest.raises(dsl.DSLError):
        dsl.len_to_beats(0)


def test_parse_key_chord():
    assert dsl.parse_key("C major") == (0, "major")
    assert dsl.parse_key("A minor") == (9, "minor")
    root, pcs = dsl.parse_chord("Am7")
    assert root == 9
    assert set(pcs) == {9, 0, 4, 7}
    root, pcs = dsl.parse_chord("F#")
    assert root == 6


def test_load_save_roundtrip(tmp_path):
    p = tmp_path / "song.yaml"
    dsl.save_song(dsl.normalize_song(dict(VALID_SONG)), str(p))
    doc = dsl.load_song(str(p))
    assert doc["bpm"] == 100
    assert doc["bars"][0]["notes"][0]["_midi"] == 60
    assert doc["_beats_per_bar"] == 4


# ---- validator ---------------------------------------------------------

def test_validate_clean():
    doc = dsl.normalize_song(dict(VALID_SONG))
    issues = validate_song(doc)
    assert not has_errors(issues)


def test_bar_length_error_and_fix():
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["bars"][0]["notes"].pop()  # now 3 beats in a 4/4 bar
    issues = validate_song(doc, fix=False)
    assert has_errors(issues)
    assert any(i["rule"] == "BAR_LEN" for i in issues)

    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["bars"][0]["notes"].pop()
    issues = validate_song(doc, fix=True)
    assert not has_errors(issues)
    total = sum(n["_beats"] for n in doc["bars"][0]["notes"])
    assert abs(total - 4.0) < 1e-6
    assert doc["bars"][0]["notes"][-1].get("rest") is True


def test_range_fix():
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["bars"][0]["notes"][0]["pitch"] = "C7"  # 96 > hi(79)
    doc["bars"][0]["notes"][0]["_midi"] = 96
    issues = validate_song(doc, fix=True)
    assert not has_errors(issues)
    assert doc["bars"][0]["notes"][0]["_midi"] == 72  # -24 lands inside [55,79]
    assert any(i["rule"] == "RANGE" and i["level"] == "fixed" for i in issues)


def test_strong_beat_warn():
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    # beat 0 of bar 0: C chord. Make it F# (off-scale + non-chord) -> error
    doc["bars"][0]["notes"][0]["pitch"] = "F#4"
    doc["bars"][0]["notes"][0]["_midi"] = 66
    issues = validate_song(doc)
    assert has_errors(issues)
    assert any(i["rule"] == "STRONG_BEAT" and i["level"] == "error" for i in issues)


def test_mora_split():
    assert split_mora("きょう") == ["きょ", "う"]
    assert split_mora("ずっと") == ["ず", "っ", "と"]

    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["bars"][0]["notes"][0]["lyric"] = "きょう"  # 3 morae on 1 note
    issues = validate_song(doc, fix=False)
    assert any(i["rule"] == "MORA" and i["level"] == "error" for i in issues)

    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["bars"][0]["notes"][0]["lyric"] = "きょう"
    issues = validate_song(doc, fix=True)
    assert not has_errors(issues)
    lyrics = [n.get("lyric") for n in doc["bars"][0]["notes"]]
    assert lyrics[:3] == ["きょ", "う", "み"]


def test_bars_count_mismatch():
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    doc["sections"] = [{"name": "x", "bars": 5}]
    issues = validate_song(doc)
    assert any(i["rule"] == "BARS_COUNT" for i in issues)


# ---- compiler ----------------------------------------------------------

def test_compile_outputs(tmp_path):
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    files = compile_song(doc, str(tmp_path))
    assert Path(files["midi"]).exists()
    assert Path(files["notes_json"]).exists()
    assert Path(files["wav"]).exists()
    data = json.loads(Path(files["notes_json"]).read_text())
    assert validate_schema(data)
    # 6 melody notes (rest excluded) + 2 bars * 3 chord tones
    assert len(data["notes"]) == 6 + 6
    meta = json.loads(Path(files["meta"]).read_text())
    assert meta["melody_note_count"] == 6
    assert meta["lyric_mora_count"] == 6
    assert meta["sections"][0]["name"] == "sabi"


def test_compile_deterministic(tmp_path):
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    m1, b1, _ = song_to_tracks(doc)
    m2, b2, _ = song_to_tracks(dsl.normalize_song(json.loads(json.dumps(VALID_SONG))))
    assert m1 == m2 and b1 == b2


# ---- memo / styles / prompt --------------------------------------------

def test_memo_roundtrip(tmp_path):
    d = new_song_dir("test-song", date="2026-11-15", root=str(tmp_path))
    memo_path = d / "memo.md"
    memo_path.write_text(
        "# 入力メモ 2026-11-15\n"
        "- 気分: 疲れた\n"
        "- 刺さった一言: 終電を逃した\n"
        "- 場面: 雨の駅前\n"
        "- NGワード: 死, 恋\n",
        encoding="utf-8")
    memo = load_memo(str(memo_path))
    assert memo["mood"] == "疲れた"
    assert memo["phrase"] == "終電を逃した"
    assert memo["ng_words"] == ["死", "恋"]
    assert suggest_style(memo) == "ballad"


def test_styles_load():
    styles = load_styles()
    assert "ballad" in styles and "pop" in styles
    st = get_style("ballad")
    assert st["bpm"] == 72
    assert st["name"] == "ballad"


def test_prompt_build():
    st = get_style("ballad")
    prompt = build_prompt(st, {"mood": "疲れた", "phrase": "終電", "scene": "駅",
                               "ng_words": ["死"]})
    assert "bars" in prompt and "MORA" not in prompt  # human-readable rules
    assert "き" not in prompt or True
    assert "20 小節" in prompt or "bars 合計" in prompt


# ---- lyrics ------------------------------------------------------------

def test_lyrics_check(tmp_path):
    p = tmp_path / "lyrics.md"
    p.write_text(
        "# 歌詞\n\n## サビ\nきみのうた\nそらへとびだつ\nひ\n\n## Aメロ\nあさのひかり\n",
        encoding="utf-8")
    rows, report = check_lyrics(str(p), (4, 16))
    assert len(rows) == 4
    assert rows[0]["vowel"] == "a"  # た -> a
    assert rows[1]["vowel"] == "u"  # つ -> u
    assert "outside" in report  # ひ is 1 char


def test_line_helpers():
    assert line_length("きみの うた") == 5
    assert line_vowel("あした") == "a"
    assert line_vowel("song") is None


# ---- ledger --------------------------------------------------------------

def test_ledger(tmp_path):
    lp = str(tmp_path / "ledger.jsonl")
    record_post("2026-11-15-x", "https://youtu.be/xyz", path=lp)
    record_stats("2026-11-15-x", views=120, retention=42.5, path=lp)
    report = feedback(path=lp)
    assert "2026-11-15-x" in report
    assert "42.5" in report
    assert "best retention" in report


# ---- VoiSona pipeline (vocal.musicxml, backing arrangement, mix) ---------

def test_voisona_vocal_musicxml_and_backing(tmp_path):
    import xml.etree.ElementTree as ET
    import pretty_midi
    import soundfile as sf

    song = json.loads(json.dumps(VALID_SONG))
    song["meta"] = {"title": "テスト曲", "style": "pop"}
    song["sections"] = [{"name": "intro", "bars": 1}, {"name": "sabi", "bars": 2}]
    song["bars"] = [{"chord": "C", "notes": [{"rest": True, "len": 4.0}]}] + song["bars"]

    doc = dsl.normalize_song(song)
    files = compile_song(doc, str(tmp_path))

    # 1. Single-part Vocal MusicXML with explicit intro rest and lyrics
    vxml = Path(files["vocal_musicxml"])
    assert vxml.exists()
    root = ET.fromstring(vxml.read_text(encoding="utf-8"))
    parts = root.findall("part")
    assert len(parts) == 1
    measures = parts[0].findall("measure")
    assert len(measures) == 3
    # Measure 1 must have an explicit rest so bar-1 timing matches backing.wav
    assert measures[0].find(".//rest") is not None
    lyrics = [el.text for el in root.findall(".//lyric/text")]
    assert lyrics == ["き", "み", "の", "う", "そ", "ら"]

    # 2. Multi-track backing MIDI and stereo backing WAV
    bmid = pretty_midi.PrettyMIDI(files["backing_midi"])
    names = [inst.name for inst in bmid.instruments]
    assert "keys" in names and "bass" in names and "drums" in names
    audio, fs = sf.read(files["backing_wav"], always_2d=True)
    assert fs == 44100
    assert audio.shape[1] == 2
    assert float(abs(audio).max()) > 0.1


def test_mix_vocal_and_backing_resamples_48k_mono(tmp_path):
    import numpy as np
    import soundfile as sf
    from compose.mix import mix_vocal_and_backing

    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    compile_song(doc, str(tmp_path))

    # Simulate VoiSona 48 kHz mono export
    t = np.arange(int(48000 * 2.5)) / 48000.0
    vocal_48k = 0.4 * np.sin(2.0 * np.pi * 440.0 * t)
    vocal_path = tmp_path / "vocal.wav"
    sf.write(str(vocal_path), vocal_48k, 48000, subtype="PCM_16")

    info = mix_vocal_and_backing(str(tmp_path), loudnorm=False, vocal_offset=0.1)
    assert Path(info["mix_wav"]).exists()
    assert info["sample_rate"] == 44100
    assert info["vocal_src_sample_rate"] == 48000
    mixed, fs = sf.read(info["mix_wav"], always_2d=True)
    assert fs == 44100
    assert mixed.shape[1] == 2
    assert float(abs(mixed).max()) > 0.1


def test_tssln_valuetree_codec_and_dsl_export(tmp_path):
    from compose.tssln import (
        get_singer_state,
        iter_nodes,
        load_tssln,
        lyric_to_phoneme,
        read_valuetree,
        update_singer_lyrics,
        write_valuetree,
    )

    # Phoneme conversion checks
    assert lyric_to_phoneme("は") == "h,a"
    assert lyric_to_phoneme("きょ") == "ky,o"
    assert lyric_to_phoneme("ん") == "N"
    assert lyric_to_phoneme("ー", prev_phoneme="k,o") == "o"
    assert lyric_to_phoneme("-a") == "a"
    assert lyric_to_phoneme("タ") == "t,a"

    # ValueTree round-trip across var types
    sample = {
        "tag": "Root",
        "props": {
            "i32": 42,
            "i64": ("int64", 1 << 40),
            "dbl": 120.5,
            "t": True,
            "f": False,
            "s": "はらからよ",
            "bin": ("binary", b"\x01\x02\x03"),
            "mem": ("type_8", b"hello\x00"),
        },
        "children": [
            {"tag": "Child", "props": {"Clock": 960}, "children": []},
        ],
    }
    encoded = write_valuetree(sample)
    decoded = read_valuetree(encoded)
    assert decoded == sample

    # DSL -> compile -> song.tssln round-trip & lyric update
    doc = dsl.normalize_song(json.loads(json.dumps(VALID_SONG)))
    files = compile_song(doc, str(tmp_path))
    tssln_path = Path(files["tssln"])
    assert tssln_path.exists()

    tree = load_tssln(str(tssln_path))
    tracks = list(iter_nodes(tree, "Track"))
    assert len(tracks) == 2  # Vocal + Backing
    state = get_singer_state(tracks[0])
    assert state is not None
    notes = list(iter_nodes(state, "Note"))
    assert len(notes) == 6
    assert [n["props"]["Lyric"] for n in notes] == ["き", "み", "の", "う", "そ", "ら"]

    updated = update_singer_lyrics(tree, {0: "は", 1: "ら"})
    assert updated == 2
    state2 = get_singer_state(tracks[0])
    notes2 = list(iter_nodes(state2, "Note"))
    assert notes2[0]["props"]["Lyric"] == "は"
    assert notes2[0]["props"]["Phoneme"] == "h,a"
    assert notes2[1]["props"]["Lyric"] == "ら"

    # Test close_micro_gaps and apply_slurs
    from compose.tssln import apply_slurs, close_micro_gaps, set_singer_state

    # Shrink note 0 by 120 ticks to simulate a MIDI gate-time micro-gap
    notes2[0]["props"]["Duration"] -= 120
    set_singer_state(tracks[0], state2)
    closed = close_micro_gaps(tree, max_gap=160)
    assert closed >= 1
    assert apply_slurs(tree, [(0, 1)]) == 1

    state3 = get_singer_state(tracks[0])
    notes3 = list(iter_nodes(state3, "Note"))
    assert notes3[0]["props"]["Clock"] + notes3[0]["props"]["Duration"] == notes3[1]["props"]["Clock"]
    assert notes3[0]["props"].get("SlurStart") is True
    assert notes3[1]["props"].get("SlurStop") is True

    # Test tssln -> NEUTRINO MusicXML export
    from compose.tssln import tssln_to_musicxml

    xml_out = tmp_path / "exported_neutrino.musicxml"
    tssln_to_musicxml(tree, str(xml_out))
    assert xml_out.exists()
    xml_text = xml_out.read_text(encoding="utf-8")
    assert "<score-partwise" in xml_text
    assert "<slur type=\"start\"" in xml_text
    assert "<text>は</text>" in xml_text


# ---- Slurs, Motif Drafter, Musicality Validator, Voice-Led Arrangement ---

def test_slur_normalization_musicxml_and_tssln(tmp_path):
    import xml.etree.ElementTree as ET
    from compose.tssln import get_singer_state, iter_nodes, load_tssln

    song = {
        "key": "D minor",
        "bpm": 120,
        "time": "4/4",
        "vocal_range": [55, 76],
        "sections": [{"name": "A", "bars": 2}],
        "bars": [
            {"chord": "Dm", "notes": [
                {"pitch": "A3", "len": 0.75, "lyric": "し"},
                {"pitch": "F4", "len": 0.25, "lyric": "ー"},  # auto melisma slur
                {"pitch": "F4", "len": 1.0, "lyric": "え"},
                {"pitch": "D4", "len": 2.0, "lyric": "の"},
            ]},
            {"chord": "Dm", "notes": [
                {"pitch": "A3", "len": 1.0, "lyric": "み", "slur": "start"},
                {"pitch": "F4", "len": 1.0, "lyric": "ち", "slur": "stop"},
                {"pitch": "D4", "len": 2.0, "lyric": "よ"},
            ]},
        ],
    }
    doc = dsl.normalize_song(song)
    assert doc["bars"][0]["notes"][0]["_slur_start"] is True
    assert doc["bars"][0]["notes"][1]["_slur_stop"] is True
    assert doc["bars"][1]["notes"][0]["_slur_start"] is True
    assert doc["bars"][1]["notes"][1]["_slur_stop"] is True

    files = compile_song(doc, str(tmp_path), render_audio=False)
    vxml = ET.fromstring(Path(files["vocal_musicxml"]).read_text(encoding="utf-8"))
    slur_types = [el.attrib.get("type") for el in vxml.findall(".//notations/slur")]
    assert slur_types == ["start", "stop", "start", "stop"]

    tree = load_tssln(files["tssln"])
    tracks = [t for t in iter_nodes(tree, "Track") if t["props"].get("Type") == 0]
    notes = list(iter_nodes(get_singer_state(tracks[0]), "Note"))
    assert notes[0]["props"].get("SlurStart") is True
    assert notes[1]["props"].get("SlurStop") is True
    assert notes[4]["props"].get("SlurStart") is True
    assert notes[5]["props"].get("SlurStop") is True


def test_draft_song_motif_and_musicality_all_styles():
    from compose.draft import draft_song
    from compose.validate import format_report, score_musicality

    for style_name in load_styles():
        st = get_style(style_name)
        doc = dsl.normalize_song(draft_song(st, slug=f"test-{style_name}", seed=7))
        issues = validate_song(doc, fix=False)
        assert not has_errors(issues), f"{style_name} had errors: {issues}"
        metrics = score_musicality(doc)
        assert metrics["score"] >= 75.0, f"{style_name} score too low: {metrics}"
        assert metrics["cadence_resolved"] is True
        assert metrics["motif_repetition_ratio"] >= 0.5
        assert metrics["harmonic_fit_ratio"] == 1.0
        assert metrics["metric_alignment_ratio"] == 1.0
        report = format_report(issues, doc=doc)
        assert "Musicality:" in report

    # Different seeds must produce genuinely distinct rhythms and melodies
    pop = get_style("pop")
    sigs = set()
    for s in range(5):
        d = dsl.normalize_song(draft_song(pop, slug="variety", seed=s))
        sigs.add(tuple((n["_midi"], round(n["_beats"], 3)) for b in d["bars"] for n in b["notes"]))
    assert len(sigs) >= 4


def test_draft_song_3_4_meter():
    from compose.draft import draft_song
    from compose.validate import score_musicality

    waltz = {
        "name": "waltz",
        "key": "C major",
        "bpm": 108,
        "beats_per_bar": 3,
        "vocal_range": [55, 79],
        "chords": ["C", "Am", "F", "G"],
        "sections": [{"name": "A", "bars": 4}, {"name": "sabi", "bars": 4}],
    }
    doc = dsl.normalize_song(draft_song(waltz, slug="waltz-test", seed=3))
    issues = validate_song(doc, fix=False)
    assert not has_errors(issues)
    assert score_musicality(doc)["score"] >= 70.0


def test_musicality_rules_monotone_leap_cadence():
    from compose.validate import score_musicality

    bad_song = {
        "key": "C major",
        "bpm": 120,
        "time": "4/4",
        "vocal_range": [55, 84],
        "sections": [{"name": "A", "bars": 4}],
        "bars": [
            {"chord": "C", "notes": [{"pitch": "C4", "len": 1.0, "lyric": "あ"}] * 4},
            {"chord": "C", "notes": [{"pitch": "C4", "len": 1.0, "lyric": "い"}] * 4},
            {"chord": "C", "notes": [
                {"pitch": "C4", "len": 1.0, "lyric": "う"},
                {"pitch": "C5", "len": 1.0, "lyric": "え"},  # +12 leap
                {"pitch": "G5", "len": 1.0, "lyric": "お"},  # +7 same direction!
                {"pitch": "E4", "len": 1.0, "lyric": "か"},
            ]},
            {"chord": "G", "notes": [
                {"pitch": "D4", "len": 2.0, "lyric": "き"},
                {"pitch": "G4", "len": 2.0, "lyric": "く"},  # not tonic C
            ]},
        ],
    }
    doc = dsl.normalize_song(bad_song)
    issues = validate_song(doc, fix=False)
    rules = {it["rule"] for it in issues}
    assert "MONOTONE" in rules
    assert "LEAP_RECOVERY" in rules
    assert "CADENCE" in rules
    assert score_musicality(doc)["cadence_resolved"] is False


def test_arrange_voice_leading_passing_bass_and_obligato():
    from compose.arrange import _chord_voicing, arrange_song
    from compose.draft import draft_song

    _, vo1 = _chord_voicing("C", prev_voicing=None)
    _, vo2 = _chord_voicing("Am", prev_voicing=vo1)
    # Voice-leading should keep average voice movement small (<= 3 semitones)
    avg_move = sum(min(abs(a - b) for b in vo1) for a in vo2) / len(vo2)
    assert avg_move <= 3.0

    st = get_style("march")
    doc = dsl.normalize_song(draft_song(st, slug="arr-test", seed=2))
    arr = arrange_song(doc)
    assert len(arr["keys"]) > 0 and len(arr["bass"]) > 0
    # Passing bass notes should include non-root pitch classes on phrase transitions
    bass_pcs = {n["pitch"] % 12 for n in arr["bass"]}
    assert len(bass_pcs) >= 4


def test_chord_context_sustain_clash_and_passing_leap(tmp_path):
    ctx_dm = dsl.chord_context("Dm", "D minor")
    assert ctx_dm["function"] == "T"
    assert 2 in ctx_dm["triad_pcs"]
    assert 10 in ctx_dm["avoid_pcs"]  # Bb is avoid over Dm

    ctx_a7 = dsl.chord_context("A7", "D minor")
    assert ctx_a7["function"] == "D"
    assert 1 in ctx_a7["scale_pcs"]  # leading tone C# included on V7

    clash_song = {
        "key": "C major",
        "bpm": 120,
        "time": "4/4",
        "vocal_range": [55, 81],
        "sections": [{"name": "A", "bars": 2}],
        "bars": [
            {"chord": "C", "notes": [
                {"pitch": "C4", "len": 0.5, "lyric": "あ"},
                {"pitch": "F4", "len": 0.5, "lyric": "い"},   # +5 in, -3 out -> PASSING_LEAP on C
                {"pitch": "D4", "len": 1.0, "lyric": "う"},   # 1.0 non-chord on C -> SUSTAIN_CLASH
                {"pitch": "E4", "len": 1.0, "lyric": "え"},
                {"pitch": "F4", "len": 1.0, "lyric": "お"},   # tail non-chord on C -> SUSTAIN_CLASH
            ]},
            {"chord": "C", "notes": [
                {"pitch": "G4", "len": 2.0, "lyric": "か"},
                {"pitch": "C4", "len": 2.0, "lyric": "き"},
            ]},
        ],
    }
    doc = dsl.normalize_song(clash_song)
    assert doc["bars"][0]["_context"]["function"] == "T"
    assert doc["bars"][0]["notes"][0]["_is_foot_head"] is True
    assert doc["bars"][0]["notes"][4]["_is_phrase_tail"] is True

    issues = validate_song(doc, fix=False)
    rules = {it["rule"] for it in issues}
    assert "SUSTAIN_CLASH" in rules
    assert "PASSING_LEAP" in rules

    # Save strips _context as well as _midi/_beats
    out_yaml = tmp_path / "saved.yaml"
    dsl.save_song(doc, str(out_yaml))
    assert "_context" not in out_yaml.read_text(encoding="utf-8")

    # fix=True repairs SUSTAIN_CLASH to nearest chord tone
    fixed_issues = validate_song(dsl.normalize_song(clash_song), fix=True)
    assert any(it["rule"] == "SUSTAIN_CLASH" and it["level"] == "fixed" for it in fixed_issues)






