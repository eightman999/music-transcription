# Stage 11a: YourMT3+ as a multi-instrument note detector (`backends/yourmt3/`)

Read `.rdsh/tasks/stage4_common.md` (rules), `mt/backends.py` (how a backend is discovered and run), and one existing
backend as the pattern (`backends/transkun/`: `setup.sh`, `run.py`, `NOTES.md`, `requirements.lock`).

## Why (operator's measurements and decisions)

- The operator asked for orchestral transcription. With the detectors installed today a synthetic five-part ensemble
  (272 notes) is found to 43 % (Transkun, precision 0.94) and 50 % (Basic Pitch, precision 0.65), and neither says which
  instrument played a note.
- The operator approved downloading YourMT3+ (multi-instrument transcription). Already done by the operator's assistant:
  - source: `backends/yourmt3/vendor/YourMT3-cpu/` = `https://huggingface.co/spaces/mimbres/YourMT3-cpu` at commit
    `bd69fbac7da881df0dfb67d8f4068a3d473df347`, cloned without the large files (3.9 MB; `vendor/` and `.venv/` are in
    `backends/yourmt3/.gitignore`);
  - one model: `data/models/yourmt3/yptf_moe_multi_nops_last.ckpt`, 561,544,628 bytes, sha256
    `ae38e415c79efd5592dcb9b658cdb99ddb11d4c4e1eaa364cab04a052473fc25` (verified). It is the Space's default model
    "YPTF.MoE+Multi (noPS)"; its arguments are in `vendor/YourMT3-cpu/app.py` lines 40 - 45.
- What reading the source showed: the inference path is `load_model_checkpoint` and `transcribe` in
  `vendor/YourMT3-cpu/model_helper.py` (imports from `amt/src`). With the default base name the T5 configuration is built
  in (`T5_BASE_CFG`), so building the model needs no network. `app.py` fetches videos through a subprocess: **never
  import or run `app.py`**. `utils/utils.py` (dataset download) and `utils/audio.py` (`sox`) are not on the inference path.
  The code expects the checkpoint at `amt/logs/2024/<exp id>/checkpoints/last.ckpt` relative to the working directory
  (now a 134-byte pointer file there) and writes a MIDI to `./model_output/`.
- Licences as displayed: weights repository and Space Apache-2.0, the GitHub repository GPL-3.0. For that reason the
  third-party source is **not committed**; `setup.sh` fetches it at the pinned commit.

## You own (may edit / create)

