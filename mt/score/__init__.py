"""Score package: score JSON model, voices, MusicXML/MIDI writer, checker, baseline.

Submodules are imported lazily so that `python -m mt.score.check` does not
re-import itself through this package (and so that importing `mt.score.model`
does not pull in music21).
"""

import importlib

_EXPORTS = {
    "validate_score": "mt.score.model",
    "load_score": "mt.score.model",
    "save_score": "mt.score.model",
    "ticks_per_bar": "mt.score.model",
    "is_compound": "mt.score.model",
    "beats_per_bar": "mt.score.model",
    "bar_start_tick": "mt.score.model",
    "tick_to_time": "mt.score.model",
    "to_events": "mt.score.voices",
    "write_musicxml": "mt.score.write",
    "write_midi": "mt.score.write",
    "check_musicxml": "mt.score.check",
    "fixed_bpm_score": "mt.score.fixed",
    "cover": "mt.score.beats",
    "beat_position": "mt.score.beats",
    "midi_beats": "mt.score.beats",
    "load_beat_json": "mt.score.beats",
    "infer_meter": "mt.score.meter",
    "estimate_key_fifths": "mt.score.key",
    "split_fixed": "mt.score.hands",
    "split_tracking": "mt.score.hands",
    "make_score": "mt.score.pipeline",
}

__all__ = sorted(_EXPORTS)


def __getattr__(name):
    if name in _EXPORTS:
        return getattr(importlib.import_module(_EXPORTS[name]), name)
    raise AttributeError(f"module 'mt.score' has no attribute {name!r}")
