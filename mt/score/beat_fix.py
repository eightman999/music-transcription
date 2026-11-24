"""Candidates for making a beat tracker's output metrically consistent (phase 1b, stage 5b).

Nothing here is tuned: the thresholds are fixed hypotheses that a later stage measures on a development set.

- `local_period` : L(t), the local beat period (length-weighted median of the nearby inter-beat intervals).
- `dedupe`       : candidate A, drop near-duplicate beats.
- `unify_level`  : candidate B, additionally insert missing beats and thin out double-tempo runs.

Both take and return `(beats, downbeats)` in seconds. Downbeats are matched to beats by nearest time.
"""

import math
from collections import Counter
from typing import List, Optional, Sequence, Tuple

import numpy as np

WINDOW_S = 15.0  # L(t) looks at IBIs whose midpoint is within this many seconds of t
DUP_FRAC = 0.4  # dedupe: drop a beat closer than DUP_FRAC * L(t) to the previously kept one
MAX_PASSES = 3  # unify_level
SNAP_FRAC = 0.15  # inserted beats snap to an onset within SNAP_FRAC * IBI
_DB_MATCH_S = 0.02  # a downbeat belongs to the beat nearest to it if that is closer than this


def _weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    order = np.argsort(values, kind="stable")
    v = values[order]
    cw = np.cumsum(weights[order])
    return float(v[int(np.searchsorted(cw, 0.5 * cw[-1], side="left"))])


def local_period(beats: Sequence[float], t) -> np.ndarray:
    """L(t): weighted median of the inter-beat intervals whose midpoint lies within 15 s of `t`,
    each interval weighted by its own length (the period covering the most time wins, not the most
    frequent one). If no interval qualifies, the interval with the nearest midpoint is used.
    Scalar in, float out; array in, array out. Needs at least two beats."""
    b = np.asarray(beats, dtype=float)
    if len(b) < 2:
        raise ValueError("local_period needs at least two beats")
    ibi = np.diff(b)
    mid = 0.5 * (b[:-1] + b[1:])
    tt = np.atleast_1d(np.asarray(t, dtype=float))
    out = np.empty(len(tt))
    for k, x in enumerate(tt):
        sel = np.abs(mid - x) <= WINDOW_S
        if sel.any():
            out[k] = _weighted_median(ibi[sel], ibi[sel])
        else:
            out[k] = ibi[int(np.argmin(np.abs(mid - x)))]
    return float(out[0]) if np.ndim(t) == 0 else out


def _flags(beats: np.ndarray, downbeats: Sequence[float]) -> np.ndarray:
    """Boolean per beat: is it (the nearest beat of) a downbeat."""
    f = np.zeros(len(beats), dtype=bool)
    for d in downbeats:
        j = int(np.argmin(np.abs(beats - d)))
        if abs(beats[j] - d) <= _DB_MATCH_S:
            f[j] = True
    return f


def _prep(beats, downbeats) -> Tuple[np.ndarray, np.ndarray]:
    b = np.asarray(list(beats), dtype=float)
    if len(b) and np.any(np.diff(b) <= 0):
        raise ValueError("beats must be strictly increasing")
    return b, _flags(b, downbeats)


def _out(b: np.ndarray, f: np.ndarray) -> Tuple[List[float], List[float]]:
    return [float(x) for x in b], [float(x) for x in b[f]]


