![Banner](../.github/banner.svg)

# 音声採譜プログラム Phase 1a: 検出部の比較と選定

## 概要

WAV音声を入力し、音符イベント (pitch/onset/offset/velocity) を検出するバックエンドの比較と評価を行います。

主指標: **onset-only F1** (onset_tolerance=0.05, offset_ratio=None)

## 環境

- macOS (Apple Silicon M2 Max)
- Python 3.11.13 (uv 経由)
- バックエンド: naive (組み込み), basic_pitch, kong, transkun (別 venv)
- 多楽器検出: yourmt3 (YourMT3+、別 venv。ソースは `setup.sh` で固定コミットを取得しコミットしない。`backends/yourmt3/NOTES.md`)

## セットアップ

### 共通依存

```bash
# 仮想環境を作成
uv python install 3.11
uv pip install numpy scipy soundfile mir_eval pretty_midi music21 pytest remotezip
```

### バックエンド別 venv

各バックエンドは別の venv で動作します。導入方法は `backends/` 参照。

## データセットの再構築

### 1. 合成テスト (synth)

```bash
# 合成テストクリップを生成 (16音)
.venv/bin/python scripts/make_test_wav.py

# 評価
.venv/bin/python scripts/eval_detect.py --dataset synth --backends naive
```

### 2. MAESTRO v3 test split (maestro_test5)

```bash
# データ取得 (5曲, 合計 ~24分)
.venv/bin/python scripts/fetch_maestro_subset.py --out _staging/maestro_test5

# 評価 (キャッシュ利用)
.venv/bin/python scripts/eval_detect.py --dataset _staging/maestro_test5 --backends naive,basic_pitch,kong,transkun
```

### 3. SMD (Saarland Music Data) (smd5)

```bash
# データ取得 (5曲, 分布外評価用)
.venv/bin/python scripts/fetch_smd_subset.py --out _staging/smd5 --cache data/_downloads/smd

# 評価
.venv/bin/python scripts/eval_detect.py --dataset _staging/smd5 --backends naive,basic_pitch,transkun
.venv/bin/python scripts/eval_detect.py --dataset _staging/smd5 --backends kong
```

### 4. MAESTRO 劣化版 (maestro_test5_degraded)

```bash
# 劣化版作成 (残響 + ピンクノイズ + MP3 96kbps)
.venv/bin/python scripts/make_degraded.py --input _staging/maestro_test5 --output _staging/maestro_test5_degraded

# 評価
.venv/bin/python scripts/eval_detect.py --dataset _staging/maestro_test5_degraded --backends naive,basic_pitch,transkun
.venv/bin/python scripts/eval_detect.py --dataset _staging/maestro_test5_degraded --backends kong
```

## サマリー生成

```bash
# 全データセットの結果からサマリーを生成
.venv/bin/python scripts/make_summary.py
```

出力: `results/phase1a_summary.md`

## 評価結果

詳細な結果は `results/detect_*.json` と `results/detect_*.md` を参照。

サマリー: `results/phase1a_summary.md`

## キャッシュ

- キャッシュディレクトリ: `out/detect/<dataset>/<backend>/`
- 各クリップの出力 JSON と実行メタデータ (SHA256, 実行時間, RSS) がキャッシュされます
- 同じ WAV ファイルの場合、キャッシュが再利用されます
- `--no-cache` フラグでキャッシュを無効化
- `--cache-dir` フラグでキャッシュディレクトリを指定 (デフォルト: `out/detect`)

## オフセットの基準 (2 通り)

1. **On+Off key (鍵を離した時刻)**: MIDI に記録された raw offset
2. **On+Off sustained (サステインペダルで延長した時刻)**: `mt.gt.sustain_extended()` によりペダル情報で延長

主指標は **onset-only** (onset のみ) です。

## テスト

```bash
# 全てのテストを実行
.venv/bin/python -m pytest -q
```

## ディレクトリ構造

