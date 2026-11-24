#!/usr/bin/env python3
"""Generate results/phase1b_summary.md (asap5) or results/phase1b_summary_<name>.md (--dataset <name>; Japanese)
from results/score_<name>_{gt,transkun}.json and results/detect_<name>.json. No measured value is written literally in this script."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF_LABEL = "参考: 学習データを含む"
DECISION_EXCLUDED = {"ours_audio_final0", "ours_audio_final0_anchored"}
KEY_ORDER = ["krumhansl", "temperley", "aarden", "bellman"]


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def f3(x):
    return "-" if x is None else f"{x:.3f}"


def mean_table(res):
    n_p = len(res["pieces"])
    lines = ["| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | "
             "check problems | MuseScore loads |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m in res["methods"]:
        s = res["means"][m]
        lbl = m + (f" ({REF_LABEL})" if m in DECISION_EXCLUDED else "")
        chk = f"bar-sum {s['bar_sum_problems_total']}" if m == "musescore" else f"{s['check_problems_total']} / {s['check_problem_pieces']} 曲"
        err = f" (エラー {s['errors']} 曲)" if s["errors"] else ""
        lines.append(
            f"| {lbl}{err} | {f3(s['beat_f1'])} | {f3(s['downbeat_f1'])} | {s['ts_exact']}/{s['n_pieces']} | "
            f"{s['key_exact']}/{s['n_pieces']} | {f3(s['hand_acc'])} ({s['hand_n']}, {f3(s['hand_coverage'])}) | "
            f"{f3(s['subbeat_acc'])} | {f3(s['barpos_acc'])} ({s['pos_n']}) | {chk} | "
            f"{s['musescore_loads_ok']}/{s['musescore_loads_known']} |")
    return "\n".join(lines)


def best(res, candidates, key):
    """(ranked list of (method, value)) over candidates that have the key; final0 reference excluded."""
    rows = [(m, res["means"][m][key]) for m in candidates
            if m in res["means"] and m not in DECISION_EXCLUDED and res["means"][m].get(key) is not None]
    return sorted(rows, key=lambda t: -t[1])


def component_line(res, label, candidates, key, name):
    rows = best(res, candidates, key)
    if not rows:
        return f"- {label} ({name}): 測定なし"
    top = rows[0]
    gap = f"、次点 {rows[1][0]} との差 {top[1] - rows[1][1]:+.3f}" if len(rows) > 1 else ""
    allv = " / ".join(f"{m} {v:.3f}" for m, v in rows)
    return f"- {label} ({name}): 最良は **{top[0]}** ({top[1]:.3f}){gap}。全体: {allv}"


def decide_meter(gt):
    """Adopt `anchored` iff its mean barpos_acc is higher than `global`'s and its mean downbeat_f1 is not lower."""
    g, a = gt["means"]["ours_audio"], gt["means"]["ours_audio_anchored"]
    adopt = a["barpos_acc"] > g["barpos_acc"] and a["downbeat_f1"] >= g["downbeat_f1"]
    return ("anchored" if adopt else "global"), g, a


def decide_key(gt):
    """Most exact matches over the pieces; a tie that includes krumhansl keeps krumhansl; any other tie is
    broken by the fixed order krumhansl, temperley, aarden, bellman."""
    ex = gt["key_profiles"]["exact"]
    top = max(ex.values())
    tied = [p for p in KEY_ORDER if ex[p] == top]
    return ("krumhansl" if "krumhansl" in tied else tied[0]), ex, tied


# ---- stage 5c: beat post-processing variants -------------------------------------------------------------------------
sys.path.insert(0, str(ROOT / "scripts"))
from eval_score import VARIANTS, summarize  # noqa: E402

DEFAULT_VARIANT = "bt_none_anchored"
CHOICE_FILE = "beat_fix_choice.json"
MARGIN, TIE = 0.01, 0.005


def in_scope(piece):
    """Phase 1b's score model supports denominator 4 only; derived from the annotated time signature (ann.json)."""
    return piece["ref_time_signature"][1] == 4


def scope_pieces(res, scope):
    return [p for p in res["pieces"] if scope == "all" or in_scope(p)]


def variant_mean(res, m, scope):
    return summarize(scope_pieces(res, scope), m)


def preference(v):
    """Sort key for ties: no DBN, then none < dedupe < unify, then anchored before global."""
    be, fix, mt_ = VARIANTS[v]
    return (be in ("beat_this_dbn", "hybrid"), [None, "dedupe", "unify"].index(fix), mt_ != "anchored")


def decide_beat_fix(gt, scope="in"):
    """Mechanical choice rule on tier gt. A variant with an error in any (scope) piece cannot be chosen."""
    rows = {}
    for v in VARIANTS:
        sm = variant_mean(gt, v, scope)
        rows[v] = sm
    ok = {v: r for v, r in rows.items() if r["errors"] == 0 and r["barpos_acc"] is not None}
    ranking = sorted(ok, key=lambda v: -ok[v]["barpos_acc"])
    best = ok[ranking[0]]["barpos_acc"]
    tied = sorted([v for v in ok if ok[v]["barpos_acc"] >= best - TIE], key=preference)
    winner = tied[0]
    base = ok[DEFAULT_VARIANT]["barpos_acc"]
    replaces = ok[winner]["barpos_acc"] > base + MARGIN
    return {"scope": scope, "ranking": ranking, "tied": tied, "winner": winner, "replaces": replaces,
            "chosen": winner if replaces else DEFAULT_VARIANT, "winner_barpos": ok[winner]["barpos_acc"],
            "default_barpos": base, "best_barpos": best, "excluded_errors": [v for v in rows if v not in ok]}


def f3n(x):
    return "-" if x is None else f"{x:.3f}"


