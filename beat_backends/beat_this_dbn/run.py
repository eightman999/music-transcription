#!/usr/bin/env python3
"""beat_this with madmom's DBN post-processing (`dbn=True`, meta.dbn = true).

Thin wrapper around beat_backends/beat_this/run.py: same arguments, same checkpoints directory, same
output format. Run with beat_backends/beat_this_dbn/.venv/bin/python (that venv has madmom).
Usage: run.py <in.wav> <out.json> [checkpoint]
"""
import importlib.util
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "beat_this" / "run.py"
_spec = importlib.util.spec_from_file_location("beat_this_run", _SRC)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

if __name__ == "__main__":
    sys.exit(_mod.main(sys.argv[1:] + ["--dbn"]))