```
music-transcription/
├── mt/
│   ├── schema.py      # JSONスキーマ
│   ├── gt.py          # Ground truth 変換
│   ├── evaluate.py    # 評価指標
│   └── backends.py    # バックエンドレジストリ
├── backends/
│   ├── naive/         # 素朴バックエンド
│   ├── basic_pitch/   # Basic Pitch
│   ├── kong/          # Kong et al.
│   └── transkun/      # Transkun
├── scripts/
│   ├── make_test_wav.py          # 合成テスト生成
│   ├── fetch_maestro_subset.py   # MAESTRO 取得
│   ├── fetch_smd_subset.py       # SMD 取得
│   ├── make_degraded.py           # 劣化版作成
│   ├── eval_detect.py             # 評価ハーネス
│   └── make_summary.py            # サマリー生成
├── tests/
│   ├── test_eval_detect.py        # 評価テスト
│   ├── test_smd.py                # SMD 選択ルールテスト
│   └── test_summary.py            # 決定ロジックテスト
├── _staging/          # データセット (開発用)
├── out/               # 生成物
│   └── detect/        # 評価キャッシュ
├── results/           # 評価結果
└── data/              # データ (シンボリックリンク)
```

## 注意事項

- `data/` は `/Users/eightman/dev/data/music-transcription` へのシンボリックリンク
- 開発中は `_staging/` を使用
- 本番実行時は `--out data/<set>` を使用
- WAV, MIDI, MP3 ファイルは Git にコミットしない (`git ls-files | grep -E '\.(wav|midi?|mp3)$'` が空であること)
- バックエンドの venv は Git にコミットしない

## 採用決定

PLAN.md 4.5 に基づく採用条件:
1. MAESTRO test split (b) と SMD (c) の onset F1 平均が素朴バックエンドを上回ること
2. 候補間の優劣は SMD を優先
3. 差が 1 ポイント未満なら軽い方 (RT factor) を採る
4. SMD が未測定の場合は「暫定採用」

詳細: `results/phase1a_summary.md` を参照

---

# Phase 1b: 楽譜化の評価 (ASAP 5 曲)

```bash
# 検出器 (transkun) のキャッシュと検出スコア
.venv/bin/python scripts/eval_detect.py --dataset data/asap5 --backends transkun
# 楽譜化の評価 (tier gt: 正解ノート入力 / tier transkun: 検出結果入力)
.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier gt
.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier transkun
# まとめ (results/phase1b_summary.md)
.venv/bin/python scripts/make_summary_1b.py
```

- 手法: `fixed` / `musescore` (ベースライン)、`ours_midi` / `ours_audio` (beat_this の保留 fold チェックポイント) /
  `ours_audio_final0` (参考: 学習データを含む)、`oracle` / `oracle_fixedhands` (正解拍注釈)。
- 拍子・小節頭は `--meter global|anchored` (`make_score(meter=...)`)、調は `make_score(key_profile=krumhansl|temperley|aarden|bellman)`。
  `ours_audio` は global + krumhansl に固定、`ours_audio_anchored` は anchored、`ours_default` は `make_score` の既定値
  (採否の根拠は `results/phase1b_summary.md` の「採否」。5 曲での選択で一般化はできない)。
- 全手法を `mt/score/metrics.py` の同じ「view」に直して同じコードで採点する。MuseScore は MIDI のテンポを再推定して
  再配置するため、`align_view` が音の対応から秒軸を復元する。
- 結果: `results/score_asap5_<tier>.{json,md}`、`results/phase1b_summary.md`。評価用データ (音声・MIDI・譜面) は git に入れない。

## 開発セットとテストセット

- `data/asap5` は**テスト用**で、評価の報告のみに使う。拍の後処理・拍子・調などの選択は開発セット `data/asap_dev` で行う。
- 開発セットの作り方 (asap5 と曲が重ならない。複数の調号を許す。曲フォルダごとに最初の 1 演奏):
  `fetch_asap_subset.py --out data/asap_dev --exclude-manifest data/asap5/manifest.json --allow-key-changes --one-per-piece --n 20`
