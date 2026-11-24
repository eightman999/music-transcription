#!/usr/bin/env python3
"""Readability metrics (triplet beats, note values, voice links, MusicXML statistics) of cached score-writing runs.

Usage: .venv/bin/python scripts/eval_readability.py --dataset data/asap_dev --tier gt|transkun --methods oracle ours_default
Reads out/score/<dataset>/<tier>/<method>/<slug>/{score.json,out.musicxml} written by scripts/eval_score.py and
data/<dataset>/<slug>.labels.json written by scripts/add_score_labels.py; writes results/readability_<dataset>_<tier>.{md,json}.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_score import load_json, render_meter_md, sorted_notes  # noqa: E402

MEAN_KEYS = ["triplet_precision", "triplet_recall", "triplet_f1", "notevalue_acc", "notevalue_short", "notevalue_long",
             "notevalue_acc_long", "voice_link_p", "voice_link_r", "voice_link_f1"]
POOL_KEYS = ["triplet_est_n", "triplet_est_correct", "triplet_ref_n", "triplet_ref_found", "dur_n", "dur_excluded_n",
             "dur_dropped_n", "notevalue_acc_long_n", "voice_link_est_n", "voice_link_ref_n", "voice_link_correct"]
XML_KEYS = ["notes", "rests", "rests_measure", "tie_starts", "tuplet_starts", "measures", "measures_multi_voice"]


def piece_inputs(dataset, tier, slug):
    """(inputs, labels) of a piece with the same input note list and `src` order as scripts/eval_score.py."""
    from mt.score.metrics import label_notes
    from mt.score.readability import transfer_labels

    ds = Path(dataset).name
    dpath = ROOT / dataset
    gt_notes = sorted_notes(load_json(dpath / f"{slug}.gt.json")["notes"])
    lab_doc = load_json(dpath / f"{slug}.labels.json")
    gt_labels = lab_doc["labels"]
    if len(gt_labels) != len(gt_notes):
        raise ValueError(f"{slug}: labels ({len(gt_labels)}) and gt notes ({len(gt_notes)}) differ")
    if tier == "gt":
        raw, hs, ls = gt_notes, [{"hand": n.get("hand"), "score_beat": n.get("score_beat")} for n in gt_notes], gt_labels
    else:
        raw = sorted_notes(load_json(ROOT / "out/detect" / ds / "transkun" / f"{slug}.json")["notes"])
        hs, ls = label_notes(raw, gt_notes), transfer_labels(raw, gt_notes, gt_labels)
    inputs = [{**h, "onset": n["onset"], "pitch": n["pitch"]} for n, h in zip(raw, hs)]
    return inputs, ls


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def summarize_pieces(pieces, methods, ds, tier):
    scope = [p for p in pieces if p["in_scope"]]
    summary = {}
    for m in methods:
        rs = [p["methods"][m] for p in scope]
        s = {"n_pieces": len(rs)}
        s.update({k: mean([r[k] for r in rs]) for k in MEAN_KEYS})
        s["voice2_share"] = mean([r.get("voice2_share") for r in rs])
        s.update({k: sum(r[k] for r in rs if r[k] is not None) for k in POOL_KEYS})
        p_, r_ = (s["triplet_est_correct"] / s["triplet_est_n"] if s["triplet_est_n"] else None,
                  s["triplet_ref_found"] / s["triplet_ref_n"] if s["triplet_ref_n"] else None)
        s["triplet_pooled_precision"], s["triplet_pooled_recall"] = p_, r_
        s["triplet_pooled_f1"] = 2 * p_ * r_ / (p_ + r_) if p_ and r_ else None
        x = {k: sum(r["xml"][k] for r in rs) for k in XML_KEYS}
        s["xml_total"] = x
        s["xml_per_100_notes"] = {k: 100 * x[k] / x["notes"] if x["notes"] else None for k in XML_KEYS}
        summary[m] = s
    ref_x = {k: sum(p["reference_xml"][k] for p in scope) for k in XML_KEYS}
    summary["reference"] = {"xml_total": ref_x, "xml_per_100_notes": {k: 100 * ref_x[k] / ref_x["notes"] for k in XML_KEYS}}
    return {"dataset": ds, "tier": tier, "methods": methods, "pieces": pieces, "means": summary,
            "out_of_scope": [p["slug"] for p in pieces if not p["in_scope"]]}


def main(argv=None):
    from mt.score.readability import evaluate_readability, in_scope, xml_stats

    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--tier", required=True, choices=["gt", "transkun"])
    ap.add_argument("--methods", nargs="+", required=True)
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--merge", action="store_true", help="keep the methods of an existing results file that are not re-run now")
    ap.add_argument("--scope", default="x4", choices=["x4", "all"],
                    help="x4 (default): references with denominator 4 only (every table up to stage 7a); all: also 3/8 and "
                         "compound 6/8, 9/8, 12/8 references (note values in the reference's own beat unit, triplet metrics "
                         "for simple references only)")
    ap.add_argument("--meter-md", default=None, metavar="SCORE_JSON:OUT_MD",
                    help="also write the stage 7b table: SCORE_JSON is an eval_score.py result file of the same dataset / tier "
                         "(its methods are listed, notevalue_acc comes from this run)")
    a = ap.parse_args(argv)
    ds = Path(a.dataset).name
    dpath = ROOT / a.dataset
    slugs = sorted(p.name[: -len(".gt.json")] for p in dpath.glob("*.gt.json"))
    base = ROOT / "out/score" / ds / a.tier
    missing = [str(base / m / s / f) for m in a.methods for s in slugs for f in ("score.json", "out.musicxml")
               if not (base / m / s / f).exists()]
    if missing:
        sys.exit("missing cached score output (create it with: .venv/bin/python scripts/eval_score.py --dataset "
                 f"{a.dataset} --tier {a.tier} --methods {','.join(a.methods)}):\n  " + "\n  ".join(missing[:10]))
    pieces = []
    for s in slugs:
        ann = load_json(dpath / f"{s}.ann.json")
        rec = {"slug": s, "time_signature": ann["time_signature"], "in_scope": in_scope(ann, a.scope),
               "reference_xml": xml_stats(dpath / f"{s}.score.musicxml"), "methods": {}}
        if rec["in_scope"]:
            inputs, labels = piece_inputs(a.dataset, a.tier, s)
            rec["n_input"] = len(inputs)
            rec["n_labelled_dur"] = sum(1 for l in labels if l["score_dur_q"] is not None)
            for m in a.methods:
                d = base / m / s
                doc = load_json(d / "score.json")
                r = evaluate_readability(doc, ann, inputs, labels, scope=a.scope)
                r["voice2_share"] = sum(1 for n in doc["notes"] if n.get("voice", 1) == 2) / len(doc["notes"]) if doc["notes"] else None
                r["xml"] = xml_stats(d / "out.musicxml")
                rec["methods"][m] = r
        pieces.append(rec)
    res = ROOT / a.results_dir
    stem = f"readability_{ds}_{a.tier}"
    methods = list(a.methods)
    if a.merge and (res / f"{stem}.json").exists():
        old = load_json(res / f"{stem}.json")
        if [p["slug"] for p in old["pieces"]] != [p["slug"] for p in pieces]:
            sys.exit("cannot merge results of different piece lists")
        methods = [m for m in old["methods"] if m not in methods] + methods
        for po, pn in zip(old["pieces"], pieces):
            pn["methods"] = {m: (pn["methods"][m] if m in pn["methods"] else po["methods"][m]) for m in methods if pn["in_scope"]}
    result = summarize_pieces(pieces, methods, ds, a.tier)
    result["scope"] = a.scope
    res.mkdir(parents=True, exist_ok=True)
    (res / f"{stem}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    (res / f"{stem}.md").write_text(render_md(result))
    print(f"wrote {res / stem}.json / .md")
    if a.meter_md:
        src, dst = a.meter_md.split(":", 1)
        Path(dst).write_text(render_meter_md(load_json(src), result), encoding="utf-8")
        print(f"wrote {dst}")
    return 0


def render_md(res):
    cols = MEAN_KEYS
    out = [f"# Readability on {res['dataset']} (tier: {res['tier']})\n\n",
           (("Pieces with time-signature denominator 4 only" if res.get("scope", "x4") == "x4" else
            "Scope all: 3/8 and compound 6/8, 9/8, 12/8 references included (triplet metrics only for simple references)")
            + "; means are macro means over those pieces. ")
           + f"Out of scope: {', '.join(res['out_of_scope']) or 'none'}.\n\n"]
    out.append("## Per piece\n\n| Piece | Method | " + " | ".join(cols) + " | triplet est (ok/n) | triplet ref (found/n) | dur n (excl, dropped) | voice links est/ref/ok |\n")
    out.append("|---|---|" + "---|" * (len(cols) + 4) + "\n")
    for p in res["pieces"]:
        if not p["in_scope"]:
            continue
        for m in res["methods"]:
            r = p["methods"][m]
            out.append(f"| {p['slug']} | {m} | " + " | ".join(f3(r[k]) for k in cols)
                       + f" | {r['triplet_est_correct']}/{r['triplet_est_n']} | {r['triplet_ref_found']}/{r['triplet_ref_n']}"
                       + f" | {r['dur_n']} ({r['dur_excluded_n']}, {r['dur_dropped_n']}) | {r['voice_link_est_n']}/{r['voice_link_ref_n']}/{r['voice_link_correct']} |\n")
    out.append("\n## Mean over pieces\n\n| Method | pieces | " + " | ".join(cols) + " |\n|---|---|" + "---|" * len(cols) + "\n")
    for m in res["methods"]:
        s = res["means"][m]
        out.append(f"| {m} | {s['n_pieces']} | " + " | ".join(f3(s[k]) for k in cols) + " |\n")
    out.append("\n## Pooled counts\n\n| Method | triplet est ok/n | pooled P | triplet ref found/n | pooled R | dur n (excluded, dropped) | acc_long n | link est/ref/ok |\n|---|---|---|---|---|---|---|---|\n")
    for m in res["methods"]:
        s = res["means"][m]
        out.append(f"| {m} | {s['triplet_est_correct']}/{s['triplet_est_n']} | {f3(s['triplet_pooled_precision'])} | "
                   f"{s['triplet_ref_found']}/{s['triplet_ref_n']} | {f3(s['triplet_pooled_recall'])} | "
                   f"{s['dur_n']} ({s['dur_excluded_n']}, {s['dur_dropped_n']}) | {s['notevalue_acc_long_n']} | "
                   f"{s['voice_link_est_n']}/{s['voice_link_ref_n']}/{s['voice_link_correct']} |\n")
    out.append("\n## MusicXML statistics per 100 notes (pooled over in-scope pieces)\n\n| Source | notes (total) | " + " | ".join(k for k in XML_KEYS[1:]) + " |\n|---|---|" + "---|" * (len(XML_KEYS) - 1) + "\n")
    for m in ["reference"] + res["methods"]:
        s = res["means"][m]
        out.append(f"| {m} | {s['xml_total']['notes']} | " + " | ".join(f"{s['xml_per_100_notes'][k]:.2f}" for k in XML_KEYS[1:]) + " |\n")
    return "".join(out)


if __name__ == "__main__":
    sys.exit(main())
