# Greengrass V2 の IPC と AWS IoT Core MQTT

## 原典と収録範囲

原典は同梱の『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の「AWS IoT Device SDK を使用して Greengrass nucleus、その他のコンポーネント、および AWS IoT Core と通信する」です。PDF 通しページは先頭を 1 と数え、対象箇所では印刷番号に 24 を加えます。

| 原典節 | 印刷ページと紙面で確認した境界 | PDF 通しページ |
| --- | --- | --- |
| IPC クライアントのバージョン | p. 1663 中段から p. 1664 の SDK 表の節の直前まで | [1687–1688][p1663] |
| プロセス間通信でサポートされている SDK | p. 1664 の見出しから p. 1665 冒頭の JavaScript 行まで | [1688–1689][p1664] |
| AWS IoT Greengrass Core IPC サービスに接続する | pp. 1665–1671。p. 1668 の C++ コードは p. 1669 に続き、p. 1670 の NodeJS 要件は p. 1671 に続く。p. 1671 中段の認可見出しの直前まで | [1689–1695][p1665] |
| コンポーネントに IPC オペレーションの実行を許可する | pp. 1671–1677 と p. 1678 冒頭。p. 1677 末尾のローカル CLI の JSON は p. 1678 冒頭の閉じ括弧まで続く。直後は「IPC イベントストリームへのサブスクライブ」 | [1695–1702][p1671] |
| ローカルメッセージをパブリッシュ/サブスクライブする | 概要・最小 SDK・認可・`PublishToTopic` 定義は pp. 1695–1701（応答まで、p. 1702 冒頭は「例」）。`SubscribeToTopic` 定義は p. 1709 中段から p. 1713 末尾の注記まで（p. 1714 冒頭は「例」） | [1719–1725][p1695]、[1733–1737][p1709] |
| AWS IoT Core MQTT メッセージを発行/サブスクライブする | 概要・最小 SDK・認可・`PublishToIoTCore` 定義は pp. 1760–1768（p. 1766 冒頭は認可 YAML の続き、p. 1768 中段の「例」直前まで）。`SubscribeToIoTCore` 定義は pp. 1778–1780（p. 1780 中段の「例」直前まで）。`SubscribeToIoTCoreConnectionStatus` 定義は p. 1795 中段から p. 1796 のイベント JSON 2 例まで（次は章の「例」） | [1784–1792][p1760]、[1802–1804][p1778]、[1819–1820][p1795] |

上表の紙面には構成図・フロー図・状態遷移図がありません。画像は注記・ヒント・重要事項のアイコンです。オペレーション定義後の言語別呼び出し例と各通信節末尾のコンポーネント一式は、原典の独立した「例」であり、Issue の指定は概要・認可・定義です。認可節の設定例、接続手順内のコード、接続状態イベントの JSON は収録しています。

Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. [AWS Site Terms][terms] の「License and Site Access」に従い、AWS ドキュメントの再掲・改編部分は [CC BY-SA 4.0][cc]、AWS ドキュメント由来のコード例は [MIT-0][mit] です。紙面の改行、表の分割、和文の語順を整えています。p. 1674 の特殊文字表、ローカル Pub/Sub とクラウド MQTT の SDK・認可表に脚注はありません。コード・設定の差分は各例の直下に明記します。[公開 IPC ガイド][ipc] ｜ [公開ローカル Pub/Sub ガイド][local] ｜ [公開 AWS IoT Core MQTT IPC ガイド][cloud]

## IPC クライアントのバージョン

印刷 [pp. 1663–1664][p1663]。Java と Python 用 SDK の後期版では IPC クライアント V2 を利用できます。

- V2 は IPC 操作に必要なコード量を減らし、V1 で起こりやすいエラーを避けやすくします。
- V2 はサブスクリプションのコールバックを別スレッドで実行します。追加の IPC 呼び出しを含むブロッキング処理をコールバック内で実行できます。V1 は IPC サーバーとの通信とコールバックに同じスレッドを使います。
- V2 は Java のラムダ式や Python の関数を購読処理に使えます。V1 はハンドラークラスの定義を必要とします。
- V2 は IPC 操作の同期版と非同期版を提供し、V1 は非同期版のみ提供します。

原典は V2 を推奨します。文書やオンラインの例には V1 のみを扱うものが多く、V2 の参照例として [PublishToTopic][local-publish]、[SubscribeToTopic][local-subscribe]、[コンポーネントの更新を延期するチュートリアル][defer]、[ローカル IoT デバイスと MQTT で通信するチュートリアル][client-tutorial] を挙げています。

