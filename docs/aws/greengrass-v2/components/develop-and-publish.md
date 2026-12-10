# コンポーネントの作成、ローカルデプロイ、AWS への公開

レシピと成果物を用意し、Greengrass コア上でローカル実行を確認してから、AWS IoT Greengrass にプライベートコンポーネントとして登録する手順です。掲載コマンドは手順を確認するための例です。ここでの検証範囲は合成入力と構文です。

## 出典と収録範囲

原典は [AWS IoT Greengrass デベロッパーガイド、バージョン 2](../../../../greengrass-v2-developer-guide.pdf)（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）の「コンポーネント › コンポーネントを開発する」です。本文の印刷番号を pp. で示し、リンクの `page` は PDF ファイル先頭を 1 とした番号を使います。範囲と注記・例の対応は、保存版のページ画像とテキストを照合しました。

| 原典の見出し | 印刷ページ | 収録境界 |
| --- | --- | --- |
| AWS IoT Greengrass コンポーネントを作成する | [pp. 1453–1466](../../../../greengrass-v2-developer-guide.pdf#page=1477) | p. 1453 の「コンポーネントタイプ」末尾の Note の後から、p. 1466 のシェル手順 5 とテストへの案内まで。 |
| ローカルデプロイで AWS IoT Greengrass コンポーネントをテストする | [pp. 1466–1468](../../../../greengrass-v2-developer-guide.pdf#page=1490) | p. 1466 の見出しから p. 1468 の手順 4 まで。 |
| コアデバイスにデプロイするコンポーネントをパブリッシュ | [pp. 1468–1474](../../../../greengrass-v2-developer-guide.pdf#page=1492) | p. 1468 の見出しから p. 1474 末の手順 3 の Note の途中までが Issue 指定範囲。柱の表記は「デプロイするコンポーネントをパブリッシュ」。 |
| 公開節末の続き | [p. 1475 前半](../../../../greengrass-v2-developer-guide.pdf#page=1499) | 補足。手順 3 の Note の続きと手順 4。「AWS サービスとやり取り」の直前まで。 |

AWS 文書の日本語改編は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、AWS のコード・設定例は [MIT-0](https://spdx.org/licenses/MIT-0.html) に従います。個別指定がある素材にはそのライセンスが適用されます。手順と注記を Markdown の段落・表に再構成し、例の変更は [原典との差分](#原典との差分) に記録しました。[AWS Site Terms](https://aws.amazon.com/terms/) ｜ [作成の公開版][create] ｜ [ローカルテストの公開版][test] ｜ [公開手順の公開版][publish]

## AWS IoT Greengrass コンポーネントを作成する

開発用 PC と Greengrass コアデバイスが開発の候補です。方式により、版番号と成果物 URI を確定する主体が変わります。[本文 pp. 1453–1454](../../../../greengrass-v2-developer-guide.pdf#page=1477)

| 方式 | 開始時の入力 | ビルドと公開時の更新 |
| --- | --- | --- |
| GDK CLI | 開発用 PC、テンプレートまたは Greengrass ソフトウェアカタログのコミュニティコンポーネント | ソースをレシピと成果物にパッケージ化。設定により公開時の版番号と URI を自動更新。 |
| 組み込みのシェルコマンド | 開発用 PC またはコアデバイス、ソースと自分で作るレシピ | ソースのコピーやビルドを自分で行い、新版ごとにレシピの版番号を更新。公開時に各成果物の URI を設定。 |

### コンポーネントを作成する（GDK CLI）

手順 1–5 は本文 pp. 1454–1456 に対応します。[開始ページ](../../../../greengrass-v2-developer-guide.pdf#page=1478)

1. GDK CLI が未導入の場合は、開発用 PC に [GDK CLI](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/install-greengrass-development-kit-cli.html) をインストールします。
2. コンポーネント用の親フォルダを作って移動します。Linux/Unix と PowerShell は `mkdir ~/greengrassv2`、`cd ~/greengrassv2`、Windows CMD は `mkdir %USERPROFILE%\greengrassv2`、`cd %USERPROFILE%\greengrassv2` です。
3. `gdk component list --template` の各行にテンプレート名と言語が出ます。`gdk component list --repository` でコミュニティコンポーネントを一覧にします。
4. いずれのシェルでも `mkdir HelloWorld`、`cd HelloWorld` で識別しやすい名前のフォルダを作って移動します。
5. テンプレートは `gdk component init --template HelloWorld --language python`、コミュニティ版は `gdk component init --repository ComponentName` でダウンロードします。名前と言語は選択した値に置き換えます。v1.0.0 は空の作業ディレクトリが必要です。v1.1.0 以降の `--name` は存在しないフォルダを指定する引数で、GDK がフォルダを作ります。省略時は空のカレントフォルダを使います。

6. `init` がコンポーネントルートに作成した `gdk-config.json` を開きます。任意で `component` オブジェクトのキー（コンポーネント名）を変更し、作成者を設定します。それから、バージョン、ビルド方式、公開先を設定します。版とビルド設定の変更は任意です。[本文 pp. 1456–1459](../../../../greengrass-v2-developer-guide.pdf#page=1480)

   | 設定 | 選択肢と条件 |
   | --- | --- |
   | `version` | `NEXT_PATCH` は公開時に AWS 上の最新公開版から次のパッチを選びます。初回は `1.0.0` です。Greengrass CLI を使ってローカルデプロイする場合は `1.0.0` のように具体的な `major.minor.patch` を指定します。 |
   | `build.build_system` — `zip` | Python、JavaScript などのインタープリター言語や、モデル等のコード以外のファイルを配布する場合の候補。フォルダ名が `HelloWorld` なら、唯一の成果物は `HelloWorld.zip`。設定ファイル、`recipe.json` または `recipe.yaml`、`greengrass-build` などのビルドフォルダを除外します。Windows の GDK v1.0.0 ではフォルダ名と ZIP 名に小文字のみ使えます。 |
   | `build.build_system` — `maven` | `mvn clean package` を実行。Java など Maven のプロジェクト向け。Windows では v1.1.0 以降。 |
   | `build.build_system` — `gradle` | `gradle build` を実行。v1.1.0 以降で利用可。Kotlin DSL は v1.2.0 以降。 |
   | `build.build_system` — `gradlew` | `gradlew` で Gradle Wrapper を使用。v1.2.0 以降。 |
   | `build.build_system` — `custom` | `build` オブジェクトの `custom_build_command` でレシピと成果物を作るコマンドを指定。単一文字列またはコマンドの各語を分けた文字列配列。原典の C++ 例は `["cmake", "--build", "build", "--config", "Release"]`。 |
   | `publish.bucket`／`publish.region` | 成果物用 S3 バケットの名前の基部と、公開先 AWS リージョン。v1.1.0 以降で `--bucket` を指定するとそのバケットを使用。省略時は `bucket-region-accountId`。存在しない場合は GDK CLI が作成します。 |

   原典例の `gdk-config.json`。

   ```json
   {
     "component": {
       "com.example.PythonHelloWorld": {
         "author": "Amazon",
         "version": "NEXT_PATCH",
         "build": {
           "build_system": "zip"
         },
         "publish": {
           "bucket": "greengrass-component-artifacts",
           "region": "us-west-2"
         }
       }
     },
     "gdk_version": "1.0.0"
   }
   ```

7. `recipe.yaml` または `recipe.json` を開きます。a. `zip` なら、`Artifacts` の URI の末尾と `Lifecycle` の展開先パスが生成 ZIP と対応することを確認します。原典の部分例（pp. 1459–1460）の `Manifests` は、下記の完全例と同じ内容です。b. 任意で説明、既定設定、成果物、ライフサイクルスクリプト、対応プラットフォームを更新します。以下の完全例の `{COMPONENT_NAME}`、`{COMPONENT_VERSION}`、`{COMPONENT_AUTHOR}` は GDK の置換箇所です。[本文 pp. 1459–1461](../../../../greengrass-v2-developer-guide.pdf#page=1483) ｜ [レシピの定義](recipe-lifecycle.md#レシピリファレンス)

   JSON の原典例。

   ```json
   {
     "RecipeFormatVersion": "2020-01-25",
     "ComponentName": "{COMPONENT_NAME}",
     "ComponentVersion": "{COMPONENT_VERSION}",
     "ComponentDescription": "This is a simple Hello World component written in Python.",
     "ComponentPublisher": "{COMPONENT_AUTHOR}",
     "ComponentConfiguration": {
       "DefaultConfiguration": {
         "Message": "World"
       }
     },
     "Manifests": [
       {
         "Platform": {
           "os": "all"
         },
         "Artifacts": [
           {
             "URI": "s3://{COMPONENT_NAME}/{COMPONENT_VERSION}/HelloWorld.zip",
             "Unarchive": "ZIP"
           }
         ],
         "Lifecycle": {
           "Run": "python3 -u {artifacts:decompressedPath}/HelloWorld/main.py {configuration:/Message}"
         }
       }
     ]
   }
   ```

   YAML の原典例。

   ```yaml
   ---
   RecipeFormatVersion: "2020-01-25"
   ComponentName: "{COMPONENT_NAME}"
   ComponentVersion: "{COMPONENT_VERSION}"
   ComponentDescription: "This is a simple Hello World component written in Python."
   ComponentPublisher: "{COMPONENT_AUTHOR}"
   ComponentConfiguration:
     DefaultConfiguration:
       Message: "World"
   Manifests:
     - Platform:
         os: all
       Artifacts:
         - URI: "s3://BUCKET_NAME/COMPONENT_NAME/COMPONENT_VERSION/HelloWorld.zip"
           Unarchive: ZIP
       Lifecycle:
         Run: "python3 -u {artifacts:decompressedPath}/HelloWorld/main.py {configuration:/Message}"
   ```

8. `gdk component build` で現在のソースをビルドします。コンポーネントフォルダの `greengrass-build` にレシピと成果物が出ます。原典では、テストの準備ができたら [GDK CLI で AWS IoT Greengrass に公開](#コンポーネントをパブリッシュgdk-cli) し、その版を [Greengrass コアデバイスにデプロイ][deploy] して試験する流れを案内しています。[本文 p. 1462](../../../../greengrass-v2-developer-guide.pdf#page=1486)

**A9E 向け設計補足。** コア上のローカルデプロイを先に選ぶ場合は、GDK の設定で固定のセマンティックバージョンを指定してビルドし、出力を Greengrass CLI のレシピ・成果物入力に対応させます。[固定版の条件（本文 pp. 1456–1457）](../../../../greengrass-v2-developer-guide.pdf#page=1480) ｜ [A9E の試験シナリオ](#a9e向け設計補足)

### コンポーネントを作成する（シェルコマンド）

同じ親フォルダのレシピ・成果物サブフォルダに、複数のコンポーネントを置けます。[本文 pp. 1462–1466](../../../../greengrass-v2-developer-guide.pdf#page=1486)

1. 原典の例では、Greengrass コアデバイス上で開発フォルダに `recipes` と `artifacts` を作り、親の開発フォルダに移動します。例の `~/greengrassv2` または `%USERPROFILE%\greengrassv2` は、実際にローカル開発で使うパスに置き換えます。Linux/Unix では `mkdir -p ~/greengrassv2/{recipes,artifacts}`（Bash などのブレース展開が使えるシェル）、Windows CMD の原典表記は `mkdir %USERPROFILE%\greengrassv2\\recipes, %USERPROFILE%\greengrassv2\\artifacts`（PDF の区切り文字は下記差分を参照）、PowerShell では `mkdir ~/greengrassv2/recipes, ~/greengrassv2/artifacts` です。その後、Linux/Unix と PowerShell は `cd ~/greengrassv2`、Windows CMD は `cd %USERPROFILE%\greengrassv2` で親へ移動します。
2. `recipes/com.example.HelloWorld-1.0.0.json` または `recipes/com.example.HelloWorld-1.0.0.yaml` をテキストエディタで作ります。原典の Linux 例は `nano recipes/com.example.HelloWorld-1.0.0.json` または `nano recipes/com.example.HelloWorld-1.0.0.yaml` です。ファイル名に版を入れると対応関係が分かります。メタデータ、設定パラメータ、依存関係、ライフサイクル、実行プラットフォームをレシピで定義します。版は `major.minor.patch` で、`1.0.0` は第 1 メジャーの例です。[SemVer 仕様](https://semver.org/) ｜ [レシピの定義](recipe-lifecycle.md#レシピリファレンス) ｜ [版とプラットフォームの選択](versions-and-platforms.md#バージョンと依存関係の指定)
3. レシピを記述します。原典の `com.example.HelloWorld` 版 `1.0.0` は `Message: world` を既定値とし、Linux で `python3 -u`、Windows で `py -3 -u` を用いて、`{artifacts:path}/hello_world.py` へ `{configuration:/Message}` を引数に渡します。
4. `artifacts/componentName/componentVersion/` を作ります。レシピ内の名前と版の一致が必須です。版ごとに成果物を分離します。Linux/Unix は `mkdir -p artifacts/com.example.HelloWorld/1.0.0`、Windows CMD は `mkdir artifacts/com.example.HelloWorld/1.0.0`（原典表記）、PowerShell は `mkdir artifacts/com.example.HelloWorld/1.0.0` です。
5. そのフォルダにソフトウェア、画像、その他のバイナリなど、コンポーネントが使う成果物を置きます。この例では成果物は `hello_world.py` 一つです。準備ができたら、[ローカルデプロイの試験手順](#ローカルデプロイで-aws-iot-greengrass-コンポーネントをテストする) に進みます。[本文 p. 1466](../../../../greengrass-v2-developer-guide.pdf#page=1490)

## ローカルデプロイで AWS IoT Greengrass コンポーネントをテストする

ローカルデプロイは Greengrass Core を実行するコアデバイスで作成し、そのコアでインストールと試験を行います。コアを動かしていない開発用 PC で作業する場合、原典の経路は AWS へ公開してからコアへデプロイする方法です。ローカル CLI の利用には対象コア上で Greengrass CLI が使えることを確認します。[本文 pp. 1466–1468](../../../../greengrass-v2-developer-guide.pdf#page=1490) ｜ [デバイスへのデプロイ][deploy]

1. コア上で追加のターミナル（例は SSH）を開き、Core の更新イベントや無効なレシピの診断、コンポーネントの標準出力を監視します。既定例のルートを実機の Greengrass ルートに置き換えます。

   | 監視先 | Linux/Unix | PowerShell |
   | --- | --- | --- |
   | Core のログ | `sudo tail -f /greengrass/v2/logs/greengrass.log` | `gc C:\greengrass\v2\logs\greengrass.log -Tail 10 -Wait` |
   | コンポーネントのログ | `sudo tail -f /greengrass/v2/logs/com.example.HelloWorld.log` | `gc C:\greengrass\v2\logs\com.example.HelloWorld.log -Tail 10 -Wait` |

2. 元のターミナルで `deployment create` を使います。`--recipeDir` と `--artifactDir` にフォルダを、`--merge` に名前と版を指定します。Greengrass ルートとローカル開発フォルダは実際のパスに置き換えます。原典の注記のとおり、`--update-config` でコンポーネントの設定値も指定できます。[Greengrass CLI の作成コマンド](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/gg-cli-deployment.html)

   Linux/Unix の原典例。

   ```bash
   sudo /greengrass/v2/bin/greengrass-cli deployment create \
     --recipeDir ~/greengrassv2/recipes \
     --artifactDir ~/greengrassv2/artifacts \
     --merge "com.example.HelloWorld=1.0.0"
   ```

   Windows CMD の原典例。

   ```bat
   C:\greengrass\v2\bin\greengrass-cli deployment create ^
     --recipeDir %USERPROFILE%\greengrassv2\recipes ^
     --artifactDir %USERPROFILE%\greengrassv2\artifacts ^
     --merge "com.example.HelloWorld=1.0.0"
   ```

   PowerShell の原典例。

   ```powershell
   C:\greengrass\v2\bin\greengrass-cli deployment create `
     --recipeDir ~/greengrassv2/recipes `
     --artifactDir ~/greengrassv2/artifacts `
     --merge "com.example.HelloWorld=1.0.0"
   ```

3. 手順 2 のデプロイ ID を `deployment-id` と置き換えて進捗を確認します。

   | シェル | 進捗を確認する原典コマンド（1 行表記） |
   | --- | --- |
   | Linux/Unix | `sudo /greengrass/v2/bin/greengrass-cli deployment status -i deployment-id` |
   | Windows CMD／PowerShell | `C:\greengrass\v2\bin\greengrass-cli deployment status -i deployment-id` |

4. コア上で動いたコンポーネントを試験します。Hello World の場合、コンポーネントログで標準出力を、Core ログで失敗理由を確認します。版の作業を終えたら AWS に公開でき、その後に他のコアへデプロイできます。

## コアデバイスにデプロイするコンポーネントをパブリッシュ

[成果物の S3 配置と取得権限](artifacts.md#コアデバイスにデプロイするコンポーネントをパブリッシュ) に、公開主体・取得主体とレシピの成果物指定の詳細があります。

ビルドした、または完成したバージョンを AWS IoT Greengrass サービスに公開すると、Greengrass コアデバイスへデプロイできます。開発とビルドに GDK CLI を使う場合は GDK CLI で公開し、それ以外は組み込みのシェルコマンドと AWS CLI を使います。CloudFormation でテンプレートからコンポーネントや他の AWS リソースを作成する方法もあります。[本文 pp. 1468–1469](../../../../greengrass-v2-developer-guide.pdf#page=1492) ｜ [AWS CloudFormation とは](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) ｜ [AWS::GreengrassV2::ComponentVersion](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrassv2-componentversion.html)

### コンポーネントをパブリッシュ（GDK CLI）

GDK CLI はビルド済みの成果物を指定のバケットへアップロードし、レシピの URI を更新して、そのレシピからコンポーネントを作成します。バケット名とリージョンは GDK CLI の設定で指定します。v1.1.0 以降は `--bucket` でアップロード先を指定できます。この引数を省略すると、`gdk-config.json` の `bucket` と `region`、AWS アカウント ID の `accountId` をつないだ `bucket-region-accountId` を使います。バケットが存在しない場合は GDK CLI が作成します。[本文 p. 1469](../../../../greengrass-v2-developer-guide.pdf#page=1493)

**重要（p. 1469）** コアデバイスのロールは、既定の権限では S3 のアーティファクトを取得できません。利用するバケットが新しい場合は、[コアデバイスの取得権限](artifacts.md#コアデバイスの取得権限)を設定します。

1. コマンドプロンプトまたはターミナルでコンポーネントのフォルダを開きます。
2. 未ビルドであれば、原典例のコマンドでビルドします。レシピとアーティファクトがコンポーネントフォルダ内の `greengrass-build` に出力されます。

   ```bash
   gdk component build
   ```

3. コンポーネントを公開します。S3 へ配置し、レシピの各成果物 URI を書き換え、サービスにコンポーネントを作成する順に処理されます。

   **注記（p. 1470）** サービスはコンポーネント作成時に各成果物のダイジェストを計算します。作成後に S3 上のファイルを変更するとダイジェストが合わず、そのコンポーネントを含むデプロイが失敗します。変更時はコンポーネントの新バージョンを作成します。

   設定のバージョンが `NEXT_PATCH` なら、サービスにまだ存在しない次のパッチバージョンが使われます。原典例のコマンドで公開します。

   ```bash
   gdk component publish
   ```

   出力には作成されたコンポーネントのバージョンが表示されます。公開後はコアデバイスにデプロイできます。[本文 pp. 1469–1470](../../../../greengrass-v2-developer-guide.pdf#page=1493) ｜ [コンポーネントのデプロイ][deploy]

### コンポーネントをパブリッシュ（シェルコマンド）

シェルと AWS CLI を使う場合は、S3 への配置、レシピへの各 URI の記載、レシピからのコンポーネントバージョン作成の順です。開発用 PC と Greengrass コアデバイスのどちらからでも公開できます。

**注記（p. 1471）** アップロードする各コンポーネントバージョンは一意である必要があります。アップロード後は編集できないため、公開するバージョンを確認します。

1. 同じバージョンがサービスにすでに存在する場合は、テキストエディタでレシピを開き、変更内容に合った新しいバージョン番号に上げて保存します。

   **注記（p. 1471）** バージョンにはセマンティックバージョニング（`major.minor.patch`）を使います。`1.0.0` は最初のメジャーリリースの例です。[セマンティックバージョニングの仕様](https://semver.org/)

2. 成果物がある場合は、a、b、c の順に設定します。

   **a. S3 に配置する（pp. 1471–1472）** 自分の AWS アカウントの S3 バケットに配置します。

   **ヒント（p. 1471）** キーにコンポーネント名とバージョンを含めると、過去版の成果物を維持し、その版を引き続き配布できます。

   原典例の `amzn-s3-demo-bucket` と `artifacts/com.example.HelloWorld/1.0.0/artifact.py` は、それぞれ利用するバケット名と成果物のパスに置き換えます。

   ```bash
   aws s3 cp artifacts/com.example.HelloWorld/1.0.0/artifact.py s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/artifact.py
   ```

   **ヒント（p. 1472）** 大きな成果物では、SHA-256 チェックサム付きの単一パートアップロードによってコンポーネントの作成を高速化できる場合があります。AWS CLI に `--checksum-algorithm SHA256` を指定し、`s3.multipart_threshold` をファイルサイズより大きく設定するとマルチパートアップロードを避けられます。以下は 2 GB をアップロードする原典例です。制限のあるバケットポリシーでは、Greengrass が計算済みのチェックサムを取得するための `s3:GetObjectAttributes` が許可されていることも確認します。

   ```bash
   aws configure set s3.multipart_threshold 5GB
   aws s3 cp artifacts/com.example.HelloWorld/1.0.0/artifact.bin s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/artifact.bin --checksum-algorithm SHA256
   ```

   **重要（p. 1472）** 既定のコアデバイスロールではアーティファクトを取得できません。初めて使うバケットについては、[コアデバイスの取得権限](artifacts.md#コアデバイスの取得権限)を追加します。

   **b. リストを用意する（p. 1473）** 対象プラットフォームの要件（または全プラットフォーム共通の既定要件）を定義する各マニフェストで、必要な `Artifacts` リストがなければ追加します。

   **c. URI を記載する（pp. 1473–1474）** アーティファクトの追加または既存の URI の更新を行います。S3 URI は `s3://バケット名/オブジェクトキー` の形をとります。手順 a の原典例で対応する URI は `s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/artifact.py` です。

   原典のレシピ断片を JSON と YAML で示します。いずれも pp. 1473–1474 の `MyGreengrassComponent` を使う別の例です。`...` は原典が省略した箇所を表します。

   ```text
   {
     ...
     "Manifests": [
       {
         "Lifecycle": {
           ...
         },
         "Artifacts": [
           {
             "URI": "s3://amzn-s3-demo-bucket/artifacts/MyGreengrassComponent/1.0.0/artifact.py",
             "Unarchive": "NONE"
           }
         ]
       }
     ]
   }
   ```

   **注記（p. 1473）** ZIP の成果物では `"Unarchive": "ZIP"` を指定すると、デプロイ時に Core が解凍します。

   ```text
   ...
   Manifests:
     - Lifecycle:
         ...
       Artifacts:
         - URI: s3://amzn-s3-demo-bucket/artifacts/MyGreengrassComponent/1.0.0/artifact.py
           Unarchive: NONE
   ```

   **注記（p. 1474）** YAML では `Unarchive: ZIP` と指定します。ZIP 内のファイルの参照には [アーティファクトのパスを参照するレシピ変数](artifacts.md#アーティファクトのパスを参照するレシピ変数)を使います。レシピの詳しい構造は [レシピリファレンス](recipe-lifecycle.md#レシピリファレンス) を参照してください。

3. レシピファイルからコンポーネントを作成します。[本文 p. 1474](../../../../greengrass-v2-developer-guide.pdf#page=1498)原典の手順本文は AWS IoT Greengrass コンソールに言及し、続けて次の AWS CLI の例を示します。`path/to/recipeFile` はレシピファイルへのパスです。コンポーネントは自分のアカウントにプライベートコンポーネントとして公開されます。出力の `arn` を、次の状態確認用に控えます。

   ```bash
   aws greengrassv2 create-component-version --inline-recipe fileb://path/to/recipeFile
   ```

   **注記（pp. 1474–1475）** サービスが作成時に各成果物のダイジェストを計算するため、S3 上の公開済み成果物を書き換えるとダイジェストが不一致となり、デプロイが失敗します。内容を変える場合は新しいコンポーネントバージョンを作成します。

4. **指定範囲外の補足（p. 1475 前半）。** 原典例のコマンドで、作成したバージョンの状態を確認します。コンポーネント名 `com.example.HelloWorld` とバージョン `1.0.0` を対象に合わせ、手順 3 の ARN を使います。返されたメタデータの `status` に状態と、該当する場合はエラーが含まれます。`DEPLOYABLE` ならデバイスにデプロイできます。[本文 p. 1475 前半](../../../../greengrass-v2-developer-guide.pdf#page=1499) ｜ [コンポーネントのデプロイ][deploy]

   ```bash
   aws greengrassv2 describe-component --arn "arn:aws:greengrass:region:account-id:components:com.example.HelloWorld:versions:1.0.0"
   ```

## 原典例を段階ごとに追う

シェル方式の `com.example.HelloWorld` `1.0.0` を選びます。作成節の `hello_world.py` を試験と公開に通して使います。公開節の一般例は `artifact.py` を使うため、次表の公開用 URI とパスはこの例のファイル名に合わせています。

| 段階 | ファイルと入力 | コマンドまたは処理 | 出力と確認箇所 |
| --- | --- | --- | --- |
| 準備 | `recipes/com.example.HelloWorld-1.0.0.yaml`、`artifacts/com.example.HelloWorld/1.0.0/hello_world.py` | 上記フォルダを作成、下記レシピと Python を保存 | レシピ内の名前と版がフォルダに一致し、マニフェストの `run` が `hello_world.py` を指すこと。 |
| ローカルデプロイ | レシピ・成果物フォルダ、`com.example.HelloWorld=1.0.0`、`Message`（既定 `world`） | `greengrass-cli deployment create`、続けて `deployment status -i deployment-id` | デプロイ ID とローカルの進捗。成功した実行の期待 stdout は `Hello, world!`。`logs/com.example.HelloWorld.log` と `logs/greengrass.log` を照合。 |
| S3 と公開レシピの準備 | 同じ `hello_world.py`、公開先バケット、名前と版を含むキー | 原典の `aws s3 cp` に例のパスと URI を渡し、対象マニフェストに `Artifacts` を付けた公開用コピーを用意 | `s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/hello_world.py` がアップロード先と一致。 |
| AWS への登録 | 公開用レシピと対象リージョン | `aws greengrassv2 create-component-version --inline-recipe fileb://recipes/com.example.HelloWorld-1.0.0.publish.yaml` | 作成応答の `arn`。コンポーネント名と版を確認して控える。 |
| AWS 側の確認 | 直前の版 ARN | `aws greengrassv2 describe-component --arn "$COMPONENT_VERSION_ARN"` | AWS の版メタデータの `status` と該当時のエラー。`status.componentState` が `DEPLOYABLE` なら配布できる状態。 |

公開向けのファイルパス、URI、環境変数 `COMPONENT_VERSION_ARN` はこの文書で組み立てた入力例です。[ローカル試験の手順](#ローカルデプロイで-aws-iot-greengrass-コンポーネントをテストする) と[版を登録する手順](#コアデバイスにデプロイするコンポーネントをパブリッシュ) でそれぞれの確認箇所を引けます。

ローカルで使ったファイルを公開に回す場合のコマンド例を以下に示します。出力から得る版 ARN を変数 `COMPONENT_VERSION_ARN` に設定してから、最後のコマンドの引数に使います。

```bash
aws s3 cp artifacts/com.example.HelloWorld/1.0.0/hello_world.py s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/hello_world.py
aws greengrassv2 create-component-version --inline-recipe fileb://recipes/com.example.HelloWorld-1.0.0.publish.yaml
aws greengrassv2 describe-component --arn "$COMPONENT_VERSION_ARN"
```

応答の確認に使う合成例です。実際の応答ではこの項目に加え、版 ARN などのメタデータも確認します。[AWS CLI の応答フィールド](https://docs.aws.amazon.com/cli/latest/reference/greengrassv2/describe-component.html)

```json
{
  "componentName": "com.example.HelloWorld",
  "componentVersion": "1.0.0",
  "status": {
    "componentState": "DEPLOYABLE",
    "errors": {}
  }
}
```

### レシピと成果物

本文 pp. 1463–1465 の原典例。YAML は Linux／Windows とも `Message` の引数を二重引用符で囲み、JSON は囲まない表記です。[レシピ例の開始ページ](../../../../greengrass-v2-developer-guide.pdf#page=1487)

YAML。

```yaml
---
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.HelloWorld
ComponentVersion: '1.0.0'
ComponentDescription: My first AWS IoT Greengrass component.
ComponentPublisher: Amazon
ComponentConfiguration:
  DefaultConfiguration:
    Message: world
Manifests:
  - Platform:
      os: linux
    Lifecycle:
      run: |
        python3 -u {artifacts:path}/hello_world.py "{configuration:/Message}"
  - Platform:
      os: windows
    Lifecycle:
      run: |
        py -3 -u {artifacts:path}/hello_world.py "{configuration:/Message}"
```

JSON。

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.HelloWorld",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "My first AWS IoT Greengrass component.",
  "ComponentPublisher": "Amazon",
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "Message": "world"
    }
  },
  "Manifests": [
    {
      "Platform": {
        "os": "linux"
      },
      "Lifecycle": {
        "run": "python3 -u {artifacts:path}/hello_world.py {configuration:/Message}"
      }
    },
    {
      "Platform": {
        "os": "windows"
      },
      "Lifecycle": {
        "run": "py -3 -u {artifacts:path}/hello_world.py {configuration:/Message}"
      }
    }
  ]
}
```

成果物 `hello_world.py`。

```python
import sys

message = "Hello, %s!" % sys.argv[1]

# Print the message to stdout, which Greengrass saves in a log file.
print(message)
```

公開用コピーでは、配布対象となる各マニフェストに、`Lifecycle` と同じ深さで次の `Artifacts` を加えます。この URI は上表の合成例です。

```yaml
Artifacts:
  - URI: "s3://amzn-s3-demo-bucket/artifacts/com.example.HelloWorld/1.0.0/hello_world.py"
    Unarchive: NONE
```

### 確認経路の補足図

保存版の対象節および p. 1475 の節末に、構成図・フロー図・状態遷移図はありません。下図はこの文書の補足です。

```mermaid
flowchart TD
    A["レシピと成果物を準備"] --> B["コア上でローカルデプロイを作成"]
    B --> C["デプロイ ID の進捗とコンポーネントログを照合"]
    C --> D["S3 URI を持つ公開用レシピを準備"]
    D --> E["AWS にコンポーネントの版を登録"]
    E --> F["版 ARN で AWS 側の状態を確認"]
```
補足図「Hello World のローカル確認と公開版の確認」。原典「作成」「ローカルテスト」「公開」、本文 pp. 1453–1474 と節末 p. 1475 前半をもとに作成。

## A9E向け設計補足

A9E の試験機 1 台で、Python の小さなコンポーネントをまずローカルで確認し、その後に同じ版の成果物を配布できる状態へ進める想定です。試験機で Greengrass CLI を使えると確認できれば、手動方式または GDK の固定版を使い、レシピ内の実行コマンドとログを先に検証できます。開発用 PC のみでビルドして直接 AWS に登録する運用では、GDK の `NEXT_PATCH` も選択できます。成果物とレシピを手動管理する場合は、版の重複と URI の誤りを公開前に照合します。[作成方式](#aws-iot-greengrass-コンポーネントを作成する) ｜ [ローカルテスト](#ローカルデプロイで-aws-iot-greengrass-コンポーネントをテストする) ｜ [公開](#コアデバイスにデプロイするコンポーネントをパブリッシュ)

| A9E で次に確定する条件 | 確認する場所と判断 |
| --- | --- |
| 対象 ABOS と Greengrass ランタイム・版、ローカル CLI の提供範囲 | 実機構成と [Nucleus と Nucleus Lite の機能比較](../fundamentals/runtime-selection.md#greengrass-機能の互換性) を照合し、ローカル CLI の経路を採用できるか確認する。 |
| コンポーネントの実行環境 | プロセスが動く場所、`python3` の有無、CPU アーキテクチャ、実行ユーザー、Core のルートと再起動後のログの参照先を確認する。[A9E・ABOS の実行要件](../fundamentals/a9e-requirements.md) ｜ [起動と永続化](../core-device/service-and-persistence.md) |
| 公開と取得の境界 | 対象アカウント、リージョン、承認済みバケットと版付きキー、公開する IAM 主体、コアのロールによる取得範囲を確定する。[主体と対象リソース](artifacts.md#主体と対象リソース) |
| ローカル完了後の配布判断 | ローカルのデプロイ ID・ログと、公開された版の ARN・状態を個別に記録する。依存関係とマニフェストの候補が配布先に合うか確認する。[版と依存関係](versions-and-platforms.md#バージョンと依存関係の指定) |

## 原典との差分

- PDF で折り返されたコマンド・URI・レシピ変数は論理行に戻しました。GDK 用 JSON と YAML の原典例（pp. 1459–1461）には URI の表記差があるため、それぞれの表記を掲載しました。GDK の入力テンプレートに示される URI と、公開に使う実バケット・キーは公開処理の前後で照合します。
- p. 1462 の Windows CMD の `mkdir` 一行は、原典が子フォルダ直前の区切りに二重バックスラッシュを用い、パス間にコンマを置いています。修正版では各パスを通常の区切りで示し、ディレクトリごとにコマンドを分けます。p. 1465 の CMD 例はスラッシュ表記のため、同様に修正版を併記します。

  ```bat
  mkdir "%USERPROFILE%\greengrassv2\recipes"
  mkdir "%USERPROFILE%\greengrassv2\artifacts"
  cd /d "%USERPROFILE%\greengrassv2"
  mkdir "artifacts\com.example.HelloWorld\1.0.0"
  ```

- p. 1474 の手順 3 の説明はコンソールと書き、続く例は AWS CLI を使います。本ページではコンソールへの言及を残し、実際の掲載コマンドを CLI として示しました。
- 通し例では、p. 1472 の公開一般例の `artifact.py` を作成例の `hello_world.py` にそろえ、版 ARN の変数を用いました。リージョン・アカウント・バケットは例示の識別子です。原典の対象例に認証値は含まれていません。

[create]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-components.html
[test]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/test-components.html
[publish]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/publish-components.html
[deploy]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html
