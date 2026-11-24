"""YourMT3+ backend: runs the real model on a short synthetic clip (skipped without the venv or the model file)."""

import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from mt.backends import run_backend

ROOT = Path(__file__).resolve().parents[1]
VENV_PYTHON = ROOT / "backends" / "yourmt3" / ".venv" / "bin" / "python"
MODEL = ROOT / "data" / "models" / "yourmt3" / "yptf_moe_multi_nops_last.ckpt"
VENDOR = ROOT / "backends" / "yourmt3" / "vendor"

pytestmark = pytest.mark.skipif(
    not VENV_PYTHON.exists() or not MODEL.exists() or not VENDOR.exists(),
    reason="yourmt3 venv, source or model file missing (run backends/yourmt3/setup.sh)",
)

SR = 44100


def _tone(pitch, dur, harmonics):
    f = 440.0 * 2 ** ((pitch - 69) / 12)
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harmonics))
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05)
    return y * env


def _clip(path):
    """Two timbres: a pure-ish upper line (few harmonics) over a bright low line (many harmonics)."""
    out = np.zeros(int(6.0 * SR))
    upper = [(72, 0.0), (76, 0.75), (79, 1.5), (76, 2.25), (72, 3.0), (79, 3.75), (76, 4.5)]
    lower = [(48, 0.0), (43, 1.5), (45, 3.0), (43, 4.5)]
    for p, t in upper:
        s = 0.3 * _tone(p, 0.7, [1.0, 0.3, 0.1])
        a = int(t * SR); out[a:a + len(s)] += s
    for p, t in lower:
        s = 0.3 * _tone(p, 1.4, [1.0, 0.7, 0.5, 0.4, 0.3, 0.2, 0.15])
        a = int(t * SR); out[a:a + len(s)] += s
    out /= np.abs(out).max() * 1.1
    sf.write(path, out.astype("float32"), SR)


def _listing():
    return sorted((str(p.relative_to(VENDOR)), p.stat().st_size, p.stat().st_mtime_ns)
                  for p in VENDOR.rglob("*") if p.is_file() and ".git" not in p.relative_to(VENDOR).parts)


def test_yourmt3_runs_and_writes_valid_json(tmp_path):
    wav = tmp_path / "clip.wav"
    out = tmp_path / "out.json"
    _clip(str(wav))
    before = _listing()

    wall, rss = run_backend("yourmt3", str(wav), str(out))

    data = json.loads(out.read_text())
    assert data["backend"] == "yourmt3"
    assert len(data["notes"]) >= 1
    keys = {"pitch", "onset", "offset", "velocity", "program", "is_drum", "instrument"}
    for n in data["notes"]:
        assert set(n) == keys
        assert isinstance(n["pitch"], int) and 0 <= n["pitch"] <= 127
        assert isinstance(n["onset"], float) and isinstance(n["offset"], float)
        assert 0 <= n["onset"] < n["offset"]
        assert isinstance(n["velocity"], int) and 1 <= n["velocity"] <= 127
        assert isinstance(n["program"], int) and 0 <= n["program"] <= 128
        assert isinstance(n["is_drum"], bool)
        assert isinstance(n["instrument"], str) and n["instrument"]
    onsets = [(n["onset"], n["pitch"]) for n in data["notes"]]
    assert onsets == sorted(onsets)
    meta = data["meta"]
    for k in ("device", "model", "source_commit", "checkpoint_sha256", "torch", "torchaudio", "lightning",
              "transformers"):
        assert meta[k]
    assert _listing() == before, "the backend must not write inside vendor/"
