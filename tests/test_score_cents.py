"""Stage 10a: pitch of each note in cents, tuning summary, quarter-tone accidentals, MIDI pitch bend.

Audio is synthesised inside the tests (decaying harmonic tones); each case takes a few seconds at most."""

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import mido
import numpy as np
import pytest

from mt.score.cents import (
    BEND_THRESHOLD, QUARTER_THRESHOLD, bend_value, blocked_partials, measure_cents, quarter_steps, summary_for_doc,
    tuning_markdown, tuning_summary,
)
from mt.score.check import check_musicxml
from mt.score.from_musicxml import read_musicxml
from mt.score.model import load_score, save_score, validate_score
from mt.score.pipeline import make_score
from mt.score.write import write_midi, write_musicxml
from tests.score_helpers import make_doc

SR = 44100
ROOT = Path(__file__).resolve().parent.parent


# ---- synthesis ----

def tone(pitch, cents, dur, decay=4.0, nharm=6, amp=1.0, B=0.0, sr=SR):
    t = np.arange(int(round(dur * sr))) / sr
    f = 440.0 * 2.0 ** ((pitch - 69 + cents / 100.0) / 12.0)
    x = np.zeros_like(t)
    for h in range(1, nharm + 1):
        x += (1.0 / h) * np.sin(2 * np.pi * h * f * np.sqrt(1 + B * h * h) * t + 0.7 * h)
    return amp * x * np.exp(-decay * t)


def render(events, total, sr=SR):
    """events: (pitch, cents, onset, tone length[, amp]); returns (samples, notes) with offset = onset + tone length."""
    x = np.zeros(int(round(total * sr)))
    notes = []
    for ev in events:
        p, c, on, ln = ev[:4]
        amp = ev[4] if len(ev) > 4 else 1.0
        s = tone(p, c, ln, amp=amp, sr=sr)
        a = int(round(on * sr))
        x[a:a + len(s)] += s[:len(x) - a]
        notes.append({"pitch": p, "onset": on, "offset": on + ln})
    return x, notes


# ---- measurement ----

def test_clean_tones_singles_and_chords_are_measured_within_one_cent():
    rng = np.random.default_rng(3)
    events = []
    t = 0.2
    for p in (45, 50, 57, 60, 64, 69, 72, 79, 88):  # singles
        events.append((p, float(rng.uniform(-50, 50)), t, 0.6))
        t += 0.8
    for chord in ((57, 61, 64), (60, 64, 67, 70), (57, 62, 66)):  # chords, every tone detuned on its own
        for p in chord:
            events.append((p, float(rng.uniform(-50, 50)), t, 0.6))
        t += 0.8
    x, notes = render(events, t + 0.8)
    got = measure_cents(x, SR, notes)
    assert all(g is not None for g in got), [(n["pitch"], g) for n, g in zip(notes, got)]
    err = [abs(g - e[1]) for g, e in zip(got, events)]
    assert max(err) < 1.0, err


def test_blocked_partial_table():
    assert blocked_partials(60, []) == set()
    assert blocked_partials(60, [61]) == {1, 2, 3}  # a semitone neighbour: partial k of it is within 100 cents of partial k of the note
    assert blocked_partials(60, [60]) == {1, 2, 3}  # the same pitch
    assert blocked_partials(60, [36]) == {1}  # two octaves below: its 4th partial is on the note's 1st
    assert blocked_partials(60, [48]) == {1, 2, 3}  # one octave below: 2nd, 4th and 6th partials
    assert blocked_partials(60, [72]) == {2}  # one octave above: its 1st is on the 2nd
    assert blocked_partials(60, [67]) == {3}  # a fifth above: its 2nd (1902 cents) is on the 3rd
    assert blocked_partials(60, [64]) == set()


def test_semitone_neighbour_blocks_every_partial():
    x, notes = render([(60, 20.0, 0.2, 0.8), (61, -10.0, 0.2, 0.8)], 1.5)
    got = measure_cents(x, SR, notes)
    assert got == [None, None]


