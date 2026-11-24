import xml.etree.ElementTree as ET

import pretty_midi
import pytest

from mt.score.check import check_musicxml
from mt.score.write import spell, write_midi, write_musicxml
from tests.score_helpers import make_doc, random_doc, scale_doc


def roundtrip(doc, tmp_path, name="o.musicxml"):
    p = tmp_path / name
    write_musicxml(doc, p)
    problems = check_musicxml(p, doc)
    assert problems == []
    root = ET.parse(p).getroot()
    n_notes = [n for n in root.iter("note") if n.find("rest") is None]
    assert len(n_notes) > 0
    return p, root, n_notes


def test_scale(tmp_path):
    _, root, notes = roundtrip(scale_doc(), tmp_path)
    assert len(notes) == 8
    # music21 writes a StaffGroup of two PartStaffs as ONE piano <part> with two staves
    assert len(root.findall("part")) == 1
    assert root.find(".//staves").text == "2"
    assert [(c.get("number"), c.findtext("sign")) for c in root.iter("clef")] == [("1", "G"), ("2", "F")]


def test_barline_crossing_tie(tmp_path):
    doc = make_doc([(60, 36, 24, 1)])  # starts on beat 4 of bar 1, ends in bar 2
    _, root, notes = roundtrip(doc, tmp_path)
    ties = [t.get("type") for n in notes for t in n.findall("tie")]
    assert sorted(ties) == ["start", "stop"]


def test_triplet(tmp_path):
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 12, 1)])
    _, root, _ = roundtrip(doc, tmp_path)
    assert root.find(".//time-modification") is not None


def test_pickup(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1), (64, 24, 12, 1), (65, 36, 12, 1), (67, 48, 12, 1)],
                   first_downbeat=3)
    p, root, notes = roundtrip(doc, tmp_path)
    first = root.find("part").find("measure")
    # first measure: one beat of rest ahead of the three pickup beats
    assert first.find("note").find("rest") is not None
    assert first.find("note").findtext("duration") == str(first.find("attributes").findtext("divisions"))
    assert len(root.find("part").findall("measure")) == 2


def test_chords_both_staves(tmp_path):
    doc = make_doc([(48, 0, 24, 2), (55, 0, 24, 2), (64, 0, 12, 1), (67, 0, 12, 1), (72, 0, 12, 1),
                    (64, 12, 12, 1), (50, 24, 12, 2), (57, 24, 12, 2)])
    roundtrip(doc, tmp_path)


@pytest.mark.parametrize("ts", [(3, 4), (2, 4)])
def test_other_meters(tmp_path, ts):
    doc = make_doc([(60 + i, 12 * i, 12 + 6 * (i % 2), 1) for i in range(9)] + [(40, 5 * 12, 30, 2)],
                   time_signature=ts)
    roundtrip(doc, tmp_path)


def test_key_spelling(tmp_path):
    assert spell(63, -3)[:2] == ("E", -1)
    assert spell(63, 4)[:2] == ("D", 1)
    assert spell(71, -6) == ("C", -1, 5)   # Cb5
    assert spell(65, 6) == ("E", 1, 4)     # E#4
    assert spell(64, -7) == ("F", -1, 4)   # Fb4
    for kf, step, alter in [(-3, "E", "-1"), (4, "D", "1")]:
        doc = make_doc([(63, 0, 12, 1)], key_fifths=kf)
        _, root, notes = roundtrip(doc, tmp_path, f"k{kf}.musicxml")
        p = notes[0].find("pitch")
        assert p.findtext("step") == step and p.findtext("alter") == alter
        assert root.find(".//key/fifths").text == str(kf)


@pytest.mark.parametrize("kf", [-7, -6, 6, 7])
def test_extreme_keys_all_pitch_classes(tmp_path, kf):
    doc = make_doc([(60 + i, 12 * i, 12, 1) for i in range(12)], key_fifths=kf)
    roundtrip(doc, tmp_path)


def test_random_300(tmp_path):
    doc = random_doc()
    assert len(doc["notes"]) == 300
    roundtrip(doc, tmp_path)


def test_empty_score(tmp_path):
    doc = make_doc([])
    p = tmp_path / "e.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []


