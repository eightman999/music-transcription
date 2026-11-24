# beat_this バックエンド（ビート/ダウンビート推定、別プロセス）

## パッケージ
- PyPI `beat-this==1.1.0`（`requirements.lock` 参照、torch 2.15.0 / torchaudio 2.11.1 / soundfile 0.14.0）。コミットは未確認（PyPI版を使用）。
- 上流: https://github.com/CPJKU/beat_this （ISMIR 2024, Foscarin / Schlüter / Widmer）。DBN後処理は使わない（`dbn=False`、madmom不要）。
- Python 3.11 の専用venv `beat_backends/beat_this/.venv`（約647 MB）。コアの `.venv` には依存しない。
- 音声読込: torchaudio 2.11 は torchcodec が無いと wav を読めない。パッケージ自身のフォールバック（`beat_this/preprocessing.py::load_audio` が soundfile を試す）を使うため、`setup.sh` が `soundfile` を追加で入れる。

## ライセンス（出典: 上流README「License」節と `LICENSE` ファイル）
- コードと公開済みモデル重み: MIT（READMEの原文要旨: "The code and the published model weights are released under the MIT license"）。`LICENSE` は MIT、Copyright 2024 JKU Linz。
- 注意（READMEより）: 訓練データの一部は著作権付き/限定的なCCライセンスであり、利用可否はユーザー判断。

## チェックポイント
- 取得元: `https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/<name>.ckpt`（パッケージ内 `CHECKPOINT_URL`。`setup.sh` がパッケージ自身の `load_checkpoint` で取得）。
- 置き場所: `<models dir>/beat_this/hub/checkpoints/beat_this-<name>.ckpt`。models dir は `$MT_MODELS_DIR` → `data/models` → `_staging/models`。`TORCH_HOME` を models dir に固定し `~/.cache/torch` には何も書かない。
- 取得済み（実測）:

| name | bytes | sha256 |
|---|---|---|
| final0 | 81058141 | 8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331 |
| fold0 | 81054590 | f5c6b6726179e20710e4be6a0fba4018f6cbc89f32f9c0dfd15072cb047578ad |
| fold2 | 81054590 | cece4323bccc50738e415c91c204c93ca7021e42ab3a24da6a84dccaa7cc0d4c |
| fold4 | 81054590 | 0a17b1691edbae73a7fac35f6d26d5f8f9aa483b0e3aff5d891c74140f836c52 |
| fold7 | 81054590 | f26bed3c18c8f338a39b5a9524ffea7dce654e847ccf3d006e147fa7bf71d43f |
| fold1 | 81054590 | 617b5b9641cefa585c975c97ac4e7fb9c00165ec9827303e8a88fdbd5ff3b71f |
| fold3 | 81054590 | 849de186a21ed1cd41d0ac78dc412c61f5283dcafffa9dd32f390674c50792cf |
| fold5 | 81054590 | ea651e7a0d1a1b243ad3ff268969c8c3d4b7e6d06b1bfb451b020d40526275c2 |
| fold6 | 81054590 | 07b32a484f2c99b676e7061650ea2cd2f9f889d87ea6c712782c5855742070b1 |

