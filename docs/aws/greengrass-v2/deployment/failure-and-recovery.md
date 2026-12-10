# 配布失敗時のロールバック・中止・再配布

失敗した端末を以前の設定に戻すときは失敗時ポリシー、未受信の端末への配布を止めるときは自動中止または手動キャンセル、既に適用された内容を変えるときは改訂による再配布を検討します。

## 原典と収録範囲

AWS IoT Greengrass デベロッパーガイド、バージョン 2 の「コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする」。この範囲の物理 PDF ページ（先頭を 1 とする）は印刷ページ +24 です。

| 原典の節 | 印刷ページ・続きの位置 | 物理 PDF ページ |
| --- | --- | --- |
| デプロイオプション | pp. 1547–1549。p. 1547 の下部に見出し。失敗時のデプロイポリシーは p. 1548 の後半。「設定を停止」は p. 1548 末尾に見出し、本文は p. 1549 冒頭 | [1571–1573][p1547] |
| デプロイの作成 › AWS CLI 手順 5 | pp. 1555–1558。手順 5 は p. 1555 の下部。障害処理ポリシーは p. 1556 末尾、選択肢・既定値・重要事項は p. 1557 冒頭、設定例は p. 1558 冒頭まで | [1579–1582][p1555] |
| 展開の改訂 | pp. 1573–1575。p. 1573 の下部に見出し、p. 1574 冒頭から CLI 手順 1–4、p. 1575 冒頭にペイロードの構造と手順 5–6 | [1597–1599][p1573] |
| デプロイをキャンセルする | pp. 1575–1576。p. 1575 の下部に見出し、p. 1576 冒頭の CLI 手順 1–2 と結果まで。以降は「デプロイのステータスを確認する」 | [1599–1600][p1575] |

対象節には本文、箇条書き、重要事項・注記、CLI コマンドと設定例があります。表、脚注、構成図・フロー図・状態遷移図は対象紙面にありません。下の比較表と Mermaid は A9E 向けの補足です。

出典は Amazon Web Services, Inc. and/or its affiliates（Copyright © 2026）の上記保存版と対応する公開資料です。AWS 公開文書に基づく改編は [CC BY-SA 4.0][cc]、AWS のコード例は [MIT-0][mit] です。保存版の日本語の語順と改行を整え、Markdown の見出し・箇条書きと参照リンクを付けました。設定例のページまたぎと長い `merge` の折り返しを結合し、字下げを整えました。A9E の比較、例、図、および公開 API の補足を加えました。掲載する原典例の ARN・名前・ID は原典のプレースホルダーで、認証値の置換箇所はありません。[AWS Site Terms（License and Site Access）][terms] ｜ [デプロイオプション][manage] ｜ [デプロイの作成][create] ｜ [展開の改訂][revise] ｜ [デプロイをキャンセルする][cancel]

## デプロイオプション

印刷 [pp. 1547–1549][p1547]。デプロイを作成するとき、更新を受け取る端末と更新の配布方法を制御するために、次の項目を設定できます。