- 評価は `--dataset data/asap_dev` を渡すだけで同じ手順 (`eval_detect.py` / `eval_score.py` / `make_summary_1b.py --dataset asap_dev`)。
  出力は `results/score_asap_dev_<tier>.*`、`results/detect_asap_dev.*`、`results/phase1b_summary_asap_dev.md`。
- 拍の後処理 (stage 5c): `eval_score.py` の 8 変種 (`bt_*` / `dbn_*`、beat_this / beat_this_dbn × `beat_fix` × meter) を開発セットの
  範囲内 8 曲 (拍子の分母 4) の bar-pos 平均で機械的に選んだ。stage 5c の結果は既定値 `bt_none_anchored` の維持 (stage 5d で hybrid に更新、下記)。
  詳細は `results/phase1b_summary_asap_dev.md` 「拍の後処理の採否」。asap5 は選択後に一度だけ評価した。
- stage 5d: DBN の拍 + 通常トラッカーの小節頭 (hybrid) を 2 変種 (`hyb_anchored` / `hyb_global`) として追加し、同じ規則で選択。
  結果は `results/phase1b_summary_asap_dev.md` と `results/beat_fix_choice.json` (`hyb_global`)。既定値は `make_score(meter="global")`、
  文書化したコマンドは
  `.venv/bin/python -m mt.cli transcribe in.wav --backend transkun --beats beat_this_dbn --downbeats-from beat_this -o out/`
  (`--beat-checkpoint <fold名>` で保留 fold を指定。`ours_default` は同じ構成を評価する)。
- stage 6c (読みやすさ): 三連符の規則 (`--triplets t0|both|none`)、1 譜表の声部 (`--voices single|sustain3|sustain6`)、隙間埋め (`--max-gap N`) を
  `rd_<triplets>_<voices>_g<gap>` 変種 (正解拍版は `ord_...`) として開発セットの範囲内 8 曲で機械的に選んだ (指標は `mt/score/readability.py`、
  参照ラベルは `scripts/add_score_labels.py` が `data/<set>/<slug>.labels.json` に書く)。選択は `triplets=both, voices=single, max_gap=12`
  (`make_score` / CLI の既定値、`results/readability_choice.json`)。前の既定値は `rd_t0_single_g3`。asap5 は選択後に一度だけ評価。
  `eval_score.py` / `eval_readability.py` の `--merge` は既存の結果ファイルの他の手法を残す。
- stage 7b/7c (複合拍子): 譜面 JSON は 6/8・9/8・12/8 (拍 = 付点四分、12 tick/拍、格子 0,2,..10) を持てる。`--compound off|on|auto`
  (`--compound-threshold`、既定 `auto` / 0.6): `auto` は拍内位置の 1/3・2/3 の割合 `S3` (`mt.score.meter.ternary_share`) が閾値以上の曲を複合拍子で書く。
  開発 20 曲 (asap_dev + asap_dev2、tier gt) で `cmp_s3_60` を機械的に選択 (`results/meter_choice.json`、`results/meter_summary_dev.md`)。
  前の既定値 (複合拍子なし) は `cmp_off`。テスト結果は `results/meter_summary_test.md`。厳密な bar-pos に加え、2 倍の音価差と小節の束ね・分割を許す
  緩和指標 `barpos_equiv` を出す。
- stage 8a (明示オプション、既定は変わらない。1 本の録音でしか試していない): `--beat-fix regrid` (拍が主レベルの区間は残し、それ以外を音符の onset で取り直す)、
  `--pulse-group 3 [--compound-bar 2|3|4]` (追跡した拍を複合拍子の 8 分音符とみなして 3 つずつ束ね 6/8・9/8・12/8 で書く)、
  `--midi-tempo performed` (MIDI に拍ごとのテンポを書き、演奏の時間に合わせる; 既定は一定テンポ)。MIDI には拍子記号を書き、テンポは四分音符基準
  (複合拍子では拍 = 付点四分 = 1.5 四分)。開発セットでの参考実行は `results/regrid_dev.md` (選択はしていない)。
