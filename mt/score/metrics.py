"""Metrics for score writing. Every method is reduced to the same "view" and scored by the same code.

view = {"time_signature": [n, d], "key_fifths": int, "beats": [sec], "downbeats": [sec],
        "first_downbeat": int (index into beats), "notes": [{"pitch", "staff", "onset_beats", "src"}]}
`src` indexes the input note list; a view note without `src` (or an input note that no view note
carries) counts as dropped.

ref = the ASAP annotation {"beats", "downbeats", "time_signature", "beats_per_bar", "key_fifths"}.
inputs = list (index = src) of {"hand": 1|2|None, "score_beat": float|None, "onset", "pitch"}.
"""

import math
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from mt.score.model import beats_per_bar

TICKS = 12
GRID_TICKS = (0, 3, 4, 6, 8, 9)
COMPOUND_GRID_TICKS = (0, 2, 4, 6, 8, 10)
BEAT_TOL = 0.07
SCOPES = ("x4", "all")


def ts_beats_per_bar(ts) -> int:
    """Beats per bar of a time signature [numerator, denominator]: numerator / 3 for a compound x/8
    (6/8, 9/8, 12/8), the numerator otherwise (x/4, and 3/8 whose beat is the eighth)."""
    return ts[0] // 3 if is_compound_ts(ts) else ts[0]


def is_compound_ts(ts) -> bool:
    return ts[1] == 8 and ts[0] in (6, 9, 12)


