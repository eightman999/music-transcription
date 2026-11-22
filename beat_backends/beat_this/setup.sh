#!/bin/bash
# beat_this backend setup (idempotent).
#   bash beat_backends/beat_this/setup.sh [checkpoint ...]
# Default checkpoints: final0. Pass e.g. "final0 fold0 fold2" to fetch more
# (names as in the beat_this README; ~78 MB each).
# Checkpoints go to <models dir>/beat_this/hub/checkpoints/beat_this-<name>.ckpt,
# where <models dir> = $MT_MODELS_DIR, else data/models (if writable), else _staging/models.
set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$BACKEND_DIR/../.." && pwd)"
cd "$ROOT"
VENV="$BACKEND_DIR/.venv"
PY="$VENV/bin/python"

if [ -n "${MT_MODELS_DIR:-}" ] && [ -d "$MT_MODELS_DIR" ] && [ -w "$MT_MODELS_DIR" ]; then
    MODELS_DIR="$MT_MODELS_DIR/beat_this"
elif [ -d "$ROOT/data/models" ] && [ -w "$ROOT/data/models" ]; then
    MODELS_DIR="$ROOT/data/models/beat_this"
else
    MODELS_DIR="$ROOT/_staging/models/beat_this"
fi
mkdir -p "$MODELS_DIR"
# keep every download (torch.hub cache) out of the home directory
export TORCH_HOME="$MODELS_DIR"
echo "models dir: $MODELS_DIR"

if [ ! -x "$PY" ]; then
    uv venv --python 3.11 "$VENV"
fi

# soundfile: beat_this falls back to it for .wav when torchaudio lacks torchcodec.
uv pip install --python "$PY" torch torchaudio tqdm einops soxr rotary-embedding-torch soundfile beat-this
uv pip freeze --python "$PY" > "$BACKEND_DIR/requirements.lock"

CKPTS=("$@")
[ ${#CKPTS[@]} -eq 0 ] && CKPTS=(final0)
for c in "${CKPTS[@]}"; do
    f="$MODELS_DIR/hub/checkpoints/beat_this-$c.ckpt"
    if [ -s "$f" ]; then
        echo "checkpoint $c already present: $f"
    else
        echo "fetching checkpoint $c ..."
        # package's own downloader (torch.hub -> $TORCH_HOME/hub/checkpoints)
        "$PY" -c "import sys; from beat_this.inference import load_checkpoint; load_checkpoint(sys.argv[1])" "$c"
    fi
    shasum -a 256 "$f"
done
echo "setup done"
