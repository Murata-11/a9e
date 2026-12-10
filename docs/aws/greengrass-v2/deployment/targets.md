# Greengrass V2 の配布先とモノグループの重複

## 出典と収録範囲

AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』保存版（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）。本文の印刷番号に 24 を足すと、PDF ビューアーで先頭を 1 とした位置になります。

| 原典の章・節 | 印刷ページ | PDF 内位置と節の境界 |
| --- | --- | --- |
| コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする | 1538 | [1562](../../../../greengrass-v2-developer-guide.pdf#page=1562)。「デバイスにデプロイする」の導入、「コアデバイスのデプロイ」、「プラットフォーム依存の解決」。前の節は「コンポーネントの環境変数リファレンス」。 |
| 同章 › コンポーネント依存の解決 | 1539–1545 | [1563–1569](../../../../greengrass-v2-developer-guide.pdf#page=1563)。解決手順と 2 種の競合例、注記、ヒント、ログ、図（PDF 1565・1568）。 |
| 同章 › モノのグループからデバイスを削除する | 1546 | [1570](../../../../greengrass-v2-developer-guide.pdf#page=1570)。Nucleus 2.5.1 以降と 2.5.0。2.0.x–2.4.x は p. 1547 冒頭への続き。 |
| 同章 › サブデプロイを作成する | 1569–1572 | [1593–1596](../../../../greengrass-v2-developer-guide.pdf#page=1593)。同名見出し、Nucleus の要件、対象の絞り込み（手順 1–7）、手順 8 の親ターゲット指定。前の節は「コンポーネント設定の更新」。手順 8 のその他の項目、9–10 は作成・親の改訂に関する補足。節は p. 1573 の「展開の改訂」の直前まで。 |

収録範囲の図は p. 1541 と p. 1544 の 2 点で、原典に表はありません。以下の比較表はこのページで作成しました。指定範囲外の根拠は [関連節の補足](#関連節の補足) に示します。

[AWS Site Terms の LICENSE AND SITE ACCESS](https://aws.amazon.com/terms/) に基づき、AWS 文書の改編（文章・図）は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、原典のコード例（CLI・JSON・YAML）は [MIT-0](https://spdx.org/licenses/MIT-0.html) です。AWS の表示と出典を保持し、語順・折り返し・見出し・リストを Markdown 向けに整え、図を Mermaid 化しました。PDF の右端で欠けたログ末尾を公開版から補い、読み替えを [原典の記載と補足](#原典の記載と補足) に示しました。[公開版「デバイスにデプロイする」][manage] ｜ [公開版「サブデプロイを作成する」][sub]

## コアデバイスのデプロイ

印刷 [p. 1538](../../../../greengrass-v2-developer-guide.pdf#page=1562)。「AWS IoT Greengrass コンポーネントをデバイスにデプロイする」の導入と「コアデバイスのデプロイ」。

AWS IoT Greengrass では、単一のデバイスやデバイスのグループにコンポーネントをデプロイできます。デプロイで、デバイスへ送るコンポーネントと設定を定義します。ターゲットにはコアデバイスを表す AWS IoT のモノ、またはモノのグループを指定します。Greengrass は [AWS IoT Core ジョブ][jobs] を使ってデプロイし、デバイスへのジョブのロールアウト方法を設定できます。

各コアデバイスは、自分を対象とするデプロイのコンポーネントを実行します。同じターゲットへ新しいデプロイを作成すると、そのターゲットの前のデプロイを上書きします。作成時に、コアデバイスの既存ソフトウェアに適用するコンポーネントと設定を定義します。ターゲットのデプロイを改訂すると、前のリビジョンのコンポーネントを新しいリビジョンのコンポーネントで置き換えます。

**原典例（p. 1538）** モノグループ `TestGroup` に [ログマネージャー][log-manager] と [シークレットマネージャー][secret-manager] をデプロイします。続けて `TestGroup` にシークレットマネージャーだけを指定するデプロイを作成すると、そのグループのコアデバイスはログマネージャーを実行しなくなります。

### プラットフォーム依存の解決

印刷 [p. 1538](../../../../greengrass-v2-developer-guide.pdf#page=1562) 末尾。コアデバイスは、デプロイを受け取るとコンポーネントとの互換性を確認します。原典例では、Windows のターゲットへ [Firehose][firehose] をデプロイすると失敗します。[マニフェストとプラットフォーム照合](../components/versions-and-platforms.md#マニフェストとプラットフォーム照合)

## コンポーネント依存の解決

本文 [p. 1539](../../../../greengrass-v2-developer-guide.pdf#page=1563)。デプロイを進める前に、コアデバイスはモノグループにわたるコンポーネントとその依存先のバージョン要件の互換性を確認します。原典の手順では、まずレシピに依存関係を持たないターゲットコンポーネントを特定し、次に幅優先探索（BFS）で依存ツリーを組み立てます。各ターゲットノードで依存先を調べてから次のノードに進みます。ノードのキーはターゲットコンポーネント、値はバージョン要件です。

制約の出所は次の 3 つです。

1. 既存のモノグループですでに設定されている要件。
2. 作成・更新するデプロイで指定するコンポーネントバージョン。
3. レシピの依存関係セクションが要求するコンポーネントのバージョン制約。

### コンポーネントの依存関係を解決する

本文 pp. 1539–1540。Greengrass nucleus は、まずデバイス上で稼働していて要件を満たす候補を探します。稼働中の版が条件に合えば、レシピフォルダの保存済みレシピパスを取得し、ローカルストアで最新のローカル版を探します。

| デプロイ経路 | 候補の扱い |
| --- | --- |
| AWS クラウドでオンライン | [`ResolveComponentCandidates` API][resolve-api] を呼び、利用可能な新しい版から依存関係と要件の適合を調べる。応答の最新適合版を選ぶ。クラウドに適合版がなければ失敗する。 |
| AWS クラウドでオフライン | 最初に探したローカル候補にフォールバックする。適合するローカル候補がなければ失敗する。 |
| ローカルデプロイ | AWS クラウドとの交渉を行わず、手元にある適合候補のみを採用する。該当版がなければ失敗する。 |

**注記（p. 1540）** 解決したレシピはすべて後で参照できるようローカルに保存されます。全コンポーネントの解決が成功した場合、nucleus ログに次の行が出ます。[Nucleus の Dependency resolution][nucleus-resolution]

```text
resolve-all-group-dependencies-finish. Finish resolving all groups dependencies.
```

**原典例（p. 1540）** `ComponentA` は `ComponentC` の `1.0.0–1.9.0`、`ComponentB` は同じ `ComponentC` の `1.4.0–1.9.5` を要求します。原典で選ばれる最新適合版は `1.9.0` です。

### 一般的なコンポーネントの依存関係解決の失敗

本文 pp. 1540–1545。原典は失敗を招く主な条件として、ターゲット側の要求版の競合と、コンポーネント依存関係の要求版の競合を挙げています。

#### シナリオ 1：ターゲットバージョン要件の競合

本文 pp. 1540–1542。あるモノグループに属するモノを、異なるコンポーネント版が必須の新しいモノグループにも追加すると、デプロイは失敗します。モノグループに属するモノの個別デプロイで版を更新した場合も失敗することがあります。

```mermaid
---
config:
  flowchart:
    subGraphTitleMargin:
      top: 5
      bottom: 20
---
flowchart TD
    subgraph GroupA["ThingGroupA"]
        A(["ComponentA: 2.5.0<br/>ComponentB: 1.3.0"])
    end
    subgraph GroupB["ThingGroupB"]
        B(["ComponentA: 2.5.0<br/>ComponentB: 1.3.0"])
    end
    subgraph Result["Component version requirement"]
        direction TB
        Shared["ComponentA: 2.5.0<br/>ComponentB: 1.3.0"]
        Conflict(["ComponentC: 1.0.0<br/>ComponentC: 2.0.0"])
        Shared ~~~ Conflict
    end
    GroupA --- Result
    GroupB --- Result
    classDef conflict stroke:#b42318,stroke-width:2px
    class Conflict conflict
```
*原典図（番号なし、保存 PDF に図題の印刷なし）。「Component dependencies that result in a failed deployment」（AWS 公開版の画像代替テキスト）、印刷 [p. 1541](../../../../greengrass-v2-developer-guide.pdf#page=1565)。*

図では `ThingGroupA` と `ThingGroupB` を共通の要件欄につなぎ、`ComponentC` の `1.0.0` と `2.0.0` を強調しています。直後の失敗ログでは `thing/ABC` が `=2.0.0`、`thinggroup/ThingGroupA` が `=1.0.0` を要求します。nucleus が両方を満たす一つの版を発見できない例です。[失敗ログの読み方](#失敗ログの読み方)

原典の解決方法（p. 1542）は次の順です。

1. 各モノグループで使い続ける場合は、各グループで同じ版を選ぶ。
2. デプロイ要件を満たす版を選ぶ。
3. 両モノグループの要件を同時に満たせない場合は、一方のグループの要件を満たす版を選び、そのグループだけで使用する。

#### シナリオ 2：コンポーネント依存関係のバージョン要件の競合

本文 pp. 1542–1545。複数のコンポーネントが同じ依存先の異なる版や範囲を要求すると、全要件を満たす利用可能な版が存在しないことがあります。その場合、デプロイは失敗します。

**原典例（pp. 1542–1543）** `ComponentA` `2.5.0`、`ComponentB` `1.3.0`、`ComponentC` `1.0.0` をデプロイします。`ComponentA` は `ComponentB` の `>=1.0.0` を要求します。

```yaml
---
...
ComponentName: ComponentA
ComponentVersion: "2.5.0"
ComponentDependencies:
    ComponentB:
        VersionRequirement: ">=1.0.0"
        DependencyType: "HARD"
...
```

`ComponentC` は `ComponentA` の `<2.0.0` を要求します。

```yaml
---
...
ComponentName: ComponentC
ComponentVersion: "1.0.0"
ComponentDependencies:
    ComponentA:
        VersionRequirement: "<2.0.0"
        DependencyType: "HARD"
...
```

このデプロイで指定した `ComponentA` の `2.5.0` は `ComponentC` が要求する `<2.0.0` に含まれず、依存関係の解決は失敗します。`ComponentB` の `1.3.0` は `>=1.0.0` を満たします。

```mermaid
---
config:
  flowchart:
    subGraphTitleMargin:
      top: 5
      bottom: 20
---
flowchart TD
    subgraph Deployment["Components required in deployment"]
        D(["ComponentA: 2.5.0<br/>ComponentB: 1.3.0<br/>ComponentC: 1.0.0"])
    end
    subgraph Dependencies["Component dependency requirement"]
        R(["ComponentA → ComponentB &gt;=1.0.0<br/>ComponentC → ComponentA &lt;2.0.0"])
    end
    subgraph Result["Component version requirement"]
        direction TB
        Conflict(["ComponentA: 2.5.0<br/>ComponentA: &lt;2.0.0"])
        Other["ComponentB: 1.3.0<br/>ComponentB: &gt;=1.0.0<br/>ComponentC: 1.0.0"]
        Conflict ~~~ Other
    end
    Deployment --- Result
    Dependencies --- Result
    classDef conflict stroke:#b42318,stroke-width:2px
    class Conflict conflict
```
*原典図（番号なし、保存 PDF に図題の印刷なし）。「Component dependencies that result in a failed deployment」（AWS 公開版の画像代替テキスト）、印刷 [p. 1544](../../../../greengrass-v2-developer-guide.pdf#page=1568)。*

失敗ログでは、`thinggroup/ThingGroupA` の `=2.5.0` と `ComponentC` の `<2.0.0` が `ComponentA` にかかっています。印刷 p. 1545 のログ直後の説明は、ThingGroupA が ComponentA のちょうど 2.5.0 を求める要件と、「2.0.0 より前の ComponentC バージョンと連携するという要件」を挙げています。[原典の記載と補足](#原典の記載と補足) でレシピとログを照合します。[失敗ログの読み方](#失敗ログの読み方)

原典の解決方法（p. 1545）は次の順です。

1. 各モノグループで使い続ける場合は、各グループで同じ版を選ぶ。
2. デプロイ要件を満たす版を選ぶ。
3. 両モノグループの要件を同時に満たせない場合は、一方のグループの要件を満たす版を選び、そのグループだけで使用する。

**ヒント（p. 1545）** AWS 提供コンポーネントにこのエラーが出る場合、原典は競合するコンポーネントを最新版に更新することで解決できるとしています。

### 失敗ログの読み方

各例は `ComponentManager` の版交渉エラー、`DeploymentService` の処理エラー、`ExecutionException` と原因の順に記録されます。`NoAvailableComponentVersionException` に含まれる対象コンポーネントと要求元ごとの制約から、競合なのか、条件を満たす版が利用できないのかを切り分けます。ログ内の `deploymentId` はデプロイの識別子です。

原典ログはページ境界を結合し、クラス名の途中で入った折り返しを直しています。両例とも PDF の右端で切れた 4 つのスタックフレームの末尾は [AWS 英語公開版][deploy-conflicts] で照合して補いました。

#### シナリオ 1 の失敗ログ（pp. 1541–1542）

```text
2025-04-11T06:16:03.315Z [ERROR] (pool-3-thread-27)
com.aws.greengrass.componentmanager.ComponentManager: Failed to negotiate version
with cloud and no local version to fall back to. {componentName=ComponentC,
versionRequirement={thing/ABC==2.0.0, thinggroup/ThingGroupA==1.0.0}}
2025-04-11T06:16:03.316Z [ERROR] (pool-3-thread-26)
com.aws.greengrass.deployment.DeploymentService: Error occurred while
processing deployment. {deploymentId=fbac24de-4ef9-44b0-a685-fdc63b0f02b8,
serviceName=DeploymentService, currentState=RUNNING}
java.util.concurrent.ExecutionException:
com.aws.greengrass.componentmanager.exceptions.NoAvailableComponentVersionException:
No local or cloud component version satisfies the requirements Check whether the
version constraints conflict and that the component exists in your AWS account with
a version that matches the version constraints. If the version constraints conflict,
revise deployments to resolve the conflict. Component ComponentC version constraints:
thing/ABC requires =2.0.0, thinggroup/ThingGroupA requires =1.0.0.
    at java.base/java.util.concurrent.FutureTask.report(FutureTask.java:122)
    at java.base/java.util.concurrent.FutureTask.get(FutureTask.java:191)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.call(DefaultDeploymentTask.java:127)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.call(DefaultDeploymentTask.java:50)
    at java.base/java.util.concurrent.FutureTask.run(FutureTask.java:264)
    at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1128)
    at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:628)
    at java.base/java.lang.Thread.run(Thread.java:829)
Caused by:
com.aws.greengrass.componentmanager.exceptions.NoAvailableComponentVersionException:
No local or cloud component version satisfies the requirements Check whether the
version constraints conflict and that the component exists in your AWS account with
a version that matches the version constraints. If the version constraints conflict,
revise deployments to resolve the conflict. Component ComponentC version constraints:
thing/ABC requires =2.0.0, thinggroup/ThingGroupA requires =1.0.0.
    at com.aws.greengrass.componentmanager.ComponentManager.negotiateVersionWithCloud(ComponentManager.java:232)
    at com.aws.greengrass.componentmanager.ComponentManager.resolveComponentVersion(ComponentManager.java:167)
    at com.aws.greengrass.componentmanager.DependencyResolver.lambda$resolveDependencies$0(DependencyResolver.java:134)
    at com.aws.greengrass.componentmanager.DependencyResolver.resolveComponentDependencies(DependencyResolver.java:231)
    at com.aws.greengrass.componentmanager.DependencyResolver.resolveDependencies(DependencyResolver.java:131)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.lambda$call$2(DefaultDeploymentTask.java:125)
    ... 4 more
```

#### シナリオ 2 の失敗ログ（pp. 1544–1545）

```text
2025-04-11T06:07:18.291Z [ERROR] (pool-3-thread-25)
com.aws.greengrass.componentmanager.ComponentManager: Failed to negotiate version
with cloud and no local version to fall back to. {componentName=ComponentA,
versionRequirement={ComponentC=<2.0.0, thinggroup/ThingGroupA==2.5.0}}
2025-04-11T06:07:18.292Z [ERROR] (pool-3-thread-24)
com.aws.greengrass.deployment.DeploymentService: Error occurred while
processing deployment. {deploymentId=2ffac4df-1ac9-405c-8c11-28494a1b4382,
serviceName=DeploymentService, currentState=RUNNING}
java.util.concurrent.ExecutionException:
com.aws.greengrass.componentmanager.exceptions.NoAvailableComponentVersionException:
No local or cloud component version satisfies the requirements Check whether the
version constraints conflict and that the component exists in your AWS account with
a version that matches the version constraints. If the version constraints conflict,
revise deployments to resolve the conflict. Component ComponentA version constraints:
ComponentC requires <2.0.0, thinggroup/ThingGroupA requires =2.5.0.
    at java.base/java.util.concurrent.FutureTask.report(FutureTask.java:122)
    at java.base/java.util.concurrent.FutureTask.get(FutureTask.java:191)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.call(DefaultDeploymentTask.java:127)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.call(DefaultDeploymentTask.java:50)
    at java.base/java.util.concurrent.FutureTask.run(FutureTask.java:264)
    at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(ThreadPoolExecutor.java:1128)
    at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(ThreadPoolExecutor.java:628)
    at java.base/java.lang.Thread.run(Thread.java:829)
Caused by:
com.aws.greengrass.componentmanager.exceptions.NoAvailableComponentVersionException:
No local or cloud component version satisfies the requirements Check whether the
version constraints conflict and that the component exists in your AWS account with
a version that matches the version constraints. If the version constraints conflict,
revise deployments to resolve the conflict. Component ComponentA version constraints:
ComponentC requires <2.0.0, thinggroup/ThingGroupA requires =2.5.0.
    at com.aws.greengrass.componentmanager.ComponentManager.negotiateVersionWithCloud(ComponentManager.java:232)
    at com.aws.greengrass.componentmanager.ComponentManager.resolveComponentVersion(ComponentManager.java:167)
    at com.aws.greengrass.componentmanager.DependencyResolver.lambda$resolveDependencies$0(DependencyResolver.java:134)
    at com.aws.greengrass.componentmanager.DependencyResolver.resolveComponentDependencies(DependencyResolver.java:231)
    at com.aws.greengrass.componentmanager.DependencyResolver.resolveDependencies(DependencyResolver.java:131)
    at com.aws.greengrass.deployment.DefaultDeploymentTask.lambda$call$2(DefaultDeploymentTask.java:125)
    ... 4 more
```

## モノのグループからデバイスを削除する

印刷 [p. 1546](../../../../greengrass-v2-developer-guide.pdf#page=1570)。モノグループからコアデバイスを外したときのコンポーネントの動作は、そのデバイスで動く Greengrass nucleus のバージョンで異なります。権限の詳細は [デバイス認証と認可][auth] と [コアデバイスの AWS IoT ポリシー](../security/device-identity.md) を参照してください。

| 原典の Nucleus バージョン | コアデバイスの AWS IoT ポリシー | グループから削除した後の動作 |
| --- | --- | --- |
| `2.5.1 and later` | `greengrass:ListThingGroupsForCoreDevice` を許可 | 次にそのデバイスにデプロイするとき、外れたグループのコンポーネントを削除する。次のデプロイに含まれるコンポーネントは残る。 |
| `2.5.1 and later` | 同アクションの許可なし | 外れたグループのコンポーネントは自動削除されない。削除には Greengrass CLI の [`deployment create`][cli-local] で `--remove` にコンポーネント、`--groupId` にグループを指定する。 |
| `2.5.0` | 同アクションを許可 | 次にそのデバイスにデプロイするとき、外れたグループのコンポーネントを削除する。次のデプロイに含まれるコンポーネントは残る。 |
| `2.5.0` | 同アクションの許可なし | コアデバイスはデプロイの適用に失敗する。 |

## サブデプロイを作成する

印刷 [pp. 1569–1572](../../../../greengrass-v2-developer-guide.pdf#page=1593) の導入と対象選択。

**注記（p. 1569）** サブデプロイには Greengrass nucleus 2.9.0 以降が必要です。それより古い nucleus コンポーネントバージョンでは、サブデプロイへ設定をデプロイできません。

サブデプロイは、親デプロイ内のデバイスのうち小さい部分集合を対象とするデプロイです。その部分集合へ設定を配布できます。親デプロイ内で 1 台以上が失敗した場合は、失敗したデバイスを選んでサブデプロイを作成し、成功するまで設定を試すことができます。成功した設定は親デプロイにも再配布できます。以下は「サブデプロイを作成し、そのステータスを確認する」手順のうち対象選択に関係する箇所です。通常のデプロイ作成は [AWS のデプロイ作成ガイド][create] を参照してください。

### サブデプロイを作成するには (AWS CLI)

1. 親として調べるモノグループの ARN を指定し、`--history-filter` を `LATEST_ONLY` にして最新のデプロイを取得します（印刷 pp. 1569–1570）。

   ```bash
   aws greengrassv2 list-deployments --target-arn arn:aws:iot:region:account-id:thinggroup/thingGroupName --history-filter LATEST_ONLY
   ```

2. `list-deployments` のレスポンスから `deploymentId` をコピーします（印刷 p. 1570）。
3. `deploymentId` を照会したいデプロイの ID に置き換えて、デプロイのステータスを取得します（印刷 p. 1570）。

   ```bash
   aws greengrassv2 get-deployment --deployment-id deploymentId
   ```

4. `get-deployment` のレスポンスから次の手順に使う `iotJobId` をコピーします（印刷 p. 1570）。
5. 指定したジョブの実行一覧を取得します。`jobID` を前の手順の `iotJobId`、`status` を絞り込むステータスに置き換えます（印刷 p. 1570）。指定できるステータスは、原典順に以下のとおりです。

   - `QUEUED`
   - `IN_PROGRESS`
   - `SUCCEEDED`
   - `FAILED`
   - `TIMED_OUT`
   - `REJECTED`
   - `REMOVED`
   - `CANCELED`

   ```bash
   aws iot list-job-executions-for-job --job-id jobID --status status
   ```

6. サブデプロイ用に新しい AWS IoT モノグループを作成するか、既存のグループを使い、そのグループに AWS IoT のモノを追加します。モノグループはコアデバイスのフリートの管理に使います。ソフトウェアコンポーネントをデプロイするときは、個別デバイスまたはデバイスのグループを対象にできます。有効な Greengrass デプロイがあるモノグループにもデバイスを追加でき、追加したデバイスにグループのソフトウェアコンポーネントをデプロイできるようになります（印刷 pp. 1570–1571）。

   原典の新規グループ作成例は次の順です。

   **a.** AWS IoT モノグループを作成します。`MyGreengrassCoreGroup` を新しいグループ名に置き換えます。グループ名にはコロン (`:`) を使えません。

   **注記（p. 1571）** 一つの `parentTargetArn` でサブデプロイに使用したモノグループは、別の親フリートで再利用できません。すでに別のフリートのサブデプロイに使用したグループを指定すると、API はエラーを返します。

   ```bash
   aws iot create-thing-group --thing-group-name MyGreengrassCoreGroup
   ```

   成功時のレスポンス例です。

   ```json
   {
     "thingGroupName": "MyGreengrassCoreGroup",
     "thingGroupArn": "arn:aws:iot:us-west-2:123456789012:thinggroup/MyGreengrassCoreGroup",
     "thingGroupId": "4df721e1-ff9f-4f97-92dd-02db4e3f03aa"
   }
   ```

   **b.** プロビジョニング済みの Greengrass コアをモノグループに追加します。`MyGreengrassCore` をそのコアの名前、`MyGreengrassCoreGroup` をモノグループ名に置き換えます。

   ```bash
   aws iot add-thing-to-thing-group --thing-name MyGreengrassCore --thing-group-name MyGreengrassCoreGroup
   ```

   要求が成功した場合、このコマンドの出力はありません。

7. `deployment.json` を作成し、次の JSON をコピーします。`targetArn` の値をサブデプロイ対象のモノグループの ARN に置き換えます。指定できるターゲットはモノグループだけです。ARN の形式は `arn:aws:iot:region:account-id:thinggroup/thingGroupName` です（印刷 pp. 1571–1572）。

   ```json
   {
     "targetArn": "targetArn"
   }
   ```

8. 親デプロイの詳細を取得するため、手順 3 と同じ `get-deployment` コマンドを使用します。原典では `deploymentId` を「Step 1 の ID」に置き換え、レスポンスから `deployment.json` にコピーできるキーと値を列挙しています。対象指定に関係するフィールドは `parentTargetArn`（親デプロイのターゲット）です（印刷 p. 1572）。[GetDeployment][get-api] ｜ [原典の記載と補足](#原典の記載と補足)

## 関連節の補足

### 継続デプロイと複数ターゲットの設定

- **グループ離脱節の続き（印刷 [p. 1547 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=1571)）** Nucleus `2.0.x - 2.4.x` ではグループを外れても、そのグループのコンポーネントは自動削除されません。削除する場合は Greengrass CLI の [`deployment create`][cli-local] で、`--remove` にコンポーネント、`--groupId` にモノグループを指定します。その次の「デプロイ」から別節です。[Greengrass CLI の構文][cli-local] では、クラウド配布で導入したコンポーネントを削除する場合、Nucleus 2.4.0 以降は `--groupId <group-name>`、2.4.0 より前は `--groupId thinggroup/<group-name>` と指定します。
- **デプロイ（印刷 [p. 1547](../../../../greengrass-v2-developer-guide.pdf#page=1571)）** デプロイは継続的です。オンラインの対象にはロールアウトされ、オフラインの対象は次回接続時に受け取ります。コアをターゲットのモノグループへ追加すると、そのグループの最新デプロイが送られます。各モノまたはモノグループが持てるデプロイは同時に 1 件で、新しいリビジョンを作成すると前のリビジョンは配布されなくなります。既定では適用前に各コンポーネントへ通知し、コンポーネントは低バッテリーや中断できない処理などを理由に延期できます。作成時に通知を省く設定も選べます。
- **デプロイオプション（印刷 [pp. 1547–1548](../../../../greengrass-v2-developer-guide.pdf#page=1571)）** 各デプロイの指定版が両立する場合、コアは、複数ターゲットから受け取った設定更新を各デプロイの**作成時刻**に基づく順で適用します。設定更新は、端末上の既存設定（コンポーネント未導入の場合は既定設定）を変更する操作で、既定値に戻す項目やマージする値を指定できます。版の解決は全制約を照合する処理です。[AWS のコンポーネント設定更新][config]
- **重要（印刷 [p. 1548](../../../../greengrass-v2-developer-guide.pdf#page=1572)）** グループへの新規追加やデプロイの更新により、依存先のサポート対象の最新版が選ばれ、AWS 提供のパブリックコンポーネントが新しいパッチ版になることがあります。Nucleus の更新などでは予期しない再起動があり得ます。原典は、意図しない更新を防ぐため、使用したい版をデプロイに直接含める方法を案内しています。

### 通常デプロイの対象指定

「デプロイの作成」（印刷 [pp. 1549–1550](../../../../greengrass-v2-developer-guide.pdf#page=1573)）。`deployment.json` の `targetArn` に、単台の場合は `arn:aws:iot:region:account-id:thing/thingName`、複数台の場合は対象を含む `arn:aws:iot:region:account-id:thinggroup/thingGroupName` を指定します。グループの管理方法は AWS IoT の [静的モノグループ][static-group]、[動的モノグループ][dynamic-group] を参照してください。

**警告（p. 1550）** `CreateDeployment` に渡す新しいデプロイから、以前含まれていたコンポーネントを外すと、コアデバイスからアンインストールされることがあります。避けるには、まず `ListDeployments` でターゲットの既存デプロイを確認し、`GetDeployment` で取得したデプロイを出発点にします。[公開版「デプロイの作成」][create]

### サブデプロイの作成後

印刷 [pp. 1572–1573](../../../../greengrass-v2-developer-guide.pdf#page=1596) の手順 8–10。手順 8 は親のメタデータ、コンポーネント、ジョブ構成を取得します。手順 9 の作成レスポンスの `deploymentId` は [ステータスの確認][status] に使えます。手順 10 は、成功したサブデプロイの設定を親に適用する場合の手順です。原典の注記では、親フリートに新しいリビジョンを作成すると、その親のすべてのデプロイリビジョンとサブデプロイが置き換わります。[AWS の展開の改訂][revise]

### 原典の記載と補足

| 原典の箇所 | 照合結果と読み方 |
| --- | --- |
| p. 1540、シナリオ 1 | 原典の「別のモノのバージョン」は、例とログで示された同一コンポーネントの異なる要求版として読みます。p. 1541 の図は `ThingGroupA` と `ThingGroupB`、直後のログはモノ `ABC` と `ThingGroupA` の組み合わせで、それぞれの対象名を保持しました。 |
| pp. 1542–1545、シナリオ 2 | p. 1545 のログ後は「2.0.0 より前の ComponentC バージョンと連携する」とあります。p. 1543 のレシピと pp. 1544–1545 のログでは、制約 `<2.0.0` がかかるのは依存**先の ComponentA** で、要求**元は ComponentC** です。判定にはレシピとログを使います。 |
| pp. 1541–1542、1544–1545、失敗ログ | ページをまたぐ行と PDF の折り返しを結合し、各ログの右端で切れた 4 スタックフレームの末尾を [英語公開版][deploy-conflicts] から補いました。 |
| p. 1572、サブデプロイ手順 8 | 原典の参照先は「Step 1 の ID」です。手順 1 は一覧の取得で、そのレスポンスの `deploymentId` を手順 2 でコピーします。また、原典は `parentTargetArn` をコピー候補の一つに挙げています。親の ARN は手順 1 で照会した親モノグループの ARN を使用し、JSON の `targetArn` には手順 7 で選んだ子モノグループの ARN を使います。[CreateDeployment のリクエスト定義][create-api] |
| p. 1573、サブデプロイ手順 10 | 原典はサブデプロイの JSON をコピーして `targetArn` を親の ARN に変更するよう案内します。親への通常デプロイでは、子を作成したときの `parentTargetArn` を引き継がず、親グループの ARN を `targetArn` にする形で入力を区別します。[CreateDeployment のリクエスト定義][create-api] |

## 配布先の比較

| 選択肢 | 対象の指定 | グループへの追加 | グループからの削除 |
| --- | --- | --- | --- |
| 単一のモノ | `targetArn` にそのコアを表すモノの ARN。 | モノ向けの配布は直接指定で決まる。加入先に有効なグループ配布があれば、その最新リビジョンも対象になる。 | モノ向けターゲットの指定は残る。外れたグループのコンポーネントの処理は Nucleus とポリシーの条件に従う。 |
| モノグループ | `targetArn` に対象コアを含むモノグループの ARN。 | 有効な配布があるグループに追加すると、そのグループの最新配布が送られる。適用可否は版・依存関係等の制約にも従う。 | グループから外れた時点と、次のデプロイで端末上のコンポーネントを処理する時点を分ける。 |
| サブデプロイ | `parentTargetArn` で親グループ、`targetArn` で対象となる子グループ。親デプロイから選んだデバイスの部分集合。Nucleus 2.9.0 以降。 | 親の対象範囲と子グループへの所属、有効な子配布を確認する。同じ子グループを別の親フリートに転用するとエラーになる。 | 子グループ所属、親の対象範囲、親のリビジョン更新を別に確認する。端末上の削除はグループ離脱節の Nucleus 版、権限、次回配布の条件で判断する。 |

## A9E向け設計補足

### 先行配布と通常配布に同じ端末が入る場合

合成例では、独立したモノグループ `A9E-Pilot`（先行）と `A9E-Standard`（通常）に有効な通常デプロイがあり、端末は接続でき、両グループが同じ `com.example.Telemetry` の `1.4.0` を指定します。他のデプロイとレシピの依存条件も適合し、両設定が検証を通ると仮定します。先行配布は 09:00 に作成して `samplePeriodSeconds` を `10` に、通常配布は 10:00 に作成して同じキーを `60` にマージする例です。

| 合成端末 | 所属と受け取る配布 | 版の判断 | 設定更新の判断 |
| --- | --- | --- | --- |
| `a9e-pilot-01` | 先行のみ。先行の最新配布を受け取る。 | `1.4.0` | `10` 秒。 |
| `a9e-standard-01` | 通常のみ。通常の最新配布を受け取る。 | `1.4.0` | `60` 秒。 |
| `a9e-overlap-01` | 両方。先行と通常の配布を受け取る。 | `=1.4.0` と `=1.4.0` の共通の版は `1.4.0`。 | 09:00、10:00 の順で同じキーをマージした結果は `60` 秒。 |
| `a9e-overlap-01`（競合ケース） | 両方。先行だけを `2.0.0` に改訂する。 | `=2.0.0` と `=1.4.0` を同時に満たす版がなく、競合するデプロイは失敗。 | 作成時刻順による設定の判定には進めない。失敗後の端末状態は失敗処理ポリシーと適用状況を確認する。 |

両方に属する端末にモノ向けの直接配布も追加する場合、直接指定した版も照合に含めます。例えば `1.4.0` で両グループが一致していても、モノ向けに同じコンポーネントを `2.0.0` で指定すると版は両立しません。一方、同じ版を指定し、同じキーを更新する場合は作成時刻で設定更新の順序を判定します。グループ名や受信順に基づく固定の優先順位は、この原典の判定に含まれていません。同一作成時刻の扱いはこの資料から確定できません。

**所属変更の確認順**

1. **追加前**に、モノ宛てと現所属・追加先の各最新配布で同名コンポーネントの指定版、レシピの依存制約、適合候補の有無を比較します。版が両立した場合は設定の更新対象キーと配布の作成時刻も比較します。
2. **追加後**は、追加先に有効な配布があり、端末が接続して受け取れるかを確認します。先行所属のまま通常に追加すれば両方が対象です。通常を親として、その中の一部だけで設定を試す構成を選ぶ場合は、サブデプロイ用グループを使い、親と子の ARN、親の対象、子の所属、Nucleus の版を確認します。
3. **削除後**は、残るグループへの配布が次に端末に届くか、Nucleus の版と `greengrass:ListThingGroupsForCoreDevice` の許可を確認します。例えば Nucleus `2.9.0` で許可があり、先行から外した端末への次回配布が通常デプロイで `com.example.Telemetry` を含むなら、そのコンポーネントは残ります。先行だけにあったコンポーネントが次の配布に含まれなければ、同じ条件で削除対象です。離脱だけで設定が既定値へ戻ることは、この節からは確定できません。

根拠は「コアデバイスのデプロイ」p. 1538、「コンポーネント依存の解決」pp. 1539–1545、「モノのグループからデバイスを削除する」pp. 1546–1547、「デプロイ」「デプロイオプション」pp. 1547–1548、「サブデプロイを作成する」pp. 1569–1572 です。実際の A9E のモノ名・所属、配布のリビジョンと作成時刻、Nucleus の種類・版、実効ポリシー、利用可能なコンポーネント版・依存関係、設定の検証結果、接続と次回配布の時期は個別に確認する項目です。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [Nucleus と Nucleus Lite の選定](../fundamentals/runtime-selection.md) ｜ [原典索引](../guide-index.md)

[manage]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html
[sub]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-subdeployments.html
[create]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[deploy-conflicts]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html#component-dependency-resolution
[resolve-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ResolveComponentCandidates.html
[nucleus-resolution]: https://github.com/aws-greengrass/aws-greengrass-nucleus/wiki/Deployment#dependency-resolution
[auth]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-auth.html
[cli-local]: https://docs.aws.amazon.com/greengrass/v2/developerguide/gg-cli-deployment.html
[create-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_CreateDeployment.html
[get-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_GetDeployment.html
[jobs]: https://docs.aws.amazon.com/iot/latest/developerguide/iot-jobs.html
[log-manager]: https://docs.aws.amazon.com/greengrass/v2/developerguide/log-manager-component.html
[secret-manager]: https://docs.aws.amazon.com/greengrass/v2/developerguide/secret-manager-component.html
[firehose]: https://docs.aws.amazon.com/greengrass/v2/developerguide/kinesis-firehose-component.html
[config]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-component-configurations.html
[static-group]: https://docs.aws.amazon.com/iot/latest/developerguide/thing-groups.html
[dynamic-group]: https://docs.aws.amazon.com/iot/latest/developerguide/dynamic-thing-groups.html
[status]: https://docs.aws.amazon.com/greengrass/v2/developerguide/check-deployment-status.html
[revise]: https://docs.aws.amazon.com/greengrass/v2/developerguide/revise-deployments.html
