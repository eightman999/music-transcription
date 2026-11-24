"""Beat helpers: cover a note range with a beat grid, beat positions, a MIDI-only beat tracker.

`midi_beats` is the "no audio model" candidate. It assumes a roughly steady tempo
(one global tempo from autocorrelation, with only the DP free to drift around it);
it will not follow strong rubato or tempo changes.
"""

import json
import math
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

FPS = 100
SIGMA_S = 0.020
LAM = 100.0


def cover(beats: Sequence[float], t_min: float, t_max: float) -> Tuple[List[float], int]:
    """Extend `beats` backwards with its first inter-beat interval and forwards with its
    last one until beats[0] <= t_min and beats[-1] >= t_max.

    Returns (new beat list, number of beats prepended)."""
    b = [float(x) for x in beats]
    if len(b) < 2:
        raise ValueError("cover needs at least two beats")
    first = b[1] - b[0]
    last = b[-1] - b[-2]
    if first <= 0 or last <= 0:
        raise ValueError("beats must be strictly increasing")
    n_pre = 0
    if b[0] > t_min:
        n_pre = int(math.ceil((b[0] - t_min) / first - 1e-9))
        b = [b[0] - first * k for k in range(n_pre, 0, -1)] + b
    if b[-1] < t_max:
        n_post = int(math.ceil((t_max - b[-1]) / last - 1e-9))
        b = b + [b[-1] + last * k for k in range(1, n_post + 1)]
    return b, n_pre


def beat_position(beats: Sequence[float], t):
    """Position of time(s) `t` in beats: index of the beat at or before t plus the linear
    fraction to the next beat. Before the first / after the last beat the first / last
    inter-beat interval is used to extrapolate (so the result can be negative or >= len-1).
    Scalar in, float out; array in, array out."""
    b = np.asarray(beats, dtype=float)
    tt = np.asarray(t, dtype=float)
    n = len(b)
    idx = np.clip(np.searchsorted(b, tt, side="right") - 1, 0, n - 2)
    left = b[idx]
    width = b[idx + 1] - b[idx]
    pos = idx + (tt - left) / width
    return float(pos) if np.ndim(t) == 0 else pos


def load_beat_json(path) -> Dict[str, Any]:
    """Read the output of a beat backend: {"beats": [...], "downbeats": [...], "meta": {...}}."""
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    return {
        "beats": [float(x) for x in d["beats"]],
        "downbeats": [float(x) for x in d.get("downbeats", [])],
        "meta": d.get("meta", {}),
    }


def _envelope(notes) -> np.ndarray:
    from scipy.ndimage import gaussian_filter1d

    t_end = max(n["onset"] for n in notes)
    env = np.zeros(int(round(t_end * FPS)) + 1)
    for n in notes:
        env[int(round(n["onset"] * FPS))] += n.get("velocity", 64) / 127.0
    return gaussian_filter1d(env, SIGMA_S * FPS, mode="constant", truncate=4.0)


def _global_tau(env: np.ndarray) -> int:
    lag_min = int(math.floor(FPS * 60.0 / 240.0))
    lag_max = int(math.ceil(FPS * 60.0 / 40.0))
    lag_max = min(lag_max, len(env) - 1)
    best, best_lag = -np.inf, None
    for lag in range(lag_min, lag_max + 1):
        bpm = 60.0 * FPS / lag
        prior = math.exp(-0.5 * (math.log2(bpm / 100.0) ** 2))
        ac = float(np.dot(env[:-lag], env[lag:]))
        v = ac * prior
        if v > best:
            best, best_lag = v, lag
    return best_lag


def _dp_beats(env: np.ndarray, tau: int, lam: float = LAM) -> List[int]:
    n = len(env)
    d_lo = max(1, int(math.ceil(tau / 2.0)))
    d_hi = int(math.floor(2.0 * tau))
    ds = np.arange(d_lo, d_hi + 1)
    pen = lam * np.log(ds / tau) ** 2
    score = np.zeros(n)
    back = np.full(n, -1, dtype=int)
    for t in range(n):
        lo = t - d_hi
        hi = t - d_lo
        best_v, best_p = 0.0, -1
        if hi >= 0:
            p0 = max(lo, 0)
            p = np.arange(p0, hi + 1)
            cand = score[p] - pen[t - p - d_lo]
            j = int(np.argmax(cand))
            if cand[j] > 0:
                best_v, best_p = float(cand[j]), int(p[j])
        score[t] = env[t] + best_v
        back[t] = best_p
    start = max(0, n - tau)
    t = start + int(np.argmax(score[start:]))
    out = []
    while t >= 0:
        out.append(t)
        t = back[t]
    return out[::-1]


