"""Readability metrics of a written score: triplet beats, note values, voice links, MusicXML statistics.

doc = score JSON, ref = ann.json, inputs = list (index = src) of {"hand", "score_beat", "onset", "pitch"},
labels = list aligned with inputs of {"score_dur_q", "score_voice", "score_staff"} (values may be None).
Scope "x4" (default): only pieces with time-signature denominator 4 are evaluated (1 beat = 1 quarter).
Scope "all" (stage 7b): also 3/8 (simple, 1 beat = 1 eighth) and compound 6/8, 9/8, 12/8 (1 beat = 1 dotted quarter);
the reference note value in ticks is 12 * score_dur_q * beats_per_quarter (1 for x/4, 2 for 3/8, 2/3 for a compound
reference). Triplet-beat metrics exist for simple references only (None for a compound reference).
"""

import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from mt.score.metrics import SCOPES, TICKS, _ref_positions, is_compound_ts
from mt.score.voices import to_events

LABEL_KEYS = ("score_dur_q", "score_voice", "score_staff")
TRIPLET_TICKS = (4, 8)
DUR_TOL_TICKS = 0.25
REF_LINK_MAX_BEATS = 4.0
EST_LINK_MAX_TICKS = 48
SAME_BEAT_TOL = 1e-3


def transfer_labels(inputs_notes, gt_notes, gt_labels) -> List[Dict[str, Any]]:
    """Transfer labels from gt notes to detected notes exactly like `metrics.label_notes` (match_notes, onset 0.05 s,
    equal pitch, offset ignored). `gt_labels` is aligned with `gt_notes`. Unmatched -> all values None."""
    import mir_eval

    out: List[Dict[str, Any]] = [{k: None for k in LABEL_KEYS} for _ in inputs_notes]
    if not inputs_notes or not gt_notes:
        return out
    ref_iv = np.array([[n["onset"], max(n["offset"], n["onset"] + 1e-3)] for n in gt_notes])
    est_iv = np.array([[n["onset"], max(n["offset"], n["onset"] + 1e-3)] for n in inputs_notes])
    ref_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in gt_notes], dtype=float))
    est_p = mir_eval.util.midi_to_hz(np.array([n["pitch"] for n in inputs_notes], dtype=float))
    for ri, ei in mir_eval.transcription.match_notes(ref_iv, ref_p, est_iv, est_p, onset_tolerance=0.05,
                                                     offset_ratio=None):
        out[ei] = {k: gt_labels[ri].get(k) for k in LABEL_KEYS}
    return out


def _prf(correct: int, est_n: int, ref_n: int, found: int):
    p = correct / est_n if est_n else None
    r = found / ref_n if ref_n else None
    f = 2 * p * r / (p + r) if p is not None and r is not None and (p + r) > 0 else (0.0 if p is not None and r is not None else None)
    return p, r, f


def _ref_beat(sb: float) -> int:
    """Reference beat index of a score position: floor, with the same carry as metrics._ref_positions."""
    bi = int(math.floor(sb))
    tick = int(round(TICKS * (sb - bi)))
    return bi + 1 if tick >= TICKS else bi


