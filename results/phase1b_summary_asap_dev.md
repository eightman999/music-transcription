# Phase 1b 評価まとめ (asap_dev, 10 曲)

このファイルは `scripts/make_summary_1b.py` が `results/score_asap_dev_gt.json`、`results/score_asap_dev_transkun.json`、`results/detect_asap_dev.json` から生成した。各表は曲ごとのマクロ平均。


## 平均表: tier gt (正解演奏ノート入力、後処理のみ)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.274 | 0.081 | 1/10 | 2/10 | 0.829 (38964, 0.998) | 0.231 | 0.057 (37766) | 0 / 0 曲 | 10/10 |
| musescore | 0.475 | 0.208 | 5/10 | 7/10 | 0.792 (39072, 1.000) | 0.339 | 0.126 (37766) | bar-sum 0 | 10/10 |
| ours_midi | 0.335 | 0.107 | 3/10 | 8/10 | 0.884 (38882, 0.996) | 0.295 | 0.086 (37766) | 0 / 0 曲 | 10/10 |
| ours_audio | 0.779 | 0.418 | 6/10 | 8/10 | 0.885 (38675, 0.990) | 0.674 | 0.329 (37766) | 0 / 0 曲 | 10/10 |
| ours_audio_anchored | 0.668 | 0.614 | 6/10 | 8/10 | 0.884 (38852, 0.995) | 0.584 | 0.431 (37766) | 0 / 0 曲 | 10/10 |
| ours_audio_final0 (参考: 学習データを含む) | 0.894 | 0.481 | 7/10 | 8/10 | 0.884 (38862, 0.995) | 0.828 | 0.425 (37766) | 0 / 0 曲 | 10/10 |
| ours_audio_final0_anchored (参考: 学習データを含む) | 0.806 | 0.798 | 7/10 | 8/10 | 0.884 (38940, 0.997) | 0.769 | 0.700 (37766) | 0 / 0 曲 | 10/10 |
| ours_default | 0.668 | 0.614 | 6/10 | 10/10 | 0.884 (38852, 0.995) | 0.584 | 0.431 (37766) | 0 / 0 曲 | 10/10 |
| oracle | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38928, 0.997) | 0.936 | 0.936 (37766) | 0 / 0 曲 | 10/10 |
| oracle_fixedhands | 1.000 | 1.000 | 8/10 | 10/10 | 0.829 (38928, 0.997) | 0.936 | 0.936 (37766) | 0 / 0 曲 | 10/10 |


## 平均表: tier transkun (採用検出器の出力を入力)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.274 | 0.081 | 1/10 | 2/10 | 0.829 (37915, 0.998) | 0.230 | 0.056 (36743) | 0 / 0 曲 | 10/10 |
| musescore | 0.516 | 0.187 | 2/10 | 7/10 | 0.803 (38004, 1.000) | 0.422 | 0.129 (36743) | bar-sum 0 | 10/10 |
| ours_midi | 0.325 | 0.108 | 2/10 | 8/10 | 0.885 (37840, 0.997) | 0.284 | 0.080 (36743) | 0 / 0 曲 | 10/10 |
| ours_audio | 0.779 | 0.418 | 6/10 | 8/10 | 0.886 (37635, 0.991) | 0.676 | 0.329 (36743) | 0 / 0 曲 | 10/10 |
| ours_audio_anchored | 0.668 | 0.614 | 6/10 | 8/10 | 0.885 (37805, 0.995) | 0.586 | 0.432 (36743) | 0 / 0 曲 | 10/10 |
| ours_audio_final0 (参考: 学習データを含む) | 0.894 | 0.481 | 7/10 | 8/10 | 0.885 (37816, 0.996) | 0.829 | 0.425 (36743) | 0 / 0 曲 | 10/10 |
| ours_audio_final0_anchored (参考: 学習データを含む) | 0.806 | 0.798 | 7/10 | 8/10 | 0.885 (37885, 0.998) | 0.772 | 0.702 (36743) | 0 / 0 曲 | 10/10 |
| ours_default | 0.668 | 0.614 | 6/10 | 10/10 | 0.885 (37805, 0.995) | 0.586 | 0.432 (36743) | 0 / 0 曲 | 10/10 |
| oracle | 1.000 | 1.000 | 8/10 | 10/10 | 0.885 (37872, 0.997) | 0.938 | 0.938 (36743) | 0 / 0 曲 | 10/10 |
| oracle_fixedhands | 1.000 | 1.000 | 8/10 | 10/10 | 0.829 (37872, 0.997) | 0.938 | 0.938 (36743) | 0 / 0 曲 | 10/10 |


