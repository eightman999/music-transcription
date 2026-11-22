# Phase 1b 評価まとめ (ASAP 5 曲)

このファイルは `scripts/make_summary_1b.py` が `results/score_asap5_gt.json`、`results/score_asap5_transkun.json`、`results/detect_asap5.json` から生成した。各表は曲ごとのマクロ平均。


## 平均表: tier gt (正解演奏ノート入力、後処理のみ)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11170, 0.999) | 0.218 | 0.053 (10191) | 0 / 0 曲 | 5/5 |
| musescore | 0.495 | 0.136 | 3/5 | 5/5 | 0.735 (11179, 1.000) | 0.353 | 0.068 (10191) | bar-sum 0 | 5/5 |
| ours_midi (エラー 4 曲) | 0.287 | 0.139 | 0/1 | 1/1 | 0.874 (1970, 0.996) | 0.292 | 0.064 (1962) | 0 / 0 曲 | 1/1 |
| ours_audio (エラー 2 曲) | 0.758 | 0.443 | 1/3 | 2/3 | 0.872 (5768, 0.992) | 0.646 | 0.294 (5536) | 0 / 0 曲 | 3/3 |
| ours_audio_final0 (参考: 学習データを含む) (エラー 2 曲) | 0.890 | 0.494 | 2/3 | 2/3 | 0.874 (5792, 0.996) | 0.799 | 0.379 (5536) | 0 / 0 曲 | 3/3 |
| oracle | 1.000 | 0.999 | 5/5 | 4/5 | 0.859 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 / 0 曲 | 5/5 |
| oracle_fixedhands | 1.000 | 0.999 | 5/5 | 4/5 | 0.787 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 / 0 曲 | 5/5 |


## 平均表: tier transkun (採用検出器の出力を入力)

| Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | check problems | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11022, 1.000) | 0.217 | 0.053 (10062) | 0 / 0 曲 | 5/5 |
| musescore | 0.484 | 0.205 | 3/5 | 5/5 | 0.746 (11027, 1.000) | 0.358 | 0.126 (10062) | bar-sum 0 | 5/5 |
| ours_midi (エラー 3 曲) | 0.270 | 0.108 | 0/2 | 2/2 | 0.869 (2945, 0.998) | 0.274 | 0.054 (2930) | 0 / 0 曲 | 2/2 |
| ours_audio (エラー 3 曲) | 0.741 | 0.407 | 0/2 | 2/2 | 0.881 (3190, 0.992) | 0.593 | 0.199 (3215) | 0 / 0 曲 | 2/2 |
| ours_audio_final0 (参考: 学習データを含む) (エラー 2 曲) | 0.890 | 0.494 | 2/3 | 2/3 | 0.874 (5722, 0.997) | 0.798 | 0.377 (5464) | 0 / 0 曲 | 3/3 |
| oracle | 1.000 | 0.999 | 5/5 | 4/5 | 0.860 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 / 0 曲 | 5/5 |
| oracle_fixedhands | 1.000 | 0.999 | 5/5 | 4/5 | 0.786 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 / 0 曲 | 5/5 |


## transkun の検出スコア (asap5)

| Piece | GT notes | est notes | onset P/R/F | onset+offset P/R/F |
|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2609 | 2579 | 1.000/0.988/0.994 | 0.889/0.879/0.884 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 2111 | 2085 | 0.999/0.987/0.993 | 0.881/0.870/0.875 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 2363 | 2334 | 0.998/0.986/0.992 | 0.749/0.740/0.744 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 4095 | 3953 | 0.998/0.964/0.981 | 0.819/0.791/0.805 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 1248 | 1211 | 1.000/0.970/0.985 | 0.649/0.630/0.639 |
| **mean** | - | - | 0.999/0.979/0.989 | 0.797/0.782/0.790 |


**警告: 実行エラーのある手法 (gt/ours_midi, gt/ours_audio, gt/ours_audio_final0, transkun/ours_midi, transkun/ours_audio, transkun/ours_audio_final0) は一部の曲だけの平均であり、他の手法と曲集合が異なるため比較に使えない。**


## 構成要素ごとの最良 (実測平均、参考行 ours_audio_final0 は判断から除外)


### tier gt

- 拍 (beat F1): 最良は **ours_audio** (0.758)、次点 musescore との差 +0.263。全体: ours_audio 0.758 / musescore 0.495 / ours_midi 0.287 / fixed 0.242
- 拍 (downbeat F1): 最良は **ours_audio** (0.443)、次点 ours_midi との差 +0.304。全体: ours_audio 0.443 / ours_midi 0.139 / musescore 0.136 / fixed 0.088
- 手の分離 (hand accuracy): 最良は **oracle** (0.859)、次点 oracle_fixedhands との差 +0.072。全体: oracle 0.859 / oracle_fixedhands 0.787 / musescore 0.735
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.891)。全体: oracle 0.891
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio** (0.294)、次点 musescore との差 +0.226。全体: ours_audio 0.294 / musescore 0.068 / ours_midi 0.064 / fixed 0.053

