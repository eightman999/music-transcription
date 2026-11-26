"""NEUTRINO Tau v3 CLI integration (MusicXML -> neural singing WAV).

Default installation root:
  data/models/NEUTRINO  (symlinked to ~/dev/data/music-transcription/models/NEUTRINO)
or override via NEUTRINO_DIR environment variable.
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_NEUTRINO_CANDIDATES = [
    REPO_ROOT / "data" / "models" / "NEUTRINO",
    Path.home() / "dev" / "data" / "music-transcription" / "models" / "NEUTRINO",
]


def find_neutrino_dir(explicit: Optional[str] = None) -> Path:
    """Locate the installed NEUTRINO directory containing bin/neutrino."""
    candidates: List[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("NEUTRINO_DIR")
    if env:
        candidates.append(Path(env))
    candidates.extend(DEFAULT_NEUTRINO_CANDIDATES)

    for c in candidates:
        p = c.expanduser().resolve()
        if (p / "bin" / "neutrino").exists() and (p / "bin" / "musicXMLtoLabel").exists():
            return p
    raise FileNotFoundError(
        "NEUTRINO not found. Set NEUTRINO_DIR or place NEUTRINO at data/models/NEUTRINO."
    )


def list_models(neutrino_dir: Optional[str] = None) -> List[str]:
    """Return available NEUTRINO voice model names (e.g. MERROW, NAKUMO, REINA)."""
    root = find_neutrino_dir(neutrino_dir)
    model_root = root / "model"
    if not model_root.exists():
        return []
    return sorted(p.name for p in model_root.iterdir() if p.is_dir() and not p.name.startswith("."))


def render_neutrino(
    musicxml_path: str,
    out_wav: str,
    model: str = "MERROW",
    transpose: int = 0,
    style_shift: int = 0,
    sample_rate: int = 48000,
    bit_depth: int = 16,
    num_threads: int = 8,
    neutrino_dir: Optional[str] = None,
) -> Dict[str, str]:
    """Run NEUTRINO CLI (musicXMLtoLabel -> neutrino) to synthesize a vocal WAV."""
    root = find_neutrino_dir(neutrino_dir)
    model_dir = root / "model" / model
    if not model_dir.exists():
        avail = ", ".join(list_models(str(root)))
        raise FileNotFoundError(f"NEUTRINO model {model!r} not found. Available: {avail}")

    xml_path = Path(musicxml_path).resolve()
    if not xml_path.exists():
        raise FileNotFoundError(f"MusicXML not found: {xml_path}")

    out_path = Path(out_wav).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    bin_dir = str(root / "bin")
    existing_dyld = env.get("DYLD_LIBRARY_PATH", "")
    env["DYLD_LIBRARY_PATH"] = f"{bin_dir}:{existing_dyld}" if existing_dyld else bin_dir

    with tempfile.TemporaryDirectory(prefix="neutrino_") as tmp:
        tmp_dir = Path(tmp)
        full_lab = tmp_dir / "full.lab"
        mono_lab = tmp_dir / "mono.lab"
        timing_lab = tmp_dir / "timing.lab"
        out_f0 = tmp_dir / "out.f0"
        out_mel = tmp_dir / "out.melspec"

        # Step 1: MusicXML -> HTS full/mono labels
        cmd_xml = [
            str(root / "bin" / "musicXMLtoLabel"),
            str(xml_path),
            str(full_lab),
            str(mono_lab),
        ]
        res1 = subprocess.run(
            cmd_xml, cwd=str(root), env=env, capture_output=True, text=True
        )
        if res1.returncode != 0 or not full_lab.exists():
            raise RuntimeError(
                f"musicXMLtoLabel failed (code {res1.returncode}):\n{res1.stdout}\n{res1.stderr}"
            )

        # Step 2: NEUTRINO neural acoustic + vocoder synthesis
        cmd_syn = [
            str(root / "bin" / "neutrino"),
            str(full_lab),
            str(timing_lab),
            str(out_f0),
            str(out_mel),
            str(out_path),
            f"{model_dir}/",
            "-n", str(num_threads),
            "-k", str(style_shift),
            "-f", str(transpose),
            "-s", str(sample_rate),
            "-b", str(bit_depth),
            "-t",
        ]
        res2 = subprocess.run(
            cmd_syn, cwd=str(root), env=env, capture_output=True, text=True
        )
        if res2.returncode != 0 or not out_path.exists():
            raise RuntimeError(
                f"neutrino failed (code {res2.returncode}):\n{res2.stdout}\n{res2.stderr}"
            )

    return {
        "wav": str(out_path),
        "model": model,
        "musicxml": str(xml_path),
        "stdout": res2.stdout.strip(),
    }