## 採否 (tier gt の平均に機械的な規則を適用)

### 拍子・小節頭 (meter): `global` (曲全体で 1 つの拍子と位相) と `anchored` (トラッカーの小節頭に格子を合わせる)

規則: `anchored` の barpos_acc 平均が `global` より高く、かつ downbeat_f1 平均が `global` より低くない場合に採用、それ以外は `global` を維持。

| tier | 方式 (method) | beat F1 | downbeat F1 | sub-beat acc | bar-pos acc |
|---|---|---|---|---|---|
| gt | global (ours_audio) | 0.779 | 0.418 | 0.674 | 0.329 |
| gt | anchored (ours_audio_anchored) | 0.668 | 0.614 | 0.584 | 0.431 |
| transkun | global (ours_audio) | 0.779 | 0.418 | 0.676 | 0.329 |
| transkun | anchored (ours_audio_anchored) | 0.668 | 0.614 | 0.586 | 0.432 |

判定 (gt): anchored bar-pos 0.431 vs global 0.329 (高い)、anchored downbeat F1 0.614 vs global 0.418 (低くない) -> **anchored** を採用。

副作用: beat F1 は gt tier で -0.111 (低下) (原因は未調査。anchored は小節頭の間の拍を等間隔に置き換える区間があり、拍の位置は注釈とずれうる)。

### 調 (key profile)

規則: 10 曲での完全一致数が最大のプロファイルを採用。krumhansl を含む同数なら krumhansl を維持 (krumhansl を含まない同数は krumhansl, temperley, aarden, bellman の順で先のもの)。

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | -3 | -3 ✓ | -3 ✓ | -4 ✗ | -4 ✗ |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Chopin__Polonaises__53__Chon08M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Liszt__Concert_Etude_S145__1__Kleisen06M | -5 | -5 ✓ | -5 ✓ | -5 ✓ | -5 ✓ |
| Liszt__Transcendental_Etudes__3__Huang14M | -1 | -1 ✓ | -1 ✓ | -1 ✓ | -2 ✗ |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Schumann__Toccata__DupreeF13M | +0 | +0 ✓ | +0 ✓ | +0 ✓ | +0 ✓ |
| Schumann__Toccata_repeat__WangY07M | +0 | +1 ✗ | +0 ✓ | +0 ✓ | +0 ✓ |
| **exact matches** | | **8/10** | **10/10** | **9/10** | **8/10** |

一致数: krumhansl 8 / temperley 10 / aarden 9 / bellman 8。最大 10 件の同数候補: temperley -> **temperley** を採用。

この表は判定の再現であり、`make_score` の既定値は変更していない。確認用の行 ours_default (gt tier): beat F1 0.668、downbeat F1 0.614、sub-beat acc 0.584、bar-pos acc 0.431、key 一致 10/10。

**注意: これは開発セット (asap_dev, 10 曲) での機械的な判定で、既定値は変更しない。曲間のばらつきが大きく、調の一致数 1 件の差は 1 曲の結果にすぎない。**


## transkun の検出スコア (asap_dev)