AWS IoT Device SDK for C++ v2 は IPC クライアント V1 のみ対応します。[コンポーネント SDK の手順](#コンポーネント-sdk) も参照してください。C、C++、Rust のコンポーネントには、一部の IPC 操作用の軽量バインディングを提供する AWS IoT Greengrass コンポーネント SDK もあり、リソース制約のある機器に適しています。

## プロセス間通信でサポートされている SDK

印刷 [pp. 1664–1665][p1664]。AWS IoT Greengrass Core IPC ライブラリを含む SDK の一覧です。「最小バージョン」はこの表の値です。個々の通信操作の最低版は後出の 2 表を参照してください。

| SDK | 最小バージョン | 使用方法 |
| --- | --- | --- |
| [AWS IoT Greengrass コンポーネント SDK][gg-sdk] (C、C++、Rust) | v1.0.0 | [コンポーネント SDK](#コンポーネント-sdk) |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.6.0 | [Java v2](#java-v2)（IPC クライアント V2） |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.9.0 | [Python v2](#python-v2)（IPC クライアント V2） |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.17.0 | [C++ v2](#c-v2) |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 | [JavaScript v2](#javascript-v2)（原典の表記は IPC クライアント V1） |

## AWS IoT Greengrass Core IPC サービスに接続する

印刷 [pp. 1665–1671][p1665]。カスタムコンポーネントは Core ソフトウェアが実行する IPC サーバーソケットに接続します。以下は原典の言語別手順です。

### コンポーネント SDK

印刷 [p. 1665][p1665]。C、C++、Rust で利用できる軽量バインディングです。

1. [SDK][gg-sdk] の v1.0.0 以降をダウンロードまたはクローンします。
2. SDK の README の対象言語のインストール手順に従います。
3. コンポーネントコードから IPC クライアントを使います。原典は各オペレーションの C、C++ (Component SDK)、Rust の例を案内します。

### Java v2

印刷 [pp. 1665–1666][p1665]。IPC クライアント V2 を使います。

1. [SDK][java-sdk] の v1.6.0 以降を取得します。
2. SDK 同梱 JAR をビルドしてレシピから実行するか、SDK の JAR をコンポーネント成果物に指定してレシピでアプリを実行するときのクラスパスに加えます。
3. 次の断片でクライアントを作成します。

```java
try (GreengrassCoreIPCClientV2 ipcClient =
  GreengrassCoreIPCClientV2.builder().build()) {
     // Use client.
} catch (Exception e) {
     LOGGER.log(Level.SEVERE, "Exception occurred when using IPC.", e);
     System.exit(1);
}
```

### Python v2

印刷 [p. 1666][p1666]。IPC クライアント V2 を使います。

1. [SDK][py-sdk] の v1.9.0 以降を取得します。
2. SDK のインストール手順をコンポーネントレシピのインストールライフサイクルに追加します。
3. 次の断片で IPC サービスに接続するクライアントを作ります。

```python
from awsiot.greengrasscoreipc.clientv2 import GreengrassCoreIPCClientV2


try:
    ipc_client = GreengrassCoreIPCClientV2()
    # Use IPC client.
except Exception:
    print('Exception occurred when using IPC.', file=sys.stderr)
    traceback.print_exc()
    exit(1)
```

原典の Python 断片は、例外処理で参照する `sys` と `traceback` の import を呼び出し元に委ねています。

### C++ v2

印刷 [pp. 1667–1670][p1667]。ビルド要件は C++ 11 以降、CMake 3.1 以降、GCC 4.8 以降・Clang 3.9 以降・MSVC 2015 以降のいずれかです。

1. [SDK][cpp-sdk] の v1.17.0 以降を取得します。
2. SDK の README のインストール手順に従ってソースからビルドします。
3. ビルドした `AWS::GreengrassIpc-cpp` を C++ プロジェクトにリンクします。原典の `CMakeLists.txt` は次のとおりです。

```cmake
cmake_minimum_required(VERSION 3.1)
project (greengrassv2_pubsub_subscriber)


file(GLOB MAIN_SRC
        "*.h"
        "*.cpp"
        )
add_executable(${PROJECT_NAME} ${MAIN_SRC})


set_target_properties(${PROJECT_NAME} PROPERTIES
        LINKER_LANGUAGE CXX
        CXX_STANDARD 11)
find_package(aws-crt-cpp PATHS ~/sdk-cpp-workspace/build)
find_package(EventstreamRpc-cpp PATHS ~/sdk-cpp-workspace/build)
find_package(GreengrassIpc-cpp PATHS ~/sdk-cpp-workspace/build)
target_link_libraries(${PROJECT_NAME} AWS::GreengrassIpc-cpp)
```

4. コンポーネントコードで IPC サービスに接続し、`Aws::Greengrass::GreengrassCoreIpcClient` を作ります。接続・切断・エラーを扱う IPC ライフサイクルハンドラーを定義します。原典はこれらのイベントを出力する例を示します。

```cpp
#include <iostream>

#include <aws/crt/Api.h>
#include <aws/greengrass/GreengrassCoreIpcClient.h>

using namespace Aws::Crt;
using namespace Aws::Greengrass;

class IpcClientLifecycleHandler : public ConnectionLifecycleHandler {
    void OnConnectCallback() override {
        std::cout << "OnConnectCallback" << std::endl;
    }

    void OnDisconnectCallback(RpcError error) override {
        std::cout << "OnDisconnectCallback: " << error.StatusToString() << std::endl;
        exit(-1);
    }

    bool OnErrorCallback(RpcError error) override {
        std::cout << "OnErrorCallback: " << error.StatusToString() << std::endl;
        return true;
    }
};

int main() {
    // Create the IPC client.
    ApiHandle apiHandle(g_allocator);
    Io::EventLoopGroup eventLoopGroup(1);
    Io::DefaultHostResolver socketResolver(eventLoopGroup, 64, 30);
    Io::ClientBootstrap bootstrap(eventLoopGroup, socketResolver);
    IpcClientLifecycleHandler ipcLifecycleHandler;
    GreengrassCoreIpcClient ipcClient(bootstrap);
    auto connectionStatus = ipcClient.Connect(ipcLifecycleHandler).get();
    if (!connectionStatus) {
        std::cerr << "Failed to establish IPC connection: " << connectionStatus.StatusToString() << std::endl;
        exit(-1);
    }

    // Use the IPC client to create an operation request.

    // Activate the operation request.
    auto activate = operation.Activate(request, nullptr);
    activate.wait();

    // Wait for Greengrass Core to respond to the request.
    auto responseFuture = operation.GetResult();
    if (responseFuture.wait_for(std::chrono::seconds(timeout)) == std::future_status::timeout) {
        std::cerr << "Operation timed out while waiting for response from Greengrass Core." << std::endl;
        exit(-1);
    }

    // Check the result of the request.
    auto response = responseFuture.get();
    if (response) {
        std::cout << "Successfully published to topic: " << topic << std::endl;
    } else {
        // An error occurred.
        std::cout << "Failed to publish to topic: " << topic << std::endl;
        auto errorType = response.GetResultType();
        if (errorType == OPERATION_ERROR) {
            auto *error = response.GetOperationError();
            std::cout << "Operation error: " << error->GetMessage().value() << std::endl;
        } else {
            std::cout << "RPC error: " << response.GetRpcError() << std::endl;
        }
        exit(-1);
    }

    return 0;
}
```

この断片では `operation`、`request`、`timeout`、`topic` は選択した操作に応じて補います。紙面で折り返した行を連結し、インデントを整えています。

5. バイナリ成果物としてビルドしてコンポーネントレシピから実行します。Core ソフトウェアが実行できるよう、成果物の `Permission.Execute` を `OWNER` にします。原典の `Manifests` 抜粋は次のとおりです。

```json
{
  "Manifests": [
    {
      "Lifecycle": {
        "Run": "{artifacts:path}/greengrassv2_pubsub_subscriber"
      },
      "Artifacts": [
        {
          "URI": "s3://amzn-s3-demo-bucket/artifacts/com.example.PubSubSubscriberCpp/1.0.0/greengrassv2_pubsub_subscriber",
          "Permission": {
            "Execute": "OWNER"
          }
        }
      ]
    }
  ]
}
```

```yaml
Manifests:
  - Lifecycle:
      Run: "{artifacts:path}/greengrassv2_pubsub_subscriber"
    Artifacts:
      - URI: s3://amzn-s3-demo-bucket/artifacts/com.example.PubSubSubscriberCpp/1.0.0/greengrassv2_pubsub_subscriber
        Permission:
           Execute: OWNER
```

印刷 p. 1670 の `...` はレシピの他のフィールドを示す省略記号です。構文確認用の抜粋では省略記号をコード枠外で説明し、YAML の `Run` 値を引用符で囲みました。成果物 URI の紙面上の折り返しは連結しています。

### JavaScript v2

印刷 [pp. 1670–1671][p1670]。原典の表記は IPC クライアント V1。NodeJS 10.0 以降（`node -v` で確認）と CMake 3.1 以降がソースビルドの要件です。

1. 原典の手順では [SDK][js-sdk] の v1.12.10 以降を取得します。
2. SDK の README に従ってソースからビルドします。
3. Core IPC サービスへ接続するため、次の 2 手順でクライアントを作成して接続します。
4. クライアントを作成します（原典の断片）。

```javascript
import * as greengrascoreipc from 'aws-iot-device-sdk-v2';


let client = greengrascoreipc.createClient();
```

5. コンポーネントから Greengrass nucleus に接続します（原典の断片）。

```javascript
await client.connect();
```

**公開資料との版・API 差**。同梱版と公開ガイドはいずれも SDK 表が v1.12.0、接続手順が v1.12.10 です。SDK の公開 Git タグは v1.12 系で v1.12.0 と v1.12.1 を確認できました。v1.12.10 のタグは確認できず、公開 npm レジストリも同版の照会に 404 を返しました。v1.12.0 の公開パッケージは確認できました。SDK 自身の説明は、イベントを使う単一クライアントで、他 SDK の低水準 V1 を経ず V2 相当の設計を採るとしています。原典断片では名前空間全体を import していますが、v1.12.0 のエントリポイントは `greengrasscoreipc` 名前空間を公開しています。v1.12.0 の公開ソースと対応する呼び出しは、たとえば次の形です。NodeJS 要件は使用する SDK リリースの README でも確認します。[公開ガイドの接続手順][ipc-connect] ｜ [JavaScript SDK の IPC 説明][js-ipc] ｜ [v1.12.0 のエントリポイント][js-export] ｜ [v1.12.0 の createClient 定義][js-create]

```javascript
import { greengrasscoreipc } from 'aws-iot-device-sdk-v2';

const client = greengrasscoreipc.createClient();
await client.connect();
```

## コンポーネントに IPC オペレーションの実行を許可する

印刷 [pp. 1671–1678 冒頭][p1671]。コンポーネントの認可ポリシーは、許可する IPC 操作とリソースの一覧を定義します。たとえば Pub/Sub ではトピックに対して発行と購読を指定します。`*` で全操作、または全リソースを許可できます。

レシピまたはコンポーネントのデプロイ時に `accessControl` を設定します。このオブジェクトは IPC サービス識別子をポリシーの集合に対応付け、サービスごとに複数のポリシーを定義できます。ポリシー ID はすべてのコンポーネントで一意にします。

> ヒント（p. 1672）。コンポーネント名、IPC サービス名、カウンターを組み合わせると一意にできます。例は `com.example.HelloWorld:pubsub:1` と `com.example.HelloWorld:pubsub:2` です。

次は `accessControl` オブジェクトの形式です。YAML の `resources` の 2 項目は p. 1673 冒頭へ続きます。

```json
{
  "IPC service identifier": {
    "policyId": {
      "policyDescription": "description",
      "operations": [
        "operation1",
        "operation2"
      ],
      "resources": [
        "resource1",
        "resource2"
      ]
    }
  }
}
```

```yaml
IPC service identifier:
  policyId:
    policyDescription: description
    operations:
      - operation1
      - operation2
    resources:
      - resource1
      - resource2
```

### 承認ポリシー内のワイルドカード

印刷 [p. 1673][p1673]。`resources` の単独の `*` は Nucleus の全バージョンで全リソースに一致します。Nucleus v2.6.0 以降では、文字列に組み込んだ `*` も任意の文字の組み合わせに一致します。たとえば `factory/1/devices/Thermostat*/status` は、その工場で名前が `Thermostat` から始まる全デバイスのステータストピックに一致します。AWS IoT Core MQTT IPC では MQTT の `+` と `#` も複数のリソースとの照合に使えます。

### 承認ポリシーの recipe 変数

印刷 [p. 1673][p1673]。Nucleus v2.6.0 以降で `interpolateComponentConfiguration` が `true` の場合、認可ポリシーで `{iot:thingName}` が使えます。MQTT トピックやデバイスシャドウにコアデバイス名を含める場合、コアデバイス群で共通のポリシーを定義できます。シャドウ IPC のリソース例は `$aws/things/{iot:thingName}/shadow/` です。

### 承認ポリシーの特殊文字

印刷 [pp. 1673–1674][p1673]。ワイルドカードとして解釈される `*` などをリテラルとして指定する場合は、エスケープ表を使います。

| リテラル文字 | エスケープシーケンス | 注意事項 |
| --- | --- | --- |
| `*` | `${*}` | |
| `?` | `${?}` | AWS IoT Greengrass は任意の 1 文字に一致する `?` ワイルドカードを現在サポートしていません。 |
| `$` | `${$}` | `${` を含むリソースに一致させます。例として `${resourceName}` には `${$}{resourceName}` を指定します。`$aws` で始まるトピックのように、リテラルの `$` で `$` を含むリソースと一致させることもできます。 |

### 承認ポリシーの例

印刷 [pp. 1674–1678 冒頭][p1674]。原典の各例は `com.example.HelloWorld` に `test/topic` への発行だけを許可します。CLI は紙面上の例であり、静的確認の対象です。

#### コンポーネントレシピ

原典の JSON 例は pp. 1674–1675、YAML 例は pp. 1675–1676 にまたがります。

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.HelloWorld",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "A component that publishes messages.",
  "ComponentPublisher": "Amazon",
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "accessControl": {
        "aws.greengrass.ipc.pubsub": {
          "com.example.HelloWorld:pubsub:1": {
            "policyDescription": "Allows access to publish to test/topic.",
            "operations": [
              "aws.greengrass#PublishToTopic"
            ],
            "resources": [
              "test/topic"
            ]
          }
        }
      }
    }
  },
  "Manifests": [
    {
      "Lifecycle": {
        "Run": "java -jar {artifacts:path}/HelloWorld.jar"
      }
    }
  ]
}
```

```yaml
---
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.HelloWorld
ComponentVersion: '1.0.0'
ComponentDescription: A component that publishes messages.
ComponentPublisher: Amazon
ComponentConfiguration:
  DefaultConfiguration:
    accessControl:
      aws.greengrass.ipc.pubsub:
        "com.example.HelloWorld:pubsub:1":
          policyDescription: Allows access to publish to test/topic.
          operations:
            - "aws.greengrass#PublishToTopic"
          resources:
            - "test/topic"
