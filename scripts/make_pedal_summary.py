#!/usr/bin/env python3
"""Stage 9a summaries of the sustain-pedal experiment (note ends from the sounding length).

  make_pedal_summary.py dev  --src _staging/stage9a/dev               -> results/pedal_choice.json, results/pedal_summary_dev.md
  make_pedal_summary.py test --src _staging/stage9a/test --chosen pd_key_single|pd_...  -> results/pedal_summary_test.md

`--src` holds the eval_score.py / eval_readability.py result files (scope all) of the datasets and tiers; they are copied to
results/pedal_<mode>_{score,readability}_<dataset>_<tier>.json so that every number of a summary can be traced to a committed file.
The choice rule is mechanical (see .rdsh/tasks/stage9a.md section 4). Condition 3 compares the per-piece subbeat / barpos values.
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEV = ["asap_dev", "asap_dev2"]
TEST = ["asap5", "asap_test2"]
OFFSETS = ["key", "pedal", "pedal_outer"]
VOICES = ["single", "sustain3", "sustain6"]
NINE = [f"pd_{o}_{v}" for o in OFFSETS for v in VOICES]
BASE = "pd_key_single"
PREF_OFFSET = {"key": 0, "pedal_outer": 1, "pedal": 2}  # tie preference of the brief: key over pedal_outer over pedal
PREF_VOICES = {"single": 0, "sustain6": 1, "sustain3": 2}  # then single over sustain6 over sustain3
MARGIN_GAIN, MARGIN_LINK, TIE = 0.01, 0.01, 0.005
RCOLS = ["notevalue_acc", "notevalue_acc_long", "voice_link_p", "voice_link_r", "voice_link_f1"]
XML = ["rests", "tie_starts"]


def load(p):
    return json.loads(Path(p).read_text())


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def parse(m):
    _, rest = m.split("_", 1)
    for o in sorted(OFFSETS, key=len, reverse=True):
        if rest.startswith(o + "_"):
            return o, rest[len(o) + 1:]
    raise ValueError(m)


def collect(src, datasets, tier, mode):
    """Per piece: {"ds", "slug", "score": {m: record}, "read": {m: record}}; also the reference xml totals. Copies the sources."""
    pieces, ref = [], {k: 0 for k in ["notes"] + XML}
    for ds in datasets:
        sc = load(Path(src) / f"score_{ds}_{tier}.json")
        rd = load(Path(src) / f"readability_{ds}_{tier}.json")
        for name in (f"score_{ds}_{tier}", f"readability_{ds}_{tier}"):
            shutil.copyfile(Path(src) / f"{name}.json", ROOT / "results" / f"pedal_{mode}_{name}.json")
        rdp = {p["slug"]: p for p in rd["pieces"]}
        for p in sc["pieces"]:
            r = rdp[p["slug"]]
            if r["in_scope"]:
                for k in ref:
                    ref[k] += r["reference_xml"][k]
            pieces.append({"ds": ds, "slug": p["slug"], "in_scope": r["in_scope"], "score": p["methods"], "read": r["methods"]})
    return pieces, ref


def stats(pieces, m):
    """Means of the readability metrics over the pieces, pooled xml counts per 100 notes, check / MuseScore counts."""
    rs = [p["read"][m] for p in pieces if p["in_scope"] and m in p["read"]]
    out = {"n": len(rs)}
    for k in RCOLS + ["voice2_share"]:
        out[k] = mean([r.get(k) for r in rs])
    out["subbeat_acc"] = mean([p["score"][m].get("subbeat_acc") for p in pieces if "error" not in p["score"][m]])
    out["barpos_acc"] = mean([p["score"][m].get("barpos_acc") for p in pieces if "error" not in p["score"][m]])
    tot = {k: sum(r["xml"][k] for r in rs) for k in ["notes"] + XML}
    for k in XML:
        out[f"{k}_per_100"] = 100 * tot[k] / tot["notes"] if tot["notes"] else None
    recs = [p["score"][m] for p in pieces]
    out["outputs"] = len(recs)
    out["checks_ok"] = sum(1 for r in recs if r.get("check_problems") == 0 and "error" not in r)
    out["musescore_ok"] = sum(1 for r in recs if r.get("musescore_loads") is True)
    return out


def piece_values(pieces, m, key):
    return {p["slug"]: p["read"][m][key] for p in pieces if p["in_scope"] and m in p["read"]}


def ok_outputs(outputs, m):
    """Condition 4 over the (tier, pieces) lists: every output has 0 check problems and loads in MuseScore."""
    n = ok = 0
    for pieces in outputs:
        for p in pieces:
            r = p["score"][m]
            n += 1
            ok += int("error" not in r and r.get("check_problems") == 0 and r.get("musescore_loads") is True)
    return ok, n


def choose(gt, outputs):
    """The mechanical rule. Returns (chosen, trace, per-variant condition numbers)."""
    nv = {m: stats(gt, m)["notevalue_acc"] for m in NINE}
    st = {m: stats(gt, m) for m in NINE}
    base = st[BASE]
    cond = {}
    for m in NINE:
        s = st[m]
        sb, bp = piece_values(gt, m, "notevalue_acc"), None
        diff_sub = sum(1 for p in gt if abs(p["score"][m]["subbeat_acc"] - p["score"][BASE]["subbeat_acc"]) > 1e-12)
        diff_bar = sum(1 for p in gt if abs(p["score"][m]["barpos_acc"] - p["score"][BASE]["barpos_acc"]) > 1e-12)
        ok, n = ok_outputs(outputs, m)
        c1 = s["notevalue_acc"] - base["notevalue_acc"]
        c2 = s["voice_link_f1"] - base["voice_link_f1"]
        cond[m] = {
            "1_notevalue_gain_over_0.01": {"value": c1, "pass": c1 > MARGIN_GAIN},
            "2_voice_link_f1_not_more_than_0.01_below": {"value": c2, "pass": c2 >= -MARGIN_LINK},
            "3_subbeat_and_barpos_equal": {"mean_subbeat_diff": s["subbeat_acc"] - base["subbeat_acc"], "mean_barpos_diff": s["barpos_acc"] - base["barpos_acc"],
                                           "pieces_subbeat_different": diff_sub, "pieces_barpos_different": diff_bar,
                                           "pass": abs(s["subbeat_acc"] - base["subbeat_acc"]) < 1e-12 and abs(s["barpos_acc"] - base["barpos_acc"]) < 1e-12},
            "4_checks_and_musescore": {"outputs_ok": ok, "outputs": n, "pass": ok == n},
        }
    remaining, trace = list(NINE), []
    chosen = None
    while remaining:
        top = max(nv[m] for m in remaining)
        group = [m for m in remaining if top - nv[m] <= TIE]
        pick = min(group, key=lambda m: (PREF_OFFSET[parse(m)[0]], PREF_VOICES[parse(m)[1]]))
        if pick == BASE:
            trace.append({"considered": pick, "within_0.005_of_best": group, "result": "kept (nothing replaces pd_key_single)"})
            chosen = BASE
            break
        failed = [k for k, v in cond[pick].items() if not v["pass"]]
        trace.append({"considered": pick, "within_0.005_of_best": group, "failed_conditions": failed, "result": "chosen" if not failed else "rejected"})
        if not failed:
            chosen = pick
            break
        remaining.remove(pick)
    if chosen is None:
        chosen = BASE
    return chosen, trace, cond, st


def table(pieces, methods, label=lambda m: m):
    head = ("| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = []
    for m in methods:
        s = stats(pieces, m)
        rows.append(f"| {label(m)} | " + " | ".join(f3(s[k]) for k in RCOLS) + f" | {f3(s['voice2_share'])} | {s['rests_per_100']:.2f} | {s['tie_starts_per_100']:.2f} | "
                    f"{f3(s['subbeat_acc'])} | {f3(s['barpos_acc'])} | {s['checks_ok']}/{s['outputs']} | {s['musescore_ok']}/{s['outputs']} |\n")
    return head + "".join(rows)


def per_piece(pieces, methods, short=lambda m: m):
    head = "| piece | " + " | ".join(short(m) for m in methods) + " |\n|---|" + "---|" * len(methods) + "\n"
    vals = {m: piece_values(pieces, m, "notevalue_acc") for m in methods}
    rows = [f"| {p['ds']}/{p['slug'][:44]} | " + " | ".join(f3(vals[m].get(p["slug"])) for m in methods) + " |\n" for p in pieces if p["in_scope"]]
    return head + "".join(rows)


def move_counts(pieces, m, tol=0.02):
    a, b = piece_values(pieces, m, "notevalue_acc"), piece_values(pieces, BASE, "notevalue_acc")
    d = [a[s] - b[s] for s in a if a[s] is not None and b.get(s) is not None]
    return sum(1 for x in d if x > tol), sum(1 for x in d if x < -tol), len(d)


def dev(a):
    res = ROOT / "results"
    data, refs = {}, {}
    for tier in ("gt", "transkun"):
        data[tier], refs[tier] = collect(a.src, DEV, tier, "dev")
    gt = data["gt"]
    chosen, trace, cond, st = choose(gt, [data["gt"], data["transkun"]])
    ranked = sorted(NINE, key=lambda m: -st[m]["notevalue_acc"])
    out = {"stage": "9a", "development": DEV, "tier": "gt", "scope": "all", "n_pieces": len(gt), "chosen": chosen,
           "chosen_offsets": parse(chosen)[0], "chosen_voices": parse(chosen)[1],
           "rank_by_mean_notevalue_acc": ranked,
           "mean_notevalue_acc": {m: st[m]["notevalue_acc"] for m in NINE},
           "variants": {m: {"means": st[m], "conditions": cond[m], "improved_worsened_by_more_than_0.02_vs_pd_key_single": dict(zip(("improved", "worsened", "n"), move_counts(gt, m)))} for m in NINE},
           "trace": trace,
           "transkun_means_reading_only": {m: stats(data["transkun"], m) for m in NINE},
           "reference_xml_per_100_notes_gt": {k: 100 * refs["gt"][k] / refs["gt"]["notes"] for k in XML}}
    (res / "pedal_choice.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    md = ["# 9a: sustain pedal, note ends from the sounding length (development sets)\n\n",
          f"Development = {', '.join(DEV)} ({len(gt)} pieces), tier gt, scope all. Variants `pd_<offsets>_<voices>`; `pd_key_single` is the previous default "
          "(`ours_default` apart from the stored `pedal` key). 20 pieces is a small sample; the transkun tier of `asap_dev2` is optimistic "
          "(`detector_leak`: the detector saw those recordings in training), so it is shown for reading only and was not used for the choice.\n\n",
          "## Means over the 20 pieces (tier gt)\n\n", table(gt, NINE),
          f"\nReference score (pooled): rests per 100 notes {out['reference_xml_per_100_notes_gt']['rests']:.2f}, tie starts per 100 notes {out['reference_xml_per_100_notes_gt']['tie_starts']:.2f}.\n\n",
          "## Pieces improved / worsened by more than 0.02 in notevalue_acc against pd_key_single\n\n| variant | improved | worsened | of |\n|---|---|---|---|\n"]
    for m in NINE:
        i, w, n = move_counts(gt, m)
        md.append(f"| {m} | {i} | {w} | {n} |\n")
    md += ["\n## Per piece notevalue_acc (tier gt)\n\n", per_piece(gt, NINE, short=lambda m: m[3:]), "\n## Choice rule\n\n",
           "Rank by mean notevalue_acc; the best replaces pd_key_single only when (1) its mean notevalue_acc exceeds the baseline's by more than 0.01, "
           "(2) its mean voice_link_f1 is not more than 0.01 below the baseline's, (3) its mean subbeat_acc and barpos_acc equal the baseline's, "
           "(4) all its outputs on both sets and both tiers have 0 check problems and load in MuseScore. Within 0.005 of the best: key over pedal_outer over pedal, then single over sustain6 over sustain3.\n\n",
           "| variant | mean notevalue_acc | 1: gain | 2: link F1 diff | 3: subbeat diff / barpos diff (pieces differing) | 4: outputs ok |\n|---|---|---|---|---|---|\n"]
    for m in ranked:
        c = cond[m]
        c3 = c["3_subbeat_and_barpos_equal"]
        md.append(f"| {m} | {f3(st[m]['notevalue_acc'])} | {c['1_notevalue_gain_over_0.01']['value']:+.4f} ({'pass' if c['1_notevalue_gain_over_0.01']['pass'] else 'fail'}) | "
                  f"{c['2_voice_link_f1_not_more_than_0.01_below']['value']:+.4f} ({'pass' if c['2_voice_link_f1_not_more_than_0.01_below']['pass'] else 'fail'}) | "
                  f"{c3['mean_subbeat_diff']:+.4f} / {c3['mean_barpos_diff']:+.4f} ({c3['pieces_subbeat_different']} / {c3['pieces_barpos_different']}) ({'pass' if c3['pass'] else 'fail'}) | "
                  f"{c['4_checks_and_musescore']['outputs_ok']}/{c['4_checks_and_musescore']['outputs']} ({'pass' if c['4_checks_and_musescore']['pass'] else 'fail'}) |\n")
    md.append("\nCondition 3 note: the onsets (tick, pitch) of every variant equal those of pd_key_single; the sub-beat / bar-position values of the "
              "pedal variants differ only because two input notes of one pitch that quantise to the same tick collapse into one score note and "
              "the quantiser keeps the longer one, so a different `src` (a different reference label) survives when the lengths change. "
              "The rule was applied as written.\n")
    md.append("\nTrace of the rule:\n\n")
    for t in trace:
        md.append(f"- {t['considered']} (within 0.005 of the best: {', '.join(t['within_0.005_of_best'])}): {t['result']}"
                  + (f"; failed {', '.join(t['failed_conditions'])}" if t.get("failed_conditions") else "") + "\n")
    md.append(f"\n**Chosen: `{chosen}`**" + (" (nothing replaces the previous default)" if chosen == BASE else "") + "\n\n")
    md += ["## Tier transkun (reading only, not used for the choice)\n\n", table(data["transkun"], NINE), "\n"]
    (res / "pedal_summary_dev.md").write_text("".join(md))
    print("chosen", chosen)
    for t in trace:
        print(t)


def test(a):
    res = ROOT / "results"
    chosen = a.chosen
    methods = [BASE] + ([chosen] if chosen != BASE else []) + [m for m in NINE if m not in (BASE, chosen)] + ["ours_default"]
    md = ["# 9a: sustain pedal, test sets (one run after the choice was committed)\n\n",
          f"Test = {', '.join(TEST)} (14 pieces), scope all, both tiers. Chosen on the development sets: `{chosen}`. These test sets were already used once "
          "for earlier choices (stages 5, 6 and 7c); the rule and the choice were fixed before this run and are not revised. "
          "Rows other than `pd_key_single` and the chosen variant are labelled 参考 (選択には不使用).\n\n"]
    for tier in ("gt", "transkun"):
        pieces, _ = collect(a.src, TEST, tier, "test")
        lab = lambda m: m + ("" if m in (BASE, chosen) else " (参考 (選択には不使用))")
        md.append(f"## Tier {tier}: means over all {len(pieces)} pieces\n\n" + table(pieces, methods, lab))
        for ds in TEST:
            sub = [p for p in pieces if p["ds"] == ds]
            md.append(f"\n### {ds} ({len(sub)} pieces)\n\n" + table(sub, [BASE, chosen] if chosen != BASE else [BASE]))
        cm = [BASE] + ([chosen] if chosen != BASE else [])
        md.append(f"\n### Per piece notevalue_acc, tier {tier}\n\n" + per_piece(pieces, cm))
        if chosen != BASE:
            i, w, n = move_counts(pieces, chosen)
            md.append(f"\n{chosen} against pd_key_single: improved {i}, worsened {w} (by more than 0.02) of {n} pieces.\n")
        md.append("\n### 参考 (選択には不使用): per piece notevalue_acc of all variants\n\n" + per_piece(pieces, methods))
        md.append("\n")
    (res / "pedal_summary_test.md").write_text("".join(md))
    print("wrote results/pedal_summary_test.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["dev", "test"])
    ap.add_argument("--src", required=True)
    ap.add_argument("--chosen", default=BASE)
    a = ap.parse_args()
    (dev if a.mode == "dev" else test)(a)
