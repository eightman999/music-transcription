"""MIDI -> wav in exact MIDI time with macOS's built-in General MIDI synthesizer (stage 12e). macOS only.

The tool `tools/render_midi.swift` is built with `swiftc -O` into `out/tools/render_midi` when the binary is missing or older than
the source. The sound bank is Apple's (it is read from the system, never copied)."""

import platform
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "tools" / "render_midi.swift"
BINARY = ROOT / "out" / "tools" / "render_midi"
BANK = "/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls"


def _problem() -> str:
    if platform.system() != "Darwin":
        return "the MIDI renderer needs macOS (AVFoundation)"
    if shutil.which("swiftc") is None:
        return "swiftc is not installed (install the Xcode command line tools)"
    if not Path(BANK).exists():
        return f"the system sound bank {BANK} does not exist"
    return ""


def available() -> bool:
    return not _problem()


def build() -> Path:
    """Build the tool when the binary is missing or older than the source. Returns the binary's path."""
    p = _problem()
    if p:
        raise RuntimeError(p)
    if not BINARY.exists() or BINARY.stat().st_mtime < SOURCE.stat().st_mtime:
        BINARY.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["swiftc", "-O", str(SOURCE), "-o", str(BINARY)], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"swiftc failed: {r.stderr.strip()[-500:]}")
    return BINARY


def render_midi(mid_path, wav_path) -> Dict[str, Any]:
    """Render a MIDI file to a 44.1 kHz 16-bit stereo wav (MIDI length + 3 s). Returns {"seconds": rendered length, "bank": path}."""
    binary = build()
    r = subprocess.run([str(binary), str(mid_path), str(wav_path), BANK], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"render_midi failed ({r.returncode}): {(r.stdout + r.stderr).strip()[-500:]}")
    m = re.search(r"rendered ([0-9.]+) s", r.stdout)
    if not m:
        raise RuntimeError(f"render_midi gave no length: {r.stdout.strip()[-300:]}")
    return {"seconds": float(m.group(1)), "bank": BANK}