def beat_fix_section(gt, tk, dataset):
    """Development-set section: ranking, per-piece table, decision. Also writes the choice file (see main)."""
    inn, allp = scope_pieces(gt, "in"), scope_pieces(gt, "all")
    d_in, d_all = decide_beat_fix(gt, "in"), decide_beat_fix(gt, "all")
    out = ["\n## 拍の後処理の採否\n"]
    out.append(f"開発セット {dataset} は {len(allp)} 曲 (小さい標本)。うち拍子の分母が 4 の範囲内の曲は {len(inn)} 曲 "
               "(`ann.json` の拍子から機械的に判定。範囲外: " + ", ".join(p["slug"].split("__")[0] + " " + str(p["ref_time_signature"][0]) + "/" + str(p["ref_time_signature"][1])
                                                                   for p in allp if not in_scope(p)) + ")。"
               "**選択は範囲内の平均で行う**。Schumann Toccata の 2 演奏は同一作品で両方を平均に含むため、標本は全 10 曲で実質 9 作品、範囲内 8 曲で実質 7 作品。\n")
    out.append("全変種は保留 fold のチェックポイント、手 = tracking、調 = temperley。規則 (tier gt): "
               "(1) 範囲内の bar-pos accuracy 平均で順位付け。(2) 首位が `bt_none_anchored` (現在の既定値) を 0.01 より大きく上回る場合だけ置き換える。"
               "(3) 首位から 0.005 以内の同点は DBN なし → none < dedupe < unify → anchored < global の順で優先。"
               "エラーのある変種は選べない。\n")
    out.append("### 順位 (平均: 範囲内 / 全曲)\n")
    out.append("| 変種 | bar-pos (範囲内) | bar-pos (全曲) | downbeat F1 (範囲内/全曲) | beat F1 (範囲内/全曲) | sub-beat (範囲内/全曲) | "
               "bar-pos が改善/悪化/同値 (範囲内, 対 bt_none_anchored) | 改善/悪化/同値 (全曲) | エラー曲数 |\n|---|---|---|---|---|---|---|---|---|")
    def cmp(res, v, scope):
        base = {p["slug"]: p["methods"][DEFAULT_VARIANT] for p in scope_pieces(res, scope)}
        a = b = c = 0
        for p in scope_pieces(res, scope):
            x, y = p["methods"][v], base[p["slug"]]
            if "error" in x or "error" in y:
                continue
            d = x["barpos_acc"] - y["barpos_acc"]
            a += d > 1e-9; b += d < -1e-9; c += abs(d) <= 1e-9
        return f"{a}/{b}/{c}"
    for v in d_in["ranking"] + d_in["excluded_errors"]:
        mi, ma = variant_mean(gt, v, "in"), variant_mean(gt, v, "all")
        out.append(f"| {v} | {f3n(mi['barpos_acc'])} | {f3n(ma['barpos_acc'])} | {f3n(mi['downbeat_f1'])} / {f3n(ma['downbeat_f1'])} | "
                   f"{f3n(mi['beat_f1'])} / {f3n(ma['beat_f1'])} | {f3n(mi['subbeat_acc'])} / {f3n(ma['subbeat_acc'])} | "
                   f"{cmp(gt, v, 'in')} | {cmp(gt, v, 'all')} | {mi['errors']} (範囲内) / {ma['errors']} (全曲) |")
    out.append("\n### 曲ごと (tier gt): bar-pos / downbeat F1 / beat F1 / sub-beat\n")
    vs = list(VARIANTS)
    out.append("| piece (範囲) | " + " | ".join(vs) + " |\n|---|" + "---|" * len(vs))
    for p in gt["pieces"]:
        cells = []
        for v in vs:
            r = p["methods"][v]
            cells.append("ERR" if "error" in r else f"{f3n(r['barpos_acc'])} / {f3n(r['downbeat_f1'])} / {f3n(r['beat_f1'])} / {f3n(r['subbeat_acc'])}")
        out.append(f"| {p['slug'].split('__')[0]} {p['slug'].split('__')[-2][:12]} {p['ref_time_signature'][0]}/{p['ref_time_signature'][1]} "
                   f"({'範囲内' if in_scope(p) else '範囲外'}) | " + " | ".join(cells) + " |")
    out.append(dropped_table(gt))
    out.append("\n### tier transkun の平均 (参考。選択には使わない)\n")
    out.append("| 変種 | bar-pos (範囲内/全曲) | downbeat F1 (範囲内/全曲) | beat F1 (範囲内/全曲) | sub-beat (範囲内/全曲) |\n|---|---|---|---|---|")
    for v in vs:
        mi, ma = variant_mean(tk, v, "in"), variant_mean(tk, v, "all")
        out.append(f"| {v} | {f3n(mi['barpos_acc'])} / {f3n(ma['barpos_acc'])} | {f3n(mi['downbeat_f1'])} / {f3n(ma['downbeat_f1'])} | "
                   f"{f3n(mi['beat_f1'])} / {f3n(ma['beat_f1'])} | {f3n(mi['subbeat_acc'])} / {f3n(ma['subbeat_acc'])} |")
    out.append("\n### 判定\n")
    for d in (d_in, d_all):
        lbl = "範囲内 (判定に使う)" if d["scope"] == "in" else "全 10 曲 (参考)"
        out.append(f"- {lbl}: 首位 {d['ranking'][0]} ({d['best_barpos']:.3f})、0.005 以内の同点 {', '.join(d['tied'])} -> 優先順の先頭 **{d['winner']}** ({d['winner_barpos']:.3f})。"
                   f"`{DEFAULT_VARIANT}` は {d['default_barpos']:.3f}、差 {d['winner_barpos'] - d['default_barpos']:+.3f} "
                   f"(閾値 +{MARGIN})。-> " + (f"**{d['winner']} に置き換える**。" if d["replaces"] else f"**既定値 {DEFAULT_VARIANT} を維持**。")
                   + (f" エラーで選べない変種: {', '.join(d['excluded_errors'])}。" if d["excluded_errors"] else ""))
    if d_in["chosen"] != d_all["chosen"]:
        out.append(f"- **注意: 全 10 曲の順位なら {d_all['chosen']} が選ばれ、範囲内の判定 ({d_in['chosen']}) と異なる。範囲内の判定を採用する。**")
    else:
        out.append("- 全 10 曲の順位でも同じ変種が選ばれる。")
    out.append("")
    out.append(fix_effect_table(gt, tk, d_in["chosen"], "選択された変種"))
    return "\n".join(out), d_in, d_all