Manifests:
  - Lifecycle:
      Run: |-
        java -jar {artifacts:path}/HelloWorld.jar
```

#### コンポーネント設定更新

**コンソール**（p. 1676）。「マージする設定」に渡す JSON です。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.pubsub": {
      "com.example.HelloWorld:pubsub:1": {
        "policyDescription": "Allows access to publish to test/topic.",
        "operations": [
          "aws.greengrass#PublishToTopic"
        ],
        "resources": [
          "test/topic"
        ]
      }
    }
  }
}
```

**AWS CLI**（pp. 1676–1677）。コアデバイスへのデプロイを作成する原典のコマンドと `hello-world-deployment.json` です。

```bash
aws greengrassv2 create-deployment --cli-input-json file://hello-world-deployment.json
```

```json
{
  "targetArn": "arn:aws:iot:us-west-2:123456789012:thing/MyGreengrassCore",
  "deploymentName": "Deployment for MyGreengrassCore",
  "components": {
    "com.example.HelloWorld": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "merge": "{\"accessControl\":{\"aws.greengrass.ipc.pubsub\":{\"com.example.HelloWorld:pubsub:1\":{\"policyDescription\":\"Allows access to publish to test/topic.\",\"operations\":[\"aws.greengrass#PublishToTopic\"],\"resources\":[\"test/topic\"]}}}}"
      }
    }
  }
}
```

`targetArn` は原典の架空の ARN 識別子です。この範囲のサンプルには、プレースホルダー置換の対象となる認証値フィールド（秘密鍵、認証情報、アクセストークン）はありません。

**Greengrass CLI**（pp. 1677–1678 冒頭）。ローカルデプロイを作成する原典のコマンドと `hello-world-configuration.json` です。

```bash
sudo greengrass-cli deployment create \
  --recipeDir recipes \
  --artifactDir artifacts \
  --merge "com.example.HelloWorld=1.0.0" \
  --update-config hello-world-configuration.json
```

```json
{
  "com.example.HelloWorld": {
    "MERGE": {
      "accessControl": {
        "aws.greengrass.ipc.pubsub": {
          "com.example.HelloWorld:pubsub:1": {
            "policyDescription": "Allows access to publish to test/topic.",
            "operations": [
              "aws.greengrass#PublishToTopic"
            ],
            "resources": [
              "test/topic"
            ]
          }
        }
      }
    }
  }
}
```

