# Phase 1b 評価まとめ (ASAP 5 曲)

このファイルは `scripts/make_summary_1b.py` が `results/score_asap5_gt.json`、`results/score_asap5_transkun.json`、`results/detect_asap5.json` から生成した。各表は曲ごとのマクロ平均。


## 平均表: tier gt (正解演奏ノート入力、後処理のみ)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11170, 0.999) | 0.218 | 0.053 (10191) | 0 / 0 曲 | 5/5 |
| musescore | 0.495 | 0.136 | 3/5 | 5/5 | 0.735 (11179, 1.000) | 0.353 | 0.068 (10191) | bar-sum 0 | 5/5 |
| ours_midi | 0.306 | 0.130 | 1/5 | 4/5 | 0.859 (11150, 0.998) | 0.301 | 0.080 (10191) | 0 / 0 曲 | 5/5 |
| ours_audio | 0.736 | 0.405 | 2/5 | 4/5 | 0.859 (11097, 0.992) | 0.579 | 0.269 (10191) | 0 / 0 曲 | 5/5 |
| ours_audio_anchored | 0.674 | 0.638 | 2/5 | 4/5 | 0.859 (11127, 0.995) | 0.567 | 0.377 (10191) | 0 / 0 曲 | 5/5 |
| ours_audio_final0 (参考: 学習データを含む) | 0.845 | 0.439 | 4/5 | 4/5 | 0.860 (11129, 0.996) | 0.699 | 0.338 (10191) | 0 / 0 曲 | 5/5 |
| ours_audio_final0_anchored (参考: 学習データを含む) | 0.750 | 0.753 | 4/5 | 4/5 | 0.859 (11158, 0.998) | 0.667 | 0.571 (10191) | 0 / 0 曲 | 5/5 |
| ours_default | 0.674 | 0.638 | 2/5 | 5/5 | 0.859 (11127, 0.995) | 0.567 | 0.377 (10191) | 0 / 0 曲 | 5/5 |
| oracle | 1.000 | 0.999 | 5/5 | 5/5 | 0.859 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 / 0 曲 | 5/5 |
| oracle_fixedhands | 1.000 | 0.999 | 5/5 | 5/5 | 0.787 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 / 0 曲 | 5/5 |


## 平均表: tier transkun (採用検出器の出力を入力)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11022, 1.000) | 0.217 | 0.053 (10062) | 0 / 0 曲 | 5/5 |
| musescore | 0.484 | 0.205 | 3/5 | 5/5 | 0.746 (11027, 1.000) | 0.358 | 0.126 (10062) | bar-sum 0 | 5/5 |
| ours_midi | 0.312 | 0.115 | 0/5 | 4/5 | 0.860 (11009, 0.998) | 0.304 | 0.071 (10062) | 0 / 0 曲 | 5/5 |
| ours_audio | 0.736 | 0.405 | 2/5 | 4/5 | 0.859 (10952, 0.993) | 0.578 | 0.269 (10062) | 0 / 0 曲 | 5/5 |
| ours_audio_anchored | 0.674 | 0.638 | 2/5 | 4/5 | 0.859 (10981, 0.996) | 0.568 | 0.378 (10062) | 0 / 0 曲 | 5/5 |
| ours_audio_final0 (参考: 学習データを含む) | 0.845 | 0.439 | 4/5 | 4/5 | 0.860 (10983, 0.996) | 0.700 | 0.338 (10062) | 0 / 0 曲 | 5/5 |
| ours_audio_final0_anchored (参考: 学習データを含む) | 0.750 | 0.753 | 4/5 | 4/5 | 0.860 (11010, 0.998) | 0.669 | 0.573 (10062) | 0 / 0 曲 | 5/5 |
| ours_default | 0.674 | 0.638 | 2/5 | 5/5 | 0.859 (10981, 0.996) | 0.568 | 0.378 (10062) | 0 / 0 曲 | 5/5 |
| oracle | 1.000 | 0.999 | 5/5 | 5/5 | 0.860 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 / 0 曲 | 5/5 |
| oracle_fixedhands | 1.000 | 0.999 | 5/5 | 5/5 | 0.786 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 / 0 曲 | 5/5 |


## 採否 (tier gt の平均に機械的な規則を適用)

### 拍子・小節頭 (meter): `global` (曲全体で 1 つの拍子と位相) と `anchored` (トラッカーの小節頭に格子を合わせる)

規則: `anchored` の barpos_acc 平均が `global` より高く、かつ downbeat_f1 平均が `global` より低くない場合に採用、それ以外は `global` を維持。

| tier | 方式 (method) | beat F1 | downbeat F1 | sub-beat acc | bar-pos acc |
|---|---|---|---|---|---|
| gt | global (ours_audio) | 0.736 | 0.405 | 0.579 | 0.269 |
| gt | anchored (ours_audio_anchored) | 0.674 | 0.638 | 0.567 | 0.377 |
| transkun | global (ours_audio) | 0.736 | 0.405 | 0.578 | 0.269 |
| transkun | anchored (ours_audio_anchored) | 0.674 | 0.638 | 0.568 | 0.378 |

