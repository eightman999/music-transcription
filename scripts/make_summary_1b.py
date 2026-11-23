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
    path = rd / ("phase1b_summary.md" if ds == "asap5" else f"phase1b_summary_{ds}.md")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
