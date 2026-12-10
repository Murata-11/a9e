# Greengrass V2 の全体構成と通信経路

原典は『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の章「とは AWS IoT Greengrass」です。対象の節は「の AWS IoT Greengrass 仕組み」「の主な概念 AWS IoT Greengrass」「の機能 AWS IoT Greengrass」の本文 pp. 2–6 です。PDF ファイル上では 26–30 ページに当たります。[原典 PDF](../../../../greengrass-v2-developer-guide.pdf#page=26) ｜ [AWS 公式 HTML](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/how-it-works.html) ｜ [原典索引](../guide-index.md)

Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. All rights reserved. [AWS Site Terms](https://aws.amazon.com/terms/) に基づき、以下の原典収録部（Mermaid への翻案を含む）を [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) で掲載します。PDF の改行、空白、見出し、箇条書きを Markdown 用に整え、PDF 内リンクを対応する公式 Web ページへのリンクに置き換えました。図のアイコンとロゴは文字ラベルに置き換えています。

## の AWS IoT Greengrass 仕組み

[本文 pp. 2–3](../../../../greengrass-v2-developer-guide.pdf#page=26)

AWS IoT Greengrass Core ソフトウェアとも呼ばれる AWS IoT Greengrass クライアントソフトウェアは、ARM または x86 アーキテクチャのデバイスに対して、Ubuntu や Raspberry Pi OS などの Windows および Linux ベースのディストリビューションで実行されます。を使用すると AWS IoT Greengrass、生成したデータに対してローカルで動作するようにデバイスをプログラムしたり、機械学習モデルに基づいて予測を実行したり、デバイスデータをフィルタリングおよび集計したりできます。は、選択した AWS Lambda 関数、Docker コンテナ、ネイティブ OS プロセス、またはカスタムランタイムのローカル実行 AWS IoT Greengrass を有効にします。

AWS IoT Greengrass は、エッジデバイスの機能を簡単に拡張できるコンポーネントと呼ばれる構築済みのソフトウェアモジュールを提供します。 AWS IoT Greengrass コンポーネントを使用すると、エッジで AWS サービスやサードパーティーアプリケーションに接続できます。IoT アプリケーションを開発すると、 AWS IoT Greengrass は フィールドのデバイスのフリートでそれらのアプリケーションをリモートでデプロイ、設定、管理できるようにします。

次の例は、 AWS IoT Greengrass デバイスが の AWS IoT Greengrass クラウドサービスやその他の AWS サービスとやり取りする方法を示しています AWS クラウド。

```mermaid
flowchart RL
    Group["IoT thing group<br/>Greengrass コアデバイスを<br/>1 台から数百万台まで編成"]

    subgraph Edge["AWS IoT Greengrass コアデバイス"]
        Modules["Greengrass<br/>コンポーネント<br/>Lambda 関数<br/>Docker コンテナ<br/>独自ランタイム、その他"]
        Stack["AWS IoT Greengrass<br/>クライアントソフトウェア<br/>オペレーティングシステム"]
    end

    subgraph Cloud["AWS Cloud"]
        Greengrass["AWS IoT Greengrass<br/>クラウドサービス<br/>フリートのソフトウェアを<br/>構築・デプロイ・管理"]
        Services["AWS IoT Core<br/>AWS IoT Analytics<br/>Amazon SageMaker<br/>Amazon CloudWatch<br/>Amazon Simple Storage Service (S3)<br/>その他の AWS サービス"]
    end

    Greengrass -->|"デプロイ（保護）"| Group
    Greengrass -->|"デプロイ（保護）"| Modules
    Services <-->|"データ交換（保護）"| Modules
```

*原典図「Greengrass デバイスと AWS クラウドサービスのやり取りの概要」（公式 HTML の代替テキストに基づく題。PDF 内に図番号・図題なし）。[本文 p. 3](../../../../greengrass-v2-developer-guide.pdf#page=27)。*

## の主な概念 AWS IoT Greengrass

[本文 pp. 3–5](../../../../greengrass-v2-developer-guide.pdf#page=27)

AWS IoT Greengrassを理解して使用する上で不可欠な概念を以下に示します:

### AWS IoT モノ

[本文 p. 3](../../../../greengrass-v2-developer-guide.pdf#page=27)

AWS IoT モノは、特定のデバイスまたは論理エンティティの表現です。モノに関する情報は AWS IoT レジストリに保存されます。

### Greengrass コアデバイス

[本文 p. 3](../../../../greengrass-v2-developer-guide.pdf#page=27)

AWS IoT Greengrass Core ソフトウェアを実行するデバイス。Greengrass コアデバイスは、AWS IoT のものです。 AWS IoT モノのグループに複数のコアデバイスを追加して、Greengrass コアデバイスのグループを作成および管理できます。詳細については、「[AWS IoT Greengrass コアデバイスのセットアップ][setup]」を参照してください。

### Greengrass クライアントデバイス

[本文 pp. 3–4](../../../../greengrass-v2-developer-guide.pdf#page=27)

MQTT を介して Greengrass コアデバイスに接続して通信するデバイス。Greengrass クライアントデバイスは AWS IoT のモノです。コアデバイスは、接続されたクライアントデバイスからのデータの処理、フィルタリング、および集計を行うことができます。クライアントデバイス、AWS IoT Core クラウドサービス、Greengrass コンポーネント間で MQTT メッセージを中継するようにコアデバイスを設定できます。詳細については、「[ローカル IoT デバイスとやり取りする][local-devices]」を参照してください。

クライアントデバイスは [FreeRTOS][freertos] を実行、または [AWS IoT Device SDK][device-sdk] または [Greengrass 検出 API][discovery] を使用して、接続可能なコアデバイスに関する情報を取得できます。

### Greengrass コンポーネント

[本文 p. 4](../../../../greengrass-v2-developer-guide.pdf#page=28)

Greengrass コアデバイスにデプロイされ実行されるソフトウェアモジュールです。で開発およびデプロイされるすべてのソフトウェア AWS IoT Greengrass は、コンポーネントとしてモデル化されます。は、アプリケーションで使用できる機能を提供する構築済みのパブリックコンポーネント AWS IoT Greengrass を提供します。ローカルデバイスまたはクラウドで、独自のカスタムコンポーネントを開発することもできます。カスタムコンポーネント開発後は、 AWS IoT Greengrass クラウドサービスを使用して、単一または複数のコアデバイスにコンポーネントをデプロイできます。カスタムコンポーネントを作成して、そのコンポーネントをコアデバイスにデプロイできます。これを行うとき、コアデバイスはコンポーネントを実行するために、以下のリソースをダウンロードします。

- レシピ: コンポーネントの詳細、設定、およびパラメータを定義してソフトウェアモジュールを記述する JSON または YAML ファイル。
- アーティファクト: デバイスで実行するソフトウェアを定義するソースコード、バイナリ、またはスクリプト。アーティファクトをゼロから作成することも、Lambda 関数、Docker コンテナ、またはカスタムランタイムを使用してコンポーネントを作成することもできます。
- 依存関係: コンポーネント間の関係で、依存コンポーネントの自動更新または再起動を強制できるもの。たとえば、暗号化コンポーネントに依存させることにより、セキュアなメッセージ処理コンポーネントを得ることができます。これにより、暗号化コンポーネントが更新されると、メッセージ処理コンポーネントも自動的に更新され再起動されるようになります。

詳細については、「[AWSが提供したコンポーネント][public-components]」および「[AWS IoT Greengrass コンポーネントの開発][develop-components]」を参照してください。

### デプロイメント

[本文 pp. 4–5](../../../../greengrass-v2-developer-guide.pdf#page=28)

コンポーネントを送信し、目的のコンポーネント設定を宛先ターゲットデバイスに適用するプロセス。ターゲットデバイスには、単一の Greengrass コアデバイスまたは Greengrass コアデバイスのグループを指定できます。デプロイでは、更新されたコンポーネント設定がターゲットに自動的に適用されます。依存関係が定義されているその他のコンポーネントもこの処理に含まれます。既存のデプロイをクローンして、同じコンポーネントを使用しつつ別のターゲットにデプロイされる新しいデプロイを作成することもできます。デプロイは連続的なものです。つまり、デプロイによるコンポーネントまたはコンポーネント設定に対する更新は、自動的にすべてのターゲットに送信されます。詳細については、「[AWS IoT Greengrass コンポーネントをデバイスにデプロイする][deploy]」を参照してください。

### AWS IoT Greengrass コアソフトウェア

[本文 p. 5](../../../../greengrass-v2-developer-guide.pdf#page=29)

バージョン 2.14 以降、 は nucleus と呼ばれる実行可能ファイルであるデバイスランタイムの 2 つの代替実装 AWS IoT Greengrass を提供します。最初の (以前は唯一の) nucleus は Java で実装されています。これにより、アーキテクチャおよびオペレーティングシステム間での移植性が最大限に高まります。ただし、Java 仮想マシンに依存しているため、メモリフットプリントも大きくなります。

新しく追加された 2 番目の nucleus は C 言語で実装されています。これにより、フットプリントが大幅に削減されます。ただし、ターゲットアーキテクチャやオペレーティングシステムごとにディストリビューション (またはソースからのコンパイル) が必要です。この 2 つを区別する必要がある場合は、最初の実装を Greengrass nucleus と呼び、後者を Greengrass nucleus lite と呼びます。

- オプションコンポーネント: これらの設定可能なコンポーネントは によって提供され AWS IoT Greengrass 、エッジデバイスで追加機能を有効にします。必要に応じて、データストリーミング、ローカル機械学習推論、ローカルコマンドラインインターフェイスなど、デバイスにデプロイするオプションコンポーネントを選択できます。詳細については、「[AWSが提供したコンポーネント][public-components]」を参照してください。

AWS IoT Greengrass Core ソフトウェアをアップグレードするには、新しいバージョンのコンポーネントをデバイスにデプロイします。

## の機能 AWS IoT Greengrass

[本文 pp. 5–6](../../../../greengrass-v2-developer-guide.pdf#page=29)

AWS IoT Greengrass Version 2 は、次の要素で構成されます。

- ソフトウェアディストリビューション
  - [Greengrass nucleus コンポーネント][nucleus]。 AWS IoT Greengrass これは Core ソフトウェアの最小限のインストールです。このコンポーネントは、Greengrass コンポーネントのデプロイ、オーケストレーション、ライフサイクル管理を管理します。
  - サービス、プロトコル、およびソフトウェアと統合するために、追加オプションとして [AWSが提供するコンポーネント][public-components]です。
  - カスタム Greengrass コンポーネントの作成、テスト、構築、パブリッシュ、デプロイに使用する、[Greengrass 開発ツール][development-tools]です。
  - AWS IoT Device SDK および [AWS IoT Greengrass コンポーネント SDK][component-sdk]。カスタム Greengrass コンポーネントの[プロセス間通信 (IPC) ライブラリ][ipc]が含まれています。には、クライアントデバイス用の [Greengrass 検出ライブラリ][discovery] AWS IoT Device SDK も含まれています。
  - コアデバイスで[データストリームの管理][streams]に使用する、ストリームマネージャー SDK です。
- クラウドサービス
  - AWS IoT Greengrass V2 API
  - AWS IoT Greengrass V2 コンソール

### AWS IoT Greengrass コアソフトウェアでできること

[本文 p. 6](../../../../greengrass-v2-developer-guide.pdf#page=30)（原典の小見出しは「AWS IoT Greengrass コアソフトウェア」）

エッジデバイスで実行される AWS IoT Greengrass Core ソフトウェアを使用して、以下を実行できます。

- AWS クラウドへの自動エクスポートにより、データストリームをローカルデバイスで処理します。詳細については、「[Greengrass コアデバイスでのデータストリームの管理][streams]」を参照してください。
- AWS IoT と コンポーネント間の MQTT メッセージングをサポートします。詳細については、「[AWS IoT Core MQTT メッセージを発行/サブスクライブする][iot-mqtt]」を参照してください。
- MQTT 経由で接続および通信を行うローカルデバイスとやり取りします。詳細については、「[ローカル IoT デバイスとやり取りする][local-devices]」を参照してください。
- コンポーネント間のローカルパブリッシュおよびサブスクライブメッセージをサポートします。詳細については、「[ローカルメッセージをパブリッシュ/サブスクライブする][local-pubsub]」を参照してください。
- コンポーネントと Lambda 関数をデプロイして呼び出します。詳細については、「[AWS IoT Greengrass コンポーネントをデバイスにデプロイする][deploy]」を参照してください。
- インストールスクリプトや実行スクリプトのサポートなどにより、コンポーネントのライフサイクルを管理します。詳細については、「[AWS IoT Greengrass コンポーネントレシピリファレンス][recipe]」を参照してください。
- AWS IoT Greengrass Core ソフトウェアとカスタムコンポーネントの安全なover-the-air (OTA) ソフトウェア更新を実行します。詳細については、「[AWS IoT Greengrass Core ソフトウェア (OTA) を更新する][ota]」および「[AWS IoT Greengrass コンポーネントをデバイスにデプロイする][deploy]」を参照してください。
- ローカルシークレットの安全な暗号化されたストレージおよびコンポーネントによる制御されたアクセスを提供します。詳細については、「[シークレットマネージャー][secrets]」を参照してください。

原典の機能節末尾は [本文 p. 7](../../../../greengrass-v2-developer-guide.pdf#page=31) に続きます。デバイス認証・認可によるクラウド接続、Greengrass API での継続デプロイ、プラットフォームごとの機能差、対応環境と要件、およびソフトウェアをダウンロードするときのライセンス同意を扱っています。[デバイス認証と認可][device-auth] ｜ [デプロイ][deploy] ｜ [機能の互換性][compatibility] ｜ [セットアップ][setup] ｜ [Core ソフトウェアライセンス][core-license]

## A9E向け設計補足

### 責務と通信経路

| 構成要素 | 担当する処理と通信先 |
| --- | --- |
| AWS IoT Greengrass クラウドサービス | API／コンソールからコンポーネントと構成を管理し、単一のコアデバイスまたはモノのグループに継続デプロイする。 |
| AWS IoT Core | AWS IoT レジストリでモノを管理し、クラウド側 MQTT メッセージを仲介する。 |
| Greengrass コアデバイス | Core ソフトウェアが配布内容を適用し、コンポーネントを起動・更新する。コンポーネントでデータを処理し、必要なときはローカルのクライアントと MQTT で通信する。 |
| Greengrass クライアントデバイス | 自分自身も AWS IoT のモノとして登録され、検出で接続可能なコアの情報を取得できる。ローカル MQTT の接続先はコアデバイス。 |

```mermaid
flowchart TB
    Client["クライアントデバイス<br/>AWS IoT のモノ"]

    subgraph Edge["A9E をコアデバイスにする場合"]
        Broker["ローカル MQTT ブローカー"]
        Bridge["MQTT ブリッジ<br/>中継経路・トピックを設定"]
        Modules["Greengrass<br/>コンポーネント"]
        Runtime["Greengrass Core<br/>ソフトウェア"]
    end

    subgraph Cloud["AWS Cloud"]
        Greengrass["Greengrass<br/>クラウドサービス"]
        IoT["AWS IoT Core"]
    end

    Greengrass -->|"継続デプロイ"| Runtime
    IoT <-->|"クラウド MQTT"| Bridge
    IoT <-->|"IPC 経由のクラウド MQTT"| Modules
    Modules <-->|"ローカル Pub/Sub"| Bridge
    Bridge <-->|"中継を設定した場合"| Broker
    Broker <-->|"ローカル MQTT"| Client
```

*A9E 向けに通信経路を描き起こした図。出典は「の主な概念 AWS IoT Greengrass」のクライアントデバイス（本文 pp. 3–4）、「の機能 AWS IoT Greengrass」（本文 p. 6）および [MQTT ブリッジの仕様][mqtt-bridge]。ブリッジは設定した送信元から宛先へ中継します。双方向に中継する場合は両方向の設定が必要です。クライアントの検出はローカル MQTT 接続に先立つ処理です。[クライアントデバイスの接続と検出][local-devices]*

### 構成を選ぶ

| シナリオ | 選択肢と適用条件 | 判断の根拠 | A9E 側で確認すること |
| --- | --- | --- | --- |
| A9E 自身のセンサーデータを処理・送信する | A9E をコアデバイスとし、コンポーネントでフィルタリング・集計する。コンポーネントから AWS IoT Core に MQTT で送る経路や、データストリームをクラウドに自動エクスポートする経路を用途に応じて選ぶ。ネットワーク上の別の MQTT 端末を収容する場合に、クライアント接続の構成を追加する。 | 仕組み（p. 2）、Core ソフトウェアの機能（p. 6） | A9E への入力経路、イベント量、回線断時に保持するデータ量と再送要件。 |
| 現地の MQTT 対応センサーを A9E に集約する | センサーをクライアントデバイス、A9E をコアデバイスとする。ローカル MQTT に必要なブローカーと認証を構成し、コンポーネントや AWS IoT Core への転送が必要なトピックだけブリッジを設定する。クライアントが接続可能なコアを検出できることが前提。 | クライアントデバイス（pp. 3–4）、Core ソフトウェアの機能（p. 6）、[ローカル IoT デバイス][local-devices] | センサーの SDK／検出 API への対応、LAN 上の到達性、認証・認可、トピック、回線断時や A9E のスリープ中に必要な動作。 |
| アプリケーションを試験機から複数拠点へ配布する | 単一のコアに試験配布し、同じコンポーネント構成を使う場合はデプロイをクローンして別のターゲットを設定できる。拠点の端末をモノのグループで管理でき、継続デプロイでは更新が対象全体に適用され、依存コンポーネントも配布される。 | コアデバイス（p. 3）、デプロイメント（pp. 4–5） | グループの境界、更新を許す時間帯、依存関係と失敗時の復旧方法。 |
| A9E のメモリに合わせてランタイムを選ぶ | Greengrass V2.14 以降、JVM 依存とメモリ使用量を許容できる場合は移植性の高い Java 版 nucleus が候補になる。メモリ使用量を抑える場合は C 版 nucleus lite が候補になり、対象 CPU・OS 向け配布物またはソースからのビルドと、必要な機能・コンポーネントの互換性の確認が要る。Greengrass の Lambda 関数が必須なら、nucleus lite は選べない。 | Core ソフトウェアの実装（p. 5）、[セットアップ][setup]、[機能の互換性][compatibility] | A9E の型番と ABOS バージョン、ランタイムの配置先、実際のメモリ予算、ローカル MQTT やデータ配信に必要なコンポーネントの対応状況。 |

A9E 側の資料は [製品仕様](../../../a9e/hardware/specifications.md)、[ABOS](../../../a9e/os/abos.md)、[ネットワーク設定](../../../a9e/os/network.md)、[省電力・間欠動作](../../../a9e/hardware/power-management.md) を参照してください。

[setup]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/setting-up.html
[local-devices]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interact-with-local-iot-devices.html
[freertos]: https://docs.aws.amazon.com/freertos/latest/userguide/freertos-lib-gg-connectivity.html
[device-sdk]: https://docs.aws.amazon.com/iot/latest/developerguide/iot-sdks.html
[discovery]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-discover-api.html
[public-components]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/public-components.html
[develop-components]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-greengrass-components.html
[deploy]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html
[nucleus]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html
[development-tools]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-development-tools.html
[component-sdk]: https://github.com/aws-greengrass/aws-greengrass-component-sdk
[ipc]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interprocess-communication.html
[streams]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-data-streams.html
[iot-mqtt]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-iot-core-mqtt.html
[local-pubsub]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-publish-subscribe.html
[recipe]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html
[ota]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-greengrass-core-v2.html
[secrets]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/secret-manager-component.html
[device-auth]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-auth.html
[compatibility]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/operating-system-feature-support-matrix.html
[core-license]: https://greengrass-release-license.s3.us-west-2.amazonaws.com/greengrass-license-v1.pdf
[mqtt-bridge]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/mqtt-bridge-component.html
