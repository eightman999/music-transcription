#!/bin/bash
# Setup script for the yourmt3 backend (YourMT3+ multi-instrument transcription)
# - creates a Python 3.11 venv and installs from PyPI only what the inference path imports
# - fetches the third-party source at a pinned commit when missing (not committed: GPL-3.0)
# - verifies the model file (downloads it only when missing)

set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${BACKEND_DIR}/../.." && pwd)"
VENV_PATH="${BACKEND_DIR}/.venv"
VENV_PYTHON="${VENV_PATH}/bin/python"

SRC_URL="https://huggingface.co/spaces/mimbres/YourMT3-cpu"
SRC_COMMIT="bd69fbac7da881df0dfb67d8f4068a3d473df347"
SRC_DIR="${BACKEND_DIR}/vendor/YourMT3-cpu"

MODEL_DIR="${REPO_ROOT}/data/models/yourmt3"
MODEL_FILE="${MODEL_DIR}/yptf_moe_multi_nops_last.ckpt"
MODEL_SIZE=561544628
MODEL_SHA256="ae38e415c79efd5592dcb9b658cdb99ddb11d4c4e1eaa364cab04a052473fc25"
MODEL_URL="https://huggingface.co/mimbres/YourMT3/resolve/main/logs/2024/mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b36_nops/checkpoints/last.ckpt"

if [ ! -d "$VENV_PATH" ]; then
    echo "Creating virtual environment with Python 3.11..."
    uv venv --python 3.11 "$VENV_PATH"
else
    echo "Virtual environment already exists at $VENV_PATH"
fi

echo "Installing dependencies (PyPI only)..."
# wandb, mirdata and smart_open are imported at module level by the source but not used.
# transformers is pinned to 4.40.2: the source imports transformers.utils.model_parallel_utils (removed in 5.x) and
# its T5 attention call breaks with 4.46 (cache_position); 4.40.2 was the version found to work.
uv pip install --python "$VENV_PYTHON" \
    torch torchaudio lightning 'transformers==4.40.2' einops librosa mido mir_eval \
    deprecated wandb mirdata smart_open

# Third-party source at the pinned commit, without the large (LFS) files.
if [ ! -d "$SRC_DIR" ]; then
    echo "Fetching source at ${SRC_COMMIT}..."
    mkdir -p "${BACKEND_DIR}/vendor"
    GIT_LFS_SKIP_SMUDGE=1 git clone "$SRC_URL" "$SRC_DIR"
    GIT_LFS_SKIP_SMUDGE=1 git -C "$SRC_DIR" checkout "$SRC_COMMIT"
else
    echo "Source already present at $SRC_DIR"
fi

# Model file: verify size and sha256; download only when missing.
sha256_of() { shasum -a 256 "$1" | cut -d' ' -f1; }
if [ ! -f "$MODEL_FILE" ]; then
    echo "Model missing, downloading to $MODEL_FILE ..."
    mkdir -p "$MODEL_DIR"
    curl -L --fail -o "$MODEL_FILE" "$MODEL_URL"
fi
actual_size=$(stat -f%z "$MODEL_FILE" 2>/dev/null || stat -c%s "$MODEL_FILE")
if [ "$actual_size" != "$MODEL_SIZE" ]; then
    echo "ERROR: model size $actual_size != $MODEL_SIZE" >&2; exit 1
fi
actual_sha=$(sha256_of "$MODEL_FILE")
if [ "$actual_sha" != "$MODEL_SHA256" ]; then
    echo "ERROR: model sha256 mismatch ($actual_sha)" >&2; exit 1
fi
echo "Model verified: size and sha256 OK"

echo "Generating requirements.lock..."
uv pip freeze --python "$VENV_PYTHON" > "${BACKEND_DIR}/requirements.lock"

echo "Setup complete!"
echo "Venv: $VENV_PATH"