## ローカル Pub/Sub

印刷 [pp. 1695–1701][p1695]、[pp. 1709–1713][p1709]。コンポーネントがローカルトピックへ発行し、同一コアデバイスの購読コンポーネントが受信して処理します。

> 注記（p. 1695）。この IPC サービスで AWS IoT Core MQTT の発行・購読はできません。[AWS IoT Core MQTT](#aws-iot-core-mqtt) の IPC サービスを使います。

原典のトピック順は最小 SDK バージョン、Authorization、`PublishToTopic`、`SubscribeToTopic`、[例][local-examples] です。

### ローカル Pub/Sub の最小 SDK バージョン

印刷 [pp. 1695–1696][p1695]。ローカルトピックで発行・購読に使用できる最小版です。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Greengrass コンポーネント SDK (C、C++、Rust)][gg-sdk] | v1.0.0 |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.2.10 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.5.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.17.0 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

### ローカル Pub/Sub の Authorization

印刷 [pp. 1696–1699 冒頭][p1696]。カスタムコンポーネントに送受信を許可する認可ポリシーを定義します。IPC サービス識別子は `aws.greengrass.ipc.pubsub` です。

| 運用 | 説明 | リソース |
| --- | --- | --- |
| `aws.greengrass#PublishToTopic` | 指定トピックへの発行を許可 | `test/topic` などのトピック文字列。任意の文字の組み合わせには `*` を使います。MQTT ワイルドカードの `#` と `+` はサポートしません。 |
| `aws.greengrass#SubscribeToTopic` | 指定トピックの購読を許可 | `test/topic` などのトピック文字列。任意の文字の組み合わせには `*` を使います。Nucleus v2.6.0 以降では MQTT ワイルドカードを含むトピックを購読できます。ポリシーの文字列では `#` と `+` はリテラルです。`test/topic/#` の許可で `test/topic/#` を要求できますが、`test/topic/filter` を直接要求する権限は得られません。 |
| `*` | 指定トピックの発行・購読を許可 | `test/topic` などのトピック文字列。任意の文字の組み合わせには `*` を使います。Nucleus v2.6.0 以降では MQTT ワイルドカードを含むトピックを購読できます。ポリシー上はリテラルのため、`test/topic/#` を許可しても `test/topic/filter` の直接購読は許可されません。 |

**承認ポリシーの例**（pp. 1698–1699）。原典例は全トピックの発行と購読を許可します。A9E で一つのトピックだけを許可する場合は [設計補足](#a9e向け設計補足) を参照してください。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.pubsub": {
      "com.example.MyLocalPubSubComponent:pubsub:1": {
        "policyDescription": "Allows access to publish/subscribe to all topics.",
        "operations": [
          "aws.greengrass#PublishToTopic",
          "aws.greengrass#SubscribeToTopic"
        ],
        "resources": [
          "*"
        ]
      }
    }
  }
}
```

### PublishToTopic

印刷 [pp. 1699–1701][p1699]。ローカルトピックにメッセージを発行します。

#### PublishToTopic のリクエスト

1. `topic` は発行先トピックです。
2. `publishMessage`（Python `publish_message`）は `PublishMessage` オブジェクトです。`jsonMessage` と `binaryMessage` のどちらか一つを指定します。

**`jsonMessage`（Python `json_message`、オプション）**。JSON メッセージ（`JsonMessage`）のオブジェクトです。印刷 pp. 1699–1700。

- `message` は JSON オブジェクト です。
- `context` は公開されたトピックなどのメッセージコンテキストです。Nucleus v2.6.0 以降で利用でき、コンテキストにアクセスする AWS IoT Device SDK の最小版は下表のとおりです。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.9.3 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.11.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.18.4 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

> 注記。Core ソフトウェアは `PublishToTopic` と `SubscribeToTopic` で同じメッセージオブジェクトを使います。購読時にコンテキストを設定し、発行時のメッセージに含まれるコンテキストは無視します。

この `MessageContext` の `topic` はメッセージが発行されたトピックです。

**`binaryMessage`（Python `binary_message`、オプション）**。バイナリメッセージ（`BinaryMessage`）のオブジェクトです。印刷 pp. 1700–1701。

- `message` は BLOB のバイナリメッセージ です。
- `context` は公開されたトピックなどのメッセージコンテキストです。Nucleus v2.6.0 以降で利用でき、コンテキストにアクセスする AWS IoT Device SDK の最小版は下表のとおりです。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.9.3 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.11.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.18.4 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

> 注記。Core ソフトウェアは `PublishToTopic` と `SubscribeToTopic` で同じメッセージオブジェクトを使います。購読時にコンテキストを設定し、発行時のメッセージに含まれるコンテキストは無視します。

この `MessageContext` の `topic` はメッセージが発行されたトピックです。

#### PublishToTopic の応答

応答に情報はありません。言語別の例は印刷 p. 1702 の「例」から始まります。

### SubscribeToTopic

印刷 [pp. 1709–1713][p1709]。トピックのメッセージを購読します。原典ではイベント・エラー・ストリーム終了を処理する関数を持つストリーム応答ハンドラーを定義します。[IPC イベントストリーム][ipc-stream] を参照してください。イベント型は `SubscriptionResponseMessage` です。

#### SubscribeToTopic のリクエスト

1. `topic` は購読先トピックです。
   > 注記（p. 1710）。Nucleus v2.6.0 以降では、`#` と `+` を MQTT トピックワイルドカードとして購読要求に使えます。
2. `receiveMode`（Python `receive_mode`、オプション）で、購読元コンポーネント自身が発行したメッセージを受け取るかを選びます。既定は購読先トピックの MQTT ワイルドカードの有無で変わります。
   - `RECEIVE_ALL_MESSAGES` は購読元自身からのものを含め、トピックに一致する全メッセージを受け取ります。MQTT ワイルドカードがない場合の既定です。
   - `RECEIVE_MESSAGES_FROM_OTHERS` は購読元自身からのものを除き、トピックに一致する全メッセージを受け取ります。MQTT ワイルドカードがある場合の既定です。

受信モードは Nucleus v2.6.0 以降で利用可能です。設定に使用する SDK の最低版は次のとおりです（pp. 1710–1711）。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.9.3 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.11.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.18.4 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

#### SubscribeToTopic の応答

`messages` は `SubscriptionResponseMessage` のストリームです。各イベントに `jsonMessage` または `binaryMessage` が含まれます。

**`jsonMessage`（Python `json_message`、オプション）**。JSON メッセージ（`JsonMessage`）のオブジェクトです。印刷 pp. 1711–1712。

- `message` は JSON オブジェクト です。
- `context` は公開されたトピックなどのメッセージコンテキストです。Nucleus v2.6.0 以降で利用でき、コンテキストにアクセスする AWS IoT Device SDK の最小版は下表のとおりです。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.9.3 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.11.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.18.4 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

> 注記。Core ソフトウェアは `PublishToTopic` と `SubscribeToTopic` で同じメッセージオブジェクトを使います。購読時にコンテキストを設定し、発行時のメッセージに含まれるコンテキストは無視します。

この `MessageContext` の `topic` はメッセージが発行されたトピックです。

**`binaryMessage`（Python `binary_message`、オプション）**。バイナリメッセージ（`BinaryMessage`）のオブジェクトです。印刷 pp. 1712–1713。

