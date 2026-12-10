# 成果物の S3 配置と取得権限

Greengrass のアーティファクトは、コンポーネントとして配布するコード、データ、イメージなどのファイルです。公開担当が S3 に配置してレシピに URI を記述し、Greengrass サービスが公開時に内容のダイジェストを登録します。デプロイ時はコアデバイスが対象を取得・検証し、レシピに従って展開とローカルファイルの権限設定を行います。

## 出典と収録範囲

原典は [AWS IoT Greengrass デベロッパーガイド、バージョン 2](../../../../greengrass-v2-developer-guide.pdf)（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）です。ページ番号は本文の印刷番号です。以下の PDF リンクはファイル上のページ位置を指定しています。

| 原典の章・節 | 印刷ページと収録境界 |
| --- | --- |
| コンポーネント › コアデバイスにデプロイするコンポーネントをパブリッシュ（柱「デプロイするコンポーネントをパブリッシュ」） | [pp. 1468–1475](../../../../greengrass-v2-developer-guide.pdf#page=1492)。当該見出しから「AWS サービスとやり取り」の直前まで。GDK CLI とシェルコマンドの両小節を収録。 |
| コンポーネント › AWS IoT Greengrass コンポーネントレシピリファレンス | [p. 1503](../../../../greengrass-v2-developer-guide.pdf#page=1527) 開始。レシピの形式 › `Manifests` 内の `Artifacts` 見出しから `Algorithm` の末尾まで（[pp. 1523–1526](../../../../greengrass-v2-developer-guide.pdf#page=1547)）。参照されるレシピ変数（[pp. 1529–1530](../../../../greengrass-v2-developer-guide.pdf#page=1553)）も収録。 |
| セキュリティ › ID とアクセス管理 › コアデバイスが AWS サービスとやり取りできるように認可する › コンポーネントのアーティファクトの S3 バケットへのアクセスを許可する | [pp. 2179–2181](../../../../greengrass-v2-developer-guide.pdf#page=2203)。公開節の参照先。対象見出しから手順 3 の成功時の説明まで。 |

AWS 文書の改編箇所は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、AWS のコード・設定例は [MIT-0](https://spdx.org/licenses/MIT-0.html) です。個別のライセンス指定がある素材はその指定に従います。本文は日本語の表と段落に再構成し、例の差分は [原典との差分](#原典との差分) に記載しました。改編した AWS の例は「原典例」と表示し、合成例には「架空例」と明記しています。[AWS Site Terms](https://aws.amazon.com/terms/) ｜ [公開手順][publish] ｜ [レシピリファレンス][recipe] ｜ [コアデバイスの認可][role]

[ローカル確認から公開までの Hello World の通し例](develop-and-publish.md#原典例を段階ごとに追う) も参照してください。

## コアデバイスにデプロイするコンポーネントをパブリッシュ

ビルドした、または完成したバージョンを AWS IoT Greengrass サービスに公開すると、Greengrass コアデバイスへデプロイできます。開発とビルドに GDK CLI を使う場合は GDK CLI で公開し、それ以外は組み込みのシェルコマンドと AWS CLI を使います。CloudFormation でテンプレートからコンポーネントや他の AWS リソースを作成する方法もあります。[本文 pp. 1468–1469](../../../../greengrass-v2-developer-guide.pdf#page=1492) ｜ [AWS CloudFormation とは](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) ｜ [AWS::GreengrassV2::ComponentVersion](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-greengrassv2-componentversion.html)

### コンポーネントをパブリッシュ（GDK CLI）

GDK CLI はビルド済みの成果物を指定のバケットへアップロードし、レシピの URI を更新して、そのレシピからコンポーネントを作成します。バケット名とリージョンは GDK CLI の設定で指定します。v1.1.0 以降は `--bucket` でアップロード先を指定できます。この引数を省略すると、`gdk-config.json` の `bucket` と `region`、AWS アカウント ID の `accountId` をつないだ `bucket-region-accountId` を使います。バケットが存在しない場合は GDK CLI が作成します。[本文 p. 1469](../../../../greengrass-v2-developer-guide.pdf#page=1493)

**重要（p. 1469）** コアデバイスのロールは、既定の権限では S3 のアーティファクトを取得できません。利用するバケットが新しい場合は、[コアデバイスの取得権限](#コアデバイスの取得権限)を設定します。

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

   **重要（p. 1472）** 既定のコアデバイスロールではアーティファクトを取得できません。初めて使うバケットについては、[コアデバイスの取得権限](#コアデバイスの取得権限)を追加します。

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

   **注記（p. 1474）** YAML では `Unarchive: ZIP` と指定します。ZIP 内のファイルの参照には [アーティファクトのパスを参照するレシピ変数](#アーティファクトのパスを参照するレシピ変数)を使います。レシピの詳しい構造は [レシピリファレンス](recipe-lifecycle.md#レシピリファレンス) を参照してください。

3. レシピファイルからコンポーネントを作成します。原典の手順本文は AWS IoT Greengrass コンソールに言及し、続けて次の AWS CLI の例を示します。`path/to/recipeFile` はレシピファイルへのパスです。コンポーネントは自分のアカウントにプライベートコンポーネントとして公開されます。出力の `arn` を、次の状態確認用に控えます。

   ```bash
   aws greengrassv2 create-component-version --inline-recipe fileb://path/to/recipeFile
   ```

   **注記（pp. 1474–1475）** サービスが作成時に各成果物のダイジェストを計算するため、S3 上の公開済み成果物を書き換えるとダイジェストが不一致となり、デプロイが失敗します。内容を変える場合は新しいコンポーネントバージョンを作成します。

4. 原典例のコマンドで、作成したバージョンの状態を確認します。コンポーネント名 `com.example.HelloWorld` とバージョン `1.0.0` を対象に合わせ、手順 3 の ARN を使います。返されたメタデータの `status` に状態と、該当する場合はエラーが含まれます。`DEPLOYABLE` ならデバイスにデプロイできます。[コンポーネントのデプロイ][deploy]

   ```bash
   aws greengrassv2 describe-component --arn "arn:aws:greengrass:region:account-id:components:com.example.HelloWorld:versions:1.0.0"
   ```

## レシピのアーティファクト定義

[レシピリファレンスの導入](recipe-lifecycle.md#レシピリファレンス)（pp. 1503–1504）に続く「レシピの形式」の `Artifacts`（pp. 1523–1526）です。リストは任意で、マニフェストが対象とするプラットフォーム用のバイナリ成果物を表すオブジェクトを並べます。コードやイメージを登録できます。デプロイ時に Core がコアデバイス上のフォルダへダウンロードし、アーカイブとして指定されたものはダウンロード後に展開します。

通常ファイルの原典例は URI `s3://amzn-s3-demo-bucket/path/to/my_script.py` を `{artifacts:path}/my_script.py` で参照します。ZIP の原典例は URI `s3://amzn-s3-demo-bucket/path/to/my_archive.zip` を展開し、同名（拡張子なし）のフォルダにあるスクリプトを `{artifacts:decompressedPath}/my_archive/my_script.py` で参照します。

**注記（p. 1523）** ローカル開発でアーカイブの正式な URI が未定でも、`Unarchive` のテストには末尾のファイル名が実ファイル名と一致する URI が必要です。予定している配置先かプレースホルダーを指定できます。`my_archive.zip` の原典例は `s3://amzn-s3-demo-bucket/my_archive.zip` です。

| 原典の項目 | 必須性・既定値 | 適用条件・挙動 |
| --- | --- | --- |
| `Uri` | 各成果物に指定 | S3 のオブジェクト URI。インストール時、デバイスに成果物がまだなければ Core がその URI から取得します。ファイル名はマニフェスト内で一意でなければなりません。 |
| `Unarchive` | 任意、`NONE` | `NONE` は展開せず、デバイス上の `{artifacts:path}` に配置します。`ZIP` は `{artifacts:decompressedPath}` の下にアーカイブと同名（拡張子なし）のフォルダを作り、そこへ展開します。 |
| `Permission` | 任意 | ローカルファイルの読み取りと実行の権限を設定します。アーカイブを展開する場合、この指定は展開したファイルに適用されます。フォルダには Core が `Read: ALL` と `Execute: ALL` を設定するため、コンポーネントは中のファイルを参照できます。原典は個別ファイルへの権限設定をインストールライフサイクルスクリプトで行えると説明しています。 |
| `Permission.Read` | 任意、`OWNER` | `NONE` は読み取り不可、`OWNER` はそのコンポーネントに設定したシステム実行ユーザーが読み取り可、`ALL` は全ユーザーが読み取り可。これに依存するコンポーネントなど他のコンポーネントがアクセスするには `ALL` を指定します。 |
| `Permission.Execute` | 任意、`NONE` | `NONE` は実行不可、`OWNER` はそのコンポーネントに設定したシステム実行ユーザーが実行可、`ALL` は全ユーザーが実行可。実行許可は同じ範囲の読み取り許可を含みます。たとえば `Execute: ALL` なら全ユーザーが読み取り・実行できます。 |
| `Digest` | 読み取り専用 | 暗号学的なダイジェストです。コンポーネントの作成時にサービスがハッシュを計算します。デプロイ時は Nucleus が取得した内容のハッシュを計算し、インストール前に照合します。不一致ならデプロイは失敗します。レシピで値を指定しても作成時にサービスが置き換えます。 |
| `Algorithm` | 読み取り専用 | サービスがダイジェストを計算するためのハッシュアルゴリズムです。レシピで値を指定しても作成時にサービスが置き換えます。 |

**注記（p. 1524）** Core はコンポーネントによるアーティファクトフォルダ内のファイル編集を許可せず、`Permission` で書き込み許可を指定することもできません。変更する場合は別の場所へコピーして編集するか、新しい成果物を公開・デプロイします。

### アーティファクトのパスを参照するレシピ変数

本文 pp. 1529–1530。いずれも自分のコンポーネントまたは直接の依存先の成果物を参照します。自分のコンポーネントなら `component_dependency_name:` を省略し、依存先ならその名前を指定します。インストール時の配置先をライフサイクルに渡せるため、スクリプトの場所などを特定できます。

| 変数 | インストール時のパスと振る舞い |
| --- | --- |
| `{component_dependency_name:artifacts:path}` | 成果物のルート。Core は成果物をこのパスのフォルダにコピーします。 |
| `{component_dependency_name:artifacts:decompressedPath}` | 展開済み成果物のルート。Core がアーカイブごとに拡張子を除いた名前でフォルダを作って展開します。原典例の `models.zip` は `{artifacts:decompressedPath}/models` になります。 |

どちらのパスのフォルダも読み取り専用です。ファイルを編集する場合は、作業ディレクトリ（`$PWD` または `.`）などにコピーしてから編集します。依存先の成果物を読むには `Read: ALL`、実行するには `Execute: ALL` を指定します。原典の JSON と YAML の完全なレシピ例では、`hello_world.zip` のみに `Unarchive: ZIP` を指定し、`hello_world_linux.py` と `hello_world.py` は既定のままです。[本文 pp. 1535–1536 のレシピ例](recipe-lifecycle.md#複数のフィールドを指定するコンポーネントレシピ)

## コアデバイスの取得権限

### 原典のポリシー例

本文 pp. 2179–2181。コアデバイスの既定ロールに S3 のアーティファクトを読む権限は含まれません。コアデバイスに `s3:GetObject` を付けるため、AWS の例は以下の順に IAM 管理ポリシーを作成してアタッチします。受け取った一時認証情報で S3 のリクエストを認可する仕組みは [IAM ロールとトークン交換](../security/iam-token-exchange.md#コアデバイスの認可) を参照してください。

1. `component-artifact-policy.json` に原典例の JSON を保存します。`amzn-s3-demo-bucket` を対象バケット名に変更します。`arn:aws:s3:::amzn-s3-demo-bucket/*` はそのバケットの全オブジェクトを表します。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "s3:GetObject"
         ],
         "Resource": "arn:aws:s3:::amzn-s3-demo-bucket/*"
       }
     ]
   }
   ```

2. この JSON からポリシーを作成し、出力のポリシーメタデータから ARN を控えます。[原典の Linux／Unix、Windows CMD、PowerShell の作成コマンド](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)（p. 2180）。

3. ポリシーをコアデバイスのロールへアタッチします。例の `GreengrassV2TokenExchangeRole` は実際に Core で指定したロール名に、ポリシー ARN は手順 2 の値に置き換えます。原典では正常終了時に出力はなく、対象バケットの成果物を取得する許可が加わります。[原典の Linux／Unix、Windows CMD、PowerShell のアタッチコマンド](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)（p. 2181）。

### 主体と対象リソース

以下は権限を判断するための補足です。バケット自体を表す ARN は `arn:aws:s3:::<BUCKET>`、特定オブジェクトは `arn:aws:s3:::<BUCKET>/<KEY>` です。オブジェクトを列挙する `s3:ListBucket` の対象はバケット ARN で、オブジェクトを取得する `s3:GetObject` の対象はオブジェクト ARN です。

| 主体 | 操作と対象 | 確認する権限・責務 |
| --- | --- | --- |
| 配置担当の CLI や CI の IAM 主体 | 対象オブジェクトへアップロード。GDK を使う場合は設定からバケットを選んだ後に配置。 | アップロード先のオブジェクト ARN に `s3:PutObject`。ツールがバケットを作成または確認する構成なら、該当するバケット操作とその ARN も評価します。公開呼び出しを兼務する場合は `greengrass:CreateComponentVersion` も確認します。 |
| コンポーネントの公開経路と S3 管理担当 | 作成時に URI が示すオブジェクトへアクセスし、Greengrass がダイジェストを登録できるようにする。 | バケットがコンポーネントを作成するリージョンと同じであること、公開時に対象キーへアクセスできること、制限付きバケットで事前計算済みチェックサムを使用する場合はオブジェクトへの `s3:GetObjectAttributes` の許可を確認します。 |
| A9E 上の Greengrass Core が使うトークン交換ロール | デプロイ時に対象オブジェクトを取得する。 | 原典例の `s3:GetObject` は全オブジェクト（`<BUCKET>/*`）。既知のキーだけなら対応するオブジェクト ARN に絞ります。実効権限はバケットポリシーや明示的な拒否も含めて確認します。 |
| A9E 上でコンポーネントを動かすシステムユーザー | 配置・展開済みのファイルを読む、または実行する。 | レシピの `Permission.Read` / `Permission.Execute` と稼働環境のパス、ユーザーを確認します。ここで扱う許可はローカルファイル用です。 |

[S3 API と必要な権限][s3-actions] ｜ [S3 リソースの ARN][s3-resources] ｜ [Greengrass の公開時の問題][troubleshooting] ｜ [S3 へのアクセス管理][s3-access]

## A9E向け設計補足

### 架空の設定ファイルを A9E 上で読む

Nucleus の Linux マニフェストを使う架空例です。公開担当が、コンポーネントと同じリージョン・同じ AWS アカウントの汎用バケット `amzn-s3-demo-a9e-artifacts` に、SSE-S3 を使う `artifacts/com.example.a9e.Reader/1.0.0/config.zip` を配置する想定です。ZIP のルートに `line-a.json` があるものとします。デプロイ時の取得は Core が行い、読み取り側のプロセスは展開した JSON をローカルで読みます。元になる原典は [公開手順](#コンポーネントをパブリッシュシェルコマンド)（pp. 1471–1475）、[定義](#レシピのアーティファクト定義)（pp. 1523–1526）、[パス変数](#アーティファクトのパスを参照するレシピ変数)（pp. 1529–1530）、[取得権限の例](#原典のポリシー例)（pp. 2179–2181）です。

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.a9e.Reader
ComponentVersion: '1.0.0'
ComponentDescription: Read the deployed A9E configuration file
ComponentPublisher: Example
Manifests:
  - Platform:
      os: linux
    Artifacts:
      - Uri: s3://amzn-s3-demo-a9e-artifacts/artifacts/com.example.a9e.Reader/1.0.0/config.zip
        Unarchive: ZIP
        Permission:
          Read: OWNER
          Execute: NONE
    Lifecycle:
      Run:
        Script: 'cat "{artifacts:decompressedPath}/config/line-a.json"'
```

`cat` は合成設定の読み取りを表す例です。実行ユーザーが自コンポーネントの JSON を読むだけなので `Read: OWNER`、`Execute: NONE` とします。単体ファイルで配布する構成は `Unarchive: NONE`（既定）と `{artifacts:path}/line-a.json` を用います。別コンポーネントから直接依存先のパスを参照する構成では、依存名を変数に付け、用途に応じて `Read` または `Execute` を `ALL` に広げる影響を評価します。

**最小権限を考える例。** この一つの ZIP を取得する設計では、デバイスロールに対応するオブジェクト ARN の `s3:GetObject` を設定候補とします。配置側の `s3:PutObject` や診断側の `s3:ListBucket` は、既知のキーを読む許可に含める必要はありません。他の成果物や版も配布する場合は、必要なキーを追加するか、運用上許容できる範囲のプレフィックスを選びます。暗号化に SSE-KMS を使う場合は読み取り側の `kms:Decrypt` 等とキー側の許可を、別アカウントの場合はロール側とバケット側の許可を評価します。以下はこの例の取得用ステートメントです。[S3 API と必要な権限][s3-actions] ｜ [S3 へのアクセス管理][s3-access]

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::amzn-s3-demo-a9e-artifacts/artifacts/com.example.a9e.Reader/1.0.0/config.zip"
    }
  ]
}
```

```mermaid
flowchart TD
  Upload["配置担当が ZIP を S3 に配置"] --> Recipe["URI をレシピに記載して公開"]
  Recipe --> Digest["ダイジェストを登録"]
  Digest --> Deploy["A9E の Core がインストール"]
  Deploy --> Has{"成果物がコアにあるか"}
  Has -->|ない| Get["トークン交換ロールで S3 から取得"]
  Has -->|ある| Use["既存ファイルを使用"]
  Get -->|取得失敗| Stop["デプロイ状態と Core ログを確認"]
  Get -->|取得成功| Verify{"ダイジェストが一致するか"}
  Verify -->|不一致| Stop
  Verify -->|一致| Zip["config に展開して権限を適用"]
  Use --> Zip
  Zip --> Read["line-a.json をローカルで読む"]
```

図　架空の A9E で ZIP の設定ファイルを読むまで（補足図）。原典図の再現対象はありません。手順と分岐の出典は [公開手順 pp. 1471–1475](../../../../greengrass-v2-developer-guide.pdf#page=1495)、[アーティファクト定義 pp. 1523–1526](../../../../greengrass-v2-developer-guide.pdf#page=1547)、[取得権限 pp. 2179–2181](../../../../greengrass-v2-developer-guide.pdf#page=2203) です。既存ファイルの枝は S3 から再取得しない場合を示し、Core 内部の再利用・再検証処理の詳細は模式化しています。

### 失敗時の確認箇所

| どの段階か | 読み取り側と担当者が確認する情報 |
| --- | --- |
| 公開前・作成エラー | 対象コンポーネントのバージョンと選択する Linux マニフェストの URI から、バケットとキーの大文字小文字、接頭辞、拡張子まで控える。配置担当が持つアップロード結果や配置台帳と照合する。権限を持つ S3 管理担当の確認箇所は S3 のオブジェクト一覧・メタデータ、配置先リージョン、公開時のアクセス条件。Greengrass では公開応答の ARN と `status`・エラーを確認する。 |
| デバイスへの取得エラー | Greengrass のデプロイ結果と、A9E の Greengrass ルート下の `logs/greengrass.log`（Linux の既定例は `/greengrass/v2/logs/greengrass.log`）で、対象バージョン、エラー段階、URI、記録があれば応答コードやリクエスト ID を突合する。IoT の認証情報を取得できない場合は証明書・接続、`iotRoleAlias` の設定と引き受け先を確認する。S3 まで到達した場合は、ロールのポリシー、対象オブジェクト ARN、バケットポリシーの条件・拒否を管理側で照合する。 |
| 取得後に不一致 | 作成時の `Digest` と取得後の検証結果を確認し、同じ URI の内容が差し替わっていないか配置記録と照合する。成果物を更新する場合はキーとコンポーネントを新バージョンにそろえる。 |
| 展開後に読めない | コンポーネントのログと展開先で、ZIP 内の相対パス、展開フォルダ名、レシピ変数、実行ユーザー、ファイルと親ディレクトリの権限を照合する。ホストとコンテナをまたぐ設計では見えているマウントと実行ユーザーも確認する。 |

汎用バケットの `HeadObject` や `GetObject` では、対象キーが存在しない場合、呼び出し主体に `s3:ListBucket` があれば通常 `404 Not Found`、なければ `403 Forbidden` になります。実際の権限不足も `403` になり得ます。`HeadObject` のエラーは一般化されたため、応答だけから正確な例外を特定できません。Core のログではまずエラーを返した処理・サービスを特定し、S3 の応答に該当する場合も `403` だけでキーの存在や拒否理由を断定せず、配置担当の証跡とロール・バケットの評価を照合します。[HeadObject][s3-head] ｜ [GetObject][s3-get] ｜ [Greengrass のトラブルシューティング][troubleshooting] ｜ [Greengrass のログ][logs]

証明書・ロールエイリアスでつまずいた場合は [証明書の交換・失効](../security/certificate-management.md#証明書の交換無効化失効) と [コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可)、マニフェストの照合や実行方法は [レシピとライフサイクル](recipe-lifecycle.md#マニフェスト) を参照してください。

### 資料からは確定できない A9E 固有の条件

実機の型番、ABOS・Greengrass の採用版、Nucleus / Nucleus Lite の選定、Core と読み取りプロセスのホスト・コンテナ境界、実行ユーザー・マウント、ルートとログの実パス、展開に必要な容量、再起動や OS 更新をまたぐ永続化は採用構成によります。A9E 製品マニュアル v1.18.0 の §3.3.1（p. 107）と §6.9.4（pp. 402–412）はホストとコンテナの境界を判断する資料です。[ホスト OS とコンテナの役割](../../../a9e/os/abos.md#ホスト-os-とコンテナの役割) ｜ [コンテナ起動設定](../../../a9e/software/containers.md#起動設定) ｜ [A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [ランタイム選定](../fundamentals/runtime-selection.md)

確認は保存文書と合成入力のローカル検証までです。実機でのファイル権限や展開先、IoT 接続、AWS 側の配置・オブジェクトの存在、IAM の実効権限、取得時の応答とログ、コンポーネント作成・デプロイは未実施です。

## 原典との対応表

| 印刷ページ | 照合した構成と内容 | 収録先 |
| --- | --- | --- |
| [1468](../../../../greengrass-v2-developer-guide.pdf#page=1492) | 公開節見出し、ビルド完了後の公開とデプロイ、GDK / シェルの選択。 | [公開](#コアデバイスにデプロイするコンポーネントをパブリッシュ) |
| [1469](../../../../greengrass-v2-developer-guide.pdf#page=1493) | CloudFormation の参照、二つの小節、GDK の役割・バケット名・既定動作・v1.1.0、重要、手順 1–2。 | [公開](#コアデバイスにデプロイするコンポーネントをパブリッシュ)、[GDK CLI](#コンポーネントをパブリッシュgdk-cli) |
| [1470](../../../../greengrass-v2-developer-guide.pdf#page=1494) | ビルド例、手順 3、ダイジェスト注記、`NEXT_PATCH`、公開例と出力・案内、シェル小節の概要 1–2。 | [GDK CLI](#コンポーネントをパブリッシュgdk-cli)、[シェル](#コンポーネントをパブリッシュシェルコマンド) |
| [1471](../../../../greengrass-v2-developer-guide.pdf#page=1495) | 概要 3、版の一意性と編集不可の注記、実行元、手順 1・セマンティックバージョンの注記、手順 2a・キー命名のヒント。 | [シェル](#コンポーネントをパブリッシュシェルコマンド) |
| [1472](../../../../greengrass-v2-developer-guide.pdf#page=1496) | 手順 2a の `aws s3 cp` 例、単一パート・SHA-256・2 GB と 5GB・`s3:GetObjectAttributes` のヒント、初回のロール許可の重要事項。 | [シェル](#コンポーネントをパブリッシュシェルコマンド) |
| [1473](../../../../greengrass-v2-developer-guide.pdf#page=1497) | 手順 2b–c、URI、JSON レシピ断片、ZIP の注記。 | [シェル](#コンポーネントをパブリッシュシェルコマンド) |
| [1474–1475](../../../../greengrass-v2-developer-guide.pdf#page=1498) | YAML 断片、ZIP とレシピ変数の注記、レシピ参照、手順 3 の作成例と ARN、ダイジェスト注記、手順 4 の状態確認例・`DEPLOYABLE`。 | [シェル](#コンポーネントをパブリッシュシェルコマンド) |
| [1503–1504](../../../../greengrass-v2-developer-guide.pdf#page=1527) | レシピリファレンスの開始位置、導入と各トピックへの案内。 | [レシピリファレンス](recipe-lifecycle.md#レシピリファレンス) |
| [1523](../../../../greengrass-v2-developer-guide.pdf#page=1547) | `Artifacts` 見出し、任意・形式・ダウンロード、通常ファイルとアーカイブの URI・変数例、ローカル開発の注記と例。 | [定義](#レシピのアーティファクト定義) |
| [1524–1525](../../../../greengrass-v2-developer-guide.pdf#page=1548) | `Uri` の例外とファイル名制約、`Unarchive` の選択肢・既定、`Permission` の各条件と書き込み不可の注記、展開時のファイル・フォルダの権限、`Read` と `Execute` の選択肢・既定、`Digest` 冒頭。 | [定義](#レシピのアーティファクト定義) |
| [1526](../../../../greengrass-v2-developer-guide.pdf#page=1550) | `Digest` の検証失敗・入力値置換、`Algorithm` の用途と入力値置換。 | [定義](#レシピのアーティファクト定義) |
| [1529–1530](../../../../greengrass-v2-developer-guide.pdf#page=1553) | 二つのパス変数のルート、展開名と ZIP 例、読み取り専用・コピー、依存先の権限、変数引数の既定と直接依存の制約。 | [パス変数](#アーティファクトのパスを参照するレシピ変数) |
| [1535–1536](../../../../greengrass-v2-developer-guide.pdf#page=1559) | 複数のフィールドを指定するレシピ例の JSON・YAML にある成果物定義と ZIP の指定。 | [完全なレシピ例](recipe-lifecycle.md#複数のフィールドを指定するコンポーネントレシピ) |
| [2179–2181](../../../../greengrass-v2-developer-guide.pdf#page=2203) | 取得権限の見出しと説明、手順 1 と JSON、手順 2 の 3 シェルと ARN、手順 3 の 3 シェルと成功時の説明。 | [取得権限](#原典のポリシー例)、[各シェルのコマンド](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限) |

## 原典との差分

- **表示の調整。** PDF の改ページ、長い URI やコマンド内の折り返しを解消し、JSON の空白・字下げを調整しました。箇条書きだった選択肢を Markdown 表に移し、注記・重要・ヒントのアイコンは種類が分かるラベルにしました。対象の原典箇所に独立した表・表脚注、警告区分の注意書き、構成図・フロー図・状態遷移図はありません。
- **原典内の表記差。** 公開節 pp. 1473–1474 の例は `URI`、レシピ形式 p. 1524 と完全なレシピ例 pp. 1535–1536 は `Uri` を使います。そのまま示し、架空のレシピは形式の定義に合わせています。公開節 p. 1469 の日本語 PDF で欠けている `gdk-config.json` の項目名 `bucket` と `region` は AWS 英語公開版と照合して補いました。p. 1474 の手順 3 のコンソールへの言及と CLI 例は両方収録しています。[公開手順の英語版](https://docs.aws.amazon.com/greengrass/v2/developerguide/publish-components.html)
- **断片と構文確認。** pp. 1473–1474 の例には元の省略記号（`...`）が含まれるため、テキストのコードブロックで表示します。ローカル検証では省略箇所を合成レシピのフィールドとライフサイクルで補い、アーティファクトのキーと値を保持して JSON・YAML として解析しました。架空の A9E レシピは独自の例です。
- **認証値と再掲。** 収録した範囲に AWS 認証情報の値を持つ例はありません。例のバケット名、IAM ポリシー ARN のアカウント番号などは識別子です。認証値を置き換える限定例外は適用していません。AWS 文書・例の適用ライセンスは [出典と収録範囲](#出典と収録範囲) に記載しています。A9E 製品マニュアルの図・文面は引用せず、要点と節・ページへの参照を掲載しています。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[publish]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/publish-components.html
[recipe]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html
[role]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-service-role.html
[deploy]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html
[troubleshooting]: https://docs.aws.amazon.com/greengrass/v2/developerguide/troubleshooting.html
[logs]: https://docs.aws.amazon.com/greengrass/v2/developerguide/monitor-logs.html
[s3-actions]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-with-s3-policy-actions.html
[s3-resources]: https://docs.aws.amazon.com/service-authorization/latest/reference/list_s3.html
[s3-access]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-overview.html
[s3-head]: https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html
[s3-get]: https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html