| Piece | GT notes | est notes | onset P/R/F | onset+offset P/R/F |
|---|---|---|---|---|
| Liszt__Concert_Etude_S145__1__Kleisen06M | 3297 | 3115 | 0.999/0.944/0.971 | 0.788/0.745/0.766 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3194 | 3099 | 0.998/0.969/0.983 | 0.783/0.760/0.772 |
| Schumann__Toccata_repeat__WangY07M | 8266 | 7812 | 0.998/0.943/0.970 | 0.846/0.800/0.822 |
| Liszt__Transcendental_Etudes__3__Huang14M | 1911 | 1863 | 0.999/0.974/0.987 | 0.567/0.553/0.560 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3260 | 3243 | 0.999/0.994/0.997 | 0.957/0.952/0.954 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 3264 | 3178 | 0.998/0.972/0.984 | 0.940/0.915/0.927 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2111 | 2082 | 1.000/0.986/0.993 | 0.793/0.783/0.788 |
| Chopin__Polonaises__53__Chon08M | 6277 | 5828 | 0.997/0.926/0.960 | 0.803/0.746/0.774 |
| Schumann__Toccata__DupreeF13M | 6173 | 5912 | 0.999/0.957/0.978 | 0.887/0.850/0.868 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 4282 | 4161 | 0.999/0.971/0.984 | 0.830/0.807/0.818 |
| **mean** | - | - | 0.999/0.964/0.981 | 0.820/0.791/0.805 |


## 構成要素ごとの最良 (実測平均、参考行 ours_audio_final0 は判断から除外)


### tier gt

- 拍 (beat F1): 最良は **ours_audio** (0.779)、次点 ours_audio_anchored との差 +0.111。全体: ours_audio 0.779 / ours_audio_anchored 0.668 / musescore 0.475 / ours_midi 0.335 / fixed 0.274
- 拍 (downbeat F1): 最良は **ours_audio_anchored** (0.614)、次点 ours_audio との差 +0.196。全体: ours_audio_anchored 0.614 / ours_audio 0.418 / musescore 0.208 / ours_midi 0.107 / fixed 0.081
- 手の分離 (hand accuracy): 最良は **oracle** (0.884)、次点 oracle_fixedhands との差 +0.055。全体: oracle 0.884 / oracle_fixedhands 0.829 / musescore 0.792
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.936)。全体: oracle 0.936
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio_anchored** (0.431)、次点 ours_audio との差 +0.102。全体: ours_audio_anchored 0.431 / ours_audio 0.329 / musescore 0.126 / ours_midi 0.086 / fixed 0.057

### tier transkun

- 拍 (beat F1): 最良は **ours_audio** (0.779)、次点 ours_audio_anchored との差 +0.111。全体: ours_audio 0.779 / ours_audio_anchored 0.668 / musescore 0.516 / ours_midi 0.325 / fixed 0.274
- 拍 (downbeat F1): 最良は **ours_audio_anchored** (0.614)、次点 ours_audio との差 +0.196。全体: ours_audio_anchored 0.614 / ours_audio 0.418 / musescore 0.187 / ours_midi 0.108 / fixed 0.081
- 手の分離 (hand accuracy): 最良は **oracle** (0.885)、次点 oracle_fixedhands との差 +0.056。全体: oracle 0.885 / oracle_fixedhands 0.829 / musescore 0.803
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.938)。全体: oracle 0.938
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio_anchored** (0.432)、次点 ours_audio との差 +0.103。全体: ours_audio_anchored 0.432 / ours_audio 0.329 / musescore 0.129 / ours_midi 0.080 / fixed 0.056

参考 (判断に使わない): ours_audio_final0 (参考: 学習データを含む) の gt tier beat F1 = 0.894、downbeat F1 = 0.481。

## 整合性チェックの失敗

なし

## 注意

- 10 曲のみの評価であり、曲間のばらつきが大きい。平均の差は統計的に頑健とは言えない。
- ラベル (手・原譜上の位置) は原譜 MIDI を拍注釈で写して対応付けた派生ラベルで、被覆率は 100% ではない。ラベルの無い音は手・位置の指標から除外している。
- beat_this は交差検証の保留側チェックポイント (その曲を学習に使っていないもの) で測った。分割表に無い曲は final0 を使った。ours_audio_final0 は学習データを含む参考値。
- 声部分離は未実装で、1 譜表 1 声部として扱っている。
- 拍の単位は 4 分音符固定である。