def dropped_table(res):
    """hyb_*: plain-tracker downbeats farther than 70 ms from every DBN beat (anchor_beats drops them)."""
    out = ["\n### hybrid: DBN の拍から 70 ms を超えて離れ、anchored で捨てられる plain トラッカーの小節頭 (tier gt, 曲ごと)\n",
           "| piece | 小節頭数 | 捨てられた数 | 割合 |\n|---|---|---|---|"]
    tot = dr = 0
    for p in res["pieces"]:
        r = p["methods"].get("hyb_anchored", {})
        if "downbeats_total" not in r:
            continue
        tot += r["downbeats_total"]; dr += r["downbeats_dropped"]
        out.append(f"| {p['slug'].split('__')[0]} {p['slug'].split('__')[-2][:12]} | {r['downbeats_total']} | {r['downbeats_dropped']} | {r['downbeats_dropped_frac']:.3f} |")
    out.append(f"| **合計** | {tot} | {dr} | {dr / tot:.3f} |" if tot else "| (データなし) | | | |")
    return "\n".join(out) + "\n"


def fix_effect_table(gt, tk, v, label):
    out = [f"\n### {label} ({v}): 拍の後処理の効果 (トラッカー生出力 -> beat_fix 直後, F1 平均)\n",
           "| tier | 範囲 | raw beat F1 | fixed beat F1 | raw downbeat F1 | fixed downbeat F1 |\n|---|---|---|---|---|---|"]
    for tname, res in (("gt", gt), ("transkun", tk)):
        for scope in ("in", "all"):
            recs = [p["methods"][v] for p in scope_pieces(res, scope) if "error" not in p["methods"][v]]
            m = lambda k: f3n(sum(r[k] for r in recs) / len(recs)) if recs else "-"
            out.append(f"| {tname} | {'範囲内' if scope == 'in' else '全曲'} | {m('raw_tracker_beat_f1')} | {m('fixed_beat_f1')} | "
                       f"{m('raw_tracker_downbeat_f1')} | {m('fixed_downbeat_f1')} |")
    return "\n".join(out) + "\n"


def test_section(gt, tk, choice):
    """asap5 section: the variant chosen on the development set, next to the previous default; all variants for reference."""
    v = choice["chosen"]
    out = ["\n## 開発セットで選んだ構成のテスト結果\n",
           f"選択は開発セット ({choice['dataset']}) で固定済み (`results/{CHOICE_FILE}`): **{v}** (前の既定値 `{DEFAULT_VARIANT}`)。"
           "テストセットの結果は選択に使っていない。asap5 は全 5 曲が範囲内 (分母 4)。"
           + ("選択は既定値の維持なので、左右の列は同一である。" if v == DEFAULT_VARIANT else "") + "\n"]
    for tname, res in (("gt", gt), ("transkun", tk)):
        out.append(f"\n### tier {tname}: {v} 対 {DEFAULT_VARIANT} (bar-pos / downbeat F1 / beat F1 / sub-beat)\n")
        out.append(f"| piece | {v} | {DEFAULT_VARIANT} |\n|---|---|---|")
        cell = lambda r: "ERR" if "error" in r else f"{f3n(r['barpos_acc'])} / {f3n(r['downbeat_f1'])} / {f3n(r['beat_f1'])} / {f3n(r['subbeat_acc'])}"
        for p in res["pieces"]:
            out.append(f"| {p['slug'].split('__')[0]} {p['slug'].split('__')[-2][:12]} | {cell(p['methods'][v])} | {cell(p['methods'][DEFAULT_VARIANT])} |")
        mm = lambda m: cell({k: res["means"][m][k] for k in ("barpos_acc", "downbeat_f1", "beat_f1", "subbeat_acc")})
        out.append(f"| **mean** | {mm(v)} | {mm(DEFAULT_VARIANT)} |")
    out.append("\n### 全変種の平均 (参考 (選択には不使用))\n")
    out.append("| 変種 | tier gt: bar-pos / downbeat F1 / beat F1 / sub-beat | tier transkun: 同左 |\n|---|---|---|")
    for m in VARIANTS:
        cells = []
        for res in (gt, tk):
            x = res["means"][m]
            cells.append("ERR" if x["errors"] else f"{f3n(x['barpos_acc'])} / {f3n(x['downbeat_f1'])} / {f3n(x['beat_f1'])} / {f3n(x['subbeat_acc'])}")
        out.append(f"| {m}{' (選択)' if m == v else ''} | {cells[0]} | {cells[1]} |")
    out.append(dropped_table(gt))
    out.append(fix_effect_table(gt, tk, v, "選択された変種"))
    ranked = sorted((m for m in VARIANTS if not gt["means"][m]["errors"]), key=lambda m: -gt["means"][m]["barpos_acc"])
    out.append(f"観察 (選択は変更しない): asap5 tier gt の bar-pos 平均で最良の変種は {ranked[0]} ({gt['means'][ranked[0]]['barpos_acc']:.3f})。\n")
    return "\n".join(out)


