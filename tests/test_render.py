"""Stage 12e: the MIDI renderer keeps the MIDI's timing."""

import numpy as np
import pretty_midi
import pytest
import soundfile as sf

from mt.render import available, render_midi

pytestmark = pytest.mark.skipif(not available(), reason="needs macOS, swiftc and the system sound bank")


def test_notes_start_where_the_midi_says(tmp_path):
    pm = pretty_midi.PrettyMIDI(initial_tempo=120)
    inst = pretty_midi.Instrument(program=0)
    inst.notes.append(pretty_midi.Note(velocity=100, pitch=72, start=0.5, end=0.7))
    inst.notes.append(pretty_midi.Note(velocity=100, pitch=72, start=1.5, end=1.7))
    pm.instruments.append(inst)
    mid, wav = tmp_path / "a.mid", tmp_path / "a.wav"
    pm.write(str(mid))
    info = render_midi(mid, wav)
    x, sr = sf.read(str(wav))
    x = np.abs(x if x.ndim == 1 else x.max(axis=1))
    assert abs(len(x) / sr - (pretty_midi.PrettyMIDI(str(mid)).get_end_time() + 3.0)) < 0.2
    assert abs(info["seconds"] - len(x) / sr) < 0.2
    peak = x.max()
    assert peak > 0
    assert x[: int(0.45 * sr)].max() < 0.01 * peak
    first = int(np.argmax(x > 0.1 * peak)) / sr
    assert 0.45 <= first <= 0.60
    gap = x[int(1.35 * sr): int(1.45 * sr)]  # the first note (0.2 s long) has decayed
    assert gap.max() < 0.01 * peak
    second = (int(1.35 * sr) + int(np.argmax(x[int(1.35 * sr):] > 0.1 * peak))) / sr
    assert 1.45 <= second <= 1.60