def triplet_beats(doc, ref, inputs) -> Dict[str, Any]:
    refpos = {src: (tick, on_grid) for src, tick, _bar, on_grid in _ref_positions(inputs, ref)}
    # estimated triplet beats
    beats: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for n in doc["notes"]:
        beats[n["onset_tick"] // TICKS].append(n)
    est_n = est_ok = 0
    for ns in beats.values():
        trip = [n for n in ns if n["onset_tick"] % TICKS in TRIPLET_TICKS]
        if not trip:
            continue
        if not any(refpos.get(n["src"], (0, False))[1] for n in ns):
            continue
        est_n += 1
        if any(refpos.get(n["src"], (0, False))[1] and refpos[n["src"]][0] in TRIPLET_TICKS for n in trip):
            est_ok += 1
    # reference triplet beats
    written = {n["src"]: n["onset_tick"] % TICKS for n in doc["notes"]}
    rbeats: Dict[int, List[int]] = defaultdict(list)
    for src in refpos:
        rbeats[_ref_beat(inputs[src]["score_beat"])].append(src)
    ref_n = found = 0
    for srcs in rbeats.values():
        if any(not refpos[s][1] for s in srcs):
            continue
        tr = [s for s in srcs if refpos[s][0] in TRIPLET_TICKS]
        if not tr:
            continue
        ref_n += 1
        if any(written.get(s) in TRIPLET_TICKS for s in tr):
            found += 1
    p, r, f = _prf(est_ok, est_n, ref_n, found)
    return {"triplet_est_n": est_n, "triplet_est_correct": est_ok, "triplet_ref_n": ref_n, "triplet_ref_found": found,
            "triplet_precision": p, "triplet_recall": r, "triplet_f1": f}


def beats_per_quarter(ts) -> float:
    """Reference beats per quarter note: 1 for x/4, 2 for a simple x/8 (3/8), 2/3 for a compound x/8."""
    if ts[1] == 4:
        return 1
    return 2 / 3 if is_compound_ts(ts) else 2


def note_values(doc, labels, bpq=1) -> Dict[str, Any]:
    events = to_events(doc)
    written: Dict[int, int] = {}
    for evs in events.values():
        for e in evs:
            for s in e["srcs"]:
                written[s] = e["dur_tick"]
    n = ok = short = long_ = excluded = dropped = nl = okl = 0
    for src, lab in enumerate(labels):
        q = lab.get("score_dur_q") if lab else None
        if q is None:
            continue
        x = TICKS * q * bpq
        r = int(round(x))
        if abs(x - r) >= DUR_TOL_TICKS or r < 1:
            excluded += 1
            continue
        n += 1
        w = written.get(src)
        if w is None:
            dropped += 1
        elif w == r:
            ok += 1
        elif w < r:
            short += 1
        else:
            long_ += 1
        if r >= TICKS:
            nl += 1
            okl += w == r
    return {"dur_n": n, "dur_excluded_n": excluded, "dur_dropped_n": dropped,
            "notevalue_acc": ok / n if n else None, "notevalue_short": short / n if n else None,
            "notevalue_long": long_ / n if n else None,
            "notevalue_acc_long": okl / nl if nl else None, "notevalue_acc_long_n": nl}


def _links(groups: List[List[int]], onsets: Dict[int, float], max_gap: float):
    out = set()
    for a, b in zip(groups, groups[1:]):
        if onsets[b[0]] - onsets[a[0]] <= max_gap:
            out.update((x, y) for x in a for y in b)
    return out


def voice_links(doc, inputs, labels) -> Dict[str, Any]:
    by_voice: Dict[str, List[int]] = defaultdict(list)
    for src, lab in enumerate(labels):
        if lab and lab.get("score_voice") is not None and inputs[src].get("score_beat") is not None:
            by_voice[lab["score_voice"]].append(src)
    in_ref = {s for ss in by_voice.values() for s in ss}
    pos = {s: float(inputs[s]["score_beat"]) for s in in_ref}
    ref_links = set()
    for ss in by_voice.values():
        ss = sorted(ss, key=lambda s: (pos[s], s))
        groups: List[List[int]] = []
        for s in ss:
            if groups and abs(pos[s] - pos[groups[-1][0]]) <= SAME_BEAT_TOL:
                groups[-1].append(s)
            else:
                groups.append([s])
        ref_links |= _links(groups, pos, REF_LINK_MAX_BEATS)
    est_links = set()
    for evs in to_events(doc).values():
        evs = sorted(evs, key=lambda e: e["onset_tick"])
        # a link joins consecutive events k and k+1 of one list (an event without reference notes gives no link)
        for a, b in zip(evs, evs[1:]):
            if b["onset_tick"] - a["onset_tick"] > EST_LINK_MAX_TICKS:
                continue
            ga = [s for s in a["srcs"] if s in in_ref]
            gb = [s for s in b["srcs"] if s in in_ref]
            est_links.update((x, y) for x in ga for y in gb)
    both = len(est_links & ref_links)
    p = both / len(est_links) if est_links else None
    r = both / len(ref_links) if ref_links else None
    f = 2 * p * r / (p + r) if p and r else (0.0 if p is not None and r is not None else None)
    return {"voice_link_p": p, "voice_link_r": r, "voice_link_f1": f, "voice_link_est_n": len(est_links),
            "voice_link_ref_n": len(ref_links), "voice_link_correct": both}


_TRIPLET_NONE = {"triplet_est_n": None, "triplet_est_correct": None, "triplet_ref_n": None, "triplet_ref_found": None,
                 "triplet_precision": None, "triplet_recall": None, "triplet_f1": None}


def in_scope(ref, scope: str = "x4") -> bool:
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}")
    return ref["time_signature"][1] == 4 or scope == "all"


def evaluate_readability(doc, ref, inputs, labels, scope: str = "x4") -> Dict[str, Any]:
    if not in_scope(ref, scope):
        return {"in_scope": False}
    res: Dict[str, Any] = {"in_scope": True}
    ts = ref["time_signature"]
    res.update(dict(_TRIPLET_NONE) if is_compound_ts(ts) else triplet_beats(doc, ref, inputs))
    res.update(note_values(doc, labels, beats_per_quarter(ts)))
    res.update(voice_links(doc, inputs, labels))
    return res


def xml_stats(path) -> Dict[str, Any]:
    """Counts in a MusicXML file (first part for `measures`). Notes: pitched, not grace, tie continuations
    (a `<tie type="stop">`) not counted. Rests: whole-measure rests (`<rest measure="yes">`) counted separately."""
    root = ET.parse(str(path)).getroot()
    notes = rests = rests_measure = tie_starts = tuplet_starts = 0
    multi = 0
    for part_i, part in enumerate(root.findall("part")):
        for meas in part.findall("measure"):
            voices: Dict[str, set] = defaultdict(set)
            for n in meas.findall("note"):
                if n.find("grace") is not None or n.find("cue") is not None:
                    continue
                staff = (n.findtext("staff") or "1").strip()
                voices[staff].add((n.findtext("voice") or "1").strip())
                if n.find("rest") is not None:
                    if n.find("rest").get("measure") == "yes":
                        rests_measure += 1
                    else:
                        rests += 1
                    continue
                if n.find("pitch") is None:
                    continue
                tie_types = [t.get("type") for t in n.findall("tie")]
                if "stop" not in tie_types:
                    notes += 1
                tie_starts += tie_types.count("start")
                tuplet_starts += sum(1 for t in n.findall("notations/tuplet") if t.get("type") == "start")
            if any(len(v) > 1 for v in voices.values()):
                multi += 1
    measures = len(root.find("part").findall("measure")) if root.find("part") is not None else 0
    return {"notes": notes, "rests": rests, "rests_measure": rests_measure, "tie_starts": tie_starts,
            "tuplet_starts": tuplet_starts, "measures": measures, "measures_multi_voice": multi}