def test_octave_below_blocks_all_three_partials():
    x, notes = render([(60, 20.0, 0.2, 0.8), (48, -10.0, 0.2, 0.8)], 1.5)
    got = measure_cents(x, SR, notes)
    assert got[0] is None
    assert got[1] is None or abs(got[1] + 10.0) < 1.0  # the lower note: its partials 1..3 are not blocked by the upper one


def test_blocked_partial_is_skipped_and_the_next_one_is_used():
    # stage 10b: with partial 1 blocked, partials 2 and 3 agree and give the value. Note 84 (+10 cents) with a loud note 60 (-30 cents) two octaves below: the 4th partial of 60 sits on partial 1 of 84 and would win the peak search
    x, notes = render([(84, 10.0, 0.2, 0.8, 1.0), (60, -30.0, 0.2, 0.8, 8.0)], 1.5)
    assert blocked_partials(84, [60]) == {1}
    got = measure_cents(x, SR, notes)
    assert got[0] is not None and abs(got[0] - 10.0) < 1.0
    # without the second note in the list nothing is blocked: the contaminated first partial (-30 cents) contradicts partial 2 (+10), so since
    # stage 10b the note is not measured (stage 10a returned the wrong value there)
    assert measure_cents(x, SR, notes[:1])[0] is None


def test_pedal_extends_the_blocking_of_a_released_note():
    # the neighbour 61 is released before the window but the pedal keeps it sounding
    x, notes = render([(61, 0.0, 0.0, 0.1), (60, 20.0, 0.3, 0.6)], 1.2)
    assert measure_cents(x, SR, notes)[1] is not None
    got = measure_cents(x, SR, notes, pedal=[{"onset": 0.0, "offset": 1.0}])
    assert got[1] is None


def test_short_note_is_not_measured_and_the_window_stops_at_the_next_same_pitch_onset():
    x, notes = render([(60, 20.0, 0.2, 0.15), (60, -20.0, 0.35, 0.8)], 1.5)
    got = measure_cents(x, SR, notes)
    assert got[0] is None  # the next onset of the same pitch comes after 0.15 s: window 0.11 s < 0.12 s
    assert got[1] is not None and abs(got[1] + 20.0) < 1.0
    # window cut at the next same-pitch onset, 0.25 s after the first one: the second tone must not leak in
    x, notes = render([(60, 30.0, 0.2, 0.25, 1.0), (60, -30.0, 0.45, 0.8, 4.0)], 1.8)
    got = measure_cents(x, SR, notes)
    assert got[0] is not None and abs(got[0] - 30.0) < 1.0, got
    # audio ends 0.15 s after the onset
    x, notes = render([(60, 20.0, 0.2, 0.15)], 0.35)
    assert measure_cents(x, SR, notes) == [None]
    x, notes = render([(60, 20.0, 0.2, 0.4)], 0.62)
    assert measure_cents(x, SR, notes)[0] is not None  # 0.42 s of audio after the onset: the window (0.04 s .. 0.34 s) fits


def test_silence_and_noise_give_none():
    notes = [{"pitch": p, "onset": 0.2 + 0.6 * i, "offset": 0.7 + 0.6 * i} for i, p in enumerate((45, 57, 60, 69, 76, 84))]
    assert measure_cents(np.zeros(SR * 5), SR, notes) == [None] * len(notes)
    for seed in range(3):
        noise = np.random.default_rng(seed).standard_normal(SR * 5)
        assert measure_cents(noise, SR, notes) == [None] * len(notes), seed


def test_output_has_one_entry_per_note_in_input_order():
    x, notes = render([(64, 10.0, 1.2, 0.6), (60, -10.0, 0.2, 0.6)], 2.2)  # given out of onset order
    got = measure_cents(x, SR, notes)
    assert abs(got[0] - 10.0) < 1.0 and abs(got[1] + 10.0) < 1.0
    assert measure_cents(x, SR, []) == []


# ---- tuning summary ----