- stage 9a (サステインペダル): 検出器のペダル区間 (`"pedal"`) を譜面 JSON (`"pedal": [[on_tick, off_tick], ...]`) と MIDI (コントローラ 64、両手の楽器) に書く
  (CLI は既定で渡す。`--no-pedal` で外す。MusicXML にペダル記号は書かない)。音符の終わりを「鍵を離した時刻」か「ペダルで鳴っている長さ」にするかは
  `make_score(offsets="key"|"pedal"|"pedal_outer")` / `--offsets` (既定 `key`)。開発 20 曲 (tier gt) で `pd_<offsets>_<voices>` 9 変種を機械的に比較し、
  既存の既定値 `pd_key_single` が残った (`results/pedal_choice.json`、`results/pedal_summary_dev.md`; テスト結果は `results/pedal_summary_test.md`)。
- stage 9b/9c (`--pedal-marks`、既定 off): ペダル区間を下段譜表のペダル記号として MusicXML に書く (MuseScore は MIDI のコントローラ 64 を読み込み時に捨てるが、
  MusicXML のペダル記号は再生する)。MuseScore は記号を「最初の要素の頭から最後の要素の終わりまで」保持し、接する記号は踏み替えとして再生する。
  記号は下段譜表の要素に合わせる: 最初の要素 = 踏む tick に頭が最も近いもの、最後の要素 = 離す tick に終わりが最も近いもの。前の記号に食い込む場合は次の要素へ
  送り、残らなければ吸収する (統合はしない)。聴感での確認は未実施。
- stage 10a (cent 単位の音高、すべて明示オプション・既定 off。オプションを外すと既存の出力はバイト一致): `--cents measure` で入力 wav から各検出音の音高を cent で測る
  (`mt/score/cents.py`: onset の 0.04 s 後から 0.30 s の窓、第 1〜3 部分音のスペクトルピーク、他の発音中の音の部分音 1〜6 と 100 cent 以内で重なる部分音は使わない)。
  (stage 10b の規則: 基本音の値を採り、使える他の部分音が 15 cent を超えて食い違うときは測定しない。基本音が使えないときは、15 cent 以内で一致する 2 つ以上の部分音が要る。)
  値は譜面 JSON の音ごとの `"cents"` と最上位の `"tuning"` に入り、`tuning.json` / `tuning.md` (オフセット、A4 の周波数、音ごとの表) を書く。
  `--microtones quarter` はオフセットからの偏差が 25 cent 以上の音を 4 分音上 / 下の臨時記号で MusicXML に書き、`--midi-cents bend` は 10 cent 以上の音を
  ピッチベンド (±2 半音、追加のピアノチャンネル最大 12) で MIDI に書く。1 音 1 値なのでビブラートやグリッサンドは表せない。測定結果は `results/cents_synth.md`
  (真値あり) と `results/cents_dev.md` (実録音、真値なし: 再現性であって精度ではない)。
- stage 12a (音量の実測、`--dynamics backend|measure`、`transcribe` の既定は `backend` でオプションを外すと既存の出力はバイト一致): 検出器が velocity を出さない場合
  (YourMT3+ は全音 64) のために、各音の音量を入力 wav の音自身の音高で測る (`mt/score/dynamics.py`: 4096 点 / hop 512 の STFT、基本音の 3 ビン、同時に鳴る音が同じビンを
  共有するときは音数で割り、音の最初の 1 秒のピーク)。velocity は 95 パーセンタイルの音を 112、40 dB / decade で 8〜127 に写す。`tracks <wav> -o <dir> [--notes-json F]
  [--dynamics measure|backend]` は検出 (YourMT3+ など、または既存の検出 JSON) から楽器 (program) ごとのトラックの実時間 MIDI `tracks.mid` と `dynamics.json` を書く。
  結果は `results/dynamics_synth.md` (真値あり) と `results/dynamics_dev.md` (ピアノの参照 velocity。Transkun 自身の velocity の方が遥かに良い)。限界: 1 音 1 値なので
  保持音の中の crescendo は表せない、録音全体で基準は 1 つ、スペクトルの違う楽器どうしの音量は dB で比べられない。