- `message` は BLOB のバイナリメッセージ です。
- `context` は公開されたトピックなどのメッセージコンテキストです。Nucleus v2.6.0 以降で利用でき、コンテキストにアクセスする AWS IoT Device SDK の最小版は下表のとおりです。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.9.3 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.11.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.18.4 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

> 注記。Core ソフトウェアは `PublishToTopic` と `SubscribeToTopic` で同じメッセージオブジェクトを使います。購読時にコンテキストを設定し、発行時のメッセージに含まれるコンテキストは無視します。

この `MessageContext` の `topic` はメッセージが発行されたトピックです。

**`topicName`（Python `topic_name`）**。メッセージが発行されたトピックです。

> 注記（p. 1713）。`topicName` は現在使用されていません。Nucleus v2.6.0 以降では `SubscriptionResponseMessage` の `jsonMessage.context.topic` または `binaryMessage.context.topic` から取得します。

## AWS IoT Core MQTT

印刷 [pp. 1760–1768][p1760]、[pp. 1778–1780][p1778]、[pp. 1795–1796][p1795]。コンポーネントは MQTT IPC サービスを使い、AWS IoT Core に発行したり、他の送信元からのメッセージをトピック購読で受け取ったりできます。AWS IoT Core の MQTT 実装は [MQTT][mqtt] を参照してください。

> 注記（p. 1760）。この IPC サービスの相手は AWS IoT Core です。コアデバイス上のコンポーネント同士でメッセージを交換する方法は [ローカル Pub/Sub](#ローカル-pubsub) を参照してください。

原典のトピック順は最小 SDK バージョン、Authorization、`PublishToIoTCore`、`SubscribeToIoTCore`、`SubscribeToIoTCoreConnectionStatus`、[例][cloud-examples] です。

### AWS IoT Core MQTT の最小 SDK バージョン

印刷 [pp. 1760–1761][p1760]。AWS IoT Core MQTT の発行・購読で使用できる最小版です。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Greengrass コンポーネント SDK (C、C++、Rust)][gg-sdk] | v1.0.0 |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.2.10 |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.5.3 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.17.0 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.12.0 |

### AWS IoT Core MQTT の Authorization

印刷 [pp. 1761–1766 冒頭][p1761]。トピックでの送受信を許可する認可ポリシーをコンポーネントに定義します。IPC サービス識別子は `aws.greengrass.ipc.mqttproxy` です。

| 運用 | 説明 | リソース |
| --- | --- | --- |
| `aws.greengrass#PublishToIoTCore` | 指定トピックへの AWS IoT Core MQTT 発行を許可 | `test/topic` などのトピック文字列。全トピックなら `*`。MQTT ワイルドカード `#` と `+` で複数のリソースを照合できます。 |
| `aws.greengrass#SubscribeToIoTCore` | 指定トピックの AWS IoT Core MQTT 購読を許可 | `test/topic` などのトピック文字列。全トピックなら `*`。MQTT ワイルドカード `#` と `+` で複数のリソースを照合できます。 |
| `*` | 指定トピックの AWS IoT Core MQTT 発行・購読を許可 | `test/topic` などのトピック文字列。全トピックなら `*`。MQTT ワイルドカード `#` と `+` で複数のリソースを照合できます。 |

#### MQTT ワイルドカード

印刷 [p. 1762][p1762]。ポリシーが許可する MQTT フィルターに一致するトピックを発行・購読できます。原典例の `test/topic/#` は、同じフィルターでの購読と、`test/topic/filter` への発行・購読を許可します。実際の発行リクエストには具体的なトピック名を使います。

#### レシピ変数

印刷 [p. 1762][p1762]。Nucleus v2.6.0 以降でポリシーに `{iot:thingName}` を使えば、コアデバイス群で一つの定義を共有しながら各デバイス自身の名前を含むトピックに限定できます。原典例は `devices/{iot:thingName}/messages` です。一般の [レシピ変数の版と補間設定](#承認ポリシーの-recipe-変数) と、[レシピ変数][recipe-vars]、[マージ更新での利用][merge-vars] を参照してください。

#### AWS IoT Core MQTT の承認ポリシーの例

**アクセス制限なし**（p. 1763）。全トピックの発行・購読を許可する原典例です。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.mqttproxy": {
      "com.example.MyIoTCorePubSubComponent:mqttproxy:1": {
        "policyDescription": "Allows access to publish/subscribe to all topics.",
        "operations": [
          "aws.greengrass#PublishToIoTCore",
          "aws.greengrass#SubscribeToIoTCore"
        ],
        "resources": [
          "*"
        ]
      }
    }
  }
}
```

```yaml
---
accessControl:
  aws.greengrass.ipc.mqttproxy:
    com.example.MyIoTCorePubSubComponent:mqttproxy:1:
      policyDescription: Allows access to publish/subscribe to all topics.
      operations:
        - aws.greengrass#PublishToIoTCore
        - aws.greengrass#SubscribeToIoTCore
      resources:
        - "*"
```

原典の YAML（p. 1763）は `resources` の字下げが崩れています。JSON と同じ構造になるよう、`operations` と同じ階層に整えました。

**アクセス制限あり**（pp. 1763–1764）。`factory/1/events` と `factory/1/actions` の発行・購読を許可します。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.mqttproxy": {
      "com.example.MyIoTCorePubSubComponent:mqttproxy:1": {
        "policyDescription": "Allows access to publish/subscribe to factory 1 topics.",
        "operations": [
          "aws.greengrass#PublishToIoTCore",
          "aws.greengrass#SubscribeToIoTCore"
        ],
        "resources": [
          "factory/1/actions",
          "factory/1/events"
        ]
      }
    }
  }
}
```

```yaml
---
accessControl:
  aws.greengrass.ipc.mqttproxy:
    "com.example.MyIoTCorePubSubComponent:mqttproxy:1":
      policyDescription: Allows access to publish/subscribe to factory 1 topics.
      operations:
        - aws.greengrass#PublishToIoTCore
        - aws.greengrass#SubscribeToIoTCore
      resources:
        - factory/1/actions
        - factory/1/events
```

**コアデバイスのグループ**（pp. 1765–1766）。実行中のコアデバイス名を含むトピックで発行・購読を許可します。

> 重要（p. 1765）。Nucleus v2.6.0 で `{iot:thingName}` を含む大部分のレシピ変数のコンポーネント設定でのサポートが追加されました。この例は同版以降の機能を使います。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.mqttproxy": {
      "com.example.MyIoTCorePubSubComponent:mqttproxy:1": {
        "policyDescription": "Allows access to publish/subscribe to all topics.",
        "operations": [
          "aws.greengrass#PublishToIoTCore",
          "aws.greengrass#SubscribeToIoTCore"
        ],
        "resources": [
          "factory/1/devices/{iot:thingName}/controls"
        ]
      }
    }
  }
}
```

```yaml
---
accessControl:
  aws.greengrass.ipc.mqttproxy:
    "com.example.MyIoTCorePubSubComponent:mqttproxy:1":
      policyDescription: Allows access to publish/subscribe to all topics.
      operations:
        - aws.greengrass#PublishToIoTCore
        - aws.greengrass#SubscribeToIoTCore
      resources:
        - factory/1/devices/{iot:thingName}/controls