def _pick_downbeats(beat_times: np.ndarray, notes) -> Tuple[int, int]:
    onsets = np.array([n["onset"] for n in notes])
    vel = np.array([n.get("velocity", 64) for n in notes], dtype=float)
    weight = vel * np.where(np.array([n["pitch"] for n in notes]) < 55, 2.0, 1.0)
    sal = np.zeros(len(beat_times))
    for i, bt in enumerate(beat_times):
        sal[i] = weight[np.abs(onsets - bt) <= 0.05].sum()
    cands = []
    for num in (2, 3, 4):
        if len(beat_times) < num:
            continue
        for k in range(num):
            mask = (np.arange(len(sal)) % num) == k
            if mask.all() or not mask.any():
                continue
            cands.append((float(sal[mask].mean() - sal[~mask].mean()), num, k))
    if not cands:
        return 4, 0
    cmax = max(c[0] for c in cands)
    pref = {4: 0, 2: 1, 3: 2}
    near = [c for c in cands if c[0] >= cmax * 0.95] if cmax > 0 else [c for c in cands if c[0] == cmax]
    near.sort(key=lambda c: (pref[c[1]], -c[0], c[2]))
    return near[0][1], near[0][2]


def midi_beats(notes) -> Dict[str, List[float]]:
    """MIDI-only beat tracker (onset envelope -> global tempo -> Ellis DP -> downbeats).

    Assumes a roughly steady tempo. `notes`: dicts with pitch/onset/offset/velocity.
    Returns {"beats": [...], "downbeats": [...]} in seconds (empty lists if the input
    is too short to estimate a tempo)."""
    notes = list(notes)
    if len(notes) < 2 or max(n["onset"] for n in notes) < 2.0:
        return {"beats": [], "downbeats": []}
    env = _envelope(notes)
    tau = _global_tau(env)
    if tau is None:
        return {"beats": [], "downbeats": []}
    frames = _dp_beats(env, tau)
    beat_times = np.array(frames) / FPS
    if len(beat_times) < 2:
        return {"beats": [], "downbeats": []}
    num, k = _pick_downbeats(beat_times, notes)
    return {"beats": [float(x) for x in beat_times], "downbeats": [float(x) for x in beat_times[k::num]]}


def subdivide3(beats: Sequence[float], downbeats: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Stage 7c: insert two equally spaced beats between consecutive beats (the beat is divided in three) and make
    every original beat a downbeat (the "3/4 tracked in one" reading). The last beat gets no successor, so it is
    followed by nothing. The input `downbeats` are not used. Returns (beats, downbeats)."""
    b = [float(x) for x in beats]
    out: List[float] = []
    for x, y in zip(b, b[1:]):
        out += [x, x + (y - x) / 3, x + 2 * (y - x) / 3]
    out += b[-1:]
    return out, list(b)


def _beat_salience(beat_times: np.ndarray, notes) -> np.ndarray:
    """Salience of each beat as in `_pick_downbeats`: velocity of the onsets within 50 ms, bass notes (MIDI < 55) twice."""
    if len(notes) == 0:
        return np.zeros(len(beat_times))
    onsets = np.array([n["onset"] for n in notes])
    vel = np.array([n.get("velocity", 64) for n in notes], dtype=float)
    weight = vel * np.where(np.array([n["pitch"] for n in notes]) < 55, 2.0, 1.0)
    return np.array([weight[np.abs(onsets - bt) <= 0.05].sum() for bt in beat_times])


def group_pulses(beats: Sequence[float], downbeats: Sequence[float], notes, compound_bar: int = 2):
    """Stage 8a: the tracked beats are the eighths of a compound meter. Returns (grouped beats, compound_bar, bar phase,
    info). The grouping phase is the residue (beat index modulo 3) holding the most tracker downbeats (within 70 ms of a
    beat); with no downbeats or a tie, the residue with the largest summed `_pick_downbeats`-style salience. The grouped
    beats are `beats[phase::3]`. The bar phase is the residue modulo `compound_bar` of the grouped beats with the largest
    mean salience (ties: the smallest). info = {"phase", "bar_phase", "salience" (summed per grouping residue),
    "bar_salience" (mean per bar residue)}."""
    b = np.asarray(list(beats), dtype=float)
    if len(b) < 3:
        raise ValueError("group_pulses needs at least three beats")
    sal = _beat_salience(b, notes)
    sums = [float(sal[np.arange(len(b)) % 3 == r].sum()) for r in range(3)]
    idx = set()
    for d in downbeats:
        i = int(np.argmin(np.abs(b - d)))
        if abs(b[i] - d) <= 0.070:
            idx.add(i)
    counts = [sum(1 for i in idx if i % 3 == r) for r in range(3)]
    top = max(counts)
    winners = [r for r in range(3) if counts[r] == top]
    phase = winners[0] if top > 0 and len(winners) == 1 else int(np.argmax(sums))
    g = b[phase::3]
    if len(g) < 2:
        g = np.array([g[0], g[0] + 3.0 * float(np.median(np.diff(b)))])
    gs = _beat_salience(g, notes)
    means = [float(gs[np.arange(len(g)) % compound_bar == r].mean()) if (np.arange(len(g)) % compound_bar == r).any() else -np.inf
             for r in range(compound_bar)]
    bar_phase = int(np.argmax(means))
    info = {"phase": int(phase), "bar_phase": bar_phase, "salience": sums,
            "bar_salience": [m if np.isfinite(m) else None for m in means]}
    return [float(x) for x in g], compound_bar, bar_phase, info
