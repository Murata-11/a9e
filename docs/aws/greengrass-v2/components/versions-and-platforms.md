# コンポーネントのバージョン・依存関係・対象プラットフォーム

## 出典と収録範囲

AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』保存版（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）に基づきます。以下のページ番号は本文の印刷番号です。PDF の物理ページは印刷番号に 24 を加えた位置です。

| 原典の章・節 | 印刷ページと節の境界 |
| --- | --- |
| コンポーネント › AWS IoT Greengrass コンポーネントレシピリファレンス | [pp. 1503–1504](../../../../greengrass-v2-developer-guide.pdf#page=1527) の導入と重要事項。レシピ全体の開始見出しから「レシピの検証」の直前まで。 |
| レシピリファレンス › レシピの形式 | [pp. 1505–1506](../../../../greengrass-v2-developer-guide.pdf#page=1529) の `ComponentVersion` から `ComponentDescription` の直前まで。[p. 1507](../../../../greengrass-v2-developer-guide.pdf#page=1531) の `ComponentDependencies` から `ComponentType` の直前まで。[pp. 1508–1511](../../../../greengrass-v2-developer-guide.pdf#page=1532) の `Manifests` から `Platform` の独自属性とマニフェスト内 `Lifecycle` の導入まで。[pp. 1522–1523](../../../../greengrass-v2-developer-guide.pdf#page=1546) の `Selections` と `all`（`Artifacts` の直前まで）。 |
| レシピリファレンス › レシピの例 | [pp. 1531–1536](../../../../greengrass-v2-developer-guide.pdf#page=1555) の 3 つの JSON／YAML 例。p. 1536 の「コンポーネントの環境変数リファレンス」から別節。 |
| コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする | 「プラットフォーム依存の解決」は [p. 1538](../../../../greengrass-v2-developer-guide.pdf#page=1562) の同名見出しからページ末尾まで。「コンポーネント依存の解決」は [pp. 1539–1545](../../../../greengrass-v2-developer-guide.pdf#page=1563) の同名見出しから p. 1545 末尾のヒントまで。[p. 1546](../../../../greengrass-v2-developer-guide.pdf#page=1570) の「モノのグループからデバイスを削除する」から別節。 |

AWS 文書に由来する文章と図の日本語改編は [CC BY-SA 4.0][cc-by-sa]、AWS のレシピコード例は [MIT-0][mit-0] に従います。別のライセンス指定のある素材にはその条件が適用されます。本文を項目別に再構成し、図を Mermaid に変換しました。表示変更と原典との差は [原典との差分](#原典との差分) に記載しています。[AWS Site Terms][terms] ｜ [公開版レシピリファレンス][recipe] ｜ [公開版デプロイガイド][deploy]

[GDK CLI の固定版と NEXT_PATCH の使い分け](develop-and-publish.md#コンポーネントを作成するgdk-cli) も参照してください。

## レシピリファレンス

本文 pp. 1503–1504。レシピはコンポーネントの詳細、依存関係、アーティファクト、ライフサイクルを定義します。インストール、実行、終了などのコマンドはライフサイクルに記述します。Core ソフトウェアはその定義からインストール・実行でき、AWS IoT Greengrass サービスは必要な依存関係とアーティファクトをレシピから特定します。異なるプラットフォームで要件に応じた構成を配布でき、未対応のプラットフォームへのインストールも防げます。原典導入のプラットフォーム別依存関係に関する表現と、項目定義の関係は [原典との差分](#原典との差分) を参照してください。

JSON と YAML で同じレシピ構造を使います。原典のトピック「レシピの検証」「レシピの形式」「レシピ変数」「レシピの例」の全体は [レシピとライフサイクル](recipe-lifecycle.md#レシピリファレンス) を参照してください。

### バージョンと依存関係の指定

| フィールド | 指定・動作 | 印刷ページ |
| --- | --- | --- |
| `ComponentVersion` | コンポーネントの版。SemVer の `major.minor.patch` を使い、各数値の最大は `999999`。原典の注記では `1.0.0` が最初のメジャーリリースの例。 [Semantic Versioning][semver] | 1505–1506 |
| `ComponentDependencies` | 任意。依存先のコンポーネント名をキーとするオブジェクトの辞書。Greengrass は親コンポーネントのインストール時に依存先をインストールし、依存先が起動するまで親の起動を待機する。 | 1507 |
| `VersionRequirement` | 依存先と互換性のある版を指定する npm 形式のセマンティックバージョン制約。単一の版または範囲を指定できる。 [npm セマンティックバージョン計算ツール][npm-calculator] | 1507 |
| `DependencyType` | 任意。`HARD` は依存先の状態変化で親を再起動し、`SOFT` は再起動しない。既定値は `HARD`。 | 1507 |

原典の `FooService`（pp. 1534–1536）は、自身の版を `1.0.0` とし、`BarService` に `^1.1.0` と `SOFT`、`BazService` に `^2.0.0` を指定しています。後者の `DependencyType` は省略され、既定の `HARD` です。[原典の JSON／YAML 全体](recipe-lifecycle.md#複数のフィールドを指定するコンポーネントレシピ)

範囲を読む補足です。以下の範囲表記と意味は、原典 p. 1507 が案内する npm 形式に基づき、通常リリースを対象に示しています。

| 範囲の書き方 | 意味と例 |
| --- | --- |
| `1.0.0` または `=1.0.0` | 指定の版だけ。 |
| `>=1.0.0`、`<2.0.0` | それぞれ下端を含む／上端を含まない。原典 p. 1543 の依存指定。 |
| `>=1.0.0 <2.0.0` | 空白で結んだ比較条件をすべて満たす。 |
| `1.0.0 - 1.9.0` | 3 要素を明示した両端を含む。原典 p. 1540 の説明上の範囲を npm の構文にする場合、ハイフンの前後に空白を入れる。 |
| `^1.1.0`、`^2.0.0` | それぞれ通常版で `>=1.1.0 <2.0.0`、`>=2.0.0 <3.0.0`。`^0.2.3` の上限は `0.3.0` 未満。原典の FooService は先頭の 2 例を使用。 |
| `~1.2.3`、`1.2.x` | 通常版でそれぞれ `>=1.2.3 <1.3.0`、`>=1.2.0 <1.3.0`。 |
| `^1.1.0 \|\| ^2.0.0` | いずれかの範囲を満たす。 |

npm の既定では、プレリリースは同じ `major.minor.patch` のプレリリースを明示する比較子がある比較子集合でのみ対象になります。SemVer のビルドメタデータは優先順位に影響しません。ここでの npm 範囲照合は通常リリースを使った合成検証です。[npm semver の範囲仕様][npm-ranges] ｜ [Semantic Versioning][semver]

### マニフェストとプラットフォーム照合

本文 pp. 1503–1504、1508–1511、1522–1523。各 `Manifests` 要素は対象プラットフォーム要件と、適用するライフサイクルや成果物などを定義します。Core ソフトウェアはリストの先頭から見て、指定した属性がすべて一致する最初の要素を採用します。条件が細かいものを先に置き、全プラットフォーム向けの `Platform` 省略要素を含める場合は末尾に置きます。**重要（pp. 1504、1509）** 一つも一致しなければコンポーネントはインストールされず、デプロイは失敗します。

| 項目 | 定義 |
| --- | --- |
| `Name` | 任意の表示名。省略時は Greengrass が `os` と `architecture` から生成する。 |
| `Platform` | 任意のキー・値オブジェクト。Core は `os` と `architecture` を常に提供し、追加属性を持つ場合がある。Greengrass nucleus のデプロイでは設定の `platformOverride` からカスタム属性を与えられる。 [Nucleus のプラットフォーム上書き設定][platform-overrides] |
| `Lifecycle` | マニフェストの対象で用いるインストール・実行処理をオブジェクトまたは文字列で定義する。マニフェスト内のステップはそのマニフェストの対象だけに適用される（p. 1511 の注記）。 |
| `Selections` | 任意。マニフェスト内に `Lifecycle` がない場合に限り、レシピ直下のグローバルライフサイクルから、任意の深さに置いた選択キーに該当するセクションを選ぶ。省略時または `all` では選択キーを持たないセクションを使う（pp. 1503–1504、1522–1523 の重要事項と補足）。 |
| `Artifacts` | 対象プラットフォームで使う成果物。定義や取得処理は [レシピのアーティファクト定義](artifacts.md#レシピのアーティファクト定義) を参照。 |

| `Platform` のキー | 値・適用条件 |
| --- | --- |
| `runtime` | この属性で複数マニフェストを定義するときのサポート値は `aws_nucleus_lite` と `*`。クラシック（Java 版）を対象に指定するマニフェストではこのフィールドを省略する。省略された属性は照合条件に入らないため、Lite 用を区別する場合は明示した Lite 用を上に置く。 |
| `os` | 任意。代表値 `linux`、`windows`、`darwin`（macOS）。 |
| `architecture` | 任意。代表値 `amd64`、`arm`、`aarch64`、`x86`。 |
| `architecture.detail` | 任意。原典の代表値 `arm61`、`arm71`、`arm81`。 |
| 独自属性（原典の `key`） | 任意。`key` を属性名に置き換え、Greengrass nucleus のコンポーネント設定で与えたキー・値と照合する。 |

| 属性値の形式 | 照合条件 |
| --- | --- |
| `linux`、`windows` など | 文字または数字で始まる値をそのまま比較する。 |
| `*` | 値が存在しない場合も含め、すべてに一致する。 |
| `/windows\|linux/` など | 前後を `/` で囲む Java 形式の正規表現。原典のもう一つの例 `/.+/` は空文字を除く用途で読む。空白文字だけの値を除く式としては扱わない。 |

**ヒント（p. 1511）** 属性名は逆ドメイン形式を使うと同じ組織内での衝突を避けやすくなります。例えば `example.com` の無線プロジェクトが `com.example.radio.RadioModule` を使い、搭載無線モジュールごとに別々のマニフェストと成果物を指定すると、機器が受け取るソフトウェアを必要な分に絞れます。

上記の規則を掲載レシピで確認できます。次の表は、掲載コードの `Platform` を比較した結果です。

| 原典の例 | マニフェストの選択 |
| --- | --- |
| [Hello World](recipe-lifecycle.md#hello-world-コンポーネントレシピ)（pp. 1531–1533） | `linux` と `windows` で別のマニフェストを使い、それぞれ `python3 -u`、`py -3 -u` で起動する。`darwin` には一致しない。 |
| [PythonRuntime](recipe-lifecycle.md#python-ランタイムコンポーネントの例)（pp. 1533–1534） | `linux/amd64` のマニフェストだけがあり、`linux/aarch64` には一致しない。 |
| [FooService](recipe-lifecycle.md#複数のフィールドを指定するコンポーネントレシピ)（pp. 1534–1536） | `linux/amd64` では先頭のマニフェストを、`linux/aarch64` では後続の `Platform` を省略したマニフェストを採用する。選ばれた処理の実行条件は [原典例を合成入力で読む](recipe-lifecycle.md#原典例を合成入力で読む) を参照。 |

## プラットフォーム依存の解決

本文 [p. 1538](../../../../greengrass-v2-developer-guide.pdf#page=1562)。デプロイを受け取ったコアデバイスがコンポーネントと自身のプラットフォームの互換性を確認します。原典例では Windows のターゲットに Firehose をデプロイすると失敗します。[AWS の Firehose コンポーネント][firehose]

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

失敗ログでは、`thinggroup/ThingGroupA` の `=2.5.0` と `ComponentC` の `<2.0.0` が `ComponentA` にかかっています。p. 1545 のログ後の説明にあるコンポーネント名の読み分けは [原典との差分](#原典との差分) に記載しています。[失敗ログの読み方](#失敗ログの読み方)

原典の解決方法（p. 1545）は次の順です。

1. 各モノグループで使い続ける場合は、各グループで同じ版を選ぶ。
2. デプロイ要件を満たす版を選ぶ。
3. 両モノグループの要件を同時に満たせない場合は、一方のグループの要件を満たす版を選び、そのグループだけで使用する。

**ヒント（p. 1545）** AWS 提供コンポーネントにこのエラーが出る場合、競合するコンポーネントの更新先として最新版を確認します。原典は最新版への更新を解決方法として挙げています。採用する更新先で、実際に制約が両立することを確認します。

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

## A9E向け設計補足

### 同じ依存先の範囲と候補版を比較する

p. 1540 の `ComponentA` と `ComponentB` が同じ `ComponentC` を要求する例を使います。両者の範囲の共通部分と、利用できる版の一覧を別々に確認します。以下では追加のモノグループ制約がなく、掲載した候補のプラットフォーム条件も満たすものとします。

| 合成ケース | `ComponentA` の依存範囲 | `ComponentB` の依存範囲 | 通常版の共通部分 | 利用できる `ComponentC` の合成候補 | 判定 |
| --- | --- | --- | --- | --- | --- |
| 原典例に候補を補う | `1.0.0 - 1.9.0` | `1.4.0 - 1.9.5` | `>=1.4.0 <=1.9.0` | `1.3.9`、`1.4.0`、`1.8.3`、`1.9.0`、`1.9.5` | 条件を満たすのは `1.4.0`、`1.8.3`、`1.9.0`。最新は `1.9.0`。 |
| 境界で衝突 | `1.0.0 - 1.9.0` | `>1.9.0 <=1.9.5` | 空 | `1.9.0`、`1.9.5` | `1.9.0` は A の範囲だけ、`1.9.5` は B の範囲だけ。候補を増やしても解決しない。 |
| 共通部分に候補がない | `1.0.0 - 1.9.0` | `1.4.0 - 1.9.5` | `>=1.4.0 <=1.9.0` | `1.3.9`、`1.9.5` | 範囲は両立するが、利用可能な版がなく解決できない。 |

実際のデプロイでは、pp. 1539–1540 の 3 つの制約と候補探索の経路を適用します。上表が判定するのは一つの依存先の範囲と候補の適合です。複数の依存先にわたる組み合わせは Java 版 Nucleus の依存解決手順に従い、全体の解決可否は別途決まります。[Nucleus の Dependency resolution][nucleus-resolution]

### A9E と別の Linux 機へ同じレシピを配布する

以下は比較用の合成レシピです。選ばれたマニフェスト名ごとに異なる処理を示すため、ライフサイクルには表示コマンドを置いています。

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.Telemetry
ComponentVersion: '1.0.0'
ComponentPublisher: Example
Manifests:
  - Name: LinuxAarch64Lite
    Platform:
      os: linux
      architecture: aarch64
      runtime: aws_nucleus_lite
    Lifecycle:
      run: 'echo telemetry-arm64-lite'
  - Name: LinuxAarch64
    Platform:
      os: linux
      architecture: aarch64
    Lifecycle:
      run: 'echo telemetry-arm64'
  - Name: LinuxAmd64
    Platform:
      os: linux
      architecture: amd64
    Lifecycle:
      run: 'echo telemetry-amd64'
```

| 合成入力 | 先頭からの照合結果 | 選択・適用 |
| --- | --- | --- |
| A9E 想定、`linux/aarch64`、`runtime=aws_nucleus_lite` | 1 番目と 2 番目に一致 | 1 番目の `LinuxAarch64Lite`。 |
| A9E 想定、`linux/aarch64`、クラシックとして `runtime` 属性なしと仮定 | 1 番目は不一致、2 番目が一致 | 2 番目の `LinuxAarch64`。 |
| 別の Linux 機、`linux/amd64`、クラシックとして `runtime` 属性なしと仮定 | 1、2 番目はアーキテクチャが不一致、3 番目が一致 | 3 番目の `LinuxAmd64`。 |
| 負例、`windows/amd64`、`runtime` 属性なし | OS が全要素で不一致 | 対象外。インストールされずデプロイ失敗。 |
| 順序を逆転する負例、1・2 番目を交換し A9E の Lite 入力で評価 | `runtime` 条件を省略した `LinuxAarch64` が先に一致 | `LinuxAarch64` が選ばれ、Lite 専用の処理に到達しない。 |

照合の根拠は「レシピの形式 › `Manifests`／`Platform`」pp. 1508–1511 と「プラットフォーム依存の解決」p. 1538 です。`LinuxAarch64` は Linux/AArch64 全般に一致します。A9E 固有の成果物に限定する設計では、方式とランタイム側のサポートを確認したうえで、独自プラットフォーム属性などで機種条件も照合します。

A9E の CPU の根拠は製品マニュアル §2.3 表 2.4（p. 50）の i.MX 8ULP、Cortex-A35 と、§3.1.7.3（pp. 98–99）の ABOS 起動例の `aarch64` です。起動例は Alpine／musl 系ツールチェーンを示し、§3.3.1（p. 107）はアプリケーションと依存パッケージのコンテナ利用を説明しています。これらから合成入力を設定しました。採用する ABOS の版、ホスト／コンテナの実行環境、実際に Core が報告する属性、Greengrass の種類と版、AArch64 成果物の ABI と実行ユーザーは未確認です。Java 版なら JRE 8 以降と glibc 2.25 以降（AWS 保存版「Greengrass nucleus › デバイスの要件」p. 643）の充足、Lite なら採用版の配布物・依存ライブラリとレシピ機能への対応を確認します。合成照合ではコマンド実行や実機動作は扱いません。[A9E 製品マニュアル](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50) ｜ [Nucleus の種類別の対照表](../fundamentals/a9e-requirements.md#nucleus-の種類別の対照表)

## 原典との差分

- **表示調整。** 段落を表と見出しに組み直し、設定例の外側の字下げとページ境界での折り返しを取り除きました。原典の YAML 断片の `...` は省略記号としてそのまま掲載しています。完全なレシピ例は [レシピとライフサイクル](recipe-lifecycle.md#レシピの例) で参照できます。対象項目に脚注付きの表はありません。
- **選択条件の読み分け。** p. 1503 の導入はプラットフォーム別の依存関係に言及します。pp. 1507–1509 のスキーマに従い、`ComponentDependencies` を共通項目として扱っています。同じ導入にはマニフェストとグローバルのライフサイクルを併用するように読める記述もありますが、直後の箇条書きと pp. 1511、1522–1523 はマニフェストに `Lifecycle` がない場合にグローバルを選ぶとしています。p. 1510 の `/.+/` は Java 形式の例に従い空文字の除外として整理しました。
- **原典例とログの差。** p. 1540 の導入例は文中に `ComponentC` 名が重複します。英語公開版と例の次段落から `ComponentA`／`ComponentB` がともに `ComponentC` を要求すると読みました。p. 1541 の図はグループ 2 つの例、ログは個別のモノとグループの競合例なので、それぞれの要求元を保持しました。p. 1545 のログ後の説明は `ComponentC` 自体の版が `<2.0.0` のように読めます。p. 1543 のレシピと pp. 1544–1545 のログに従い、`ComponentC` が `ComponentA` に要求する範囲として説明しています。失敗ログは保存 PDF に見える内容を維持し、右端で切れていた 4 フレームの末尾のみ公式公開版で補いました。
- **図と設計補足。** pp. 1541、1544 の図は、矢印のない接続線、依存欄内の矢印、ボックスの関係、競合する版の赤い囲みを Mermaid に移しました。ラベルは図の英語を保持し、囲みは赤枠にしています。範囲表の追加構文、候補版の集合、A9E を使った選択例は設計補足です。
- **認証値。** 収録範囲に認証値を含む設定例はありません。ログのデプロイ ID やモノ・グループ名は識別子です。

[terms]: https://aws.amazon.com/terms/
[cc-by-sa]: https://creativecommons.org/licenses/by-sa/4.0/
[mit-0]: https://spdx.org/licenses/MIT-0.html
[recipe]: https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html
[deploy]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html
[deploy-conflicts]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html#component-dependency-resolution
[firehose]: https://docs.aws.amazon.com/greengrass/v2/developerguide/kinesis-firehose-component.html
[resolve-api]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ResolveComponentCandidates.html
[nucleus-resolution]: https://github.com/aws-greengrass/aws-greengrass-nucleus/wiki/Deployment#dependency-resolution
[platform-overrides]: https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-component-configuration
[semver]: https://semver.org/lang/ja/
[npm-calculator]: https://semver.npmjs.com/
[npm-ranges]: https://github.com/npm/node-semver#ranges
