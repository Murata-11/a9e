# オフライン端末への配布と再接続

配布のリビジョンと端末ごとのジョブ実行を突き合わせて、再接続待ち、実行中、適用失敗を見分けます。

## 原典と収録範囲

同梱の AWS IoT Greengrass デベロッパーガイド、バージョン 2 の「コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする」を参照しています。PDF ページはファイルの先頭を 1 として数えます。

| 原典の節・位置 | 本文ページ | PDF ページ | 収録・参照する内容 |
| --- | ---: | ---: | --- |
| 章導入／コアデバイスのデプロイ | 1538 | [1562][p1538] | ターゲット、AWS IoT ジョブ、改訂時の置換と例。 |
| コンポーネント依存の解決 › コンポーネントの依存関係を解決する | 1539–1540 | [1563–1564][p1539] | 同名見出しから「一般的なコンポーネント依存関係解決の失敗」の直前まで。処理中にオフラインになったときに関係する、nucleus の候補版解決。 |
| デプロイ | 1547 | [1571][p1547] | 同名見出しから「デプロイオプション」の直前まで。オンライン・オフライン・グループ追加と以前のリビジョン。 |
| デプロイのステータスを確認する | 1576–1580 | [1600–1604][p1576] | 同名見出しから末尾まで。配布全体とデバイス単位の確認手順、失敗の詳細、レスポンス例。 |
| デプロイオプション／デプロイの作成／デプロイをキャンセルする | 1549、1558–1559、1575–1576 | [1573][p1549]、[1582–1583][p1558]、[1599–1600][p1575] | 比較に使う端末単位の実行期限、ジョブ設定、キャンセルと最新リビジョンの適用範囲。タイムアウト設定全体は [展開速度・中止条件・タイムアウト](rollout-policies.md#手順-6-ジョブ設定) を参照。 |

収録範囲に構成図・フロー図・状態遷移図、表、脚注はありません。印刷 pp. 1541、1544 の図は依存関係の競合を扱います。掲載先は [コンポーネント依存の解決](../components/versions-and-platforms.md#コンポーネント依存の解決) です。このページの比較表と時系列図は設計補足として追加しました。

原典は Amazon Web Services, Inc. and/or its affiliates（同梱版 Copyright © 2026）です。[AWS Site Terms][terms] の *License and Site Access* に従い、AWS 公開文書に基づく改編は [CC BY-SA 4.0][cc]、原典のコード例は [MIT-0][mit] です。PDF の組版上の改行と空白、語順、見出しとリストのマークアップを整え、ページをまたぐ JSON を結合しました。時刻・識別子・レスポンスの値は同梱版の例を保持しています。公開版は [コアデバイスのデプロイとデプロイ][manage]、[デプロイのステータスを確認する][check]、[デプロイの作成][create]、[デプロイをキャンセルする][cancel] です。

## コアデバイスのデプロイ

印刷 [p. 1538][p1538]。AWS IoT Greengrass では、デバイスまたはデバイスのグループにコンポーネントをデプロイできます。デプロイで、デバイスに送信するコンポーネントと設定を定義します。Greengrass コアデバイスを表す AWS IoT のモノまたはモノのグループをターゲットに指定します。AWS IoT Greengrass は [AWS IoT Core ジョブ][jobs] を使用してコアデバイスにデプロイします。ジョブをデバイスに展開する方法を設定できます。

各コアデバイスは、自分に対するデプロイのコンポーネントを実行します。同じターゲットへの新しいデプロイは、そのターゲットの以前のデプロイを上書きします。デプロイの作成時に、コアデバイスの既存ソフトウェアへ適用するコンポーネントと設定を定義します。

ターゲットのデプロイを改訂すると、以前のリビジョンのコンポーネントが新しいリビジョンのコンポーネントに置き換わります。たとえば、[ログマネージャー][log-manager] と [シークレットマネージャー][secret-manager] をモノグループ `TestGroup` にデプロイし、次にシークレットマネージャーだけを指定する別のデプロイを同じ `TestGroup` に作成します。そのグループのコアデバイスはログマネージャーを実行しなくなります。

## コンポーネントの依存関係を解決する

印刷 [pp. 1539–1540][p1539]。デプロイ中、Greengrass nucleus は最初に、端末で現在実行中の、要件を満たすローカル候補を探します。実行中のコンポーネントが要件を満たす場合、nucleus はレシピフォルダに保存されたレシピパスを取得し、ローカルストアから最新のローカルバージョンを見つけます。

AWS クラウドデプロイでは、nucleus が [`ResolveComponentCandidates` API][resolve] を呼び出します。この API は利用可能な最新バージョンから依存関係と要件を確認します。応答を受け取ると nucleus はその最新バージョンを選択します。AWS クラウドで要件を満たす版が見つからなければ、デプロイは失敗します。端末がオフラインの場合は、最初に見つけたローカル候補にフォールバックします。要件を満たすローカル候補が見つからない場合、デプロイは失敗します。

ローカルデプロイの場合、ローカル候補があり、AWS クラウドとの交渉なしで要件を満たす場合に、nucleus はその候補を使用します。そのような候補がなければデプロイは失敗します。

> **注記（p. 1540）** 解決されたレシピはすべて、後で参照できるようローカルに保存されます。

詳細は GitHub の [Dependency resolution][dependency] を参照してください。nucleus がすべてのコンポーネントを正常に解決できる場合、nucleus のログには次の行が含まれます。

```text
resolve-all-group-dependencies-finish. Finish resolving all groups dependencies.
```

**原典の例（p. 1540）**

- ComponentC バージョン 1.0.0–1.9.0 に依存する ComponentA をデプロイします。
- ComponentC バージョン 1.4.0–1.9.5 に依存する ComponentB もデプロイします。

nucleus は ComponentA と ComponentB の要件を満たす最新の ComponentC バージョンをデプロイします。原典の例では 1.9.0 です。

## デプロイ

印刷 [p. 1547][p1547]。デプロイは継続的です。デプロイを作成すると、AWS IoT Greengrass はオンラインのターゲット端末にデプロイをロールアウトします。オフラインのターゲット端末は、次回 AWS IoT Greengrass に接続したときにデプロイを受け取ります。ターゲットのモノグループにコアデバイスを追加すると、AWS IoT Greengrass はそのグループの最新デプロイを端末に送信します。

コアデバイスがコンポーネントをデプロイする前に、既定では端末上の各コンポーネントに通知します。Greengrass コンポーネントは、低バッテリーや中断できない処理などを理由に、通知に応答してデプロイを延期できます。デプロイを作成するときに、コンポーネントへ通知せずにデプロイするよう設定することもできます。[コンポーネントの更新を延期するチュートリアル][defer] ｜ [更新通知・待機・延期](../operations/updates.md#更新通知待機延期)

一つのターゲット（モノまたはモノグループ）が同時に持てるデプロイは 1 件です。そのターゲットに新しいデプロイを作成すると、AWS IoT Greengrass は以前のリビジョンを配布しなくなります。

## デプロイのステータスを確認する

印刷 [pp. 1576–1580][p1576]。AWS IoT Greengrass で作成したデプロイと、各コアデバイスにそのデプロイをロールアウトする AWS IoT ジョブのステータスを確認できます。デプロイがアクティブな間、AWS IoT ジョブは `IN_PROGRESS` です。新しいリビジョンを作成すると、以前のリビジョンの AWS IoT ジョブは `CANCELLED` になります（ガイドの表記。API の列挙値は `CANCELED`）。[AWS IoT の Job API][job]

- [ターゲットまたは ID による確認](#ターゲットまたは-id-による確認)
- [デバイスへのデプロイのステータスを確認する](#デバイスへのデプロイのステータスを確認する)

### ターゲットまたは ID による確認

印刷 [pp. 1576–1577][p1576]。ターゲットまたはデプロイ ID でデプロイを識別して確認します。

**ターゲットでデプロイステータスを確認するには（AWS CLI）**

`targetArn` を、ターゲットの AWS IoT のモノまたはモノグループの ARN に置き換え、ターゲットの最新デプロイの ID を取得します。

```bash
aws greengrassv2 list-deployments --target-arn targetArn
```

応答はターゲットの最新デプロイのリストです。デプロイオブジェクトにはデプロイのステータスが含まれます。

**ID でデプロイステータスを確認するには（AWS CLI）**

`deploymentId` を調べるデプロイの ID に置き換えます。

```bash
aws greengrassv2 get-deployment --deployment-id deploymentId
```

応答にはデプロイのステータスが含まれます。

### デバイスへのデプロイのステータスを確認する

印刷 [pp. 1577–1580][p1577]。個々のコアデバイスに適用されるデプロイジョブのステータスと、モノグループのデプロイでのジョブのステータスを確認できます。

**コアデバイスへのデプロイジョブのステータスを確認するには（AWS CLI、p. 1577）**

`coreDeviceName` を調べるコアデバイスの名前に置き換え、そのコアデバイスに対するすべてのデプロイジョブのステータスを取得します。

```bash
aws greengrassv2 list-effective-deployments --core-device-thing-name coreDeviceName
```

応答はコアデバイスのデプロイジョブのリストです。ジョブを `deploymentId` または `targetArn` で識別できます。各デプロイジョブには、そのコアデバイス上のジョブのステータスが含まれます。

**モノのグループのデプロイステータスを確認するには（AWS CLI、pp. 1578–1580）**

1. `targetArn` を対象モノグループの ARN に置き換え、既存のデプロイの ID を取得します。

   ```bash
   aws greengrassv2 list-deployments --target-arn targetArn
   ```

   応答はターゲットの最新デプロイのリストです。次の手順に使う `deploymentId` をコピーします。

   > **注記（p. 1578）** 最新以外を確認する場合は、引数 `--history-filter ALL` でターゲットの全デプロイを一覧表示し、確認するデプロイの ID をコピーします。

2. 前の手順の ID で `deploymentId` を置き換え、デプロイの詳細を取得します。原典の手順説明には `deploymentID`、コマンドには `deploymentId` と記載されています。

   ```bash
   aws greengrassv2 get-deployment --deployment-id deploymentId
   ```

   応答に含まれるデプロイ情報から、次の手順に使う `iotJobId` をコピーします。

3. `iotJobId` を前の手順のジョブ ID、`coreDeviceThingName` を確認するコアデバイスに置き換え、そのデプロイにおける端末のジョブ実行の詳細を取得します。

   ```bash
   aws iot describe-job-execution --job-id iotJobId --thing-name coreDeviceThingName
   ```

   応答にはコアデバイスのデプロイジョブの実行ステータスとその詳細が含まれます。`detailsMap` には次の情報が含まれます。

   - `detailed-deployment-status`（デプロイ結果のステータス）。次のいずれかです。
     - `SUCCESSFUL` — デプロイが成功しました。
     - `FAILED_NO_STATE_CHANGE` — コアデバイスがデプロイを適用する準備中に失敗しました。
     - `FAILED_ROLLBACK_NOT_REQUESTED` — デプロイが失敗しました。以前の動作構成へのロールバックを指定していないため、コアデバイスが正しく機能していない可能性があります。
     - `FAILED_ROLLBACK_COMPLETE` — デプロイが失敗し、コアデバイスは以前の動作設定に正常にロールバックしました。
     - `FAILED_UNABLE_TO_ROLLBACK` — デプロイが失敗し、以前の動作設定へのロールバックにも失敗しました。コアデバイスが正しく機能していない可能性があります。

     > **注記（p. 1579）** AWS IoT Greengrass Core ソフトウェアは、ブートストラップデプロイの障害処理ポリシーを無視します。ブートストラップデプロイは Greengrass nucleus のバージョンを更新するか、[ブートストラップライフサイクルステップを持つコンポーネント][bootstrap]を含みます。失敗時には常にロールバックが行われ、`FAILED_ROLLBACK_COMPLETE` または `FAILED_UNABLE_TO_ROLLBACK` が報告されます。[デプロイの作成][create]

     デプロイが失敗した場合は `deployment-failure-cause` とコアデバイスのログファイルで問題を特定します。[AWS IoT Greengrass ログのモニタリング][logs]
   - `deployment-failure-cause` — ジョブの実行が失敗した理由の追加情報を示すエラーメッセージです。

   **原典のレスポンス例（印刷 [pp. 1579–1580][p1579]）**

   ```json
   {
     "execution": {
       "jobId": "2cc2698a-5175-48bb-adf2-1dd345606ebd",
       "status": "FAILED",
       "statusDetails": {
         "detailsMap": {
           "deployment-failure-cause": "No local or cloud component version satisfies the requirements. Check whether the version constraints conflict and that the component exists in your AWS ##### with a version that matches the version constraints. If the version constraints conflict, revise deployments to resolve the conflict. Component com.example.HelloWorld version constraints: LOCAL_DEPLOYMENT requires =1.0.0, thinggroup/MyGreengrassCoreGroup requires =1.0.1.",
           "detailed-deployment-status": "FAILED_NO_STATE_CHANGE"
         }
       },
       "thingArn": "arn:aws:iot:us-west-2:123456789012:thing/MyGreengrassCore",
       "queuedAt": "2022-02-15T14:45:53.098000-08:00",
       "startedAt": "2022-02-15T14:46:05.670000-08:00",
       "lastUpdatedAt": "2022-02-15T14:46:20.892000-08:00",
       "executionNumber": 1,
       "versionNumber": 3
     }
   }
   ```

   **原典の表記（印刷 p. 1579、PDF p. 1603）** 同梱 PDF の紙面では `deployment-failure-cause` の該当箇所が `AWS ##### with` と表示され、抽出テキストにも `#` が 5 個あります。上の JSON は同梱 PDF の表記を保持しています。公開版の同じ応答例では、バージョン制約に合うコンポーネントが利用者の AWS アカウントに存在するかを確認する文で、日本語版は「AWS アカウント」、英語版は「AWS account」と表記しています。[公開日本語版][check] ｜ [公開英語版](https://docs.aws.amazon.com/greengrass/v2/developerguide/check-deployment-status.html)

## A9E向け設計補足

### 配布全体と端末状態の読み方

| 見る対象 | 確認箇所 | 読み方 |
| --- | --- | --- |
| Greengrass のデプロイ全体 | `list-deployments` または `get-deployment` の `deploymentStatus`、`deploymentId`、`isLatestForTarget` | `ACTIVE` は対象の配布全体の状態。対象とリビジョンを確定してから端末結果を見る。[Deployment API][deployment] |
| AWS IoT ジョブ全体 | `get-deployment` の `iotJobId` で特定した AWS IoT のジョブ | アクティブなデプロイのジョブは `IN_PROGRESS`（印刷 p. 1576）。端末の実行状態は下の欄で確認する。[Job API][job] |
| 特定コアの実行 | `list-effective-deployments` の `coreDeviceExecutionStatus`。モノグループでは `describe-job-execution` の `execution.status` も参照 | `QUEUED` はキューで実行待ち、`IN_PROGRESS` は実行中。どちらも接続状態を示すフィールドではない。失敗 `FAILED`、期限超過 `TIMED_OUT`、拒否 `REJECTED`、キャンセル `CANCELED` は個別に扱う。Greengrass の一覧ではモノへの成功が `COMPLETED`、モノグループへの成功が `SUCCEEDED`。[EffectiveDeployment API][effective] ｜ [JobExecution API][execution] |
| 適用結果の詳細 | `execution.statusDetails.detailsMap` と対象コアのログ | `detailed-deployment-status` と `deployment-failure-cause` は適用結果の調査に使う。たとえば `FAILED_NO_STATE_CHANGE` は準備段階での失敗（印刷 pp. 1578–1580）。 |

端末実行の `queuedAt` はキュー投入時刻、`startedAt` は実行開始時刻、`lastUpdatedAt` は実行の最終更新時刻です。これらは IoT への接続・切断・再接続時刻を表しません。時刻は同じタイムゾーンに揃えて、別に取得した接続記録や端末ログと照合します。実行が一覧に見当たらない場合は、対象・グループ所属・リビジョン・モノ名・展開状況を確認し、状態を未確認として扱います。[JobExecution API][execution] ｜ [ステータス確認の原典][check]

`inProgressTimeoutInMinutes` は、設定した場合に端末のジョブ実行が `IN_PROGRESS` に入ってから数える期限です。範囲は 1 分～7 日（10,080 分）。期限までに終端状態に達しなければ `TIMED_OUT` になります。配布の作成時刻、キュー投入時刻、切断時刻から計るオフライン待ち期限には使えません。印刷 p. 1549 は「各デバイス」の適用時間と説明し、印刷 pp. 1558–1559 の 5 分は設定例です。コンポーネント更新通知・設定検証の秒単位の設定は別に定義されます。[IoTJobTimeoutConfig API][timeout] ｜ [デプロイポリシーとジョブ設定](rollout-policies.md#手順-5-デプロイポリシー)

### 開始時の未接続と処理中の切断

| 状況 | 原典で規定される挙動 | 確認箇所 |
| --- | --- | --- |
| 開始時からオフラインのターゲット | 次回 Greengrass に接続したときにデプロイを受信。新たに対象モノグループに入ったコアにも、そのグループの最新デプロイが送信される。各ターゲットでアクティブにできるのは最新リビジョンのみ。グループのデプロイをキャンセルすると、後から追加したコアには配布されない（印刷 pp. 1547、1575–1576）。 | `deploymentId` とターゲットの所属を確認し、対象端末の `QUEUED` 等の状態を再接続前後で比較する。 |
| 受信して処理を始めた後に切断 | nucleus のクラウドデプロイの依存解決では、オフライン時に最初のローカル候補へフォールバックし、適合候補がなければ失敗する（印刷 pp. 1539–1540）。実行中タイムアウトが設定済みなら、期限は実行開始に基づく（印刷 pp. 1549、1558–1559 と Timeout API）。原典は切断したすべての処理段階での再開位置、即時再試行、最終成功を保証していない。 | 同一リビジョン・同一端末の `startedAt`、`lastUpdatedAt`、実行状態とタイムアウト設定、失敗の詳細、端末ログを確認する（印刷 pp. 1577–1580）。 |

### オンライン・オフライン・再接続の時系列

```mermaid
sequenceDiagram
    participant Cloud as Greengrass／AWS IoT ジョブ
    participant Wait as A9E-A（開始時からオフライン）
    participant Run as A9E-B（開始時はオンライン）
    Note over Cloud: 対象モノグループに有効なリビジョンを作成
    Cloud->>Run: オンラインの対象へロールアウト
    Note over Wait: 未接続。実行が記録済みなら QUEUED を確認
    Run-->>Cloud: 適用を開始。端末実行 IN_PROGRESS の例
    Note over Run: 適用中に切断
    Note over Run: 依存解決中の例ではローカル候補を確認
    Wait->>Cloud: 次回接続
    Cloud->>Wait: 対象に有効なデプロイを配布
    Run->>Cloud: 再接続
    Note over Cloud,Run: 同一端末の実行結果と端末ログを照合
```

**補足図「同じグループで接続条件が異なる 2 台の時系列」**。印刷 pp. 1539–1540、1547、1576–1580 と [EffectiveDeployment API][effective] を基にした模式図です。リビジョンが有効なままで、両端末が対象のグループに属する例です。下向きの並びは時系列の一例です。

### 配布待ちと失敗を見分ける例

複数の A9E を含むモノグループへ配布した場合を想定します。架空の観測結果です。

1. モノグループの最新デプロイを確認し、`deploymentId` から `iotJobId` を取得します。新しいリビジョンがあれば、調べるリビジョンの ID を履歴から特定します。
2. 未接続の A9E-A は、対象ジョブの実行が `QUEUED` で `startedAt` がない例とします。別に記録した接続情報と突き合わせて「配布待ち」と判断し、再接続後に同一リビジョンの端末状態を見直します。クラウドのジョブ全体が `IN_PROGRESS` でも、この A9E の適用開始は未確認です。
3. 処理中に切断した A9E-B は、同じジョブで `startedAt` があり、観測時の実行が `FAILED`、詳細が `FAILED_NO_STATE_CHANGE` の例とします。適用準備中の失敗として扱い、`deployment-failure-cause` と端末ログで依存版の競合などを確認します。切断と失敗原因の因果関係は、これらの記録を照合して判断します。別の端末で `TIMED_OUT` が出た場合は、実行開始と設定期限を照合して分類します。

判断に使った原典は「コンポーネントの依存関係を解決する」（印刷 pp. 1539–1540）、「デプロイ」（p. 1547）、「デプロイのステータスを確認する」（pp. 1576–1580）です。A9E で採用する Nucleus の種類・版、グループ所属管理、回線の復旧時間、運用上の待機期限、実タスクのローカル候補や成果物の保持、再接続後の再試行・ログ観測方法は未確認です。

[原典索引](../guide-index.md) ｜ [Greengrass V2 の分類別目次](../README.md#遠隔デプロイ) ｜ [用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[p1538]: ../../../../greengrass-v2-developer-guide.pdf#page=1562
[p1539]: ../../../../greengrass-v2-developer-guide.pdf#page=1563
[p1547]: ../../../../greengrass-v2-developer-guide.pdf#page=1571
[p1549]: ../../../../greengrass-v2-developer-guide.pdf#page=1573
[p1558]: ../../../../greengrass-v2-developer-guide.pdf#page=1582
[p1575]: ../../../../greengrass-v2-developer-guide.pdf#page=1599
[p1576]: ../../../../greengrass-v2-developer-guide.pdf#page=1600
[p1577]: ../../../../greengrass-v2-developer-guide.pdf#page=1601
[p1579]: ../../../../greengrass-v2-developer-guide.pdf#page=1603
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[terms]: https://aws.amazon.com/terms/
[manage]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html
[check]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/check-deployment-status.html
[create]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[cancel]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/cancel-deployments.html
[jobs]: https://docs.aws.amazon.com/ja_jp/iot/latest/developerguide/iot-jobs.html
[log-manager]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/log-manager-component.html
[secret-manager]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/secret-manager-component.html
[resolve]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ResolveComponentCandidates.html
[dependency]: https://github.com/aws-greengrass/aws-greengrass-nucleus/wiki/Deployment#dependency-resolution
[defer]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/defer-component-updates-tutorial.html
[logs]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/monitor-logs.html
[deployment]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_Deployment.html
[job]: https://docs.aws.amazon.com/iot/latest/apireference/API_Job.html
[effective]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_EffectiveDeployment.html
[execution]: https://docs.aws.amazon.com/iot/latest/apireference/API_JobExecution.html
[timeout]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobTimeoutConfig.html
[bootstrap]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html
