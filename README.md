# Armadillo A9E 技術ナレッジ

Armadillo A9E にソフトウェアを組み込み、現地に設置して AWS から運用するための技術情報を蓄積するリポジトリです。Greengrass V2 の情報は、[同梱の開発者ガイドのMarkdown版](docs/aws/greengrass-v2/README.md)から参照できます。

## 構成の前提

- **Armadillo A9E** は組み込みソフトウェアを動かす機器です。本体の OS・ファームウェア、起動時の設定、ネットワーク構成もこのリポジトリで扱います。
- **AWS IoT Greengrass V2** は遠隔デプロイに使います。ソフトウェアをコンポーネントとして管理し、レシピで依存関係や起動方法を定義します。デプロイ先にはコアデバイスに対応する AWS IoT のモノや、モノのグループを指定できます。
- **AWS IoT Secure Tunneling** は遠隔操作・保守に使います。トンネル経由で A9E 上の SSH などのサービスに接続します。トンネルへのアクセス権限と、接続先サービスでの認証はそれぞれ設定します。

## ナレッジの索引

| 分野 | 蓄積する内容 |
| --- | --- |
| A9E 本体 | 型番ごとの資料、OS・ファームウェア、初期設定、時刻同期、設定の保存方法、自動起動 |
| ネットワーク | 接続方式、DHCP・固定 IP、DNS、プロキシ、ファイアウォール、[Greengrass V2 の通信先・ポート・プロキシ](docs/aws/greengrass-v2/security/connectivity.md) |
| [AWS IoT の構成](docs/aws/greengrass-v2/README.md) | [Greengrass V2 の全体構成と通信経路](docs/aws/greengrass-v2/fundamentals/architecture.md)、[Nucleus と Nucleus Lite の選定](docs/aws/greengrass-v2/fundamentals/runtime-selection.md)、[Greengrass コアデバイスの実行要件](docs/aws/greengrass-v2/fundamentals/a9e-requirements.md)、[原典索引](docs/aws/greengrass-v2/guide-index.md)、リージョン、モノ・モノグループ、[デバイス証明書と IoT ポリシー](docs/aws/greengrass-v2/security/device-identity.md)、[IAM ロールとトークン交換](docs/aws/greengrass-v2/security/iam-token-exchange.md)、[プライベート CA とハードウェアセキュリティ統合](docs/aws/greengrass-v2/security/certificate-management.md)、[コアデバイスのプロビジョニング方式](docs/aws/greengrass-v2/core-device/provisioning-options.md)、[コアデバイスの単台登録](docs/aws/greengrass-v2/core-device/single-device.md)、[量産時の個体識別とフリート登録](docs/aws/greengrass-v2/core-device/fleet-provisioning.md)、[Core ソフトウェアの実行とサービス設定](docs/aws/greengrass-v2/core-device/service-and-persistence.md) |
| ソフトウェアの組み込み | [ローカル IPC と AWS IoT Core MQTT](docs/aws/greengrass-v2/integration/ipc-and-mqtt.md)、[デバイスシャドウとクラウド同期](docs/aws/greengrass-v2/integration/device-shadows.md)、[ローカル IoT デバイス連携](docs/aws/greengrass-v2/integration/local-iot-devices.md)、[データのバッファリングと Stream Manager](docs/aws/greengrass-v2/integration/stream-manager.md)、ビルド対象のアーキテクチャ、ランタイム、依存関係、設定ファイル、データの保存先 |
| Greengrass V2 による配布 | [コンポーネントのレシピとライフサイクル](docs/aws/greengrass-v2/components/recipe-lifecycle.md)、[成果物の S3 配置と取得権限](docs/aws/greengrass-v2/components/artifacts.md)、[バージョン・依存関係・対象プラットフォーム](docs/aws/greengrass-v2/components/versions-and-platforms.md)、[コンポーネントの作成、ローカルデプロイ、AWS への公開](docs/aws/greengrass-v2/components/develop-and-publish.md)、[コンポーネントの実行ユーザーと Docker](docs/aws/greengrass-v2/components/runtime-permissions.md)、[配布先とモノグループの重複](docs/aws/greengrass-v2/deployment/targets.md)、[展開速度・中止条件・タイムアウト](docs/aws/greengrass-v2/deployment/rollout-policies.md)、[オフライン端末への配布と再接続](docs/aws/greengrass-v2/deployment/offline-devices.md)、[コンポーネント設定の既定値・更新・リセット](docs/aws/greengrass-v2/components/configuration.md)、[配布失敗時のロールバック・中止・再配布](docs/aws/greengrass-v2/deployment/failure-and-recovery.md) |
| Greengrass V2 の運用・保守 | [配布状態・コンポーネント状態・ヘルスとイベント](docs/aws/greengrass-v2/operations/status-and-events.md)、[Greengrass V2 のログと CloudWatch Logs](docs/aws/greengrass-v2/operations/logging-and-monitoring.md)、[Nucleus とコンポーネントの更新・保守](docs/aws/greengrass-v2/operations/updates.md) |
| Secure Tunneling による遠隔保守 | トンネルとローカルプロキシの役割、接続先サービス、操作者の権限、トンネルの有効期間と終了 |
| トラブルシューティング | [Greengrass V2 の接続・認証・成果物取得・起動の障害切り分け](docs/aws/greengrass-v2/operations/troubleshooting.md)、本体のログの参照先と現地での復旧方法 |

## ナレッジの書き方

- 設定項目や手順には、用途と、設定を変えると何に影響するかを添える。
- 機種、OS・ファームウェア、Greengrass のバージョン、AWS リージョン、ネットワーク条件に依存する情報は、適用条件を明記する。
- 複数の構成が選べる場合は、選択肢ごとの制約と、採用した構成があればその理由を残す。
- 元にした製品マニュアルや AWS ドキュメントへのリンクを記載する。設定例の秘密鍵、認証情報、トンネルのアクセストークンにはプレースホルダーを使う。

## 検索スキルを別のリポジトリに配置する

このリポジトリのルートで、現在のコミットから配布用ZIPを作成します。ビルドにはGitとPython 3を使います。

```sh
python3 .agents/skills/a9e-greengrass-lookup/scripts/build_bundle.py --output a9e-greengrass-lookup.zip
```

配置先のリポジトリルートにZIPを持っていき、次のコマンドで展開します。

```sh
python3 -m zipfile -e a9e-greengrass-lookup.zip .agents/skills
```

```text
.agents/skills/a9e-greengrass-lookup/
├── SKILL.md
├── scripts/search_docs.py
└── knowledge/
    ├── SOURCE_COMMIT
    ├── README.md
    ├── docs/
    ├── armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf
    └── greengrass-v2-developer-guide.pdf
```

配布版の検索は `knowledge/docs/` を参照します。検索結果のパスは配置先のリポジトリルートからの相対パスで、そのまま `read` に渡せます。配置先の `docs/` とは独立しており、配布元のコミットは `knowledge/SOURCE_COMMIT` で確認できます。更新時は、展開した新版のスキルフォルダで旧版をフォルダごと差し替えます。

## 公式資料

- [Armadillo サイト（製品マニュアル・技術情報）](https://armadillo.atmark-techno.com/)
- [AWS IoT Greengrass V2 開発者ガイド](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/what-is-iot-greengrass.html)
- [AWS IoT Secure Tunneling](https://docs.aws.amazon.com/ja_jp/iot/latest/developerguide/secure-tunneling.html)
