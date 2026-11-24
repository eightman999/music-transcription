#!/usr/bin/env python3
"""Evaluate score writing (Phase 1b) on an ASAP subset: ours vs baselines, two tiers.

Usage: .venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier gt|transkun [--methods a,b] [--workers N]
Every method is reduced to the same view (mt.score.metrics) and scored by the same code.
Cached: beat-tracker runs (out/beats), detector runs (out/detect), MuseScore baseline conversions
(out/score/<dataset>/<tier>/musescore). MusicXML / MIDI / score JSON of the other methods are regenerated on every run.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# stage 5c variants are added to the older methods; none of the older ones is dropped (ours_audio / ours_audio_anchored
# use the krumhansl profile, so they are not identical to bt_none_global / bt_none_anchored).
ALL_METHODS = ["fixed", "musescore", "ours_midi", "ours_audio", "ours_audio_anchored", "ours_audio_final0",
               "ours_audio_final0_anchored", "ours_default", "oracle", "oracle_fixedhands"]
# name -> (beat backend, beat_fix, meter); key = temperley, hands = tracking, held-out checkpoint
VARIANTS = {
    "bt_none_global": ("beat_this", None, "global"),
    "bt_none_anchored": ("beat_this", None, "anchored"),
    "bt_dedupe_anchored": ("beat_this", "dedupe", "anchored"),
    "bt_unify_global": ("beat_this", "unify", "global"),
    "bt_unify_anchored": ("beat_this", "unify", "anchored"),
    "dbn_none_global": ("beat_this_dbn", None, "global"),
    "dbn_none_anchored": ("beat_this_dbn", None, "anchored"),
    "dbn_dedupe_anchored": ("beat_this_dbn", "dedupe", "anchored"),
    # stage 5d: hybrid beat source = DBN beats + plain tracker downbeats (same held-out checkpoint), no beat_fix
    "hyb_anchored": ("hybrid", None, "anchored"),
    "hyb_global": ("hybrid", None, "global"),
}
ALL_METHODS = ALL_METHODS + list(VARIANTS)
# stage 7b: measurement rows of the explicit compound-meter switch (not in ALL_METHODS; name them explicitly).
# oracle_compound = annotated beats, compound=True exactly when the reference is 6/8, 9/8 or 12/8;
# rd_default_compound_on = today's default beats with compound=True for every piece.
METER_METHODS = ["oracle_compound", "rd_default_compound_on"]
# stage 7c: `cmp_<off|s3_55|s3_60|s3_65>` = default beats with compound off / "auto" at that threshold (cmp_off is the pre-7c default,
# whatever the defaults are now); `sub3_s3_<55|60|65>` = the same decision but a positive one subdivides the beat (reference rows)
CMP_RE = re.compile(r"^(cmp|sub3)_(off|s3_(55|60|65))$")


def parse_cmp(m):
    """`cmp_s3_60` -> ("cmp", 0.6); `cmp_off` -> ("cmp", None); `sub3_s3_55` -> ("sub3", 0.55); None when `m` is not such a name."""
    x = CMP_RE.match(m)
    if x is None or (x.group(1) == "sub3" and x.group(2) == "off"):
        return None
    return x.group(1), (int(x.group(3)) / 100 if x.group(3) else None)


# stage 8a: `regrid_s3_<55|60|65>` = `cmp_s3_<..>` plus beat_fix="regrid" (explicit option; a development reference only)
REGRID_RE = re.compile(r"^regrid_s3_(55|60|65)$")


def parse_regrid(m):
    """`regrid_s3_60` -> 0.6; None when `m` is not such a name."""
    x = REGRID_RE.match(m)
    return int(x.group(1)) / 100 if x else None


# stage 9a: `pd_<offsets>_<voices>` = default beats, the piece's sustain-pedal spans, note ends `offsets` (key | pedal | pedal_outer), voices
PD_RE = re.compile(r"^pd_(key|pedal|pedal_outer)_(single|sustain3|sustain6)$")


def parse_pd(m):
    """`pd_pedal_outer_sustain3` -> ("pedal_outer", "sustain3"); None when `m` is not such a name."""
    x = PD_RE.match(m)
    return (x.group(1), x.group(2)) if x else None


def uses_default_beats(m):
    return m in ("ours_default", "rd_default_compound_on") or parse_cmp(m) is not None or parse_regrid(m) is not None or parse_pd(m) is not None


SCOPES = ("x4", "all")  # x4: definitions up to stage 7a (compound references use the old grid); all: stage 7b definitions
# stage 6c: readability variants `rd_<triplets>_<voices>_g<max_gap>` (default beat configuration) and `ord_...` (same options,
# annotated beats as `oracle`). They are not in ALL_METHODS (a run without --methods would be huge); name them explicitly.
LEGACY_READABILITY = {"triplets": "t0", "voices": "single", "max_gap": 3, "compound": False}  # make_score options of stage 5 (stage 7c: compound stays off, the default is now "auto")
RD_RE = re.compile(r"^(rd|ord)_(t0|both|none)_(single|sustain3|sustain6)_g(\d+)$")


def parse_rd(m):
    """`rd_t0_single_g3` -> ("rd", "t0", "single", 3); None when `m` is not such a name."""
    x = RD_RE.match(m)
    return (x.group(1), x.group(2), x.group(3), int(x.group(4))) if x else None
DEFAULT_BEAT_BACKEND = "hybrid"  # stage 5d: mirrors `--beats beat_this_dbn --downbeats-from beat_this`; backend used by `ours_default` (make_score defaults for beat_fix / meter)
REF_METHODS = ("ours_audio_final0", "ours_audio_final0_anchored")
KEY_PROFILES = ["krumhansl", "temperley", "aarden", "bellman"]
GROUPS = [
    ("ベースライン", ["fixed", "musescore"]),
    ("提案手法", ["ours_midi", "ours_audio", "ours_audio_anchored", "ours_default", "ours_audio_final0", "ours_audio_final0_anchored"]),
    ("拍の後処理の変種 (stage 5c / 5d)", list(VARIANTS)),
    ("上限 (正解拍注釈)", ["oracle", "oracle_fixedhands"]),
]
REF_NOTE = "参考: 学習データを含む"
NOFOLD_NOTE = "分割表に無し (final0 使用)"
BEAT_PY = ROOT / "beat_backends/beat_this/.venv/bin/python"
BEAT_RUN = ROOT / "beat_backends/beat_this/run.py"
BEAT_BACKENDS = {
    "beat_this": (BEAT_PY, BEAT_RUN),
    "beat_this_dbn": (ROOT / "beat_backends/beat_this_dbn/.venv/bin/python", ROOT / "beat_backends/beat_this_dbn/run.py"),
}


def load_json(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def sorted_notes(notes):
    return sorted(notes, key=lambda n: (n["onset"], n["pitch"]))


def piece_checkpoint(slug: str) -> str:
    folds = load_json(ROOT / "beat_backends/beat_this/asap_folds.json")
    fold = folds.get(slug, {}).get("fold")
    return f"fold{fold}" if fold is not None else "final0"


def beat_info(dataset: str, slug: str, ckpt: str, backend: str = "beat_this") -> Dict[str, Any]:
    from mt.score.beats import load_beat_json

    py, run = BEAT_BACKENDS[backend]
    out = ROOT / "out/beats" / Path(dataset).name / backend / f"{slug}.{ckpt}.json"
    if not out.exists() or out.stat().st_size == 0:
        out.parent.mkdir(parents=True, exist_ok=True)
        wav = ROOT / dataset / f"{slug}.wav"
        subprocess.run([str(py), str(run), str(wav), str(out), ckpt], check=True, timeout=1800)
    d = load_beat_json(out)
    return {"beats": d["beats"], "downbeats": d["downbeats"], "name": f"{backend}:{ckpt}"}


def variant_beat_info(dataset: str, slug: str, ckpt: str, backend: str) -> Dict[str, Any]:
    """Beat source of a variant; "hybrid" = beat_this_dbn beats with beat_this downbeats."""
    if backend != "hybrid":
        return beat_info(dataset, slug, ckpt, backend)
    dbn, plain = beat_info(dataset, slug, ckpt, "beat_this_dbn"), beat_info(dataset, slug, ckpt, "beat_this")
    return {"beats": dbn["beats"], "downbeats": plain["downbeats"], "name": f"hybrid:dbn-beats+plain-downbeats:{ckpt}"}


def fixed_beats(info: Dict[str, Any], beat_fix, onsets) -> Dict[str, Any]:
    """The beats / downbeats after `beat_fix`, exactly as make_score applies it (for the diagnostic F1)."""
    if beat_fix is None or len(info["beats"]) < 3:
        return info
    from mt.score.beat_fix import dedupe, unify_level

    if beat_fix == "dedupe":
        b, d = dedupe(list(info["beats"]), list(info["downbeats"]))
    else:
        b, d = unify_level(list(info["beats"]), list(info["downbeats"]), onsets)
    return {"beats": b, "downbeats": d}


def regrid_stats(doc, raw, notes) -> Dict[str, Any]:
    """Stage 8a: how much `regrid` changed the tracker's beats of a piece: the number of gaps and of beats that differ
    (beats of the deduped tracker output with no regridded beat within 1 ms, plus regridded beats with no input beat)."""
    import numpy as np

    from mt.score.beat_fix import dedupe, regrid

    gaps = (doc["source"].get("regrid") or {"gaps": []})["gaps"]
    base = np.asarray(dedupe(list(raw["beats"]), list(raw["downbeats"]))[0])
    out = np.asarray(regrid(list(raw["beats"]), list(raw["downbeats"]), notes)[0])
    miss = lambda a, b: int(sum(1 for x in a if np.min(np.abs(b - x)) > 0.001)) if len(b) else len(a)
    return {"regrid_gaps": len(gaps), "regrid_beats_in": int(len(base)), "regrid_beats_out": int(len(out)),
            "regrid_beats_changed": miss(base, out) + miss(out, base), "regrid_gap_info": gaps}


def musescore_loads(xml: Path) -> Optional[bool]:
    if shutil.which("mscore") is None:
        return None
    with tempfile.TemporaryDirectory() as td:
        try:
            r = subprocess.run(["mscore", "-o", os.path.join(td, "x.mscz"), str(xml)], capture_output=True,
                               timeout=120)
        except subprocess.TimeoutExpired:
            return False
        return r.returncode == 0


def musescore_baseline(notes, out_dir: Path, slug: str) -> Path:
    import pretty_midi

    xml = out_dir / f"{slug}.musicxml"
    if xml.exists() and xml.stat().st_size > 0:
        return xml
    out_dir.mkdir(parents=True, exist_ok=True)
    mid = out_dir / f"{slug}.mid"
    pm = pretty_midi.PrettyMIDI(initial_tempo=120)
    ins = pretty_midi.Instrument(program=0)
    for n in notes:
        ins.notes.append(pretty_midi.Note(velocity=int(max(1, min(127, n.get("velocity", 64)))), pitch=int(n["pitch"]),
                                          start=float(n["onset"]), end=max(float(n["offset"]), n["onset"] + 0.01)))
    pm.instruments.append(ins)
    pm.write(str(mid))
    r = subprocess.run(["mscore", "-o", str(xml), str(mid)], capture_output=True, timeout=300)
    if r.returncode != 0 or not xml.exists():
        raise RuntimeError(f"mscore failed ({r.returncode}): {r.stderr[-300:]!r}")
    return xml


def run_piece(args) -> Dict[str, Any]:
    dataset, tier, slug, methods, *rest = args
    scope = rest[0] if rest else "x4"
    from mt.score.check import check_musicxml
    from mt.score.fixed import fixed_bpm_score
    from mt.score.from_musicxml import bar_sum_problems, read_musicxml
    from mt.score.metrics import align_view, evaluate_view, label_notes, view_from_score
    from mt.score.model import save_score
    from mt.score.pipeline import make_score
    from mt.score.write import write_midi, write_musicxml

    dpath = ROOT / dataset
    ds = Path(dataset).name
    gt = load_json(dpath / f"{slug}.gt.json")
    ann = load_json(dpath / f"{slug}.ann.json")
    gt_notes = sorted_notes(gt["notes"])
    if tier == "gt":
        raw = gt_notes
        labels = [{"hand": n.get("hand"), "score_beat": n.get("score_beat")} for n in raw]
    else:
        det = load_json(ROOT / "out/detect" / ds / "transkun" / f"{slug}.json")
        raw = sorted_notes(det["notes"])
        labels = label_notes(raw, gt_notes)
    pedal_spans = (gt if tier == "gt" else det).get("pedal") or []  # stage 9a: the tier's own pedal spans
    notes = [{k: n[k] for k in ("pitch", "onset", "offset", "velocity") if k in n} for n in raw]
    inputs = [{**lab, "onset": n["onset"], "pitch": n["pitch"]} for n, lab in zip(notes, labels)]
    n_lab = sum(1 for l in labels if l["score_beat"] is not None)
    ckpt = piece_checkpoint(slug)
    out_base = ROOT / "out/score" / ds / tier

    piece: Dict[str, Any] = {
        "slug": slug, "n_input": len(notes), "n_labelled": n_lab,
        "label_coverage": n_lab / len(notes) if notes else None,
        "n_gt": len(gt_notes), "audio_checkpoint": ckpt, "methods": {},
    }

    def build(m):
        if m == "fixed":
            return fixed_bpm_score(notes, 120)
        # stage 6c: the older variants keep the stage 5 readability options (they are fixed comparison points);
        # only `ours_default` and the annotated-beat `oracle*` follow the make_score defaults
        # variants are named explicitly so that the tables keep comparing fixed variants whatever the defaults are
        fixed_v = {"meter": "global", "key_profile": "krumhansl", **LEGACY_READABILITY}
        if m == "ours_midi":
            return make_score(notes, **fixed_v)
        if m == "ours_audio":
            return make_score(notes, beat_info(dataset, slug, ckpt), **fixed_v)
        if m == "ours_audio_anchored":
            return make_score(notes, beat_info(dataset, slug, ckpt), meter="anchored", key_profile="krumhansl", **LEGACY_READABILITY)
        if m == "ours_audio_final0":
            return make_score(notes, beat_info(dataset, slug, "final0"), **fixed_v)
        if m == "ours_audio_final0_anchored":
            return make_score(notes, beat_info(dataset, slug, "final0"), meter="anchored", key_profile="krumhansl", **LEGACY_READABILITY)
        if m == "ours_default":  # make_score defaults + held-out audio beats
            return make_score(notes, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND))
        if m in VARIANTS:
            be, fix, mt_ = VARIANTS[m]
            return make_score(notes, variant_beat_info(dataset, slug, ckpt, be), meter=mt_, key_profile="temperley", beat_fix=fix, **LEGACY_READABILITY)
        rd = parse_rd(m)
        if rd is not None:
            kind, trip, vo, gap = rd
            if kind == "rd":
                return make_score(notes, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND), triplets=trip, voices=vo, max_gap=gap, compound=False)
            bi = {"beats": ann["beats"], "downbeats": ann["downbeats"], "name": "annotated"}
            return make_score(notes, bi, hands="tracking", meter="anchored", triplets=trip, voices=vo, max_gap=gap, compound=False)
        pd = parse_pd(m)
        if pd is not None:  # the two stage 9a options are named; everything else is the stage 8 default written out
            return make_score(notes, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND), triplets="both", max_gap=12, compound="auto",
                              compound_threshold=0.6, offsets=pd[0], voices=pd[1], pedal=pedal_spans)
        rg = parse_regrid(m)
        if rg is not None:
            return make_score(notes, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND), compound="auto", compound_threshold=rg, beat_fix="regrid")
        cm = parse_cmp(m)
        if cm is not None:
            kind, thr = cm
            bi = variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND)
            if thr is None:
                return make_score(notes, bi, compound=False)
            return make_score(notes, bi, compound="auto", compound_threshold=thr, ternary="compound" if kind == "cmp" else "subdivide")
        if m == "oracle_compound":
            from mt.score.metrics import is_compound_ts

            bi = {"beats": ann["beats"], "downbeats": ann["downbeats"], "name": "annotated"}
            return make_score(notes, bi, hands="tracking", meter="anchored", compound=is_compound_ts(ann["time_signature"]))
        if m == "rd_default_compound_on":
            return make_score(notes, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND), compound=True)
        if m in ("oracle", "oracle_fixedhands"):
            bi = {"beats": ann["beats"], "downbeats": ann["downbeats"], "name": "annotated"}
            return make_score(notes, bi, hands="fixed" if m == "oracle_fixedhands" else "tracking", meter="anchored", compound=False)
        raise ValueError(m)

    for m in methods:
        t0 = time.time()
        rec: Dict[str, Any] = {}
        try:
            if m == "musescore":
                xml = musescore_baseline(notes, out_base / "musescore", slug)
                view = align_view(read_musicxml(xml, 0.5), inputs)
                rec["musescore_tempo_bpm"] = read_musicxml(xml, 0.5)["tempo_bpm"]
                rec["musescore_pairs"] = view.get("time_axis", {}).get("n_pairs")
                rec["parses"] = True
                rec["bar_sum_problems"] = bar_sum_problems(xml)
                rec["check_problems"] = None
                rec["musescore_loads"] = True  # MuseScore produced this file itself
            else:
                doc = build(m)
                d = out_base / m / slug
                d.mkdir(parents=True, exist_ok=True)
                save_score(doc, d / "score.json")
                rec["ternary_share"] = doc["source"].get("ternary_share")
                if parse_regrid(m) is not None:
                    rec.update(regrid_stats(doc, variant_beat_info(dataset, slug, ckpt, DEFAULT_BEAT_BACKEND), notes))
                rec["fired"] = "compound=auto" in doc["source"]["method"] and ":fired" in doc["source"]["method"]
                view = view_from_score(doc)
                try:
                    write_musicxml(doc, d / "out.musicxml")
                    write_midi(doc, d / "out.mid")
                    problems = check_musicxml(d / "out.musicxml", doc)
                    rec["check_problems"] = len(problems)
                    rec["check_messages"] = [str(p) for p in problems[:3]]
                    rec["musescore_loads"] = musescore_loads(d / "out.musicxml")
                except Exception as e:  # writer crash is a finding, metrics still computed
                    rec["check_problems"] = None
                    rec["write_error"] = f"{type(e).__name__}: {e}"
                    rec["musescore_loads"] = None
            rec.update(evaluate_view(view, ann, inputs, scope=scope))
            rec["n_view_notes"] = len(view["notes"])
            rec["time_signature"] = view["time_signature"]
            rec["key_fifths"] = view["key_fifths"]
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {e}"
        rec["seconds"] = round(time.time() - t0, 1)
        if m.startswith("ours_audio") or m == "ours_default" or m in VARIANTS:
            from mt.score.metrics import beat_f1

            rec["checkpoint"] = "final0" if "final0" in m else ckpt
            be, fix = (VARIANTS[m][:2] if m in VARIANTS else (DEFAULT_BEAT_BACKEND if m == "ours_default" else "beat_this", None))
            try:
                raw = variant_beat_info(dataset, slug, rec["checkpoint"], be)
                # diagnostic only (not in the tables): the tracker's own output before the pipeline regularises the meter
                rec["raw_tracker_beat_f1"] = beat_f1(ann["beats"], raw["beats"])
                rec["raw_tracker_downbeat_f1"] = beat_f1(ann["downbeats"], raw["downbeats"])
                if be == "hybrid":  # downbeats of the plain tracker that no DBN beat is within 70 ms of (dropped by anchor_beats)
                    import numpy as np

                    from mt.score.meter import MAX_DIST

                    b = np.asarray(raw["beats"])
                    drop = sum(1 for d in raw["downbeats"] if abs(b - d).min() > MAX_DIST)
                    rec["downbeats_total"], rec["downbeats_dropped"] = len(raw["downbeats"]), drop
                    rec["downbeats_dropped_frac"] = drop / len(raw["downbeats"]) if raw["downbeats"] else None
                if m in VARIANTS:  # right after beat_fix, before the meter step
                    fx = fixed_beats(raw, fix, [n["onset"] for n in notes])
                    rec["fixed_beat_f1"] = beat_f1(ann["beats"], fx["beats"])
                    rec["fixed_downbeat_f1"] = beat_f1(ann["downbeats"], fx["downbeats"])
            except Exception as e:
                rec.setdefault("error", f"{type(e).__name__}: {e}")
        piece["methods"][m] = rec
        print(f"  [{slug[:20]}] {m}: " + (rec.get("error") or f"beatF1={rec['beat_f1']:.3f} barpos={rec['barpos_acc']}"),
              flush=True)
    from mt.score.key import estimate_key_fifths

    piece["key_profiles"] = {}
    for prof in KEY_PROFILES:
        k = estimate_key_fifths(notes, prof)
        piece["key_profiles"][prof] = {"fifths": k, "exact": k == ann["key_fifths"]}
    piece["ref_time_signature"] = ann["time_signature"]
    piece["ref_key_fifths"] = ann["key_fifths"]
    return piece


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def summarize(pieces: List[Dict[str, Any]], method: str) -> Dict[str, Any]:
    recs = [p["methods"][method] for p in pieces if method in p["methods"] and "error" not in p["methods"][method]]
    s: Dict[str, Any] = {"n_pieces": len(recs)}
    for k in ("beat_f1", "downbeat_f1", "hand_acc", "hand_coverage", "subbeat_acc", "barpos_acc", "barpos_equiv"):
        s[k] = _mean([r.get(k) for r in recs])
    for k in ("ts_exact", "ts_numerator", "key_exact"):
        s[k] = sum(1 for r in recs if r.get(k))
    s["ts_equiv"] = sum(1 for r in recs if r.get("ts_equiv"))
    s["key_diff_abs_mean"] = _mean([abs(r["key_diff"]) for r in recs if "key_diff" in r])
    s["hand_n"] = sum(r.get("hand_n", 0) for r in recs)
    s["pos_n"] = sum(r.get("pos_n", 0) for r in recs)
    s["offgrid_n"] = sum(r.get("offgrid_n", 0) for r in recs)
    s["check_problems_total"] = sum(r["check_problems"] for r in recs if r.get("check_problems") is not None)
    s["check_problem_pieces"] = sum(1 for r in recs if r.get("check_problems"))
    s["bar_sum_problems_total"] = sum(r.get("bar_sum_problems") or 0 for r in recs)
    loads = [r.get("musescore_loads") for r in recs]
    s["musescore_loads_ok"] = sum(1 for x in loads if x is True)
    s["musescore_loads_known"] = sum(1 for x in loads if x is not None)
    s["errors"] = len(pieces) - len(recs)
    return s


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def method_label(method, piece):
    if method in REF_METHODS:
        return f"{method} ({REF_NOTE})" + ("" if piece["audio_checkpoint"] != "final0" else f" [{NOFOLD_NOTE}]")
    if method in ("ours_audio", "ours_audio_anchored", "ours_default"):
        return f"{method} ({piece['audio_checkpoint']})" + (f" [{NOFOLD_NOTE}]" if piece["audio_checkpoint"] == "final0" else "")
    return method


def checks_cell(r):
    if r.get("write_error"):
        return "NG: write error"
    if r.get("check_problems") is None:
        ok = r.get("parses") and r.get("bar_sum_problems") == 0
        return "OK (parses, bar-sum 0)" if ok else f"parses={r.get('parses')}, bar-sum NG {r.get('bar_sum_problems')}"
    return "OK" if r["check_problems"] == 0 else f"NG({r['check_problems']})"


def loads_cell(r):
    v = r.get("musescore_loads")
    return "?" if v is None else ("yes" if v else "NO")


HEADER = ("| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | "
          "bar-pos acc (n) | checks | MuseScore loads |\n|---|---|---|---|---|---|---|---|---|---|---|\n")


def key_profile_table(kp) -> str:
    """Markdown table: per piece the estimated fifths per profile (✓ = equals the annotation)."""
    if not kp:
        return "(no key-profile data)"
    profs = kp["profiles"]
    lines = ["| Piece | annotated | " + " | ".join(profs) + " |", "|---|---|" + "---|" * len(profs)]
    for p in kp["pieces"]:
        cells = [f"{p[pr]['fifths']:+d} {'✓' if p[pr]['exact'] else '✗'}" for pr in profs]
        lines.append(f"| {p['slug']} | {p['ref_key_fifths']:+d} | " + " | ".join(cells) + " |")
    lines.append("| **exact matches** | | " + " | ".join(f"**{kp['exact'][pr]}/{len(kp['pieces'])}**" for pr in profs) + " |")
    return "\n".join(lines)


def key_profile_md(kp) -> str:
    return "## Key profiles (estimated fifths from this tier's input notes, independent of beats)\n\n" + key_profile_table(kp) + "\n"


def key_profile_summary(pieces) -> Dict[str, Any]:
    rows = [{"slug": p["slug"], "ref_key_fifths": p["ref_key_fifths"], **p["key_profiles"]} for p in pieces]
    return {"profiles": KEY_PROFILES, "pieces": rows,
            "exact": {pr: sum(1 for r in rows if r[pr]["exact"]) for pr in KEY_PROFILES}}


def render_md(result: Dict[str, Any]) -> str:
    pieces = result["pieces"]
    n = len(pieces)
    out = [f"# Score writing on {result['dataset']} (tier: {result['tier']})\n"]
    out.append(f"Input notes: {'ground-truth performance' if result['tier'] == 'gt' else 'transkun detections with labels transferred by match_notes'}. "
               f"Label coverage (labelled / input): " + ", ".join(
                   f"{p['slug'].split('__')[0]} {p['label_coverage']:.1%}" for p in pieces) + ".\n")
    out.append("Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold "
               "(optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as "
               "fifths (difference to annotation).\n")
    known = {m for _, g in GROUPS for m in g}
    groups = GROUPS + [("可読性の変種 (stage 6c)", [m for m in result["methods"] if m not in known])]
    for gname, methods in groups:
        ms = [m for m in methods if m in result["methods"]]
        if not ms:
            continue
        out.append(f"\n## {gname}\n\n" + HEADER)
        for m in ms:
            for p in pieces:
                r = p["methods"].get(m, {})
                if "error" in r:
                    out.append(f"| {p['slug']} | {method_label(m, p)} | ERROR: {r['error']} |||||||||\n")
                    continue
                ts = r["time_signature"]
                key = f"{r['key_fifths']:+d} ({r['key_diff']:+d})"
                hand = f"{f3(r['hand_acc'])} ({r['hand_n']}, {f3(r['hand_coverage'])})"
                out.append(
                    f"| {p['slug']} | {method_label(m, p)} | {f3(r['beat_f1'])} | {f3(r['downbeat_f1'])} | "
                    f"{ts[0]}/{ts[1]} {'✓' if r['ts_exact'] else '✗'} | {key} {'✓' if r['key_exact'] else '✗'} | {hand} | "
                    f"{f3(r['subbeat_acc'])} | {f3(r['barpos_acc'])} ({r['pos_n']}) | {checks_cell(r)} | {loads_cell(r)} |\n")
            s = result["means"][m]
            lbl = m + (f" ({REF_NOTE})" if m in REF_METHODS else "")
            chk = (f"{s['check_problems_total']} problems / {s['check_problem_pieces']} pieces"
                   if m != "musescore" else f"bar-sum problems {s['bar_sum_problems_total']}")
            ld = f"{s['musescore_loads_ok']}/{s['musescore_loads_known']}"
            out.append(
                f"| **mean** | **{lbl}** | {f3(s['beat_f1'])} | {f3(s['downbeat_f1'])} | {s['ts_exact']}/{s['n_pieces']} | "
                f"{s['key_exact']}/{s['n_pieces']} | {f3(s['hand_acc'])} ({s['hand_n']}, {f3(s['hand_coverage'])}) | "
                f"{f3(s['subbeat_acc'])} | {f3(s['barpos_acc'])} ({s['pos_n']}) | {chk} | {ld} |\n")
    out.append("\n" + key_profile_md(result.get("key_profiles")))
    out.append("\nOff-grid reference notes (excluded from sub-beat / bar-pos accuracy): "
               + ", ".join(f"{p['slug'].split('__')[0]} {next(iter(p['methods'].values())).get('offgrid_n', '?')}" for p in pieces) + ".\n")
    return "".join(out)


METER_COLS = ("beat_f1", "downbeat_f1", "subbeat_acc", "barpos_acc")


def render_meter_md(result: Dict[str, Any], readability: Optional[Dict[str, Any]] = None) -> str:
    """Stage 7b table: per piece and mean of beat_f1, downbeat_f1, ts_exact, ts_equiv, subbeat_acc, barpos_acc,
    notevalue_acc (from the readability result `readability`, when given), check problems and MuseScore load."""
    pieces, methods = result["pieces"], result["methods"]
    scope = result.get("scope", "x4")
    n = len(pieces)

    def nv(m, slug):
        if readability is None:
            return None
        for p in readability["pieces"]:
            if p["slug"] == slug and p["in_scope"] and m in p["methods"]:
                return p["methods"][m]["notevalue_acc"]
        return None

    sc = ("metric definitions of stage 4 to 7a (a 6/8 reference has the grid 0, 3, 4, 6, 8, 9)" if scope == "x4" else
          "stage 7b definitions (a 6/8 / 9/8 / 12/8 reference has the grid 0, 2, .. 10; bar position counts dotted-quarter beats)")
    out = [f"# Compound-meter switch on {result['dataset']} (tier: {result['tier']}, scope: {scope})\n\n",
           f"Scope `{scope}`: {sc}. Means are macro means over all {n} pieces. `ts_equiv`: same beats per bar and same kind "
           "(compound or simple) as the reference. `notevalue_acc` comes from `eval_readability.py` (scope all), `-` where it was "
           "not run. `oracle_compound` = annotated beats, compound=True for compound references only; `rd_default_compound_on` = "
           "default beats, compound=True for every piece.\n\n"]
    out.append("| Piece | reference | Method | beat F1 | downbeat F1 | time sig | ts_exact | ts_equiv | sub-beat acc | "
               "bar-pos acc (n, offgrid) | notevalue acc | checks | MuseScore loads |\n"
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for m in methods:
        for p in pieces:
            r = p["methods"].get(m, {})
            rt = p["ref_time_signature"]
            if "error" in r:
                out.append(f"| {p['slug']} | {rt[0]}/{rt[1]} | {m} | ERROR: {r['error']} ||||||||||\n")
                continue
            ts = r["time_signature"]
            out.append(f"| {p['slug']} | {rt[0]}/{rt[1]} | {m} | {f3(r['beat_f1'])} | {f3(r['downbeat_f1'])} | {ts[0]}/{ts[1]} | "
                       f"{'yes' if r['ts_exact'] else 'no'} | {'yes' if r.get('ts_equiv') else 'no'} | {f3(r['subbeat_acc'])} | "
                       f"{f3(r['barpos_acc'])} ({r['pos_n']}, {r['offgrid_n']}) | {f3(nv(m, p['slug']))} | {checks_cell(r)} | "
                       f"{loads_cell(r)} |\n")
        s = result["means"][m]
        nvs = [x for x in (nv(m, p["slug"]) for p in pieces) if x is not None]
        out.append(f"| **mean** | | **{m}** | {f3(s['beat_f1'])} | {f3(s['downbeat_f1'])} | | {s['ts_exact']}/{s['n_pieces']} | "
                   f"{s['ts_equiv']}/{s['n_pieces']} | {f3(s['subbeat_acc'])} | {f3(s['barpos_acc'])} ({s['pos_n']}, {s['offgrid_n']}) | "
                   f"{f3(_mean(nvs))} (n={len(nvs)}) | {s['check_problems_total']} problems / {s['check_problem_pieces']} pieces | "
                   f"{s['musescore_loads_ok']}/{s['musescore_loads_known']} |\n")
    return "".join(out)


def merge_results(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
    """`new` (this run) on top of `old` (earlier file): methods of `old` that were not re-run are kept as they were.
    Both must describe the same pieces."""
    if [p["slug"] for p in old["pieces"]] != [p["slug"] for p in new["pieces"]]:
        raise ValueError("cannot merge results of different piece lists")
    methods = [m for m in old["methods"] if m not in new["methods"]] + list(new["methods"])
    pieces = []
    for po, pn in zip(old["pieces"], new["pieces"]):
        p = dict(pn)
        p["methods"] = {m: (pn["methods"][m] if m in pn["methods"] else po["methods"][m]) for m in methods}
        pieces.append(p)
    return {**new, "methods": methods, "pieces": pieces, "means": {m: summarize(pieces, m) for m in methods},
            "means_x4": x4_means(pieces, methods)}


def x4_means(pieces, methods):
    """Means over the pieces whose reference time signature has denominator 4."""
    sub = [p for p in pieces if p.get("ref_time_signature", [4, 4])[1] == 4]
    return {m: summarize(sub, m) for m in methods}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evaluate score writing on ASAP")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--tier", required=True, choices=["gt", "transkun"])
    ap.add_argument("--methods", default=",".join(ALL_METHODS))
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--merge", action="store_true",
                    help="keep the methods of an existing results file that are not re-run now (their records are not touched)")
    ap.add_argument("--scope", default="x4", choices=SCOPES,
                    help="x4 (default): the metric definitions of stage 4 to 7a, so that existing tables are reproduced; "
                         "all: stage 7b definitions (6/8, 9/8, 12/8 references on their own grid). Per-piece values only "
                         "differ for compound references; `means` always cover every piece of the dataset, `means_x4` "
                         "the pieces whose reference has denominator 4")
    args = ap.parse_args(argv)
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    bad = [m for m in methods if m not in ALL_METHODS and m not in METER_METHODS and parse_rd(m) is None and parse_cmp(m) is None and parse_regrid(m) is None and parse_pd(m) is None]
    if bad:
        ap.error(f"unknown methods {bad}")
    ds = Path(args.dataset).name
    slugs = sorted(p.name[: -len(".gt.json")] for p in (ROOT / args.dataset).glob("*.gt.json"))
    if not slugs:
        print("no pieces found", file=sys.stderr)
        return 1
    # beat-tracker runs are cached; run them here (serially) so workers only read
    for s in slugs:
        pre = []
        rd_kinds = [m for m in methods if (parse_rd(m) or ("",))[0] == "rd"]
        if any(m in methods for m in ("ours_audio", "ours_audio_anchored", "ours_default", "rd_default_compound_on")) or rd_kinds or any(uses_default_beats(m) for m in methods) or any(
                VARIANTS[m][0] in ("beat_this", "hybrid") for m in methods if m in VARIANTS):
            pre.append((piece_checkpoint(s), "beat_this"))
        if any(m in methods for m in REF_METHODS):
            pre.append(("final0", "beat_this"))
        if "ours_default" in methods or "rd_default_compound_on" in methods or rd_kinds or any(uses_default_beats(m) for m in methods) or any(VARIANTS[m][0] in ("beat_this_dbn", "hybrid") for m in methods if m in VARIANTS):
            pre.append((piece_checkpoint(s), "beat_this_dbn"))
        for ck, be in pre:
            try:
                beat_info(args.dataset, s, ck, be)
            except Exception as e:  # recorded per method by run_piece (cell becomes an error)
                print(f"beat backend {be} failed on {s}: {type(e).__name__}: {e}", file=sys.stderr)
    jobs = [(args.dataset, args.tier, s, methods, args.scope) for s in slugs]
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            pieces = list(ex.map(run_piece, jobs))
    else:
        pieces = [run_piece(j) for j in jobs]
    result = {"dataset": ds, "tier": args.tier, "methods": methods, "pieces": pieces,
              "means": {m: summarize(pieces, m) for m in methods},
              "key_profiles": key_profile_summary(pieces), "scope": args.scope}
    result["means_x4"] = x4_means(pieces, methods)
    res_dir = ROOT / args.results_dir
    res_dir.mkdir(parents=True, exist_ok=True)
    jp = res_dir / f"score_{ds}_{args.tier}.json"
    if args.merge and jp.exists():
        result = merge_results(load_json(jp), result)
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    (res_dir / f"score_{ds}_{args.tier}.md").write_text(render_md(result), encoding="utf-8")
    print(f"wrote {jp}")
    errs = [(p["slug"], m, r["error"]) for p in pieces for m, r in p["methods"].items() if "error" in r]
    for e in errs:
        print("ERROR", *e, file=sys.stderr)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
