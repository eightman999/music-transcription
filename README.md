![Banner](./.github/banner.svg)

# 音声採譜プログラム Phase 1a: 検出部の比較と選定

## 概要

WAV音声を入力し、音符イベント (pitch/onset/offset/velocity) を検出するバックエンドの比較と評価を行います。

主指標: **onset-only F1** (onset_tolerance=0.05, offset_ratio=None)

## 📖 詳細ドキュメント / Full documentation

この README は要約版です。詳細仕様・履歴・実験記録などの全文は [docs/README-full.md](docs/README-full.md) に移動しました。

- [概要](docs/README-full.md#概要)
- [環境](docs/README-full.md#環境)
- [セットアップ](docs/README-full.md#セットアップ)
- [データセットの再構築](docs/README-full.md#データセットの再構築)
- [サマリー生成](docs/README-full.md#サマリー生成)
- [評価結果](docs/README-full.md#評価結果)
- [キャッシュ](docs/README-full.md#キャッシュ)
- [オフセットの基準 (2 通り)](docs/README-full.md#オフセットの基準-2-通り)
- [テスト](docs/README-full.md#テスト)
- [ディレクトリ構造](docs/README-full.md#ディレクトリ構造)
- [注意事項](docs/README-full.md#注意事項)
- [採用決定](docs/README-full.md#採用決定)
- [開発セットとテストセット](docs/README-full.md#開発セットとテストセット)
- [フロー](docs/README-full.md#フロー)
- [DSL (正本)](docs/README-full.md#dsl-正本)
- [検証ルール (compose/validate.py)](docs/README-full.md#検証ルール-composevalidatepy)
- [出力物 (songs/<date>-<slug>/)](docs/README-full.md#出力物-songsdate-slug)

---

**Sponsor:** If this project is useful to you, consider [sponsoring @eightman999](https://github.com/sponsors/eightman999).