def test_midi(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (40, 12, 24, 2)])
    doc["beats"] = [0.5 * i for i in range(4)]
    p = tmp_path / "o.mid"
    write_midi(doc, p, velocities={0: 100})
    pm = pretty_midi.PrettyMIDI(str(p))
    assert [i.name for i in pm.instruments] == ["Right", "Left"]
    right, left = pm.instruments
    assert right.notes[0].pitch == 60 and right.notes[0].velocity == 100
    assert left.notes[0].velocity == 80
    assert right.notes[0].end == pytest.approx(0.5, abs=1e-3)
    assert left.notes[0].start == pytest.approx(0.5, abs=1e-3) and left.notes[0].end == pytest.approx(1.5, abs=1e-3)
    assert pm.estimate_tempi()[0].size >= 0
    assert pm.get_tempo_changes()[1][0] == pytest.approx(120.0, abs=0.1)


# ---- two voices per staff (stage 6b) ----

import re
import shutil
from pathlib import Path

from tests.score_helpers import two_voice_doc


def _normalised(path):
    """MusicXML text without the encoding date and music21's random part ids (the only run-to-run differences)."""
    t = Path(path).read_text(encoding="utf-8")
    t = re.sub(r"<encoding-date>[^<]*</encoding-date>", "<encoding-date/>", t)
    return re.sub(r'(id=")P[0-9a-f]{32}', r"\1PX", t)


def test_voice_one_keys_do_not_change_the_output(tmp_path):
    doc = random_doc()
    voiced = {**doc, "notes": [{**n, "voice": 1} for n in doc["notes"]]}
    write_musicxml(doc, tmp_path / "a.musicxml")
    write_musicxml(voiced, tmp_path / "b.musicxml")
    assert _normalised(tmp_path / "a.musicxml") == _normalised(tmp_path / "b.musicxml")


@pytest.mark.parametrize("slug", [
    "Chopin__Polonaises__53__Chon08M",
    "Beethoven__Piano_Sonatas__12-1__Kleisen05M",
    "Schumann__Toccata__DupreeF13M",
])
def test_cached_scores_without_voice_two_are_byte_identical(tmp_path, slug):
    from mt.score.model import load_score

    d = Path(__file__).resolve().parent.parent / "out/score/asap_dev/gt/ours_default" / slug
    if not (d / "out.musicxml").exists():
        pytest.skip(f"{d} not present")
    write_musicxml(load_score(d / "score.json"), tmp_path / "o.musicxml")
    assert _normalised(tmp_path / "o.musicxml") == _normalised(d / "out.musicxml")


@pytest.mark.parametrize("ts", [(4, 4), (3, 4)])
def test_two_voices_round_trip_with_musescore(tmp_path, ts):
    doc = two_voice_doc(ts)
    p = tmp_path / "v.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=shutil.which("mscore") is not None) == []


def test_voice_two_is_written_only_where_it_sounds_and_stems_follow_the_voices(tmp_path):
    from music21 import converter, stream

    doc = two_voice_doc((4, 4))
    p = tmp_path / "v.musicxml"
    write_musicxml(doc, p)
    sc = converter.parse(str(p))
    upper, lower = sc.parts
    two = lambda part: [m.number for m in part.getElementsByClass(stream.Measure) if len(m.voices) == 2]
    # staff 1: bars 2, 3, 4 (tied into), 5 and 6 (0-based 1..5); staff 2: bars 1, 3, 5 (bass), 6 (second half) and 7 (tied into)
    assert two(upper) == [2, 3, 4, 5, 6]
    assert two(lower) == [1, 3, 5, 6, 7]
    for part in (upper, lower):
        for m in part.getElementsByClass(stream.Measure):
            if len(m.voices) == 2:
                for v, want in zip(sorted(m.voices, key=lambda v: int(v.id)), ("up", "down")):
                    for el in v.notes:
                        stems = {n.stemDirection for n in (el.notes if hasattr(el, "notes") and el.isChord else [el])}
                        assert want in stems
    # voice 2 starting mid-measure (bar 3, second half) is completed with a leading rest
    m3 = [m for m in upper.getElementsByClass(stream.Measure) if m.number == 3][0]
    v2 = sorted(m3.voices, key=lambda v: int(v.id))[1]
    assert v2.notesAndRests[0].isRest and v2.notesAndRests[0].quarterLength == 2


