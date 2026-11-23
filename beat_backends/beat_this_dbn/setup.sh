#!/bin/bash
# beat_this + madmom (DBN post-processing) environment (idempotent).
#   bash beat_backends/beat_this_dbn/setup.sh
# Same pinned packages as beat_backends/beat_this/requirements.lock, plus madmom from git (the PyPI release
# does not build on Python >= 3.10 / numpy >= 1.20, as the beat_this README says). Checkpoints are shared with
# beat_backends/beat_this (run beat_backends/beat_this/setup.sh first).
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$DIR/.venv"
PY="$VENV/bin/python"
[ -x "$PY" ] || uv venv --python 3.11 "$VENV"
uv pip install --python "$PY" -r "$DIR/../beat_this/requirements.lock"
uv pip install --python "$PY" cython setuptools wheel
uv pip install --python "$PY" --no-build-isolation "git+https://github.com/CPJKU/madmom.git"
uv pip freeze --python "$PY" > "$DIR/requirements.lock"
echo "setup done"
