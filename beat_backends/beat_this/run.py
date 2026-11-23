#!/usr/bin/env python3
"""beat_this beat/downbeat tracker (no DBN by default).

Usage: run.py <in.wav> <out.json> [checkpoint] [--dbn]   or   run.py <in.wav> <out.json> --checkpoint NAME [--dbn]
NAME is a beat_this checkpoint name (default final0; fold0..fold7 for the cross-validation models).
Run with beat_backends/beat_this/.venv/bin/python. `--dbn` turns on beat_this's madmom DBN post-processing
and needs madmom: use beat_backends/beat_this_dbn/.venv/bin/python (see beat_backends/beat_this_dbn/NOTES.md).
"""
import argparse
import json
import os
import sys
import time
from importlib.metadata import version as pkg_version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def models_dir() -> Path:
    cands = []
    if os.environ.get("MT_MODELS_DIR"):
        cands.append(Path(os.environ["MT_MODELS_DIR"]) / "beat_this")
    cands += [ROOT / "data/models/beat_this", ROOT / "_staging/models/beat_this"]
    for c in cands:
        if c.is_dir():
            return c
    return cands[-1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("out")
    ap.add_argument("ckpt_pos", nargs="?", default=None)
    ap.add_argument("--checkpoint", default=None)
    ap.add_argument("--dbn", action="store_true", help="madmom DBN post-processing (needs madmom)")
    a = ap.parse_args(argv)
    name = a.checkpoint or a.ckpt_pos or "final0"

    # search order: $MT_MODELS_DIR, data/models, _staging/models; first with the file wins
    dirs = []
    if os.environ.get("MT_MODELS_DIR"):
        dirs.append(Path(os.environ["MT_MODELS_DIR"]) / "beat_this")
    dirs += [ROOT / "data/models/beat_this", ROOT / "_staging/models/beat_this"]
    fname = f"beat_this-{name}.ckpt"
    ckpt = next((d / "hub/checkpoints" / fname for d in dirs
                 if (d / "hub/checkpoints" / fname).is_file()), None)
    # never touch ~/.cache/torch: any package download goes below the models dir
    os.environ["TORCH_HOME"] = str(models_dir())

    import numpy as np
    import torch
    from beat_this.inference import File2Beats

    device = "mps" if torch.backends.mps.is_available() else (
        "cuda" if torch.cuda.is_available() else "cpu")
    t0 = time.time()
    try:
        f2b = File2Beats(checkpoint_path=str(ckpt) if ckpt else name, device=device, dbn=a.dbn)
        beats, downbeats = f2b(a.wav)
    except Exception as e:  # MPS op failure -> retry on CPU, and say so
        if device == "cpu":
            raise
        print(f"[warn] {device} failed ({type(e).__name__}: {e}); retrying on cpu", file=sys.stderr)
        device = "cpu"
        f2b = File2Beats(checkpoint_path=str(ckpt) if ckpt else name, device=device, dbn=a.dbn)
        beats, downbeats = f2b(a.wav)
    wall = time.time() - t0

    beats = sorted(float(x) for x in np.asarray(beats))
    downbeats = sorted(float(x) for x in np.asarray(downbeats))
    out = {
        "backend": "beat_this",
        "audio": os.path.basename(a.wav),
        "beats": beats,
        "downbeats": downbeats,
        "meta": {
            "device": device,
            "package": "beat_this",
            "version": pkg_version("beat-this"),
            "checkpoint": name,
            "checkpoint_file": str(ckpt.name) if ckpt else None,
            "wall_seconds": round(wall, 3),
            "dbn": bool(a.dbn),
        },
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"{len(beats)} beats, {len(downbeats)} downbeats, device={device}, {wall:.2f}s -> {a.out}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