def adoption_section(gt, tk, dataset="asap5"):
    sys.path.insert(0, str(ROOT / "scripts"))
    from eval_score import key_profile_table

    meter, _, _ = decide_meter(gt)
    key, ex, tied = decide_key(gt)
    out = ["\n## 採否 (tier gt の平均に機械的な規則を適用)\n"]
    out.append("### 拍子・小節頭 (meter): `global` (曲全体で 1 つの拍子と位相) と `anchored` (トラッカーの小節頭に格子を合わせる)\n")
    out.append("規則: `anchored` の barpos_acc 平均が `global` より高く、かつ downbeat_f1 平均が `global` より低くない場合に採用、それ以外は `global` を維持。\n")
    out.append("| tier | 方式 (method) | beat F1 | downbeat F1 | sub-beat acc | bar-pos acc |\n|---|---|---|---|---|---|")
    for tname, res in (("gt", gt), ("transkun", tk)):
        for lbl, m in (("global", "ours_audio"), ("anchored", "ours_audio_anchored")):
            x = res["means"][m]
            out.append(f"| {tname} | {lbl} ({m}) | {f3(x['beat_f1'])} | {f3(x['downbeat_f1'])} | {f3(x['subbeat_acc'])} | {f3(x['barpos_acc'])} |")
    out.append("")
    meter, g, a = decide_meter(gt)
    out.append(f"判定 (gt): anchored bar-pos {a['barpos_acc']:.3f} vs global {g['barpos_acc']:.3f} ({'高い' if a['barpos_acc'] > g['barpos_acc'] else '高くない'})、"
               f"anchored downbeat F1 {a['downbeat_f1']:.3f} vs global {g['downbeat_f1']:.3f} ({'低くない' if a['downbeat_f1'] >= g['downbeat_f1'] else '低い'}) "
               f"-> **{meter}** を採用。\n")
    d_beat = a["beat_f1"] - g["beat_f1"]
    out.append(f"副作用: beat F1 は gt tier で {d_beat:+.3f} ({'低下' if d_beat < 0 else '上昇または同等'}) (原因は未調査。anchored は小節頭の間の拍を等間隔に置き換える区間があり、拍の位置は注釈とずれうる)。\n")
    out.append("### 調 (key profile)\n")
    out.append(f"規則: {len(gt['pieces'])} 曲での完全一致数が最大のプロファイルを採用。krumhansl を含む同数なら krumhansl を維持 (krumhansl を含まない同数は krumhansl, temperley, aarden, bellman の順で先のもの)。\n")
    out.append(key_profile_table(gt["key_profiles"]) + "\n")
    out.append("一致数: " + " / ".join(f"{p} {ex[p]}" for p in KEY_ORDER) + f"。最大 {max(ex.values())} 件の同数候補: {', '.join(tied)} -> **{key}** を採用。\n")
    if "ours_default" in gt["means"]:
        x = gt["means"]["ours_default"]
        out.append(f"{'`make_score` の既定値は上記の採用結果に設定した。' if dataset == 'asap5' else 'この表は判定の再現であり、`make_score` の既定値は変更していない。'}確認用の行 ours_default (gt tier): beat F1 {f3(x['beat_f1'])}、downbeat F1 {f3(x['downbeat_f1'])}、"
                   f"sub-beat acc {f3(x['subbeat_acc'])}、bar-pos acc {f3(x['barpos_acc'])}、key 一致 {x['key_exact']}/{x['n_pieces']}。\n")
    if dataset == "asap5":
        out.append("**注意: 5 曲では一般化できない。これらの選択は評価に使った 5 曲そのもので行ったもので、別の検証用データは無い。"
                   "曲間のばらつきが大きく、調の一致数 1 件の差は 1 曲の結果にすぎない。**\n")
    else:
        out.append(f"**注意: これは開発セット ({dataset}, {len(gt['pieces'])} 曲) での機械的な判定で、既定値は変更しない。"
                   "曲間のばらつきが大きく、調の一致数 1 件の差は 1 曲の結果にすぎない。**\n")
    return "\n".join(out)


# ---- stage 6c: readability settings (triplet rule, voices, gap) -----------------------------------------------------
RD_CHOICE_FILE = "readability_choice.json"
RD_VOICES = ("single", "sustain3", "sustain6")
RD_GAPS = (3, 6, 12)
RD_BASE = "rd_t0_single_g3"
SUB_TOL, F1_MARGIN, F1_TIE = 0.002, 0.02, 0.01
ACC_MARGIN, VL_TOL, ACC_TIE = 0.01, 0.01, 0.005
TRIP_PREF = {"both": 0, "t0": 1, "none": 2}
VOICE_PREF = {"single": 0, "sustain6": 1, "sustain3": 2}


def rd_name(t, v, g, kind="rd"):
    return f"{kind}_{t}_{v}_g{g}"


def pooled_f1(rm):
    """Pooled triplet-beat F1 from the pooled counts; undefined counts as 0."""
    p, r = rm.get("triplet_pooled_precision"), rm.get("triplet_pooled_recall")
    return 2 * p * r / (p + r) if p and r else 0.0


def outputs_ok(res, m):
    """(ok, n): outputs of method m over all pieces that were written, passed check_musicxml with 0 problems and load in MuseScore."""
    recs = [p["methods"][m] for p in res["pieces"]]
    ok = sum(1 for r in recs if "error" not in r and r.get("check_problems") == 0 and r.get("musescore_loads") is True and not r.get("write_error"))
    return ok, len(recs)


def decide_triplets(score_gt, rd_gt):
    rows = {}
    for m in (RD_BASE, rd_name("both", "single", 3), rd_name("none", "single", 3)):
        sm = variant_mean(score_gt, m, "in")
        rows[m] = {"subbeat_acc": sm["subbeat_acc"], "errors": sm["errors"], "pooled_f1": pooled_f1(rd_gt["means"][m]),
                   "triplet": m.split("_")[1]}
    base = rows[RD_BASE]
    cand = [m for m, r in rows.items() if r["errors"] == 0 and r["subbeat_acc"] is not None
            and r["subbeat_acc"] >= base["subbeat_acc"] - SUB_TOL]
    best = max(rows[m]["pooled_f1"] for m in cand)
    near = sorted([m for m in cand if rows[m]["pooled_f1"] >= best - F1_TIE], key=lambda m: TRIP_PREF[rows[m]["triplet"]])
    winner = near[0]
    replaces = winner != RD_BASE and rows[winner]["pooled_f1"] > base["pooled_f1"] + F1_MARGIN
    chosen = winner if replaces else RD_BASE
    return {"rows": rows, "candidates": cand, "best_f1": best, "within_0.01_of_best": near, "winner": winner,
            "replaces": replaces, "chosen_variant": chosen, "T": rows[chosen]["triplet"]}