def view_from_score(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Score JSON -> view (`onset_beats = onset_tick / 12`)."""
    num = beats_per_bar(doc)
    fd = doc["first_downbeat"]
    beats = [float(b) for b in doc["beats"]]
    return {
        "time_signature": list(doc["time_signature"]),
        "key_fifths": doc["key_fifths"],
        "beats": beats,
        "downbeats": beats[fd::num],
        "first_downbeat": fd,
        "notes": [
            {"pitch": n["pitch"], "staff": n["staff"], "onset_beats": n["onset_tick"] / TICKS, "src": n["src"]}
            for n in doc["notes"]
        ],
    }


def attach_src(view: Dict[str, Any], inputs: Sequence[Dict[str, Any]], seconds_per_quarter: float = 0.5,
               tol: float = 0.25) -> Dict[str, Any]:
    """Recover `src` of view notes by matching them to the input notes (equal pitch, onset within `tol` s)."""
    import mir_eval

    vn = view["notes"]
    if not vn or not inputs:
        return {**view, "notes": [dict(n) for n in vn]}
    ref_t = np.array([n["onset"] for n in inputs])
    ref_iv = np.stack([ref_t, ref_t + 0.1], axis=1)
    ref_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in inputs], dtype=float))
    est_t = np.array([n["onset_beats"] * seconds_per_quarter for n in vn])
    est_iv = np.stack([est_t, est_t + 0.1], axis=1)
    est_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in vn], dtype=float))
    matches = mir_eval.transcription.match_notes(
        ref_iv, ref_p, est_iv, est_p, onset_tolerance=tol, offset_ratio=None
    )
    out = [dict(n) for n in vn]
    for n in out:
        n.pop("src", None)
    for ri, ei in matches:
        out[ei]["src"] = int(ri)
    return {**view, "notes": out}


def align_view(view: Dict[str, Any], inputs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Recover `src` and the seconds axis of a view read from MuseScore's MusicXML.

    MuseScore re-estimates the tempo of a performance MIDI and re-times it (it does not keep 120 BPM),
    so the quarter-note positions of its output have no fixed relation to seconds. The k-th note of each
    pitch in the view is paired with the k-th note of that pitch (by time) in the input; the time of
    quarter q is then the median input time of the notes MuseScore placed at q, interpolated linearly
    between such quarters (end slopes: global least-squares slope). Beats / downbeats of the view are
    that axis. Only the input notes and MuseScore's output are used (no annotation)."""
    from collections import defaultdict

    vn = [dict(n) for n in view["notes"]]
    by_pitch_in: Dict[int, List[int]] = defaultdict(list)
    for i, n in sorted(enumerate(inputs), key=lambda t: (t[1]["onset"], t[0])):
        by_pitch_in[int(n["pitch"])].append(i)
    by_pitch_v: Dict[int, List[int]] = defaultdict(list)
    for j, n in sorted(enumerate(vn), key=lambda t: (t[1]["onset_beats"], t[0])):
        by_pitch_v[int(n["pitch"])].append(j)
    pairs = []
    for pitch, js in by_pitch_v.items():
        for j, i in zip(js, by_pitch_in.get(pitch, [])):
            vn[j]["src"] = i
            pairs.append((vn[j]["onset_beats"], float(inputs[i]["onset"])))
    out = dict(view)
    out["notes"] = vn
    nb = len(view["beats"])
    if len(pairs) < 2:
        return out
    groups: Dict[float, List[float]] = defaultdict(list)
    for q, t in pairs:
        groups[round(q, 6)].append(t)
    qs = np.array(sorted(groups))
    ts = np.maximum.accumulate(np.array([float(np.median(groups[q])) for q in qs]))
    slope = (ts[-1] - ts[0]) / (qs[-1] - qs[0]) if qs[-1] > qs[0] else 0.5

    def axis(q):
        q = np.asarray(q, dtype=float)
        t = np.interp(q, qs, ts)
        t = np.where(q < qs[0], ts[0] + (q - qs[0]) * slope, t)
        t = np.where(q > qs[-1], ts[-1] + (q - qs[-1]) * slope, t)
        return t

    # strictly increasing beats
    out["beats"] = [float(x) + 1e-9 * i for i, x in enumerate(axis(np.arange(nb)))]
    out["downbeats"] = [float(x) for x in axis(view["downbeats_q"])]
    out["time_axis"] = {"slope_seconds_per_quarter": float(slope), "n_pairs": len(pairs)}
    return out


def label_notes(inputs_notes, gt_notes) -> List[Dict[str, Any]]:
    """Transfer hand / score_beat labels from the ground-truth notes to detected notes
    (match_notes: onset 0.05 s, equal pitch, offset ignored). Unmatched -> no label."""
    import mir_eval

    labels: List[Dict[str, Any]] = [{"hand": None, "score_beat": None} for _ in inputs_notes]
    if not inputs_notes or not gt_notes:
        return labels
    ref_iv = np.array([[n["onset"], max(n["offset"], n["onset"] + 1e-3)] for n in gt_notes])
    est_iv = np.array([[n["onset"], max(n["offset"], n["onset"] + 1e-3)] for n in inputs_notes])
    ref_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in gt_notes], dtype=float))
    est_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in inputs_notes], dtype=float))
    for ri, ei in mir_eval.transcription.match_notes(
        ref_iv, ref_p, est_iv, est_p, onset_tolerance=0.05, offset_ratio=None
    ):
        labels[ei] = {"hand": gt_notes[ri].get("hand"), "score_beat": gt_notes[ri].get("score_beat")}
    return labels


def _restrict(est, ref):
    est = np.asarray(est, dtype=float)
    ref = np.asarray(ref, dtype=float)
    if len(ref) == 0:
        return est
    return est[(est >= ref[0] - BEAT_TOL) & (est <= ref[-1] + BEAT_TOL)]


def beat_f1(reference, estimated) -> float:
    """mir_eval beat F-measure (threshold 0.07 s); the estimate is first restricted to
    [reference[0] - 0.07, reference[-1] + 0.07]. No trim_beats."""
    import mir_eval

    ref = np.asarray(reference, dtype=float)
    est = _restrict(estimated, ref)
    if len(ref) == 0 or len(est) == 0:
        return 0.0
    return float(mir_eval.beat.f_measure(ref, est, f_measure_threshold=BEAT_TOL))


def _split_beat(x: float):
    """Absolute position in beats -> (beat index, tick) with tick in 0..11 (12 carries)."""
    bi = int(math.floor(x + 1e-9))
    frac = x - bi
    tick = int(round(TICKS * frac))
    if tick >= TICKS:
        bi += 1
        tick = 0
    return bi, tick