- stage 12b (`tracks` の整理、`--instruments "Strings,Reed,Pipe,Brass"` (既定: なし = 全て残す)、`--merge audio|off` (既定 `audio`)): YourMT3+ は 13 の楽器を別々に復号するので、楽器の
  禁止はモデルの中ではできず、検出の後で音を捨てるか移す (`mt/ensemble.py`)。`--instruments` はドラムを捨て、許可楽器の同音高の音と時間が重なる他楽器の音は重複として捨て、残りは
  最寄り (12 半音以内、onset 2 秒以内) の許可楽器の音の楽器で鳴らす (近くになければ音数最大の許可楽器)。`--merge audio` は同じ楽器・音高で 0.3 秒 (12d 以降の既定は 0.05 秒) 以内に続く 2 つの音を、wav 上のその音高の
  レベルが 6 dB 以上落ちていなければ 1 つの保持音にまとめる (窓 4096、hop 256)。順序は 検出 -> 楽器の制限 -> 結合 -> 音量 (12a) -> `tracks.mid`。`notes.json` は検出のまま、書いた音と
  報告は `tracks_notes.json`。`--merge off` で `--instruments` なしなら `tracks.mid` は 12a とバイト一致。結果は `results/ensemble_cleanup.md` (合成音源のみ)。限界: 楽器の制限はヒューリスティックで
  参照に対して検証していない (ピアノと聞いた音は最寄りの許可楽器、多くは弦が弾く)、結合は音量が落ちない本物の連打を合体させうる (合成クリップで 7〜9 %)、実際のオーケストラ録音では未検証。
- stage 12c (`tracks` に `--add-from NAME` / `--add-json FILE` (第 2 の検出器の音を足す)、`--beats NAME` [`--downbeats-from NAME`] / `--beats-json FILE` (テンポ地図)): 足す規則は 1 文で、第 2 検出器の
  音 (onset, 音高の順、ドラムは無視) は、基準集合 (`--instruments` の後の音、足す前に固定) に同じ音高で時間が重なる音があれば既存として飛ばし、なければ 12b と同じ規則 (12 半音以内・onset 2 秒以内で
  onset が最も近い音の楽器、なければ音数最大の楽器) の楽器で追加する (`mt/ensemble.py` の `add_notes`、`added_from: "second"`)。順序は 検出 -> 楽器の制限 -> 追加 -> 結合 -> 音量 -> `tracks.mid`。
  ビートを与えると `tracks.mid` は 480 ticks/拍で全ての拍に `set_tempo` を持つ (拍の間は線形補間、最初と最後の間隔で時間 0 から最後の音の終わりまで拡張; tick 0 は拡張した最初の拍なので、ファイルは録音の時間 0 より最大 1 拍手前から始まり、音は録音の時刻に `offset_seconds` を足した位置で鳴る)、拍子記号はトラッカーの
  ダウンビートから (隣り合うダウンビートの拍数の最頻値、なければ 4/4、最初のダウンビートが小節の途中なら弱起の拍子記号)。曲全体で拍子記号は 1 つで、拍子の変化は検出しない。`--quantize N` はテンポ地図つきの `tracks.mid` の音の始まりと終わりを 1/N 拍に丸める。MuseScore 4 は丸めないこのファイルを「人間の演奏」として読み込み (演奏者の測定: テンポ記号 1 個 (120)・2/4・416 小節、再生 419 s 対 351 s)、全ての音を 16 分音符 (120 ticks) に丸めると 783 個のテンポ記号・3/4・279 小節で読み込むが、12 分音符 (40 ticks) では演奏扱いのまま (テンポ記号 1 個・2/4・413 小節)。楽譜用は `--beats ... --quantize 4`、聞く用はビートなし (実時間) か `--quantize` なし。`tempo.json` に
  要約 (`mt.tracks.tempo_summary`)。オプションなしでは出力は 12b とバイト一致 (`tracks_notes.json` の `clean-up` に `added` が加わるのは新オプション使用時のみ)。結果は `results/ensemble_cleanup.md`
  (合成音源のみ)。却下した案: 手書きのスペクトル解析検出器 (合成 8 クリップで F1 0.483、Basic Pitch 0.755)、第 2 検出器の 1 音が 2 片にまたがるときに結合する規則 (正解が 1,060 から 931 に減った、実装しない)。
  限界: 足した音は第 2 検出器の誤り (主に鳴っている音の倍音) を引き継ぐ、実際のオーケストラ録音に対する参照はない、合成音源では YourMT3+ が弱いので融合が効くかは決められない。