def _dedupe(b: np.ndarray, f: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    if len(b) < 3:
        return b, f
    L = local_period(b, b)  # computed once on the input: the weighted median ignores the duplicates
    kept = [0]
    for i in range(1, len(b)):
        if b[i] - b[kept[-1]] < DUP_FRAC * L[i]:
            if f[i] and not f[kept[-1]]:
                kept[-1] = i  # keep the downbeat, drop the earlier plain beat
            # else: drop beat i
        else:
            kept.append(i)
    kept = np.asarray(kept)
    return b[kept], f[kept]


def dedupe(beats: Sequence[float], downbeats: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Candidate A. Walk the beats in time order and drop a beat whose distance to the previously kept
    beat is below 0.4 * L(t) (L = `local_period`). When the beat to be dropped is a downbeat and the
    previously kept one is not, the previous one is dropped instead. Downbeats that lose their beat
    are removed."""
    b, f = _prep(beats, downbeats)
    b, f = _dedupe(b, f)
    return _out(b, f)


def unify_level(
    beats: Sequence[float], downbeats: Sequence[float], onsets: Optional[Sequence[float]] = None
) -> Tuple[List[float], List[float]]:
    """Candidate B. `dedupe`, then up to 3 passes (stopping when a pass changes nothing); each pass
    recomputes L(t) and classifies every IBI by r = IBI / L(midpoint):

    - 1.7 <= r <= 2.4: insert one beat at the midpoint; 2.6 <= r <= 3.4: two at the thirds. With
      `onsets` given, an inserted beat moves to the nearest onset if one lies within 0.15 * IBI.
    - a run of two or more consecutive IBIs with 0.4 <= r < 0.75 (double tempo): keep every other beat
      of the run; the kept phase is the one holding more tracker downbeats (tie: the phase of the
      beat that starts the run).
    - everything else (0.75 <= r < 1.7, expressive timing) is left untouched.

    Downbeats on removed beats are removed; inserted beats are never downbeats.

    Limitation: L(t) adapts within 15 s, so a stretch longer than about 30 s that is tracked at the
    wrong metrical level throughout is NOT corrected (there is deliberately no global rule). This is
    measured in a later stage."""
    b, f = _prep(beats, downbeats)
    b, f = _dedupe(b, f)
    on = None if onsets is None or len(onsets) == 0 else np.sort(np.asarray(list(onsets), dtype=float))
    for _ in range(MAX_PASSES):
        if len(b) < 3:
            break
        ibi = np.diff(b)
        mid = 0.5 * (b[:-1] + b[1:])
        r = ibi / local_period(b, mid)
        n_ibi = len(ibi)
        # runs of double-tempo IBIs
        remove = np.zeros(len(b), dtype=bool)
        i = 0
        while i < n_ibi:
            if 0.4 <= r[i] < 0.75:
                j = i
                while j + 1 < n_ibi and 0.4 <= r[j + 1] < 0.75:
                    j += 1
                if j - i + 1 >= 2:
                    idx = np.arange(i, j + 2)  # beats of the run
                    ph0, ph1 = idx[0::2], idx[1::2]
                    drop = ph1 if f[ph0].sum() >= f[ph1].sum() else ph0
                    remove[drop] = True
                i = j + 1
            else:
                i += 1
        # missing beats
        new_t: List[float] = []
        new_f: List[bool] = []
        changed = bool(remove.any())
        for k in range(len(b)):
            if not remove[k]:
                new_t.append(float(b[k]))
                new_f.append(bool(f[k]))
            if k < n_ibi and not remove[k] and not remove[k + 1]:
                n_ins = 1 if 1.7 <= r[k] <= 2.4 else (2 if 2.6 <= r[k] <= 3.4 else 0)
                if n_ins:
                    ins = [b[k] + ibi[k] * (m + 1) / (n_ins + 1) for m in range(n_ins)]
                    if on is not None:
                        ins = _snap(ins, on, b[k], b[k + 1], SNAP_FRAC * ibi[k])
                    new_t += ins
                    new_f += [False] * n_ins
                    changed = True
        if not changed:
            break
        b, f = np.asarray(new_t), np.asarray(new_f, dtype=bool)
    return _out(b, f)


def _snap(ins: List[float], on: np.ndarray, lo: float, hi: float, tol: float) -> List[float]:
    out = []
    prev = lo
    for k, x in enumerate(ins):
        j = int(np.searchsorted(on, x))
        cands = [on[m] for m in (j - 1, j) if 0 <= m < len(on)]
        best = min(cands, key=lambda c: abs(c - x)) if cands else None
        y = float(best) if best is not None and abs(best - x) <= tol else x
        nxt = ins[k + 1] if k + 1 < len(ins) else hi
        if not (prev < y < nxt):  # never reorder or collide with a neighbour
            y = x
        out.append(y)
        prev = y
    return out


# ---- stage 8a: `regrid` (one beat level for the whole piece) ----

REGRID_NORMAL = (0.75, 1.35)  # an IBI / G in this range is "normal"
REGRID_MIN_ANCHOR = 8  # consecutive normal intervals that make an anchor
REGRID_STEP = (0.7, 1.4)  # DP steps and the autocorrelation lag search, in units of the period
REGRID_MIN_TAU_GAP = 4.0  # a gap shorter than this many G has no own period estimate
REGRID_EDGE_S = 0.08  # onsets this close to a gap's ends (4 sigma of the envelope) do not count as the gap's own
REGRID_PHASE_KEEP = 0.97  # a phase-keeping path wins when its score is at least this share of the best score


def _regrid_env(notes, t_end: float) -> np.ndarray:
    """The onset envelope of `beats._envelope` (same FPS / smoothing), padded with zeros to cover `t_end`."""
    from mt.score.beats import FPS, _envelope

    n = int(round(t_end * FPS)) + 2
    env = _envelope(notes) if len(notes) else np.zeros(1)
    if len(env) < n:
        env = np.concatenate([env, np.zeros(n - len(env))])
    return env


def _regrid_tau(seg: np.ndarray, G: float, empty: bool = False) -> float:
    """Period (frames) of a gap: the lag in [0.7 G, 1.4 G] with the highest autocorrelation of the gap's envelope;
    G itself when the gap is shorter than 4 G or its envelope is empty (`empty`: no onset inside the gap)."""
    from mt.score.beats import FPS

    g = G * FPS
    if len(seg) < REGRID_MIN_TAU_GAP * g or empty or not np.any(seg > 0):
        return max(1.0, g)
    lo, hi = int(math.ceil(REGRID_STEP[0] * g)), min(int(math.floor(REGRID_STEP[1] * g)), len(seg) - 1)
    if hi < lo:
        return max(1.0, g)
    lags = np.arange(lo, hi + 1)
    ac = np.asarray([float(np.dot(seg[:-l], seg[l:])) for l in lags])
    j = int(np.argmax(ac))
    tau = float(lags[j])
    if 0 < j < len(ac) - 1:  # parabolic peak interpolation: the true period is rarely a whole number of frames
        den = ac[j - 1] - 2 * ac[j] + ac[j + 1]
        if den < 0:
            tau += float(np.clip(0.5 * (ac[j - 1] - ac[j + 1]) / den, -0.5, 0.5))
    return tau


def _regrid_dp(env: np.ndarray, tau: float, nb: int, fixed_end: bool):
    """Ellis recursion (`beats._dp_beats`, same LAM) from frame 0 with steps in [0.7 tau, 1.4 tau]; the state also
    carries the step count modulo `nb`. Returns {k: (score, frames)} for the end states k of a fixed end (frame
    len-1), or {None: (score, frames)} for a free end (as `_dp_beats`: best score within the last tau frames).
    Empty dict when no path exists."""
    from mt.score.beats import LAM

    n = len(env)
    d_lo = max(1, int(math.ceil(REGRID_STEP[0] * tau)))
    d_hi = int(math.floor(REGRID_STEP[1] * tau))
    ds = np.arange(d_lo, d_hi + 1)
    pen = LAM * np.log(ds / tau) ** 2
    S = np.full((n, nb), -np.inf)
    back = np.full((n, nb), -1, dtype=int)
    S[0, 0] = env[0]
    ks_prev = (np.arange(nb) - 1) % nb
    for t in range(1, n):
        p = t - ds
        ok = p >= 0
        if not ok.any():
            continue
        p, pe = p[ok], pen[ok]
        cand = S[p][:, ks_prev] - pe[:, None]  # (n_steps, nb): state k comes from state k - 1
        j = np.argmax(cand, axis=0)
        v = cand[j, np.arange(nb)]
        good = np.isfinite(v)
        S[t, good] = env[t] + v[good]
        back[t, good] = p[j][good]

    def trace(t, k):
        out = []
        while t >= 0:
            out.append(t)
            t, k = back[t, k], (k - 1) % nb
            if t < 0:
                break
        return out[::-1]

    res = {}
    if fixed_end:
        for k in range(nb):
            if np.isfinite(S[n - 1, k]):
                res[k] = (float(S[n - 1, k]), trace(n - 1, k))
    else:
        start = max(1, n - int(round(tau)))
        win = S[start:, 0] if nb == 1 else S[start:].max(axis=1)
        if np.isfinite(win).any():
            t = start + int(np.argmax(win))
            k = int(np.argmax(S[t]))
            res[None] = (float(S[t, k]), trace(t, k))
    return res


def _anchor_phase(f: np.ndarray, s: int, e: int):
    """(bar length in beats, residue of the downbeats mod it, stable) of the tracker downbeats on beats s..e;
    (None, None, False) when the anchor has fewer than two downbeats or no distance of 2, 3 or 4."""
    idx = np.flatnonzero(f[s:e + 1]) + s
    if len(idx) < 2:
        return None, None, False
    diffs = Counter(int(y - x) for x, y in zip(idx, idx[1:]) if y - x in (2, 3, 4))
    if not diffs:
        return None, None, False
    best = max(diffs.values())
    nb = min(k for k, v in diffs.items() if v == best)
    res = Counter(int(i) % nb for i in idx)
    r, c = max(res.items(), key=lambda kv: (kv[1], -kv[0]))
    return nb, r, c >= 0.7 * len(idx)



# ---- stage 8b: tracker beats inside a gap are waypoints ----

REGRID_WP_TOL = 0.15  # a tracker beat is a waypoint when |d - n tau| <= 0.15 n tau
REGRID_WP_N = 4  # n in 1..4 for the first candidate after a waypoint
REGRID_WP_N_MERGED = 8  # n in 1..8 after at least one skipped beat (merged stretch)


def _wp_count(d: float, tau: float, n_max: int):
    """The n in 1..n_max with |d - n tau| <= 0.15 n tau (smaller relative error when two qualify); None if none."""
    best = None
    for n in range(1, n_max + 1):
        err = abs(d - n * tau) / (n * tau)
        if err <= REGRID_WP_TOL + 1e-12 and (best is None or err < best[0]):
            best = (err, n)
    return None if best is None else best[1]


def _regrid_dp_n(env: np.ndarray, tau: float, n: int):
    """The Ellis recursion over exactly `n` steps (each in [0.7 tau, 1.4 tau] frames) from frame 0 to the last frame of
    `env`. Returns the frames (n + 1 of them) or None when no such path exists."""
    from mt.score.beats import LAM

    T = len(env)
    d_lo = max(1, int(math.ceil(REGRID_STEP[0] * tau)))
    d_hi = int(math.floor(REGRID_STEP[1] * tau))
    ds = np.arange(d_lo, d_hi + 1)
    pen = LAM * np.log(ds / tau) ** 2
    S = np.full((T, n + 1), -np.inf)
    back = np.full((T, n + 1), -1, dtype=int)
    S[0, 0] = env[0]
    for t in range(1, T):
        p = t - ds
        ok = p >= 0
        if not ok.any():
            continue
        p, pe = p[ok], pen[ok]
        cand = S[p][:, :-1] - pe[:, None]  # state j comes from state j - 1
        j = np.argmax(cand, axis=0)
        v = cand[j, np.arange(n)]
        good = np.isfinite(v)
        S[t, 1:][good] = env[t] + v[good]
        back[t, 1:][good] = p[j][good]
    if not np.isfinite(S[T - 1, n]):
        return None, None
    out, t, k = [], T - 1, n
    while t >= 0:
        out.append(t)
        t, k = back[t, k], k - 1
    return out[::-1], float(S[T - 1, n])


def _wp_stretch(env, t0: float, t1: float, n: int, tau: float, notes_on):
    """Interior pulse times of a stretch between two waypoints (times t0 < t1) with exactly `n` steps: the recursion
    restricted to n steps when the stretch holds onsets (and a path exists), evenly spaced otherwise."""
    from mt.score.beats import FPS

    if n <= 1:
        return []
    even = [t0 + (t1 - t0) * k / n for k in range(1, n)]
    if not any(t0 + REGRID_EDGE_S < x < t1 - REGRID_EDGE_S for x in notes_on):
        return even
    g0, g1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    path, _ = _regrid_dp_n(env[g0:g1 + 1], tau, n)
    if path is None:
        return even
    return [(g0 + q) / FPS for q in path[1:-1]]



# ---- stage 8c: an ambiguous pulse count is decided by the bar phase on both sides ----

REGRID_CAND_TOL = 0.25  # candidate counts of an unforced stretch: |d - n tau| <= 0.25 n tau
REGRID_EVIDENCE_PULSES = 24  # tracker downbeats on the last / next 24 pulses (tracker beats) count as evidence
REGRID_EVIDENCE_MIN, REGRID_EVIDENCE_SHARE = 3, 0.7


def _stretch_candidates(d: float, tau: float) -> List[int]:
    """Every n >= 1 with |d - n tau| <= 0.25 n tau, nearest (smallest |d - n tau|) first."""
    out = [n for n in range(1, int(math.ceil(d / (tau * (1 - REGRID_CAND_TOL)))) + 1) if abs(d - n * tau) <= REGRID_CAND_TOL * n * tau + 1e-12]
    return sorted(out, key=lambda n: (abs(d - n * tau), n))


def _dominant(values, nb: int):
    """(residue, share, count) of the most frequent residue modulo nb of `values`, or None when fewer than 3 values or
    fewer than 70 % on one residue."""
    if len(values) < REGRID_EVIDENCE_MIN:
        return None
    c = Counter(int(v) % nb for v in values)
    r, m = max(c.items(), key=lambda kv: (kv[1], -kv[0]))
    return (r, m / len(values), len(values)) if m >= REGRID_EVIDENCE_SHARE * len(values) else None


def _resolve_unforced(b, f, i0, i1, fixed_end, tau_s, nb, left, right, wps, stretches) -> None:
    """Set the count of every unforced waypoint entry (n is None or not forced) in place, in order; record `stretches`."""
    idx = {i0: 0}  # pulse index (relative to the gap's first fixed beat) of the tracker beats that are anchors / waypoints
    for pos, (k, n, forced) in enumerate(wps):
        k0 = wps[pos - 1][0] if pos else i0
        if forced:
            idx[k] = idx[k0] + n
            continue
        d = float(b[k] - b[k0])
        cands = _stretch_candidates(d, tau_s)
        rec = {"t0": float(b[k0]), "t1": float(b[k]), "candidates": cands, "chosen": None, "by": "nearest", "before": None, "after": None}
        chosen = cands[0] if cands else (n if n else 1)
        if len(cands) > 1 and nb > 1:
            start = idx[k0]
            lo = start - (REGRID_EVIDENCE_PULSES - 1)
            before = []  # pulse indices of tracker downbeats on the last 24 pulses before the stretch (anchor beats, waypoints)
            if left is not None:
                before += [j - i0 for j in range(left[0], i0 + 1) if f[j] and j - i0 >= lo]
            before += [idx[w[0]] for w in wps[:pos] if f[w[0]] and idx[w[0]] >= lo]
            after, dist, taken = [], 0, 0  # distances (pulses) from the stretch's end of the next 24 anchor beats / waypoints
            if f[k]:
                after.append(0)
            q = pos + 1
            while q < len(wps) and taken < REGRID_EVIDENCE_PULSES and wps[q][2]:
                dist += wps[q][1]
                taken += 1
                if f[wps[q][0]]:
                    after.append(dist)
                q += 1
            if q >= len(wps) and fixed_end and right is not None and wps[-1][0] == i1:
                for jj in range(i1 + 1, right[1] + 1):
                    if taken >= REGRID_EVIDENCE_PULSES:
                        break
                    dist += 1
                    taken += 1
                    if f[jj]:
                        after.append(dist)
            ev_b, ev_a = _dominant(before, nb), _dominant(after, nb)
            rec["before"] = list(ev_b) if ev_b else None
            rec["after"] = list(ev_a) if ev_a else None
            if ev_b and ev_a:
                ok = [c for c in cands if (start + c + ev_a[0]) % nb == ev_b[0]]
                if ok:
                    chosen, rec["by"] = ok[0], "phase"
        rec["chosen"] = int(chosen)
        wps[pos][1] = int(chosen)
        idx[k] = idx[k0] + int(chosen)
        stretches.append(rec)


def _regrid_waypoints(b, f, i0: int, i1: int, fixed_end: bool, tau: float, env, onsets, nb: int, phase_req, left=None, right=None):
    """Stage 8b: walk the tracker beats of a gap with a fixed first beat i0. Returns (points, info) where points =
    [(time, is_downbeat)] for everything after beat i0 (up to, not including, i1 for a fixed end; including the last
    waypoint for a free end)."""
    from mt.score.beats import FPS

    tau_s = tau / FPS
    last = i0
    wps = []  # [beat index, n, forced]
    skipped = 0
    merged = False
    for k in range(i0 + 1, i1 + 1):
        d = float(b[k] - b[last])
        n = _wp_count(d, tau_s, REGRID_WP_N_MERGED if merged else REGRID_WP_N)
        if n is None:
            if k < i1 or not fixed_end:
                skipped += 1
            merged = True
            continue
        wps.append([k, n, not merged])
        last, merged = k, False
    reached = bool(wps) and wps[-1][0] == i1 if fixed_end else True
    stretches = []
    if fixed_end and not reached:  # stage 8c: the final stretch is unforced; free recursion only when no count is within 25 %
        prev_k = wps[-1][0] if wps else i0
        if _stretch_candidates(float(b[i1] - b[prev_k]), tau_s):
            wps.append([i1, None, False])
            reached = True
    _resolve_unforced(b, f, i0, i1, fixed_end, tau_s, nb, left, right, wps, stretches)
    points, steps, prev = [], 0, i0
    for k, n, _ in wps:
        inner = _wp_stretch(env, float(b[prev]), float(b[k]), n, tau, onsets)
        points += [(x, False) for x in inner]
        steps += n
        if not (fixed_end and k == i1):
            points.append((float(b[k]), bool(f[k])))
        prev = k
    info = {"waypoints": len([1 for k, _, _ in wps if not (fixed_end and k == i1)]), "fallback": 0, "skipped": skipped,
            "phase_kept": None, "score": None, "score_best": None, "stretches": stretches}
    if fixed_end and not reached:  # the final stretch: the stage 8a recursion, free count
        g0, g1 = int(round(b[prev] * FPS)), int(round(b[i1] * FPS))
        seg = env[g0:g1 + 1]
        res = _regrid_dp(seg, tau, nb, True)
        info["fallback"] = 1
        if res:
            req = None if phase_req is None else (phase_req - steps) % nb
            k_best = max(res, key=lambda q: res[q][0])
            best, chosen = res[k_best][0], res[k_best]
            if req is not None:
                info["phase_kept"] = bool(k_best == req)
                if req in res and best - res[req][0] <= (1.0 - REGRID_PHASE_KEEP) * abs(best):
                    chosen, info["phase_kept"] = res[req], True
            info["score"], info["score_best"] = float(chosen[0]), float(best)
            pts = [(g0 + q) / FPS for q in chosen[1][1:-1]]
            points += [(x, False) for x in pts]
            steps += len(chosen[1]) - 1
        else:  # no path: keep the tracker's own beats of the stretch
            points += [(float(b[k]), bool(f[k])) for k in range(prev + 1, i1)]
            steps += i1 - prev
    elif fixed_end:
        info["phase_kept"] = None if phase_req is None else bool(steps % nb == phase_req)
    if not fixed_end and wps and wps[-1][0] < len(b) - 1:  # free end: the beats after the last waypoint, free recursion
        g0, g1 = int(round(b[prev] * FPS)), int(round(b[i1] * FPS))
        res = _regrid_dp(env[g0:g1 + 1], tau, 1, False)
        info["fallback"] = 1
        if res:
            chosen = next(iter(res.values()))
            points += [(float((g0 + q) / FPS), False) for q in chosen[1][1:]]
            steps += len(chosen[1]) - 1
            info["score"] = info["score_best"] = float(chosen[0])
    elif not fixed_end and not wps:
        g0, g1 = int(round(b[i0] * FPS)), int(round(b[i1] * FPS))
        res = _regrid_dp(env[g0:g1 + 1], tau, 1, False)
        info["fallback"] = 1
        if res:
            chosen = next(iter(res.values()))
            points += [(float((g0 + q) / FPS), False) for q in chosen[1][1:]]
            steps += len(chosen[1]) - 1
            info["score"] = info["score_best"] = float(chosen[0])
    info["n_after"] = int(steps if fixed_end else len(points) - 0)
    return points, info


def regrid(
    beats: Sequence[float], downbeats: Sequence[float], notes
) -> Tuple[List[float], List[float], dict]:
    """Stage 8a. Keep the tracker's beats where it sits at the piece's main level and re-track the rest on the onsets.

    1. `dedupe`; G = median inter-beat interval; an interval is normal when 0.75 <= IBI / G <= 1.35; an *anchor* is a
       maximal run of at least 8 consecutive normal intervals (its beats stay). No anchor, or anchors covering the
       whole piece: the deduped input is returned (`info["gaps"] == []`).
    2. A *gap* is the stretch between two anchors (and the stretch before the first / after the last anchor, which has
       one fixed end only).
    3. In a gap the pulses come from an Ellis DP on the onset envelope (`beats._envelope`): period tau = lag in
       [0.7 G, 1.4 G] of highest autocorrelation inside the gap (G when the gap is shorter than 4 G or silent), steps in
       [0.7 tau, 1.4 tau], the path starts / ends on the fixed beats. The state carries the step count modulo `nb`
       (bar length in beats of the neighbouring anchors, when both agree and are 2, 3 or 4, else 1). When both
       anchors have a stable downbeat phase (>= 70 % on one residue) the path that keeps the phase across the gap is
       taken if its score is within 3 % of the best score (best - phase <= 0.03 |best|; this also covers
       non-positive scores), else the best path. Tracker downbeats inside a gap are dropped.
    4. Returns (beats, downbeats, info). `info` = {"G", "anchors": [[t0, t1, n_beats]], "gaps": [{"t0", "t1", "tau"
       (seconds), "n_before" (tracker intervals), "n_after" (intervals after regrid), "nb", "phase_kept" (true / false /
       null when no phase rule applies), "score", "score_best"}]}. A gap in which no path exists is left unchanged
       (`score` null).

    `notes`: dicts with onset (and optionally velocity)."""
    from mt.score.beats import FPS

    b, f = _prep(beats, downbeats)
    b, f = _dedupe(b, f)
    notes = list(notes)
    info: dict = {"G": None, "anchors": [], "gaps": []}
    if len(b) < 3:
        return (*_out(b, f), info)
    ibi = np.diff(b)
    G = float(np.median(ibi))
    info["G"] = G
    r = ibi / G
    normal = (r >= REGRID_NORMAL[0]) & (r <= REGRID_NORMAL[1])
    anchors: List[Tuple[int, int]] = []  # beat indices (first, last)
    i = 0
    while i < len(normal):
        if normal[i]:
            j = i
            while j + 1 < len(normal) and normal[j + 1]:
                j += 1
            if j - i + 1 >= REGRID_MIN_ANCHOR:
                anchors.append((i, j + 1))
            i = j + 1
        else:
            i += 1
    info["anchors"] = [[float(b[s]), float(b[e]), int(e - s + 1)] for s, e in anchors]
    n = len(b)
    # gaps as (first beat index, last beat index, fixed_start, fixed_end, left anchor, right anchor)
    gaps = []
    if anchors and anchors[0][0] > 0:
        gaps.append((0, anchors[0][0], False, True, None, anchors[0]))
    for (a0, a1), (c0, c1) in zip(anchors, anchors[1:]):
        gaps.append((a1, c0, True, True, (a0, a1), (c0, c1)))
    if anchors and anchors[-1][1] < n - 1:
        gaps.append((anchors[-1][1], n - 1, True, False, anchors[-1], None))
    if not gaps:
        return (*_out(b, f), info)

    env = _regrid_env(notes, float(b[-1]))
    onsets_all = [x["onset"] for x in notes]
    new_t: List[float] = []
    new_f: List[bool] = []
    cursor = 0  # next input beat to copy
    for (i0, i1, fixed_start, fixed_end, left, right) in gaps:
        for k in range(cursor, i0 + (1 if fixed_start else 0)):
            new_t.append(float(b[k]))
            new_f.append(bool(f[k]))
        g0, g1 = int(round(b[i0] * FPS)), int(round(b[i1] * FPS))
        seg = env[g0:g1 + 1]
        onsets_in = [x["onset"] for x in notes if b[i0] + REGRID_EDGE_S < x["onset"] < b[i1] - REGRID_EDGE_S]
        tau = _regrid_tau(seg, G, empty=not onsets_in)  # onsets within 4 sigma of the ends are the anchors' own
        # bar length / phase of the neighbouring anchors
        nb, phase_req, stable = 1, None, False
        if left is not None and right is not None:
            nl, rl, sl = _anchor_phase(f, *left)
            nr, rr, sr = _anchor_phase(f, *right)
            if nl is not None and nl == nr:
                nb = nl
                stable = bool(sl and sr)
                if stable:
                    a_off = (left[1] - rl) % nb  # beats since the last downbeat at the left anchor's last beat
                    c_off = (right[0] - rr) % nb  # the same at the right anchor's first beat
                    phase_req = (c_off - a_off) % nb
        if fixed_start:  # stage 8b: the tracker's own beats inside the gap are waypoints
            n_before = int(i1 - i0)
            pts, wi = _regrid_waypoints(b, f, i0, i1, fixed_end, tau, env, onsets_all, nb, phase_req, left, right)
            for x, fl in pts:
                new_t.append(x)
                new_f.append(fl)
            info["gaps"].append({"t0": float(b[i0]), "t1": float(b[i1]), "tau": float(tau) / FPS, "n_before": n_before,
                                 "n_after": wi["n_after"], "nb": int(nb), "phase_kept": wi["phase_kept"],
                                 "score": wi["score"], "score_best": wi["score_best"], "waypoints": wi["waypoints"],
                                 "fallback": wi["fallback"], "skipped": wi["skipped"], "stretches": wi["stretches"]})
            cursor = i1 if fixed_end else n
            continue
        if fixed_start and fixed_end:
            res = _regrid_dp(seg, tau, nb, True)
            frames_abs = lambda path: [g0 + p for p in path]
        elif fixed_start:
            res = _regrid_dp(seg, tau, 1, False)
            frames_abs = lambda path: [g0 + p for p in path]
        else:  # free start: run backwards from the fixed end
            res = _regrid_dp(seg[::-1], tau, 1, False)
            frames_abs = lambda path: [g1 - p for p in path[::-1]]
        n_before = int(i1 - i0)
        gap_info = {"t0": float(b[i0]), "t1": float(b[i1]), "tau": float(tau) / FPS, "n_before": n_before, "n_after": n_before,
                    "nb": int(nb), "phase_kept": None, "score": None, "score_best": None}
        chosen = None
        if res:
            if fixed_end and fixed_start:
                k_best = max(res, key=lambda k: res[k][0])
                best = res[k_best][0]
                chosen = res[k_best]
                if phase_req is not None:
                    gap_info["phase_kept"] = bool(k_best == phase_req)
                    if phase_req in res and best - res[phase_req][0] <= (1.0 - REGRID_PHASE_KEEP) * abs(best):
                        chosen = res[phase_req]
                        gap_info["phase_kept"] = True
            else:
                chosen = next(iter(res.values()))
                best = chosen[0]
            gap_info["score"], gap_info["score_best"] = float(chosen[0]), float(best)
        if chosen is None:  # no path: keep the tracker's beats of this gap
            lo, hi = i0 + (1 if fixed_start else 0), i1 + (0 if fixed_end else 1)
            for k in range(lo, hi):
                new_t.append(float(b[k]))
                new_f.append(bool(f[k]))
        else:
            pts = frames_abs(chosen[1])
            if fixed_start and fixed_end:
                pts = pts[1:-1]
            elif fixed_start:
                pts = pts[1:]
            else:
                pts = pts[:-1]
            for p in pts:
                new_t.append(p / FPS)
                new_f.append(False)
            gap_info["n_after"] = int(len(pts) + (1 if fixed_start and fixed_end else 0))  # intervals, as n_before
        info["gaps"].append(gap_info)
        cursor = i1 if fixed_end else n  # the right anchor's first beat is copied by the next gap / the tail
    for k in range(cursor, n):
        new_t.append(float(b[k]))
        new_f.append(bool(f[k]))
    bt = np.asarray(new_t)
    if len(bt) > 1 and np.any(np.diff(bt) <= 0):  # cannot happen with frame-snapped steps >= 0.7 tau; stay safe
        return (*_out(b, f), {**info, "gaps": []})
    return (*_out(bt, np.asarray(new_f, dtype=bool)), info)