def test_tuning_summary_of_a_shifted_set_returns_the_shift():
    notes, cents = [], []
    for i in range(120):
        p = 48 + (i % 12)
        notes.append({"pitch": p, "onset": float(i), "offset": i + 0.5})
        cents.append(12.0 + (-4.0 + 8.0 * ((i * 7) % 11) / 10.0))  # symmetric around +12
    cents[5] = None
    s = tuning_summary(notes, cents)
    assert s["offset_cents"] == pytest.approx(12.0, abs=0.5)
    assert s["a4_hz"] == pytest.approx(440.0 * 2 ** (12.0 / 1200.0), rel=1e-4)
    assert s["measured"] == 119 and s["notes"] == 120
    assert 0.0 < s["spread_50"] <= s["spread_90"] <= 4.5
    assert set(s["per_key"]) == set(range(48, 60))
    assert all(v["count"] >= 5 for v in s["per_key"].values())
    assert "per_key" not in summary_for_doc(s)
    assert "| C3 |" in tuning_markdown(s)


def test_tuning_summary_few_notes_and_rare_keys():
    notes = [{"pitch": 60, "onset": float(i), "offset": i + 0.5} for i in range(19)]
    s = tuning_summary(notes, [30.0] * 19)
    assert s["offset_cents"] == 0.0 and s["measured"] == 19 and s["per_key"][60]["count"] == 19
    notes.append({"pitch": 61, "onset": 20.0, "offset": 20.5})
    s = tuning_summary(notes, [30.0] * 19 + [30.0])
    assert s["offset_cents"] == 30.0 and 61 not in s["per_key"]  # a key with fewer than 5 measured notes has no row
    s = tuning_summary([], [])
    assert s["offset_cents"] == 0.0 and s["measured"] == 0 and s["spread_50"] == 0.0 and s["per_key"] == {}


# ---- score document ----

def _line(cents_list, pitches=None):
    pitches = pitches or [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79][:len(cents_list)]
    notes = [{"pitch": p, "onset": 0.5 * i, "offset": 0.5 * i + 0.45, "velocity": 80} for i, p in enumerate(pitches)]
    bi = {"beats": [0.5 * i for i in range(len(notes) + 2)], "downbeats": [0.0, 2.0, 4.0, 6.0]}
    return notes, bi


def test_make_score_stores_cents_by_src_and_tuning():
    notes, bi = _line([0] * 6)
    notes = list(reversed(notes))  # input not in onset order: cents are aligned with the input as given
    cents = [None, 31.0, 0.0, -30.0, 12.5, 0.0]
    doc = make_score(notes, bi, hands="fixed", cents=cents)
    by_pitch = {n["pitch"]: n for n in doc["notes"]}
    for note, c in zip(notes, cents):
        if c is None:
            assert "cents" not in by_pitch[note["pitch"]]
        else:
            assert by_pitch[note["pitch"]]["cents"] == c
    assert doc["tuning"]["measured"] == 5 and doc["tuning"]["notes"] == 6 and doc["tuning"]["offset_cents"] == 0.0
    assert "per_key" not in doc["tuning"]
    validate_score(doc)
    with pytest.raises(ValueError):
        make_score(notes, bi, hands="fixed", cents=[0.0])


def test_make_score_without_cents_has_neither_key():
    notes, bi = _line([0] * 4)
    doc = make_score(notes, bi, hands="fixed")
    assert "tuning" not in doc and all("cents" not in n for n in doc["notes"])
    assert make_score(notes, bi, hands="fixed", cents=None) == doc


def test_validate_score_checks_cents_and_tuning(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (64, 12, 12, 1)])
    doc["notes"][0]["cents"] = 70.0
    doc["notes"][1]["cents"] = -12
    doc["tuning"] = {"offset_cents": -1.1, "a4_hz": 439.7, "measured": 2, "notes": 2, "spread_50": 0.1, "spread_90": 0.2}
    validate_score(doc)
    save_score(doc, tmp_path / "d.json")
    assert load_score(tmp_path / "d.json") == doc
    for bad in (70.5, -71.0, "3", None, True, float("nan"), float("inf")):
        d = json.loads(json.dumps(doc, allow_nan=True))
        d["notes"][0]["cents"] = bad
        with pytest.raises(ValueError, match="cents"):
            validate_score(d)
    for bad in ({"a4_hz": 440.0}, {"offset_cents": "x"}, {"offset_cents": 0.0, "measured": -1}, [1]):
        d = json.loads(json.dumps(doc))
        d["tuning"] = bad
        with pytest.raises(ValueError, match="tuning"):
            validate_score(d)


