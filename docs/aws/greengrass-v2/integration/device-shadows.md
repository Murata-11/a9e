# デバイスシャドウとクラウド同期

原典は Amazon Web Services, Inc. and/or its affiliates の [AWS IoT Greengrass デベロッパーガイド、バージョン 2 日本語版](../../../../greengrass-v2-developer-guide.pdf#page=2030)「デバイスシャドウとやり取り」です。印刷 pp. 2006–2013 は、ファイル先頭を 1 とする PDF 通し 2030–2037 ページです。p. 2006 の章見出しから p. 2013 の競合規則末尾までを収録します。p. 2014（PDF 2038）で「Greengrass コアデバイスでのデータストリームの管理」が始まります。

原典 © 2026 Amazon Web Services, Inc. and/or its affiliates. [AWS Site Terms](https://aws.amazon.com/terms/) の「License and Site Access」に従い、本ページの AWS 文書に由来する改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、原典から再掲した設定コードは [MIT-0](https://spdx.org/licenses/MIT-0.html) です。改編箇所は PDF 固有の折り返し・ヘッダー・フッターの Markdown 化、原典参照のリンク化、日本語の語順・用語・同期節の見出しの整形、設定 JSON の改ページの結合と字下げです。設計用の表・例・図は「A9E向け設計補足」以下に追加しています。対応する [AWS 公開版の章](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interact-with-shadows.html)も参照できます。

## デバイスシャドウとやり取り

印刷 [p. 2006（PDF 2030）](../../../../greengrass-v2-developer-guide.pdf#page=2030)

Greengrass コアデバイスはコンポーネントを使用して、[AWS IoT デバイスシャドウ](https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html)とやり取りできます。「シャドウ」は、AWS IoT モノの現在または目的の状態に関する情報を保存する JSON ドキュメントです。シャドウは、デバイスが AWS IoT に接続されているかどうかにかかわらず、他の AWS IoT Greengrass コンポーネントでデバイスの状態を利用できるようにします。AWS IoT デバイスはそれぞれ従来の名前なしシャドウを持ち、デバイスごとに名前付きシャドウを複数作成することもできます。

デバイスおよびサービスは、MQTT と[予約された MQTT シャドウトピック](https://docs.aws.amazon.com/iot/latest/developerguide/reserved-topics.html#reserved-topics-shadow)、[Device Shadow REST API](https://docs.aws.amazon.com/iot/latest/developerguide/device-shadow-rest-api.html) を使用する HTTP、[AWS CLI for AWS IoT](https://awscli.amazonaws.com/v2/documentation/api/latest/reference/iot-data/index.html) を使用して、クラウドシャドウを作成、更新、削除できます。

[シャドウマネージャー](../../../../greengrass-v2-developer-guide.pdf#page=1273)コンポーネントを使用すると、Greengrass コンポーネントは[ローカルシャドウサービス](../../../../greengrass-v2-developer-guide.pdf#page=1880)とローカルのパブリッシュ／サブスクライブ（Pub/Sub）シャドウトピックで、ローカルシャドウを作成、更新、削除できます。シャドウマネージャーは、ローカルシャドウドキュメントのコアデバイスへの保存を管理し、クラウドシャドウとの状態同期を処理します。

シャドウマネージャーは、コアに接続する[クライアントデバイス](../../../../greengrass-v2-developer-guide.pdf#page=1946)のローカルシャドウも管理できます。そのためには、ローカル MQTT ブローカーとローカル Pub/Sub サービスの間でメッセージを中継するよう [MQTT ブリッジコンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=1170)を設定します。詳しくは「[クライアントデバイスシャドウとやり取りして同期する](../../../../greengrass-v2-developer-guide.pdf#page=2006)」を参照してください。

AWS IoT デバイスシャドウの概念は AWS IoT デベロッパーガイドの「[AWS IoT Device Shadow service](https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html)」を参照してください。

トピック

- [コンポーネントのシャドウとやり取りする](#コンポーネントのシャドウとやり取りする)
- [ローカルデバイスシャドウを AWS IoT Core と同期する](#ローカルデバイスシャドウを-aws-iot-core-と同期する)

## コンポーネントのシャドウとやり取りする

印刷 [pp. 2007–2009 冒頭（PDF 2031–2033）](../../../../greengrass-v2-developer-guide.pdf#page=2031)

ローカルシャドウサービスを使用して、ローカルシャドウドキュメントやクライアントデバイスのシャドウドキュメントを読み取り、変更するカスタムコンポーネント（Lambda 関数コンポーネントなど）を開発できます。

カスタムコンポーネントは、AWS IoT Device SDK または AWS IoT Greengrass コンポーネント SDK の AWS IoT Greengrass Core IPC ライブラリを使用してローカルシャドウサービスとやり取りします。シャドウマネージャーコンポーネントを使用すると、コアデバイスでローカルシャドウサービスを有効にできます。

コアデバイスにシャドウマネージャーをデプロイするには、`aws.greengrass.ShadowManager` を含む[デプロイを作成](../../../../greengrass-v2-developer-guide.pdf#page=1573)します。

> **注記（p. 2007）**
>
> 既定では、シャドウマネージャーのデプロイによってローカルシャドウ操作のみが有効になります。コアデバイスやクライアントデバイスのシャドウ状態を対応する AWS IoT Core のクラウドシャドウドキュメントに同期するには、`synchronize` を含む設定の更新が必要です。[同期の節](#ローカルデバイスシャドウを-aws-iot-core-と同期する)を参照してください。

トピック

- [シャドウの状態の取得と変更](#シャドウの状態の取得と変更)
- [シャドウの状態の変化に対応する](#シャドウの状態の変化に対応する)

### シャドウの状態の取得と変更

印刷 [pp. 2007 末尾–2008 前半（PDF 2031–2032）](../../../../greengrass-v2-developer-guide.pdf#page=2031)

シャドウ IPC 操作は、ローカルシャドウドキュメントから状態情報を取得し、更新します。シャドウマネージャーコンポーネントは、ドキュメントをコアデバイスに保存します。

ローカルシャドウの状態を変更する手順

1. カスタムコンポーネントのレシピに承認ポリシーを追加し、ローカルシャドウトピックに関するメッセージを受信できるようにします。[ローカルシャドウ IPC 承認ポリシーの例](../../../../greengrass-v2-developer-guide.pdf#page=1885)を参照してください。
2. シャドウ IPC 操作を使用して、シャドウの状態情報を取得および変更します。コンポーネントコードでの操作方法は「[ローカルシャドウとやり取り](../../../../greengrass-v2-developer-guide.pdf#page=1880)」を参照してください。

> **注記（p. 2008 前半）**
>
> コアデバイスがクライアントデバイスシャドウとやり取りするには、MQTT ブリッジも設定してデプロイします。「[シャドウマネージャーがクライアントデバイスと通信できるようにする](../../../../greengrass-v2-developer-guide.pdf#page=2007)」を参照してください。

### シャドウの状態の変化に対応する

印刷 [pp. 2008 後半–2009 冒頭（PDF 2032–2033）](../../../../greengrass-v2-developer-guide.pdf#page=2032)

Greengrass コンポーネントはコアデバイスでの通信にローカル Pub/Sub インターフェイスを使います。カスタムコンポーネントがシャドウの状態変更に対応できるようにするには、ローカルの Pub/Sub トピックを購読します。これにより、ローカルシャドウトピックに関するメッセージを受信し、処理できます。

ローカルシャドウトピックは AWS IoT デバイスシャドウの MQTT トピックと同じ形式です。AWS IoT デベロッパーガイドの「[Device Shadow MQTT topics](https://docs.aws.amazon.com/iot/latest/developerguide/device-shadow-mqtt.html)」を参照してください。

ローカルシャドウの状態変化に対応する手順

1. カスタムコンポーネントのレシピにアクセスコントロールポリシーを追加し、ローカルシャドウトピックに関するメッセージを受信できるようにします。[ローカルシャドウ IPC 承認ポリシーの例](../../../../greengrass-v2-developer-guide.pdf#page=1885)を参照してください。
2. コンポーネントでカスタムアクションを開始するには、メッセージを受信するシャドウトピックを `SubscribeToTopic` IPC 操作で購読します。コンポーネントコードでの操作方法は「[ローカルメッセージをパブリッシュ／サブスクライブする](../../../../greengrass-v2-developer-guide.pdf#page=1719)」を参照してください。
3. Lambda 関数を呼び出すには、イベントソース設定でシャドウトピック名を指定し、ローカル Pub/Sub トピックであることを指定します。Lambda 関数コンポーネントの作成方法は「[AWS Lambda 関数を実行する](../../../../greengrass-v2-developer-guide.pdf#page=1651)」を参照してください。

> **注記（p. 2009 冒頭）**
>
> コアデバイスがクライアントデバイスシャドウとやり取りするには、MQTT ブリッジも設定してデプロイします。「[シャドウマネージャーがクライアントデバイスと通信できるようにする](../../../../greengrass-v2-developer-guide.pdf#page=2007)」を参照してください。

## ローカルデバイスシャドウを AWS IoT Core と同期する

印刷 [pp. 2009–2013（PDF 2033–2037）](../../../../greengrass-v2-developer-guide.pdf#page=2033)。原典の見出しは「ローカルデバイスシャドウを と同期する AWS IoT Core」です。

シャドウマネージャーコンポーネントにより、AWS IoT Greengrass はローカルデバイスシャドウの状態を AWS IoT Core と同期できます。シャドウマネージャーの設定に同期パラメータを含め、デバイスの AWS IoT モノの名前と同期するシャドウを指定します。原典 p. 2009 の導入では `synchronization` と表記されています。設定キーは p. 2007 の注記、p. 2010 の手順、pp. 2011–2012 の設定例に示される `synchronize` です。

同期を設定すると、指定したシャドウの状態変更はローカルとクラウドのどちらで発生しても同期されます。この導入の説明は既定の双方向の場合に該当し、片方向を指定した場合は「[ローカルシャドウを同期する](#ローカルシャドウを同期する)」の方向設定が適用されます。

リアルタイムと定期間隔から同期方式を指定できます。既定はリアルタイムで、更新が発生するたびにコアデバイスは AWS IoT Core と更新を送受信します。定期間隔を指定すると、帯域幅の使用量と料金を削減できます。

トピック

- [前提条件](#前提条件)
- [シャドウマネージャーコンポーネントを設定する](#シャドウマネージャーコンポーネントを設定する)
- [ローカルシャドウを同期する](#ローカルシャドウを同期する)
- [シャドウマージの競合動作](#シャドウマージの競合動作)

### 前提条件

印刷 [p. 2010（PDF 2034）](../../../../greengrass-v2-developer-guide.pdf#page=2034)

ローカルシャドウを AWS IoT Core と同期するには、Greengrass コアデバイスの AWS IoT ポリシーで次のシャドウポリシーアクションを許可します。

- `iot:GetThingShadow`
- `iot:UpdateThingShadow`
- `iot:DeleteThingShadow`

関連情報

- [AWS IoT Core ポリシーアクション](https://docs.aws.amazon.com/iot/latest/developerguide/iot-policy-actions.html)
- [AWS IoT Greengrass V2 コアデバイスの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)
- [コアデバイスの AWS IoT ポリシーを更新する](../security/device-identity.md#コアデバイスの-aws-iot-ポリシーを更新する)
- [シャドウ同期で 403 が出る場合のログと確認先](../operations/troubleshooting.md#シャドウ同期と証明書の権限)（原典の印刷 p. 2509）

### シャドウマネージャーコンポーネントを設定する

印刷 [pp. 2010 後半–2012 冒頭（PDF 2034–2036）](../../../../greengrass-v2-developer-guide.pdf#page=2034)

シャドウマネージャーには、ローカルシャドウの状態情報を AWS IoT Core のクラウドシャドウに同期するため、シャドウ名のマッピングのリストが必要です。`aws.greengrass.ShadowManager` を含む[デプロイを作成](../../../../greengrass-v2-developer-guide.pdf#page=1573)し、そのコンポーネント設定の `synchronize` パラメータで同期するシャドウを指定します。

> **注記（p. 2010）**
>
> コアデバイスがクライアントデバイスシャドウとやり取りするには、MQTT ブリッジも設定してデプロイします。「[シャドウマネージャーがクライアントデバイスと通信できるようにする](../../../../greengrass-v2-developer-guide.pdf#page=2007)」を参照してください。

原典の設定更新例が同期するシャドウ

- コアデバイスのクラシックシャドウ
- コアデバイスの名前付きシャドウ `MyCoreShadow`
- モノ `MyDevice2` のクラシックシャドウ
- モノ `MyDevice1` の名前付きシャドウ `MyShadowA` と `MyShadowB`

この設定更新は AWS IoT Core とのリアルタイム同期を指定しています。Shadow Manager v2.1.0 以降では定期間隔での同期も設定できます。同期ストラテジーを `periodic` に変更し、間隔の `delay` を**秒単位**で指定します。[ストラテジー設定パラメータ](../../../../greengrass-v2-developer-guide.pdf#page=1279)を参照してください。

この設定更新は AWS IoT Core とコアデバイスの間の双方向同期を指定しています。Shadow Manager v2.2.0 以降では一方向の同期も設定できます。その場合は `direction` を `deviceToCloud` または `cloudToDevice` に変更します。[direction 設定パラメータ](../../../../greengrass-v2-developer-guide.pdf#page=1279)を参照してください。

AWS 原典の設定更新例（MIT-0、印刷 [pp. 2011–2012 冒頭（PDF 2035–2036）](../../../../greengrass-v2-developer-guide.pdf#page=2035)）

```json
{
  "strategy": {
    "type": "realTime"
  },
  "synchronize": {
    "coreThing": {
      "classic": true,
      "namedShadows": [
        "MyCoreShadow"
      ]
    },
    "shadowDocuments": [
      {
        "thingName": "MyDevice1",
        "classic": false,
        "namedShadows": [
          "MyShadowA",
          "MyShadowB"
        ]
      },
      {
        "thingName": "MyDevice2",
        "classic": true,
        "namedShadows": []
      }
    ],
    "direction": "betweenDeviceAndCloud"
  }
}
```

### ローカルシャドウを同期する

印刷 [p. 2012（PDF 2036）](../../../../greengrass-v2-developer-guide.pdf#page=2036)

コアデバイスが AWS IoT クラウドに接続されている場合、シャドウマネージャーはコンポーネント設定で指定されたシャドウに対して、同期方向に応じた処理を行います。既定は `betweenDeviceAndCloud` による双方向同期です。Shadow Manager v2.2.0 以降では `cloudToDevice` または `deviceToCloud` を選び、一方向に限定できます。

- `betweenDeviceAndCloud` または `cloudToDevice` では、シャドウマネージャーは AWS IoT Core のクラウドシャドウドキュメントから報告された状態情報を取得し、ローカルに保存されたシャドウドキュメントを更新してデバイスの状態を同期します。
- `betweenDeviceAndCloud` または `deviceToCloud` では、シャドウマネージャーはデバイスの現在の状態をクラウドシャドウドキュメントに公開します。

### シャドウマージの競合動作

印刷 [pp. 2012 後半–2013（PDF 2036–2037）](../../../../greengrass-v2-developer-guide.pdf#page=2036)

コアデバイスがインターネットから切断されている場合などには、シャドウマネージャーが変更を同期する前に、ローカルシャドウサービスと AWS IoT クラウドでシャドウが変更され、目的の状態と報告された状態が両側で異なることがあります。同期時は次の規則で変更をマージします。

- Shadow Manager v2.2.0 より前、または同期方向が `betweenDeviceAndCloud` の場合
  - 目的の状態に競合があると、ローカルドキュメントの競合部分を AWS IoT クラウドの値で上書きします。
  - 報告された状態に競合があると、AWS IoT クラウド側の競合部分をローカルドキュメントの値で上書きします。
- `deviceToCloud` の場合、AWS IoT クラウド側の競合部分をローカルドキュメントの値で上書きします。
- `cloudToDevice` の場合、ローカルドキュメントの競合部分を AWS IoT クラウドの値で上書きします（p. 2013）。

## A9E向け設計補足

### シャドウと同期方式を選ぶ

| 判断 | 選択肢と適用条件 | 根拠（印刷ページ） |
| --- | --- | --- |
| どの状態をまとめるか | モノ全体で単一の名前なし文書を参照する場合はクラシック。用途ごとに状態や同期対象を分けたい場合は名前付き。同じモノに複数の名前付きシャドウを置ける。 | デバイスシャドウとやり取り p. 2006、設定 pp. 2010–2012 |
| どこで使うか | 端末内で完結するなら、Shadow Manager の既定のローカル操作を使う。離れたアプリと状態を共有するなら、別途 `synchronize` で対象を選び、コアの AWS IoT ポリシーと AWS IoT 接続を用意する。 | コンポーネントのシャドウとやり取りする p. 2007、前提条件 p. 2010、ローカルシャドウを同期する p. 2012 |
| いつ同期するか | 更新ごとの反映が必要なら既定の `strategy.type: realTime`。遅延を許容して帯域使用量・料金を抑えたいなら Shadow Manager v2.1.0 以降で `strategy.type: periodic` と `strategy.delay`（秒）を指定する。 | 同期の導入 p. 2009、設定 p. 2011 |
| どちらへ同期するか | 遠隔要求と実績を往復させるなら既定の `betweenDeviceAndCloud`。v2.2.0 以降で端末からの状態公開だけなら `deviceToCloud`、クラウドからの配布だけなら `cloudToDevice`。片方向の競合では送信元が優先される。 | 設定 pp. 2011–2012、同期と競合 pp. 2012–2013 |

クラシックはモノごとに最大 1 個を使える形式です。[AWS IoT Device Shadow service](https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html) では、クラウドのモノにシャドウが存在するには明示的な作成が必要と説明しています。

設定例の `coreThing` はコア自身を指定します。`shadowDocuments` は追加のモノを `thingName` で指定し、各モノの `classic` と `namedShadows` で同期対象を選びます。原典の参照先「シャドウマネージャー › 設定」（印刷 [pp. 1256–1259（PDF 1280–1283）](../../../../greengrass-v2-developer-guide.pdf#page=1280)）では、`coreThing.classic` の既定は `true`、`periodic` の場合の `delay` は必須です。追加のモノには `shadowDocumentsMap` が推奨され、`shadowDocuments` との併用は禁止です。予約済みの `AWSManagedGreengrassV2Deployment` は更新・削除しないでください。

クライアントデバイスを対象にする場合は、コア自身のシャドウの条件に加え、クライアントデバイス認証でシャドウトピックの通信を許可し、ローカル MQTT とローカル Pub/Sub の間を双方向に中継する MQTT ブリッジを設定・デプロイします。参照先の「クライアントデバイスシャドウとやり取りして同期する」（印刷 [pp. 1982–1983（PDF 2006–2007）](../../../../greengrass-v2-developer-guide.pdf#page=2006)）は、クライアントデバイス用コンポーネントに加えて Nucleus v2.6.0、Shadow Manager v2.2.0、MQTT ブリッジ v2.2.0 をそれぞれ最低版として挙げています。

### 架空例の設定と権限

架空の A9E コア `A9eDemoCore` で、表示アプリの表示モードを名前付きシャドウ `displayMode` で扱います。たとえば `state.desired.mode` は要求値、`state.reported.mode` は端末が適用後に記録する値です。未反映の要求は `delta` に現れます。AWS IoT Device Shadow は `desired` の各項目を `reported` と比較し、値が違うか `reported` に存在しない項目を差分に含めます。状態の区別と競合は原典 pp. 2006、2012–2013、JSON のフィールドは [Device Shadow service documents](https://docs.aws.amazon.com/iot/latest/developerguide/device-shadow-document.html) を参照してください。

**端末側のレシピ断片。** `com.example.A9eDisplay` のデフォルト設定に、名前付きシャドウの取得・更新と、そのシャドウのローカル差分トピックの購読を許可します。カスタムコンポーネントには採用版と互換性のある `aws.greengrass.ShadowManager` への依存も定義します。対象と操作の書式は原典 pp. 2007–2009 の参照先「ローカルシャドウとやり取り › 承認」（印刷 [pp. 1856–1861（PDF 1880–1885）](../../../../greengrass-v2-developer-guide.pdf#page=1880)）に基づきます。このアプリに削除や名前一覧が必要なら、同節の `aws.greengrass#DeleteThingShadow` や `aws.greengrass#ListNamedShadowsForThing` のリソース形式で個別に許可します。

```json
{
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "accessControl": {
        "aws.greengrass.ShadowManager": {
          "com.example.A9eDisplay:shadow:1": {
            "policyDescription": "Read and update display mode",
            "operations": [
              "aws.greengrass#GetThingShadow",
              "aws.greengrass#UpdateThingShadow"
            ],
            "resources": ["$aws/things/A9eDemoCore/shadow/name/displayMode"]
          }
        },
        "aws.greengrass.ipc.pubsub": {
          "com.example.A9eDisplay:pubsub:1": {
            "policyDescription": "Receive display mode deltas",
            "operations": ["aws.greengrass#SubscribeToTopic"],
            "resources": ["$aws/things/A9eDemoCore/shadow/name/displayMode/update/delta"]
          }
        }
      }
    }
  }
}
```

**同期を有効にする場合の設定更新。** コア自身の `displayMode` だけをリアルタイムで双方向同期します。クラシックシャドウは `classic: false` で除外します。新規のローカル専用構成ではこの同期設定更新を適用せず、Shadow Manager の既定を使います。設定の根拠は印刷 pp. 2007、2010–2012 です。

```json
{
  "strategy": {
    "type": "realTime"
  },
  "synchronize": {
    "coreThing": {
      "classic": false,
      "namedShadows": ["displayMode"]
    },
    "direction": "betweenDeviceAndCloud"
  }
}
```

**AWS 側の同期権限。** 次はコアデバイス証明書に対する AWS IoT ポリシーへの追加ステートメント例です。同期対象の AWS IoT モノの ARN に、印刷 p. 2010 の 3 アクションを許可します。コア自体の接続等の権限は[コアデバイスの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)を参照してください。例の `<region>` と `<account-id>` は配置時に解決するプレースホルダーで、ARN はモノ単位です。`displayMode` だけを同期する選択は前掲の `synchronize` で行います。クラウド側アプリの権限は自身の主体に設定します。AWS CLI や SDK から API を呼ぶ場合は対象モノへの取得・更新権限、MQTT の場合は[シャドウトピックへの発行・購読・受信権限](https://docs.aws.amazon.com/iot/latest/developerguide/device-shadow-mqtt.html)が必要です。アクションと ARN の根拠は [AWS IoT Core ポリシーアクション](https://docs.aws.amazon.com/iot/latest/developerguide/iot-policy-actions.html)および [AWS IoT のアクションとリソース型](https://docs.aws.amazon.com/service-authorization/latest/reference/list_iot.html)です。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iot:GetThingShadow",
        "iot:UpdateThingShadow",
        "iot:DeleteThingShadow"
      ],
      "Resource": "arn:aws:iot:<region>:<account-id>:thing/A9eDemoCore"
    }
  ]
}
```

### 状態の経路と適用条件

同期なしでは、コア上の表示アプリが IPC でローカルシャドウを読み書きし、他のローカルコンポーネントは必要に応じて認可されたシャドウトピックを購読します。ローカルの要求で表示を変更し、適用できた値を `reported` に記録します。AWS IoT の接続断中も端末内で使う構成です。

双方向同期では、たとえばクラウド側アプリが `desired.mode` を `compact` に更新し、コア接続中に Shadow Manager がローカル側に状態を反映します。A9E 側のアプリはローカルの `/update/delta` を購読し、表示設定を適用してからローカル IPC で `reported.mode` を `compact` に更新します。Shadow Manager がクラウド側へ反映するので、クラウド側アプリが報告値を確認できます。再接続時に同じ項目が競合すれば、双方向では `desired` はクラウド値、`reported` はローカル値が優先されます。端末からの表示状態公開のみを求めるときは `deviceToCloud`、遠隔要求を配布するだけで実績をクラウドへ同期する要件がないときは `cloudToDevice` を検討できます。


初期の報告値を `normal` としたときの更新ペイロードと通知の例です。クラウド側アプリの要求は `desired` だけを更新します。

```json
{"state": {"desired": {"mode": "compact"}}}
```

用途を限定した `/update/delta` 通知の `state` 部分です。

```json
{"state": {"mode": "compact"}}
```

端末側アプリが適用を確認した後のローカル IPC 更新ペイロードです。両値が一致し、`mode` は差分の対象から外れます。

```json
{"state": {"reported": {"mode": "compact"}}}
```

```mermaid
flowchart LR
    subgraph Local["A9E コア"]
        App["表示アプリ"]
        IPC["Shadow Manager のローカルサービス"]
        Doc["ローカル displayMode"]
        PubSub["ローカル Pub/Sub"]
        App -->|"IPC 取得・更新"| IPC
        IPC <-->|"状態の取得と保存"| Doc
        IPC -->|"状態変更の delta"| PubSub
        PubSub -->|"SubscribeToTopic で通知"| App
    end
    Remote["クラウド側アプリ"]
    Shadow["AWS IoT Core の displayMode"]
    Remote -->|"desired を更新"| Shadow
    Shadow -->|"reported を参照"| Remote
    Shadow -->|"cloudToDevice／双方向"| IPC
    IPC -->|"deviceToCloud／双方向"| Shadow
```

独自補足図「A9E のローカル表示状態と条件付き同期」。対象範囲の印刷 pp. 2006–2013（PDF 2030–2037）を全ページ紙面で確認し、原典の構成図・フロー図・状態遷移図はありませんでした。図中の同期矢印は、AWS IoT 接続中かつ同期対象に含まれる場合の論理的な方向です。根拠は原典「コンポーネントのシャドウとやり取りする」pp. 2007–2009、「前提条件」「シャドウマネージャーコンポーネントを設定する」pp. 2010–2012、「ローカルシャドウを同期する」「シャドウマージの競合動作」pp. 2012–2013 です。

### 資料からは確定できない A9E の条件

- **ランタイムと版**。同梱原典の[コンポーネント機能の互換性表](../fundamentals/runtime-selection.md#コンポーネント機能)（印刷 pp. 11–13）ではコアの「デバイスシャドウとやり取り」は Linux／Windows で対応し、Greengrass lite (Linux) で非対応です。[Lite の IPC 制限表](../fundamentals/runtime-selection.md#greengrass-nucleus-lite-の現在の制限事項)もシャドウ IPC を利用不可としています。この例は通常の Nucleus を前提とし、採用する Nucleus・Shadow Manager・SDK の版の組み合わせと ABOS 上での導入可否は未確認です。
- **ABOS の配置と永続化**。Greengrass のホスト／コンテナ配置、IPC ソケットへの到達性と実行ユーザー、ローカルシャドウの保存場所と容量、再起動・電源断・SWUpdate・ロールバック後に文書が保持される条件は未確認です。[ABOS の保存先](../../../a9e/os/persistence.md#ユーザーデータの保存先)と照合します。
- **個体・環境**。モノ名、AWS IoT ポリシー、認証の構成、リージョンと実際のネットワーク、許容遅延、通信量と費用、長時間切断後の競合・反映、表示アプリによる適用結果の検出は未確認です。
