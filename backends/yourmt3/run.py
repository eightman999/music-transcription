#!/usr/bin/env python3
"""YourMT3+ backend: multi-instrument note detection.

Runs the Space's default model ("YPTF.MoE+Multi (noPS)") through `load_model_checkpoint` and the transcription
steps of `model_helper.transcribe` (re-implemented here only to take the predicted notes directly instead of a
MIDI file). `app.py` is never imported. The third-party source is not modified and nothing is written inside it:
the model code works in a scratch directory of its own.

Usage: python run.py <in.wav> <out.json>
"""

import os
import sys

# Offline, no logging services, and no bytecode written into the third-party tree. Before any other import.
os.environ["WANDB_MODE"] = "disabled"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True

import hashlib
import shutil
import tempfile
from collections import Counter
from importlib import metadata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
VENDOR = HERE / "vendor" / "YourMT3-cpu"
sys.path.insert(0, str(REPO_ROOT))
from mt.schema import save_json, create_empty  # noqa: E402

MODEL_NAME = "YPTF.MoE+Multi (noPS)"
SOURCE_URL = "https://huggingface.co/spaces/mimbres/YourMT3-cpu"
SOURCE_COMMIT = "bd69fbac7da881df0dfb67d8f4068a3d473df347"
CKPT_PATH = REPO_ROOT / "data" / "models" / "yourmt3" / "yptf_moe_multi_nops_last.ckpt"
CKPT_SIZE = 561544628
CKPT_SHA256 = "ae38e415c79efd5592dcb9b658cdb99ddb11d4c4e1eaa364cab04a052473fc25"
EXP_ID = "mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b36_nops"
PROJECT = "2024"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def source_commit() -> str:
    """Commit of the vendored clone, read from its HEAD file (no git command is run inside it)."""
    git = VENDOR / ".git"
    try:
        head = (git / "HEAD").read_text().strip()
        if not head.startswith("ref: "):
            return head
        ref = head[5:]
        ref_file = git / ref
        if ref_file.is_file():
            return ref_file.read_text().strip()
        for line in (git / "packed-refs").read_text().splitlines():
            if line.endswith(" " + ref):
                return line.split()[0]
    except OSError:
        pass
    return "unknown"


def load_audio(path: str, target_sr: int):
    """Mono float32 tensor (1, n) at target_sr. Read with soundfile (no torchaudio codec backend needed)."""
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio

    data, sr = sf.read(path, dtype="float32", always_2d=True)
    audio = torch.from_numpy(np.ascontiguousarray(data.mean(axis=1))).unsqueeze(0)
    return torchaudio.functional.resample(audio, sr, target_sr)


def build_args(precision: str):
    """Arguments of the Space's default model (app.py, model_name == 'YPTF.MoE+Multi (noPS)')."""
    checkpoint = EXP_ID + "@last.ckpt"
    return [checkpoint, "-p", PROJECT, "-tk", "mc13_full_plus_256", "-dec", "multi-t5",
            "-nl", "26", "-enc", "perceiver-tf", "-sqr", "1", "-ff", "moe",
            "-wf", "4", "-nmoe", "8", "-kmoe", "2", "-act", "silu", "-epe", "rope",
            "-rp", "1", "-ac", "spec", "-hop", "300", "-atc", "1", "-pr", precision]