# ---- quarter-tone accidentals in the MusicXML ----

def test_quarter_steps_use_the_deviation_from_the_offset():
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1), (64, 24, 12, 1), (65, 36, 12, 1), (67, 48, 12, 1)])
    for n, c in zip(doc["notes"], (10.0, 35.0, -15.0, None, 9.9)):
        if c is not None:
            n["cents"] = c
    assert quarter_steps(doc) == {1: 1}  # no tuning key: the offset is 0
    doc["tuning"] = {"offset_cents": 10.0}  # deviations 0, 25, -25, -, -0.1
    assert quarter_steps(doc) == {1: 1, 2: -1}
    assert QUARTER_THRESHOLD == 25.0


def _written(path):
    return [(n.pitch.step, n.pitch.alter, n.pitch.octave) for n in __import__("music21").converter.parse(str(path)).recurse().notes]


def test_quarter_tone_line_alters_exactly_the_quarter_notes_and_round_trips(tmp_path):
    truth = [0, 0, 44, 0, -44, 0, 12, -12, 31, 0, -31, 0]
    pitches = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79]
    events = [(p, c, 0.5 * i + 0.1, 0.45) for i, (p, c) in enumerate(zip(pitches, truth))]
    x, notes = render(events, 0.5 * len(truth) + 0.8)
    notes = [{**n, "velocity": 80} for n in notes]
    cents = measure_cents(x, SR, notes)
    assert all(c is not None for c in cents)
    bi = {"beats": [0.1 + 0.5 * i for i in range(len(notes) + 2)], "downbeats": [0.1, 2.1, 4.1, 6.1]}
    doc = make_score(notes, bi, hands="fixed", cents=cents)
    assert doc["tuning"]["offset_cents"] == 0.0  # fewer than 20 measured notes
    path = tmp_path / "q.musicxml"
    report = {}
    write_musicxml(doc, path, microtones="quarter", microtone_report=report)
    expected = {p: (1 if c >= 25 else -1 if c <= -25 else 0) for p, c in zip(pitches, truth)}
    assert report["quarter"] == 4
    xml = path.read_text()
    assert xml.count("<alter>0.5</alter>") == 2 and xml.count("<alter>-0.5</alter>") == 2
    assert "quarter-sharp" in xml and "quarter-flat" in xml
    from music21 import converter

    got = {int(n.pitch.ps - n.pitch.accidental.alter) if n.pitch.accidental else int(n.pitch.ps): (n.pitch.accidental.alter if n.pitch.accidental else 0.0)
           for n in converter.parse(str(path)).recurse().notes}
    assert got == {p: 0.5 * e for p, e in expected.items()}
    problems = check_musicxml(path, doc, musescore=True, microtones="quarter")
    assert problems == []
    assert check_musicxml(path, doc) != []  # without the option the checker expects every note at its detected pitch
    view = read_musicxml(path)
    assert sorted(n["pitch"] for n in view["notes"]) == sorted(pitches)
    # option off: the plain file, no alteration at all
    plain = tmp_path / "p.musicxml"
    write_musicxml(doc, plain)
    assert "<alter>" not in plain.read_text() and check_musicxml(plain, doc) == []


def test_quarter_tone_on_a_black_key_adds_to_the_usual_spelling(tmp_path):
    doc = make_doc([(61, 0, 12, 1), (70, 12, 12, 1)], key_fifths=0)
    doc["notes"][0]["cents"] = 40.0
    doc["notes"][1]["cents"] = -40.0
    doc["tuning"] = {"offset_cents": 0.0}
    path = tmp_path / "b.musicxml"
    write_musicxml(doc, path, microtones="quarter")
    assert sorted(float(a) for a in re.findall(r"<alter>(-?[\d.]+)</alter>", path.read_text())) == [0.5, 1.5]  # C# + 1/4, A# - 1/4
    assert check_musicxml(path, doc, microtones="quarter") == []


