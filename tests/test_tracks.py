"""Stage 12a: multi-track MIDI and the `tracks` subcommand."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import pretty_midi
import soundfile as sf

from mt.tracks import write_tracks_midi

ROOT = Path(__file__).resolve().parent.parent


def _n(p, on, off, prog=0, drum=False, vel=64, **kw):
    d = dict(pitch=p, onset=on, offset=off, velocity=vel, program=prog, is_drum=drum)
    d.update(kw)
    return d


def test_tracks_in_order_and_drum_flag(tmp_path):
    notes = [_n(60, 0.0, 0.5, 40), _n(62, 0.5, 1.0, 40), _n(64, 1.0, 1.5, 40), _n(36, 0.0, 0.1, 0, True),
             _n(55, 0.0, 0.5, 73, instrument="Flute"), _n(57, 0.5, 1.0, 73, instrument="Flute"), _n(50, 0, 1, 10)]
    info = write_tracks_midi(notes, tmp_path / "t.mid")
    assert [(t["program"], t["is_drum"], t["notes"]) for t in info] == [(40, False, 3), (73, False, 2), (0, True, 1), (10, False, 1)]
    assert info[1]["name"] == "Flute" and info[0]["name"] == "Program 40"
    pm = pretty_midi.PrettyMIDI(str(tmp_path / "t.mid"))
    assert [i.is_drum for i in pm.instruments] == [False, False, True, False]
    assert [i.name for i in pm.instruments][:2] == ["Program 40", "Flute"]


def test_velocities_given_and_clipped(tmp_path):
    notes = [_n(60, 0.0, 0.5), _n(62, 0.5, 1.0), _n(64, 1.0, 1.5)]
    info = write_tracks_midi(notes, tmp_path / "t.mid", velocities=[0, 300, 90])
    pm = pretty_midi.PrettyMIDI(str(tmp_path / "t.mid"))
    assert sorted(n.velocity for n in pm.instruments[0].notes) == [1, 90, 127]
    assert info[0]["velocity_median"] == 90
    write_tracks_midi([_n(60, 0, 1, vel=77)], tmp_path / "u.mid")
    assert pretty_midi.PrettyMIDI(str(tmp_path / "u.mid")).instruments[0].notes[0].velocity == 77


def test_times_read_back(tmp_path):
    notes = [_n(60 + i, 0.123 * i + 0.01, 0.123 * i + 0.2) for i in range(10)]
    write_tracks_midi(notes, tmp_path / "t.mid")
    got = sorted(pretty_midi.PrettyMIDI(str(tmp_path / "t.mid")).instruments[0].notes, key=lambda n: n.start)
    assert all(abs(g.start - n["onset"]) < 1e-3 for g, n in zip(got, notes))


def test_no_program_key_gives_one_track_with_program_0(tmp_path):
    notes = [dict(pitch=60, onset=0.0, offset=0.5, velocity=64), dict(pitch=62, onset=0.5, offset=1.0, velocity=64)]
    info = write_tracks_midi(notes, tmp_path / "t.mid")
    assert len(info) == 1 and info[0]["program"] == 0 and not info[0]["is_drum"]


def _wav(path, notes, sr=22050):
    x = np.zeros(int(2.5 * sr))
    for n in notes:
        t = np.arange(int((n["offset"] - n["onset"]) * sr)) / sr
        s = 0.2 * np.sin(2 * np.pi * 440.0 * 2 ** ((n["pitch"] - 69) / 12) * t)
        a = int(n["onset"] * sr)
        x[a:a + len(s)] += s
    sf.write(str(path), x, sr)


def test_tracks_subcommand_with_notes_json_does_not_run_the_backend(tmp_path):
    notes = [_n(60, 0.2, 1.0, 40), _n(67, 0.6, 1.4, 73), _n(36, 0.2, 0.3, 0, True)]
    wav = tmp_path / "a.wav"
    _wav(wav, notes[:2])
    det = tmp_path / "det.json"
    det.write_text(json.dumps({"backend": "x", "audio": "a.wav", "notes": notes}))
    out = tmp_path / "o"
    r = subprocess.run([sys.executable, "-m", "mt.cli", "tracks", str(wav), "-o", str(out), "--backend", "no_such_backend",
                        "--notes-json", str(det)], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (out / "notes.json").exists() and (out / "tracks.mid").exists() and (out / "dynamics.json").exists()
    assert "Running backend" not in r.stdout and "dynamics: measured 2 of 3 notes" in r.stdout
    pm = pretty_midi.PrettyMIDI(str(out / "tracks.mid"))
    drum = [i for i in pm.instruments if i.is_drum][0]
    assert drum.notes[0].velocity == 64  # the drum event keeps the backend's velocity


def _synth_wav():
    wav = ROOT / "out" / "synth" / "test.wav"
    if not wav.exists():
        subprocess.run([sys.executable, "scripts/make_test_wav.py"], cwd=ROOT, check=True, capture_output=True)
    return wav


def test_transcribe_dynamics_option(tmp_path):
    base = [sys.executable, "-m", "mt.cli", "transcribe", str(_synth_wav()), "--backend", "naive", "--bpm", "120"]
    a, b, c = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    for d, extra in ((a, []), (b, ["--dynamics", "backend"]), (c, ["--dynamics", "measure"])):
        r = subprocess.run(base + extra + ["-o", str(d)], cwd=ROOT, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
    assert (a / "out.mid").read_bytes() == (b / "out.mid").read_bytes()
    assert not (a / "dynamics.json").exists() and (c / "dynamics.json").exists()
    na = sum(len(i.notes) for i in pretty_midi.PrettyMIDI(str(a / "out.mid")).instruments)
    nc = sum(len(i.notes) for i in pretty_midi.PrettyMIDI(str(c / "out.mid")).instruments)
    assert na == nc and na > 0


def test_drum_program_above_127_is_written(tmp_path):
    """YourMT3+ reports program 128 for drum events: the MIDI instrument gets program 0 (drums are on the percussion channel)."""
    notes = [_n(36, 0.0, 0.1, 128, True, 64), _n(60, 0.0, 0.5, 0)]
    info = write_tracks_midi(notes, tmp_path / "t.mid")
    assert {(t["program"], t["is_drum"]) for t in info} == {(128, True), (0, False)}
    assert sum(i.is_drum for i in pretty_midi.PrettyMIDI(str(tmp_path / "t.mid")).instruments) == 1


def _clean_inputs(tmp_path):
    notes = [_n(60, 0.2, 1.4, 48, instrument="Strings"), _n(67, 0.6, 1.4, 71, instrument="Reed"), _n(64, 0.3, 1.0, 0, instrument="Piano"),
             _n(60, 0.5, 0.9, 0, instrument="Piano"), _n(36, 0.2, 0.3, 128, True, instrument="Drums")]
    wav = tmp_path / "a.wav"
    _wav(wav, notes[:2])
    det = tmp_path / "det.json"
    det.write_text(json.dumps({"backend": "x", "audio": "a.wav", "notes": notes}))
    return wav, det, notes


def _run_tracks(wav, det, out, *extra):
    return subprocess.run([sys.executable, "-m", "mt.cli", "tracks", str(wav), "-o", str(out), "--notes-json", str(det), *extra],
                          cwd=ROOT, capture_output=True, text=True)


def test_tracks_instruments_option_writes_report_and_only_allowed_programs(tmp_path):
    wav, det, _ = _clean_inputs(tmp_path)
    out = tmp_path / "o"
    r = _run_tracks(wav, det, out, "--instruments", "Strings,Reed")
    assert r.returncode == 0, r.stdout + r.stderr
    d = json.loads((out / "tracks_notes.json").read_text())
    rep = d["clean-up"]
    assert rep["detected"] == 5 and rep["written"] == len(d["notes"]) == 3 and rep["merged"] == 0
    assert rep["instruments"]["drums_dropped"] == 1 and rep["instruments"]["duplicates_dropped"] == 1 and rep["instruments"]["reassigned_context"] == 1
    assert all(1 <= n["velocity"] <= 127 for n in d["notes"])
    assert "instruments:" in r.stdout and "merge:" in r.stdout
    assert len(json.loads((out / "notes.json").read_text())["notes"]) == 5   # notes.json stays the raw detection
    pm = pretty_midi.PrettyMIDI(str(out / "tracks.mid"))
    assert {i.program for i in pm.instruments} == {48, 71} and not any(i.is_drum for i in pm.instruments)
    assert sum(len(i.notes) for i in pm.instruments) == 3


def test_tracks_merge_off_without_instruments_reproduces_stage_12a_bytes(tmp_path):
    from mt.score.dynamics import dynamics_summary, load_mono, measure_levels, velocities_from_levels

    wav, det, _ = _clean_inputs(tmp_path)
    out = tmp_path / "o"
    r = _run_tracks(wav, det, out, "--merge", "off")
    assert r.returncode == 0, r.stdout + r.stderr
    notes = sorted(json.loads(det.read_text())["notes"], key=lambda n: (n["onset"], n["pitch"]))
    x, sr = load_mono(wav)
    vel = velocities_from_levels(measure_levels(x, sr, notes))
    vel = [n["velocity"] if n.get("is_drum") else v for n, v in zip(notes, vel)]
    write_tracks_midi(notes, tmp_path / "ref.mid", velocities=vel)
    assert (out / "tracks.mid").read_bytes() == (tmp_path / "ref.mid").read_bytes()
    rep = json.loads((out / "tracks_notes.json").read_text())["clean-up"]
    assert rep["instruments"] is None and rep["merged"] is None and rep["written"] == 5
    assert "merge:" not in r.stdout and "instruments:" not in r.stdout


# ---- stage 12c: tempo map

BEATS = [0.3, 0.8, 1.3, 1.7, 2.2, 2.8, 3.3, 3.7, 4.2, 4.8, 5.3, 5.7]   # uneven; the first beat is after 0: one beat is prepended (-0.2)


def _tempo_notes():
    return [_n(60, 0.62, 0.9), _n(62, 1.13, 1.3), _n(64, 2.77, 3.1), _n(65, 4.2, 4.6), _n(67, 5.2, 5.3)]


def _meta(path):
    import mido
    mid = mido.MidiFile(str(path))
    tempos = [m for m in mid.tracks[0] if m.type == "set_tempo"]
    sigs = [(sum(m.time for m in mid.tracks[0][:i + 1]), m.numerator, m.denominator) for i, m in enumerate(mid.tracks[0]) if m.type == "time_signature"]
    return mid, tempos, sigs


def test_tempo_map_times_read_back_and_tempo_count(tmp_path):
    from mt.tracks import tempo_summary
    notes = _tempo_notes() + [_n(50, 0.1, 0.25), _n(52, 6.0, 6.3)]   # before the first beat and after the last
    write_tracks_midi(notes, tmp_path / "t.mid", beats=BEATS)
    got = sorted(pretty_midi.PrettyMIDI(str(tmp_path / "t.mid")).instruments[0].notes, key=lambda n: n.start)
    want = sorted(notes, key=lambda n: n["onset"])
    assert len(got) == len(want)
    s = tempo_summary(BEATS, None, notes)
    off = s["offset_seconds"]
    assert abs(off - 0.2) < 1e-9
    assert all(abs(g.start - (w["onset"] + off)) < 0.003 and abs(g.end - (w["offset"] + off)) < 0.003 for g, w in zip(got, want))
    mid, tempos, sigs = _meta(tmp_path / "t.mid")
    with __import__("mido").MidiFile(str(tmp_path / "t.mid")) as m:
        ticks = [sum(x.time for x in m.tracks[0][:i + 1]) for i, x in enumerate(m.tracks[0]) if x.type in ("set_tempo", "time_signature")]
    assert all(t % 480 == 0 for t in ticks)
    assert len(tempos) == s["beats"] > len(BEATS) and mid.ticks_per_beat == 480


def test_tempo_map_meter_from_downbeats(tmp_path):
    from mt.tracks import tempo_summary
    notes = _tempo_notes()
    write_tracks_midi(notes, tmp_path / "a.mid", beats=BEATS, downbeats=BEATS[2:12:3])
    _, _, sigs = _meta(tmp_path / "a.mid")
    assert [(t, n, d) for t, n, d in sigs] == [(0, 3, 4)]
    assert tempo_summary(BEATS, BEATS[2:12:3], notes)["numerator"] == 3 and tempo_summary(BEATS, BEATS[2:12:3], notes)["pickup"] == 0
    write_tracks_midi(notes, tmp_path / "b.mid", beats=BEATS, downbeats=BEATS[1:12:3])
    _, _, sigs = _meta(tmp_path / "b.mid")
    assert sigs == [(0, 2, 4), (960, 3, 4)]   # the switch is at tick 480 * p, p = 2
    s = tempo_summary(BEATS, BEATS[1:12:3], notes)
    assert (s["numerator"], s["pickup"]) == (3, 2)
    write_tracks_midi(notes, tmp_path / "c.mid", beats=BEATS)
    assert _meta(tmp_path / "c.mid")[2] == [(0, 4, 4)]


def test_tempo_map_values_follow_intervals(tmp_path):
    write_tracks_midi(_tempo_notes(), tmp_path / "t.mid", beats=BEATS)
    _, tempos, _ = _meta(tmp_path / "t.mid")
    assert tempos[0].tempo == 500000 and tempos[3].tempo == 400000 and tempos[-1].tempo == tempos[-2].tempo


def test_without_beats_the_bytes_are_those_of_stage_12b(tmp_path):
    notes = _tempo_notes()
    write_tracks_midi(notes, tmp_path / "a.mid")
    write_tracks_midi(notes, tmp_path / "b.mid", beats=None, downbeats=None)
    assert (tmp_path / "a.mid").read_bytes() == (tmp_path / "b.mid").read_bytes()
    pm = pretty_midi.PrettyMIDI(str(tmp_path / "a.mid"))
    assert pm.resolution == 960


def test_sixteenth_pitched_instrument_raises(tmp_path):
    notes = [_n(60, 0, 1, prog) for prog in range(16)]
    with pytest.raises(ValueError):
        write_tracks_midi(notes, tmp_path / "t.mid", beats=BEATS)


def test_cli_add_json_and_beats_json(tmp_path):
    wav, det, _ = _clean_inputs(tmp_path)
    second = tmp_path / "second.json"
    second.write_text(json.dumps({"backend": "y", "audio": "a.wav", "notes": [dict(pitch=72, onset=0.7, offset=1.2, velocity=50, program=0, is_drum=False), dict(pitch=60, onset=0.3, offset=0.8, velocity=50, program=0, is_drum=False)]}))
    bj = tmp_path / "beats.json"
    bj.write_text(json.dumps({"beats": [0.1 + 0.5 * k for k in range(6)], "downbeats": [0.1, 1.6]}))
    out = tmp_path / "o"
    r = _run_tracks(wav, det, out, "--backend", "no_such_backend", "--instruments", "Strings,Reed", "--add-json", str(second), "--beats-json", str(bj))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Running" not in r.stdout and "add:" in r.stdout and "tempo:" in r.stdout
    t = json.loads((out / "tempo.json").read_text())
    assert t["numerator"] == 3 and "beat_backend" in t and t["beats"] >= 6
    d = json.loads((out / "tracks_notes.json").read_text())
    assert d["clean-up"]["added"]["added"] == 1 and d["clean-up"]["added"]["already_present"] == 1
    assert sum(1 for n in d["notes"] if n.get("added_from")) == 1
    pm = pretty_midi.PrettyMIDI(str(out / "tracks.mid"))
    assert sum(len(i.notes) for i in pm.instruments) == len(d["notes"])


def test_first_beat_at_zero_has_no_offset(tmp_path):
    from mt.tracks import tempo_summary
    beats = [0.0, 0.5, 1.0, 1.4, 1.9, 2.5, 3.0]
    notes = [_n(60, 0.62, 0.9), _n(62, 1.13, 1.3), _n(64, 2.77, 3.1)]
    write_tracks_midi(notes, tmp_path / "t.mid", beats=beats)
    assert tempo_summary(beats, None, notes)["offset_seconds"] == 0.0
    got = sorted(pretty_midi.PrettyMIDI(str(tmp_path / "t.mid")).instruments[0].notes, key=lambda n: n.start)
    assert all(abs(g.start - w["onset"]) < 0.003 for g, w in zip(got, notes))


# ---- quantisation of the tempo-map MIDI

def _ticks(path):
    import mido
    out = []
    for tr in mido.MidiFile(str(path)).tracks[1:]:
        t = 0
        for m in tr:
            t += m.time
            if m.type in ("note_on", "note_off"):
                out.append((m.type, t))
    return out


def test_quantize_grid_and_minimum_length(tmp_path):
    beats = [0.5 * k for k in range(12)]
    notes = [_n(60 + i, 0.13 * i + 0.01, 0.13 * i + 0.02) for i in range(20)] + [_n(40, 1.0, 1.0001)]
    write_tracks_midi(notes, tmp_path / "q.mid", beats=beats, quantize=4)
    ticks = _ticks(tmp_path / "q.mid")
    assert ticks and all(t % 120 == 0 for _, t in ticks)
    import mido
    for tr in mido.MidiFile(str(tmp_path / "q.mid")).tracks[1:]:
        t, on = 0, {}
        for m in tr:
            t += m.time
            if m.type == "note_on":
                on[m.note] = t
            elif m.type == "note_off":
                assert t - on[m.note] >= 120


def test_quantize_short_note_at_tick_115(tmp_path):
    # beats every 0.5 s from 0: 480 ticks = 0.5 s, so tick 115 = 0.1198 s and 10 ticks = 0.0104 s
    beats = [0.5 * k for k in range(6)]
    on = 115 / 480 * 0.5
    write_tracks_midi([_n(60, on, on + 10 / 480 * 0.5)], tmp_path / "q.mid", beats=beats, quantize=4)
    from_ticks = _ticks(tmp_path / "q.mid")
    assert from_ticks == [("note_on", 120), ("note_off", 240)]


def test_quantize_errors_and_unquantized_bytes_unchanged(tmp_path):
    beats = [0.5 * k for k in range(6)]
    notes = _tempo_notes()[:2]
    with pytest.raises(ValueError):
        write_tracks_midi(notes, tmp_path / "a.mid", quantize=4)
    for bad in (7, 0, -4, 2.0, True):
        with pytest.raises(ValueError):
            write_tracks_midi(notes, tmp_path / "a.mid", beats=beats, quantize=bad)
    write_tracks_midi(notes, tmp_path / "x.mid", beats=beats)
    write_tracks_midi(notes, tmp_path / "y.mid", beats=beats, quantize=None)
    assert (tmp_path / "x.mid").read_bytes() == (tmp_path / "y.mid").read_bytes()


def test_cli_quantize_needs_beats(tmp_path):
    wav, det, _ = _clean_inputs(tmp_path)
    r = _run_tracks(wav, det, tmp_path / "o", "--quantize", "4")
    assert r.returncode != 0 and "--quantize needs" in r.stdout + r.stderr
    bj = tmp_path / "beats.json"
    bj.write_text(json.dumps({"beats": [0.1 + 0.5 * k for k in range(6)], "downbeats": [0.1]}))
    r = _run_tracks(wav, det, tmp_path / "p", "--beats-json", str(bj), "--quantize", "4")
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads((tmp_path / "p" / "tempo.json").read_text())["quantize"] == 4 and "1/4 beat" in r.stdout


# --- stage 12e: tracks per instrument name, score order ---

def test_same_program_different_names_are_two_tracks_and_score_order(tmp_path):
    def s(p, on, name, prog=40, **kw):
        return _n(p, on, on + 0.4, prog, instrument=name, **kw)

    notes = ([s(80, i, "Violin I") for i in range(3)] + [s(70, i, "Violin II") for i in range(2)] + [s(48, 0, "Cello", 42), s(36, 0, "Contrabass", 43)]
             + [s(72, 0, "Reed", 64), s(60, 1, "Reed", 64), s(84, 0, "Pipe", 72)] + [_n(36, 0, 0.1, 0, True, instrument="Drums")]
             + [s(55, i, "Harp", 46) for i in range(5)])
    count = write_tracks_midi(notes, tmp_path / "c.mid")
    assert [(t["name"], t["notes"]) for t in count][:3] == [("Harp", 5), ("Violin I", 3), ("Violin II", 2)]
    score = write_tracks_midi(notes, tmp_path / "s.mid", order="score")
    assert [t["name"] for t in score] == ["Pipe", "Reed", "Harp", "Violin I", "Violin II", "Cello", "Contrabass", "Drums"]
    pm = pretty_midi.PrettyMIDI(str(tmp_path / "s.mid"))
    assert [i.name for i in pm.instruments] == [t["name"] for t in score]
    beats = [0.5 * k for k in range(12)]
    score_t = write_tracks_midi(notes, tmp_path / "st.mid", beats=beats, order="score")
    assert [t["name"] for t in score_t] == [t["name"] for t in score]
    with pytest.raises(ValueError):
        write_tracks_midi(notes, tmp_path / "x.mid", order="alpha")