1. **AWS IoT Greengrass コンポーネント**（pp. 1547–1548）。ターゲット端末にインストールして実行するソフトウェアモジュールを定義します。端末は自分のプラットフォームがサポートされているコンポーネントを受信します。異なるプラットフォームを含むグループにも配布できます。そのプラットフォームをサポートしないコンポーネントは端末にデプロイされません。カスタムコンポーネントと AWS 提供コンポーネントを配布でき、Greengrass が依存関係を特定して依存先も配布します。[コンポーネントの開発][develop] ｜ [AWS 提供のコンポーネント][provided]

   各コンポーネントで配布する版と設定更新を定義します。端末に存在するコンポーネントでは既存設定、存在しないコンポーネントでは既定設定に変更を適用します。設定値を既定にリセットする項目と、端末にマージする新しい値を指定できます。異なるターゲットから互換性のある版のデプロイを受けたときは、作成タイムスタンプに従って設定更新を適用します。[コンポーネント設定の更新][config]

   **重要（p. 1548）** Greengrass はすべての依存先についてサポートされる最新版をインストールします。グループに新しい端末を追加したときや、その端末を対象とするデプロイを更新したとき、AWS 提供のパブリックコンポーネントの新しいパッチ版が自動で入る場合があります。Nucleus などの自動更新は予期しない再起動を伴う場合があります。意図しない更新を避けるには、デプロイ作成時に使用したい版を直接指定します。[Core ソフトウェアの OTA 更新][ota] ｜ [Nucleus 更新時の停止と再接続](../operations/updates.md#コアデバイスの考慮事項)
2. **デプロイポリシー**（p. 1548）。設定を安全に適用できる時点と、適用が失敗したときの処理を定義します。コンポーネントから更新可能と報告されるのを待つか、失敗時にその端末を以前の設定に戻すかを指定できます。[デプロイの作成の手順 5](#デプロイの作成の手順-5)
3. **設定を停止**（見出し p. 1548、本文 p. 1549）。停止する時点と方法を定義します。基準が満たされるとデプロイは停止して失敗します。たとえば最小数の端末がデプロイを受け取った後、適用に失敗した端末が指定割合に達したら停止する設定ができます。[中止条件](rollout-policies.md#中止条件)
4. **ロールアウト設定**（p. 1549）。ターゲット端末への配布速度を定義します。最小レートと最大レートの閾値を設定して、指数的に速度を上げられます。[展開速度](rollout-policies.md#展開速度)
5. **タイムアウト設定**（p. 1549）。端末ごとに適用に許される最大時間を定義します。指定時間を超えると、その端末での適用は失敗します。[実行中のタイムアウト](rollout-policies.md#実行中のタイムアウト)

**重要（p. 1549）** カスタムコンポーネントは S3 バケットのアーティファクトを指定できます。Core ソフトウェアはコンポーネントの配布時に AWS クラウドからアーティファクトを取得します。コアデバイスのロールは既定では S3 バケットへのアクセスを許可しないため、該当バケットからダウンロードする許可をロールに付けます。[アーティファクトの S3 バケットへのアクセス](../components/artifacts.md#コアデバイスの取得権限)

原典のトピック：[デプロイの作成][create] ｜ [サブデプロイを作成する](targets.md#サブデプロイを作成する) ｜ [展開の改訂](#展開の改訂) ｜ [デプロイをキャンセルする](#デプロイをキャンセルする) ｜ [デプロイのステータスを確認する](offline-devices.md#デプロイのステータスを確認する)

## デプロイの作成の手順 5

印刷 [pp. 1555–1558][p1555]。安全に適用できる時点と失敗時の処理を定義する場合は、任意で `deploymentPolicies` オブジェクトを `deployment.json` に加えます。設定項目は原典の順です。

1. **コンポーネント更新ポリシー `componentUpdatePolicy`（任意）**。リソースの解放や再起動前の重要な処理を終えるために、準備ができるまで更新を延期できるかを定義します。各コンポーネントが更新通知に応答するまでの時間も定義します。
   - `action`（任意）。`NOTIFY_COMPONENTS` では停止・更新前に各コンポーネントに通知し、準備完了を待ちます。各コンポーネントは `SubscribeToComponentUpdates` IPC で通知を受信できます。`SKIP_NOTIFY_COMPONENTS` では通知と待機を省きます。既定値は `NOTIFY_COMPONENTS` です。
   - `timeoutInSeconds`。各コンポーネントが `DeferComponentUpdate` IPC で更新通知に応答するための時間（秒）。時間内に応答がなければそのコアデバイスでデプロイを進めます。既定値は **60 秒**です。
2. **設定検証ポリシー `configurationValidationPolicy`（任意）**。各コンポーネントがデプロイからの設定更新を検証できる期間を定義します。`SubscribeToValidateConfigurationUpdates` IPC で自分への設定更新を購読し、`SendConfigurationValidityReport` IPC で Core ソフトウェアへ有効かどうかを報告できます。設定更新が無効ならデプロイは失敗します。
   - `timeoutInSeconds`（任意）。各コンポーネントが設定更新を検証する時間（秒）。時間内に応答がなければそのコアデバイスでデプロイを進めます。既定値は **30 秒**です。
3. **障害処理ポリシー `failureHandlingPolicy`（任意）**。デプロイが失敗したコアデバイスをロールバックするかを指定する文字列です。
   - `ROLLBACK`。Core ソフトウェアは失敗したコアデバイスを以前の設定に戻します。**既定値**です。
   - `DO_NOTHING`。Core ソフトウェアは失敗したコアデバイスで新しい設定を保持します。新しい設定が無効なら、コンポーネントが動作しなくなる場合があります。

   **重要（p. 1557）** Core ソフトウェアはブートストラップデプロイ（Nucleus の版を更新するか、[ブートストラップライフサイクルステップ][bootstrap]のあるコンポーネントを含むデプロイ）ではこのポリシーを無視します。ブートストラップデプロイが失敗すると、`DO_NOTHING` を指定しても以前の設定に戻します。再起動後のコアデバイスを動作できる状態に保つためです。

原典の `deployment.json`（印刷 [pp. 1557–1558][p1557]）。例の更新通知 **30 秒**と設定検証 **60 秒**はこの入力での設定値です。

```json
{
  "targetArn": "targetArn",
  "deploymentName": "deploymentName",
  "components": {
    "com.example.IndustrialDashboard": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "reset": [
          "/network/useHttps",
          "/tags"
        ],
        "merge": "{\"tags\":[\"/boiler/1/temperature\",\"/boiler/1/pressure\",\"/boiler/2/temperature\",\"/boiler/2/pressure\"]}"
      }
    }
  },
  "deploymentPolicies": {
    "componentUpdatePolicy": {
      "action": "NOTIFY_COMPONENTS",
      "timeoutInSeconds": 30
    },
    "configurationValidationPolicy": {
      "timeoutInSeconds": 60
    },
    "failureHandlingPolicy": "ROLLBACK"
  }
}
```

## 展開の改訂

印刷 [pp. 1573–1575][p1573]。ターゲットのモノまたはモノグループごとに、アクティブなデプロイは一度に 1 件です。既存ターゲットへの新しいデプロイで、コンポーネントの定義が前のリビジョンから置き換わります。旧デプロイにあったコンポーネントを新しいデプロイで定義しなければ、Core ソフトウェアはターゲット端末からそのコンポーネントを削除します。稼働中のコンポーネントを維持したい場合は、前のコンポーネントと設定を出発点として改訂します。新規作成と同じ `CreateDeployment` を使います。[デプロイの作成][create]

### デプロイを改訂するには（AWS CLI）

以下は原典の手順とコマンドの参照例です。

1. `targetArn` を対象の AWS IoT モノまたはモノグループの ARN に置き換えて一覧を取得します。結果に含まれるターゲットの最新デプロイから、次の手順で使う `deploymentId` をコピーします（p. 1574）。

   ```bash
   aws greengrassv2 list-deployments --target-arn targetArn
   ```

   **注記（p. 1574）** 最新以外のリビジョンを元に改訂することもできます。`--history-filter ALL` を指定してターゲットの全デプロイを一覧表示し、元にする ID をコピーします。

2. `deploymentId` を手順 1 の ID に置き換えます。レスポンスにデプロイの詳細が含まれます。詳細にはメタデータ、コンポーネントとジョブ設定があります（p. 1574）。

   ```bash
   aws greengrassv2 get-deployment --deployment-id deploymentId
   ```

3. `deployment.json` を作成し、手順 2 のレスポンスをコピーします（p. 1574）。
4. `deployment.json` の JSON オブジェクトから次のキーと値の組を削除します（p. 1574）。

   - `deploymentId`
   - `revisionId`
   - `iotJobId`
   - `iotJobArn`
   - `creationTimestamp`
   - `isLatestForTarget`
   - `deploymentStatus`

   `CreateDeployment` のペイロードの構造は次のとおりです（p. 1575）。型名を含む構造例なので、実際に渡すファイルでは取得した設定から値を設定します。

   ```text
   {
       "targetArn": "String",
       "components": Map of components,
       "deploymentPolicies": DeploymentPolicies,
       "iotJobConfiguration": DeploymentIoTJobConfiguration,
       "tags": Map of tags
   }
   ```

5. `deployment.json` で、名前（`deploymentName`）、コンポーネント（`components`）、ポリシー（`deploymentPolicies`）、ジョブ設定（`iotJobConfiguration`）、タグ（`tags`）のうち必要な項目を変更します（p. 1575）。[各項目の指定方法][create]
6. `deployment.json` からデプロイを作成します。レスポンスの新しい `deploymentId` でデプロイのステータスを確認します（p. 1575）。[ステータスの確認](offline-devices.md#ターゲットまたは-id-による確認)

   ```bash
   aws greengrassv2 create-deployment --cli-input-json file://deployment.json
   ```

**補足** p. 1575 の構造例には `deploymentName` が省かれています。手順 5 のとおり、作成 API の任意項目として指定できます。取得 API と作成 API の項目の対応を照合し、手順 4 の列挙以外にも現在の取得レスポンスに作成 API 非対応の項目があれば除きます。親デプロイの場合、新しい親リビジョンがその親のリビジョンとサブデプロイを置き換える注記（p. 1573 上部）も確認します。[GetDeployment][get-api] ｜ [CreateDeployment][create-api] ｜ [サブデプロイの作成後](targets.md#サブデプロイの作成後)

## デプロイをキャンセルする

印刷 [pp. 1575–1576][p1575]。アクティブなデプロイをキャンセルすると、未受信の対象コアデバイスへのインストールを防げます。モノグループ宛ての場合は、後から加わる端末もその継続デプロイを受信しません。デプロイ済みの端末で動作しているコンポーネントはそのままです。キャンセルされたデプロイを受け取った端末上のコンポーネントを修正するには、新しいデプロイを作成するか、既存のデプロイを改訂します。[デプロイの作成][create] ｜ [展開の改訂](#展開の改訂)

### デプロイをキャンセルするには（AWS CLI）

原典の CLI 手順（p. 1576）。

1. `targetArn` をターゲットの AWS IoT モノまたはモノグループの ARN に置き換えます。レスポンスからターゲットの最新デプロイの `deploymentId` をコピーします。新しいリビジョンの作成時に以前のデプロイはキャンセルされるので、ターゲットに対してアクティブになり得るのは最新リビジョンだけです。

   ```bash
   aws greengrassv2 list-deployments --target-arn targetArn
   ```

2. `deploymentId` を手順 1 の ID に置き換えてキャンセルします。成功すると Greengrass のデプロイ状態が `CANCELED` になります。

   ```bash
   aws greengrassv2 cancel-deployment --deployment-id deploymentId
   ```

## 復旧操作の比較

| 操作 | 誰が何を対象にするか・既定値 | 適用済み | 実行中 | 未接続 |
| --- | --- | --- | --- | --- |
| 失敗時ポリシー | Core ソフトウェアが、適用に失敗したコア 1 台で実行。`ROLLBACK` が既定。通常は `DO_NOTHING` も選べ、ブートストラップ失敗時は指定にかかわらずロールバック | 成功した端末の版・設定はそのまま | 適用が失敗したコアで、以前の設定への復帰または新しい設定の保持が行われる | 未受信の端末では未実行。アクティブなデプロイを受信して適用する際に評価される |
| 自動中止 | AWS IoT Jobs がジョブ単位で `abortConfig` を評価。失敗種別、最低件数と失敗割合を設定。原典の手順 6 に既定値の記載なし | 適用済みの版・設定はそのまま | `IN_PROGRESS` は自動中止で取り消されず、個別の終端結果を確認する | 新規展開が停止し、`QUEUED` は取り消される。受信後に切断していた端末は実行状態も確認する |
| 手動キャンセル | 運用者が対象のアクティブな Greengrass デプロイ ID を指定。アクティブにできるのはターゲットの最新リビジョン | 適用済みの版・設定はそのまま | 受信済みには API による変更が及ばない。途中で実行が止まる時点や最終的な端末状態はこの節で規定されていない | 未受信ならキャンセルされた配布は届かず、現行の版・設定が残る。グループへ後から加わる端末も同じ。受信後の切断なら実行状態を確認する |
| 改訂 | 運用者が同じモノまたはモノグループに `CreateDeployment` で新しいリビジョンを作成。アクティブな配布を置き換える | 新リビジョンの適用で版・設定が変わる。残すコンポーネントを入力に含める | 旧リビジョンのジョブはキャンセルされる。端末での旧処理の停止時点や新リビジョンの適用結果は端末ごとに確認する | 接続するまでは端末側に最後に適用された状態が残る。接続後はその時点で有効な配布と受信・実行状態を確認する |
| 再配布 | 運用者が原因を取り除いた構成や検証済みの旧版を新しいデプロイとして届ける運用。同一ターゲットなら改訂の手順を使う | 既に成功した端末も、同じターゲットに含まれれば新リビジョンの対象になる | 新旧のデプロイ ID とジョブ ID を区別して結果を追う | 継続配布として、対象端末が再接続して新リビジョンを適用するまで、最終確認時の状態を記録する |

手動キャンセルの未受信／受信済みの境界は公開 `CancelDeployment` API によります。自動中止の `QUEUED` と `IN_PROGRESS` の扱いは AWS IoT Jobs の仕様です。最低件数の分母としきい値の等号は資料間で表現が異なります。[CancelDeployment][cancel-api] ｜ [AWS IoT Jobs の自動中止][jobs] ｜ [中止条件の比較](rollout-policies.md#中止条件) ｜ [デプロイの継続性と再接続](offline-devices.md#デプロイ)

旧リビジョンを元にして再配布する場合も、新しい ID の配布です。旧版の成果物を取得できるか、他ターゲットの要求版と両立するか、データ形式に互換性があるかを確認します。とくに設定は現行の値にマージされるため、単に旧版を選ぶだけで後から追加した設定キーが消えるとは限りません。戻すキーを特定して `reset` と `merge` を決めます。アプリが書いた外部データや OS の復元は、対象の Greengrass 節で規定されていません。[配布先とモノグループの重複](targets.md#配布先の比較) ｜ [コンポーネント設定の更新][config]

## A9E向け設計補足

### 配布前・配布中・配布後の判断例

架空の例として、計測用コンポーネントを稼働させる A9E 群に新しい版を配布します。A9E の Core の版、アプリの正常判定、再接続期限、データ形式の互換性はこの資料からは確定できません。

| 障害が見つかった時点 | 復旧操作の判断 | 確認すべき状態 | 判断に使う原典 |
| --- | --- | --- | --- |
| 配布前。先行配布の計画レビューで、監視用コンポーネントが入力から抜けていると分かる | まだ作成していない候補の配布を保留する。アクティブなリビジョンから `components` と設定を引き継いで候補を修正する | 現行ターゲットと `deploymentId`、保持するコンポーネント、要求版と取得権限、対象グループの所属、失敗時ポリシーと中止条件 | デプロイオプション pp. 1547–1549、展開の改訂 pp. 1573–1575 |
| 配布中。ある端末で設定検証が失敗し、別の端末は実行中、別の端末はオフライン | 失敗端末は `ROLLBACK` の結果を確認する。設定済みの自動中止条件に達したときはジョブが待機中の展開を止める。条件に達する前でも、以後の受信を止めたいときは最新のアクティブなデプロイを手動キャンセルする | リビジョンの状態とジョブ実行の状態を別々に確認する。失敗原因、既に適用された版、実行中の終端結果、オフライン端末の最終更新時刻と再接続後の受信状況を確認する | デプロイオプション pp. 1548–1549、CLI 手順 5 pp. 1555–1558、キャンセル pp. 1575–1576、状態確認 pp. 1576–1580 |
| 配布後。`SUCCEEDED` の端末で、計測データが業務システムに届かないことが判明 | 既に適用した端末に、検証済みの旧版・旧設定または修正版を新しいリビジョンとして再配布する。ABOS の起動障害であれば下の SWUpdate／起動面の確認へ進む | 端末ごとの新リビジョンの `SUCCEEDED`、実際に動作する版と設定、データ疎通、旧版が更新後のデータを読めるか。オフライン端末は接続後に同じ項目を確認する | 展開の改訂 pp. 1573–1575、キャンセル pp. 1575–1576、状態確認 pp. 1576–1580 |

Greengrass のデプロイ状態 `CANCELED` と、改訂後に旧リビジョンの AWS IoT ジョブで確認する `CANCELLED` は別の状態です（印刷 p. 1576）。状態確認では、クラウド側のデプロイ ID とジョブ ID、端末ごとの `QUEUED`・`IN_PROGRESS`・終端状態、`detailed-deployment-status` と `deployment-failure-cause`、端末上の Core・コンポーネントのログとアプリの動作を突き合わせます。どの版が入っているかを確認できない端末は復旧確認待ちとして残します。[配布全体と端末状態の読み方](offline-devices.md#配布全体と端末状態の読み方)

```mermaid
flowchart TD
    A["障害を検出"] --> B{"問題のリビジョンを作成済みか"}
    B -->|いいえ| C["配布を保留し現行構成と入力を照合"]
    B -->|はい| D{"未受信端末への配布を止めるか"}
    D -->|はい| E["自動中止の結果を確認、必要なら手動キャンセル"]
    D -->|いいえ| F["端末ごとの結果を確認"]
    E --> F
    F --> J{"適用に失敗した端末があるか"}
    J -->|はい| K["失敗時ポリシーと端末の復帰結果を照合"]
    J -->|いいえ| G{"端末の現行構成を直すか"}
    K --> G
    G -->|はい| H["確認済みの版と設定で改訂・再配布"]
    G -->|いいえ| I["終端結果と端末で動く版・設定を確認"]
    H --> I
```

A9E 向け補足図。印刷 pp. 1548–1549、1556–1558、1573–1576 の条件から、運用者の判断順を組み立てたものです。

### Greengrass と ABOS の復旧範囲

| 障害が起きた層 | 復旧の範囲 | A9E で確認するもの |
| --- | --- | --- |
| Greengrass の配布・実行 | コアが管理するコンポーネントの版・設定と、モノまたはモノグループに届けるリビジョン。Nucleus の更新に伴う再起動もあり得る | デプロイと端末ジョブの状態、実行中のコンポーネントの版、Core の起動とログ。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [サービス起動と設定の永続化](../core-device/service-and-persistence.md) |
| ABOS の SWUpdate・起動 | SWU が指定するコンテナ、設定、OS や起動関連の更新。SWU の検証・書き込み失敗と、新しい面に切り替えた後の起動失敗を切り分ける | SWUpdate のログ、`abos-ctrl status` で見える起動面と切り替え履歴、更新をまたぐ設定・データの保存先。[SWUpdate の更新対象](../../../a9e/os/swupdate.md#更新対象から方式を選ぶ) ｜ [SWUpdate に失敗したとき](../../../a9e/os/swupdate.md#インストールに失敗したとき) ｜ [ロールバック状態を確認する](../../../a9e/os/rollback.md#ロールバック状態を確認する) ｜ [ユーザーデータの保存先](../../../a9e/os/persistence.md#ユーザーデータの保存先) |

ABOS の起動面が戻っても、クラウドの Greengrass 配布状態は別途確認します。共有領域に残るデータや、再起動後の Core が取得する継続配布を確認してから、アプリがどの版・設定・データで再開したかを判定します。

[p1547]: ../../../../greengrass-v2-developer-guide.pdf#page=1571
[p1555]: ../../../../greengrass-v2-developer-guide.pdf#page=1579
[p1557]: ../../../../greengrass-v2-developer-guide.pdf#page=1581
[p1573]: ../../../../greengrass-v2-developer-guide.pdf#page=1597
[p1575]: ../../../../greengrass-v2-developer-guide.pdf#page=1599
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[manage]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html#deployment-options
[create]: https://docs.aws.amazon.com/greengrass/v2/developerguide/create-deployments.html
[revise]: https://docs.aws.amazon.com/greengrass/v2/developerguide/revise-deployments.html
[cancel]: https://docs.aws.amazon.com/greengrass/v2/developerguide/cancel-deployments.html
[develop]: https://docs.aws.amazon.com/greengrass/v2/developerguide/develop-greengrass-components.html
[provided]: https://docs.aws.amazon.com/greengrass/v2/developerguide/public-components.html
[config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/update-component-configurations.html
[ota]: https://docs.aws.amazon.com/greengrass/v2/developerguide/update-greengrass-core-v2.html
[bootstrap]: https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html#recipe-lifecycle-bootstrap
[get-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_GetDeployment.html
[create-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CreateDeployment.html
[cancel-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CancelDeployment.html
[jobs]: https://docs.aws.amazon.com/iot/latest/developerguide/jobs-configurations-details.html
