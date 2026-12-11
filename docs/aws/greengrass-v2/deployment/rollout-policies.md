# 展開速度・中止条件・タイムアウト

配布先を選ぶときは [配布先とモノグループの重複](targets.md) を参照してください。このページでは、対象への通知速度、配布を止める条件、端末ごとの実行時間を扱います。

## 原典と収録範囲

AWS IoT Greengrass デベロッパーガイド、バージョン 2 の「コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする」。PDF 先頭を 1 とする物理ページは、以下の範囲では印刷ページに 24 を加えた番号です。

| 節・位置 | 印刷ページ | 物理 PDF ページ | 収録範囲 |
| --- | ---: | ---: | --- |
| モノのグループからデバイスを削除する末尾／デプロイ | 1546–1547 | [1570–1571][p1546] | 「デプロイオプション」直前まで。グループ離脱、継続配布、オフライン端末、グループ追加とリビジョンは [既存ページ](targets.md#継続デプロイと複数ターゲットの設定) を参照。 |
| デプロイオプション | 1547–1549 | [1571–1573][p1547] | オプションの導入から、中止・ロールアウト・タイムアウトの三項目を経て、末尾の S3 の重要事項まで。開始ページのフッターは前の節名「デプロイ」。 |
| デプロイの作成 › 導入、AWS CLI 手順 1–4 | 1549–1555 | [1573–1579][p1549] | 導入、警告、既存のジョブ設定を引き継ぐ手順と、ポリシー入力までの流れを収録。手順 4 のコンポーネント固有の設定・実行オプションと単独例は、ジョブ設定の対象範囲外。 |
| デプロイの作成 › AWS CLI 手順 5–8 | 1555–1559 | [1579–1583][p1555] | 手順 5 の端末側ポリシーとブートストラップ例外、手順 6 のジョブ設定と全体例、手順 7–8 のタグ・作成・応答。手順 5 の例は pp. 1557–1558、手順 6 の例は pp. 1558–1559。 |
| デプロイの作成 › コンポーネント設定の更新／サブデプロイを作成する | 1560–1569 | [1584–1593][p1560] | p. 1560 の見出しでコンポーネント設定の説明に移り、設定例が p. 1569 の前半まで続く。後半からサブデプロイの別節。その対象選択は [既存ページ](targets.md#サブデプロイを作成する) を参照。 |

対象箇所の紙面には本文、箇条書き、警告・注記・重要事項、コード例があります。照合対象の表、脚注、構成図・フロー図・状態遷移図はありません。下の比較表と A9E の Mermaid 図はこのページで追加したものです。

出典は Amazon Web Services, Inc. and/or its affiliates の上記保存版（Copyright © 2026）と対応する公開ガイドです。AWS Site Terms の *License and Site Access* に従い、AWS 公開文書に基づく改編は [CC BY-SA 4.0][cc]、AWS のコード例は [MIT-0][mit] です。PDF の語順、改行、組版上の空白、箇条書きとコードの字下げを整え、ページ参照、補足の比較表、合成例を加えました。原典コード内で折り返された `merge` 文字列とページをまたぐ JSON を結合しました。掲載する原典例には認証値の置換箇所がありません。合成例の ARN は置き換え用の表記です。[AWS Site Terms][terms] ｜ [デプロイオプションの公開版][manage] ｜ [デプロイの作成の公開版][create]

## デプロイオプション

印刷 [pp. 1547–1549][p1547]。デプロイを作成する際、どのデバイスに更新を届けるかと、どのように更新を届けるかを制御できます。設定項目は原典の順です。

1. **AWS IoT Greengrass コンポーネント**（pp. 1547–1548）。対象デバイスでインストール・実行するソフトウェアモジュールを定義します。対象グループに複数プラットフォームのデバイスが混在していても配布できます。受信・デプロイの対象になるのは、そのコンポーネントがサポートするプラットフォームのデバイスです。カスタムコンポーネントと AWS 提供のコンポーネントを配布でき、Greengrass が依存関係を特定して依存先も配布します。[コンポーネントの開発][develop] ｜ [AWS 提供のコンポーネント][provided]

   各コンポーネントで配布するバージョンと設定の更新を指定します。端末にコンポーネントが存在する場合は既存設定に、未導入の場合はコンポーネントの既定設定に変更を適用します。既定値に戻す設定値と新たにマージする値を指定できます。複数ターゲットの指定版が両立するときの設定更新は、デプロイの作成タイムスタンプ順です。[コンポーネント設定の更新][config] ｜ [複数ターゲットの設定](targets.md#継続デプロイと複数ターゲットの設定)

   **重要（p. 1548）** Greengrass は各依存先のサポート対象の最新版をインストールします。モノグループに端末を追加したり、対象のデプロイを更新したりする際、AWS 提供のパブリックコンポーネントの新しいパッチ版が自動で入ることがあります。Nucleus の更新などにより予期しない再起動が起こり得ます。意図しない更新を防ぐには、使用したいコンポーネント版をデプロイに直接含めます。[Core ソフトウェアの OTA 更新][ota]
2. **デプロイポリシー**（p. 1548）。安全に設定をデプロイできる時点と、適用失敗時の処理を定義します。コンポーネントから更新可能と報告されるまで待つか、デバイスを以前の設定にロールバックするかを選べます。
3. **設定を停止**（見出しは p. 1548、本文は p. 1549）。いつ、どのようにデプロイを止めるかを定義します。条件成立でデプロイは停止して失敗します。例として、最小数のデバイスがデプロイを受け取った後、そのデプロイの適用に失敗したデバイスが所定の割合に達すると停止する設定があります。
4. **ロールアウト設定**（p. 1549）。対象デバイスへのロールアウト速度を定義します。最小レートと最大レートで範囲を設定し、速度を指数的に上げられます。
5. **タイムアウト設定**（p. 1549）。各デバイスがデプロイを適用するために使える最大時間を定義します。その時間を超えたデバイスは適用に失敗します。

**重要（p. 1549）** カスタムコンポーネントは S3 バケットにアーティファクトを置けます。Core ソフトウェアは配布時にアーティファクトを AWS クラウドからダウンロードします。コアデバイスのロールには既定でバケットへのアクセス許可がないため、アーティファクトを置いたバケットから取得できるよう許可を付与します。[コアデバイスの取得権限](../components/artifacts.md#コアデバイスの取得権限)

## デプロイの作成

印刷 [pp. 1549–1550][p1549]。モノまたはモノグループを対象に、配布するコンポーネントとデプロイジョブの配布方法を設定します。AWS CLI では入力を JSON ファイルで定義できます。単台はモノ、複数台は対象端末を含むモノグループを指定します。既存ターゲットのソフトウェアを更新するときは「展開の改訂」を参照します。[通常デプロイの対象指定](targets.md#通常デプロイの対象指定) ｜ [静的モノグループ][static] ｜ [動的モノグループ][dynamic] ｜ [展開の改訂][revise]

**警告（p. 1550）** 以前のデプロイに含まれていたコンポーネントを `CreateDeployment` の新しいデプロイから外すと、コアデバイスからアンインストールされます。これを避けるには `ListDeployments` で対象の既存デプロイを確認し、`GetDeployment` で取得したデプロイを出発点にします。

### AWS CLI 手順 1–4

以下のコマンドは原典の参照例です。

1. `deployment.json` を作成し、次をコピーします。入力の `targetArn` 値を `arn:aws:iot:region:account-id:thing/thingName` または `arn:aws:iot:region:account-id:thinggroup/thingGroupName` に置き換えます（p. 1550）。

   ```json
   {
     "targetArn": "targetArn"
   }
   ```

2. 修正する既存デプロイがあるか確認します（p. 1551）。

   **a.** 対象の ARN を `targetArn` に入れて一覧を取得します。

   ```bash
   aws greengrassv2 list-deployments --target-arn targetArn
   ```

   レスポンスは対象の最新デプロイのリストです。**空の場合は、手順 2b の詳細取得と手順 2c の値のコピーを省略し、手順 3 の任意の名前指定に進みます。** 既存デプロイがある場合は、その `deploymentId` をコピーして手順 2b–c に進みます。

   **原典の表記（手順 2a）** 保存版の印刷 [p. 1551（PDF p. 1575）][p1551] は「Step 3 はスキップできます」と記載しており、公開日本語版も同じ趣旨の表記です。公開英語版の `skip to Step 3` は手順 3 へ直接進むという意味です。手順 2b–c は既存デプロイの ID と取得結果を使い、印刷 p. 1552 の手順 3 は新しいデプロイの名前を任意で指定します。[AWS 公開日本語版][create-ja] ｜ [AWS 公開英語版][create]

   **注記（p. 1551）** 最新リビジョン以外を修正するには `--history-filter ALL` で全デプロイを一覧表示し、修正するデプロイの ID をコピーします。

   **b.** `deploymentId` を取得した ID に置き換え、メタデータ、コンポーネント、ジョブ設定を含むデプロイの詳細を取得します。

   ```bash
   aws greengrassv2 get-deployment --deployment-id deploymentId
   ```

   **c.** レスポンスから `deploymentName`（名前）、`components`（コンポーネント。アンインストールするものはこのオブジェクトから削除）、`deploymentPolicies`（デプロイポリシー）、`iotJobConfiguration`（ジョブ設定）、`tags`（タグ）を `deployment.json` にコピーします。新しいデプロイに合わせて各値を変更できます。

3. 任意で `deploymentName` を設定します（p. 1552）。

   ```json
   {
     "targetArn": "targetArn",
     "deploymentName": "deploymentName"
   }
   ```

4. `components` にコンポーネント名をキーとするオブジェクトを追加します（pp. 1552–1555）。版、設定更新（リセットしてからマージ）、任意のプロセス実行設定を定義します。原典の単独例は手順 4 の範囲にあり、後続の原典例はそのうち `com.example.IndustrialDashboard` を使用します。[設定更新の公開版][config] ｜ [実行ユーザーと Docker](../components/runtime-permissions.md)

### 手順 5 デプロイポリシー

印刷 [pp. 1555–1558][p1555]。端末側で安全に適用できる時点と適用失敗時の処置を定める場合は、任意で `deploymentPolicies` を `deployment.json` に追加し、次の項目を指定します。

1. **`componentUpdatePolicy`（任意）**。コンポーネントがリソースを解放したり、再起動・更新適用前に重要な処理を終えたりするまで、更新を延期できるかと、通知への応答時間を設定します。
   - `action`（任意）。`NOTIFY_COMPONENTS` は停止・更新前に各コンポーネントへ通知し、準備を待ちます。通知は `SubscribeToComponentUpdates` IPC で受け取れます。`SKIP_NOTIFY_COMPONENTS` は通知と待機を省きます。既定は `NOTIFY_COMPONENTS` です。
   - `timeoutInSeconds`。`DeferComponentUpdate` IPC で更新通知に応答するための時間（秒）。時間内に応答がなければそのコアでデプロイが進みます。既定は **60 秒**です。
2. **`configurationValidationPolicy`（任意）**。各コンポーネントが設定更新を検証できる時間を定義します。`SubscribeToValidateConfigurationUpdates` IPC で通知を購読し、`SendConfigurationValidityReport` IPC で検証結果を Core ソフトウェアに報告できます。無効な設定更新はデプロイ失敗になります。
   - `timeoutInSeconds`（任意）。検証に使える時間（秒）。時間内に応答がなければそのコアでデプロイが進みます。既定は **30 秒**です。
3. **`failureHandlingPolicy`（任意）**。コアで適用に失敗した場合の文字列です。`ROLLBACK` は以前の設定に戻し、`DO_NOTHING` は新しい設定を保持します。後者では無効な設定でコンポーネントが動かなくなる可能性があります。既定は `ROLLBACK` です。

   **重要（p. 1557）** Nucleus 版を更新するか、ブートストラップライフサイクルステップを含むコンポーネントを配布するデプロイでは、Core ソフトウェアはこの障害処理ポリシーを無視します。失敗すると `DO_NOTHING` でも以前の設定に戻し、再起動後にコアデバイスが動作する状態を保ちます。

手順 5 の原典 `deployment.json`（印刷 [pp. 1557–1558][p1557]）。この例で設定する 30 秒と 60 秒は上記の既定値と逆の組み合わせです。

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

### 手順 6 ジョブ設定

印刷 [pp. 1558–1559][p1558]。Greengrass は AWS IoT Core のジョブでデプロイをコアデバイスに届けるため、停止、ロールアウト、タイムアウトには IoT Core ジョブの設定を使います。任意で `deployment.json` に `iotJobConfiguration` オブジェクトを追加し、必要な項目を定義します。[AWS IoT デベロッパーガイドのジョブ設定][jobs-details]

手順 6 の原典 `deployment.json`。二種類の増速基準を含む掲載値を保持しています。入力として使う際の現行 API との違いは [AWS 公式仕様の補足](#aws-公式仕様の補足) を参照してください。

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
  },
  "iotJobConfiguration": {
    "abortConfig": {
      "criteriaList": [
        {
          "action": "CANCEL",
          "failureType": "ALL",
          "minNumberOfExecutedThings": 100,
          "thresholdPercentage": 5
        }
      ]
    },
    "jobExecutionsRolloutConfig": {
      "exponentialRate": {
        "baseRatePerMinute": 5,
        "incrementFactor": 2,
        "rateIncreaseCriteria": {
          "numberOfNotifiedThings": 10,
          "numberOfSucceededThings": 5
        }
      },
      "maximumPerMinute": 50
    },
    "timeoutConfig": {
      "inProgressTimeoutInMinutes": 5
    }
  }
}
```

### 手順 7–8 タグと作成

印刷 [p. 1559][p1559]。

7. 任意で `tags` を追加します。[Greengrass V2 リソースにタグを付ける][tags]
8. `deployment.json` からデプロイを作成します。

   ```bash
   aws greengrassv2 create-deployment --cli-input-json file://deployment.json
   ```

   レスポンスの `deploymentId` を使ってデプロイの状態を確認できます。[デプロイのステータスを確認する][status]

## AWS 公式仕様の補足

保存版の「デプロイオプション」と手順 6 はジョブの三設定を任意とし、JSON で設定例を示しています。次の表の範囲・型や判定の詳細は公開 API 仕様と IoT Core ガイドによります。保存版の手順 6 にある数値は設定例です。

### 展開速度

`iotJobConfiguration.jobExecutionsRolloutConfig` は対象のモノごとに未実行のジョブを通知する速度を、台／分で制御します。適用前の通知段階に作用し、インストールの同時実行数や完了台数／分を保証しません。

| 選択肢・項目 | 保存版の対応 | 作用する段階と公開仕様 |
| --- | --- | --- |
| 固定（`maximumPerMinute` のみ） | p. 1549 のロールアウト設定。手順 6 には固定だけの例はなく、p. 1559 の指数例の上限が `50`。 | 通知を送るときの一定の上限。任意の整数 1–1000 台／分。 |
| 指数（`exponentialRate.baseRatePerMinute`） | p. 1549 の最小レート、p. 1559 の例は `5`。 | 通知開始時の速度。指数設定に必須の整数 1–1000 台／分。 |
| `exponentialRate.incrementFactor` | p. 1549 の指数的な増加、p. 1559 の例は `2`。 | 増速基準を満たすたびに速度に掛ける係数。指数設定に必須。範囲 1–5、小数点以下 1 桁まで。 |
| `exponentialRate.rateIncreaseCriteria` | p. 1559 の例は通知 `10` 台、成功 `5` 台を併記。 | 指数設定に必須。Greengrass API は `numberOfNotifiedThings`（通知した台数）または `numberOfSucceededThings`（適用成功台数）の片方を指定するよう案内。各値は 1 以上の整数。 |
| 指数の上限（`maximumPerMinute`） | p. 1549 の最大レート、p. 1559 の例は `50`。 | 増速後も通知はこの台数／分を上限とする。固定と同じフィールド。 |

[Greengrass API のロールアウト設定][rollout-api] ｜ [指数レート][exp-api] ｜ [増速基準][increase-api]

- **原典例の両基準**。公開版「デプロイの作成」にも二項目があります。IoT Core ガイドの別の例では、両方の指定例に対し通知数または成功数のどちらかが段階の閾値に達すると増速し、段階ごとに累計の閾値が上がると説明しています。Greengrass API の入力を設計するときは片方を指定し、保存版どおりに二項目を渡した場合のサービス挙動は未確認とします。[公開版「デプロイの作成」][create] ｜ [IoT Core の増速例][jobs-details] ｜ [Greengrass 増速基準][increase-api]
- **適用対象の境界**。継続配布ではグループに後から加わったコアに最新デプロイが送られます。IoT Core の動的モノグループ向け継続ジョブの説明では、ロールアウト設定が制御するのはジョブ作成までの所属端末です。作成後の加入端末には加入時にほぼリアルタイムで実行が作られます。初回通知の上限を、後日加入の端末群に対する配布ゲートに使う設計は避けます。[既存ページの継続デプロイ](targets.md#継続デプロイと複数ターゲットの設定) ｜ [IoT Core の動的モノグループの説明][jobs-details]
- **既定値の出典**。IoT Core の `CreateJob` で固定レートの `maximumPerMinute` を省略すると 1000 とする記載があります。この記載は IoT Core 直接設定向けです。保存版の手順 6 と Greengrass のロールアウト型には Greengrass で省略した場合の既定値の記載がありません。[IoT Core の設定 API ガイド][jobs-api] ｜ [Greengrass のロールアウト型][rollout-api]

### 中止条件

`iotJobConfiguration.abortConfig.criteriaList` にジョブ内で評価する中止ルールを置きます（印刷 pp. 1548–1549、1558–1559）。ルールの値は対象ジョブ単位です。

| 項目 | 原典例（p. 1559） | 公開仕様と運用上の意味 |
| --- | --- | --- |
| `action` | `CANCEL` | 成立時に中止。必須で、有効値は `CANCEL`。 |
| `failureType` | `ALL` | 分子に数える失敗種別。必須。`FAILED`、`REJECTED`、`TIMED_OUT`、全三種を対象にする `ALL`。 |
| `minNumberOfExecutedThings` | `100` | 判定を開始する母数の下限。必須の整数、最小 1。IoT Jobs の設定ガイドは完了した実行数を使用。API の「受信」との表現差は下記。 |
| `thresholdPercentage` | `5` | 対象種別の失敗実行数 ÷ 完了した実行数 × 100（IoT Jobs の設定ガイドの例）。必須で最大 100、小数点以下 2 桁まで。 |

[Greengrass API の中止条件][abort-api] ｜ [IoT Core API の中止条件][iot-abort] ｜ [IoT Jobs の設定 API ガイド][jobs-api]

- **判定の分母と境界**。IoT Jobs の設定 API ガイドでは、完了した実行（成功と失敗を含む）を分母とし、最低完了件数に到達した後に「少なくとも」指定割合で中止する例を示しています。単なるターゲット台数や、未完了の `QUEUED`／`IN_PROGRESS` はその分母に入りません。ジョブ実行の削除は完了件数の計算に影響します。一方、保存版と Greengrass／IoT Core API の項目説明は最低件数を設定または通知の「受信」と表現し、Greengrass API の冒頭は件数・割合とも「超える」と記述しています。以下では IoT Jobs の設定ガイドの完了件数モデルで計算し、AWS 上の等号成立時の挙動は未確認として扱います。[IoT Jobs の設定 API ガイド][jobs-api] ｜ [Greengrass API の中止条件][abort-api] ｜ [IoT Core API の中止条件][iot-abort]
- **成立後**。IoT Jobs の自動中止は新たな展開を止め、`QUEUED` の実行を取り消します。すでに `IN_PROGRESS` の実行はこの条件による取り消しを受けず、個別の終端結果を追う必要があります。コア上で失敗した際の設定の扱いは [手順 5 のポリシー](#手順-5-デプロイポリシー) で定義します。[IoT Core の中止・再試行の説明][jobs-details]
- **既定値**。保存版の手順 6 に中止条件の既定値は記載されていません。指定する場合は、各ルールに表の四項目を設定します。[Greengrass API のジョブ構成][job-api] ｜ [中止条件][abort-api]

### 実行中のタイムアウト

`iotJobConfiguration.timeoutConfig.inProgressTimeoutInMinutes` は対象端末ごとのジョブ実行が `IN_PROGRESS` になった時点から進む分単位のタイマーです。ジョブ作成時刻、通知時刻、キューに入った時刻、端末がまだオフラインの期間は開始点に含みません。期限までに終端状態に達しない場合、実行は `TIMED_OUT` になります。中止条件が `TIMED_OUT` または `ALL` を対象にしていれば、この結果は分子に入ります。[Greengrass API のタイムアウト][timeout-api] ｜ [IoT Core の実行タイマー][jobs-details]

- **原典との対応**。印刷 p. 1549 の端末ごとの最大適用時間を、手順 6 の p. 1559 では `5` 分に設定しています。Greengrass API の項目は任意で、指定範囲は 1–10080 分（7 日）です。保存版に省略時の既定値の記載はありません。IoT Core コンソールの説明では、IoT Jobs 直接設定の既定はタイムアウトなしです。[Greengrass API のタイムアウト][timeout-api] ｜ [AWS IoT コンソールの説明][jobs-console]
- **他のタイマーの境界**。手順 5 の更新通知と設定検証の待ち時間は各コンポーネント向けの秒単位で、応答がなければ適用が進みます。IoT Core にある実行ごとのステップタイマーは IoT Jobs の操作で指定する別の項目です。[AWS IoT Jobs のタイムアウト設定][jobs-api]

### コンソールと CLI・API の入力対応

保存版の「デプロイの作成」（pp. 1549–1559）は AWS CLI の手順を掲載しています。コンソール列は公開資料で確認できる **AWS IoT Jobs のカスタムジョブの設定欄**との対応です。Greengrass の配布を AWS IoT コンソールで直接作成する手順ではありません。Greengrass のコンソールの詳細設定で `Deployment policies` を扱うことは AWS の公開サンプルで確認しました。Greengrass コンソールにおける三つのジョブ設定欄の有無、ラベル、表示条件は未確認です。Greengrass の入力は手順 6 の AWS CLI、または同じ形の `CreateDeployment` リクエストで指定できます。[AWS IoT コンソールのジョブ設定][jobs-console] ｜ [AWS 公開サンプルの Greengrass デプロイ手順][gg-console] ｜ [CreateDeployment の仕様][create-api]

| 方針 | コンソールでの対応 | AWS CLI の `deployment.json` ／ Greengrass `CreateDeployment` |
| --- | --- | --- |
| 固定／指数の通知速度 | IoT Jobs の **Rollout configuration** → **Constant rate**／**Exponential rate**。指数では開始レート、係数、通知数または成功数の条件。 | `iotJobConfiguration.jobExecutionsRolloutConfig` の `maximumPerMinute`、指数の場合は加えて `exponentialRate`（原典例は開始 `5`、係数 `2`、上限 `50`）。 |
| 失敗割合で中止 | IoT Jobs の **Abort configuration**。失敗種別、最低件数、割合。公開コンソールガイドの中止欄で最低件数を説明するラベルは **Increment factor** と表記されているため、意味は API フィールドで照合する。 | `iotJobConfiguration.abortConfig.criteriaList`（原典例は `ALL`、`100` 件、`5`%、`CANCEL`）。 |
| 実行中の制限 | IoT Jobs の **Timeout configuration** → **Enable timeout** → 期間。 | `iotJobConfiguration.timeoutConfig.inProgressTimeoutInMinutes`（原典例は `5` 分）。 |
| コンポーネントの更新通知・検証・適用失敗処理 | Greengrass の **Configure Advanced Settings** → **Deployment policies**。 | 最上位の `deploymentPolicies`（手順 5）。その秒単位のタイマーと障害時ロールバックは上の三項目と別の入力。 |

## A9E向け設計補足

### 少数の先行配布から拡大する

合成例では、先行 3 台を `A9E-Pilot`、拡大 30 台を `A9E-Expansion` に所属させ、対象集合が重ならない二つの通常デプロイを想定します。同じ `com.example.Telemetry` の `1.4.0` を配布します。ターゲット・グループ・所属が重なる場合の確認は [配布先とモノグループの重複](targets.md) を参照してください。グループの作成や所属の変更はこの例では行いません。

| 判断 | 設定する場所と設計例 | 理由 |
| --- | --- | --- |
| 先行を低速にする | 先行ジョブの `jobExecutionsRolloutConfig.maximumPerMinute` を `1` 台／分に固定。 | 小さい集団に一定の上限で通知し、端末ごとの挙動を観察する。 |
| 拡大を承認する | 運用側の判定。先行全 3 台の `SUCCEEDED`、各端末で更新後 15 分間にテレメトリ欠測なし、想定外の再起動なし、をすべて確認して拡大用デプロイを作成する。未報告端末、失敗、観察時間不足、異常のいずれかがあれば保留する。 | 別ジョブの開始条件に、ジョブ結果とアプリケーションの健全性を両方使う。ジョブ内の増速条件は別グループを開始しない。 |
| 拡大内で増速する | 拡大ジョブの `exponentialRate` で `2` 台／分から、成功が累計 `5` 台に達すると `2` 倍、次の段階は累計 `10` 台で再び増速。`maximumPerMinute` は `8` 台／分。 | 通知だけで増速せず、拡大グループ自身の適用成功を確認しながら通知上限を `2 → 4 → 8` 台／分と上げる。 |
| 自動中止する | 両ジョブの `abortConfig.criteriaList` で `ALL` と `CANCEL`。先行は最低完了 `2` 件・`30`%、拡大は最低完了 `10` 件・`20`%。 | 先行 3 台のうち 1 台でも失敗すれば拡大判定を通さない。先行の自動中止は序盤の 1 件だけで評価せず、拡大は 1 件の失敗だけで大きな集団を停止しないよう最低件数を設ける。 |
| 適用が長引いた端末を判定する | 各ジョブの `timeoutConfig.inProgressTimeoutInMinutes` は `12` 分。 | 合成入力で想定した通常適用 4–7 分に最長側で 5 分の余裕を取る。オンラインになるまでの待ち時間と、成功後 15 分の観察時間は運用側で別に追う。 |

原典上の根拠は「デプロイオプション」（印刷 pp. 1547–1549）と「デプロイの作成」手順 5–6（pp. 1555–1559）です。台数、閾値、通知速度、観察時間、実行時間はすべて合成例の設計値です。

```mermaid
flowchart TD
    A["先行 3 台のジョブを開始"] --> B{"全台成功し 15 分間の健全性確認を通過？"}
    B -->|はい| C["拡大 30 台のジョブを開始"]
    B -->|未完了・異常あり| D["拡大を保留"]
    C --> E{"拡大ジョブの中止条件が成立？"}
    E -->|はい| F["新規展開を停止し待機中の実行を取り消す"]
    E -->|いいえ| G["上限と成功数条件に従い展開を続ける"]
    F --> H["実行中の端末は個別に終端結果を確認"]
```

A9E 合成例の判断フロー。根拠は保存版「デプロイの作成」手順 6、印刷 [pp. 1558–1559][p1558] と [IoT Jobs の実行条件][jobs-details] です。

### 合成入力

先行用の `deployment.json` の例です。

```json
{
  "targetArn": "arn:aws:iot:region:account-id:thinggroup/A9E-Pilot",
  "deploymentName": "A9E-Pilot-1.4.0",
  "components": {
    "com.example.Telemetry": { "componentVersion": "1.4.0" }
  },
  "iotJobConfiguration": {
    "jobExecutionsRolloutConfig": { "maximumPerMinute": 1 },
    "abortConfig": {
      "criteriaList": [
        {
          "action": "CANCEL",
          "failureType": "ALL",
          "minNumberOfExecutedThings": 2,
          "thresholdPercentage": 30
        }
      ]
    },
    "timeoutConfig": { "inProgressTimeoutInMinutes": 12 }
  }
}
```

拡大用の `deployment.json` の例です。

```json
{
  "targetArn": "arn:aws:iot:region:account-id:thinggroup/A9E-Expansion",
  "deploymentName": "A9E-Expansion-1.4.0",
  "components": {
    "com.example.Telemetry": { "componentVersion": "1.4.0" }
  },
  "iotJobConfiguration": {
    "jobExecutionsRolloutConfig": {
      "exponentialRate": {
        "baseRatePerMinute": 2,
        "incrementFactor": 2,
        "rateIncreaseCriteria": { "numberOfSucceededThings": 5 }
      },
      "maximumPerMinute": 8
    },
    "abortConfig": {
      "criteriaList": [
        {
          "action": "CANCEL",
          "failureType": "ALL",
          "minNumberOfExecutedThings": 10,
          "thresholdPercentage": 20
        }
      ]
    },
    "timeoutConfig": { "inProgressTimeoutInMinutes": 12 }
  }
}
```

### 合成入力の判定

中止の数値判定は公開 IoT Jobs ガイドの完了件数モデルを用います。しきい値ちょうどの比較結果は、このモデルと API 文言の差を明示するための確認ケースです。

| 合成観測 | 計算・結果 |
| --- | --- |
| 先行 3 台が成功し、各台の更新後 15 分間に欠測・想定外の再起動がない | `3/3` が成功で、健全性条件も成立。拡大可。 |
| 先行 3 台が成功したが、1 台の健全性確認が 14 分のみ | ジョブは成功していても観察条件が未達。拡大保留。 |
| 先行完了 1 件、その 1 台が失敗。2 台は未完了 | `1/1 = 100%` だが最低 2 件未満で自動中止しない。拡大保留。 |
| 先行完了 3 件、そのうち 1 件がタイムアウト | `1/3 ≈ 33.33%` で最低 2 件と 30% を超える。中止条件成立。全台成功を満たさず拡大保留。 |
| 拡大成功が累計 4、5、10、15 件 | 通知上限は順に `2, 4, 8, 8` 台／分。 |
| 拡大完了 12 件、そのうち失敗 2 件 | `2/12 ≈ 16.67%` で自動中止しない。 |
| 拡大完了 12 件、そのうち `FAILED`、`REJECTED`、`TIMED_OUT` が各 1 件。別に待機 16 台、実行中 2 台 | `3/12 = 25%` で最低 10 件と 20% を超える。待機中 16 台は取り消し対象。実行中の 2 台は終端結果を追跡する。 |
| 拡大完了 10 件、そのうち失敗 2 件 | `2/10 = 20%`。IoT Jobs ガイドの「少なくとも」のモデルではいずれも等号成立。実サービスでの境界判定は未確認。 |
| 09:00 に通知、09:30 に `IN_PROGRESS`。09:41 に成功するケースと、09:43 でも終端結果のないケース | 経過 11 分で成功したケースは期限内。後者は開始後 12 分の 09:42 が期限で、13 分経過時点ではタイムアウト対象。 |

実際の A9E のランタイム・バージョン、対象の所属と有効な他の配布、接続性、ダウンロード・適用に要する時間、端末の再起動やテレメトリの正常条件、タイムアウトや中止後のローカル状態は未確認です。合成例の検証はローカルでの JSON 構文と計算に限ります。

[Greengrass V2 の分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[p1546]: ../../../../greengrass-v2-developer-guide.pdf#page=1570
[p1547]: ../../../../greengrass-v2-developer-guide.pdf#page=1571
[p1549]: ../../../../greengrass-v2-developer-guide.pdf#page=1573
[p1551]: ../../../../greengrass-v2-developer-guide.pdf#page=1575
[p1555]: ../../../../greengrass-v2-developer-guide.pdf#page=1579
[p1557]: ../../../../greengrass-v2-developer-guide.pdf#page=1581
[p1558]: ../../../../greengrass-v2-developer-guide.pdf#page=1582
[p1559]: ../../../../greengrass-v2-developer-guide.pdf#page=1583
[p1560]: ../../../../greengrass-v2-developer-guide.pdf#page=1584
[manage]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html#deployment-options
[create]: https://docs.aws.amazon.com/greengrass/v2/developerguide/create-deployments.html
[create-ja]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[create-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CreateDeployment.html
[config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/update-component-configurations.html
[develop]: https://docs.aws.amazon.com/greengrass/v2/developerguide/develop-greengrass-components.html
[provided]: https://docs.aws.amazon.com/greengrass/v2/developerguide/public-components.html
[ota]: https://docs.aws.amazon.com/greengrass/v2/developerguide/update-greengrass-core-v2.html
[static]: https://docs.aws.amazon.com/iot/latest/developerguide/thing-groups.html
[dynamic]: https://docs.aws.amazon.com/iot/latest/developerguide/dynamic-thing-groups.html
[revise]: https://docs.aws.amazon.com/greengrass/v2/developerguide/revise-deployments.html
[status]: https://docs.aws.amazon.com/greengrass/v2/developerguide/check-deployment-status.html
[tags]: https://docs.aws.amazon.com/greengrass/v2/developerguide/tag-resources.html
[job-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_DeploymentIoTJobConfiguration.html
[rollout-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobExecutionsRolloutConfig.html
[exp-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobExponentialRolloutRate.html
[increase-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobRateIncreaseCriteria.html
[abort-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobAbortCriteria.html
[timeout-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_IoTJobTimeoutConfig.html
[iot-abort]: https://docs.aws.amazon.com/iot/latest/apireference/API_AbortCriteria.html
[jobs-details]: https://docs.aws.amazon.com/iot/latest/developerguide/jobs-configurations-details.html
[jobs-api]: https://docs.aws.amazon.com/iot/latest/developerguide/job-configurations-api.html
[jobs-console]: https://docs.aws.amazon.com/iot/latest/developerguide/job-configurations-console.html
[gg-console]: https://github.com/aws-samples/aws-iot-device-defender-agent-sdk-python
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