def decide_voices(T, score_gt, score_tk, rd_gt, ord_rd_gt):
    """Step 2. Returns the full trace. `ord_rd_gt` = readability results (gt tier) that contain the ord_ twins."""
    combos = [(v, g) for v in RD_VOICES for g in RD_GAPS]
    rows = {}
    for v, g in combos:
        m = rd_name(T, v, g)
        rm = rd_gt["means"][m]
        om = ord_rd_gt["means"][rd_name(T, v, g, "ord")]
        okg, ng = outputs_ok(score_gt, m)
        okt, nt = outputs_ok(score_tk, m)
        rows[(v, g)] = {"variant": m, "notevalue_acc": rm["notevalue_acc"], "voice_link_f1": rm["voice_link_f1"],
                        "ord_notevalue_acc": om["notevalue_acc"], "outputs_ok_gt": [okg, ng], "outputs_ok_transkun": [okt, nt]}
    base = rows[("single", 3)]
    remaining = list(combos)
    trace, chosen = [], ("single", 3)
    while remaining:
        top = max(rows[c]["notevalue_acc"] for c in remaining)
        near = sorted([c for c in remaining if rows[c]["notevalue_acc"] >= top - ACC_TIE], key=lambda c: (VOICE_PREF[c[0]], c[1]))
        c = near[0]
        if c == ("single", 3):
            trace.append({"pick": rows[c]["variant"], "result": "is the current default: kept"})
            break
        r = rows[c]
        conds = {
            "1_acc_gain_gt_0.01": (r["notevalue_acc"] - base["notevalue_acc"], r["notevalue_acc"] - base["notevalue_acc"] > ACC_MARGIN),
            "2_voice_link_f1_drop_le_0.01": (r["voice_link_f1"] - base["voice_link_f1"], r["voice_link_f1"] >= base["voice_link_f1"] - VL_TOL),
            "3_ord_acc_not_below_twin_of_base": (r["ord_notevalue_acc"] - base["ord_notevalue_acc"], r["ord_notevalue_acc"] >= base["ord_notevalue_acc"]),
            "4_all_outputs_checks0_and_musescore_loads": (r["outputs_ok_gt"] + r["outputs_ok_transkun"],
                                                          r["outputs_ok_gt"][0] == r["outputs_ok_gt"][1] and r["outputs_ok_transkun"][0] == r["outputs_ok_transkun"][1]),
        }
        passed = all(v[1] for v in conds.values())
        trace.append({"pick": r["variant"], "conditions": {k: {"value": v[0], "pass": v[1]} for k, v in conds.items()},
                      "result": "replaces the default" if passed else "fails: " + ", ".join(k for k, v in conds.items() if not v[1])})
        if passed:
            chosen = c
            break
        remaining.remove(c)
    return {"rows": {r["variant"]: r for r in rows.values()}, "trace": trace, "chosen_voices": chosen[0], "chosen_gap": chosen[1],
            "chosen_variant": rd_name(T, chosen[0], chosen[1])}


def _short(slug):
    return f"{slug.split('__')[0]} {slug.split('__')[-2][:12]}"


