#!/usr/bin/env python3
"""Stage 7c summaries of the automatic compound-meter decision.

  make_meter_summary.py dev  --src _staging/stage7c/dev            -> results/meter_choice.json, results/meter_summary_dev.md
  make_meter_summary.py test --src _staging/stage7c/test --chosen cmp_s3_60|cmp_off  -> results/meter_summary_test.md

`--src` holds the eval_score.py / eval_readability.py result files (scope all) of the datasets and tiers; they are copied to
results/meter_<mode>_{score,readability}_<dataset>_<tier>.json so that every number of a summary can be traced to a committed file.
The choice rule is mechanical (see .rdsh/tasks/stage7c.md section 3); condition 3 and 4 need out/score (the score.json files) and
the per-record check / MuseScore fields.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mt.score.metrics import is_compound_ts  # noqa: E402

DEV = ["asap_dev", "asap_dev2"]
TEST = ["asap5", "asap_test2"]
CMP = ["cmp_off", "cmp_s3_55", "cmp_s3_60", "cmp_s3_65"]
SUB3 = ["sub3_s3_55", "sub3_s3_60", "sub3_s3_65"]
THR = {"cmp_off": None, "cmp_s3_55": 0.55, "cmp_s3_60": 0.60, "cmp_s3_65": 0.65, "sub3_s3_55": 0.55, "sub3_s3_60": 0.60,
       "sub3_s3_65": 0.65}
COLS = ["beat_f1", "downbeat_f1", "subbeat_acc", "barpos_acc", "barpos_equiv", "notevalue_acc"]
MARGIN, TIE = 0.01, 0.005


def load(p):
    return json.loads(Path(p).read_text())


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def collect(src, datasets, tier, mode):
    """Pieces of all datasets for one tier: {"ds", "slug", "ref_ts", "methods": {m: record + notevalue_acc}}; copies the sources."""
    pieces = []
    for ds in datasets:
        sc = load(Path(src) / f"score_{ds}_{tier}.json")
        rd = load(Path(src) / f"readability_{ds}_{tier}.json")
        for name, d in ((f"score_{ds}_{tier}", sc), (f"readability_{ds}_{tier}", rd)):
            shutil.copyfile(Path(src) / f"{name}.json", ROOT / "results" / f"meter_{mode}_{name}.json")
        nv = {p["slug"]: p for p in rd["pieces"]}
        for p in sc["pieces"]:
            recs = {}
            for m, r in p["methods"].items():
                r = dict(r)
                rp = nv.get(p["slug"], {}).get("methods", {}).get(m)
                r["notevalue_acc"] = rp["notevalue_acc"] if rp else None
                recs[m] = r
            pieces.append({"ds": ds, "slug": p["slug"], "ref_ts": p["ref_time_signature"], "methods": recs})
    return pieces


def is_comp(p):
    return is_compound_ts(p["ref_ts"])


def subset(pieces, name, method=None):
    if name == "all":
        return pieces
    if name == "compound":
        return [p for p in pieces if is_comp(p)]
    if name == "simple":
        return [p for p in pieces if not is_comp(p)]
    if name == "fired":
        return [p for p in pieces if p["methods"][method].get("fired")]
    if name == "not_fired":
        return [p for p in pieces if not p["methods"][method].get("fired")]
    return [p for p in pieces if p["ds"] == name]


def means(pieces, method):
    recs = [p["methods"][method] for p in pieces if method in p["methods"] and "error" not in p["methods"][method]]
    out = {"n": len(recs)}
    for k in COLS:
        out[k] = mean([r.get(k) for r in recs])
    out["ts_exact"] = sum(1 for r in recs if r.get("ts_exact"))
    out["ts_equiv"] = sum(1 for r in recs if r.get("ts_equiv"))
    return out


def piece_row(p, m, base=None):
    r = p["methods"][m]
    if "error" in r:
        return f"| {p['slug']} | {m} | ERROR {r['error']} |"
    ts = r["time_signature"]
    eq = f3(r.get("barpos_equiv"))
    if r.get("barpos_equiv_scale") is not None:
        eq += f" (s={r['barpos_equiv_scale']}, ratio={f3(r.get('barpos_equiv_ratio'))})"
    ref = f"{p['ref_ts'][0]}/{p['ref_ts'][1]}"
    return (f"| {p['slug']} | {ref} | {m} | {f3(r.get('ternary_share'))} | {'yes' if r.get('fired') else 'no'} | {ts[0]}/{ts[1]} | "
            f"{'yes' if r['ts_exact'] else 'no'} | {'yes' if r.get('ts_equiv') else 'no'} | {f3(r['beat_f1'])} | {f3(r['downbeat_f1'])} | "
            f"{f3(r['subbeat_acc'])} | {f3(r['barpos_acc'])} | {eq} | {f3(r.get('notevalue_acc'))} |")


HEAD = ("| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | "
        "bar-pos equiv | notevalue |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")


def mean_row(label, mm, extra=""):
    return (f"| {label} | n={mm['n']} | ts_exact {mm['ts_exact']}, ts_equiv {mm['ts_equiv']} | " + " | ".join(f3(mm[k]) for k in COLS) + f" |{extra}")


MHEAD = "| subset | pieces | time signature | " + " | ".join(COLS) + " |\n|---|---|---|" + "---|" * len(COLS) + "\n"


def changes(pieces, m, base="cmp_off", tol=0.02):
    up = down = 0
    for p in pieces:
        a, b = p["methods"][m].get("barpos_acc"), p["methods"][base].get("barpos_acc")
        if a is None or b is None:
            continue
        up += a - b > tol
        down += b - a > tol
    return up, down


def means_tables(pieces, methods, datasets, label_fn=lambda m: m):
    out = []
    subsets = [("all", f"all {len(pieces)}")] + [(d, d) for d in datasets] + [("compound", "annotated compound"), ("simple", "simple")]
    for key, lab in subsets:
        sub = subset(pieces, key)
        out.append(f"\n### Means: {lab} ({len(sub)} pieces)\n\n" + MHEAD)
        for m in methods:
            out.append(mean_row(label_fn(m), means(sub, m)) + "\n")
    return "".join(out)


def fired_tables(pieces, methods):
    out = ["\n### Means over the pieces a variant fires on / does not fire on\n\n| variant | subset | pieces | " + " | ".join(COLS) + " |\n|---|---|---|" + "---|" * len(COLS) + "\n"]
    for m in methods:
        if THR.get(m) is None:
            continue
        for key in ("fired", "not_fired"):
            sub = subset(pieces, key, m)
            mm = means(sub, m)
            out.append(f"| {m} | {key} | {mm['n']} | " + " | ".join(f3(mm[k]) for k in COLS) + " |\n")
            if key == "fired" and sub:
                mo = means(sub, "cmp_off")
                out.append(f"| (cmp_off on the same pieces) | | {mo['n']} | " + " | ".join(f3(mo[k]) for k in COLS) + " |\n")
    return "".join(out)


def strip_source(doc):
    d = json.loads(json.dumps(doc))
    d["source"] = {k: v for k, v in d["source"].items() if k not in ("method", "ternary_share")}
    return d


def identical_when_not_fired(pieces_by_ds_tier, m):
    """Condition 3: on the pieces (tier gt, development sets) the variant does not fire on, score.json (without the source
    method / ternary_share) equals that of cmp_off."""
    n = bad = 0
    for ds, pieces in pieces_by_ds_tier.items():
        for p in pieces:
            if p["methods"][m].get("fired"):
                continue
            n += 1
            a = load(ROOT / "out/score" / ds / "gt" / m / p["slug"] / "score.json")
            b = load(ROOT / "out/score" / ds / "gt" / "cmp_off" / p["slug"] / "score.json")
            bad += strip_source(a) != strip_source(b)
    return n, bad


def checks(allpieces, m):
    """Condition 4: records of both development sets and both tiers with 0 problems / loading in MuseScore."""
    recs = [p["methods"][m] for p in allpieces]
    ok = sum(1 for r in recs if r.get("check_problems") == 0 and r.get("musescore_loads") is True and "error" not in r)
    return ok, len(recs)


def dev(args):
    src = args.src
    gt = collect(src, DEV, "gt", "dev")
    tr = collect(src, DEV, "transkun", "dev")
    by_ds = {ds: [p for p in gt if p["ds"] == ds] for ds in DEV}
    bar = {m: means(gt, m)["barpos_acc"] for m in CMP}
    sub = {m: means(gt, m)["subbeat_acc"] for m in CMP}
    base_b, base_s = bar["cmp_off"], sub["cmp_off"]
    verdict = {}
    for m in CMP[1:]:
        c3n, c3bad = identical_when_not_fired(by_ds, m)
        ok4, n4 = checks(gt + tr, m)
        conds = {"1_barpos_gain_over_0.01": {"value": bar[m] - base_b, "pass": bar[m] - base_b > MARGIN},
                 "2_subbeat_not_below_off": {"value": sub[m] - base_s, "pass": sub[m] >= base_s},
                 "3_identical_when_not_fired": {"pieces_compared": c3n, "different": c3bad, "pass": c3bad == 0},
                 "4_checks_and_musescore": {"outputs_ok": ok4, "outputs": n4, "pass": ok4 == n4}}
        verdict[m] = {"mean_barpos_acc": bar[m], "mean_subbeat_acc": sub[m], "conditions": conds,
                      "passes": all(c["pass"] for c in conds.values()),
                      "fires_on": sum(1 for p in gt if p["methods"][m].get("fired"))}
    passing = [m for m in CMP[1:] if verdict[m]["passes"]]
    if passing:
        best = max(bar[m] for m in passing)
        near = [m for m in passing if best - bar[m] <= TIE]
        chosen = max(near, key=lambda m: THR[m])
    else:
        chosen = "cmp_off"
    ranking = sorted(CMP, key=lambda m: -bar[m])
    choice = {"stage": "7c", "development": DEV, "tier": "gt", "scope": "all", "n_pieces": len(gt),
              "rank_by_mean_barpos_acc": ranking, "mean_barpos_acc": bar, "mean_subbeat_acc": sub,
              "variants": verdict, "chosen": chosen,
              "chosen_compound": "auto" if chosen != "cmp_off" else False, "chosen_threshold": THR[chosen],
              "rule": "best cmp_* by mean barpos_acc replaces cmp_off only if: gain > 0.01, subbeat not below, identical output where "
                      "not fired, 0 problems and MuseScore load on both dev sets and both tiers; among passing variants within 0.005 "
                      "of the best the higher threshold; none passing -> cmp_off",
              "sources": sorted(p.name for p in (ROOT / "results").glob("meter_dev_*.json"))}
    (ROOT / "results/meter_choice.json").write_text(json.dumps(choice, indent=1, ensure_ascii=False) + "\n")
    out = ["# Stage 7c: automatic compound decision, development sets (asap_dev + asap_dev2, tier gt, scope all)\n\n",
           "20 pieces is a small sample, and the thresholds 0.55 / 0.60 / 0.65 sit in a gap of the diagnosis table (0.50 to 0.57) that was "
           "read from these same pieces. `asap_dev2` is a MAESTRO train/validation recording set (`detector_leak`): the transkun tier is "
           "optimistic there (the choice uses tier gt only; transkun is used for the check / load condition). Variants: default hybrid beats; "
           "`cmp_off` = the default before this stage, `cmp_s3_<thr>` = compound=auto at that threshold; `sub3_*` (reference only, not in "
           "the choice) subdivide the beat instead; `oracle` / `oracle_compound` annotated beats. bar-pos equiv = relaxed bar position "
           "(`metrics.barpos_equiv`; s = scale, ratio = estimate bar / scaled reference bar).\n\n",
           "## Decision\n\n", f"**chosen: `{chosen}`**" + (f" (compound=auto, threshold {THR[chosen]})" if chosen != "cmp_off" else " (nothing changes)") + "\n\n",
           "| variant | mean barpos_acc | gain vs cmp_off | mean subbeat_acc | fires on | cond 1 (> 0.01) | cond 2 (subbeat) | cond 3 (identical when not fired: different/compared) | cond 4 (checks + MuseScore: ok/outputs) | passes |\n|---|---|---|---|---|---|---|---|---|---|\n"]
    out.append(f"| cmp_off | {f3(base_b)} | - | {f3(base_s)} | 0 | | | | | |\n")
    for m in CMP[1:]:
        v = verdict[m]
        c = v["conditions"]
        out.append(f"| {m} | {f3(bar[m])} | {bar[m] - base_b:+.4f} | {f3(sub[m])} | {v['fires_on']} | {'pass' if c['1_barpos_gain_over_0.01']['pass'] else 'FAIL'} | "
                   f"{'pass' if c['2_subbeat_not_below_off']['pass'] else 'FAIL'} ({sub[m] - base_s:+.4f}) | "
                   f"{'pass' if c['3_identical_when_not_fired']['pass'] else 'FAIL'} ({c['3_identical_when_not_fired']['different']}/{c['3_identical_when_not_fired']['pieces_compared']}) | "
                   f"{'pass' if c['4_checks_and_musescore']['pass'] else 'FAIL'} ({c['4_checks_and_musescore']['outputs_ok']}/{c['4_checks_and_musescore']['outputs']}) | {'yes' if v['passes'] else 'no'} |\n")
    out.append(f"\nRanking by mean barpos_acc: {', '.join(f'{m} {f3(bar[m])}' for m in ranking)}.\n")
    out.append("\n## Pieces improved / worsened by more than 0.02 in barpos_acc against cmp_off\n\n| variant | improved | worsened |\n|---|---|---|\n")
    for m in CMP[1:]:
        u, d = changes(gt, m)
        out.append(f"| {m} | {u} | {d} |\n")
    allm = CMP + SUB3 + ["oracle", "oracle_compound"]
    out.append("\n## Means (tier gt)\n" + means_tables(gt, allm, DEV, lambda m: m + (" (参考)" if m in SUB3 or m.startswith("oracle") else "")))
    out.append(fired_tables(gt, CMP[1:]))
    out.append("\n## Per piece, the four cmp variants (tier gt)\n\n" + HEAD)
    for p in gt:
        for m in CMP:
            out.append(piece_row(p, m) + "\n")
    out.append("\n## Reference rows per piece (not used in the choice)\n\n" + HEAD)
    for p in gt:
        for m in SUB3 + ["oracle", "oracle_compound"]:
            out.append(piece_row(p, m) + "\n")
    tm = ["| variant | tier | dataset | outputs with 0 check problems | MuseScore loads | outputs |\n|---|---|---|---|---|---|\n"]
    for m in CMP + SUB3:
        for tier, ps in (("gt", gt), ("transkun", tr)):
            for ds in DEV:
                rs = [p["methods"][m] for p in ps if p["ds"] == ds]
                tm.append(f"| {m} | {tier} | {ds} | {sum(1 for r in rs if r.get('check_problems') == 0)} | {sum(1 for r in rs if r.get('musescore_loads') is True)} | {len(rs)} |\n")
    out.append("\n## Checks and MuseScore loads (both tiers)\n\n" + "".join(tm))
    (ROOT / "results/meter_summary_dev.md").write_text("".join(out), encoding="utf-8")
    print("chosen", chosen)
    print(json.dumps({m: {"barpos": bar[m], "subbeat": sub[m]} for m in CMP}, indent=1))
    return 0


def test(args):
    src, chosen = args.src, args.chosen
    gt = collect(src, TEST, "gt", "test")
    tr = collect(src, TEST, "transkun", "test")
    names = ["fixed", "musescore", "oracle", "oracle_compound"]
    ref_cmp = [m for m in CMP if m not in ("cmp_off", chosen)]
    out = ["# Stage 7c: automatic compound decision, test sets (asap5 + asap_test2, scope all, run once after the choice was committed)\n\n",
           f"Chosen on the development sets (`results/meter_choice.json`): **`{chosen}`**; `ours_default` follows it, `cmp_off` is the previous default. "
           "`asap_test2` is a MAESTRO train/validation recording set (`detector_leak`): its transkun tier is optimistic. "
           "Variants other than the chosen one and `cmp_off` are labelled 参考 (選択には不使用). "
           "Note: the `oracle` rows were run a second time (merged into the result files) after `eval_score.py` was changed to pin "
           "`compound=False` for `oracle` (the first run followed the new default `auto` by mistake); no other row was re-run.\n"]
    for tier, ps in (("gt", gt), ("transkun", tr)):
        out.append(f"\n## Tier {tier}\n")
        meth = ["cmp_off", "ours_default"] + [m for m in ref_cmp] + SUB3 + names
        lab = lambda m: m + (" (参考 (選択には不使用))" if m in ref_cmp or m in SUB3 else "")
        out.append(means_tables(ps, meth, TEST, lab))
        out.append(fired_tables(ps, ["ours_default"] if False else CMP[1:]))
        out.append(f"\n### Per piece, chosen vs cmp_off (tier {tier})\n\n" + HEAD)
        for p in ps:
            for m in ("cmp_off", "ours_default"):
                out.append(piece_row(p, m) + "\n")
        out.append(f"\n### Per piece, other methods (tier {tier})\n\n" + HEAD)
        for p in ps:
            for m in [x for x in ref_cmp + SUB3 + ["oracle", "oracle_compound"]]:
                out.append(piece_row(p, m) + "\n")
    out.append("\n## Pieces on which the chosen default fired (tier gt)\n\n| piece | reference | S3 | written |\n|---|---|---|---|\n")
    for p in gt:
        r = p["methods"]["ours_default"]
        if r.get("fired"):
            out.append(f"| {p['slug']} | {p['ref_ts'][0]}/{p['ref_ts'][1]} | {f3(r.get('ternary_share'))} | {r['time_signature'][0]}/{r['time_signature'][1]} |\n")
    out.append("\n## S3 of every test piece (default beats)\n\n| piece | reference | S3 |\n|---|---|---|\n")
    for p in gt:
        out.append(f"| {p['slug']} | {p['ref_ts'][0]}/{p['ref_ts'][1]} | {f3(p['methods']['cmp_off'].get('ternary_share'))} |\n")
    out.append("\n## Checks (0 problems) and MuseScore loads per dataset, tier and method\n\n| tier | dataset | method | 0 check problems | MuseScore loads | outputs |\n|---|---|---|---|---|---|\n")
    for tier, ps in (("gt", gt), ("transkun", tr)):
        for ds in TEST:
            for m in ps[0]["methods"]:
                rs = [p["methods"][m] for p in ps if p["ds"] == ds]
                ok = sum(1 for r in rs if (r.get("check_problems") == 0) or (m == "musescore" and r.get("parses")))
                ld = sum(1 for r in rs if r.get("musescore_loads") is True)
                out.append(f"| {tier} | {ds} | {m} | {ok} | {ld} | {len(rs)} |\n")
    (ROOT / "results/meter_summary_test.md").write_text("".join(out), encoding="utf-8")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["dev", "test"])
    ap.add_argument("--src", required=True)
    ap.add_argument("--chosen", default=None)
    a = ap.parse_args(argv)
    if a.mode == "test" and not a.chosen:
        ap.error("--chosen is required")
    return dev(a) if a.mode == "dev" else test(a)


if __name__ == "__main__":
    sys.exit(main())
