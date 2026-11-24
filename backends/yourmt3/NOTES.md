# yourmt3 バックエンド (YourMT3+ 多楽器採譜)

## モデルとソース
- **モデル**: "YPTF.MoE+Multi (noPS)" (Space の既定モデル)。重み `data/models/yourmt3/yptf_moe_multi_nops_last.ckpt`
  (561,544,628 bytes, sha256 `ae38e415c79efd5592dcb9b658cdb99ddb11d4c4e1eaa364cab04a052473fc25`)。`run.py` は起動のたびにサイズと sha256 を照合する。
- **ソース**: `https://huggingface.co/spaces/mimbres/YourMT3-cpu` のコミット `bd69fbac7da881df0dfb67d8f4068a3d473df347`
  (大きなファイルなし, 3.9 MB)。`backends/yourmt3/vendor/YourMT3-cpu/` に置く。**コミットしない** (`vendor/` と `.venv/` は `.gitignore`)。
  `setup.sh` が無ければ固定コミットを取得する。
- **ライセンス (表示どおり)**: 重みのリポジトリ Apache-2.0 / Space Apache-2.0 / GitHub リポジトリ GPL-3.0。GPL のソースを取り込まないため、ソースはコミットしない。

## セットアップ (`setup.sh`, 冪等)
Python 3.11 の venv に PyPI から: torch, torchaudio, lightning, transformers==4.40.2, einops, librosa, mido, mir_eval, deprecated, wandb, mirdata, smart_open
(最後の3つはソースがモジュール先頭で import するが使わない)。このマシンではソースとモデルが既にあるので、`setup.sh` が取得するのは Python パッケージのみ。
バージョンは `requirements.lock` を参照。
- **transformers は 4.40.2 に固定** (逸脱): 最新(5.24.0)では `transformers.utils.model_parallel_utils` が無く import に失敗し、4.46.3 では T5 attention が
  `cache_position` を要求して推論が `TypeError` で止まる。4.40.2 で動作を確認した。他のバージョンは未確認。

## 実行
```bash
bash backends/yourmt3/setup.sh
backends/yourmt3/.venv/bin/python backends/yourmt3/run.py <in.wav> <out.json>
```
`run.py` の処理:
1. `WANDB_MODE=disabled`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` を import 前に設定。bytecode も書かない (vendor 内に何も書かない)。
2. 専用の一時ディレクトリを作業ディレクトリにし、`amt/logs/2024/<exp id>/checkpoints/last.ckpt` を重みへのシンボリックリンクにする (モデルコードは相対パスで読み書きする)。
3. `model_helper.load_model_checkpoint` を Space 既定モデルの引数 (精度 `32`) で呼ぶ。デバイスは CUDA があれば CUDA、無ければ CPU (MPS は未対応)。
4. `model_helper.transcribe` と同じ手順 (16 kHz 化 → 分割 → `inference_file` → トークン復号 → 全チャンネルの音符を mix) を行い、MIDI を書かず音符を直接取る。
   音声は soundfile で読む (torchaudio の codec バックエンドに依存しない)。
5. 検出 JSON: `{"backend": "yourmt3", "audio", "notes": [{pitch, onset, offset, velocity, program, is_drum, instrument}], "meta"}`。onset, pitch の順に整列。
   `program` はモデルの出力語彙 (`gm_ext_plus` の13クラス + 歌声) の代表 GM プログラム、`instrument` はそのグループ名 (`config/vocabulary.py`)、ドラムは program 128 / "Drums" / `pitch` はドラムキー。
   `meta` は `mt.schema` の制約で全て文字列。

## `weights_only=True` は使えない
`torch.load(..., weights_only=True)` は `UnpicklingError` で失敗した (torch 2.15.0)。理由: チェックポイントの hyper-parameters に
`utils.task_manager.TaskManager` のインスタンス、numpy の配列/dtype (`numpy.core.multiarray._reconstruct`, `numpy.dtypes.Int64DType` など) が pickle されており、
許可リストに無いグローバルとして拒否される。ソース自身の読み込み (`torch.load(path, map_location=device)`) は torch 2.6 以降の既定が `weights_only=True` なので同じく失敗する。
そのため `run.py` は `weights_only=True` を先に試し、失敗したときだけ `weights_only=False` で読む。これは上記の sha256 を照合済みのファイルに限る
(照合に失敗すれば読まずに終了)。`meta.weights_only` に実際の読み込み方式を記録する。

## import するもの / しないもの
- する: `model_helper.py` と `amt/src` 内のモデル、トークナイザ、設定 (`config`, `model`, `utils`)。`utils/utils.py` は import されるが (requests, tqdm)、データセット取得の関数は呼ばない。
- しない: `app.py` (動画取得で `yt-dlp` を subprocess 起動する), `html_helper.py`, `utils/audio.py` の `sox` 呼び出し経路 (スライス関数のみ使用)。
- ネットワーク: 推論経路で通信は行わない (wandb は disabled)。通信やサブプロセス起動が必要になった場合は止めて報告する方針。

## 実測 (合成アンサンブル `scripts/make_ensemble.py`, 34 s, 272 音)
`results/ensemble_synth.md` を参照。yourmt3: 検出 128, 正解 93, P 0.73, R 0.34, F1 0.47, 実時間 27.6 s (CPU), ピークメモリ 7289 MB。

## 既知の制限
- 精度は**合成の一例のみ**で測った。実際のオーケストラ録音は未測定。
- velocity はモデルが出さない (onset フラグ 1 のみ) ため、`run.py` は固定値 64 を書く。
- 楽器は 13 クラス + 歌声のグループで、合成音色に正解は無い。
- メモリが大きい (ピーク約 7.3 GB)。実時間比は 34 s の音声に 27.6 s。
- `mt.backends.run_backend` は `os.wait4` で子プロセスを回収するため、バックエンドが失敗しても終了コードが 0 扱いとなり「出力ファイルが無い」エラーになる (`mt/backends.py` は今回触っていない)。