def test_voice_two_triplet_beat_and_tie_across_barline(tmp_path):
    doc = two_voice_doc((4, 4))
    p = tmp_path / "v.musicxml"
    write_musicxml(doc, p)
    root = ET.parse(p).getroot()
    assert root.find(".//time-modification") is not None  # the triplet beat of voice 2 in bar 6
    ties = [t.get("type") for n in root.iter("note") for t in n.findall("tie")]
    assert ties.count("start") == ties.count("stop") >= 2  # staff 1 voice 2 (bar 4 -> 5) and staff 2 voice 2 (bar 6 -> 7)


def test_midi_ignores_voices_and_writes_every_note_with_its_own_duration(tmp_path):
    # two voice-1 notes of one chord keep their own lengths in MIDI (the MusicXML flattens them), and
    # a voice-2 note that overlaps voice 1 is written in full
    doc = make_doc([(60, 0, 24, 1, 1), (64, 0, 12, 1, 1), (50, 0, 6, 1, 2), (52, 6, 6, 1, 2), (40, 0, 48, 2, 2)])
    doc["beats"] = [0.5 * i for i in range(6)]
    p = tmp_path / "v.mid"
    write_midi(doc, p)
    right, left = pretty_midi.PrettyMIDI(str(p)).instruments
    got = sorted((n.pitch, round(n.start, 3), round(n.end, 3)) for n in right.notes + left.notes)
    tick = 0.5 / 12
    want = sorted((n["pitch"], round(n["onset_tick"] * tick, 3), round((n["onset_tick"] + n["dur_tick"]) * tick, 3))
                  for n in doc["notes"])
    assert got == want


# ---- stage 8a: MIDI time signature, tempo in quarters, performed tempo map ----

def _old_write_midi(doc, path, velocities=None):
    """The writer before stage 8a (constant tempo, no time signature), kept here as the reference."""
    from mt.score.model import TICKS_PER_BEAT
    from mt.score.write import _median_interval

    interval = _median_interval(doc)
    pm = pretty_midi.PrettyMIDI(initial_tempo=60.0 / interval)
    right, left = pretty_midi.Instrument(program=0, name="Right"), pretty_midi.Instrument(program=0, name="Left")
    for n in doc["notes"]:
        vel = 80 if velocities is None or n["src"] not in velocities else max(1, min(127, int(velocities[n["src"]])))
        (right if n["staff"] == 1 else left).notes.append(pretty_midi.Note(
            velocity=vel, pitch=n["pitch"], start=n["onset_tick"] * interval / TICKS_PER_BEAT,
            end=(n["onset_tick"] + n["dur_tick"]) * interval / TICKS_PER_BEAT))
    pm.instruments += [right, left]
    pm.write(str(path))


def test_midi_simple_meter_note_times_equal_old_writer_and_time_signature_is_new(tmp_path):
    import mido

    doc = make_doc([(60, 0, 12, 1), (64, 6, 6, 1), (40, 12, 24, 2), (43, 36, 9, 2), (67, 51, 3, 1)], time_signature=(3, 4))
    doc["beats"] = [0.5 + 0.47 * i + 0.01 * (i % 2) for i in range(8)]
    new, old = tmp_path / "new.mid", tmp_path / "old.mid"
    write_midi(doc, new, velocities={0: 100})
    _old_write_midi(doc, old, velocities={0: 100})
    a, b = pretty_midi.PrettyMIDI(str(new)), pretty_midi.PrettyMIDI(str(old))
    for x, y in zip(a.instruments, b.instruments):
        assert [(n.pitch, n.velocity, n.start, n.end) for n in x.notes] == [(n.pitch, n.velocity, n.start, n.end) for n in y.notes]
    assert a.get_tempo_changes()[1].tolist() == b.get_tempo_changes()[1].tolist()
    assert [(t.numerator, t.denominator) for t in a.time_signature_changes] == [(3, 4)]
    ma, mb = mido.MidiFile(str(new)), mido.MidiFile(str(old))
    old_ts = [(x.numerator, x.denominator) for x in mb.tracks[0] if x.type == "time_signature"]
    assert old_ts == [(4, 4)]  # the old writer wrote pretty_midi's default 4/4
    assert [(x.numerator, x.denominator) for x in ma.tracks[0] if x.type == "time_signature"] == [(3, 4)]
    strip = lambda m: [[x for x in tr if not (x.is_meta and x.type == "time_signature")] for tr in m.tracks]
    assert [[str(x) for x in tr] for tr in strip(ma)[1:]] == [[str(x) for x in tr] for tr in strip(mb)[1:]]
    assert [str(x) for x in strip(ma)[0]] == [str(x) for x in strip(mb)[0]]  # the tempo map is the same as before


