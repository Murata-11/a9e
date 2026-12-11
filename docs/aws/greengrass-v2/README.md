# AWS IoT Greengrass V2 のナレッジ

## 基本構成

- [Greengrass V2 の全体構成と通信経路](fundamentals/architecture.md) — AWS IoT Core、Greengrass クラウドサービス、コアデバイス、クライアントデバイスの役割と A9E での構成選択。
- [Nucleus と Nucleus Lite の選定](fundamentals/runtime-selection.md) — 機能・OS・IPC の互換性と A9E でのランタイム選定。
- [A9E・ABOS での実行要件](fundamentals/a9e-requirements.md) — OS・CPU・ランタイム・容量・コンポーネントのリソース制限を照合し、導入前の確認項目を整理。

## 導入・登録

- [コアデバイスのプロビジョニング方式を選ぶ](core-device/provisioning-options.md) — 自動・手動・フリート・カスタムの権限、入力、登録主体を比較し、単台と量産の導入方法を選ぶ。
- [Greengrass V2 コアデバイスを 1 台登録する](core-device/single-device.md) — Linux 向けの自動プロビジョニングで使う認証情報、引数、リソースと A9E での確認箇所。
- [量産時の個体識別とフリート登録](core-device/fleet-provisioning.md) — Linux 向けのクレーム認証、登録テンプレート、端末ごとの入力と証明書の確認箇所。
- [サービス起動と設定の永続化](core-device/service-and-persistence.md) — Linux の起動方式と運用条件、ABOS の再起動・更新をまたぐ設定・鍵・データの保存先。

## セキュリティ

- [コアデバイスの X.509 証明書と AWS IoT ポリシー](security/device-identity.md) — モノと証明書の関連付け、証明書の状態、操作ごとの許可、A9E 1 台の確認例。
- [IAM ロールとトークン交換](security/iam-token-exchange.md) — 一時認証情報の取得経路、IoT と IAM の設定箇所、S3 オブジェクト一つに絞る A9E の設計例。
- [Greengrass V2 の通信先、ポート、ネットワークプロキシ](security/connectivity.md) — 標準接続・443・承認済みプロキシの条件、機能別の送信先、管理下のネットワークに設置する A9E の例。
- [秘密鍵・証明書の保管、交換、失効](security/certificate-management.md) — ファイルと HSM の保管方式、プライベート CA の条件、運用中の A9E の証明書交換例。

## コンポーネント

- [レシピとライフサイクル](components/recipe-lifecycle.md) — レシピの構造、マニフェストの照合と優先順、実行・終了・回復の処理、A9E を想定した選択例。

- [バージョン・依存関係・対象プラットフォーム](components/versions-and-platforms.md) — SemVer の範囲、候補版の解決、マニフェストの優先順、A9E と別の機器での選択例。

- [成果物の S3 配置と取得権限](components/artifacts.md) — 公開・取得の主体、レシピの URI、ダイジェスト、展開とファイル権限、A9E の確認箇所。

- [コンポーネント設定の既定値・更新・リセット](components/configuration.md) — レシピ既定値と既存設定を起点とするリセット・マージの順序、配列と JSON Pointer の制約、A9E の部分更新例。

- [コンポーネントの実行ユーザーと Docker](components/runtime-permissions.md) — 実行ユーザーとグループ、成果物のファイル権限、Docker の取得・認証・実行要件と A9E の比較例。

- [コンポーネントの作成、ローカルデプロイ、AWS への公開](components/develop-and-publish.md) — GDK CLI と手動方式の入力・出力、Hello World のログと公開版の確認箇所。

## コンポーネント間通信・クラウド連携

- [ローカル IPC と AWS IoT Core MQTT](integration/ipc-and-mqtt.md) — IPC の接続方法と SDK、ローカル Pub/Sub と MQTT プロキシの操作・認可・QoS、A9E の設計例。
- [ローカル IoT デバイス連携](integration/local-iot-devices.md) — コアへの関連付けと認証、オフライン再接続の条件、ローカル MQTT・IPC・クラウド中継の経路と設定例。
- [デバイスシャドウとクラウド同期](integration/device-shadows.md) — ローカル操作、名前付き／クラシックの選択、同期の対象と方向、権限・競合規則と A9E の設計例。
- [データのバッファリングと Stream Manager](integration/stream-manager.md) — ローカル保持の上限と期間、クラウド送信先ごとの設定と権限、回線断と再試行を見込んだ A9E の容量算定例。

## 遠隔デプロイ

- [配布先とモノグループの重複](deployment/targets.md) — モノ・モノグループ・サブデプロイの指定、所属変更、要求版と設定が重なるときの判断。
- [展開速度・中止条件・タイムアウト](deployment/rollout-policies.md) — ジョブ設定の原典例と入力対応、少数の A9E から配布を拡大する判断。

- [オフライン端末への配布と再接続](deployment/offline-devices.md) — 継続配布、端末単位の実行状態、配布待ちと失敗の判断。
- [配布失敗時のロールバック・中止・再配布](deployment/failure-and-recovery.md) — 端末単位の失敗処理と配布を止める操作の違い、同一ターゲットの改訂、ABOS の復旧との切り分け。

## 運用・保守

- [配布状態・コンポーネント状態・ヘルスとイベント](operations/status-and-events.md) — 配布受付、端末適用、実稼働の確認先と EventBridge 通知。
- [Greengrass V2 のログと CloudWatch Logs](operations/logging-and-monitoring.md) — Nucleus・コンポーネント・サービスのログ取得先、遠隔収集の設定と A9E での確認順。
- [Nucleus とコンポーネントの更新・保守](operations/updates.md) — Core OTA の前提と停止の影響、版の指定、更新通知と延期、A9E の更新前後の確認。

- [接続・認証・成果物取得・起動の障害切り分け](operations/troubleshooting.md) — エラーごとの確認先と対処、クラウドのジョブと A9E のログを照合する例。

[デベロッパーガイドの原典索引](guide-index.md) ｜ [共通用語辞書](../../glossary.md#aws-iot-greengrass-v2) ｜ [リポジトリの目次](../../../README.md)