- stage 12d (実際のオーケストラ録音での評価、結合の間隔の決定): PHENICX-Anechoic (Zenodo 840025、CC BY-NC-SA 3.0・非商用・再配布不可。音声と注釈は `data/phenicx/` に置き git には入れない) の 4 抜粋
  (beethoven 20 トラック 191 秒、bruckner 39・87 秒、mahler 30・132 秒、mozart 10・227 秒) を `scripts/make_phenicx.py` で全トラックの単純和 (モノ) とトラック別の参照ノート (楽器セクションごとに 1 つ) にし、
  `scripts/eval_phenicx.py` で検出器と整理の各構成を評価する (同音高で onset が 0.05 秒以内の参照音は 1 つの事象、onset 一致は同音高で 80 ms 以内)。分割は測定前に固定: **開発 = beethoven, bruckner、テスト = mahler, mozart**。
  結果は `results/phenicx_dev.md` / `.json` (開発: 構成表、結合の格子、ペアの統計、規則と選択)、`results/phenicx_choice.json` (選択)、`results/phenicx_test.md` / `.json` (テスト曲を 1 回だけ評価)。
  発見 2 つ: (1) 合成クリップでは Basic Pitch 単独を下回った融合 (YourMT3+ 制限 + Basic Pitch の追加) が、実際のオーケストラ音源では YourMT3+ 単独・Basic Pitch 単独より onset F1 が高い (開発 2 曲の平均 0.639 対 0.607 / 0.546)。
  (2) 0.3 秒の間隔の結合は本物の連打を合体させる (開発 2 曲で、0.3 秒以内に続く同楽器・同音高の融合ノートの組 2,764 のうち 1,778 (64 %) の 2 つ目に参照の onset がある) ので融合の onset F1 を 0.013 下げ、規則 (2) に落ちた。
  格子 (間隔 0.05 / 0.1 / 0.3 秒 x 落ち幅 1.5 / 3 / 4.5 / 6 dB) の開発平均 onset F1 の最大は間隔 0.05 秒・6 dB (0.655、結合なし 0.639、ノート 1 つあたりの断片 1.93 -> 1.66) で、既定の `MERGE_GAP` を 0.3 から 0.05 秒に変えた
  (`mt/ensemble.py`。12b の合成クリップの結果は 0.3 秒のままで、`scripts/eval_ensemble_cleanup.py` は 0.3 を明示する)。限界: 無響室録音の単純和 (ホールも残響もない) の 4 抜粋で、演奏会の録音ではない、
  参照は楽器セクションごとに 1 音、2 つの検出器がこのデータを学習で見たかは確認していない。
