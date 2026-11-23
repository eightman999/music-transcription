# beat_this + madmom DBN (candidate C of stage 5b)

`run.py` is a thin wrapper of `../beat_this/run.py` with `--dbn` (`File2Beats(dbn=True)`, `meta.dbn = true`); the same logic is
reachable as `<this venv>/bin/python ../beat_this/run.py in.wav out.json final0 --dbn`. Run it with this directory's `.venv`.

## Install (approach 1 of at most 2 allowed: succeeded)
- `uv venv --python 3.11`, the packages of `../beat_this/requirements.lock`, then `cython setuptools wheel`, then
  `uv pip install --no-build-isolation git+https://github.com/CPJKU/madmom.git` (the route the beat_this README recommends:
  the PyPI release supports Python < 3.10 only). Built madmom 0.17.dev0 at commit 27f032e against numpy 2.4.6; no errors.
- `setup.sh` reproduces it; `requirements.lock` is the resulting freeze. Nothing was written outside the repository.

## Behaviour
- DBN settings are beat_this's: beats_per_bar [3, 4], 55-215 BPM, fps 50, transition_lambda 100.
- The DBN needs float64 tensors, which MPS does not support: `run.py` falls back to CPU automatically (a `[warn]` line on stderr).
- DBN output has a regular grid (downbeats every 3 or 4 beats) and tempo limits; the plain backend does not.
