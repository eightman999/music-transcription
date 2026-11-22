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
    "bar_start_tick": "mt.score.model",
    "tick_to_time": "mt.score.model",
    "to_events": "mt.score.voices",
    "write_musicxml": "mt.score.write",
    "write_midi": "mt.score.write",
    "check_musicxml": "mt.score.check",
    "fixed_bpm_score": "mt.score.fixed",
}

__all__ = sorted(_EXPORTS)


def __getattr__(name):
    if name in _EXPORTS:
        return getattr(importlib.import_module(_EXPORTS[name]), name)
    raise AttributeError(f"module 'mt.score' has no attribute {name!r}")