def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <in.wav> <out.json>", file=sys.stderr)
        sys.exit(1)
    in_wav, out_json = sys.argv[1], sys.argv[2]
    in_wav = os.path.abspath(in_wav)
    out_json = os.path.abspath(out_json)

    if not VENDOR.is_dir():
        sys.exit(f"source missing: {VENDOR} (run backends/yourmt3/setup.sh)")
    if not CKPT_PATH.is_file():
        sys.exit(f"model missing: {CKPT_PATH} (run backends/yourmt3/setup.sh)")
    if CKPT_PATH.stat().st_size != CKPT_SIZE or sha256_of(CKPT_PATH) != CKPT_SHA256:
        sys.exit(f"model file {CKPT_PATH} does not match the pinned size / sha256")

    scratch = Path(tempfile.mkdtemp(prefix="yourmt3_"))
    try:
        work = scratch / "work"           # the model code writes relative to the working directory
        ckpt_dir = work / "amt" / "logs" / PROJECT / EXP_ID / "checkpoints"
        ckpt_dir.mkdir(parents=True)
        os.symlink(CKPT_PATH, ckpt_dir / "last.ckpt")
        os.chdir(work)

        sys.path.insert(0, str(VENDOR / "amt" / "src"))
        sys.path.insert(0, str(VENDOR))
        import torch

        device = "cuda" if torch.cuda.is_available() else "cpu"

        # The checkpoint pickles a TaskManager object and numpy arrays/dtypes inside its hyper-parameters, so
        # torch.load(weights_only=True) is refused (see NOTES.md). The file is pinned by size and sha256 above;
        # only then is the unrestricted unpickler used. weights_only=True is tried first.
        real_load = torch.load
        load_mode = {"weights_only": None}

        def pinned_load(*a, **kw):
            kw.pop("weights_only", None)
            try:
                obj = real_load(*a, weights_only=True, **kw)
                load_mode["weights_only"] = True
                return obj
            except Exception as e:  # noqa: BLE001
                print(f"torch.load(weights_only=True) failed: {type(e).__name__}; using weights_only=False "
                      f"(file pinned by sha256)", file=sys.stderr)
                load_mode["weights_only"] = False
                return real_load(*a, weights_only=False, **kw)

        torch.load = pinned_load

        import model_helper  # from the vendored source; imports amt/src modules
        from model_helper import load_model_checkpoint
        from utils.audio import slice_padded_array
        from utils.event2note import merge_zipped_note_events_and_ties_to_notes
        from utils.note2event import mix_notes

        print(f"Loading {MODEL_NAME} on {device}...", file=sys.stderr)
        model = load_model_checkpoint(args=build_args("32"))
        torch.load = real_load
        model = model.to(device).eval()

        # transcribe(): the same steps as model_helper.transcribe, minus the MIDI file
        audio = load_audio(in_wav, model.audio_cfg["sample_rate"])
        audio_segments = slice_padded_array(audio, model.audio_cfg["input_frames"], model.audio_cfg["input_frames"])
        audio_segments = torch.from_numpy(audio_segments.astype("float32")).to(device).unsqueeze(1)
        with torch.no_grad():
            pred_token_arr, _ = model.inference_file(bsz=8, audio_segments=audio_segments)

        num_channels = model.task_manager.num_decoding_channels
        n_items = audio_segments.shape[0]
        start_secs_file = [model.audio_cfg["input_frames"] * i / model.audio_cfg["sample_rate"]
                           for i in range(n_items)]
        pred_notes_in_file = []
        n_err_cnt = Counter()
        for ch in range(num_channels):
            pred_token_arr_ch = [arr[:, ch, :] for arr in pred_token_arr]
            zipped, _events, _ne_err = model.task_manager.detokenize_list_batches(
                pred_token_arr_ch, start_secs_file, return_events=True)
            pred_notes_ch, n_err_cnt_ch = merge_zipped_note_events_and_ties_to_notes(zipped)
            pred_notes_in_file.append(pred_notes_ch)
            n_err_cnt += n_err_cnt_ch
        pred_notes = mix_notes(pred_notes_in_file)

        inverse_vocab = model.midi_output_inverse_vocab  # internal program -> (primary GM program, group name)
        notes = []
        for n in pred_notes:
            if n.is_drum:
                program, name = 128, "Drums"
            else:
                program, name = inverse_vocab.get(n.program, (n.program, f"Program {n.program}"))
            # the model does not predict velocity (it emits the onset flag, 1): use a fixed mid value
            vel = 64
            notes.append({
                "pitch": int(n.pitch),
                "onset": round(float(n.onset), 4),
                "offset": round(float(max(n.offset, n.onset)), 4),
                "velocity": min(127, max(1, vel)),
                "program": int(program),
                "is_drum": bool(n.is_drum),
                "instrument": str(name),
            })
        notes.sort(key=lambda d: (d["onset"], d["pitch"]))

        versions = {}
        for pkg in ("torch", "torchaudio", "lightning", "transformers"):
            try:
                versions[pkg] = metadata.version(pkg)
            except metadata.PackageNotFoundError:
                versions[pkg] = "unknown"

        output = create_empty(in_wav, backend="yourmt3")
        output["notes"] = notes
        output["meta"] = {  # mt.schema requires string values
            "device": device,
            "model": MODEL_NAME,
            "source": SOURCE_URL,
            "source_commit": source_commit(),
            "checkpoint_sha256": CKPT_SHA256,
            "weights_only": str(load_mode["weights_only"]),
            "decoding_errors": str(int(sum(n_err_cnt.values()))),
            "torch": versions["torch"],
            "torchaudio": versions["torchaudio"],
            "lightning": versions["lightning"],
            "transformers": versions["transformers"],
        }
        save_json(output, out_json)
        print(f"Detected {len(notes)} notes, saved to {out_json}", file=sys.stderr)
    finally:
        os.chdir(str(REPO_ROOT))
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