- stage 12e (MIDI を MIDI の時刻どおりに鳴らす `render`、弦の 5 声への分割 `--split-strings`): MuseScore は MIDI を楽譜にしてから演奏する (12c で測った「人間の演奏」取り込み) ので、鳴る位置が 0.7 - 1.2 秒遅れ、音がにじみ、
  録音とのラウドネス曲線の相関は 0.581 だった。macOS 内蔵の General MIDI シンセサイザー (`tools/render_midi.swift`、オフライン、MIDI の時刻どおり) で同じ MIDI を鳴らすと相関 0.935。
  `python -m mt.cli render in.mid -o out.wav|out.mp3` と `tracks --render` (`tracks.wav`、ffmpeg があれば `tracks.mp3`) で使う。macOS 専用 (`swiftc` で `out/tools/render_midi` を初回に作る)。音源は Apple のシステムの
  サウンドバンクで、どこにもコピーしない (読み込むだけ)。`--split-strings ensemble|solo` は `Strings` の音を Violin I / Violin II / Viola / Cello / Contrabass の 5 声に分ける (`mt/ensemble.py` の `split_strings`、
  結合の後・音量の前)。規則は 2 文: 0.05 秒以内に続く onset を 1 つの塊として高い音から順に、声の番号が増える向きだけで音域外 100 + 直前の音高 (その声が 2 秒以内に鳴っていたとき、なければ中心) との距離 + 中心との距離 x 0.25 の
  合計が最小になる割り当てを動的計画法で選び、各声は直前に鳴らした音高を覚える。`ensemble` はプログラム 48 のまま (聞く用: 全声を弦楽合奏の音色で鳴らすと録音との長時間スペクトルの 24 帯域平均絶対差 1.7 dB、独奏の音色では 6.1 dB)、
  `solo` は各声に独奏楽器 (40 / 40 / 41 / 42 / 43、楽譜用) を付ける。トラックは (プログラム, ドラム, 楽器名) ごと、`--split-strings` のときは楽譜順 (Pipe, Reed, Brass, Chromatic Percussion, その他, Violin I, Violin II, Viola, Cello, Contrabass, ドラム)。
  PHENICX-Anechoic の開発 2 曲で測った正しい楽器の割合 (参照は violin / viola / cello / doublebass の 4 クラスで、2 つのヴァイオリン声は violin): 参照の弦のノートに音域だけ 0.648 (2,127 / 3,281)、音域 + 連続性 0.729 (2,392 / 3,281)
  (連続性のある方を規則にした)、検出した弦のノート (選んだ構成) のうち参照の弦の onset にあるもの 2,213 で、声のクラスがその音を鳴らしている楽器に含まれる割合 0.708 (1,566)。結果は `results/phenicx_split_dev.md` / `.json`、
  テスト 2 曲 (1 回だけ) は `results/phenicx_split_test.md` / `.json`。限界: 参照は第 1・第 2 ヴァイオリンを区別しないのでその分割は検証していない、弦楽器の音域は重なるので音域と連続性では確実には分けられない、無響室録音の単純和。
  使い分け: 聞くなら `tracks --split-strings ensemble --render`、楽譜を読むなら `--beats ... --quantize 4 --split-strings solo`。オプションなしでは出力は 12d とバイト一致 (録音で確認)。
- 曲ごとの保留 fold は `beat_backends/beat_this/asap_folds.json` (導出は `beat_backends/beat_this/NOTES.md`)。

# 作曲ハーネス (compose/)

採譜の逆向きパイプライン: メモ → スタイル固定 → DSL → **検証器** → 譜面/MIDI/動画/投稿パック。
正本は専用 DSL (YAML/JSON)。LLM に MusicXML を直接書かせず、DSL を出させて機械検証してから譜面化する。

## フロー

