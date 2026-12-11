# AWS IoT Greengrass V2 デベロッパーガイド

[原典の章節・全ページの索引](guide-index.md) ｜ [Markdownの収録形式](source/README.md)

## 基本構成

- [AWS IoT Greengrass の仕組みと主な概念](fundamentals/architecture.md)
- [機能互換性と Nucleus ランタイム](fundamentals/runtime-selection.md)
- [コアデバイスの要件とシステムリソース制限](fundamentals/a9e-requirements.md)

## コアデバイスのセットアップ

- [Core の導入とプロビジョニング](core-device/provisioning-options.md)
- [自動リソースプロビジョニング](core-device/single-device.md)
- [フリートプロビジョニング](core-device/fleet-provisioning.md)
- [Core ソフトウェアの実行とサービス設定](core-device/service-and-persistence.md)

## セキュリティ

- [デバイスの認証と認可](security/device-identity.md)
- [トークン交換サービスとコアデバイスの認可](security/iam-token-exchange.md)
- [エンドポイント、ポート、ネットワークプロキシ](security/connectivity.md)
- [プライベート CA とハードウェアセキュリティ統合](security/certificate-management.md)

## コンポーネント

- [コンポーネントのライフサイクルとレシピ](components/recipe-lifecycle.md)
- [プラットフォームとコンポーネントの依存関係](components/versions-and-platforms.md)
- [コンポーネントの成果物と S3 の権限](components/artifacts.md)
- [コンポーネント設定の既定値・更新・リセット](components/configuration.md)
- [コンポーネントの実行ユーザーと Docker コンテナ](components/runtime-permissions.md)
- [コンポーネントの作成、ローカルデプロイ、公開](components/develop-and-publish.md)

## 通信とデータ

- [IPC、ローカル Pub/Sub、AWS IoT Core MQTT](integration/ipc-and-mqtt.md)
- [ローカル IoT デバイスとの通信](integration/local-iot-devices.md)
- [デバイスシャドウと同期](integration/device-shadows.md)
- [Greengrass コアデバイスでのデータストリーム管理](integration/stream-manager.md)

## デプロイ

- [コアデバイス、モノグループ、サブデプロイ](deployment/targets.md)
- [デプロイオプションとジョブ設定](deployment/rollout-policies.md)
- [コアデバイスのデプロイとステータス](deployment/offline-devices.md)
- [失敗時のポリシーとデプロイの改訂・キャンセル](deployment/failure-and-recovery.md)

## 記録、モニタリング、更新

- [デプロイのステータスとヘルス通知](operations/status-and-events.md)
- [ログとモニタリング](operations/logging-and-monitoring.md)
- [Core ソフトウェアの OTA 更新](operations/updates.md)
- [Greengrass V2 のトラブルシューティング](operations/troubleshooting.md)
