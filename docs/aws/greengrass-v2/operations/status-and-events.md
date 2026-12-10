# 配布状態・コンポーネント状態・ヘルスとイベント

配布を受け付けた記録、各 A9E への適用結果、端末とコンポーネントの稼働報告を突き合わせます。EventBridge の通知を受けた場合も、照会結果の対象と時刻を確認します。

## 原典と収録範囲

同梱の AWS IoT Greengrass デベロッパーガイド、バージョン 2 を参照します。本文ページは印刷番号、PDF ページはファイル先頭を 1 として数えた番号です。

| 原典の章・節 | 本文ページ | PDF ページ | 収録先 |
| --- | ---: | ---: | --- |
| コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする › デプロイのステータスを確認する | 1576–1580 | [1600–1604][p1576] | [既存の原典収録と照合結果](#デプロイのステータスを確認する) |
| AWS IoT Greengrass でのログ記録とモニタリング › デプロイとコンポーネントのヘルスステータス通知を受け取る | 1616–1623 | [1640–1647][p1616] | [通知、発生条件、設定手順](#デプロイとコンポーネントのヘルスステータス通知を受け取る) |
| AWS IoT Greengrass でのログ記録とモニタリング › コアデバイスのステータスを確認する | 1624–1626 | [1648–1650][p1624] | [端末単体、モノグループ、コンポーネント](#greengrass-コアデバイスのステータスを確認する) |

配布状態の節は p. 1576 の同名見出しから p. 1580 の失敗レスポンス末尾までです。通知の節は p. 1616 の見出しから p. 1623 の関連情報末尾まで、ヘルスの節は親節の導入（p. 1624）から依存コンポーネントの注記（p. 1626）までです。p. 1576 冒頭は前節のキャンセル手順、p. 1627 は次章の AWS Lambda 関数です。指定範囲の外に続く対象節はありません。対象節の紙面に構成図・フロー図・状態遷移図、原典の表・脚注はありません。青い注記欄は本文の注記として収録しています。比較表と Mermaid 図は A9E 向けの補足です。

原典は Amazon Web Services, Inc. and/or its affiliates（同梱版 Copyright © 2026）です。[AWS Site Terms][terms] の *License and Site Access* に基づき、AWS 公開文書に由来する改編は [CC BY-SA 4.0][cc]、原典のコード例は [MIT-0][mit] です。[配布状態の公開日本語版][deploy]、[通知の公開日本語版][notifications]、[ヘルスの公開日本語版][device-health]と照合しました。組版由来の改行・空白・語順を整え、見出しやリストを Markdown 化しました。ページをまたぐ例を結合し、通知 JSON の末尾カンマを 1 か所除きました。公開版との照合結果と表記差は該当箇所に記載します。

## デプロイのステータスを確認する

印刷 [pp. 1576–1580][p1576] の節全体は [オフライン端末への配布と再接続 › デプロイのステータスを確認する](../deployment/offline-devices.md#デプロイのステータスを確認する) に収録しています。

| 印刷ページ | 原典と既存 Markdown で照合した内容 |
| --- | --- |
| 1576–1577 | 導入、2 つのトピック、アクティブな配布の AWS IoT ジョブは `IN_PROGRESS`、改訂前のジョブはガイド表記で `CANCELLED`。ターゲットと ID の置換、`list-deployments` と `get-deployment` のコマンドと応答を [ターゲットまたは ID による確認](../deployment/offline-devices.md#ターゲットまたは-id-による確認) で照合。 |
| 1577–1578 | `list-effective-deployments` の対象と照合キー、モノグループの順序（`targetArn` → `deploymentId` → `iotJobId` とモノ名）、`--history-filter ALL` 注記、説明の `deploymentID` とコマンドの `deploymentId` を [デバイスへのデプロイのステータスを確認する](../deployment/offline-devices.md#デバイスへのデプロイのステータスを確認する) で照合。 |
| 1578–1580 | 同節で `detailsMap` の 5 状態、ブートストラップ時に障害処理ポリシーを無視してロールバックする注記、`deployment-failure-cause` と端末ログ、依存版の競合例の全フィールド・時刻・版を照合。例の `AWS ##### with` は同梱の印刷表記で、公開日本語版は `AWS アカウント with`、公開英語版は `AWS account with`。 |

AWS IoT Job API の列挙値は `CANCELED` です。上記の配布ジョブ用ガイド表記と、API や通知で照合する値を区別します。[AWS IoT Job API][iot-job]

## デプロイとコンポーネントのヘルスステータス通知を受け取る

印刷 [p. 1616][p1616]。Amazon EventBridge のイベントルールを使うと、デバイスが受け取った Greengrass のデプロイと、端末上のインストール済みコンポーネントの状態変更を通知できます。EventBridge は AWS リソースの変化を示すシステムイベントをほぼリアルタイムで配信します。Greengrass から EventBridge への送信はベストエフォートです。すべてのイベントの送信を試みますが、まれに届かないことがあり、同じイベントが複数届いたり、発生順と受信順が入れ替わったりします。

> **注記（p. 1616）** EventBridge は、Greengrass コアデバイスやデプロイ・コンポーネント通知など、さまざまなソースのデータをアプリケーションにつなぐイベントバスサービスです。[Amazon EventBridge とは][eb]

- [デプロイステータスの変更イベント](#デプロイステータスの変更イベント)
- [コンポーネントのステータス変更イベント](#コンポーネントのステータス変更イベント)
- [EventBridge ルールを作成するための前提条件](#eventbridge-ルールを作成するための前提条件)
- [デバイスヘルス通知を設定する (コンソール)](#デバイスヘルス通知を設定する-コンソール)
- [デバイスヘルス通知を設定する (CLI)](#デバイスヘルス通知を設定する-cli)
- [デバイスヘルス通知を設定する (CloudFormation)](#デバイスヘルス通知を設定する-cloudformation)
- [関連情報](#関連情報)

### デプロイステータスの変更イベント

印刷 [pp. 1616–1618][p1616]。Greengrass はデプロイが `FAILED`、`SUCCEEDED`、`COMPLETED`、`REJECTED`、`CANCELED` のいずれかに達するとイベントを発行します。EventBridge ルールは、Greengrass が発行したこの種類のイベントをすべて照合するか、列挙した状態のうち指定した状態だけに絞って反応できます。一致したルールのターゲットアクションで、通知送信、イベント情報の取得、修正処理、別のイベントの開始ができます。原典の用途例は、アセットのダウンロードや担当者への連絡などの配布後処理、配布成功・失敗時の通知、配布イベントのカスタムメトリクス発行です。

**原典のイベント例（印刷 [p. 1617][p1617]）**

```json
{
  "version": "0",
  "id": " cd4d811e-ab12-322b-8255-EXAMPLEb1bc8",
  "detail-type": "Greengrass V2 Effective Deployment Status Change",
  "source": "aws.greengrass",
  "account": "123456789012",
  "region": "us-west-2",
  "time": "2018-03-22T00:38:11Z",
  "resources": ["arn:aws:greengrass:us-east-1:123456789012:coreDevices:MyGreengrassCore"],
  "detail": {
    "deploymentId": "4f38f1a7-3dd0-42a1-af48-EXAMPLE09681",
    "coreDeviceExecutionStatus": "FAILED|SUCCEEDED|COMPLETED|REJECTED|CANCELED",
    "statusDetails": {
      "errorStack": ["DEPLOYMENT_FAILURE", "ARTIFACT_DOWNLOAD_ERROR", "S3_ERROR", "S3_ACCESS_DENIED", "S3_HEAD_OBJECT_ACCESS_DENIED"],
      "errorTypes": ["DEPENDENCY_ERROR", "PERMISSION_ERROR"]
    },
    "reason": "S3_HEAD_OBJECT_ACCESS_DENIED: FAILED_NO_STATE_CHANGE: Failed to download artifact name: 's3://pentest27/nucleus/281/aws.greengrass.nucleus.zip' for component aws.greengrass.Nucleus-2.8.1, reason: S3 HeadObject returns 403 Access Denied. Ensure the IAM role associated with the core device has a policy granting s3:GetObject. null (Service: S3, Status Code: 403, Request ID: HR94ZNT2161DAR58, Extended Request ID: wTX4DDI+qigQt3uzwl9rlnQiYlBgwvPm/KJFWeFAn9t1mnGXTms/luLCYANgq08RIH+x2H+hEKc=)"
  }
}
```

同梱版と公開日英版にある `detail.statusDetails.errorTypes` 行末のカンマを除去しました。`detail.reason` の S3 成果物 URI、Request ID、Extended Request ID は公開日英版と照合し、同梱版の値を収録しています。HTTP 403 と URI はエラー例の説明用です。実際の調査には運用対象のログを使います。`id` の先頭空白と、外側の `region` と `resources` 内の ARN でリージョンが異なる例示は両版のままです。`|` 区切りは、原典が 1 つのフィールドに示した候補です。

Greengrass はデプロイが該当状態に達したときにイベントを発行し、EventBridge は受け取ったイベントを[イベントパターン][eb-patterns]と照合します。コアデバイスで配布に失敗した場合は、理由を説明する詳細なレスポンスを受け取れます。印刷 p. 1618 の状態は次のとおりです。

- `FAILED` は配布失敗です。
- `SUCCEEDED` はモノグループを対象にした配布の成功です。
- `COMPLETED` はモノを対象にした配布の成功です。
- `REJECTED` は配布の拒否です。詳細は `statusDetails` を参照します。
- `CANCELED` はユーザーによるキャンセルです。

イベントが重複したり順不同になったりするため、順序を調べるときは `time` を使用します。エラーコード一覧は [詳細なデプロイエラーコード][deploy-errors]と[詳細なコンポーネントのステータスコード][component-errors]を参照します。原典の案内文では `errorStacks` と書かれています。JSON 例のキーは同梱版・公開版ともに単数の `errorStack` です。

### コンポーネントのステータス変更イベント

印刷 [pp. 1618–1620][p1618]。AWS IoT Greengrass 2.12.2 以前では、コンポーネントが `ERRORED` または `BROKEN` に入るとイベントを発行します。Greengrass nucleus 2.12.3 以降では、`ERRORED`、`BROKEN`、`RUNNING`、`FINISHED` に入ると発行します。原典はデプロイ完了時の発行も記載しています。EventBridge ルールは、Greengrass が発行したこの種類のイベントをすべて照合するか、該当バージョンで発行対象となる状態の一部に条件を絞れます。受信イベントがルールに一致すると、EventBridge はターゲットアクションを呼び出し、通知送信、イベント情報の取得、修正処理、別イベントの開始ができます。

**原典のイベント例（nucleus 2.12.2 以前、`ERRORED` または `BROKEN`、印刷 [pp. 1618–1619][p1618]）**

```json
{
  "version": "0",
  "id": " cd4d811e-ab12-322b-8255-EXAMPLEb1bc8",
  "detail-type": "Greengrass V2 Installed Component Status Change",
  "source": "aws.greengrass",
  "account": "123456789012",
  "region": "us-west-2",
  "time": "2018-03-22T00:38:11Z",
  "resources": ["arn:aws:greengrass:us-east-1:123456789012:coreDevices:MyGreengrassCore"],
  "detail": {
    "components": [
      {
        "componentName": "MyComponent",
        "componentVersion": "1.0.0",
        "root": true,
        "lifecycleState": "ERRORED|BROKEN",
        "lifecycleStatusCodes": ["STARTUP_ERROR"],
        "lifecycleStateDetails": "An error occurred during startup. The startup script exited with code 1."
      }
    ]
  }
}
```

**原典のイベント例（nucleus 2.12.3 以降、`ERRORED` または `BROKEN`、印刷 [pp. 1619–1620][p1619]）**

```json
{
  "version": "0",
  "id": " cd4d811e-ab12-322b-8255-EXAMPLEb1bc8",
  "detail-type": "Greengrass V2 Installed Component Status Change",
  "source": "aws.greengrass",
  "account": "123456789012",
  "region": "us-west-2",
  "time": "2018-03-22T00:38:11Z",
  "resources": ["arn:aws:greengrass:us-east-1:123456789012:coreDevices:MyGreengrassCore"],
  "detail": {
    "components": [
      {
        "componentName": "MyComponent",
        "componentVersion": "1.0.0",
        "root": true,
        "lifecycleState": "ERRORED|BROKEN",
        "lifecycleStatusCodes": ["STARTUP_ERROR"],
        "lifecycleStateDetails": "An error occurred during startup. The startup script exited with code 1."
      }
    ]
  }
}
```

**原典のイベント例（nucleus 2.12.3 以降、`RUNNING` または `FINISHED`、印刷 [p. 1620][p1620]）**

```json
{
  "version": "0",
  "id": " cd4d811e-ab12-322b-8255-EXAMPLEb1bc8",
  "detail-type": "Greengrass V2 Installed Component Status Change",
  "source": "aws.greengrass",
  "account": "123456789012",
  "region": "us-west-2",
  "time": "2018-03-22T00:38:11Z",
  "resources": ["arn:aws:greengrass:us-east-1:123456789012:coreDevices:MyGreengrassCore"],
  "detail": {
    "components": [
      {
        "componentName": "MyComponent",
        "componentVersion": "1.0.0",
        "root": true,
        "lifecycleState": "RUNNING|FINISHED",
        "lifecycleStateDetails": null
      }
    ]
  }
}
```

端末上でコンポーネントが発行対象の状態に入ると、通知でエラー・故障の詳細とその理由を示すコードを受け取れます。例の `STARTUP_ERROR` は起動スクリプトが終了コード 1 で終了した場合です。正常側の例では `lifecycleStateDetails` は `null` です。[詳細なコンポーネントのステータスコード][component-errors]

> **原典の表記（pp. 1616–1620）** 同梱日本語版の「状態を更新するルール」は、公開英語版では利用者に状態を知らせるルールという説明です。「すべての状態遷移」は、各イベント種別で Greengrass が発行する遷移を指します。Greengrass が端末の状態変化に基づいてイベントを発行し、EventBridge は受信イベントがルールに一致したときに、設定されたターゲットの処理を開始します。[公開日本語版][notifications]、[公開英語版][notifications-en]

### EventBridge ルールを作成するための前提条件

印刷 [pp. 1620–1621][p1620]。

- EventBridge のイベント、ルール、ターゲットの仕組みを把握します。
- ルールが呼び出すターゲットを作成し設定します。ターゲットには Amazon Simple Notification Service (Amazon SNS)、AWS Lambda 関数、Amazon Kinesis Video Streams、Amazon Simple Queue Service (Amazon SQS) キューなどを指定できます。

[Amazon EventBridge とは][eb]、[Amazon EventBridge の開始方法][eb-getting-started]

### デバイスヘルス通知を設定する (コンソール)

印刷 [pp. 1621–1622][p1621]。モノグループのデプロイ状態が変わったときに Amazon SNS トピックへ発行するルールの例です。ウェブサーバー、メールアドレスなどのトピック購読先がイベントを受け取れます。[AWS リソースのイベントで起動するルール][eb-create]

1. [Amazon EventBridge コンソール](https://console.aws.amazon.com/events/)を開きます。
2. ナビゲーションペインで [ルール] を選びます。
3. [ルールの作成] を選びます。
4. ルール名と説明を入力します。同じリージョンかつ同じイベントバスに同名のルールを作成できません。
5. [イベントバス] でルールに関連付けるバスを選びます。自分のアカウントのイベントに一致させる場合は AWS のデフォルトのイベントバスを使います。アカウント内の AWS サービスが発行するイベントは常にそのバスへ送られます。
6. [ルールタイプ] で [イベントパターンを持つルール] を選びます。
7. [Next] (次へ) を選びます。
8. [Event source] (イベントソース) で [AWS events] (イベント) を選びます。
9. [イベントパターン] で [AWS のサービス] を選びます。
10. [AWS のサービス] で [Greengrass] を選びます。
11. [Event type] (イベントタイプ) を選びます。
    - デプロイは [Greengrass V2 Effective Deployment Status Change] (Greengrass V2 の有効なデプロイステータスの変更)。
    - コンポーネントは [Greengrass V2 Installed Component Status Change] (Greengrass V2 のインストールされたコンポーネントのステータス変更)。
12. [次へ] を選びます。
13. [ターゲットタイプ] で [AWS のサービス] を選びます。
14. [ターゲットの選択] で通知先を設定します。ここでは Amazon SNS トピックを使います。他のターゲットタイプも設定できます。
    1. [Target (ターゲット)] で [SNS topic (SNS トピック)] を選びます。
    2. [トピック] で対象のトピックを選びます。
    3. [次へ] を選びます。
15. [次へ] を選びます。
16. ルールの詳細を確認し、[ルールの作成] を選びます。

以上は同梱版と公開 Greengrass ガイドの手順です。公開 EventBridge ガイドの現行手順では、作成時にルールビルダーを選ぶ画面が追加されています。[Advanced Builder の手順][eb-create]

### デバイスヘルス通知を設定する (CLI)

印刷 [pp. 1622–1623][p1622]。Greengrass の状態変更イベントが発生したときに Amazon SNS トピックへ発行するルールの例です。ウェブサーバー、メールアドレスなどのトピック購読先がイベントを受け取れます。

1. ルールを作成します。原典の 2 例は同じルール名を使う選択肢です。

   デプロイステータス変更イベント用。

   ```bash
   aws events put-rule \
     --name TestRule \
     --event-pattern "{\"source\": [\"aws.greengrass\"], \"detail-type\": [\"Greengrass V2 Effective Deployment Status Change\"]}"
   ```

   コンポーネントのステータス変更イベント用。

   ```bash
   aws events put-rule \
     --name TestRule \
     --event-pattern "{\"source\": [\"aws.greengrass\"], \"detail-type\": [\"Greengrass V2 Installed Component Status Change\"]}"
   ```

   パターンから省いたプロパティは照合時に無視されます。上の配布パターンで特定のグループや配布に絞る場合は、対応するイベントフィールドで別途条件を指定します。

2. `topic-arn` を Amazon SNS トピックの ARN に置き換え、トピックをルールのターゲットに追加します。

   ```bash
   aws events put-targets \
     --rule TestRule \
     --targets "Id"="1","Arn"="topic-arn"
   ```

   > **注記（p. 1623）** EventBridge が対象トピックを呼び出せるようにするには、トピックにリソースベースのポリシーを追加する必要があります。[Amazon SNS のアクセス許可][sns-policy]

[EventBridge のイベントとイベントパターン][eb-patterns]

### デバイスヘルス通知を設定する (CloudFormation)

印刷 [p. 1623][p1623]。CloudFormation テンプレートで、Greengrass のモノグループ配布の状態変更を知らせる EventBridge ルールを作成できます。[Amazon EventBridge のリソースタイプ][cfn]

### 関連情報

印刷 [p. 1623][p1623]。

- [デバイスへのデプロイのステータスを確認する](../deployment/offline-devices.md#デバイスへのデプロイのステータスを確認する)
- [Amazon EventBridge とは][eb]

## Greengrass コアデバイスのステータスを確認する

印刷 [pp. 1624–1626][p1624]。コアデバイスが Greengrass にコンポーネントの状態を報告するため、端末ごとのヘルス概要と、端末上のコンポーネントごとの状態を確認できます。

- `HEALTHY` は Greengrass Core ソフトウェアと全コンポーネントが端末上で問題なく実行されている状態です。
- `UNHEALTHY` は Greengrass Core ソフトウェアまたはコンポーネントが端末上でエラー状態にあることを表します。

> **注記（p. 1624）** クラウドの状態は各端末からの報告に依存します。端末で Greengrass Core ソフトウェアが起動していない場合や、端末が AWS クラウドへ接続していない場合、報告済みの状態は現在と異なる場合があります。状態のタイムスタンプは最終更新日時です。
>
> コアデバイスが状態を更新するタイミングは次のとおりです。
>
> - AWS IoT Greengrass Core ソフトウェアを起動したとき。
> - AWS クラウドからデプロイを受け取ったとき。
> - Greengrass nucleus 2.12.2 以前で、コンポーネントが `ERRORED` または `BROKEN` になったとき。
> - Greengrass nucleus 2.12.3 以降で、コンポーネントが `ERRORED`、`BROKEN`、`RUNNING`、`FINISHED` のいずれかになったとき。
> - [利用者が設定した定期報告間隔][fleetstatus]（既定は 24 時間）。
>
> AWS IoT Greengrass Core v2.7.0 以降では、ローカルデプロイとクラウドデプロイが発生したときにも更新を送信します。

- [コアデバイスのヘルス状態を確認する](#コアデバイスのヘルス状態を確認する)
- [コアデバイスグループのヘルス状態を確認する](#コアデバイスグループのヘルス状態を確認する)
- [コアデバイスのコンポーネントステータスを確認する](#コアデバイスのコンポーネントステータスを確認する)

### コアデバイスのヘルス状態を確認する

印刷 [p. 1625][p1625]。AWS CLI で `coreDeviceName` を照会対象のコアデバイス名に置き換え、個別のコアデバイスの状態を取得します。応答には状態を含むコアデバイス情報が返ります。

```bash
aws greengrassv2 get-core-device --core-device-thing-name coreDeviceName
```

### コアデバイスグループのヘルス状態を確認する

印刷 [p. 1625][p1625]。AWS CLI で ARN を照会対象のモノグループの ARN に置き換え、複数のコアデバイスの状態を取得します。応答はグループ内のコアデバイスのリストで、各エントリにその端末の状態が含まれます。

```bash
aws greengrassv2 list-core-devices --thing-group-arn "arn:aws:iot:region:account-id:thinggroup/thingGroupName"
```

### コアデバイスのコンポーネントステータスを確認する

印刷 [pp. 1625–1626][p1625]。コアデバイス上のソフトウェアコンポーネントのライフサイクル状態などを確認できます。[AWS IoT Greengrass コンポーネントの開発][develop-components]を参照します。

AWS CLI で `coreDeviceName` を照会対象のコアデバイス名に置き換え、コンポーネントの状態を取得します。

```bash
aws greengrassv2 list-installed-components --core-device-thing-name coreDeviceName
```

応答は端末で実行されるコンポーネントのリストです。各エントリから、コンポーネントのライフサイクル状態、そのデータがどの程度新しいか、当該コンポーネントを含むメッセージを端末が最後にクラウドへ送信した時刻を確認できます。当該コンポーネントを端末に導入した最新のデプロイソースも返ります。

> **注記（p. 1626）** 応答はページ分割されます。既定のリストからは他のコンポーネントの依存関係として入ったコンポーネントが除かれます。API の `topologyFilter` を `ALL`（CLI では `--topology-filter ALL`）にすると依存コンポーネントも含まれます。[AWS CLI リファレンス][installed-cli]

## A9E向け設計補足

### 照会先と状態の対応

配布の取得方法は印刷 [pp. 1576–1580][p1576]、通知の有無と種類は [pp. 1616–1620][p1616]、報告の鮮度は [pp. 1624–1626][p1624] に基づきます。応答フィールド名と列挙値は AWS API リファレンスで補いました。

| 対象 | 取得先・キー | 状態と解釈 |
| --- | --- | --- |
| 配布全体 | `list-deployments`（ターゲット ARN、最新リビジョンまたは `--history-filter ALL`）、`get-deployment`（`deploymentId`）。`deploymentStatus`、`isLatestForTarget`、`targetArn`、`revisionId` で識別。 | `ACTIVE`（有効）、`COMPLETED`（完了）、`CANCELED`（取消）、`FAILED`（失敗）、`INACTIVE`（非アクティブ）は配布リビジョン全体の状態です。対応する AWS IoT ジョブ全体は `iotJobId` で引きます。[Deployment][deploy-api]、[GetDeployment][get-deploy]、[AWS IoT Job][iot-job] |
| 1 台への配布適用 | `list-effective-deployments`（モノ名と `deploymentId` または `targetArn`）の `coreDeviceExecutionStatus`、モノグループの場合は `describe-job-execution`（`iotJobId` とモノ名）の `execution.status` と `execution.statusDetails.detailsMap`。 | `QUEUED` は実行待ち、`IN_PROGRESS` は処理中、`SUCCEEDED`（モノグループ）／`COMPLETED`（モノ）は適用成功。その他は `FAILED`（失敗）、`TIMED_OUT`（実行期限超過）、`CANCELED`（取消）、`REJECTED`（拒否）。失敗は `statusDetails`、`detailed-deployment-status`、`deployment-failure-cause` や端末ログを照合します。ジョブ実行 API の状態集合はリンク先で確認し、Greengrass API の状態集合と区別します。[EffectiveDeployment][effective]、[AWS IoT JobExecution][execution] |
| 端末ヘルス | `get-core-device`（モノ名）、`list-core-devices`（モノグループ ARN）の `status` と `lastStatusUpdateTimestamp`。 | `HEALTHY`／`UNHEALTHY` は Greengrass Core ソフトウェアとコンポーネントの報告済みヘルスです。`lastStatusUpdateTimestamp` は端末ヘルスの最終更新です。オンライン・オフラインや最終通信は別の観測情報と照合します。[GetCoreDevice][core-api]、[CoreDevice][core-summary] |
| コンポーネントの状態 | `list-installed-components`（モノ名、依存も見る場合は `--topology-filter ALL`）。`componentName`、`componentVersion`、`isRoot`、`lifecycleState`、`lifecycleStatusCodes`、`lifecycleStateDetails` を確認。 | `NEW`（新規）、`INSTALLED`（インストール済み）、`STARTING`（起動中）、`RUNNING`（実行中）、`STOPPING`（停止処理中）、`ERRORED`（エラー状態）、`BROKEN`（故障状態）、`FINISHED`（正常終了）。`FINISHED` は正常終了する処理に対応し、常駐する処理の稼働の確認には `RUNNING` とアプリの観測値を使います。[InstalledComponent][installed]、[コンポーネントライフサイクル](../components/recipe-lifecycle.md#コンポーネントライフサイクル) |

`lastStatusChangeTimestamp` はコンポーネントの状態変化に基づき、設定だけの変更では更新されないことがあります。`lastReportedTimestamp` はそのコンポーネントの状態を含むメッセージを端末が最後にクラウドへ送った時刻で、状態が変わらなくても更新されます。両方を端末の `lastStatusUpdateTimestamp` や通知の `time` と区別して読みます。`lastInstallationSource` はクラウド配布の ID またはローカル配布の `LOCAL` で、故障中のコンポーネントは配布時に再インストールが試みられるため更新され得ます。

`lastStatusChangeTimestamp` の正確な値には nucleus v2.7.0 以降、`lastInstallationSource`、`lastReportedTimestamp`、`lifecycleStatusCodes` の正確な値には v2.8.0 以降が必要です。古い版では値が不正確な場合があり、`lastInstallationSource` と `lastReportedTimestamp` は `null` の場合もあります。API/CLI リファレンスのヘルス報告タイミングの注記は状態変化の例を `BROKEN` と記載しています。上記の v2.12.2／v2.12.3 の区分と v2.7.0 以降の記述は同梱版 p. 1624 と公開デベロッパーガイドに従います。[ListInstalledComponents][installed-api]、[AWS CLI リファレンス][installed-cli]、[コアデバイスのステータス][device-health]

### 通知を照会結果に対応付ける

| 通知と原典例 | 受信時に照合するフィールド | 判定に使う条件 |
| --- | --- | --- |
| `Greengrass V2 Effective Deployment Status Change`（印刷 [p. 1617][p1617]） | `source` と `detail-type` で種類、`resources` のコアデバイス ARN と `detail.deploymentId` で端末と配布を識別。結果は `detail.coreDeviceExecutionStatus`、失敗詳細は `detail.statusDetails.errorStack`／`errorTypes` と `detail.reason`。 | 5 つの終端状態に対する通知です。処理待ちやタイムアウトを含む照会の状態集合は上の表を参照。失敗例は `HeadObject` の HTTP 403 と成果物取得権限を調べる契機です。 |
| `Greengrass V2 Installed Component Status Change`（印刷 [pp. 1618–1620][p1618]） | `source`、`detail-type`、`resources`、`detail.components[]` の `componentName`、`componentVersion`、`root`、`lifecycleState`。理由は `lifecycleStatusCodes` と `lifecycleStateDetails`。API のルート識別フィールドは `isRoot`。 | nucleus 2.12.2 以前のエラー側、2.12.3 以降のエラー側と実行・完了側の 3 例です。複数コンポーネントを配列の要素ごとに扱います。 |

両例の `source` は `aws.greengrass` です。`account` と `region` はイベントの発行元コンテキスト、`resources` は対象を確認するための ARN、`id` はイベントの識別に使います。受信順で状態を上書きせず `time` で発生順を確認し、重複や欠落を考慮して端末とコンポーネントの最新の照会結果で裏を取ります。端末の到達性や生存監視は、ここで扱う 2 種類の通知と別に観測します。定期報告の既定 24 時間は報告間隔です。公開 nucleus 設定で `fleetstatus.periodicStatusPublishIntervalSeconds` は v2.1.0 以降の項目で、最小値と既定値はいずれも 86,400 秒 (24 時間) です。[Greengrass nucleus の設定][fleetstatus]通知や報告の到着遅延の上限は原典から確定できません。

EventBridge の入口はコンソールの選択式、CLI のルールとターゲット登録、CloudFormation のテンプレート管理から選べます。どの入口でもイベント種類とターゲットを決め、SNS を使う場合は呼び出しを許可するトピックポリシーを確認します。ヘルスを即時に調べる運用では単体照会、設置先全体ではモノグループの一覧、障害箇所を特定する場合は依存を含めたコンポーネント一覧を使います。これらの照会結果も報告時点の値であるため、取得日時と報告日時の両方を記録します。

### 架空の A9E への配布を判断する

モノグループ `A9E-Pilot` の 1 台 `A9E-Pilot-01` に、常駐コンポーネント `com.example.a9e.Collector` v1.4.0 を配布する例です。

1. **配布受付** — 作成応答の `deploymentId` を記録し、`get-deployment` の `targetArn`、`deploymentStatus`、`iotJobId` を照合します。最新の配布だけを照会すると別の改訂を拾う場合があるため、作成時に記録した ID を使います。ここで確認するのはクラウドに配布が登録されたことです。[CreateDeployment][create-api]と印刷 [pp. 1576–1577][p1576]
2. **端末への適用** — 同じ `deploymentId` の `list-effective-deployments` で `A9E-Pilot-01` がモノグループ配布の `SUCCEEDED` に達したことを確認します。単体のモノへの配布では `COMPLETED` を確認します。`QUEUED` なら保留し、最後の端末報告と接続状況を確認します。失敗なら `iotJobId` とモノ名でジョブ実行を照会し、失敗詳細を確認します。印刷 [pp. 1577–1580][p1577]、[pp. 1617–1618][p1617]
3. **実稼働** — `get-core-device` のヘルスと最終更新、`list-installed-components` の名前・版・状態・最終報告・導入元を照合します。この例では v1.4.0 が `RUNNING` で、更新後に当該端末・版の収集データが届くこと、または同等の業務ヘルス指標が正常であることを確認します。古い `HEALTHY`、過去の `RUNNING`、通知未着だけを根拠に先へ進めず、新しい報告か別経路での観測を待ちます。印刷 [pp. 1618–1620][p1618]、[pp. 1624–1626][p1624]

```mermaid
flowchart TD
    A["配布受付: deploymentId とターゲットを確認"] --> B{"対象端末の適用は成功?"}
    B -->|"待ち・失敗・不明"| C["保留: 実行状況・失敗詳細・接続を確認"]
    B -->|"成功"| D{"期待版の新しい報告と業務動作を確認できた?"}
    D -->|"不明・異常"| E["保留: 報告時刻・端末ログ・業務観測を確認"]
    D -->|"確認済み"| F["実稼働を確認"]
```

補足図「配布受付から実稼働までの A9E 確認手順」。判断根拠は印刷 [pp. 1576–1580][p1576]、[pp. 1616–1620][p1616]、[pp. 1624–1626][p1624] です。

A9E 固有の未確認事項は、採用する ABOS・Greengrass ランタイム（nucleus／Lite）とその版、対象のモノ・グループの構成、現場の回線断と許容待機時間、報告間隔・報告の鮮度判定・通知の監視期限、ログを取得できる経路と担当、収集データの送信先・正常性の合格基準です。この例の実稼働判定は架空の条件で、Lite に nucleus の版別条件を適用するには [ランタイムの機能互換性](../fundamentals/runtime-selection.md#greengrass-機能の互換性) を別途確認します。

[p1576]: ../../../../greengrass-v2-developer-guide.pdf#page=1600
[p1577]: ../../../../greengrass-v2-developer-guide.pdf#page=1601
[p1616]: ../../../../greengrass-v2-developer-guide.pdf#page=1640
[p1617]: ../../../../greengrass-v2-developer-guide.pdf#page=1641
[p1618]: ../../../../greengrass-v2-developer-guide.pdf#page=1642
[p1619]: ../../../../greengrass-v2-developer-guide.pdf#page=1643
[p1620]: ../../../../greengrass-v2-developer-guide.pdf#page=1644
[p1621]: ../../../../greengrass-v2-developer-guide.pdf#page=1645
[p1622]: ../../../../greengrass-v2-developer-guide.pdf#page=1646
[p1623]: ../../../../greengrass-v2-developer-guide.pdf#page=1647
[p1624]: ../../../../greengrass-v2-developer-guide.pdf#page=1648
[p1625]: ../../../../greengrass-v2-developer-guide.pdf#page=1649
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[deploy]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/check-deployment-status.html
[notifications]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/deployment-health-notifications.html
[notifications-en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/deployment-health-notifications.html
[device-health]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-status.html
[deploy-errors]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/troubleshooting-deployment.html
[component-errors]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/troubleshooting-component.html
[develop-components]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-greengrass-components.html
[eb]: https://docs.aws.amazon.com/ja_jp/eventbridge/latest/userguide/eb-what-is.html
[eb-getting-started]: https://docs.aws.amazon.com/ja_jp/eventbridge/latest/userguide/
[eb-create]: https://docs.aws.amazon.com/ja_jp/eventbridge/latest/userguide/eb-create-rule-wizard.html
[eb-patterns]: https://docs.aws.amazon.com/ja_jp/eventbridge/latest/userguide/eb-event-patterns.html
[sns-policy]: https://docs.aws.amazon.com/ja_jp/eventbridge/latest/userguide/eb-use-resource-based.html#eb-sns-permissions
[cfn]: https://docs.aws.amazon.com/ja_jp/AWSCloudFormation/latest/TemplateReference/AWS_Events.html
[fleetstatus]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html
[create-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CreateDeployment.html
[deploy-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_Deployment.html
[get-deploy]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_GetDeployment.html
[effective]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_EffectiveDeployment.html
[iot-job]: https://docs.aws.amazon.com/iot/latest/apireference/API_Job.html
[execution]: https://docs.aws.amazon.com/iot/latest/apireference/API_JobExecution.html
[core-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_GetCoreDevice.html
[core-summary]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CoreDevice.html
[installed-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ListInstalledComponents.html
[installed-cli]: https://docs.aws.amazon.com/cli/latest/reference/greengrassv2/list-installed-components.html
[installed]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_InstalledComponent.html