def _ref_positions(inputs, ref, legacy_grid: bool = False):
    """Per labelled input note: (src, tick, bar_pos, on_grid) from `score_beat`. For a compound reference
    (6/8, 9/8, 12/8) the on-grid ticks are 0, 2, .. 10; `legacy_grid=True` keeps the stage 4 to 7a grid
    (0, 3, 4, 6, 8, 9) for every reference (scope "x4" of the evaluation scripts)."""
    grid = COMPOUND_GRID_TICKS if (is_compound_ts(ref["time_signature"]) and not legacy_grid) else GRID_TICKS
    beats = np.asarray(ref["beats"], dtype=float)
    db_idx = sorted({int(np.argmin(np.abs(beats - d))) for d in ref["downbeats"]})
    bpb = int(ref.get("beats_per_bar") or 4)
    d0 = db_idx[0] if db_idx else 0
    out = []
    for src, n in enumerate(inputs):
        sb = n.get("score_beat")
        if sb is None:
            continue
        bi0 = int(math.floor(sb))
        frac = sb - bi0
        tick_f = TICKS * frac
        tick = int(round(tick_f))
        on_grid = abs(tick_f - tick) < 0.25
        bi = bi0
        if tick >= TICKS:
            bi += 1
            tick = 0
        on_grid = on_grid and tick in grid
        prior = [d for d in db_idx if d <= bi]
        if prior:
            bar_pos = (bi - prior[-1]) * TICKS + tick
        else:
            bar_pos = ((bi - d0) * TICKS + tick) % (TICKS * bpb)
        out.append((src, tick, bar_pos, on_grid))
    return out


def _quarters_per_beat(ts) -> Fraction:
    """Quarter notes in one beat: 1.5 for a compound x/8, 4 / denominator otherwise (1 for x/4, 1/2 for 3/8)."""
    return Fraction(3, 2) if is_compound_ts(ts) else Fraction(4, ts[1])


EQUIV_SCALES = (Fraction(1), Fraction(1, 2), Fraction(2))


def barpos_equiv(view: Dict[str, Any], ref: Dict[str, Any], inputs: Sequence[Dict[str, Any]],
                 legacy_grid: bool = False) -> Dict[str, Any]:
    """Relaxed bar position (stage 7c): right up to a factor 2 in note values and up to grouping or splitting whole bars.

    Written position in its bar, in quarters: estimate Pe = ((bi - fd) mod bpb_e) * q_e + tick / 12 * q_e with q_e the
    quarters per beat of the estimate (1, or 1.5 for a compound meter) and bar length Be = bpb_e * q_e; the reference
    Pr, Br likewise from the annotation (same notes, same `_ref_positions`, same denominator `pos_n` as `barpos_acc`;
    dropped notes are wrong). For each scale s in 1/2, 1, 2: Br' = s * Br, Pr' = s * Pr; applicable when Be / Br' or
    Br' / Be is an integer from 1 to 4; with m = min(Be, Br') a note is right when Pe mod m == Pr' mod m.
    Result: the best accuracy over the applicable scales and the scale / bar ratio (Be / Br', as a float) that gave it.
    When no scale applies, or the strict metric is higher (different beat units compared in ticks), the strict
    `barpos_acc` value is returned, so `barpos_equiv >= barpos_acc` always (scale None in the first case,
    "strict" in the second)."""
    vt, rt = view["time_signature"], ref["time_signature"]
    q_e, q_r = _quarters_per_beat(vt), _quarters_per_beat(rt)
    bpb_e, bpb_r = ts_beats_per_bar(vt), int(ref.get("beats_per_bar") or ts_beats_per_bar(rt))
    be, br = bpb_e * q_e, bpb_r * q_r
    fd = view["first_downbeat"]
    by_src = {n["src"]: n for n in view["notes"] if n.get("src") is not None}
    pos = _ref_positions(inputs, ref, legacy_grid)
    pos = [(s_, rtick, rbar) for s_, rtick, rbar, on in pos if on]
    n = len(pos)
    est_p = {}
    for src, rtick, rbar in pos:
        m = by_src.get(src)
        if m is not None:
            bi, tick = _split_beat(m["onset_beats"])
            est_p[src] = (((bi - fd) % bpb_e) + Fraction(tick, TICKS)) * q_e
    best = (-1.0, None, None)
    strict = 0
    for src, rtick, rbar in pos:
        m = by_src.get(src)
        if m is not None:
            bi, tick = _split_beat(m["onset_beats"])
            strict += ((bi - fd) % bpb_e) * TICKS + tick == rbar
    for s_ in EQUIV_SCALES:
        brs = s_ * br
        ratio = be / brs if be >= brs else brs / be
        if ratio.denominator != 1 or not 1 <= ratio <= 4:
            continue
        mod = min(be, brs)
        ok = 0
        for src, rtick, rbar in pos:
            if src in est_p:
                pr = s_ * Fraction(rbar, TICKS) * q_r
                ok += (est_p[src] - pr) % mod == 0
        acc = ok / n if n else None
        if acc is not None and acc > best[0]:
            best = (acc, s_, be / brs)
    strict_acc = strict / n if n else None
    if n == 0:
        return {"barpos_equiv": None, "barpos_equiv_scale": None, "barpos_equiv_ratio": None}
    if best[1] is None or strict_acc > best[0]:
        return {"barpos_equiv": strict_acc, "barpos_equiv_scale": "strict" if best[1] is not None else None,
                "barpos_equiv_ratio": None if best[1] is None else float(best[2])}
    return {"barpos_equiv": best[0], "barpos_equiv_scale": float(best[1]), "barpos_equiv_ratio": float(best[2])}