`backends/yourmt3/` (`setup.sh`, `run.py`, `NOTES.md`, `requirements.lock`; the `.gitignore` exists), `tests/
test_yourmt3_backend.py` (new), `scripts/make_ensemble.py` and `scripts/eval_ensemble.py` (new), `results/ensemble_*`
(new), `README.md` (one bullet in the backend list). You may commit (explicit paths only; never anything under `vendor/`,
`.venv/`, `data/`, `out/`, `_staging/`).
**Another agent is working at the same time** on `mt/score/*`, `mt/cli.py`, `.rdsh/tasks/stage4_common.md`, `README.md`
(Phase 1b section), `scripts/eval_cents.py`, `tests/test_score_cents.py`, `results/cents_*`: do not touch those files, do
not commit them, and do not run the full test suite while it works (run only your own test file; the operator runs the
full suite afterwards). For `README.md`, add your one bullet and commit only if `git diff README.md` shows nothing but
your line; otherwise leave the README alone and say so.
Do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`,
`mt/schema.py`, `mt/backends.py`.

## What to build

1. `setup.sh` (idempotent): a Python 3.11 venv with `uv` at `backends/yourmt3/.venv`; installs from PyPI only what the
   inference path imports: `torch`, `torchaudio`, `lightning`, `transformers`, `einops`, `librosa`, `mido`, `mir_eval`,
   `deprecated`, `wandb`, `mirdata`, `smart_open` (the last three are imported at module level by the source; they are
   not used). Nothing from the Space's top-level `requirements.txt` that belongs to the demo (no `yt-dlp`, no plugin zip,
   no `gradio`). If an import fails for a package not listed here, add the smallest fix and report it. Then: fetch the
   source at the pinned commit when `vendor/YourMT3-cpu` is missing (without large files), and verify the model file's
   size and sha256 (fetch it from `https://huggingface.co/mimbres/YourMT3/resolve/main/logs/2024/
   mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b36_nops/checkpoints/last.ckpt` only when missing).
   Write `requirements.lock` (`uv pip freeze`). The source and the model are already in place: on this machine the
   script must find them and download nothing but the Python packages.
2. `run.py <in.wav> <out.json>`:
   - sets `WANDB_MODE=disabled`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` before importing anything;
   - works in a scratch directory of its own (the model code writes relative to the working directory): it must not
     write inside `vendor/`; give the code the checkpoint through a symlink in the scratch tree;
   - loads the checkpoint with `torch.load(..., weights_only=True)` if that works for this file; if it does not, say
     exactly why in `NOTES.md` and in the report, and use the source's own loading;
   - builds the model with the arguments of the Space's default model (precision `32`; CPU unless CUDA is available; do
     not add MPS support in this stage), runs the inference as `transcribe` does, but takes the predicted notes
     directly instead of the MIDI file;
   - writes the project's detection JSON: `{"backend": "yourmt3", "audio": ..., "notes": [{"pitch", "onset", "offset",
     "velocity", "program", "is_drum", "instrument"}], "meta": {device, package versions, model name, source commit,
     checkpoint sha256}}`, notes sorted by onset then pitch. `program` is the General MIDI program the model assigns,
     `instrument` a readable name for it (the model's own program / group names from `config/vocabulary.py`), `is_drum`
     true for drum events (their `pitch` is the drum key).
3. `NOTES.md` in the style of the other backends: package and model facts, the three licence statements as displayed,
   what is and is not imported, measured wall time and peak memory on the ensemble below, known limits.

## Tests (`tests/test_yourmt3_backend.py`)

Skipped when `backends/yourmt3/.venv` or the model file is missing (as the other backend tests skip). On a short
synthetic clip made inside the test (two clearly different timbres, a few notes): `run_backend("yourmt3", ...)` produces
a valid JSON with at least one note, every note has the seven keys with sane types and `onset < offset`, and no file
appears under `vendor/` (compare a listing before and after).

## Measurement (`scripts/make_ensemble.py`, `scripts/eval_ensemble.py`, `results/ensemble_synth.md` + JSON)

- `scripts/make_ensemble.py`: copy the operator's generator from
  `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/micro/make_ensemble.py`
  unchanged except for a header line (it is an original test signal: a made-up chord progression, five synthetic voices
  flute-like, clarinet-like, string-like, brass-like, bass; 272 notes, 34 s; it also writes the truth JSON with the
  voice of every note).
- `scripts/eval_ensemble.py`: runs `transkun`, `basic_pitch` and `yourmt3` on the mix; scores each against the truth
  with "same pitch, onset within 80 ms" (each detected note used once): detected, correct, precision, recall, F1, recall
  per voice, and the kinds of extra detections (same pitch already sounding / an octave, twelfth or two octaves above a
  sounding note / an octave below / other). The operator measured for the first two: Transkun 125 detected, 117 correct,
  P 0.94 R 0.43 F1 0.59; Basic Pitch 210 detected, 137 correct, P 0.65 R 0.50 F1 0.57: your numbers for those two must
  reproduce these (report any difference).
- For `yourmt3` additionally: the instruments it reports (program / name, count), and a table truth voice x reported
  instrument for the correctly found notes, so that one can see whether each synthetic voice lands in one instrument.
  There is no right answer for "which instrument" on synthetic timbres; report the table, do not score it.
- Wall time and peak memory of the three backends on this clip.
- State in the result file that this is one easy synthetic clip (five clean voices, light echo, no percussion, no
  doubling) and says nothing yet about real orchestral recordings.

## Final report

What `setup.sh` installed (package versions of torch, torchaudio, lightning, transformers) and the size of the venv;
whether `weights_only=True` worked; your test file's result line; the ensemble table for the three backends, the
instrument tables, time and memory; confirmation that nothing under `vendor/` changed and nothing there is committed;
commit hash; every deviation; anything failed or unverified.