```

説明フィールド `policyDescription` は原典どおりです。グループ例の実際の許可範囲は `resources` のトピックで決まります。

### PublishToIoTCore

印刷 [pp. 1766–1768][p1766]。AWS IoT Core のトピックに MQTT メッセージを発行します。

- 原典の割当値は毎秒 100 トランザクションです。超過すると Greengrass デバイスで処理用のキューに入ります。データ割当は毎秒 512 KB、アカウント全体では毎秒 20,000 パブリッシュ（一部リージョンでは 2,000）です。
- これらの割当を超えると、Greengrass デバイスは AWS IoT Core への発行を制限し、メモリ内のスプーラに格納します。既定は 2.5 MB。満杯になると新しいメッセージは拒否されます。容量は増やせます。原典は満杯と増量を避けるため、発行を毎秒 100 要求以下にするよう案内しています。
- より高い頻度やサイズが必要な場合、原典はストリームマネージャーを使って Kinesis Data Streams に送る選択肢を挙げています。ストリームマネージャーは大量のデータを AWS クラウドへ送るためのコンポーネントです。[データストリームの管理][stream-manager]

公開英語 IPC ガイドは「512 Kb」「2.5 Mb」と表記しています。サービスの [公開クォータ表][quotas] の接続当たりスループットは 512 Kilobytes/秒、Nucleus の [公開設定][nucleus-config] で `mqtt.spooler.maxSizeInBytes` の既定は 2,621,440 バイト（2.5 MB 表記）です。同クォータ表で 100/秒は接続単位、20,000/秒（指定リージョンでは 2,000/秒）はアカウント単位です。端末のスプーラによる待機と、AWS IoT Core 側でクォータを超えた要求の破棄は別の処理です。

#### PublishToIoTCore のリクエスト

1. `topicName`（Python `topic_name`）は発行先トピックです。
2. `qos` は MQTT の `QOS` 列挙値です。`AT_MOST_ONCE` は QoS 0（配信は最大 1 回）、`AT_LEAST_ONCE` は QoS 1（配信は少なくとも 1 回）です。
3. `payload`（オプション）は BLOB です。

以下の追加フィールドは Nucleus v2.10.0 以降で MQTT 5 を使う場合に有効です。MQTT 3.1.1 では無視されます。使用する AWS IoT Device SDK の最小版は次のとおりです。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.15.0 |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.13.0 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.24.0 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.13.0 |

1. `payloadFormat`（オプション）はペイロードの形式です。省略時は `BYTES` です。`BYTES` はバイナリ BLOB、`UTF8` は UTF-8 文字列です。
2. `retain`（オプション）は発行時の MQTT 保持オプションを `true` にするかを示します。
3. `userProperties`（オプション）は送信するアプリケーション固有の `UserProperty` のリストです。各オブジェクトの定義は次のとおりです。

   ```yaml
   UserProperty:
     key: string
     value: string
   ```

4. `messageExpiryIntervalSeconds`（オプション）はメッセージが期限切れとなり、サーバーが削除するまでの秒数です。設定しなければメッセージは期限切れになりません。
5. `correlationData`（オプション）は要求と応答の関連付けに使用できる、リクエストに付加する情報です。
6. `responseTopic`（オプション）は応答に使用するトピックです。
7. `contentType`（オプション）はメッセージ内容の種類を表すアプリケーション固有の識別子です。

#### PublishToIoTCore の応答

応答に情報はありません。印刷 p. 1768 中段から言語別の「例」が始まります。

### SubscribeToIoTCore

印刷 [pp. 1778–1780][p1778]。AWS IoT Core のトピックまたはトピックフィルターを購読します。コンポーネントのライフサイクル終了時に Core ソフトウェアが購読を削除します。この操作はイベントをストリーミングします。イベント・エラー・ストリーム終了を扱う応答ハンドラーを定義します。[IPC イベントストリーム][ipc-stream] を参照してください。イベント型は `IoTCoreMessage` です。

#### SubscribeToIoTCore のリクエスト

1. `topicName`（Python `topic_name`）は購読先トピックです。MQTT ワイルドカード `#`・`+` で複数トピックを購読できます。
2. `qos` は MQTT の `QOS` 列挙値です。`AT_MOST_ONCE` は QoS 0（配信は最大 1 回）、`AT_LEAST_ONCE` は QoS 1（配信は少なくとも 1 回）です。

#### SubscribeToIoTCore の応答

`messages` は `IoTCoreMessage` のストリームです。各イベントの `message` は `MQTTMessage` です。

1. `topicName`（Python `topic_name`）は発行されたトピックです。
2. `payload`（オプション）は BLOB です。

以下の追加フィールドは Nucleus v2.10.0 以降で MQTT 5 を使う場合に有効です。MQTT 3.1.1 では無視されます。使用する AWS IoT Device SDK の最小版は次のとおりです（p. 1779）。

| SDK | 最小バージョン |
| --- | --- |
| [AWS IoT Device SDK for Python v2][py-sdk] | v1.15.0 |
| [AWS IoT Device SDK for Java v2][java-sdk] | v1.13.0 |
| [AWS IoT Device SDK for C++ v2][cpp-sdk] | v1.24.0 |
| [AWS IoT Device SDK for JavaScript v2][js-sdk] | v1.13.0 |

1. `payloadFormat`（オプション）はペイロードの形式です。省略時は `BYTES` です。`BYTES` はバイナリ BLOB、`UTF8` は UTF-8 文字列です。
2. `retain`（オプション）は発行時の MQTT 保持オプションを `true` にするかを示します。
3. `userProperties`（オプション）は送信するアプリケーション固有の `UserProperty` のリストです。各オブジェクトの定義は次のとおりです。

   ```yaml
   UserProperty:
     key: string
     value: string
   ```

4. `messageExpiryIntervalSeconds`（オプション）はメッセージが期限切れとなり、サーバーが削除するまでの秒数です。設定しなければメッセージは期限切れになりません。
5. `correlationData`（オプション）は要求と応答の関連付けに使用できる、リクエストに付加する情報です。
6. `responseTopic`（オプション）は応答に使用するトピックです。
7. `contentType`（オプション）はメッセージ内容の種類を表すアプリケーション固有の識別子です。

印刷 p. 1780 中段から言語別の「例」が始まります。

### SubscribeToIoTCoreConnectionStatus

印刷 [pp. 1795–1796][p1795]。コアデバイスと AWS IoT Core の MQTT 接続状態を購読します。最初のイベントは現在の状態です。その後は接続・切断のたびにイベントが届きます。この操作はイベントをストリーミングします。イベント・エラー・ストリーム終了を扱う応答ハンドラーを定義します。[IPC イベントストリーム][ipc-stream] を参照してください。イベント型は `IoTCoreConnectionStatusEvent` です。

> 注記（p. 1795）。MQTT トピックデータを公開しないローカル情報操作なので、コンポーネントレシピで `accessControl` 項目を定義せずに呼び出せます。

**リクエスト**。パラメータはありません。

**応答**。各 `IoTCoreConnectionStatusEvent` の `connectionStatusEvent`（Python `connection_status_event`）は `ConnectionStatusEvent` です。その `status` はコアデバイスと AWS IoT Core 間の MQTT 接続状態を表す `ConnectionStatus` 列挙値で、接続中の `CONNECTED` または切断中の `DISCONNECTED` を返します。