(fold1/3/5/6 were fetched for the development set with the package's own `load_checkpoint` under `TORCH_HOME=data/models/beat_this`, the same call `setup.sh` makes, because `setup.sh` also reinstalls packages and rewrites `requirements.lock`.)

- 変種（READMEより）: `final0-2`（GTZAN以外の全データ、3シード）、`small0-2`、`single_final0-2`（single split）、`fold0`-`fold7`（8分割CV、各foldにつき1シード）、`hung0-2` と ablation 用 `single_*`。

## 訓練データ（重要: ASAPは訓練に含まれる）
- READMEの原文: `final*` は "trained on all data except the GTZAN dataset"。さらに "an evaluation with `final*` or `small*` can only be performed fairly on GTZAN or other datasets we didn't consider in our paper." と明記。
- 16データセット（`beat_this_annotations` のディレクトリ一覧: asap, ballroom, beatles, candombe, filosax, groove_midi, gtzan, guitarset, hainsworth, harmonix, hjdb, jaah, rwc, simac, smc, tapcorrect。READMEは "All 16 datasets" と書く）。
- **ASAP: 含まれる**（`asap/` が上記の注釈リポジトリにあり、`final*` の訓練に使われる）。**MAESTRO: 注釈リポジトリに無く、訓練データとしての記載なし**（ただしASAPの演奏音源の一部はMAESTRO由来で、ASAPの注釈経由で間接的に同じ演奏が入る可能性は上流の記載からは判断できない: 未確認）。
- したがって ASAP 由来の評価曲に `final0` を使うと訓練データでの評価になる。公平評価にはREADME推奨のとおり `fold*`（検証foldのデータは訓練に使われない）を使う。

## ASAP曲ごとのfoldの導出（`asap_folds.json`）
- 分割ファイル: https://github.com/CPJKU/beat_this_annotations/blob/main/asap/8-folds.split （タブ区切り `<曲stem>\t<fold番号>`、473行）。取得したのは main のみ（v1.0 / v1.1 では下記Lisztの有無だけ確認、他曲のfoldのタグ間比較は未実施）。
- stem はASAPのパスの `/` を `_` に置換したもの（例 `Beethoven/Piano_Sonatas/10-1/Hou02M` → `Beethoven_Piano_Sonatas_10-1_Hou02M`）。`asap_folds.json` のキーは `/` を `__` に置換。
- fold番号と checkpoint名の関係: `beat_this/dataset/dataset.py` は `part == fold` を検証、`part != fold` を訓練に使い、`launch_scripts/train.py` の `--fold` のhelpは "the CV fold number to *not* train on (0-based)"。実際に取得した `fold0/2/4/7` のチェックポイント内 `datamodule_hyper_parameters['fold']` がそれぞれ 0/2/4/7、`final0` は None であることも確認。よって `foldN` = 分割ファイルのfold N を訓練から除いたモデル（確度: 高）。
- 結果: Beethoven 10-1 Hou02M は fold2、Chopin op10-12 Bult-ItoS04M は fold7、Rachmaninoff op23-6 Nikiforov14M は fold0、Schubert 664-1 BuiJL06M は fold4。
- **Liszt/Transcendental_Etudes/10/CaoJ03M は分割ファイルに存在しない**（8-folds.split / single.split / asap/annotations/beats のいずれにも無い。v1.0・v1.1の8-folds.splitにも無い）。ASAP本体の metadata.csv には存在する。理由（注釈が無いため除外された等）は上流に記載がなく不明。訓練データはsplitファイルから作られるので、`final0` を含むどのチェックポイントもこの曲では訓練していないはずだが、これは上流コード（main）からの推論であり、リリース時点のコードでの確認はしていない。
- asap5（テスト用5曲）に必要な fold は 0, 2, 4, 7（取得済み）。

### 開発セット `data/asap_dev`（10曲、`asap_folds.json` に追記済み）
asap5 は「評価のみ」、選択・調整は asap_dev で行う。導出は上記と同じ（分割ファイルを 2026-11-23 に main から取得、stem は `/`→`_`）。
| slug | fold | 備考 |
|---|---|---|
| Beethoven 12-1 Kleisen05M | 5 | |
| Beethoven 16-1 BuiJL02M | 6 | |
| Beethoven 18-1 LeungR02M | 3 | |
| Beethoven 5-1 Colafelice02M | 6 | |
| Chopin Polonaises 53 Chon08M | null (final0) | 分割ファイルにも `asap/annotations/beats` にも無い |
| Liszt Concert Etude S145/1 Kleisen06M | 4 | |
| Liszt Transcendental Etudes 3 Huang14M | 7 | |
| Schubert Impromptu op.90 D.899 4_no_repeat Huang10M | 1 | |
| Schumann Toccata DupreeF13M | 5 | stem は `Schumann_Toccata_no_repeat_DupreeF13M`（上流はフォルダ名が違う） |
| Schumann Toccata_repeat WangY07M | 5 | stem は `Schumann_Toccata_WangY07M`（同上） |
- Toccata の2曲は機械的な stem 置換では一致しない（ASAP本体のフォルダ名 `Toccata` / `Toccata_repeat` に対し、分割ファイルは `Toccata_no_repeat` / `Toccata`）。同一演奏であることを、`asap/annotations/beats/<上流stem>.beats` と `asap_dev/<slug>.ann.json` の拍時刻が全拍一致（759拍・565拍、最大差 0.0）することで確認し、その行の fold を採用した（確度: 高）。厳密な stem 置換だけなら `null`（final0 = 訓練に含まれる可能性）になるので、非漏洩の側に倒した。
- 追加で取得した checkpoint: fold1, fold3, fold5, fold6。

### 拍子研究用セット `data/asap_dev2` / `data/asap_test2`（10曲 / 9曲、`asap_folds.json` に追記済み）
複合拍子（6/8, 9/8, 12/8）と速い3/4のための2セット（選択は `--folders` による明示リスト）。MAESTRO の train / validation の録音を含むため、各manifestに `"detector_leak": true`（採譜器は学習済み、`transkun` ティアは楽観的。`gt` ティアとビート推定（held-out checkpoint）は影響なし）。導出は上記と同じ（分割ファイルを 2026-11-24 に main から取得、stem は `/`→`_`）。

`data/asap_dev2`:

| slug | fold | 備考 |
|---|---|---|
| Beethoven__Piano_Sonatas__4-1__Chon03M | 1 |  |
| Chopin__Ballades__3__Ko11M | 0 |  |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 2 |  |
| Bach__Prelude__bwv_874__BianF01M | 5 |  |
| Chopin__Barcarolle__LeeSH05M | 4 |  |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 6 |  |
| Chopin__Etudes_op_25__5__Levitsky10M | null (final0) | 曲全体が分割ファイルに無い |
| Chopin__Scherzos__31__HuNY08M | 6 |  |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3 |  |
| Schubert__Moment_Musical_no_1__MunA10M | 1 |  |

`data/asap_test2`:

| slug | fold | 備考 |
|---|---|---|
| Chopin__Ballades__2__Denisova17M | null (final0) | 曲全体が分割ファイルに無い |
| Chopin__Berceuse_op_57__LeungM07M | 7 |  |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 7 |  |
| Chopin__Etudes_op_10__10__WangH02M | 1 |  |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 6 |  |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 5 |  |
| Chopin__Scherzos__20__Kurz04M | 3 |  |
| Chopin__Scherzos__39__Arciglione13M | 4 |  |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 4 |  |

- `Chopin/Etudes_op_25/5`（Levitsky10M）と `Chopin/Ballades/2`（Denisova17M）は stem が分割ファイルに無く、`asap/annotations/beats/<stem>.beats` も 404。分割ファイルにはこの2曲の他の演奏も無い（`Etudes_op_25_5` / `Ballades_2_` の行は0件）ため曲ごと除外されていると見て `fold: null`（`final0`）とした。stage 5a の Polonaise 53 と同じ扱い。
- 追加の checkpoint 取得は不要（fold0-7 は取得済み）。

## デバイス
- Apple MPS が使えれば MPS、無ければCUDA、CPU（`run.py`、MPS失敗時はCPUで再試行し `meta.device` に実際の値を記録）。この環境では MPS で動作。

## 使い方
```
bash beat_backends/beat_this/setup.sh [final0 fold0 ...]
beat_backends/beat_this/.venv/bin/python beat_backends/beat_this/run.py in.wav out.json [--checkpoint fold4]
```
出力: `{"backend","audio","beats","downbeats","meta":{device,package,version,checkpoint,checkpoint_file,wall_seconds}}`。`meta.checkpoint` は指定名（既定 final0）。
