# AWS IoT Greengrass V2 のナレッジ

## 基本構成

- [Greengrass V2 の全体構成と通信経路](fundamentals/architecture.md) — AWS IoT Core、Greengrass クラウドサービス、コアデバイス、クライアントデバイスの役割と A9E での構成選択。
- [Nucleus と Nucleus Lite の選定](fundamentals/runtime-selection.md) — 機能・OS・IPC の互換性と A9E でのランタイム選定。
- [A9E・ABOS での実行要件](fundamentals/a9e-requirements.md) — OS・CPU・ランタイム・容量・コンポーネントのリソース制限を照合し、導入前の確認項目を整理。

## セキュリティ

- [コアデバイスの X.509 証明書と AWS IoT ポリシー](security/device-identity.md) — モノと証明書の関連付け、証明書の状態、操作ごとの許可、A9E 1 台の確認例。
- [IAM ロールとトークン交換](security/iam-token-exchange.md) — 一時認証情報の取得経路、IoT と IAM の設定箇所、S3 オブジェクト一つに絞る A9E の設計例。

[デベロッパーガイドの原典索引](guide-index.md) ｜ [共通用語辞書](../../glossary.md#aws-iot-greengrass-v2) ｜ [リポジトリの目次](../../../README.md)