**イベントの例**（p. 1796）。ストリームのイベントは `IoTCoreConnectionStatusEvent` の JSON シリアル化です。`connectionStatusEvent` キーでイベント型を識別します。購読時に接続中である場合と再接続時の例です。

```json
{
  "connectionStatusEvent": {
    "status": "CONNECTED"
  }
}
```

MQTT 接続が失われた場合の例です。

```json
{
  "connectionStatusEvent": {
    "status": "DISCONNECTED"
  }
}
```

## A9E向け設計補足

### 経路と権限の比較

ローカル IPC のブローカーは Greengrass 内部の Pub/Sub サービスです。LAN 上の MQTT クライアントデバイスが接続するローカル MQTT ブローカーは別の機能です。クラウド MQTT ではコンポーネントが同じコア上の IPC ソケットに接続し、Nucleus がコアデバイスの接続 ID と証明書で AWS IoT Core の MQTT ブローカーと通信します。[通信経路の全体図](../fundamentals/architecture.md) ｜ [デバイス証明書と IoT ポリシー](../security/device-identity.md)

| 判断項目 | 同じ A9E 内で中継 | AWS IoT Core へ送受信 |
| --- | --- | --- |
| IPC サービス | `aws.greengrass.ipc.pubsub` | `aws.greengrass.ipc.mqttproxy` |
| 操作（`aws.greengrass#` に続く名前） | `PublishToTopic`、`SubscribeToTopic` | `PublishToIoTCore`、`SubscribeToIoTCore` |
| ポリシーの適用層 | 送信元・受信先それぞれのコンポーネントの `accessControl` | コンポーネントの `accessControl` と、コアデバイス証明書に適用する AWS IoT ポリシー |
| IPC のトピックとリソース | 要求は `topic`。Nucleus v2.6.0 以降は購読に `#`・`+` を使えます。ポリシー上の `#`・`+` はリテラルで、許可したフィルター自体を指定します | 要求は `topicName`。発行はトピック名、購読はトピック名または MQTT フィルター。IPC ポリシーでは `#`・`+` をフィルターとして照合します |
| 全リソースと部分一致 | 単独の `*` は全リソース。Nucleus v2.6.0 以降は部分一致も可 | 一般の IPC の `*` 条件に加え、MQTT のワイルドカード。AWS IoT ポリシーの ARN では IAM 形式の `*`・`?` を使い、`#`・`+` はリテラル |
| 版による主な差 | Java/Python の IPC V2 を使う場合は接続表の版。Nucleus v2.6.0 以降かつ対応 SDK で `receiveMode`／`context` | Java/Python の IPC V2 を使う場合は接続表の版。Nucleus v2.6.0 以降と補間設定で `{iot:thingName}`、Nucleus v2.10.0 以降・MQTT 5・対応 SDK で追加フィールド |
| QoS | リクエストに MQTT QoS のフィールドなし | `qos` に `AT_MOST_ONCE`（0）または `AT_LEAST_ONCE`（1）。QoS 1 は重複配信を許容 |
| 発行フォーマット | JSON オブジェクトまたは BLOB の一方 | 任意の BLOB。対応する MQTT 5 追加フィールドは前掲の定義を参照 |

根拠は「IPC クライアントのバージョン」「サポートされている SDK」「IPC サービスに接続」「IPC オペレーションの許可」（印刷 pp. 1663–1678 冒頭）と、ローカル Pub/Sub／AWS IoT Core MQTT の上記各操作・認可節です。AWS 側のアクションと ARN は公開 AWS IoT Core 文書を参照しました。[AWS IoT ポリシーのアクション][iot-actions] ｜ [発行・購読とワイルドカード][iot-policy]

### シナリオ 1　同じ A9E 内でセンサー値を渡す

架空の `com.example.A9E.Sensor` が `a9e/demo/local/temperature` へ発行し、同じ A9E の `com.example.A9E.Display` がそのトピックを購読します。購読が成立してから発行する流れです。

```mermaid
sequenceDiagram
    box A9E 上
        participant S as Sensor コンポーネント
        participant L as Nucleus 内のローカル Pub/Sub
        participant D as Display コンポーネント
    end
    D->>L: IPC SubscribeToTopic
    Note over D,L: Display の accessControl で購読を認可
    S->>L: IPC PublishToTopic
    Note over S,L: Sensor の accessControl で発行を認可
    L-->>D: ローカルトピックのイベント
```

図 1。A9E 上のコンポーネント間 IPC の独自例。根拠は印刷 pp. 1695–1701、1709–1713。

| 主体 | IPC サービス | 許可する操作 | 許可するリソース |
| --- | --- | --- | --- |
| Sensor | `aws.greengrass.ipc.pubsub` | `aws.greengrass#PublishToTopic` | `a9e/demo/local/temperature` |
| Display | `aws.greengrass.ipc.pubsub` | `aws.greengrass#SubscribeToTopic` | 同一の固定トピック |

この経路のメッセージ交換に AWS IoT の発行・購読権限は不要です。架空の設定例の各 `accessControl` は、それぞれのコンポーネントの `ComponentConfiguration.DefaultConfiguration` に置きます。以下はコンポーネントと設定の対応を示す JSON です。

```json
{
  "com.example.A9E.Sensor": {
    "accessControl": {
      "aws.greengrass.ipc.pubsub": {
        "com.example.A9E.Sensor:pubsub:1": {
          "policyDescription": "Publish local temperature",
          "operations": ["aws.greengrass#PublishToTopic"],
          "resources": ["a9e/demo/local/temperature"]
        }
      }
    }
  },
  "com.example.A9E.Display": {
    "accessControl": {
      "aws.greengrass.ipc.pubsub": {
        "com.example.A9E.Display:pubsub:1": {
          "policyDescription": "Subscribe to local temperature",
          "operations": ["aws.greengrass#SubscribeToTopic"],
          "resources": ["a9e/demo/local/temperature"]
        }
      }
    }
  }
}
```

### シナリオ 2　A9E から AWS IoT Core に送信する

架空の `com.example.A9E.Telemetry` が `a9e/demo/core-01/telemetry` だけへ QoS 1 で発行します。例では MQTT のクライアント ID を `a9e-demo-core-01` とします。クラウドに届くデータは重複し得るため、送信前後で同じイベントを識別できる ID をペイロードに含める設計が可能です。

```mermaid
sequenceDiagram
    box A9E 上
        participant A as Telemetry コンポーネント
        participant N as Nucleus の MQTT プロキシ
    end
    participant B as AWS IoT Core MQTT ブローカー
    N->>B: コアの証明書で TLS、MQTT CONNECT
    Note over N,B: AWS IoT ポリシーの iot:Connect
    A->>N: IPC PublishToIoTCore、QoS 1
    Note over A,N: Telemetry の accessControl で発行を認可
    N->>B: MQTT PUBLISH、QoS 1
    Note over N,B: AWS IoT ポリシーの iot:Publish
    B-->>N: MQTT PUBACK
```

図 2。A9E から AWS IoT Core に発行する独自例。根拠は印刷 pp. 1760–1768 と AWS IoT Core の [MQTT][mqtt]、[ポリシーアクション][iot-actions]。図の PUBACK は Nucleus とブローカーの間の応答で、IPC 応答のフィールドではありません。