def test_midi_compound_meter_reads_back_as_six_eight(tmp_path):
    import mido

    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (48, 12, 12, 2)], time_signature=(6, 8), n_beats=6)
    doc["beats"] = [0.9 * i for i in range(6)]  # dotted quarter = 0.9 s -> quarter 0.6 s -> 100 BPM
    p = tmp_path / "c.mid"
    write_midi(doc, p)
    pm = pretty_midi.PrettyMIDI(str(p))
    assert [(t.numerator, t.denominator) for t in pm.time_signature_changes] == [(6, 8)]
    assert pm.get_tempo_changes()[1][0] == pytest.approx(100.0, abs=0.01)
    mid = mido.MidiFile(str(p))
    first = [n for tr in mid.tracks for n in tr if n.type == "note_on" and n.velocity]
    eighth_ticks = mid.ticks_per_beat // 2
    starts = []
    t = 0
    for m in mid.tracks[1]:
        t += m.time
        if m.type == "note_on" and m.velocity:
            starts.append(t)
    assert starts[:3] == [0, eighth_ticks, 2 * eighth_ticks] and first
    if shutil.which("mscore"):
        import subprocess

        out = tmp_path / "c.musicxml"
        subprocess.run(["mscore", "-o", str(out), str(p)], check=True, capture_output=True, timeout=120)
        xml = out.read_text()
        assert "<beats>6</beats>" in xml and "<beat-type>8</beat-type>" in xml


def test_midi_performed_tempo_follows_the_beats(tmp_path):
    import numpy as np

    rng = np.random.default_rng(0)
    ibi = 0.5 * (1 + 0.3 * np.sin(np.arange(40) / 4.0))  # speeds up and slows down
    beats = [2.0 + float(x) for x in np.concatenate([[0.0], np.cumsum(ibi)])]
    notes = [(60 + k % 12, 12 * k + off, ln, 1) for k in range(len(beats) - 1) for off, ln in ((0, 6), (6, 6))]
    doc = make_doc(notes, n_beats=len(beats))
    doc["beats"] = beats
    p_const, p_perf = tmp_path / "c.mid", tmp_path / "p.mid"
    write_midi(doc, p_const)
    write_midi(doc, p_perf, tempo="performed")
    const = pretty_midi.PrettyMIDI(str(p_const))
    perf = pretty_midi.PrettyMIDI(str(p_perf))
    assert len(perf.get_tempo_changes()[1]) > 30 and len(const.get_tempo_changes()[1]) == 1
    # note ticks (musical positions) identical
    ticks = lambda pm: [pm.time_to_tick(n.start) for i in pm.instruments for n in i.notes]
    assert ticks(const) == ticks(perf)
    # sounding time of each note-on = time interpolated from the beats
    b = np.asarray(beats) - beats[0]
    for n, (pitch, onset_tick, _, _) in zip(perf.instruments[0].notes, sorted(notes, key=lambda t: (t[1], t[0]))):
        want = np.interp(onset_tick / 12.0, np.arange(len(b)), b)
        assert n.start == pytest.approx(want, abs=0.005)
    assert abs(perf.get_end_time() - (beats[-1] - beats[0])) < 0.1
    with pytest.raises(ValueError):
        write_midi(doc, tmp_path / "x.mid", tempo="nope")
