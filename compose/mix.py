"""Mix a VoiSona-exported vocal WAV with the generated backing WAV.

Handles real-world VoiSona exports automatically:
- Resamples 48 kHz (or any rate) vocal WAV to match backing WAV (44.1 kHz)
- Accepts mono or stereo vocal WAVs
- Applies high-pass, vocal presence, smooth compression, and light stereo reverb
- Carves a slight mid-range pocket in the backing so lyrics stay clear
- Optionally normalizes loudness to -14 LUFS via ffmpeg `loudnorm`
"""

import math
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

RESERVED_WAVS = {"song.wav", "backing.wav", "mix.wav"}


def _db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def _to_stereo(audio: np.ndarray) -> np.ndarray:
    if audio.ndim == 1:
        return np.stack([audio, audio], axis=1)
    if audio.shape[1] == 1:
        return np.repeat(audio, 2, axis=1)
    return audio[:, :2]


def _resample(audio: np.ndarray, src_fs: int, dst_fs: int) -> np.ndarray:
    if src_fs == dst_fs:
        return audio
    g = math.gcd(src_fs, dst_fs)
    up = dst_fs // g
    down = src_fs // g
    return resample_poly(audio, up, down, axis=0)


def _compress_vocal(stereo: np.ndarray, fs: int, threshold_db: float = -18.0, ratio: float = 3.0) -> np.ndarray:
    """Smooth broadband RMS compressor to keep vocal phrasing even."""
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    win = max(1, int(0.025 * fs))
    sq = mono * mono
    kernel = np.ones(win, dtype=np.float64) / win
    rms = np.sqrt(np.maximum(1e-12, np.convolve(sq, kernel, mode="same")))
    level_db = 20.0 * np.log10(rms + 1e-12)
    over = np.maximum(0.0, level_db - threshold_db)
    gain_reduction_db = over * (1.0 - 1.0 / ratio)
    # Smooth gain curve (~60 ms)
    smooth_win = max(1, int(0.060 * fs))
    sm_kernel = np.ones(smooth_win, dtype=np.float64) / smooth_win
    gr_smooth = np.convolve(gain_reduction_db, sm_kernel, mode="same")
    gain = 10.0 ** (-gr_smooth / 20.0)
    # Gentle makeup so median vocal energy stays strong
    makeup = 10.0 ** (min(4.0, float(np.percentile(gr_smooth, 80)) * 0.6) / 20.0)
    return stereo * (gain[:, None] * makeup)


def _vocal_reverb(stereo: np.ndarray, fs: int, mix: float) -> np.ndarray:
    if mix <= 0.0:
        return stereo
    wet = np.zeros_like(stereo)
    taps = [
        (0.029, 0.45, 0.25),
        (0.047, 0.24, 0.42),
        (0.071, 0.32, 0.20),
        (0.103, 0.18, 0.28),
        (0.149, 0.16, 0.14),
        (0.197, 0.11, 0.10),
    ]
    for delay_s, gl, gr in taps:
        d = int(delay_s * fs)
        if d < len(stereo):
            wet[d:, 0] += stereo[:-d, 0] * gl + stereo[:-d, 1] * (gr * 0.35)
            wet[d:, 1] += stereo[:-d, 1] * gr + stereo[:-d, 0] * (gl * 0.35)
    sos_hp = butter(2, 220, btype="highpass", fs=fs, output="sos")
    sos_lp = butter(2, 5500, btype="lowpass", fs=fs, output="sos")
    for ch in (0, 1):
        wet[:, ch] = sosfilt(sos_lp, sosfilt(sos_hp, wet[:, ch]))
    return stereo + wet * mix


def _process_vocal(stereo: np.ndarray, fs: int, reverb_mix: float) -> np.ndarray:
    out = stereo.copy()
    # 1. Remove low rumble (<85 Hz)
    sos_hp = butter(2, 85, btype="highpass", fs=fs, output="sos")
    for ch in (0, 1):
        out[:, ch] = sosfilt(sos_hp, out[:, ch])
    # 2. Subtle vocal presence boost (2.2 kHz - 5.2 kHz)
    sos_pres = butter(2, [2200, 5200], btype="bandpass", fs=fs, output="sos")
    for ch in (0, 1):
        out[:, ch] = out[:, ch] + 0.18 * sosfilt(sos_pres, out[:, ch])
    # 3. Normalize active vocal peak gently before compression
    vpeak = float(np.max(np.abs(out)))
    if vpeak > 1e-6:
        out = out / vpeak * 0.85
    # 4. Smooth dynamics
    out = _compress_vocal(out, fs)
    # 5. Subtle stereo plate reverb
    out = _vocal_reverb(out, fs, reverb_mix)
    return out


def _carve_backing_pocket(stereo: np.ndarray, fs: int) -> np.ndarray:
    """Slightly dip 2-4 kHz in backing so vocal consonants sit clearly."""
    out = stereo.copy()
    sos_mid = butter(2, [2000, 4200], btype="bandpass", fs=fs, output="sos")
    for ch in (0, 1):
        out[:, ch] = out[:, ch] - 0.16 * sosfilt(sos_mid, out[:, ch])
    return out