| 主体・認可層 | 操作 | リソース |
| --- | --- | --- |
| Telemetry の `accessControl` | `aws.greengrass.ipc.mqttproxy` の `aws.greengrass#PublishToIoTCore` | `a9e/demo/core-01/telemetry` |
| コアデバイスの AWS IoT ポリシー | `iot:Connect` | `arn:aws:iot:<REGION>:<ACCOUNT_ID>:client/a9e-demo-core-01` |
| コアデバイスの AWS IoT ポリシー | `iot:Publish` | `arn:aws:iot:<REGION>:<ACCOUNT_ID>:topic/a9e/demo/core-01/telemetry` |

コンポーネントの既定設定の抜粋です。

```json
{
  "accessControl": {
    "aws.greengrass.ipc.mqttproxy": {
      "com.example.A9E.Telemetry:mqttproxy:1": {
        "policyDescription": "Publish telemetry to one cloud topic",
        "operations": ["aws.greengrass#PublishToIoTCore"],
        "resources": ["a9e/demo/core-01/telemetry"]
      }
    }
  }
}
```

この送信経路に必要なクラウド側の許可だけを表に示しています。Greengrass のデプロイ等に必要な既存の運用権限は [デバイスの ID と権限](../security/device-identity.md) を参照してください。クラウドから `a9e/demo/core-01/commands` を購読する要件が生じた場合は、その固定トピックに IPC の `SubscribeToIoTCore` を許可し、コア側に `iot:Subscribe` の `topicfilter/a9e/demo/core-01/commands` と `iot:Receive` の `topic/a9e/demo/core-01/commands` を追加します。RETAIN 付きの発行には別途 `iot:RetainPublish` も必要です。[AWS IoT ポリシーのアクション][iot-actions]

### Nucleus・Lite と ABOS で確認すること

資料上、Nucleus Lite は基本のローカル Pub/Sub と AWS IoT Core MQTT の 4 操作をサポートし、互換性表のクラウド MQTT は MQTT 5 拡張を除きます。同梱版の Lite 対応 IPC 一覧（印刷 pp. 16–18）からは接続状態購読の対応を確定できません。ここで示した Nucleus の版条件、既定値、スプーラ挙動を Lite にそのまま適用できるかは、選ぶ Lite 版の資料・実装で個別に確認します。[ランタイムの選定と原典表](../fundamentals/runtime-selection.md) ｜ [公開 Lite ドキュメント][lite]

A9E 固有の未確認項目は、ABOS の版と CPU／ABI に合う SDK・成果物、採用するランタイムと版、コンポーネント実行ユーザーと IPC ソケットの可視性、Podman 等で分離する場合のソケットとランタイム発行の認証環境変数の引き渡し、再起動後の設定保持です。クラウド経路では、加えて時刻・DNS・送信経路・TLS とコアの証明書に適用するポリシーが必要です。今回の確認は同梱資料・公開資料・静的な例に限ります。[A9E・ABOS 実行要件](../fundamentals/a9e-requirements.md) ｜ [コンテナからの IPC](../components/runtime-permissions.md#docker-コンテナコンポーネントでプロセス間通信の使用) ｜ [通信先とポート](../security/connectivity.md)

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[ipc]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interprocess-communication.html
[local]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-publish-subscribe.html
[cloud]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-iot-core-mqtt.html
[ipc-connect]: https://docs.aws.amazon.com/greengrass/v2/developerguide/interprocess-communication.html#ipc-service-connect
[ipc-stream]: https://docs.aws.amazon.com/greengrass/v2/developerguide/interprocess-communication.html#ipc-subscribe-operations
[local-publish]: https://docs.aws.amazon.com/greengrass/v2/developerguide/ipc-publish-subscribe.html#ipc-operation-publishtotopic
[local-subscribe]: https://docs.aws.amazon.com/greengrass/v2/developerguide/ipc-publish-subscribe.html#ipc-operation-subscribetotopic
[local-examples]: https://docs.aws.amazon.com/greengrass/v2/developerguide/ipc-publish-subscribe.html#ipc-publish-subscribe-examples
[cloud-examples]: https://docs.aws.amazon.com/greengrass/v2/developerguide/ipc-iot-core-mqtt.html#ipc-iot-core-mqtt-examples
[defer]: https://docs.aws.amazon.com/greengrass/v2/developerguide/defer-component-updates-tutorial.html
[client-tutorial]: https://docs.aws.amazon.com/greengrass/v2/developerguide/client-devices-tutorial.html
[recipe-vars]: https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html
[merge-vars]: https://docs.aws.amazon.com/greengrass/v2/developerguide/update-component-configurations.html
[stream-manager]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-data-streams.html
[gg-sdk]: https://github.com/aws-greengrass/aws-greengrass-component-sdk
[java-sdk]: https://github.com/aws/aws-iot-device-sdk-java-v2
[py-sdk]: https://github.com/aws/aws-iot-device-sdk-python-v2
[cpp-sdk]: https://github.com/aws/aws-iot-device-sdk-cpp-v2
[js-sdk]: https://github.com/aws/aws-iot-device-sdk-js-v2
[js-ipc]: https://github.com/aws/aws-iot-device-sdk-js-v2/blob/main/documents/GreengrassIPC.md
[js-export]: https://github.com/aws/aws-iot-device-sdk-js-v2/blob/v1.12.0/lib/index.ts
[js-create]: https://github.com/aws/aws-iot-device-sdk-js-v2/blob/v1.12.0/lib/greengrasscoreipc.ts
[nucleus-config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-component-configuration
[lite]: https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-lite-component.html
[quotas]: https://docs.aws.amazon.com/general/latest/gr/iot-core.html#message-broker-limits
[mqtt]: https://docs.aws.amazon.com/iot/latest/developerguide/mqtt.html
[iot-policy]: https://docs.aws.amazon.com/iot/latest/developerguide/pub-sub-policy.html
[iot-actions]: https://docs.aws.amazon.com/iot/latest/developerguide/iot-policy-actions.html
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[p1663]: ../../../../greengrass-v2-developer-guide.pdf#page=1687
[p1664]: ../../../../greengrass-v2-developer-guide.pdf#page=1688
[p1665]: ../../../../greengrass-v2-developer-guide.pdf#page=1689
[p1671]: ../../../../greengrass-v2-developer-guide.pdf#page=1695
[p1695]: ../../../../greengrass-v2-developer-guide.pdf#page=1719
[p1709]: ../../../../greengrass-v2-developer-guide.pdf#page=1733
[p1760]: ../../../../greengrass-v2-developer-guide.pdf#page=1784
[p1778]: ../../../../greengrass-v2-developer-guide.pdf#page=1802
[p1795]: ../../../../greengrass-v2-developer-guide.pdf#page=1819
[p1666]: ../../../../greengrass-v2-developer-guide.pdf#page=1690
[p1667]: ../../../../greengrass-v2-developer-guide.pdf#page=1691
[p1670]: ../../../../greengrass-v2-developer-guide.pdf#page=1694
[p1673]: ../../../../greengrass-v2-developer-guide.pdf#page=1697
[p1674]: ../../../../greengrass-v2-developer-guide.pdf#page=1698
[p1696]: ../../../../greengrass-v2-developer-guide.pdf#page=1720
[p1699]: ../../../../greengrass-v2-developer-guide.pdf#page=1723
[p1761]: ../../../../greengrass-v2-developer-guide.pdf#page=1785
[p1762]: ../../../../greengrass-v2-developer-guide.pdf#page=1786
[p1766]: ../../../../greengrass-v2-developer-guide.pdf#page=1790
