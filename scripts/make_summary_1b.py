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
    path = rd / ("phase1b_summary.md" if ds == "asap5" else f"phase1b_summary_{ds}.md")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