def test_unknown_microtones_mode_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        write_musicxml(make_doc([(60, 0, 12, 1)]), tmp_path / "x.musicxml", microtones="eighth")


# ---- MIDI pitch bend ----

def _bend_doc():
    # two simultaneous notes with different bends, a third (pool of 2 exhausted), one below the threshold, one unmeasured, a later reuse
    doc = make_doc([(60, 0, 12, 1), (64, 0, 12, 1), (67, 0, 12, 1), (72, 0, 12, 1), (55, 0, 12, 2), (62, 24, 12, 1), (50, 36, 12, 2)], n_beats=8)
    cents = {60: 30.0, 64: -20.0, 67: 50.0, 72: 4.0, 62: -100 / 3, 50: 8.0}
    for n in doc["notes"]:
        if n["pitch"] in cents:
            n["cents"] = cents[n["pitch"]]
    doc["tuning"] = {"offset_cents": 0.0, "a4_hz": 440.0, "measured": 6, "notes": 7}
    doc["pedal"] = [[0, 18], [30, 45]]
    return doc


def _messages(path):
    mid = mido.MidiFile(str(path))
    out = []
    for ti, tr in enumerate(mid.tracks):
        t = 0
        for m in tr:
            t += m.time
            if not m.is_meta:
                out.append((t, ti, m))
    return out


@pytest.mark.parametrize("tempo", ["constant", "performed"])
def test_midi_bend_values_and_channel_allocation(tmp_path, tempo):
    doc = _bend_doc()
    path = tmp_path / "b.mid"
    report = {}
    write_midi(doc, path, tempo=tempo, midi_cents="bend", midi_report=report, bend_pool=2)
    msgs = _messages(path)
    chans = {}
    for t, ti, m in msgs:
        chans.setdefault(m.channel, []).append((t, m))
    assert 9 not in chans
    bends = {c: [(t, m.pitch) for t, m in v if m.type == "pitchwheel"] for c, v in chans.items()}
    # 60 (+30 cents) and 64 (-20 cents) take the two pool channels; 67 (+50) finds none free
    assert report == {"candidates": 4, "bent": 3, "overflow": 1, "channels": 2}
    nonzero = {c: [v for t, v in b if v != 0] for c, b in bends.items() if any(v for t, v in b)}
    assert sorted(v for vs in nonzero.values() for v in vs) == sorted([bend_value(30.0), bend_value(-20.0), bend_value(-100 / 3)])
    assert bend_value(30.0) == 1229 and bend_value(-20.0) == -819 and bend_value(100.0) == 4096 and bend_value(250.0) == 8191
    bent_ch = sorted(nonzero)
    assert len(bent_ch) == 2 and all(c not in (0, 1) for c in bent_ch)
    seen = {}
    for c in bent_ch:
        ons = [(t, m.note) for t, m in chans[c] if m.type == "note_on" and m.velocity > 0]
        first_note_on = ons[0][0]
        pre = [(t, v) for t, v in bends[c] if t <= first_note_on and v != 0]
        assert pre, "the bend precedes the first note-on"
        # position in the message list: the bend message comes before the note-on on this channel
        order = [m.type for t, m in chans[c] if m.type in ("pitchwheel", "note_on") and not (m.type == "note_on" and m.velocity == 0)]
        assert order.index("pitchwheel") < order.index("note_on")
        seen[ons[0][1]] = pre[0][1]
    assert seen[60] == 1229 and seen[64] == -819
    # reset to 0 after the note and before the channel's next use; the later note (62, -33.3 cents) reuses the first free channel
    for c in bent_ch:
        vals = [v for t, v in bends[c]]
        assert 0 in vals
        assert vals[-1] == 0  # ends reset
    reuse = [c for c in bent_ch if any(m.type == "note_on" and m.velocity > 0 and m.note == 62 for t, m in chans[c])]
    assert reuse == [bent_ch[0]]
    assert [v for t, v in bends[reuse[0]] if v][-1] == bend_value(-100 / 3)
    # the overflow note (67) and the notes below the threshold / unmeasured stay on the normal channels without a bend
    for c in (0, 1):
        assert not bends.get(c)
    normal = {m.note for c in (0, 1) for t, m in chans[c] if m.type == "note_on" and m.velocity > 0}
    assert normal == {67, 72, 55, 50}
    # controller 64 on every channel in use
    for c in sorted(chans):
        cc = [(t, m.value) for t, m in chans[c] if m.type == "control_change" and m.control == 64]
        assert [v for t, v in cc] == [127, 0, 127, 0], c
    # no bend value outside the 14-bit range, no channel 10
    assert all(-8192 <= v <= 8191 for b in bends.values() for t, v in b)
    # pretty_midi (a second reader) agrees on the notes
    import pretty_midi

    pm = pretty_midi.PrettyMIDI(str(path))
    assert sorted(n.pitch for i in pm.instruments for n in i.notes) == sorted(n["pitch"] for n in doc["notes"])
    assert sum(1 for i in pm.instruments if i.pitch_bends) == 2