判定 (gt): anchored bar-pos 0.377 vs global 0.269 (高い)、anchored downbeat F1 0.638 vs global 0.405 (低くない) -> **anchored** を採用。

副作用: beat F1 は gt tier で -0.062 (低下) (原因は未調査。anchored は小節頭の間の拍を等間隔に置き換える区間があり、拍の位置は注釈とずれうる)。

### 調 (key profile)

規則: 5 曲での完全一致数が最大のプロファイルを採用。krumhansl を含む同数なら krumhansl を維持 (krumhansl を含まない同数は krumhansl, temperley, aarden, bellman の順で先のもの)。

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Liszt__Transcendental_Etudes__10__CaoJ03M | -4 | -4 ✓ | -4 ✓ | -5 ✗ | -4 ✓ |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | +3 | +3 ✓ | +3 ✓ | +3 ✓ | +3 ✓ |
| **exact matches** | | **4/5** | **5/5** | **4/5** | **5/5** |

一致数: krumhansl 4 / temperley 5 / aarden 4 / bellman 5。最大 5 件の同数候補: temperley, bellman -> **temperley** を採用。

`make_score` の既定値は上記の採用結果に設定した。確認用の行 ours_default (gt tier): beat F1 0.674、downbeat F1 0.638、sub-beat acc 0.567、bar-pos acc 0.377、key 一致 5/5。

**注意: 5 曲では一般化できない。これらの選択は評価に使った 5 曲そのもので行ったもので、別の検証用データは無い。曲間のばらつきが大きく、調の一致数 1 件の差は 1 曲の結果にすぎない。**


## transkun の検出スコア (asap5)

| Piece | GT notes | est notes | onset P/R/F | onset+offset P/R/F |
|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2609 | 2579 | 1.000/0.988/0.994 | 0.889/0.879/0.884 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 2111 | 2085 | 0.999/0.987/0.993 | 0.881/0.870/0.875 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 2363 | 2334 | 0.998/0.986/0.992 | 0.749/0.740/0.744 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 4095 | 3953 | 0.998/0.964/0.981 | 0.819/0.791/0.805 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 1248 | 1211 | 1.000/0.970/0.985 | 0.649/0.630/0.639 |
| **mean** | - | - | 0.999/0.979/0.989 | 0.797/0.782/0.790 |


## 構成要素ごとの最良 (実測平均、参考行 ours_audio_final0 は判断から除外)


### tier gt

- 拍 (beat F1): 最良は **ours_audio** (0.736)、次点 ours_audio_anchored との差 +0.062。全体: ours_audio 0.736 / ours_audio_anchored 0.674 / musescore 0.495 / ours_midi 0.306 / fixed 0.242
- 拍 (downbeat F1): 最良は **ours_audio_anchored** (0.638)、次点 ours_audio との差 +0.233。全体: ours_audio_anchored 0.638 / ours_audio 0.405 / musescore 0.136 / ours_midi 0.130 / fixed 0.088
- 手の分離 (hand accuracy): 最良は **oracle** (0.859)、次点 oracle_fixedhands との差 +0.072。全体: oracle 0.859 / oracle_fixedhands 0.787 / musescore 0.735
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.891)。全体: oracle 0.891
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio_anchored** (0.377)、次点 ours_audio との差 +0.109。全体: ours_audio_anchored 0.377 / ours_audio 0.269 / ours_midi 0.080 / musescore 0.068 / fixed 0.053

### tier transkun

- 拍 (beat F1): 最良は **ours_audio** (0.736)、次点 ours_audio_anchored との差 +0.062。全体: ours_audio 0.736 / ours_audio_anchored 0.674 / musescore 0.484 / ours_midi 0.312 / fixed 0.242
- 拍 (downbeat F1): 最良は **ours_audio_anchored** (0.638)、次点 ours_audio との差 +0.233。全体: ours_audio_anchored 0.638 / ours_audio 0.405 / musescore 0.205 / ours_midi 0.115 / fixed 0.088
- 手の分離 (hand accuracy): 最良は **oracle** (0.860)、次点 oracle_fixedhands との差 +0.073。全体: oracle 0.860 / oracle_fixedhands 0.786 / musescore 0.746
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.890)。全体: oracle 0.890
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio_anchored** (0.378)、次点 ours_audio との差 +0.109。全体: ours_audio_anchored 0.378 / ours_audio 0.269 / musescore 0.126 / ours_midi 0.071 / fixed 0.053

参考 (判断に使わない): ours_audio_final0 (参考: 学習データを含む) の gt tier beat F1 = 0.845、downbeat F1 = 0.439。

## 整合性チェックの失敗

なし

## 注意

- 5 曲のみの評価であり、曲間のばらつきが大きい。平均の差は統計的に頑健とは言えない。
- ラベル (手・原譜上の位置) は原譜 MIDI を拍注釈で写して対応付けた派生ラベルで、被覆率は 100% ではない。ラベルの無い音は手・位置の指標から除外している。
- beat_this は交差検証の保留側チェックポイント (その曲を学習に使っていないもの) で測った。分割表に無い曲は final0 を使った。ours_audio_final0 は学習データを含む参考値。
- 声部分離は未実装で、1 譜表 1 声部として扱っている。
- 拍の単位は 4 分音符固定である。