### tier transkun

- 拍 (beat F1): 最良は **ours_audio** (0.741)、次点 musescore との差 +0.258。全体: ours_audio 0.741 / musescore 0.484 / ours_midi 0.270 / fixed 0.242
- 拍 (downbeat F1): 最良は **ours_audio** (0.407)、次点 musescore との差 +0.202。全体: ours_audio 0.407 / musescore 0.205 / ours_midi 0.108 / fixed 0.088
- 手の分離 (hand accuracy): 最良は **oracle** (0.860)、次点 oracle_fixedhands との差 +0.073。全体: oracle 0.860 / oracle_fixedhands 0.786 / musescore 0.746
- 量子化 (正しい拍が与えられたとき) (oracle の sub-beat accuracy): 最良は **oracle** (0.890)。全体: oracle 0.890
- エンドツーエンド (bar-position accuracy): 最良は **ours_audio** (0.199)、次点 musescore との差 +0.073。全体: ours_audio 0.199 / musescore 0.126 / ours_midi 0.054 / fixed 0.053

参考 (判断に使わない): ours_audio_final0 (参考: 学習データを含む) の gt tier beat F1 = 0.890、downbeat F1 = 0.494。

## 整合性チェックの失敗

- [gt] Beethoven / ours_midi: 実行エラー: ValueError: staff 2 beat 161 (ticks 1932..1944) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9])
- [gt] Chopin / ours_audio: 実行エラー: ValueError: staff 1 beat 18 (ticks 216..228) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 1 beat 89 (ticks 1068..1080) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 1 beat 93 (ticks 1116..1128) mixes triplet boundaries and 16th bou
- [gt] Chopin / ours_audio_final0: 実行エラー: ValueError: staff 1 beat 122 (ticks 1464..1476) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9])
- [gt] Liszt / ours_midi: 実行エラー: ValueError: staff 1 beat 221 (ticks 2652..2664) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 176 (ticks 2112..2124) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [gt] Liszt / ours_audio: 実行エラー: ValueError: staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16t
- [gt] Liszt / ours_audio_final0: 実行エラー: ValueError: staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16t
- [gt] Rachmaninoff / ours_midi: 実行エラー: ValueError: staff 2 beat 73 (ticks 876..888) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [gt] Schubert / ours_midi: 実行エラー: ValueError: staff 2 beat 402 (ticks 4824..4836) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 485 (ticks 5820..5832) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [transkun] Beethoven / ours_midi: 実行エラー: ValueError: staff 2 beat 161 (ticks 1932..1944) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9])
- [transkun] Beethoven / ours_audio: 実行エラー: ValueError: staff 1 beat 384 (ticks 4608..4620) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9])
- [transkun] Chopin / ours_audio: 実行エラー: ValueError: staff 1 beat 93 (ticks 1116..1128) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 147 (ticks 1764..1776) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [transkun] Chopin / ours_audio_final0: 実行エラー: ValueError: staff 2 beat 350 (ticks 4200..4212) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [transkun] Liszt / ours_midi: 実行エラー: ValueError: staff 1 beat 221 (ticks 2652..2664) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 176 (ticks 2112..2124) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8])
- [transkun] Liszt / ours_audio: 実行エラー: ValueError: staff 1 beat 102 (ticks 1224..1236) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16t
- [transkun] Liszt / ours_audio_final0: 実行エラー: ValueError: staff 1 beat 102 (ticks 1224..1236) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16t
- [transkun] Schubert / ours_midi: 実行エラー: ValueError: staff 2 beat 283 (ticks 3396..3408) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 402 (ticks 4824..4836) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 485 (ticks 5820..5832) mixes triplet boundaries and 16t

## 注意

- 5 曲のみの評価であり、曲間のばらつきが大きい。平均の差は統計的に頑健とは言えない。
- ラベル (手・原譜上の位置) は原譜 MIDI を拍注釈で写して対応付けた派生ラベルで、被覆率は 100% ではない。ラベルの無い音は手・位置の指標から除外している。
- beat_this は交差検証の保留側チェックポイント (その曲を学習に使っていないもの) で測った。分割表に無い曲は final0 を使った。ours_audio_final0 は学習データを含む参考値。
- 声部分離は未実装で、1 譜表 1 声部として扱っている。
- 拍の単位は 4 分音符固定である。