```bash
# 1. 入力メモ (固定形式1枚: 気分/刺さった一言/場面/NGワード)
.venv/bin/python -m compose.cli new <slug>
#   -> songs/<date>-<slug>/memo.md を記入

# 2. スタイル固定 (key/BPM/コード進行/音域/構成をプリセットから)
.venv/bin/python -m compose.cli styles               # 一覧
.venv/bin/python -m compose.cli styles --memo <song_dir>/memo.md  # 気分から推薦

# 3a. LLM に書かせる: 生成指示シートを出力して食わせる
.venv/bin/python -m compose.cli prompt <song_dir> [--style ballad]

# 3b. またはルールベースの骨組みを生成 (スモーク・叩き台用)
.venv/bin/python -m compose.cli draft <song_dir> [--style ballad] [--seed N]

# 4. 検証器 (肝): 拍数/音域/強拍-コード/1音節1音符 を機械チェック
.venv/bin/python -m compose.cli check <song_dir> [--fix]   # --fix で自動修正して保存

# 5. 譜面化: DSL -> notes.json / out.mid / out.musicxml / song.wav / song.meta.json
.venv/bin/python -m compose.cli build <song_dir>

# 6. 歌詞型 (サビ→Aメロの順、文字数と韻だけチェック)
.venv/bin/python -m compose.cli lyrics-init <song_dir>
.venv/bin/python -m compose.cli lyrics-check <song_dir>/lyrics.md [--range 4 16]

# 7. 動画化: 背景+波形+歌詞テロップを ffmpeg で自動合成 (編集ソフト不要)
.venv/bin/python -m compose.cli video <song_dir> [--bg image.png|loop.mp4]

# 8. 投稿パック + 台帳
.venv/bin/python -m compose.cli pack <song_dir>                      # title/description/tags/thumbnail
.venv/bin/python -m compose.cli post <song_dir> --url <URL>          # 投稿を記録
.venv/bin/python -m compose.cli stats <song_dir> --views N --retention P
.venv/bin/python -m compose.cli feedback                             # 次回への示唆
```

## DSL (正本)

`song.yaml` — 小節=コード+音符列 (音高・拍長・歌詞1音節):

```yaml
key: "C major"
bpm: 72
time: "4/4"
vocal_range: [55, 79]          # 歌える範囲 (MIDI)
sections:
  - {name: intro, bars: 2}
  - {name: sabi, bars: 8}
bars:
  - chord: "C"
    notes:
      - {pitch: "E4", len: 1.0, lyric: "き"}   # pitch: 音名 or MIDI値
      - {rest: true, len: 0.5}
      - {pitch: "G4", len: "1/2", lyric: "み"} # len: 拍数 (4分=1.0)
```

## 検証ルール (compose/validate.py)

| ルール | 内容 | --fix |
|---|---|---|
| BAR_LEN | 小節の len 合計 == 拍子 | 不足→休符追加 / 超過→末尾切詰 |
| RANGE | メロディが vocal_range 内 | ±12 移動 |
| STRONG_BEAT | 1・3拍目の音がコードトーン | 最近傍コードトーンへ |
| MORA | 1音符=1モーラ (「きょう」=3) | 音符を等分割 |
| BARS_COUNT | 小節数 == sections 合計 | - |
| SCALE | スケール外音 (半音は warn) | - |

歌詞が音符に紐付くので、テロップのタイミングは実際の音符 onset から自動計算される。

## 出力物 (songs/<date>-<slug>/)

| ファイル | 内容 |
|---|---|
| song.yaml / song.json | DSL 正本 |
| notes.json | 採譜スキーマの音符列 (mt/schema) |
| out.mid / out.musicxml | MIDI / MusicXML (MuseScore で開ける) |
| song.wav | 簡易シンセの試聴音源 |
| song.meta.json | bpm/key/セクション境界/音符数 |
| video.mp4 | 1080p テロップ動画 |
| pack/ | title/description/tags/thumbnail |

`songs/` と `ledger.jsonl` は gitignore。SynthV/NEUTRINO には out.mid + lyrics を手で流す。
譜面スクロール動画は MuseScore/LilyPond 導入後の拡張。

---

**Sponsor:** If this project is useful to you, consider [sponsoring @eightman999](https://github.com/sponsors/eightman999).