def rd_variant_tables(rd, methods, base, ref_label="reference"):
    """Markdown: means, pooled counts, xml_stats per 100 notes, per-piece notevalue_acc, improve/worsen against `base`."""
    out = ["| 変種 | triplet F1 (mean) | triplet 正解/推定 | triplet 発見/参照 | pooled F1 | notevalue_acc | short | long | acc_long | link P | link R | link F1 | voice2 の割合 | 曲数 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in methods:
        x = rd["means"][m]
        out.append(f"| {m} | {f3(x['triplet_f1'])} | {x['triplet_est_correct']}/{x['triplet_est_n']} | {x['triplet_ref_found']}/{x['triplet_ref_n']} | "
                   f"{f3(pooled_f1(x))} | {f3(x['notevalue_acc'])} | {f3(x['notevalue_short'])} | {f3(x['notevalue_long'])} | {f3(x['notevalue_acc_long'])} | "
                   f"{f3(x['voice_link_p'])} | {f3(x['voice_link_r'])} | {f3(x['voice_link_f1'])} | {f3(x.get('voice2_share'))} | {x['n_pieces']} |")
    scope = [p for p in rd["pieces"] if p["in_scope"]]
    out.append(f"\n対 `{base}` で曲ごとに改善 / 悪化 / 同値 (差 1e-9 以内を同値):\n")
    out.append("| 変種 | notevalue_acc | voice link F1 | triplet F1 (未定義は 0) |\n|---|---|---|---|")
    def tf(r):
        return 2 * r["triplet_precision"] * r["triplet_recall"] / (r["triplet_precision"] + r["triplet_recall"]) if r["triplet_precision"] and r["triplet_recall"] else 0.0
    for m in methods:
        cells = []
        for key in ("notevalue_acc", "voice_link_f1", None):
            a = b = c = 0
            for p in scope:
                x, y = p["methods"][m], p["methods"][base]
                d = (tf(x) - tf(y)) if key is None else (x[key] or 0) - (y[key] or 0)
                a += d > 1e-9; b += d < -1e-9; c += abs(d) <= 1e-9
            cells.append(f"{a}/{b}/{c}")
        out.append(f"| {m} | " + " | ".join(cells) + " |")
    out.append("\n曲ごとの notevalue_acc (括弧内: 参照ラベルのある音数 n):\n")
    out.append("| piece | n | " + " | ".join(methods) + " |\n|---|---|" + "---|" * len(methods))
    for p in scope:
        out.append(f"| {_short(p['slug'])} | {p['methods'][methods[0]]['dur_n']} | " + " | ".join(f3(p['methods'][m]['notevalue_acc']) for m in methods) + " |")
    out.append("\nMusicXML 統計 (100 音あたり、範囲内の曲の合算):\n")
    keys = ["rests", "rests_measure", "tie_starts", "tuplet_starts", "measures", "measures_multi_voice"]
    out.append("| 出典 | " + " | ".join(keys) + " |\n|---|" + "---|" * len(keys))
    for m in ["reference"] + list(methods):
        x = rd["means"][m]["xml_per_100_notes"]
        out.append(f"| {ref_label if m == 'reference' else m} | " + " | ".join(f"{x[k]:.2f}" for k in keys) + " |")
    return "\n".join(out) + "\n"


def readability_choice_section(rd, d1, d2, rd_gt, rd_tk, ord_rd, score_gt, score_tk, dataset):
    n_in = len([p for p in rd_gt["pieces"] if p["in_scope"]])
    out = ["\n## 読みやすさの設定の採否\n",
           f"開発セット {dataset} の tier gt、分母 4 の範囲内 {n_in} 曲で機械的に選ぶ。曲数が少なく (Schumann Toccata の 2 演奏は同一作品)、"
           "Toccata_repeat は参照ラベルが音数の約 27 % にしか付かない (繰り返しの展開差)。小さい標本での判定であり、一般化はできない。"
           "ビートは今の既定構成 (DBN の拍 + plain の小節頭、保留 fold、global meter、tracking、temperley)。\n",
           "### 段階 1: 三連符の規則\n",
           f"規則: 候補 = sub-beat acc 平均 (範囲内) が `{RD_BASE}` より 0.002 を超えて低くない変種。候補の中で pooled 三連符 F1 (未定義は 0) が最大のものが勝つ。"
           "最大から 0.01 以内なら both > t0 > none の順に優先。t0 を置き換えるのは、勝者の pooled F1 が t0 を 0.02 より大きく上回るときだけ。\n",
           "| 変種 | sub-beat acc (範囲内平均) | pooled 三連符 F1 | 候補 | エラー曲数 |\n|---|---|---|---|---|"]
    for m, r in d1["rows"].items():
        out.append(f"| {m} | {f3(r['subbeat_acc'])} | {f3(r['pooled_f1'])} | {'はい' if m in d1['candidates'] else 'いいえ'} | {r['errors']} |")
    out.append(f"\n最大 pooled F1 {d1['best_f1']:.3f}、0.01 以内: {', '.join(d1['within_0.01_of_best'])} -> 優先順の先頭 {d1['winner']}。"
               f"`{RD_BASE}` は {d1['rows'][RD_BASE]['pooled_f1']:.3f}、差 {d1['rows'][d1['winner']]['pooled_f1'] - d1['rows'][RD_BASE]['pooled_f1']:+.3f} (閾値 +{F1_MARGIN})。"
               f" -> **三連符の規則 T = {d1['T']}** ({d1['chosen_variant']})。\n")
    out.append(rd_variant_tables(rd_gt, list(d1["rows"]), RD_BASE))
    out.append(f"\n### 段階 2: 声部と隙間 (T = {d1['T']})\n")
    out.append("規則: 9 変種を notevalue_acc 平均で順位付け (最大から 0.005 以内は single > sustain6 > sustain3、次に小さい gap を優先)。"
               "首位が現在の既定 (single, 3) でなければ、次の 4 条件を全て満たすときだけ置き換える: "
               "(1) notevalue_acc が (single, 3) を 0.01 より大きく上回る。(2) voice link F1 が (single, 3) より 0.01 を超えて低くない。"
               "(3) 正解拍 (`ord_` 双子) の notevalue_acc が (single, 3) の `ord_` 双子を下回らない。"
               "(4) asap_dev の両 tier の全出力が check 問題 0 かつ MuseScore で読める。満たさなければ次点へ。\n")
    out.append("| 変種 | notevalue_acc | voice link F1 | ord_ notevalue_acc | 出力 OK gt | 出力 OK transkun |\n|---|---|---|---|---|---|")
    for m, r in sorted(d2["rows"].items(), key=lambda t: -t[1]["notevalue_acc"]):
        out.append(f"| {m} | {f3(r['notevalue_acc'])} | {f3(r['voice_link_f1'])} | {f3(r['ord_notevalue_acc'])} | "
                   f"{r['outputs_ok_gt'][0]}/{r['outputs_ok_gt'][1]} | {r['outputs_ok_transkun'][0]}/{r['outputs_ok_transkun'][1]} |")
    out.append("\n判定の経過:\n")
    for t in d2["trace"]:
        out.append(f"- {t['pick']}: {t['result']}" + (" (" + "; ".join(f"{k} = {v['value']}" + (" OK" if v['pass'] else " NG") for k, v in t.get("conditions", {}).items()) + ")" if t.get("conditions") else ""))
    out.append(f"\n-> **選択: {d2['chosen_variant']}** (voices = {d2['chosen_voices']}, max_gap = {d2['chosen_gap']}, triplets = {d1['T']})。\n")
    meths = list(d2["rows"])
    out.append(rd_variant_tables(rd_gt, meths, rd_name(d1["T"], "single", 3)))
    out.append("\n#### 正解拍 (`ord_`、読むだけ)\n")
    out.append(rd_variant_tables(ord_rd, [rd_name(d1["T"], v, g, "ord") for v in RD_VOICES for g in RD_GAPS], rd_name(d1["T"], "single", 3, "ord")))
    out.append("\n#### tier transkun (参考。選択には使わない)\n")
    out.append(rd_variant_tables(rd_tk, meths, rd_name(d1["T"], "single", 3)))
    return "\n".join(out)


def rd_test_section(rd_gt, rd_tk, score_gt, score_tk, choice):
    """asap5: the chosen setting next to the previous default; the other variants labelled as reference."""
    v = choice["chosen"]["variant"]
    base = RD_BASE
    out = ["\n## 読みやすさ: 開発セットで選んだ設定のテスト結果\n",
           f"選択は開発セット ({choice['dataset']}) で固定済み (`results/{RD_CHOICE_FILE}`): **{v}** (前の既定値 `{base}`)。"
           "テストセット asap5 の結果は選択に使っていない。5 曲 (小さい標本)。"
           + ("選択は既定値の維持なので、左右は同一である。" if v == base else "") + "\n"]
    keys = ["beat_f1", "downbeat_f1", "subbeat_acc", "barpos_acc", "hand_acc"]
    rk = ["triplet_f1", "notevalue_acc", "notevalue_acc_long", "voice_link_f1"]
    for tname, sc, rd in (("gt", score_gt, rd_gt), ("transkun", score_tk, rd_tk)):
        out.append(f"\n### tier {tname}: {v} 対 {base}\n")
        out.append("| piece | 指標 | " + v + " | " + base + " |\n|---|---|---|---|")
        for p, rp in zip(sc["pieces"], rd["pieces"]):
            for k in keys:
                out.append(f"| {_short(p['slug'])} | {k} | {f3(p['methods'][v].get(k))} | {f3(p['methods'][base].get(k))} |")
            if rp["in_scope"]:
                for k in rk:
                    out.append(f"| {_short(p['slug'])} | {k} | {f3(rp['methods'][v][k])} | {f3(rp['methods'][base][k])} |")
        for k in keys:
            out.append(f"| **mean** | {k} | {f3(sc['means'][v].get(k))} | {f3(sc['means'][base].get(k))} |")
        for k in rk:
            out.append(f"| **mean** | {k} | {f3(rd['means'][v][k])} | {f3(rd['means'][base][k])} |")
        x, y = rd["means"][v], rd["means"][base]
        out.append(f"| **pooled** | triplet 正解/推定, 発見/参照 | {x['triplet_est_correct']}/{x['triplet_est_n']}, {x['triplet_ref_found']}/{x['triplet_ref_n']} | "
                   f"{y['triplet_est_correct']}/{y['triplet_est_n']}, {y['triplet_ref_found']}/{y['triplet_ref_n']} |")
    out.append("\n### 他の変種の平均 (参考 (選択には不使用))\n")
    for tname, sc, rd in (("gt", score_gt, rd_gt), ("transkun", score_tk, rd_tk)):
        meths = [m for m in rd["methods"] if m.startswith("rd_")]
        out.append(f"\n#### tier {tname}\n")
        out.append("| 変種 | beat F1 | downbeat F1 | sub-beat | bar-pos | hand | triplet F1 | pooled F1 | notevalue_acc | acc_long | link F1 | voice2 の割合 |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        for m in meths:
            a, r = sc["means"][m], rd["means"][m]
            out.append(f"| {m}{' (選択)' if m == v else ''} | " + " | ".join(f3(a.get(k)) for k in keys) + f" | {f3(r['triplet_f1'])} | {f3(pooled_f1(r))} | "
                       f"{f3(r['notevalue_acc'])} | {f3(r['notevalue_acc_long'])} | {f3(r['voice_link_f1'])} | {f3(r.get('voice2_share'))} |")
    out.append("\n### MusicXML 統計 (100 音あたり)\n")
    out.append(rd_variant_tables(rd_gt, [v, base], base).split("MusicXML 統計 (100 音あたり、範囲内の曲の合算):")[1])
    out.append("\n### 出力の check / MuseScore 読み込み\n")
    out.append(check_counts_table({"asap5 gt": score_gt, "asap5 transkun": score_tk}))
    return "\n".join(out)


def check_counts_table(named):
    out = ["| データ・tier | 手法 | 出力数 | check 問題 0 かつ MuseScore で読める |", "|---|---|---|---|"]
    for name, res in named.items():
        for m in res["methods"]:
            if m == "musescore":
                continue
            ok, n = outputs_ok(res, m)
            out.append(f"| {name} | {m} | {n} | {ok} |")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--dataset", default="asap5", help="dataset name (base name of the dataset dir)")
    args = ap.parse_args(argv)
    rd = ROOT / args.results_dir
    ds = args.dataset
    gt = load(rd / f"score_{ds}_gt.json")
    tk = load(rd / f"score_{ds}_transkun.json")
    det = load(rd / f"detect_{ds}.json")
    n_pieces = len(gt["pieces"])

    out = [f"# Phase 1b 評価まとめ ({'ASAP 5 曲' if ds == 'asap5' else f'{ds}, {n_pieces} 曲'})\n"]
    out.append(f"このファイルは `scripts/make_summary_1b.py` が `results/score_{ds}_gt.json`、`results/score_{ds}_transkun.json`、"
               f"`results/detect_{ds}.json` から生成した。各表は曲ごとのマクロ平均。\n")
    for title, res in (("tier gt (正解演奏ノート入力、後処理のみ)", gt), ("tier transkun (採用検出器の出力を入力)", tk)):
        out.append(f"\n## 平均表: {title}\n\n" + mean_table(res) + "\n")

    out.append(adoption_section(gt, tk, ds))
    out.append(f"\n## transkun の検出スコア ({ds})\n")
    out.append("| Piece | GT notes | est notes | onset P/R/F | onset+offset P/R/F |\n|---|---|---|---|---|")
    keys = ("onset_only", "onset_offset")
    for r in det:
        cells = []
        for k in keys:
            m = r.get(k)
            cells.append("-" if not m else "/".join(f3(m.get(x)) for x in ("precision", "recall", "f1")))
        out.append(f"| {r['clip']} | {r.get('num_gt_notes')} | {r.get('num_est_notes')} | {cells[0]} | {cells[1]} |")
    ok = [r for r in det if r.get("onset_only") and r.get("onset_offset")]
    if ok:
        def mm(k):
            return "/".join(f3(sum(r[k][x] for r in ok) / len(ok)) for x in ("precision", "recall", "f1"))
        out.append(f"| **mean** | - | - | {mm('onset_only')} | {mm('onset_offset')} |")
    out.append("")

    incomplete = [f"{t}/{m}" for t, r in (("gt", gt), ("transkun", tk)) for m, x in r["means"].items() if x["errors"]]
    if incomplete:
        out.append("\n**警告: 実行エラーのある手法 (" + ", ".join(incomplete) + ") は一部の曲だけの平均であり、"
                   "他の手法と曲集合が異なるため比較に使えない。**\n")
    out.append("\n## 構成要素ごとの最良 (実測平均、参考行 ours_audio_final0 は判断から除外)\n")
    for tname, res in (("gt", gt), ("transkun", tk)):
        out.append(f"\n### tier {tname}\n")
        out.append(component_line(res, "拍", ["ours_audio", "ours_audio_anchored", "ours_midi", "fixed", "musescore"], "beat_f1", "beat F1"))
        out.append(component_line(res, "拍", ["ours_audio", "ours_audio_anchored", "ours_midi", "fixed", "musescore"], "downbeat_f1", "downbeat F1"))
        out.append(component_line(res, "手の分離", ["oracle", "oracle_fixedhands", "musescore"], "hand_acc", "hand accuracy"))
        out.append(component_line(res, "量子化 (正しい拍が与えられたとき)", ["oracle"], "subbeat_acc", "oracle の sub-beat accuracy"))
        out.append(component_line(res, "エンドツーエンド", ["ours_audio", "ours_audio_anchored", "ours_midi", "fixed", "musescore"], "barpos_acc", "bar-position accuracy"))
    if "ours_audio_final0" in gt["means"]:
        out.append(f"\n参考 (判断に使わない): ours_audio_final0 ({REF_LABEL}) の gt tier beat F1 = {f3(gt['means']['ours_audio_final0']['beat_f1'])}、"
                   f"downbeat F1 = {f3(gt['means']['ours_audio_final0']['downbeat_f1'])}。")

    out.append("\n## 整合性チェックの失敗\n")
    fails = []
    for tname, res in (("gt", gt), ("transkun", tk)):
        for p in res["pieces"]:
            for m, r in p["methods"].items():
                slug = p["slug"].split("__")[0]
                if r.get("error"):
                    fails.append(f"- [{tname}] {slug} / {m}: 実行エラー: {r['error'][:300]}")
                elif r.get("write_error"):
                    fails.append(f"- [{tname}] {slug} / {m}: MusicXML 書き出しエラー: {r['write_error'][:300]}")
                elif r.get("check_problems"):
                    fails.append(f"- [{tname}] {slug} / {m}: check_musicxml {r['check_problems']} 件: " + " | ".join(r.get("check_messages", [])))
                if r.get("musescore_loads") is False:
                    fails.append(f"- [{tname}] {slug} / {m}: MuseScore が out.musicxml を読み込めない")
                if m == "musescore" and r.get("bar_sum_problems"):
                    fails.append(f"- [{tname}] {slug} / musescore: 小節内の声部長の不一致 {r['bar_sum_problems']} 小節")
    out.extend(fails or ["なし"])

    out.append("\n## 注意\n")
    out.append(f"- {n_pieces} 曲のみの評価であり、曲間のばらつきが大きい。平均の差は統計的に頑健とは言えない。\n"
               "- ラベル (手・原譜上の位置) は原譜 MIDI を拍注釈で写して対応付けた派生ラベルで、被覆率は 100% ではない。"
               "ラベルの無い音は手・位置の指標から除外している。\n"
               "- beat_this は交差検証の保留側チェックポイント (その曲を学習に使っていないもの) で測った。"
               "分割表に無い曲は final0 を使った。ours_audio_final0 は学習データを含む参考値。\n"
               "- 声部分離は未実装で、1 譜表 1 声部として扱っている。\n"
               "- 拍の単位は 4 分音符固定である。\n")
    if ds != "asap5" and DEFAULT_VARIANT in gt["means"]:  # a development set: choose (and write the choice down)
        sec, d_in, d_all = beat_fix_section(gt, tk, ds)
        out.append(sec)
        json.dump({"dataset": ds, "rule": "see results/phase1b_summary_%s.md, section 拍の後処理の採否" % ds, "in_scope_decision": d_in,
                   "all_pieces_decision": d_all, "chosen": d_in["chosen"]}, open(rd / CHOICE_FILE, "w"), indent=1)
    elif ds == "asap5" and (rd / CHOICE_FILE).exists() and DEFAULT_VARIANT in gt["means"]:
        out.append(test_section(gt, tk, load(rd / CHOICE_FILE)))
    rdp = lambda t: rd / f"readability_{ds}_{t}.json"
    if ds != "asap5" and RD_BASE in gt["means"] and rdp("gt").exists() and rdp("transkun").exists():
        rd_gt, rd_tk = load(rdp("gt")), load(rdp("transkun"))
        if RD_BASE in rd_gt["methods"] and rd_name("both", "single", 3) in rd_gt["methods"]:
            d1 = decide_triplets(gt, rd_gt)
            T = d1["T"]
            if all(rd_name(T, v, g) in rd_gt["methods"] and rd_name(T, v, g, "ord") in rd_gt["methods"] for v in RD_VOICES for g in RD_GAPS):
                d2 = decide_voices(T, gt, tk, rd_gt, rd_gt)
                out.append(readability_choice_section(rd_gt, d1, d2, rd_gt, rd_tk, rd_gt, gt, tk, ds))
                json.dump({"dataset": ds, "tier": "gt", "step1": d1, "step2": {**d2, "rows": d2["rows"]},
                           "chosen": {"triplets": T, "voices": d2["chosen_voices"], "max_gap": d2["chosen_gap"], "variant": d2["chosen_variant"]},
                           "previous_default": RD_BASE}, open(rd / RD_CHOICE_FILE, "w"), indent=1, ensure_ascii=False)
            else:
                out.append("\n## 読みやすさの設定の採否\n\n段階 1 のみ実行済み。\n")
                json.dump({"dataset": ds, "step1": d1}, open(rd / "readability_choice_step1.json", "w"), indent=1, ensure_ascii=False)
    if ds == "asap5" and (rd / RD_CHOICE_FILE).exists() and RD_BASE in gt["means"]:
        out.append(rd_test_section(load(rdp("gt")), load(rdp("transkun")), gt, tk, load(rd / RD_CHOICE_FILE)))
    path = rd / ("phase1b_summary.md" if ds == "asap5" else f"phase1b_summary_{ds}.md")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