def test_midi_bend_pool_of_twelve_and_channel_nine_is_never_used(tmp_path):
    notes = [(40 + 2 * k, 0, 12, 1 + k % 2) for k in range(14)]
    doc = make_doc(notes, n_beats=4)
    for n in doc["notes"]:
        n["cents"] = 20.0
    doc["tuning"] = {"offset_cents": 0.0}
    rep = {}
    write_midi(doc, tmp_path / "p.mid", midi_cents="bend", midi_report=rep)
    assert rep == {"candidates": 14, "bent": 12, "overflow": 2, "channels": 12}
    used = {m.channel for t, ti, m in _messages(tmp_path / "p.mid")}
    assert 9 not in used and len(used) == 14
    with pytest.raises(ValueError):
        write_midi(doc, tmp_path / "q.mid", midi_cents="bend", bend_pool=13)
    with pytest.raises(ValueError):
        write_midi(doc, tmp_path / "q.mid", midi_cents="sideways")


def test_midi_bend_threshold_is_at_ten_cents_from_the_offset(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (64, 12, 12, 1), (67, 24, 12, 1)], n_beats=6)
    for n, c in zip(doc["notes"], (-1.1 + 10.0, -1.1 - 10.0, -1.1 + 9.9)):
        n["cents"] = c
    doc["tuning"] = {"offset_cents": -1.1}
    rep = {}
    write_midi(doc, tmp_path / "t.mid", midi_cents="bend", midi_report=rep)
    assert rep["bent"] == 2 and rep["overflow"] == 0
    assert BEND_THRESHOLD == 10.0
    bends = sorted(m.pitch for t, ti, m in _messages(tmp_path / "t.mid") if m.type == "pitchwheel" and m.pitch)
    assert bends == [bend_value(-10.0), bend_value(10.0)]


# ---- options off: everything stays as it was ----

