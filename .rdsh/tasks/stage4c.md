# Stage 4c: audio beat / downbeat tracker backend (`beat_this`)

Read `.rdsh/tasks/stage4_common.md` first: its rules are part of this brief (you do not need the score JSON here).
Then read `backends/transkun/setup.sh`, `backends/transkun/run.py`, `backends/transkun/NOTES.md` to see how a learned backend
is packaged in this project.

## You own (may edit / create)

Only the directory `beat_backends/beat_this/` (new; note: **not** under `backends/`, which is auto-discovered as note
detectors) and `_staging/models/beat_this/`. **Do not run any git command that writes.** Two other agents work at the same time
on `mt/score/`, `mt/cli.py` and `scripts/fetch_asap_subset.py`: do not touch those, nor `mt/`, `scripts/`, `tests/`.

## The model

`beat_this` by CPJKU (ISMIR 2024, "Beat This! Accurate beat tracking without DBN postprocessing"),
`https://github.com/CPJKU/beat_this`. **Read its README before installing**: follow the installation it documents, do not rely
on memory. Use only the official repository / package and the checkpoint URL that the package itself references.

## Deliverables in `beat_backends/beat_this/`

1. `setup.sh`: idempotent. `uv venv --python 3.11 beat_backends/beat_this/.venv`, installs with
   `uv pip install --python beat_backends/beat_this/.venv/bin/python ...`, and fetches the checkpoint into a models directory.
   Models directory: environment variable `MT_MODELS_DIR` if set, else `data/models` when it is writable, else
   `_staging/models`; the checkpoint goes to `<models dir>/beat_this/`. In your sandbox `data/` is not writable, so it will land
   in `_staging/models/beat_this/`: that is expected, the operator moves it later. **Nothing may be downloaded into the home
   directory** (no `~/.cache/torch`): pass an explicit checkpoint path / set `TORCH_HOME` inside the scripts as needed.
2. `requirements.lock`: `uv pip freeze` of that venv.
3. `run.py <in.wav> <out.json>`: runs under `beat_backends/beat_this/.venv/bin/python`, needs nothing from the core `.venv`.
   Looks for the checkpoint in `$MT_MODELS_DIR/beat_this`, `data/models/beat_this`, `_staging/models/beat_this` (in this order).
   Output: `{"backend": "beat_this", "audio": "<file name>", "beats": [seconds...], "downbeats": [seconds...],
   "meta": {"device": "...", "package": "beat_this", "version": "...", "checkpoint": "<file name>"}}`, both lists sorted.
   Use Apple MPS if it works for this model, otherwise CPU; state which one actually ran. Without the optional DBN
   postprocessing (it needs madmom, which we do not install).
4. `NOTES.md` (Japanese, short): package version / commit, checkpoint name, size, source URL, sha256; licence of the code and of
   the weights as stated by the source; device; and, **quoted from the README or paper, the list of datasets the checkpoint was
   trained on. State explicitly whether ASAP and MAESTRO are among them** (our evaluation set is taken from ASAP, so this
   decides whether the evaluation is in-distribution), and which checkpoint variants exist. If the source does not say, write
   "記載なし". Do not guess.

Try at most two install approaches. If both fail: write the real error messages into `NOTES.md`, report "not installable",
and do not fake a `run.py`.

## Verification (run all, report real output)

- `bash beat_backends/beat_this/setup.sh` twice (second run must be harmless).
- `beat_backends/beat_this/.venv/bin/python beat_backends/beat_this/run.py data/sanity/scarlatti_k525.wav _staging/beat_sanity.json`
  then print: number of beats, number of downbeats, first 8 beats, median inter-beat interval, wall time, device.
- Sanity of the output: beats strictly increasing; every downbeat is one of the beats (within 1 ms); the median number of
  beats between consecutive downbeats.
- `du -sh beat_backends/beat_this/.venv _staging/models/beat_this` and `ls -la ~/.cache/torch 2>&1 | head` (to show nothing new
  was written to the home directory).

## Final report

The commands and their real output listed above, the training-dataset statement copied from `NOTES.md`, anything that failed
or is unverified.
