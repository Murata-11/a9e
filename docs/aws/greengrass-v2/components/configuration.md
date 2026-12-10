# コンポーネント設定の既定値・更新・リセット

Greengrass V2 の設定更新は、対象デバイス上の既存設定に対するパッチです。既存設定がない場合はレシピの既定設定を起点にします。両方を指定したときは、同じパスに対しても `reset`、`merge` の順に適用されます。

## 出典と収録範囲

原典は保存版 [AWS IoT Greengrass デベロッパーガイド、バージョン 2](../../../../greengrass-v2-developer-guide.pdf)（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）です。本文に印刷されたページと、PDF の先頭を 1 としたファイル上の位置を区別します。

| 原典の章・節 | 印刷ページ | PDF ページ |
| --- | --- | --- |
| コンポーネント › レシピリファレンス（p. 1503 開始） › レシピの形式 › `ComponentConfiguration` › `DefaultConfiguration` | 1506 | [1530](../../../../greengrass-v2-developer-guide.pdf#page=1530) |
| コンポーネント › レシピリファレンス › レシピ変数 › `component_dependency_name:configuration:json_pointer`（参照先） | 1528–1529 | [1552–1553](../../../../greengrass-v2-developer-guide.pdf#page=1552) |
| デプロイ › デプロイの作成（p. 1549 開始） › デプロイを作成するには (AWS CLI) | 1549–1559 | [1573–1583](../../../../greengrass-v2-developer-guide.pdf#page=1573) |
| デプロイ › デプロイの作成 › コンポーネント設定の更新 › 更新のリセット／マージの更新／マージ更新で recipe 変数を使用する／例 | 1560–1569 冒頭 | [1584–1593](../../../../greengrass-v2-developer-guide.pdf#page=1584) |

以下の原典対応節は日本語の独自表現で改編し、その部分に [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) を適用します。AWS のコマンド・設定例は [MIT-0](https://spdx.org/licenses/MIT-0.html) で、改編内容は [原典との差分](#原典との差分) に記録しています。原典の参照先は [公開版レシピリファレンス][recipe]、[公開版デプロイの作成][create]、[公開版コンポーネント設定の更新][update] です。ライセンスの出典は [AWS Site Terms](https://aws.amazon.com/terms/) です。

## レシピの既定設定

**レシピの形式、p. 1506。** `ComponentConfiguration` は任意のオブジェクトで、コンポーネントの設定やパラメータを表します。入れ子のパラメータや構造を持てます。内部の `DefaultConfiguration` に既定設定とその構造を定義すると、デプロイ時にコンポーネントへ渡す設定オブジェクトを指定できます。JSON と YAML を使った全体例は [産業用ダッシュボードのレシピ](#産業用ダッシュボードのレシピ) にあります。

**注記（p. 1506）。** Greengrass の設定値は JSON です。JSON の数値型では整数と浮動小数点数を区別しないため、値が浮動小数点数に変換される場合があります。コンポーネントとコアデバイス上で想定する型を揃えるには、数値を文字列として定義し、コンポーネントで整数または浮動小数点数へパースします。

## デプロイの作成

**導入、pp. 1549–1550。** コアデバイス 1 台にはその AWS IoT のモノを指定し、複数台には対象のデバイスを含むモノグループを指定します。配布するコンポーネントとロールアウト方法を AWS CLI に渡す JSON で定義できます。グループの詳細は [静的モノグループ][static] と [動的モノグループ][dynamic]、既存対象のソフトウェア更新は [展開の改訂][revise] を参照してください。

**警告（p. 1550）。** 前のデプロイに存在したコンポーネントを新しいデプロイから外すと、`CreateDeployment` でコアデバイスからアンインストールされます。意図しないアンインストールを防ぐには、`ListDeployments` で対象の既存デプロイを確認し、`GetDeployment` で取得した既存デプロイを出発点にします。

### デプロイを作成するには（AWS CLI）

1. `deployment.json` を作成します。`targetArn` をモノの `arn:aws:iot:region:account-id:thing/thingName` またはモノグループの `arn:aws:iot:region:account-id:thinggroup/thingGroupName` に置き換えます（p. 1550）。

   ```json
   {
     "targetArn": "targetArn"
   }
   ```

2. 既存デプロイを確認します（p. 1551）。
   1. 次のコマンドの `targetArn` を対象の ARN に置き換えます。レスポンスには対象の最新デプロイのリストが返ります。空なら既存デプロイはなく、原典では手順 3 を省略できます。存在する場合は `deploymentId` を控えます。

      ```bash
      aws greengrassv2 list-deployments --target-arn targetArn
      ```

      **注記（p. 1551）。** 最新リビジョン以外からも修正できます。`--history-filter ALL` を付けてすべてのデプロイを表示し、修正する ID を控えます。

   2. 次の `deploymentId` を控えた値に置き換え、メタデータ、コンポーネント、ジョブ設定を含む詳細を取得します。

      ```bash
      aws greengrassv2 get-deployment --deployment-id deploymentId
      ```

   3. レスポンスから `deploymentName`（名前）、`components`（コンポーネント）、`deploymentPolicies`（ポリシー）、`iotJobConfiguration`（ジョブ設定）、`tags`（タグ）を `deployment.json` にコピーします。新しいデプロイに合わせて変更でき、意図してアンインストールする場合は `components` から対象を外します。

3. 必要なら `deploymentName` をデプロイ名に置き換えます（p. 1552）。

   ```json
   {
     "targetArn": "targetArn",
     "deploymentName": "deploymentName"
   }
   ```

4. `components` に、キーをコンポーネント名、値を詳細オブジェクトとする組を追加します（pp. 1552–1555）。
   - バージョンを指定します。p. 1552 の項目名は `version`、同節の例および [API のキー][spec] は `componentVersion` です。
   - `configurationUpdate` は既存設定、既存設定がなければ既定設定に適用するパッチです。任意の `reset` は既定値に戻す JSON Pointer のリスト、任意の `merge` は追加・上書きする JSON をシリアライズした文字列です。Core はリセットを先に実行します。設定例は [手順 4 の設定例](#手順-4-の設定例) を参照してください。
   - 任意の `runWith` はコアデバイス上のシステムプロセスの設定です。以下の実行オプションを指定できます。パラメータを省略すると Nucleus に設定した既定値が使われます。
     - `posixUser` は各 Linux コアデバイスに存在するユーザーと任意のグループです。`user:group` 形式で指定し、グループを省略するとプライマリグループが使われます。
     - `windowsUser` は各 Windows コアデバイスに存在するユーザーです。ユーザー名とパスワードが LocalSystem アカウントの資格情報マネージャーに必要です。Nucleus v2.5.0 以降で使用できます。両 OS の指定方法は [コンポーネントのユーザーとグループ][user] を参照してください。
     - `systemResourceLimits` はジェネリックおよび非コンテナ化 Lambda コンポーネントのプロセスに適用できます。Nucleus v2.4.0 以降が必要で、Windows コアデバイスは対象外です。`cpus` は最大 CPU 時間で、利用可能な総 CPU 時間はコア数を基準にします。4 コアで `2` は各コアの 50%、1 コアで `0.25` は 25% に相当し、コア数を超えると CPU 使用率を制限しません。`memory` は RAM の上限をキロバイト単位で指定します。[システムリソース制限](../fundamentals/a9e-requirements.md#コンポーネントのシステムリソース制限を設定する)
5. 必要なら `deploymentPolicies` を設定します。適用を安全に行うタイミングと失敗時の動作を指定します（pp. 1555–1558）。
   1. `componentUpdatePolicy` は、リソースの解放や重要な処理などの準備が整うまで延期できるかを定義します。任意の `action` の既定 `NOTIFY_COMPONENTS` では停止・更新の前に通知し、準備を待ちます。コンポーネントは `SubscribeToComponentUpdates` IPC で通知を受信できます。`SKIP_NOTIFY_COMPONENTS` では通知も待機も行いません。`timeoutInSeconds` は `DeferComponentUpdate` IPC で応答する時間枠（既定 60 秒）です。時間内の応答がなければデプロイが進みます。
   2. `configurationValidationPolicy` は各コンポーネントの検証時間を定義します。`SubscribeToValidateConfigurationUpdates` IPC で通知を購読し、`SendConfigurationValidityReport` IPC で妥当性を返します。無効との報告でデプロイは失敗します。任意の `timeoutInSeconds` の既定は 30 秒で、時間内の応答がなければデプロイが進みます。
   3. `failureHandlingPolicy` の既定 `ROLLBACK` では失敗時にそのコアデバイスを以前の設定に戻します。`DO_NOTHING` では新設定を保持し、無効な設定の場合はコンポーネントが動作しなくなる可能性があります。

      **重要（p. 1557）。** Nucleus のバージョン更新またはブートストラップのライフサイクル手順を含むデプロイではこの障害処理ポリシーが無視されます。失敗時は `DO_NOTHING` の指定があっても以前の設定に戻し、再起動後にコアデバイスが動作できる状態を保ちます。

   設定ファイルは [手順 5・6 の設定例](#手順-56-の設定例) を参照してください。
6. 必要なら `iotJobConfiguration` を追加し、中止、ロールアウト、タイムアウトのオプションを設定します。Greengrass は AWS IoT Core ジョブを使うため、同じジョブ設定を指定できます。設定ファイルは [手順 5・6 の設定例](#手順-56-の設定例) を参照してください。（pp. 1558–1559）[ジョブのロールアウトと中止設定][jobs]
7. 必要ならデプロイに `tags` を追加します（p. 1559）。[Greengrass V2 リソースへのタグ付け][tagging]
8. 作成コマンドのレスポンスには `deploymentId` が含まれ、その ID で [デプロイのステータス][status] を確認できます（p. 1559）。

   ```bash
   aws greengrassv2 create-deployment --cli-input-json file://deployment.json
   ```

### 手順 4 の設定例

**基本設定更新の例（pp. 1553–1554）。** `pythonVersion` が必要な `com.example.PythonRuntime` をデプロイします。

```json
{
  "targetArn": "targetArn",
  "deploymentName": "deploymentName",
  "components": {
    "com.example.PythonRuntime": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "merge": "{\"pythonVersion\":\"3.7\"}"
      }
    }
  }
}
```

**リセット更新とマージ更新による設定更新の例（pp. 1554–1555）。** 産業用ダッシュボード `com.example.IndustrialDashboard` の既定設定は次のとおりです。

```json
{
  "name": null,
  "mode": "REQUEST",
  "network": {
    "useHttps": true,
    "port": {
      "http": 80,
      "https": 443
    }
  },
  "tags": []
}
```

1. `/network/useHttps` を既定の `true` に戻します。
2. `/tags` を既定の空のリストに戻します。
3. 2 基のボイラーの温度・圧力のデータストリームを特定するタグをマージします。

操作内容を示す原典例では、マージ対象を JSON オブジェクトとして記載しています。

```json
{
  "reset": [
    "/network/useHttps",
    "/tags"
  ],
  "merge": {
    "tags": [
      "/boiler/1/temperature",
      "/boiler/1/pressure",
      "/boiler/2/temperature",
      "/boiler/2/pressure"
    ]
  }
}
```

AWS CLI に渡す原典例では、同じマージ対象を JSON 文字列にします。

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
  }
}
```

### 手順 5・6 の設定例

**手順 5（pp. 1557–1558）。** デプロイポリシーを付けた原典例です。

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

**手順 6（pp. 1558–1559）。** 同じファイルにジョブ設定を付けた原典例です。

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

## コンポーネント設定の更新

**p. 1560。** コンポーネントのパラメータは JSON オブジェクトで表し、デプロイ時に変更できる既定値をレシピに定義します。デプロイ時にコンポーネントごとのパッチを指定できます。対象コアにコンポーネントがあれば既存設定を変更し、存在しなければそのデプロイの既定設定にパッチを適用します。

Core は既定値に戻す、またはキーを削除するリセット更新を先に行い、新しい値を設定するマージ更新を後に行います。コンポーネントはデプロイに伴う設定更新の通知を購読し、受け入れられない設定を拒否できます。[コンポーネント設定とやり取りする IPC][ipc]

- [更新のリセット](#更新のリセット)
- [マージの更新](#マージの更新)
- [例](#例)

### 更新のリセット

**pp. 1560–1561。** `reset` に指定した値は対象コアで既定値に戻ります。既定値がない場合はそのキーが設定から外れます。これを使って、無効な設定が原因で壊れたコンポーネントを修復できます。

値は [JSON Pointer の仕様][pointer] に従う文字列のリストで指定します。ネストしたキーは先頭の `/` に続けて各階層を `/` で区切ります。

**注記（p. 1561）。** 配列・リストのリセットはリスト全体が単位です。個々の要素はリセットできません。

設定全体をレシピの既定値に戻すには、空文字列を 1 件だけ指定します（p. 1561）。原典のフィールド断片を JSON オブジェクトに収めた設定例です。

```json
{
  "reset": [
    ""
  ]
}
```

### マージの更新

**p. 1561。** `merge` はリセット後の設定に値を挿入するための JSON オブジェクトです。AWS CLI と AWS SDK では JSON 文字列へシリアライズして指定します。既定設定にないキーが追加でき、型が違う値も古い値を置き換えられるため、設定オブジェクトの構造も変更できます。null、空文字列、リスト、オブジェクトをマージに使えます。

**注記（p. 1561）。** リストの途中に挿入したり末尾に追加したりする操作はありません。リスト一式を置き換えるか、各要素に固有のキーを付けたオブジェクトで表現できます。設定値の JSON では整数と浮動小数点数が区別されず、数値が浮動小数点数になる場合があります。型を揃えるには数値を文字列で指定し、コンポーネントで整数または浮動小数点数へパースします。

#### マージ更新で recipe 変数を使用する

**pp. 1561–1562。** Nucleus v2.6.0 以降で `interpolateComponentConfiguration` を `true` に設定すると、マージ更新でレシピ変数が使えます。`component_dependency_name:configuration:json_pointer` はこの機能の対象外です。例えば `{iot:thingName}` によってコアデバイスの AWS IoT のモノ名を [IPC 認可ポリシー][authorize] などの設定値に埋め込めます。[Nucleus の設定][interpolation]

**レシピリファレンス側の参照（pp. 1528–1529）。** レシピ変数は `{recipe_variable}` と書きます。設定値を読む `component_dependency_name:configuration:json_pointer` はライフサイクル定義専用で、そこで実行するスクリプトへ設定値を渡せます。名前を省略すると自コンポーネントを参照し、依存先を指定する場合は直接の依存先に限ります。JSON Pointer は YAML レシピでも使い、配列の読み取りでは数値インデックスを指定できます。値ノードは文字列（null は `null`）、オブジェクトはシリアライズした JSON 文字列となり、存在しないノードは置換されません。例は `{configuration:/Message}` と `{com.example.MyComponentDependency:configuration:/server/port}` です。[レシピ変数の詳細](recipe-lifecycle.md#レシピ変数)

### 例

以下は産業機器の情報を表示するダッシュボードの設定更新例です。既定設定を起点とし、例 2 は例 1 の結果に適用します（pp. 1562–1569 冒頭）。

#### 産業用ダッシュボードのレシピ

**既定設定の原典例（p. 1562）。**

```json
{
  "name": null,
  "mode": "REQUEST",
  "network": {
    "useHttps": true,
    "port": {
      "http": 80,
      "https": 443
    }
  },
  "tags": []
}
```

**JSON の原典例（pp. 1562–1563）。**

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.IndustrialDashboard",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "Displays information about industrial equipment.",
  "ComponentPublisher": "Amazon",
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "name": null,
      "mode": "REQUEST",
      "network": {
        "useHttps": true,
        "port": {
          "http": 80,
          "https": 443
        }
      },
      "tags": []
    }
  },
  "Manifests": [
    {
      "Platform": {
        "os": "linux"
      },
      "Lifecycle": {
        "Run": "python3 -u {artifacts:path}/industrial_dashboard.py"
      }
    },
    {
      "Platform": {
        "os": "windows"
      },
      "Lifecycle": {
        "Run": "py -3 -u {artifacts:path}/industrial_dashboard.py"
      }
    }
  ]
}
```

**YAML の原典例（pp. 1563–1564）。**

```yaml
---
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.IndustrialDashboard
ComponentVersion: '1.0.0'
ComponentDescription: Displays information about industrial equipment.
ComponentPublisher: Amazon
ComponentConfiguration:
  DefaultConfiguration:
    name: null
    mode: REQUEST
    network:
      useHttps: true
      port:
        http: 80
        https: 443
    tags: []
Manifests:
  - Platform:
      os: linux
    Lifecycle:
      Run: |
        python3 -u {artifacts:path}/industrial_dashboard.py
  - Platform:
      os: windows
    Lifecycle:
      Run: |
        py -3 -u {artifacts:path}/industrial_dashboard.py
```

#### 例 1 マージ更新

**pp. 1564–1566。** マージだけを指定して、2 基のボイラーのデータを HTTP ポート 8080 で表示するようにします。

**コンソール。** マージする設定です。

```json
{
  "name": "Factory 2A",
  "network": {
    "useHttps": false,
    "port": {
      "http": 8080
    }
  },
  "tags": [
    "/boiler/1/temperature",
    "/boiler/1/pressure",
    "/boiler/2/temperature",
    "/boiler/2/pressure"
  ]
}
```

**AWS CLI。** コアデバイスにデプロイする原典コマンドと `dashboard-deployment.json`。

```bash
aws greengrassv2 create-deployment --cli-input-json file://dashboard-deployment.json
```

```json
{
  "targetArn": "arn:aws:iot:us-west-2:123456789012:thing/MyGreengrassCore",
  "deploymentName": "Deployment for MyGreengrassCore",
  "components": {
    "com.example.IndustrialDashboard": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "merge": "{\"name\":\"Factory 2A\",\"network\":{\"useHttps\":false,\"port\":{\"http\":8080}},\"tags\":[\"/boiler/1/temperature\",\"/boiler/1/pressure\",\"/boiler/2/temperature\",\"/boiler/2/pressure\"]}"
      }
    }
  }
}
```

**Greengrass CLI。** コアデバイスにローカルデプロイする [Greengrass CLI][gg-cli] の原典コマンドと `dashboard-configuration.json`。

```bash
sudo greengrass-cli deployment create \
  --recipeDir recipes \
  --artifactDir artifacts \
  --merge "com.example.IndustrialDashboard=1.0.0" \
  --update-config dashboard-configuration.json
```

```json
{
  "com.example.IndustrialDashboard": {
    "MERGE": {
      "name": "Factory 2A",
      "network": {
        "useHttps": false,
        "port": {
          "http": 8080
        }
      },
      "tags": [
        "/boiler/1/temperature",
        "/boiler/1/pressure",
        "/boiler/2/temperature",
        "/boiler/2/pressure"
      ]
    }
  }
}
```

**更新後の設定（p. 1566）。**

```json
{
  "name": "Factory 2A",
  "mode": "REQUEST",
  "network": {
    "useHttps": false,
    "port": {
      "http": 8080,
      "https": 443
    }
  },
  "tags": [
    "/boiler/1/temperature",
    "/boiler/1/pressure",
    "/boiler/2/temperature",
    "/boiler/2/pressure"
  ]
}
```

#### 例 2 更新のリセットとマージ

**pp. 1566–1569 冒頭。** 例 1 の結果にリセットとマージを適用し、既定の HTTPS ポートで別のボイラーのデータを表示します。

**コンソール。** リセットするパスとマージする設定です。

```json
[
  "/network/useHttps",
  "/tags"
]
```

```json
{
  "tags": [
    "/boiler/3/temperature",
    "/boiler/3/pressure",
    "/boiler/4/temperature",
    "/boiler/4/pressure"
  ]
}
```

**AWS CLI。** コアデバイスにデプロイする原典コマンドと `dashboard-deployment2.json`。

```bash
aws greengrassv2 create-deployment --cli-input-json file://dashboard-deployment2.json
```

```json
{
  "targetArn": "arn:aws:iot:us-west-2:123456789012:thing/MyGreengrassCore",
  "deploymentName": "Deployment for MyGreengrassCore",
  "components": {
    "com.example.IndustrialDashboard": {
      "componentVersion": "1.0.0",
      "configurationUpdate": {
        "reset": [
          "/network/useHttps",
          "/tags"
        ],
        "merge": "{\"tags\":[\"/boiler/3/temperature\",\"/boiler/3/pressure\",\"/boiler/4/temperature\",\"/boiler/4/pressure\"]}"
      }
    }
  }
}
```

**Greengrass CLI。** コアデバイスにローカルデプロイする [Greengrass CLI][gg-cli] の原典コマンドと `dashboard-configuration2.json`。

```bash
sudo greengrass-cli deployment create \
  --recipeDir recipes \
  --artifactDir artifacts \
  --merge "com.example.IndustrialDashboard=1.0.0" \
  --update-config dashboard-configuration2.json
```

```json
{
  "com.example.IndustrialDashboard": {
    "RESET": [
      "/network/useHttps",
      "/tags"
    ],
    "MERGE": {
      "tags": [
        "/boiler/3/temperature",
        "/boiler/3/pressure",
        "/boiler/4/temperature",
        "/boiler/4/pressure"
      ]
    }
  }
}
```

**更新後の設定（pp. 1568–1569 冒頭）。**

```json
{
  "name": "Factory 2A",
  "mode": "REQUEST",
  "network": {
    "useHttps": true,
    "port": {
      "http": 8080,
      "https": 443
    }
  },
  "tags": [
    "/boiler/3/temperature",
    "/boiler/3/pressure",
    "/boiler/4/temperature",
    "/boiler/4/pressure"
  ]
}
```

## 原典との差分

| 種別 | 変更と原典の位置 |
| --- | --- |
| 表示調整 | PDF の改ページ、行折り返し、インデント、注記アイコンを Markdown 向けに調整しました。p. 1567 のコマンド中の `dashboard-deployment2.json` と、pp. 1555、1557–1558、1565、1568 の `merge` 内の折り返しは連結しました。手順 4–6 の例は手順本文の直後の小節にまとめ、各手順から参照できます。 |
| 本文の表現 | pp. 1506、1549–1569 冒頭と参照先 pp. 1528–1529 は独自の日本語で改編し、原文は各 PDF リンクで参照できます。p. 1529 の PDF では置換されないノードの種別が `node.` とだけ表示されるため、[AWS 英語版のレシピ変数][recipe-en] に従い「存在しないノード」と記載しました。 |
| 構文修正 | 設定例の補正版では、pp. 1554、1562、1562–1563 の `network.port` を閉じる波括弧の後と、p. 1569 の `tags` の最終要素の後にある末尾カンマを削除しました。p. 1561 の `"reset": [""]` は JSON オブジェクトとして検証できるよう波括弧で囲みました。設定キー、値、配列の順序は原典のままです。元の記号と構造は [構文修正箇所の原典抜粋](#構文修正箇所の原典抜粋) で確認できます。 |
| 項目名の不一致 | p. 1552 の説明の `version` と、同節の設定例が使用する `componentVersion` を両方明記しました。掲載した設定例は原典例と [API 仕様][spec] の `componentVersion` を使用します。 |
| 図・表・脚注 | 対象範囲に構成図、フロー図、状態遷移図、原典の表、脚注はありません。注記・警告・重要欄は対応する箇所に記載しています。 |

### 構文修正箇所の原典抜粋

以下は紙面照合用の抜粋です。入力用ではありません。キー、値、括弧、カンマは紙面の表記を保ち、行頭の余白を揃えました。入力と構文検証には、各節に掲載した補正版の JSON を使います。抜粋は AWS の設定例と同じ [MIT-0](https://spdx.org/licenses/MIT-0.html) です。

**`network.port` を閉じる波括弧の後のカンマ。** 同じ行構造が、手順 4 の既定設定（印刷 [p. 1554](../../../../greengrass-v2-developer-guide.pdf#page=1578)）、ダッシュボード例の既定設定（印刷 [p. 1562](../../../../greengrass-v2-developer-guide.pdf#page=1586)）、JSON レシピの `DefaultConfiguration`（印刷 [pp. 1562–1563](../../../../greengrass-v2-developer-guide.pdf#page=1587)）にあります。JSON レシピでは `"http": 80,` の直後で改ページされます。

```text
"network": {
   "useHttps": true,
   "port": {
      "http": 80,
      "https": 443
   },
},
"tags": []
```

**全体リセットのフィールド断片。** 「更新のリセット」の紙面では、フィールドを囲む波括弧はありません（印刷 [p. 1561](../../../../greengrass-v2-developer-guide.pdf#page=1585)）。

```text
"reset": [""]
```

**`tags` の最終要素の後のカンマ。** 「例 2」の更新後の設定では、最終要素の後にカンマがあり、その次の行で配列が閉じます（印刷 [p. 1569](../../../../greengrass-v2-developer-guide.pdf#page=1593)）。

```text
"tags": [
   "/boiler/3/temperature",
   "/boiler/3/pressure",
   "/boiler/4/temperature",
   "/boiler/4/pressure",
]
```

## A9E向け設計補足

### 適用順と選び方

判断根拠は [既定設定（p. 1506）](#レシピの既定設定)、[コンポーネント設定の更新（p. 1560）](#コンポーネント設定の更新)、[リセットとマージ（pp. 1560–1562）](#更新のリセット)、[例 1 と例 2（pp. 1564–1569）](#例-1-マージ更新) です。

```mermaid
flowchart TD
    Start{"対象コアに既存の設定があるか"}
    Start -->|ある| Current["既存の設定を起点にする"]
    Start -->|ない| Default["レシピの既定設定を起点にする"]
    Current --> Reset["reset：既定に戻すか削除"]
    Default --> Reset
    Reset --> Merge["merge：追加・上書き"]
    Merge --> Result["設定更新の結果"]
```

補足図「コンポーネント設定の適用順」。`reset` と `merge` は指定された操作だけを適用します。原典の文章（pp. 1506、1552、1560–1561）から作図。

| 目的 | 指定する値 | 適用結果と制約 |
| --- | --- | --- |
| 一部の値を変更し、他の値を保持する | `merge` に変更するキーと値 | オブジェクトの未指定の兄弟キーは保持されます。新規キーを追加でき、型が異なる値は置き換わります。 |
| 指定した値を既定に戻す | `reset` に設定ルートからの JSON Pointer を列挙 | 指定パスに既定値がなければ当該キーを削除します。既定値が明示的な `null` の場合は、既定値があるものとして扱います。 |
| 設定全体を既定に戻す | `"reset": [""]` | 現在の設定は既定設定に戻ります。後続の `merge` も指定した場合は、その結果からさらにマージが適用されます。 |
| 配列を変更する | 配列のキー全体を `reset` または `merge` | リセットは配列全体を既定に戻し、マージは配列全体を置き換えます。要素ごとに管理する場合は一意のキーを持つオブジェクトにします。 |

JSON Pointer の各トークン内で `/` は `~1`、`~` は `~0` と表します。例えば、ルートの `sensor/id~raw` キーは `/sensor~1id~0raw` です。空文字列は設定全体を指し、`/` は名前が空文字列のキーを指します。RFC 6901 とレシピ変数の読み取りでは配列インデックスを表現できます。Greengrass のリセットでは、例えば `/sampling/channels/0` は要素単位リセットの対象外です。[RFC 6901 §§3–5][pointer]

### 同じ設定で更新方法を比較する

A9E 上の架空のテレメトリーコンポーネントです。`intervalSeconds` は秒数を表す文字列で、コンポーネント側で整数にパースする想定です。各ケースは独立で、個別ケースの結果は次のケースに引き継ぎません。

**レシピの `ComponentConfiguration` 部分。**

```yaml
ComponentConfiguration:
  DefaultConfiguration:
    sampling:
      intervalSeconds: '60'
      channels: [temperature, pressure]
    reporting:
      level: info
      batch: '10'
```

**既存設定（比較の起点）。**

```json
{
  "sampling": {"intervalSeconds": "15", "channels": ["temperature", "vibration"]},
  "reporting": {"level": "debug", "batch": "25", "localLabel": "line-a"}
}
```

#### ネストのマージと配列の置換

`configurationUpdate` に指定する入力。

```json
{
  "merge": "{\"sampling\":{\"intervalSeconds\":\"30\",\"channels\":[\"pressure\"]}}"
}
```

結果。配列が丸ごと変わり、`reporting` は既存値を保持します。

```json
{
  "sampling": {"intervalSeconds": "30", "channels": ["pressure"]},
  "reporting": {"level": "debug", "batch": "25", "localLabel": "line-a"}
}
```

#### 指定パスをリセットして部分更新する

`configurationUpdate` に指定する入力。

```json
{
  "reset": ["/sampling/intervalSeconds", "/reporting/level", "/reporting/localLabel"],
  "merge": "{\"sampling\":{\"intervalSeconds\":\"30\"}}"
}
```

結果。サンプリング間隔を 15 秒から 30 秒に変更しつつ、詳細ログを既定の `info` に戻す A9E 運用例です。`sampling.intervalSeconds` はリセット段階で `"60"`、マージ段階で `"30"` になります。`reporting.level` は `debug` から `info` に戻ります。`sampling.channels` と `reporting.batch` は既存値を保持します。既定値のない `reporting.localLabel` は削除されます。

```json
{
  "sampling": {"intervalSeconds": "30", "channels": ["temperature", "vibration"]},
  "reporting": {"level": "info", "batch": "25"}
}
```

#### 全体をリセットする

`configurationUpdate` に指定する入力。

```json
{
  "reset": [""]
}
```

結果。配列を含めてすべての既定値に戻り、既定値のない `reporting.localLabel` は削除されます。

```json
{
  "sampling": {"intervalSeconds": "60", "channels": ["temperature", "pressure"]},
  "reporting": {"level": "info", "batch": "10"}
}
```

#### 既存設定がないときに同じ部分更新を適用する

[指定パスのリセットと部分更新](#指定パスをリセットして部分更新する) と同じ入力を使います。この場合はレシピの既定値から処理するため、たとえば `sampling.channels` と `reporting.batch` に保持されるのは既定値です。

```json
{
  "sampling": {"intervalSeconds": "30", "channels": ["temperature", "pressure"]},
  "reporting": {"level": "info", "batch": "10"}
}
```

### A9E 固有の確認事項

- 実装が `intervalSeconds` を数値へ変換するか、運用上許容する範囲、利用できるセンサーの名前、設定更新の IPC 検証・再読み込み・再起動の挙動は、対象コンポーネントの実装と採用バージョンで確認します。
- 稼働機の設定、適用中のモノ・モノグループへのデプロイ、利用する Nucleus の種類・バージョン、再起動後の保持や復旧時の動作は、運用構成ごとに確認が必要です。上の入力と結果は合成設定を使ったローカル計算です。
- 既存構成への適用前に確認する対象は、[レシピと依存関係](versions-and-platforms.md)、[Nucleus の選定](../fundamentals/runtime-selection.md)、[サービス起動と設定の永続化](../core-device/service-and-persistence.md) です。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[recipe]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html
[recipe-en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html#recipe-variables
[create]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[update]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-component-configurations.html
[static]: https://docs.aws.amazon.com/iot/latest/developerguide/thing-groups.html
[dynamic]: https://docs.aws.amazon.com/iot/latest/developerguide/dynamic-thing-groups.html
[revise]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/revise-deployments.html
[user]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/configure-greengrass-core-v2.html#configure-component-user
[spec]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ComponentDeploymentSpecification.html
[jobs]: https://docs.aws.amazon.com/iot/latest/developerguide/jobs-configurations.html
[tagging]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/tag-resources.html
[status]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/check-deployment-status.html
[ipc]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-component-configuration.html
[authorize]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interprocess-communication.html#ipc-authorization-policies
[interpolation]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-component-configuration
[pointer]: https://www.rfc-editor.org/rfc/rfc6901
[gg-cli]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/gg-cli.html