def evaluate_view(view: Dict[str, Any], ref: Dict[str, Any], inputs: Sequence[Dict[str, Any]],
                  scope: str = "all") -> Dict[str, Any]:
    """Score one view against the annotation and the labelled input notes.

    scope "all": the definitions of stage 7b (a compound reference has the grid 0, 2, .. 10). scope "x4": the
    definitions used up to stage 7a, i.e. a compound reference is treated with the grid 0, 3, 4, 6, 8, 9
    (identical to "all" for every reference that is not compound)."""
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}")
    res: Dict[str, Any] = {}
    res["beat_f1"] = beat_f1(ref["beats"], view["beats"])
    res["downbeat_f1"] = beat_f1(ref["downbeats"], view["downbeats"])

    vt = view["time_signature"]
    rt = ref["time_signature"]
    res["ts_exact"] = bool(vt[0] == rt[0] and vt[1] == rt[1])
    res["ts_numerator"] = bool(vt[0] == rt[0])
    ref_bpb = ts_beats_per_bar(rt)
    res["ts_equiv"] = bool(ts_beats_per_bar(vt) == ref_bpb and is_compound_ts(vt) == is_compound_ts(rt))
    res["key_exact"] = bool(view["key_fifths"] == ref["key_fifths"])
    res["key_diff"] = int(view["key_fifths"] - ref["key_fifths"])

    by_src = {n["src"]: n for n in view["notes"] if n.get("src") is not None}

    labelled_hand = [s for s, n in enumerate(inputs) if n.get("hand") in (1, 2)]
    kept = [s for s in labelled_hand if s in by_src]
    right = sum(1 for s in kept if by_src[s]["staff"] == inputs[s]["hand"])
    res["hand_n"] = len(kept)
    res["hand_labelled"] = len(labelled_hand)
    res["hand_acc"] = right / len(kept) if kept else None
    res["hand_coverage"] = len(kept) / len(labelled_hand) if labelled_hand else None

    num = ts_beats_per_bar(vt)
    fd = view["first_downbeat"]
    pos_n = sub_ok = bar_ok = off = 0
    for src, rtick, rbar, on_grid in _ref_positions(inputs, ref, legacy_grid=(scope == "x4")):
        if not on_grid:
            off += 1
            continue
        pos_n += 1
        m = by_src.get(src)
        if m is None:
            continue  # dropped: wrong
        bi, tick = _split_beat(m["onset_beats"])
        if tick == rtick:
            sub_ok += 1
        if ((bi - fd) % num) * TICKS + tick == rbar:
            bar_ok += 1
    res["pos_n"] = pos_n
    res["offgrid_n"] = off
    res["subbeat_acc"] = sub_ok / pos_n if pos_n else None
    res["barpos_acc"] = bar_ok / pos_n if pos_n else None
    res.update(barpos_equiv(view, ref, inputs, legacy_grid=(scope == "x4")))
    return res