def find_vocal_wav(song_dir: str, explicit: Optional[str] = None) -> Path:
    """Resolve the vocal WAV path for a song directory."""
    if explicit:
        p = Path(explicit)
        if not p.exists():
            raise FileNotFoundError(f"vocal WAV not found: {p}")
        return p
    d = Path(song_dir)
    default_vocal = d / "vocal.wav"
    if default_vocal.exists():
        return default_vocal
    candidates = sorted(
        (p for p in d.glob("*.wav") if p.name not in RESERVED_WAVS),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if candidates:
        return candidates[0]
    raise FileNotFoundError(
        f"vocal.wav not found in {song_dir}. Export vocal WAV from VoiSona to "
        f"{default_vocal} or pass --vocal PATH."
    )


def mix_vocal_and_backing(
    song_dir: str,
    vocal_wav: Optional[str] = None,
    backing_wav: Optional[str] = None,
    out_wav: Optional[str] = None,
    vocal_offset: float = 0.0,
    vocal_gain_db: float = 0.0,
    backing_gain_db: float = -4.5,
    reverb_mix: float = 0.14,
    loudnorm: bool = True,
    target_lufs: float = -14.0,
) -> Dict[str, Any]:
    """Mix VoiSona vocal WAV and backing WAV into stereo mix.wav."""
    d = Path(song_dir)
    vocal_path = find_vocal_wav(song_dir, explicit=vocal_wav)
    backing_path = Path(backing_wav) if backing_wav else (d / "backing.wav")
    if not backing_path.exists():
        raise FileNotFoundError(
            f"{backing_path} not found; run `compose build {song_dir}` first"
        )
    out_path = Path(out_wav) if out_wav else (d / "mix.wav")

    backing_raw, fs = sf.read(str(backing_path), always_2d=True, dtype="float64")
    vocal_raw, vocal_fs = sf.read(str(vocal_path), always_2d=True, dtype="float64")

    backing = _to_stereo(backing_raw)
    vocal = _to_stereo(_resample(vocal_raw, vocal_fs, fs))

    # Apply time offset to vocal (positive = delay vocal, negative = trim start)
    shift = int(round(vocal_offset * fs))
    if shift > 0:
        vocal = np.pad(vocal, ((shift, 0), (0, 0)))
    elif shift < 0:
        trim = min(len(vocal), -shift)
        vocal = vocal[trim:]

    # Process both stems
    vocal_proc = _process_vocal(vocal, fs, reverb_mix=reverb_mix) * _db_to_lin(vocal_gain_db)
    backing_proc = _carve_backing_pocket(backing, fs) * _db_to_lin(backing_gain_db)

    n = max(len(vocal_proc), len(backing_proc))
    mix = np.zeros((n, 2), dtype=np.float64)
    mix[: len(backing_proc)] += backing_proc
    mix[: len(vocal_proc)] += vocal_proc

    # Gentle safety limiter + normalize to -1 dBFS before optional loudnorm
    peak = float(np.max(np.abs(mix)))
    if peak > 0:
        mix = mix / peak * 0.89
    mix = np.tanh(mix * 1.05) / np.tanh(1.05)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    used_loudnorm = False
    if loudnorm and ffmpeg:
        with tempfile.TemporaryDirectory() as tmp:
            raw_tmp = Path(tmp) / "pre_loudnorm.wav"
            sf.write(str(raw_tmp), mix, fs, subtype="PCM_24")
            cmd = [
                ffmpeg, "-y", "-v", "error",
                "-i", str(raw_tmp),
                "-af", f"loudnorm=I={target_lufs}:TP=-1.0:LRA=11",
                "-ar", str(fs), "-ac", "2", "-c:a", "pcm_s16le",
                str(out_path),
            ]
            subprocess.run(cmd, check=True)
            used_loudnorm = True
    else:
        sf.write(str(out_path), mix, fs, subtype="PCM_16")

    final_audio, final_fs = sf.read(str(out_path), always_2d=True, dtype="float64")
    final_peak = float(np.max(np.abs(final_audio)))
    peak_dbfs = 20.0 * math.log10(max(final_peak, 1e-12))

    return {
        "mix_wav": str(out_path),
        "vocal_wav": str(vocal_path),
        "backing_wav": str(backing_path),
        "sample_rate": int(final_fs),
        "vocal_src_sample_rate": int(vocal_fs),
        "duration_sec": round(len(final_audio) / float(final_fs), 3),
        "peak_dbfs": round(peak_dbfs, 2),
        "loudnorm": used_loudnorm,
    }


def wait_for_vocal_wav(
    vocal_path: Path,
    baseline_mtime: Optional[float] = None,
    poll_sec: float = 1.0,
    stable_checks: int = 2,
    timeout_sec: Optional[float] = None,
) -> Path:
    """Block until vocal_path is created/updated and its file size stabilizes."""
    start = time.monotonic()
    last_size = -1
    stable = 0
    while True:
        if vocal_path.exists():
            st = vocal_path.stat()
            is_fresh = baseline_mtime is None or st.st_mtime > baseline_mtime
            if is_fresh and st.st_size > 44:
                if st.st_size == last_size:
                    stable += 1
                    if stable >= stable_checks:
                        return vocal_path
                else:
                    last_size = st.st_size
                    stable = 0
        if timeout_sec is not None and (time.monotonic() - start) >= timeout_sec:
            raise TimeoutError(f"timed out waiting for {vocal_path}")
        time.sleep(poll_sec)
