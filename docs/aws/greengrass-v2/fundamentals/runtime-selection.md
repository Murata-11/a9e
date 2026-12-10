# Greengrass Nucleus と Nucleus Lite の選定

原典は『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の章「とは AWS IoT Greengrass」です。「Greengrass 機能の互換性」と「nucleus AWS IoT Greengrass ランタイムの選択」を本文 pp. 7–18（PDF 31–42 ページ）から収録しています。[リポジトリ内の原典 PDF](../../../../greengrass-v2-developer-guide.pdf#page=31) ｜ [AWS 公式 PDF](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-v2-developer-guide.pdf) ｜ [原典索引](../guide-index.md)

Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. All rights reserved. [AWS Site Terms](https://aws.amazon.com/terms/) に基づき、以下の原典収録部を [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) で掲載します。ページヘッダーとフッターを本文ページへのリンクに置き換え、改行・組版上の空白・見出し・箇条書きを Markdown 用に整えました。表の改ページで分かれた行を結合し、繰り返しの列見出しと可否アイコンを省き、セルの原文とリンクを保持しています。対象範囲には再現対象の図はありません。

## Greengrass 機能の互換性

[本文 pp. 7–15](../../../../greengrass-v2-developer-guide.pdf#page=31)

AWS IoT Greengrass は、さまざまなオペレーティングシステムを実行するデバイスをサポートしています。一部の機能は、特定のオペレーティングシステムでのみサポートされています。次の表を使用して、サポートされている各オペレーティングシステムで利用できる機能を確認してください。サポートされているオペレーティングシステム、要件、Greengrass コアデバイスの設定方法の詳細については、「[AWS IoT Greengrass コアデバイスのセットアップ](../../../../greengrass-v2-developer-guide.pdf#page=303)」を参照してください。

### メッセージング

[本文 pp. 7–8](../../../../greengrass-v2-developer-guide.pdf#page=31)

| 機能 | Linux | Windows | Greengrass Nucleus Lite (Linux) |
| --- | --- | --- | --- |
| AWS IoT と コンポーネント間の MQTT メッセージの交換 | はい | はい | はい (MQTT5 拡張機能を除く) |
| コンポーネント間でローカルのパブリッシュ/サブスクライブメッセージ交換 | はい | はい | はい |
| MQTT 経由でローカル IoT デバイスとやり取りする | はい | はい | いいえ |
| Modbus-RTU コンポーネントを使用して、ローカル Modbus-RTU デバイスとやり取り | はい | いいえ | いいえ |

### セキュリティ

[本文 pp. 8–9](../../../../greengrass-v2-developer-guide.pdf#page=32)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| デバイス認証と認可で接続を保護 | はい | はい | はい |
| から暗号化された安全なシークレットをデプロイしてアクセスする AWS Secrets Manager | はい | はい | いいえ |
| ハードウェアセキュリティモジュール (HSM) を使用して、デバイスのプライベートキーと証明書を安全に保管 | はい | いいえ | [あり](../../../../greengrass-v2-developer-guide.pdf#page=588) |
| を使用したコアデバイスの監査 AWS IoT Device Defender | はい | はい | いいえ |
| AWS 認証情報を使用して AWS サービスとやり取りする | はい | はい | はい |

### インストール

[本文 pp. 9–10](../../../../greengrass-v2-developer-guide.pdf#page=33)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| 自動プロビジョニング AWS IoT Greengrass を使用して をインストールする | はい | はい | いいえ |
| 手動プロビジョニング AWS IoT Greengrass による のインストール | はい | はい | はい |
| AWS IoT フリートプロビジョニング AWS IoT Greengrass を使用して をインストールする | はい | はい | はい |
| カスタムプロビジョニング AWS IoT Greengrass を使用して をインストールする | [あり](https://docs.aws.amazon.com/greengrass/v2/developerguide/custom-provisioning.html) | [あり](https://docs.aws.amazon.com/greengrass/v2/developerguide/custom-provisioning.html) | はい |
| 構築済みの AWS IoT Greengrass Docker イメージを使用して Docker コンテナで を実行する | はい | いいえ | いいえ |

> [!NOTE]
> AWS IoT Greengrass は、systemd 対応の Docker コンテナにインストールして実行できます。

### リモートメンテナンスと更新

[本文 p. 10](../../../../greengrass-v2-developer-guide.pdf#page=34)

| 機能 | Linux | Windows | Greengass lite (Linux) |
| --- | --- | --- | --- |
| 安全な無線通信 (OTA) ソフトウェア更新の実行 | はい | はい | はい |
| を使用してコアデバイスを管理する AWS Systems Manager | はい | いいえ | いいえ |
| AWS IoT セキュアトンネリングを使用してコアデバイスに接続する | はい | いいえ | はい |

### 機械学習

[本文 pp. 10–11](../../../../greengrass-v2-developer-guide.pdf#page=34)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| Amazon SageMaker AI Edge Manager を使用して機械学習の推論を実行する | はい | はい | いいえ |
| Amazon Lookout for Vision を使用して機械学習推論を実行する | はい | いいえ | いいえ |
| DLR を使用して機械学習の推論を実行 | はい | はい | いいえ |
| TensorFlow を使用して機械学習の推論を実行 | はい | はい | いいえ |

### コンポーネント機能

[本文 pp. 11–13](../../../../greengrass-v2-developer-guide.pdf#page=35)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| Lambda 関数のデプロイと呼び出し | はい | いいえ | いいえ |
| コンポーネントで Docker コンテナを実行 | はい | はい | はい |
| ストリームマネージャーを使用して大量のデータストリームを処理とエクスポート | はい | はい | はい |
| ライフサイクルスクリプトでコンポーネントのライフサイクルを管理する | はい | はい | はい |
| デバイスシャドウとやり取り | はい | はい | いいえ |
| Amazon CloudWatch Logs にログをアップロード | はい | はい | はい |
| CloudWatch メトリクスコンポーネントを使用して Amazon CloudWatch メトリクスにデータをアップロード | はい | はい | はい |
| Amazon SNS コンポーネントを使用して Amazon Simple Notification Service にメッセージをパブリッシュ | はい | いいえ | いいえ |
| ストリームマネージャーを使用して Amazon Kinesis Data Streams 配信ストリームにデータを発行する | はい | はい | はい |
| Data Firehose コンポーネントを使用して Amazon Data Firehose 配信ストリームにデータを公開 | はい | いいえ | いいえ |
| リアルタイムシステムのテレメトリメトリクスを収集して対応する | はい | はい | いいえ |
| コンポーネントプロセスのシステムリソース制限を設定 | はい | いいえ | いいえ |
| コンポーネントプロセスを一時停止と再開 | はい | いいえ | いいえ |
| AWS IoT SiteWise コンポーネント AWS IoT SiteWise を使用して と統合する | はい | はい | いいえ |
| Kinesis Video Streams コンポーネントのエッジコネクタを使用して Amazon Kinesis Video Streams にビデオストリームをパブリッシュ | はい | いいえ | いいえ |

### コンポーネントの開発

[本文 p. 14](../../../../greengrass-v2-developer-guide.pdf#page=38)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| コアデバイスにローカルでコンポーネントを開発 | はい | はい | はい |
| CLI AWS IoT Greengrass を使用してコアデバイスを操作する | はい | はい | いいえ |
| ローカルデバッグコンソールを使用してコアデバイスとやり取り | はい | はい | いいえ |
| カスタム AWS IoT Greengrass コンポーネントでコンポーネント SDK を使用する | はい | はい | はい |
| カスタムコンポーネントで AWS IoT Device SDK for Python を使用する | はい | はい | はい |
| カスタムコンポーネントで AWS IoT Device SDK for C++ を使用する | はい | はい | はい |
| カスタムコンポーネントで AWS IoT Device SDK for Java を使用する | はい | はい | はい |

### デバイス証明書

[本文 p. 15](../../../../greengrass-v2-developer-guide.pdf#page=39)

| 機能 | Linux | Windows | Greengrass lite (Linux) |
| --- | --- | --- | --- |
| AWS IoT Device Tester AWS IoT Greengrass V2 で を使用して IoT デバイスを検証する | はい | はい | いいえ |

## nucleus AWS IoT Greengrass ランタイムの選択

[本文 pp. 15–18](../../../../greengrass-v2-developer-guide.pdf#page=39)

バージョン 2.14.0 以降、 は nucleus と呼ばれる実行可能ファイルであるデバイスランタイムの 2 つの代替実装 AWS IoT Greengrass を提供します。実装には違いがありますが、どちらのランタイムも AWS IoT Greengrass サービスと APIsと互換性があり、Greengrass SDK を使用して が提供するコンポーネントをデプロイ AWS したり、カスタムコンポーネントを開発したりできます。必要に応じて、同じフリート内のいずれかのタイプの nucleus を使用してデバイスを混在させることもできます。

ただし、必要な移植性または特定のメモリ節約の利点を実現するには、Greengrass デバイスにデプロイする nucleus が、 AWS IoT ソリューションの開発を加速するために使用する予定のコンポーネントと互換性があることを確認することが重要です。コンポーネントの互換性の詳細については、「[Components](https://docs.aws.amazon.com/greengrass/v2/developerguide/public-components.html)」を参照してください。

最終的に、Greengrass の 2 つのランタイムオプションのどちらを選択するかは、特定のユースケース、デバイスの制約、機能要件、およびオペレーティングシステムによって異なります。

### Greengrass nucleus

[本文 pp. 15–16](../../../../greengrass-v2-developer-guide.pdf#page=39)

AWS IoT Greengrass nucleus はフル機能のランタイムであり、より多くのコンピューティングリソースを持つゲートウェイ、サーバー、エッジデバイスなど、 AWS IoT Greengrass 幅広いデバイスで を実行できます。以下の場合は、Greengrass nucleus の選択を検討してください。

- **コンピューティングリソース:** デバイスには、128 MB を超える RAM や比較的強力なプロセッサ (1 GHz クロック以上など) などの十分なコンピューティングリソースがあります。
- **完全な OS サポートが必要です。** Greengrass nucleus は、最も幅広いオペレーティングシステム (ほとんどの Linux ディストリビューションと Windows を含む) をサポートしています。
- **コンポーネントの互換性:** Greengrass nucleus は、サービスチームやパートナーが公開した AWS IoT 既存のコンポーネントとの完全な互換性を提供します。

### Greengrass nucleus lite

[本文 p. 16](../../../../greengrass-v2-developer-guide.pdf#page=40)

AWS IoT Greengrass nucleus lite は、 AWS IoT Greengrass リソースに制約のあるデバイスで を実行できるようにする軽量のオープンソースランタイムです。これは、スマートホームハブ、スマートエネルギーメーター、スマート車両、エッジ AI、ロボットなど、大規模な用途向けの低コストのシングルボードコンピュータに役立ちます。デバイスが以下の場合は、Greengrass nucleus lite を選択することを検討してください。

- **リソース制約:** RAM メモリが 512 MB 以下、ストレージ (FLASH) スペースが限られている、プロセッサが低パフォーマンス (1 GHz 未満) であるなど、デバイスのリソースが限られている。
- **依存関係の制限:** デバイスベンダーソフトウェアプラットフォームは、Java または Greengrass nucleus に必要な特定の JVM をサポートしていません。
- **オペレーティングシステム:** デバイスが systemd をサポートする Linux のディストリビューションを実行している (例: Ubuntu、Yocto)。

#### Greengrass nucleus lite の現在の制限事項

[本文 pp. 16–18](../../../../greengrass-v2-developer-guide.pdf#page=40)

Greengrass nucleus lite ランタイムは、Greengrass nucleus で使用できる機能のサブセットを提供します。

AWS IoT Greengrass IPC (プロセス間通信) メカニズムにより、コンポーネントは Greengrass nucleus と通信できます。Nucleus の軽量バージョンでは、以下のサブセットがサポートされています。

| 機能 | 可用性 |
| --- | --- |
| `SubscribeToTopic` | 使用可能 |
| `PublishToTopic` | 使用可能 |
| `PublishToIoTCore` | 使用可能 |
| `SubscribeToIoTCore` | 使用可能 |
| `UpdateState` | 現在利用できません |
| `SubscribeToComponentUpdates` | 現在利用できません |
| `DeferComponentUpdate` | 現在利用できません |
| `GetConfiguration` | 使用可能 |
| `UpdateConfiguration` | 使用可能 |
| `SubscribeToConfigurationUpdate` | 使用可能 |
| `SubscribeToValidateConfigurationUpdates` | 現在利用できません。 |
| `SendConfigurationValidityReport` | 現在利用できません。 |
| `GetSecretValue` | 現在利用できません。 |
| `PutComponentMetric` | 現在利用できません |
| `GetComponentDetails` | 現在利用できません |
| `RestartComponent` | 現在利用できません |
| `StopComponent` | 現在利用できません |
| `CreateLocalDeployment` | 使用可能 |
| `CancelLocalDeployment` | 現在利用できません |
| `GetLocalDeploymentStatus` | 現在利用できません |
| `ListLocalDeployments` | 現在利用できません |
| `ListComponents` | 現在利用できません |
| `ValidateAuthorizationToken` | 使用可能 |
| `CreateDebugPassword` | 現在利用できません |
| `PauseComponent` | 現在利用できません |
| `ResumeComponent` | 現在利用できません |
| `GetThingShadow` | 現在利用できません |
| `UpdateThingShadow` | 現在利用できません |
| `DeleteThingShadow` | 現在利用できません |
| `ListNamedShadowsForThing` | 現在利用できません |
| `SubscribeToCertificateUpdates` | 現在利用できません |
| `VerifyClientDeviceIdentity` | 現在利用できません |
| `GetClientDeviceAuthToken` | 現在利用できません |
| `AuthorizeClientDeviceAction` | 現在利用できません |

## A9E向け設計補足

必須機能を互換性表で絞り込み、使うコンポーネントのバージョンと依存関係、実行時に使う IPC 操作を確認します。原典の RAM とクロックの値は選定の目安です。両方の候補に当てはまる RAM 範囲では、利用できる OS と必須機能、アプリケーションを含めたメモリ・ストレージの予算で判断します。

| A9E で想定するシナリオ | 候補と判断 | 原典の根拠 | A9E 固有の未確定条件 |
| --- | --- | --- | --- |
| メモリやフラッシュの余裕が少なく、AWS IoT Core への MQTT とローカル Pub/Sub、OTA が必要 | Nucleus Lite が候補。systemd 対応 Linux が前提。MQTT5 拡張機能に依存する場合は候補から外す。設定の取得や更新が必要なら、使う IPC 操作を個別に照合する。 | [メッセージング](#メッセージング)（pp. 7–8）、[リモートメンテナンスと更新](#リモートメンテナンスと更新)（p. 10）、[Greengrass nucleus lite](#greengrass-nucleus-lite)（pp. 16–18） | 型番・ABOS バージョン、ホストとコンテナのどちらにランタイムを置くか、配置先の systemd と対象 CPU 向け配布物、空き RAM・フラッシュ、MQTT と IPC の利用機能。 |
| ローカル IoT デバイスを MQTT でつなぐ、Modbus-RTU コンポーネントを使う、または Greengrass 上で Lambda 関数を呼び出す | ローカル MQTT は Nucleus の Linux または Windows が候補。Modbus-RTU と Lambda は表上 Nucleus の Linux のみが候補。 | [メッセージング](#メッセージング)（pp. 7–8）、[コンポーネント機能](#コンポーネント機能)（pp. 11–13）、[Greengrass nucleus](#greengrass-nucleus)（pp. 15–16） | ローカル機器と使用する通信方式・ポート、JVM を含む実行環境、対象コンポーネントのバージョンと依存関係。 |
| 既存フリートに Lite を加え、リモートからの更新と保守を続ける | 同一フリートで両方を混在できる。OTA と AWS IoT セキュアトンネリングは両方の Linux 候補で対応。AWS Systems Manager によるコア管理が必須なら表上 Nucleus の Linux が候補。 | [ランタイムの選択](#nucleus-aws-iot-greengrass-ランタイムの選択)（p. 15）、[リモートメンテナンスと更新](#リモートメンテナンスと更新)（p. 10） | 各端末の必須保守経路、ネットワーク条件、ランタイムごとの配布対象とコンポーネント構成。 |
| コンテナを利用する | コア自体を起動する構築済み Docker イメージは表上 Nucleus の Linux のみ。コンテナ内へのコア導入には原典の systemd 注記を参照する。コンポーネントから Docker コンテナを実行する機能は表の3列すべてで対応。 | [インストール](#インストール)（pp. 9–10）、[コンポーネント機能](#コンポーネント機能)（p. 11） | コアとアプリの配置先、配置先の systemd・Docker の可用性、A9E の ABOS で採用するコンテナと起動方式。 |

[分類別目次](../README.md) ｜ [全体構成と通信経路](architecture.md) ｜ [用語辞書](../../../glossary.md#aws-iot-greengrass-v2)
