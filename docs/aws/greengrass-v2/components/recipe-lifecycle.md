# Greengrass V2 コンポーネントのレシピとライフサイクル

レシピを読むときは、コアデバイスが最初に一致するマニフェストを特定し、そのマニフェストが使うライフサイクルを選び、各処理の実行条件と完了の判定を確認します。

## 出典と収録範囲

AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）の保存版を基準にしています。本文ページは印刷番号で、リンクの `#page=` は PDF 内の物理ページです。

| 原典の章・節 | 本文ページと境界 |
| --- | --- |
| コンポーネント › コンポーネントを開発する › コンポーネントライフサイクル | [p. 1451](../../../../greengrass-v2-developer-guide.pdf#page=1475) の同名見出しから `UNINSTALLED` の末尾まで。 |
| 同 › コンポーネントタイプ | [p. 1452](../../../../greengrass-v2-developer-guide.pdf#page=1476) の同名見出しから [p. 1453 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=1477) の注記まで。「AWS IoT Greengrass コンポーネントを作成する」の直前。 |
| コンポーネント › AWS IoT Greengrass コンポーネントレシピリファレンス | [p. 1503](../../../../greengrass-v2-developer-guide.pdf#page=1527) の同名見出しから [p. 1528](../../../../greengrass-v2-developer-guide.pdf#page=1552) の 3 番目のグローバルライフサイクル例の末尾まで。参照される「レシピ変数」（pp. 1528–1531）と「レシピの例」（pp. 1531–1536）も収録。末尾は [p. 1536](../../../../greengrass-v2-developer-guide.pdf#page=1560) の「コンポーネントの環境変数リファレンス」の直前。 |

AWS 公開文書に基づく日本語の改編部分は CC BY-SA 4.0 で提供します。AWS のレシピとコマンド例には MIT-0 が適用されます。AWS Site Terms に従い、AWS による別のライセンス指定がある素材にはその条件が適用されます。本文は独自の日本語で組み直し、項目を Markdown の表と見出しへ移しました。例のページ境界、外側の字下げ、折り返しは表示上の調整です。技術上の読み分けは [原典との差分と補足](#原典との差分と補足) に記録しています。[AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html) ｜ [AWS 公開版のコンポーネント開発][develop] ｜ [AWS 公開版のレシピリファレンス][recipe]

[レシピと成果物を準備する基本手順](develop-and-publish.md#aws-iot-greengrass-コンポーネントを作成する) も参照してください。

## コンポーネントライフサイクル

原典「コンポーネントライフサイクル」、本文 p. 1451。Core ソフトウェアはライフサイクルの各段階に定義されたスクリプトや動作指定を使って、コンポーネントをインストールし実行します。たとえばインストール時には `install` を実行します。

| コアデバイス上の状態 | 意味と対応する処理 |
| --- | --- |
| `NEW` | レシピとアーティファクトが読み込まれ、インストールは未実施。ここから `install` を実行する。 |
| `INSTALLED` | インストール済み。`install` の成功後に入る。 |
| `STARTING` | `startup` で起動中。起動が成功すると `RUNNING` へ進む。 |
| `RUNNING` | `run` の実行時、または `startup` からのバックグラウンドプロセスが稼働している状態。準備完了の通知条件は [処理の順序と結果](#処理の順序と結果) を参照。 |
| `FINISHED` | 正常に実行し、完了した。 |
| `STOPPING` | 停止中。`shutdown` を実行する段階。レシピ形式の説明では先に `STOPPING` に入り、その後で `shutdown` を実行する。 |
| `ERRORED` | エラーが発生した。定義済みの `recover` を実行し、再起動によって通常動作への復帰を試みる。正常に実行できずに 3 回この状態に入ると `BROKEN` になる。 |
| `BROKEN` | 繰り返しエラーが発生し、自動回復できない。修復にはコンポーネントの再デプロイが必要。 |
| `UNINSTALLING` | デプロイがコンポーネントを削除する際、完全な削除に先立ち `uninstall` を実行している。バージョンアップグレード時は適用されない。 |
| `UNINSTALLED` | アンインストールの段階を終え、デバイスから削除済み。 |

## コンポーネントタイプ

原典「コンポーネントタイプ」、本文 pp. 1452–1453 冒頭。タイプによって Core ソフトウェアでの実行方法が決まります。レシピ形式の `ComponentType` と `ComponentSource` の記述（pp. 1507–1508）も対応づけています。

| タイプ | 実行方法と適用条件 |
| --- | --- |
| Nucleus（`aws.greengrass.nucleus`） | Core ソフトウェアに最低限必要な機能を提供する Nucleus 自体に使用する。カスタムレシピでの指定は非推奨。[Greengrass nucleus][nucleus] |
| プラグイン（`aws.greengrass.plugin`） | Java 版 Nucleus と同じ JVM、同じログファイルを使用する。Nucleus と直接連携する AWS 提供の Java コンポーネント向けであり、カスタムレシピでの指定は非推奨。プラグインのデプロイや再起動（デバイス上のバージョン変更を含む）に伴って Nucleus が再起動する。プラグインのインストールと実行には Nucleus をシステムサービスとして構成する必要がある。[システムサービス](../core-device/service-and-persistence.md#greengrass-nucleus-をシステムサービスとして設定する) ｜ [ログのモニタリング][logs] ｜ [AWS 提供コンポーネント][aws-components] |
| ジェネリック（`aws.greengrass.generic`） | ライフサイクルを定義すると Nucleus がスクリプトを実行する。コマンドの実行やアーティファクトの提供に使う。レシピから作るカスタムコンポーネントの既定値。 |
| Lambda（`aws.greengrass.lambda`） | Lambda ランチャーを介して Lambda 関数を実行する。Lambda 関数から作成した場合の既定値。`ComponentSource` が関数の ARN を表す。作成時に AWS が設定するため、タイプやソースをレシピで指定することは非推奨。[Lambda ランチャー][lambda-launcher] ｜ [Lambda 関数の実行][lambda] |

**注記（pp. 1453、1507）** AWS IoT Greengrass がコンポーネント作成時にタイプを設定します。レシピで `ComponentType` を指定することは推奨されません。

## レシピリファレンス

原典の導入、本文 pp. 1503–1504。レシピにコンポーネントの詳細、依存関係、アーティファクト、インストール・実行・終了などのライフサイクルコマンドを記述します。Core ソフトウェアはライフサイクルから処理を決め、AWS IoT Greengrass サービスはデプロイ先に必要な依存関係とアーティファクトをレシピから特定します。複数の環境に対応させたり、適合するマニフェストがない環境でのインストールを防いだりできます。プラットフォームとライフサイクルの対応は [マニフェスト](#マニフェスト) と [ライフサイクルの選択](#ライフサイクルの選択) を参照してください。

原典のトピックは [レシピの検証](#レシピの検証)、[レシピの形式](#レシピの形式)、[レシピ変数](#レシピ変数)、[レシピの例](#レシピの例) です。例は JSON と YAML の両方を掲載します。

コンポーネントバージョン、依存先の制約とデプロイ時の解決は [バージョン・依存関係・対象プラットフォーム](versions-and-platforms.md#バージョンと依存関係の指定) を参照してください。

### レシピの検証

本文 p. 1504。コンポーネントバージョンの作成時、サービスが JSON／YAML レシピの形式と、カンマ・中括弧・フィールドの欠落などの一般的な誤りを確認します。レシピ検証エラーが出た場合はこれらを点検し、必要なフィールドを [レシピの形式](#レシピの形式) と照合します。

### レシピの形式

本文 pp. 1505–1528 の例末尾。JSON と YAML に共通の階層を使用します。

#### 共通構造

| トップレベルおよび配下の項目 | 必須性 | 内容 | 本文ページ |
| --- | --- | --- | --- |
| `RecipeFormatVersion` | 必須 | レシピのテンプレート版。指定値は `2020-01-25`。 | 1505 |
| `ComponentName` | 必須 | AWS アカウントとリージョンの組ごとに一意のコンポーネント名。 | 1505 |
| `ComponentVersion` | 必須 | `major.minor.patch` のセマンティックバージョン。各数は最大 `999999`。たとえば `1.0.0` は最初のメジャーリリース。[Semantic Versioning][semver] | 1505–1506 |
| `ComponentDescription` | 任意 | コンポーネントの説明。 | 1506 |
| `ComponentPublisher` | 必須 | 発行者または作成者。 | 1506 |
| `ComponentConfiguration` | 任意 | 入れ子のパラメータや構造を含められる設定オブジェクト。既定の設定を定義し、デプロイ時にコンポーネントへ渡す設定オブジェクトを指定できる。 | 1506 |
| ↳ `DefaultConfiguration` | 条件付き | `ComponentConfiguration` 内で既定の設定とその構造を定義するオブジェクト。 | 1506 |
| `ComponentDependencies` | 任意 | 依存先のコンポーネント名をキーとする辞書。インストール時は依存先もインストールし、起動時は依存先の開始を待つ。 | 1507 |
| ↳ `VersionRequirement` | 条件付き | 依存先を定義する場合に指定する npm 形式の SemVer 制約。単一バージョンや範囲を記述できる。[npm セマンティックバージョン計算ツール][npm-semver] | 1507 |
| ↳ `DependencyType` | 任意 | `SOFT` は依存先の状態が変わっても再起動しない。`HARD` は状態の変化で再起動する。既定は `HARD`。 | 1507 |
| `ComponentType` | 任意 | 作成時に AWS が設定するタイプ。値と既定は [コンポーネントタイプ](#コンポーネントタイプ) を参照。 | 1507–1508 |
| `ComponentSource` | 任意 | 実行する Lambda 関数の ARN。Lambda 関数からコンポーネントを作成する際に AWS が設定する。手動指定は非推奨。 | 1508 |
| `Manifests` | 必須 | プラットフォームごとの要件、ライフサイクル、パラメータを定義するオブジェクトの順序付きリスト。 | 1508–1509 |
| `Lifecycle` | 任意 | マニフェスト外に置くグローバルライフサイクル。選ばれたマニフェストに `Lifecycle` がない場合に使用する。 | 1526–1528 |

**ヒント（p. 1505）** 組織内での名前衝突を避けるには逆ドメイン形式を使えます。たとえば `example.com` を所有する組織の太陽エネルギープロジェクトでは `com.example.solar.HelloWorld` とします。`aws.greengrass` は AWS 公開コンポーネントが使う接頭辞です。同名のコンポーネントは公開版に優先し、公開版を依存先とするコンポーネントにも自作版が配布されます。動作を上書きできる一方、意図しない衝突で依存元を壊すおそれがあります。

**注記（p. 1506）** 設定値は JSON で扱われます。JSON の数値型は整数と浮動小数点数を分けないため、設定値が浮動小数点数に変換されることがあります。必要な型を維持するには、数値を文字列として定義し、コンポーネント側で目的の整数型または浮動小数点型に変換します。

#### マニフェスト

本文 pp. 1508–1511、1522–1526。要件がすべて一致した最初のマニフェストを採用するため、厳しい条件を先に置きます。全プラットフォーム用（`Platform` 省略）のマニフェストを設ける場合は最後に置きます。

**重要（pp. 1504、1509）** 一致するマニフェストが一つもない場合、コンポーネントはインストールされず、デプロイは失敗します。

| マニフェスト内の項目 | 必須性 | 意味 |
| --- | --- | --- |
| `Name` | 任意 | 対象プラットフォームを示す表示名。省略時は AWS が `os` と `architecture` から生成する。 |
| `Platform` | 任意 | 属性と照合値の組。省略時は全プラットフォームに一致。 |
| `Lifecycle` | 任意 | 一致したプラットフォームでインストールや実行に使うオブジェクトまたは文字列。定義した場合はそのマニフェストの対象にだけ適用する（p. 1511 の注記）。 |
| `Selections` | 任意 | マニフェストの `Lifecycle` を省略した場合に、グローバルライフサイクルのサブセクションを選ぶキーのリスト。任意の深さに置いた選択キーと照合する（p. 1522 の重要事項、p. 1523 の `all`）。 |
| `Artifacts` | 任意 | 対象プラットフォームで使うバイナリ成果物のリスト。[アーティファクト項目](#アーティファクト項目) を参照。 |

Core ソフトウェアは `os` と `architecture` を常に定義し、追加属性も定義する場合があります。Java 版 Nucleus のデプロイ時には設定の `platformOverride` で独自属性を与えられます。[Nucleus のプラットフォーム上書き設定][platform-overrides]

| `Platform` のキー | 適用条件・値（pp. 1509–1511） |
| --- | --- |
| `runtime` | 条件付き。Lite を明示する値は `aws_nucleus_lite`。このフィールドで複数のマニフェストを定義するときに使える値は `aws_nucleus_lite` と `*` のみ。クラシック（Java 版）を対象にするマニフェストではフィールドを省略する。特定の Lite 向けを先に評価することで、後続の省略指定が広く一致する場合にも Lite 向けを優先できる。 |
| `os` | 任意。代表値は `linux`、`windows`、`darwin`（macOS）。 |
| `architecture` | 任意。代表値は `amd64`、`arm`、`aarch64`、`x86`。 |
| `architecture.detail` | 任意。原典の代表値は `arm61`、`arm71`、`arm81`。 |
| 任意の `key` | 任意。キーを独自属性名に置き換え、Nucleus の構成で与えた値と照合する。 |

`runtime` 固有の値制約を踏まえたうえで、各属性の照合には次の形式を使用します。

| 値の形式 | 照合条件 |
| --- | --- |
| 完全一致（例 `linux`、`windows`） | 値は文字または数字で始まり、同じ値に一致する。 |
| `*` | 任意の値に一致。属性値が存在しない場合も一致する。 |
| Java 形式の正規表現（例 `/windows\|linux/`） | 先頭と末尾を `/` で囲む。`/.+/` は原典が空でない値に一致させる例として示す式。 |

**ヒント（p. 1511）** 独自属性にも逆ドメイン形式を使うと組織内の衝突を避けられます。たとえば `example.com` の無線プロジェクトで `com.example.radio.RadioModule` を登録し、無線モジュールごとにマニフェストを分ければ、各ハードウェアに必要なアーティファクトだけを配布できます。

[マニフェストとプラットフォーム照合](versions-and-platforms.md#マニフェストとプラットフォーム照合) ではレシピ例を比較し、[A9E と別の Linux 機への配布例](versions-and-platforms.md#a9e-と別の-linux-機へ同じレシピを配布する) では選択順を合成入力で確認できます。

#### アーティファクト項目

S3 への配置、公開時のダイジェスト、デバイスの取得権限と展開後の確認は [成果物の S3 配置と取得権限](artifacts.md) を参照してください。

本文 pp. 1523–1526。コードやイメージなどはデプロイ時にコアデバイス上のフォルダへ取得され、アーカイブは指定に応じて取得後に展開されます。レシピ内の通常ファイルの例は `s3://amzn-s3-demo-bucket/path/to/my_script.py` と `{artifacts:path}/my_script.py`、展開後の例は `s3://amzn-s3-demo-bucket/path/to/my_archive.zip` と `{artifacts:decompressedPath}/my_archive/my_script.py` です。

**注記（p. 1523）** ローカル開発で実際の URI が未定の場合、`Unarchive` のテストにはアーカイブのファイル名と URI 末尾を一致させます。予定している URI やプレースホルダーを使えます。たとえば `my_archive.zip` に対して `s3://amzn-s3-demo-bucket/my_archive.zip` を指定します。

| `Artifacts` の各要素 | 必須性・既定 | 意味 |
| --- | --- | --- |
| `Uri` | 要素内で必須 | S3 上の URI。デバイスに存在しなければインストール時に取得する。ファイル名は同一マニフェスト内で一意。 |
| `Unarchive` | 任意、`NONE` | `NONE` は展開せず `{artifacts:path}` のフォルダに配置。`ZIP` は `{artifacts:decompressedPath}` の配下に拡張子を除いたアーカイブ名のフォルダを作り展開する。 |
| `Permission` | 任意 | 読み取りと実行を指定。書き込みが必要なら別の場所にコピーするか、新しいアーティファクトを発行してデプロイする。アーカイブから取り出したファイルに指定した権限が適用され、展開先のフォルダは `Read`、`Execute` ともに `ALL`。展開された個別ファイルの権限は `install` で設定できる（p. 1524 の注記と pp. 1524–1525 の本文）。 |
| ↳ `Read` | 任意、`OWNER` | `NONE` は読み取り不可、`OWNER` はコンポーネントに設定した実行ユーザー、`ALL` は全ユーザー。他のコンポーネントから読み取る場合は `ALL`。 |
| ↳ `Execute` | 任意、`NONE` | `NONE` は実行不可、`OWNER` はコンポーネントに設定した実行ユーザー、`ALL` は全ユーザー。実行権限は読み取り権限を伴う。たとえば `ALL` は全ユーザーが読み取りと実行を行える。 |
| `Digest` | 読み取り専用 | 作成時に AWS が計算する暗号学的ハッシュ。Nucleus がデプロイ時に取得物のハッシュと照合してからインストールする。不一致ならデプロイ失敗。指定値は作成時に AWS が置換する。 |
| `Algorithm` | 読み取り専用 | AWS が `Digest` の計算に用いるアルゴリズム。指定値は作成時に AWS が置換する。 |

#### ライフサイクルの選択

本文 pp. 1503–1504、1511、1522–1523、1526–1528。マニフェスト内の定義に加え、レシピの直下に全プラットフォームで利用できるグローバル定義を置けます。グローバルの各サブセクションは文字列の選択キーで識別でき、キーは任意の階層に置けます。

1. 先頭から照合し、最初に一致するマニフェストを採用します。不一致ならデプロイ失敗です。
2. 選んだマニフェストに `Lifecycle` がある場合、その定義を採用します。グローバル側とは合成しません。
3. マニフェストに `Lifecycle` がない場合に限りグローバルを参照します。マニフェストに `Selections` があればそれに対応するセクションを選び、省略時は `all` を使用します。`all` はグローバルで選択キーを設けなかった箇所に対応する既定キーです。グローバル側での明示は任意です。

**ヒント（p. 1527）** `Script` などのライフサイクル設定キーと衝突しないよう、選択キーは小文字で付けます。処理の識別子は掲載例に従い `install` などの綴りを使います。

```mermaid
flowchart TD
    scan["Manifests を先頭から照合"] --> match{"一致するマニフェストがあるか"}
    match -->|いいえ| fail["インストールせずデプロイ失敗"]
    match -->|はい| local{"最初の一致に Lifecycle があるか"}
    local -->|はい| useLocal["マニフェストの Lifecycle を採用"]
    local -->|いいえ| global{"グローバル Lifecycle があるか"}
    global -->|いいえ| none["採用するレシピ定義なし"]
    global -->|はい| select{"Selections の指定があるか"}
    select -->|はい| keys["対応するセクションを採用"]
    select -->|いいえ| defaultKey["既定の all で選択"]
```

*補足図「マニフェストとライフサイクルの選択」。本文 pp. 1503–1504、1508–1509、1522–1523、1526 の文章から作図。*

#### ライフサイクルの共通項目

本文 pp. 1511–1522、1526。マニフェストの `Lifecycle` はオブジェクトまたは文字列、トップレベルの `Lifecycle` はオブジェクトです。下表の処理はすべて任意で、処理を文字列で書く場合はその文字列がスクリプトになります。オブジェクト形式では処理ごとに以下の項目を使います。同じオプションの記述が原典に複数回現れる箇所は [原典対応表](#原典対応表) で対応づけています。

| 項目 | 必須性と適用 | 意味 |
| --- | --- | --- |
| `Lifecycle.Setenv` | 任意、全スクリプト共通 | スクリプトに渡す環境変数の辞書。 |
| `Script` | 条件付き、処理のスクリプトをオブジェクトで指定する場合 | 実行するスクリプト。`bootstrap` の終了コードは再起動の指示も兼ねる。 |
| `RequiresPrivilege` | 任意、7 処理共通。既定 `false`。 | `true` の場合は当該コンポーネントの設定ユーザーの代わりに Nucleus の実行ユーザーで動作する。Nucleus が root ならスクリプトも root 権限で動く。 |
| `Skipif`／例の `SkipIf` | 任意、`install`、`run`、`startup`、`shutdown`、`uninstall`、`recover`。 | `onpath runnable` は実行ファイルがシステムパス上にあると真。例は `onpath python3`。`exists file` はファイルがあると真。例は `exists /tmp/my-configuration.db`。真なら該当スクリプトを省略する。 |
| `Timeout` | 任意、7 処理共通。単位と既定は下表。 | スクリプト実行の上限を秒で指定。超過すると Core ソフトウェアがプロセスを終了する。 |
| 処理内の `Setenv` | 任意、7 処理共通 | そのスクリプトの環境変数。同じキーの `Lifecycle.Setenv` を上書きする。 |
| `BootstrapOnRollback` | 任意、`bootstrap` のみ。既定 `false`。 | `true` にすると失敗後のロールバックデプロイで以前の `bootstrap` を再実行する。対象は失敗したデプロイで `bootstrap` を完了したか実行を試みたコンポーネントだけ。Nucleus v2.12.0 以降（p. 1521 の注記）。 |

#### 処理の順序と結果

本文 pp. 1512–1522。処理名はレシピのキー、状態名はコンポーネントの状態です。`IN_PROGRESS` はデプロイの状態です。

| 処理 | 実行条件と順序 | 結果・判断点 | 既定の Timeout | 本文ページ |
| --- | --- | --- | --- | --- |
| `bootstrap` | 初回デプロイ、バージョン変更、または設定更新によりスクリプトが変化した場合に `install` の前に実行する。 | Core やデバイスの再起動を伴う変更向け。全対象の `bootstrap` の完了後に Core が再起動する。終了コード、失敗時のロールバックは下記。 | 120 秒 | 1520–1522 |
| `install` | インストール時と Core ソフトウェアが起動するたびに実行する。 | スクリプトが正常終了すると `INSTALLED`。再起動を要しない更新や依存関係の導入にも使用する。 | 120 秒 | 1512–1513、1520 |
| `run` | コンポーネントの起動時。実行開始時に `RUNNING` になり、依存元が起動できる。 | 正常終了で `STOPPING` へ進み、定義済みの `shutdown` を実行し、省略時は `FINISHED` へ進む。起動直後からデプロイ完了を報告できるため、直後にスクリプトが失敗してもデプロイは成功になり得る。 | タイムアウトなし | 1513–1514 |
| `startup` | コンポーネントの起動時に `STARTING` に入り、バックグラウンドサービスなどを起動する。例は `/etc/init.d/mysqld start`。 | 成功コードで終了するか、長時間動作するスクリプトが `UpdateState` IPC で `RUNNING` を報告すると依存元を起動できる。エラーも `ERRORED` として報告できる。全コンポーネントの起動スクリプトが終了するか状態を報告するまでデプロイは `IN_PROGRESS`。 | 120 秒 | 1514–1516 |
| `shutdown` | `STOPPING` に入った後に実行する。`startup` や `run` が起動したプロセスを停止できる。バックグラウンド起動と組み合わせる場合の例は `/etc/init.d/mysqld stop`。 | 正常に完了すると `FINISHED`。 | 15 秒 | 1516–1517 |
| `uninstall` | デプロイでコンポーネントをデバイスから完全に削除するときに実行する。バージョンアップグレードでは実行しない。Nucleus v2.17.0 以降で実行される（p. 1518 の注記）。 | 開始時に `UNINSTALLING`。失敗またはタイムアウトしても削除は継続し、アンインストールの失敗でデプロイは失敗しない。削除後は `UNINSTALLED`。 | 120 秒 | 1517–1519 |
| `recover` | エラーにより `ERRORED` になった場合に実行する。 | 再起動による復帰を試みる。正常回復せずに 3 回 `ERRORED` になると `BROKEN`。復旧には再デプロイが必要。 | 60 秒 | 1519–1520、1451 |

**注記（pp. 1513、1515）** 選択したライフサイクルで定義できるのは `startup` または `run` のどちらか一方です。依存元が準備完了を待つサービスや、開始スクリプトの結果をデプロイの完了判定に反映したい場合は `startup` を選びます。[UpdateState IPC][update-state]

**注記（pp. 1520–1521）** OS やランタイムの更新など、Core ソフトウェアかコアデバイスの再起動が必要な処理は `bootstrap` に置きます。`bootstrap` を実行するデプロイが失敗した場合は障害処理ポリシーに関わらず以前の設定にロールバックします。`DO_NOTHING` でも同じです。[デプロイの作成][deployment]

**重要（p. 1521）** 再起動を可能にするには Core ソフトウェアをシステムサービスとして設定します。設定しない場合、Core ソフトウェアは再起動しません。[システムサービス](../core-device/service-and-persistence.md#greengrass-nucleus-をシステムサービスとして設定する)

| `bootstrap.Script` の終了コード（p. 1522） | 意味 |
| --- | --- |
| `0` | このスクリプトから Core ソフトウェアやデバイスの再起動を個別に要求しない。すべてのコンポーネントのブートストラップ完了後には Core ソフトウェアが再起動する。 |
| `100` | Core ソフトウェアの再起動を要求する。 |
| `101` | コアデバイスの再起動を要求する。 |
| `100`～`199` | 特別動作のための予約範囲。上記以外の予約コードの動作はここでは定義されていない。 |
| `0` と予約範囲以外 | スクリプトエラー。 |

#### 実行経路の補足図

```mermaid
flowchart TD
    prepare{"bootstrap の実行条件を満たすか"} -->|はい| bootstrap["bootstrap を実行"]
    bootstrap --> restart["全対象の bootstrap 後、Core 再起動"]
    restart --> newState(["NEW"])
    prepare -->|いいえ| newState
    newState -->|install が成功| installed(["INSTALLED"])
    installed -->|run を開始| running(["RUNNING"])
    installed -->|startup を開始| starting(["STARTING"])
    starting -->|成功終了または UpdateState で準備完了| running
    running -->|run が正常終了、または停止へ| stopping(["STOPPING"])
    stopping -->|shutdown の正常完了、または run 終了時に shutdown なし| finished(["FINISHED"])
    starting -.->|エラー| errored(["ERRORED"])
    running -.->|エラー| errored
    errored -->|定義済みの recover と再起動による復帰の試行| retry["起動を再試行"]
    errored -->|正常回復せず 3 回 ERRORED| broken(["BROKEN"])
    broken --> repair["修復には再デプロイ"]
    remove["デプロイで完全削除する場合"] -->|uninstall を開始| uninstalling(["UNINSTALLING"])
    uninstalling -->|正常完了・失敗・タイムアウト後に削除| uninstalled(["UNINSTALLED"])
```

*補足図「コンポーネントの主な処理と状態」。本文 p. 1451 と pp. 1512–1522 の文章から作図。角丸は状態、角のある箱は処理または操作。点線は図に示した起動・実行時のエラーの例。再試行先の内部状態や各処理の省略時の内部遷移は原典記述の範囲外。*

#### グローバルライフサイクルの例

原典「レシピの形式 › グローバル `Lifecycle`」、本文 pp. 1527–1528。AWS の YAML 断片（MIT-0）。`command1` などは説明用の記号です。`either onpath executable or exists file` は選択できる 2 種の式の説明で、実用例ではいずれか一つの式を設定します。

##### トップレベルの選択キー（p. 1527）

```yaml
Lifecycle:
  key1:
    install:
      SkipIf: either onpath executable or exists file
      Script: command1
  key2:
    install:
      Script: command2
  all:
    install:
       Script: command3
```

##### 末尾レベルの選択キー（p. 1527）

```yaml
Lifecycle:
  install:
    Script:
      key1: command1
      key2: command2
      all: command3
```

##### 複数レベルの選択キー（pp. 1527–1528）

```yaml
Lifecycle:
  key1:
    install:
       SkipIf: either onpath executable or exists file
       Script: command1
  key2:
    install:
       Script: command2
  all:
    install:
       Script:
            key3: command3
            key4: command4
            all: command5
```

### レシピ変数

原典「レシピ変数」、本文 pp. 1528–1531。現在のコンポーネントや Nucleus の情報を `{recipe_variable}` の形で参照でき、たとえば設定パラメータをライフサイクルのスクリプトに渡せます。使用箇所はライフサイクル定義、および Nucleus v2.6.0 以降で `interpolateComponentConfiguration` を `true` にしたときのコンポーネント設定定義（デプロイによる設定更新も含む）です。個々の変数の制約も適用されます。

| 変数 | 値、使用条件、例 |
| --- | --- |
| `{component_dependency_name:configuration:json_pointer}` | コンポーネントの設定値。**注記（p. 1528）** この変数を使えるのはコンポーネントのライフサイクル定義内。JSON Pointer は YAML レシピでも使い、先頭の `/` に続けて入れ子のキーを `/` 区切りで書く。リストのインデックスは数値をキーにする。値ノードは文字列化し、null 値は文字列 `null`、オブジェクトはシリアライズした JSON 文字列に置換する。存在しないノードでは置換しない。例は `{configuration:/Message}`、`{com.example.MyComponentDependency:configuration:/server/port}`。[JSON Pointer の仕様][json-pointer] |
| `{component_dependency_name:artifacts:path}` | インストール時にアーティファクトをコピーするルートフォルダ。実行するスクリプトなどを特定できる。読み取り専用のため、編集は `$PWD` や `.` などへコピーしてから行う。依存先のファイルは読み取りや実行に応じて `Read` または `Execute` が `ALL` である必要がある。 |
| `{component_dependency_name:artifacts:decompressedPath}` | インストール時に展開されたアーカイブのルートフォルダ。たとえば `models.zip` は `{artifacts:decompressedPath}/models` に展開される。実行するスクリプトなどを特定できる。読み取り専用のため編集は別の場所（`$PWD` または `.` など）へコピー後に行う。依存先からの読み取りや実行に応じて `Read` または `Execute` が `ALL` である必要がある。 |
| `{component_dependency_name:work:path}` | Nucleus v2.0.4 以降。コンポーネントの文脈での `$PWD` や `pwd` の出力に相当する作業パス。依存先とのファイル共有に利用でき、自コンポーネントと同じユーザー・グループで動くコンポーネントに読み書きが可能。 |
| `{kernel:rootPath}` | AWS IoT Greengrass Core のルートパス。 |
| `{iot:thingName}` | Nucleus v2.3.0 以降。コアデバイスの AWS IoT のモノ名。 |

接頭辞 `component_dependency_name:` は上表の先頭 4 種で任意です。省略すると自コンポーネントを参照し、指定できるのは直接の依存先だけです。

### レシピの例

原典「レシピの例」、本文 pp. 1531–1536。次の JSON と YAML は AWS 掲載例（MIT-0）です。Greengrass ソフトウェアカタログからはコミュニティ製コンポーネントを探し、ダウンロード・変更・デプロイしてアプリケーションに利用できます。[コミュニティコンポーネント][community]

#### Hello World コンポーネントレシピ

本文 pp. 1531–1533。入門チュートリアルで使う Python スクリプトのレシピ。既定の `Message` は `world` で、ライフサイクルコマンドが Python の引数に渡します。原典の説明は全プラットフォーム対応としていますが、例の照合条件は Linux と Windows です。[入門チュートリアル][getting-started]

**JSON**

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

**YAML**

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

#### Python ランタイムコンポーネントの例

本文 pp. 1533–1534。Python 3.7 を導入する 64 ビット Linux 向けの例です。コードが指定するアーキテクチャは `amd64` です。

**JSON**

```json
{
    "RecipeFormatVersion": "2020-01-25",
    "ComponentName": "com.example.PythonRuntime",
    "ComponentDescription": "Installs Python 3.7",
    "ComponentPublisher": "Amazon",
    "ComponentVersion": "3.7.0",
    "Manifests": [
      {
        "Platform": {
           "os": "linux",
           "architecture": "amd64"
        },
        "Lifecycle": {
           "install": "apt-get update\napt-get install python3.7"
        }
      }
    ]
}
```

**YAML**

```yaml
---
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.PythonRuntime
ComponentDescription: Installs Python 3.7
ComponentPublisher: Amazon
ComponentVersion: '3.7.0'
Manifests:
  - Platform:
      os: linux
      architecture: amd64
    Lifecycle:
      install: |
        apt-get update
        apt-get install python3.7
```

#### 複数のフィールドを指定するコンポーネントレシピ

本文 pp. 1534–1536。設定・依存関係・環境変数・アーティファクト・実行権限など、複数のレシピフィールドを組み合わせる例です。

**JSON**

```json
{
    "RecipeFormatVersion": "2020-01-25",
    "ComponentName": "com.example.FooService",
    "ComponentDescription": "Complete recipe for AWS IoT Greengrass components",
    "ComponentPublisher": "Amazon",
    "ComponentVersion": "1.0.0",
    "ComponentConfiguration": {
       "DefaultConfiguration": {
          "TestParam": "TestValue"
       }
    },
    "ComponentDependencies": {
       "BarService": {
          "VersionRequirement": "^1.1.0",
          "DependencyType": "SOFT"
       },
       "BazService": {
          "VersionRequirement": "^2.0.0"
       }
    },
    "Manifests": [
       {
          "Platform": {
                "os": "linux",
                "architecture": "amd64"
            },
            "Lifecycle": {
               "install": {
                  "Skipif": "onpath git",
                  "Script": "sudo apt-get install git"
               },
               "Setenv": {
                  "environment_variable1": "variable_value1",
                  "environment_variable2": "variable_value2"
               }
            },
            "Artifacts": [
               {
                  "Uri": "s3://amzn-s3-demo-bucket/hello_world.zip",
                  "Unarchive": "ZIP"
                },
                {
                    "Uri": "s3://amzn-s3-demo-bucket/hello_world_linux.py"
                }
            ]
        },
        {
            "Lifecycle": {
               "install": {
                 "Skipif": "onpath git",
                 "Script": "sudo apt-get install git",
                 "RequiresPrivilege": "true"
               }
            },
            "Artifacts": [
               {
                 "Uri": "s3://amzn-s3-demo-bucket/hello_world.py"
               }
            ]
        }
    ]
}
```

**YAML**

```yaml
---
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.FooService
ComponentDescription: Complete recipe for AWS IoT Greengrass components
ComponentPublisher: Amazon
ComponentVersion: 1.0.0
ComponentConfiguration:
  DefaultConfiguration:
    TestParam: TestValue
ComponentDependencies:
  BarService:
    VersionRequirement: ^1.1.0
    DependencyType: SOFT
  BazService:
    VersionRequirement: ^2.0.0
Manifests:
  - Platform:
      os: linux
      architecture: amd64
    Lifecycle:
      install:
        SkipIf: onpath git
        Script: sudo apt-get install git
      SetEnv:
        environment_variable1: variable_value1
        environment_variable2: variable_value2
    Artifacts:
      - Uri: 's3://amzn-s3-demo-bucket/hello_world.zip'
        Unarchive: ZIP
      - Uri: 's3://amzn-s3-demo-bucket/hello_world_linux.py'
  - Lifecycle:
      install:
        SkipIf: onpath git
        Script: sudo apt-get install git
        RequiresPrivilege: 'true'
    Artifacts:
      - Uri: 's3://amzn-s3-demo-bucket/hello_world.py'
```

#### 原典例を合成入力で読む

| 原典例 | 合成入力 | 採用される定義と処理 |
| --- | --- | --- |
| Hello World（pp. 1531–1533） | `os=linux`／`os=windows` | 順に 1 番目／2 番目。マニフェストの `run` が `python3 -u`／`py -3 -u` でスクリプトを起動し、既定の `world` を渡す。 |
| Hello World | `os=darwin` | 一致なし。インストールされず、デプロイは失敗する。 |
| PythonRuntime（pp. 1533–1534） | `os=linux`、`architecture=amd64` | 唯一のマニフェストの `install`。コマンドは `apt-get update` に続いて `apt-get install python3.7`。 |
| PythonRuntime | `os=linux`、`architecture=aarch64` | 一致なし。64 ビットであっても `amd64` の条件を満たさない。 |
| FooService（pp. 1534–1536） | `linux/amd64`、`PATH` に `git` あり | 2 件とも一致するが 1 番目を採用し、`install` の `onpath git` が真なのでスクリプトを省略する。 |
| FooService | `linux/aarch64`、`PATH` に `git` なし | 2 番目（`Platform` 指定なし）。`install` の条件は偽で、例では権限指定付きの Git インストールを実行する構造。実際に成功するにはシェル、パッケージ管理ツール、ユーザー権限などの条件を満たす必要がある。 |
| トップ／末尾レベルのグローバル例（p. 1527） | 選択済みマニフェストに `Lifecycle` がなく `Selections: [key2]` | どちらもグローバルの `install` が `command2` を選ぶ。 |
| 複数レベルのグローバル例（pp. 1527–1528） | 選択済みマニフェストに `Lifecycle` がなく `Selections` 未指定 | 既定の `all` を使用し、グローバルの `install` が `command5` を選ぶ。 |

## A9E 向け設計補足

A9E でセンサー値を扱うジェネリックコンポーネントを想定します。製品マニュアル v1.18.0 の仕様と起動例は Cortex-A35 を備えた A9E と `aarch64` の ABOS 環境を示します。ここでは `linux/aarch64` を設計上の合成入力とし、実際のマッチング値は採用する実行環境で確認します。ABOS はホストのサービス管理に OpenRC を使う手順と、Podman でアプリを分離する構成を記載しています。Lite の systemd 要件との照合には、Core を置く側の実行環境が必要です。製品資料の文章・図表は転載せず、構成判断に関係する事実を記述しています。[A9E の実行要件と製品マニュアルの節](../fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) ｜ [ABOS の構成](../../../a9e/os/abos.md#abos-の構成) ｜ [製品マニュアル §2.3 表 2.4、p. 50](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50) ｜ [§3.1.7.3、pp. 98–99](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=98) ｜ [アットマークテクノの Web サイト利用規約](https://www.atmark-techno.com/company/policy/terms)

次の合成例は FooService の先勝ちとグローバル例の選択キーを組み合わせたものです。AWS 例のコンポーネント名、属性、一致時の処理、依存関係と成果物を、合成用途の名前、属性、出力だけのスクリプトに置き換えています。標準出力の文字列で採用経路を判別できます。端末登録、成果物の取得、パッケージ導入を必要としません。構造の出典は本文 pp. 1508–1511、1526–1528、1534–1536 です。

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.a9e.RecipeSelection
ComponentVersion: '1.0.0'
ComponentPublisher: Example
Manifests:
  - Name: LiteLinuxArm64
    Platform:
      os: linux
      architecture: aarch64
      runtime: aws_nucleus_lite
    Lifecycle:
      run: printf '%s\n' lite-direct
  - Name: LinuxArm64
    Platform:
      os: linux
      architecture: aarch64
    Selections: [arm64]
  - Name: Fallback
Lifecycle:
  run:
    Script:
      arm64: printf '%s\n' arm64-global
      all: printf '%s\n' all-global
```

| 合成入力 | 選ぶマニフェスト | 選んだ `run` ／出力 |
| --- | --- | --- |
| Linux / aarch64 / Lite 属性あり（`aws_nucleus_lite`） | `LiteLinuxArm64` | マニフェスト内の定義 ／ `lite-direct` |
| Linux / aarch64 / `runtime` 属性なし（Java 版を想定） | `LinuxArm64` | グローバルの `arm64` ／ `arm64-global` |
| Linux / amd64 / `runtime` 属性なし（シェルが利用できる合成環境） | `Fallback` | `Selections` 省略によるグローバルの `all` ／ `all-global` |

実運用で未対応環境への配布を防ぐ場合は合成例の `Fallback` を外します。依存コンポーネントが観測データの受け付け開始を待つ場合、Java 版の候補では [`startup` と `UpdateState`](#処理の順序と結果) の組み合わせを評価します。保存版の Lite の制限事項には `UpdateState` が利用不可とあるため、同じ長時間スクリプトからの通知を前提にした設計は適用できません。Lite で準備完了待ちが必要なら、採用バージョンが対応する処理と、利用側で準備を判定する方法を確認します。[Lite の IPC 制限（本文 pp. 16–18）](../fundamentals/runtime-selection.md#greengrass-nucleus-lite-の現在の制限事項)

| 実環境で確定する項目 | 判断に使う根拠 |
| --- | --- |
| 採用する ABOS 版、ホスト／コンテナの配置、Core の種類と版、Core が報告するプラットフォーム属性、シェルと実行ユーザー、実行ファイルの `PATH` | 製品マニュアルの仕様および起動例、上記の実行要件、レシピ形式の `Platform`、`RequiresPrivilege`、`Skipif`（pp. 1509–1512）。 |
| 準備完了を誰が判定するか、依存元が起動できる条件 | レシピ形式の `run`／`startup`（pp. 1513–1516）と採用ランタイムの IPC 互換性。 |
| 再起動と削除の処理を採用できるか | `bootstrap` を使う際のサービス起動条件と `BootstrapOnRollback` の版条件（pp. 1520–1522）、`uninstall` の版条件（pp. 1517–1519）。Java 版での記載を Lite の機能保証には用いず、採用版の対応状況を確認する。 |

## 原典との差分と補足

- **表示上の編集。** 項目ごとの説明を表に再構成し、定型の処理オプションと反復例を一つの [共通項目表](#ライフサイクルの共通項目) にまとめました。コードのページまたぎと外側の字下げを除去しました。原典の JSON と YAML の引用符、キー表記、値はそれぞれ維持しています。
- **選択規則の読み分け（pp. 1503–1504、1511、1522、1526）。** p. 1503 の導入に、マニフェスト内のライフサイクルとグローバルの選択部分を併用するように読める一文があります。直後の箇条書きと各定義は、マニフェストに `Lifecycle` がない場合に限って参照するという条件で一致します。また p. 1503 ではプラットフォーム別の依存関係にも言及しますが、pp. 1507–1509 の項目定義では `ComponentDependencies` は共通構造にあり、マニフェスト配下には定義されていません。
- **表記と値（pp. 1512–1519、1527、1535–1536）。** 項目説明の `Skipif` に対し YAML 例は `SkipIf` を使い、FooService の環境変数のキーは JSON で `Setenv`、YAML で `SetEnv` です。FooService の `RequiresPrivilege` は両方の例で文字列。項目説明は `true`／`false` を指定するオプションとして扱います。原典例の構文を保ち、実機への適用時は採用版の検証に従います。
- **翻訳と例の意味（pp. 1510、1527、1529、1531–1534）。** p. 1510 の `/.+/` は空文字を除く例として解釈し、空白文字だけからなる値の除外条件には使いません。p. 1527 の大文字で始めるというヒントは `Script` などの設定キーの説明として扱います。p. 1529 の日本語 PDF で欠けたノード種別は、AWS 英語版が「ノード無し」の意味であることを明記しています。Hello World の「すべてのプラットフォーム」という説明は掲載コードの Linux と Windows に限定されることを記載しました。JSON のコマンドには `Message` の引用符がなく、YAML にはあります。PythonRuntime の対象はコードに従い Linux/amd64 としています。[AWS 英語版][recipe-en]
- **図と A9E の補足。** 収録対象に構成図、フロー図、状態遷移図、番号付き図はありません。Mermaid 2 点は本文から起こした補足図で、図の直下に独自の図題と根拠ページを記載しています。合成レシピ・比較表・A9E 向け判断は補足です。対象範囲に認証値を含む例や認証値の置換はありません。

## 原典対応表

本文ページ単位で、見出し、各段落、注意枠、列挙項目、既定値、コード例の収録先を示します。対象ページには原典表と脚注がありません。マニフェスト、権限、状態などの Markdown 表は原典の定義と列挙を再構成しています。

| 本文ページ | 原典の項目・段落・注記・例 | Markdown の収録先 |
| --- | --- | --- |
| 1451 | ライフサイクルの役割、`install` の例、10 状態（再試行 3 回とアップグレード時の除外を含む） | [コンポーネントライフサイクル](#コンポーネントライフサイクル)、[補足図](#実行経路の補足図) |
| 1452 | 実行タイプの役割、Nucleus、プラグイン（JVM・再起動・サービス・直接インターフェイス・ログ）、ジェネリック、Lambda | [コンポーネントタイプ](#コンポーネントタイプ) |
| 1453 冒頭 | タイプ自動設定の注記。「コンポーネントを作成する」の直前まで | [コンポーネントタイプ](#コンポーネントタイプ) |
| 1503 | レシピの内容と Core／サービスの役割、プラットフォーム別の適用、最初の一致、グローバルと `all`、優先規則 | [レシピリファレンス](#レシピリファレンス)、[選択](#ライフサイクルの選択)、[原典との差分](#原典との差分と補足) |
| 1504 | 選択キーの有無、重要事項（一致なしで失敗）、JSON／YAML、トピック 4 件、作成時の検証とエラー確認 | [選択](#ライフサイクルの選択)、[マニフェスト](#マニフェスト)、[レシピリファレンス](#レシピリファレンス)、[検証](#レシピの検証) |
| 1505 | 形式共通、`RecipeFormatVersion`、`ComponentName`、逆ドメインの例と接頭辞のヒント、`ComponentVersion` の上限 | [レシピの形式](#レシピの形式)、[共通構造](#共通構造) |
| 1506 | SemVer 注記、`ComponentDescription`、`ComponentPublisher`、`ComponentConfiguration`、`DefaultConfiguration`、JSON 数値型の注記 | [共通構造](#共通構造) |
| 1507 | `ComponentDependencies`、開始待ち、`VersionRequirement`、`DependencyType` の選択肢と既定、`ComponentType` の注記、ジェネリックと Lambda | [共通構造](#共通構造)、[コンポーネントタイプ](#コンポーネントタイプ) |
| 1508 | Lambda の続き、プラグイン／Nucleus の条件と非推奨、タイプの既定、`ComponentSource`、`Manifests` の順序 | [コンポーネントタイプ](#コンポーネントタイプ)、[共通構造](#共通構造)、[マニフェスト](#マニフェスト) |
| 1509 | 条件順、重要事項（一致なしで失敗）、`Name` 省略時、`Platform` 省略時、標準／カスタム属性、完全一致と `*` | [マニフェスト](#マニフェスト) |
| 1510 | Java 正規表現と例、`runtime` とクラシックでの省略、`os`、`architecture`、`architecture.detail`（`arm61`） | [マニフェスト](#マニフェスト)、[原典との差分](#原典との差分と補足) |
| 1511 | `arm71`／`arm81`、`key` と上書き設定、無線モジュールのヒントと例、マニフェストの `Lifecycle` の形式と注記 | [マニフェスト](#マニフェスト)、[選択](#ライフサイクルの選択) |
| 1512 | `Lifecycle.Setenv`、`install` の実行時期と成功、`Script`、`RequiresPrivilege` と既定、`Skipif` の 2 例 | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1513 | `install` の `Timeout`／`Setenv`、`run` の開始・成功・依存元・デプロイ判定、排他の注記、`Script` | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1514 | `run` の `RequiresPrivilege`、`Skipif` の 2 例、`Timeout` と既定、`Setenv`、`startup` の用途 | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1515 | `startup` の `UpdateState`、MySQL 開始例、依存元、デプロイ状態、排他の注記、`Script`、`RequiresPrivilege`、`Skipif` | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1516 | `startup` の `Skipif` 2 例、`Timeout` と既定、`Setenv`、`shutdown` の時期・MySQL 停止例・成功・`Script` | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1517 | `shutdown` の `RequiresPrivilege`、`Skipif` 2 例、`Timeout` と既定、`Setenv`、`uninstall` の削除条件 | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1518 | `uninstall` の対応版の注記、状態・失敗・タイムアウト、`Script`、`RequiresPrivilege`、`Skipif` の 2 例、`Timeout` | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1519 | `uninstall` の `Timeout` 既定と `Setenv`、`recover` の条件・回数・再デプロイ、`Script`、`RequiresPrivilege`、`Skipif` の 2 例 | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1520 | `recover` の `Timeout` と既定・`Setenv`、`bootstrap` の用途・`install` との使い分けの注記・3 条件・全処理後の再起動・失敗時の注記の始まり | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1521 | `DO_NOTHING` とロールバック、再起動のサービス条件の重要事項、`BootstrapOnRollback` の注記・条件・既定、`Script` | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果) |
| 1522 | 終了コード 0／100／101 と予約範囲、`RequiresPrivilege`、`Timeout` と既定、`Setenv`、`Selections` と重要事項 | [共通項目](#ライフサイクルの共通項目)、[処理](#処理の順序と結果)、[選択](#ライフサイクルの選択) |
| 1523 | `all`、`Artifacts`、通常ファイルと展開先の変数・URI 例、ローカルの URI 注記 | [選択](#ライフサイクルの選択)、[アーティファクト項目](#アーティファクト項目) |
| 1524 | `Uri`、`Unarchive` の値と既定、`Permission`、書き込み不可の注記、展開時の付与先 | [アーティファクト項目](#アーティファクト項目) |
| 1525 | 展開時の権限の続き、`Read` と `Execute` の値・既定・包含関係、`Digest` | [アーティファクト項目](#アーティファクト項目) |
| 1526 | `Digest` の続きと不一致、`Algorithm`、グローバル `Lifecycle` と注記、`all`、任意階層の選択 | [アーティファクト項目](#アーティファクト項目)、[選択](#ライフサイクルの選択) |
| 1527 | 選択キーの小文字ヒント、トップ／末尾／複数レベルの YAML 例 | [選択](#ライフサイクルの選択)、[グローバルライフサイクルの例](#グローバルライフサイクルの例) |
| 1528 | 複数レベルの例の続き、レシピ変数の使用箇所・構文・設定値・制約の注記・依存先引数 | [グローバルライフサイクルの例](#グローバルライフサイクルの例)、[レシピ変数](#レシピ変数) |
| 1529 | JSON Pointer の使い方・ノード種別・例、`artifacts:path` の場所・読み取り専用・依存先権限 | [レシピ変数](#レシピ変数)、[原典との差分](#原典との差分と補足) |
| 1530 | `artifacts:path` の引数、`artifacts:decompressedPath` の場所・名前・権限・引数、`work:path` の版条件・場所・用途 | [レシピ変数](#レシピ変数) |
| 1531 | `work:path` の権限・引数、`kernel:rootPath`、`iot:thingName` と対応版、レシピ例の導入・カタログ・3 トピック、Hello World の説明 | [レシピ変数](#レシピ変数)、[レシピの例](#レシピの例)、[Hello World](#hello-world-コンポーネントレシピ) |
| 1532 | Hello World の JSON と YAML 前半 | [Hello World](#hello-world-コンポーネントレシピ) |
| 1533 | Hello World の YAML 後半、PythonRuntime の説明・JSON・YAML の開始 | [Hello World](#hello-world-コンポーネントレシピ)、[PythonRuntime](#python-ランタイムコンポーネントの例) |
| 1534 | PythonRuntime の YAML、複数フィールド例の説明と JSON 前半 | [PythonRuntime](#python-ランタイムコンポーネントの例)、[複数フィールド例](#複数のフィールドを指定するコンポーネントレシピ) |
| 1535 | 複数フィールド例の JSON 後半と YAML の開始 | [複数フィールド例](#複数のフィールドを指定するコンポーネントレシピ) |
| 1536 前半 | 複数フィールド例の YAML 末尾。「コンポーネントの環境変数リファレンス」の直前まで | [複数フィールド例](#複数のフィールドを指定するコンポーネントレシピ) |

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2) ｜ [リポジトリの目次](../../../../README.md)

[develop]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-greengrass-components.html
[recipe]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html
[recipe-en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html
[nucleus]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html
[platform-overrides]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html
[logs]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/monitor-logs.html
[aws-components]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/public-components.html
[lambda-launcher]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/lambda-launcher-component.html
[lambda]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/run-lambda-functions.html
[update-state]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-component-lifecycle.html
[deployment]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[getting-started]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/getting-started.html
[community]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/community-components.html
[semver]: https://semver.org/
[npm-semver]: https://semver.npmjs.com/
[json-pointer]: https://www.rfc-editor.org/rfc/rfc6901