def _old_write_module():
    try:
        src = subprocess.run(["git", "show", "7e7f1bd:mt/score/write.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except Exception:
        pytest.skip("git history not available")
    spec = importlib.util.spec_from_loader("write_before_10a", loader=None)
    old = importlib.util.module_from_spec(spec)
    exec(compile(src, "write_before_10a.py", "exec"), old.__dict__)
    return old


def _xml_bytes(path):
    """The file without the two things music21 randomises or dates: the encoding date and the 32-hex part ids."""
    data = re.sub(rb"<encoding-date>[^<]*</encoding-date>", b"", Path(path).read_bytes())
    return re.sub(rb"P[0-9a-f]{32}", b"P", data)


def test_options_off_every_output_is_byte_identical_to_before_stage_10a(tmp_path):
    old = _old_write_module()
    doc = make_doc([(60, 0, 12, 1), (61, 6, 6, 1), (64, 6, 6, 1), (40, 12, 24, 2), (43, 36, 9, 2), (66, 36, 12, 1)], n_beats=10, key_fifths=2)
    doc["beats"] = [0.5 + 0.47 * i + 0.01 * (i % 2) for i in range(10)]
    doc["pedal"] = [[2, 30], [40, 60]]
    for tempo in ("constant", "performed"):
        a, b = tmp_path / f"a_{tempo}.mid", tmp_path / f"b_{tempo}.mid"
        write_midi(doc, a, velocities={0: 100}, tempo=tempo)
        old.write_midi(doc, b, velocities={0: 100}, tempo=tempo)
        assert a.read_bytes() == b.read_bytes()
    for pm in (False, True):
        a, b = tmp_path / f"a{pm}.musicxml", tmp_path / f"b{pm}.musicxml"
        write_musicxml(doc, a, pedal_marks=pm)
        old.write_musicxml(doc, b, pedal_marks=pm)
        assert _xml_bytes(a) == _xml_bytes(b)
    # a document that carries cents but is written with the options off is written exactly like one without
    with_cents = json.loads(json.dumps(doc))
    for n in with_cents["notes"]:
        n["cents"] = 33.0
    with_cents["tuning"] = {"offset_cents": 0.0}
    write_musicxml(with_cents, tmp_path / "c.musicxml")
    write_midi(with_cents, tmp_path / "c.mid", velocities={0: 100})
    old.write_midi(doc, tmp_path / "d.mid", velocities={0: 100})
    write_musicxml(doc, tmp_path / "e.musicxml")
    assert _xml_bytes(tmp_path / "c.musicxml") == _xml_bytes(tmp_path / "e.musicxml")
    assert (tmp_path / "c.mid").read_bytes() == (tmp_path / "d.mid").read_bytes()
    assert check_musicxml(tmp_path / "c.musicxml", with_cents) == []


# ---- command line ----

def _synth_wav():
    wav = ROOT / "out" / "synth" / "test.wav"
    if not wav.exists():
        subprocess.run([sys.executable, "scripts/make_test_wav.py"], cwd=ROOT, check=True, capture_output=True)
    return wav


def test_cli_needs_cents_measure_for_the_two_outputs(tmp_path):
    r = subprocess.run([sys.executable, "-m", "mt.cli", "transcribe", str(_synth_wav()), "--backend", "naive", "--microtones", "quarter", "-o", str(tmp_path)],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode != 0 and "--cents measure" in (r.stdout + r.stderr)
    r = subprocess.run([sys.executable, "-m", "mt.cli", "transcribe", str(_synth_wav()), "--backend", "naive", "--midi-cents", "bend", "-o", str(tmp_path)],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode != 0 and "--cents measure" in (r.stdout + r.stderr)


def test_cli_cents_measure_writes_the_report_and_the_options(tmp_path):
    off = tmp_path / "off"
    on = tmp_path / "on"
    base = [sys.executable, "-m", "mt.cli", "transcribe", str(_synth_wav()), "--backend", "naive", "--bpm", "120"]
    r0 = subprocess.run(base + ["-o", str(off)], cwd=ROOT, capture_output=True, text=True)
    assert r0.returncode == 0, r0.stdout + r0.stderr
    r1 = subprocess.run(base + ["--cents", "measure", "--microtones", "quarter", "--midi-cents", "bend", "-o", str(on)], cwd=ROOT, capture_output=True, text=True)
    assert r1.returncode == 0, r1.stdout + r1.stderr
    assert "check: OK" in r1.stdout
    assert re.search(r"tuning: offset [+-]\d+\.\d\d cents, A4 = \d+\.\d{3} Hz, measured \d+ of 16 notes", r1.stdout), r1.stdout
    assert (on / "tuning.json").exists() and (on / "tuning.md").exists()
    assert not (off / "tuning.json").exists() and not (off / "tuning.md").exists()
    summary = json.loads((on / "tuning.json").read_text())
    assert summary["notes"] == 16 and "per_key" in summary
    doc = json.loads((on / "score.json").read_text())
    assert doc["tuning"]["notes"] == 16
    validate_score(doc)
    # the cents-free run is the old output: no cents / tuning keys
    d0 = json.loads((off / "score.json").read_text())
    assert "tuning" not in d0 and all("cents" not in n for n in d0["notes"])
    # same score apart from the added keys
    for n in doc["notes"]:
        n.pop("cents", None)
    doc.pop("tuning")
    assert doc == d0
    assert (off / "out.mid").read_bytes() != b""


# ---- stage 10b: a value is kept only when the partials support it ----

def _only(h_set, pitch=72, cents=(5.0, 5.0, 5.0)):
    """Synthetic note with only the partials in h_set, at the given cents each (a sum of sines, no other partial)."""
    t = np.arange(int(0.8 * SR)) / SR
    x = np.zeros(int(1.5 * SR))
    f = 440.0 * 2.0 ** ((pitch - 69) / 12.0)
    for h in h_set:
        c = cents[h - 1]
        x[int(0.2 * SR):int(0.2 * SR) + len(t)] += np.sin(2 * np.pi * h * f * 2 ** (c / 1200) * t) * np.exp(-4 * t)
    return x, [{"pitch": pitch, "onset": 0.2, "offset": 0.7}]


def test_fundamental_alone_is_measured():
    x, notes = _only([1], cents=(7.0, 0, 0))
    assert abs(measure_cents(x, SR, notes)[0] - 7.0) < 1.0


def test_fundamental_with_an_agreeing_second_partial_gives_the_fundamentals_value():
    x, notes = _only([1, 2], cents=(7.0, 12.0, 0))  # 5 cents apart
    assert abs(measure_cents(x, SR, notes)[0] - 7.0) < 1.0


def test_fundamental_contradicted_by_a_second_partial_is_not_measured():
    x, notes = _only([1, 2], cents=(7.0, 37.0, 0))  # 30 cents apart
    assert measure_cents(x, SR, notes) == [None]
    x, notes = _only([1, 3], cents=(7.0, 0, 37.0))
    assert measure_cents(x, SR, notes) == [None]


def test_blocked_fundamental_with_two_agreeing_partials_gives_partial_twos_value():
    # note 84 with a note 60 (two octaves below, blocks partial 1 only) in the note list; partials 2 and 3 agree
    x, notes = _only([2, 3], pitch=84, cents=(0, 11.0, 14.0))
    notes.append({"pitch": 60, "onset": 0.2, "offset": 0.7})
    assert abs(measure_cents(x, SR, notes)[0] - 11.0) < 1.0


def test_blocked_fundamental_and_only_partial_three_usable_is_not_measured():
    assert blocked_partials(84, [60]) == {1}
    x, notes = _only([3], pitch=84, cents=(0, 0, 9.0))  # partial 3 only (partial 2 absent: not clear)
    notes.append({"pitch": 60, "onset": 0.2, "offset": 0.7})
    assert measure_cents(x, SR, notes)[0] is None


def test_partials_two_and_three_30_cents_apart_are_not_measured():
    x, notes = _only([2, 3], pitch=84, cents=(0, 0.0, 30.0))
    notes.append({"pitch": 60, "onset": 0.2, "offset": 0.7})
    assert measure_cents(x, SR, notes)[0] is None


def test_stiff_string_tone_with_three_usable_partials_is_still_measured():
    t = np.arange(int(0.8 * SR)) / SR
    f = 440.0 * 2.0 ** ((60 - 69) / 12.0)
    x = np.zeros(int(1.5 * SR))
    for h in range(1, 7):
        x[int(0.2 * SR):int(0.2 * SR) + len(t)] += np.sin(2 * np.pi * h * f * np.sqrt(1 + 0.0005 * h * h) * t) / h * np.exp(-4 * t)
    got = measure_cents(x, SR, [{"pitch": 60, "onset": 0.2, "offset": 0.7}])[0]
    assert got is not None and abs(got) < 1.0  # partial 1 is 0.43 cents sharp; partials 2 and 3 differ from it by a few cents
