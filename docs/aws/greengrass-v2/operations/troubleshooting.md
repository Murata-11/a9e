# Greengrass V2 の接続・認証・成果物取得・起動の障害切り分け

## 原典と収録範囲

同梱の [AWS IoT Greengrass デベロッパーガイド、バージョン 2][p2501] の章「トラブルシューティング AWS IoT Greengrass V2」（印刷 p. 2501 開始）を使用します。以下のページ番号は本文に印刷されたものです。PDF ページは印刷ページに 24 を加えた番号です。

| 原典の節・該当項目 | 印刷ページ | 収録先 |
| --- | --- | --- |
| AWS IoT Greengrass Core ソフトウェアとコンポーネントのログを表示する | [2501][p2501] | [ログを表示する](#ログを表示する) |
| AWS IoT Greengrass ソフトウェアの主な問題 | [2503–2515][p2503] | [起動・接続・実行ユーザー・認証](#aws-iot-greengrass-ソフトウェアの主な問題) |
| AWS IoT Greengrass クラウドの問題 | [2515–2517][p2515] | [公開・デプロイ API](#aws-iot-greengrass-クラウドの問題) |
| コアデバイスデプロイの問題 | [2517–2528][p2517] | [全 11 項目と S3 の内訳](#コアデバイスデプロイの問題) |
| コアデバイスコンポーネントの問題 › 実行ユーザーの PATH と Python ログ | [2529][p2529]、[2530][p2530] | [実行ユーザーの PATH](#実行ユーザーの-path-でコマンドが見つからない)、[Python のログ出力](#python-の出力がコンポーネントログに現れない) |
| コアデバイスコンポーネントの問題 › TES の認証情報取得・接続（4 項目） | [2533–2536][p2533] | [TES の認証情報取得](#tes-から-aws-認証情報を取得できない) |
| コアデバイスコンポーネントの問題 › Windows 実行ユーザーの認証期限 | [2537–2538][p2537] | [Windows 実行ユーザーの認証期限](#windows-実行ユーザーのパスワードが期限切れ) |
| 詳細なデプロイエラーコード › アクセス許可エラー（該当項目） | [2544][p2544]、[2545][p2545] | [デプロイの権限エラーコード](#デプロイの権限エラーコード) |
| 詳細なコンポーネントのステータスコード（該当項目） | [2560][p2560]、[2561][p2561] | [実行ユーザーとログに関係するステータスコード](#実行ユーザーとログに関係するステータスコード) |

IPC 操作の提供元・認可やアプリ固有の設定リセット（pp. 2509–2510、2530–2533）、Stream Manager の保存先・固有の更新障害（pp. 2510、2538–2539）、Docker の ECR ログインやホストの Docker 操作権限（pp. 2536–2537、2544）は範囲外です。今回の S3 成果物取得、実行ユーザーの選択、Core の起動とは確認先が異なります。詳細コードは AWS IoT／S3 の権限、実行ユーザーの解決とログでの切り分けにつながる項目を収録します。レシピ自体の形式不備・独自のタイムアウト設定・停止処理（pp. 2560–2561）は範囲外です。Lambda 専用、廃止バージョン、CLI 専用の問題、上記以外の詳細コードは [公開版の章][ja] を参照してください。章と各節のトピック一覧は、収録範囲表と以下の見出しに置き換えています。収録した原典節に構成図・フロー図・状態遷移図、表、脚注はありません。pp. 2526–2527 の重要事項と注記は該当項目に掲載します。

出典は Amazon Web Services, Inc. and/or its affiliates（同梱版 Copyright © 2026）です。[AWS Site Terms][terms] に基づき、[公開日本語版][ja]・[公開英語版][en] に対応する AWS 文書の改編は [CC BY-SA 4.0][cc]、原典のコード例は [MIT-0][mit] です。PDF の折り返し・翻訳語順を整え、長い見出しは短縮して本文にエラー文字列を置きました。A9E 向けの表・図・架空例を追加しました。p. 2508 の例示認証値をプレースホルダーに差し替え、p. 2506 のマウント制約を変更するコマンドは原典参照としました。pp. 2537–2538 の管理者コマンドと期限設定の選択肢、p. 2545 のプリフライト用ポリシーのワイルドカード例は原典参照とし、診断条件を掲載しました。

## ログを表示する

原典「AWS IoT Greengrass Core ソフトウェアとコンポーネントのログを表示する」（[p. 2501][p2501]）。Core ソフトウェアはリアルタイムの情報をローカルファイルシステムに書き込みます。CloudWatch Logs への書き込みを設定すると遠隔でも調査できます。これらのログからコンポーネント、デプロイ、コアデバイスの問題を特定します。取得先、ログ種別、送信の前提は [Greengrass ログのモニタリング](logging-and-monitoring.md#aws-iot-greengrass-ログのモニタリング)を参照してください。

## AWS IoT Greengrass ソフトウェアの主な問題

### ListDeployments のスロットリング

原典「ListDeployments API の ThrottlingException」（[p. 2503][p2503]）。多数のデプロイがあるアカウントで `ListDeployments` が `ThrottlingException` を返す場合があります。原典の選択肢は、SDK で小さい最大件数を指定する方法（原典表記 `MaxResult`、Java SDK の例は `5`）と、AWS Service Quotas の AWS IoT で **DescribeJob** スロットル制限の引き上げをリクエストする方法（原典の範囲は 10 から 50）です。 [ListDeployments API リファレンス][list-deployments]ではパラメータ名は `maxResults`、既定値は `50`、範囲は `1–100` です。

### コアデバイスのセットアップとサービス起動

原典の 3 項目は以下のとおりです（[pp. 2503–2504][p2503]）。

- **コアデバイスをセットアップできない**。インストーラの失敗でセットアップできない場合は、アンインストールしてやり直す必要がある場合があります。[原典のアンインストール手順][uninstall]
- **AWS IoT Greengrass Core ソフトウェアをシステムサービスとして起動できない**。[システムサービスログ](logging-and-monitoring.md#システムサービスログにアクセスする)で原因を特定します。よくある原因は、`PATH` 環境変数（Linux）または `PATH` システム変数（Windows）から Java を利用できないことです。
- **nucleus をシステムサービスとしてセットアップできない**。インストーラのサービス設定に失敗した場合に表示され、Linux では通常 `systemd` の init システムがない場合です。サービス設定に失敗しても Core のセットアップ自体は成功し得ます。全機能を使うには `systemd` を導入するか別の init システムを用い、[システムサービスとして設定・実行](../core-device/service-and-persistence.md#greengrass-nucleus-をシステムサービスとして設定する)します。もう一つの選択肢は、インストーラが Greengrass ルートに用意した[ローダースクリプトで実行](../core-device/service-and-persistence.md#サービスなしで起動する)する方法です。

### AWS IoT Core に接続できない

原典「に接続できません AWS IoT Core」（[p. 2504][p2504]）。Core がデプロイジョブを取得するため AWS IoT Core に接続できない場合などに発生します。

1. コアデバイスがインターネットと AWS IoT Core エンドポイントに到達できることを確認します。[通信先とポート](../security/connectivity.md#基本操作のためのエンドポイント)
2. AWS IoT のモノが使用する証明書で `iot:Connect`、`iot:Publish`、`iot:Receive`、`iot:Subscribe` が許可されていることを確認します。
3. ネットワークプロキシを使う場合は、コアデバイスにデバイスロールがあり、そのロールにも同じ 4 アクションの許可があることを確認します。

### メモリ不足エラー

原典同名節（[p. 2504][p2504]）。通常は Java ヒープへオブジェクトを割り当てるメモリが足りない場合です。メモリが制限されたデバイスでは、JVM オプションで最大ヒープサイズを指定して割り当てを制御する必要がある場合があります。[実行要件](../fundamentals/a9e-requirements.md)

### Greengrass CLI をインストールできない

原典同名節（[p. 2505][p2505]）。インストーラで `--deploy-dev-tools` を指定すると、次のメッセージが出る場合があります。

~~~text
Thing group exists, it could have existing deployment and devices, hence NOT creating deployment for Greengrass first party dev tools, please manually create a deployment if you wish to
~~~

コアが既存デプロイのあるモノのグループに属し、Greengrass CLI コンポーネントがインストールされていない場合です。CLI が必要なら `aws.greengrass.Cli` を手動でデプロイできます。[Greengrass CLI のインストール][cli-install]

### 実行ユーザーとグループ

原典「User root is not allowed to execute」（[p. 2505][p2505]）。Core の実行ユーザー（通常 `root`）に、対象ユーザー・グループとして `sudo` で実行する許可がない場合に発生します。既定の `ggc_user` の例です。

~~~text
Sorry, user root is not allowed to execute <command> as ggc_user:ggc_group.
~~~

`/etc/sudoers` で該当ユーザーに他のグループとして `sudo` を実行する権限が付与されているか確認します。比較用の原典設定例です。

~~~sudoers
root        ALL=(ALL:ALL) ALL
~~~

原典「com.aws.greengrass.lifecyclemanager.GenericExternalService: Could not determine user/group to run with」（[p. 2505][p2505]）。コンポーネント起動時に Nucleus の既定システムユーザーが指定されていない場合に表示されます。Nucleus に[既定のコンポーネント実行ユーザーを設定](../components/runtime-permissions.md#デフォルトのコンポーネントユーザーを設定する)します。[コンポーネントごとの実行ユーザー指定](../components/runtime-permissions.md#コンポーネントを実行するユーザーを設定する)

### CRT の一時ディレクトリ

原典「Failed to map segment from shared object: operation not permitted」（[p. 2506][p2506]）。AWS Common Runtime（CRT）は既定で `/tmp` を使うため、`/tmp` が `noexec` でマウントされていると Core が起動に失敗する場合があります。原典の選択肢は`exec` で再マウントした後に再試行する方法と、CRT の使用先を変更する方法です。Nucleus v2.5.0 以降では、デプロイ時または Core のインストール時に Nucleus コンポーネント設定の `jvmOptions` を指定できます。`/path/to/use` は CRT が利用できる承認済みディレクトリへのパスです。

~~~json
{
    "jvmOptions": "-Daws.crt.lib.dir=\"/path/to/use\""
}
~~~

### Windows サービスのセットアップに失敗しました

原典同名節（[p. 2506][p2506]）。Microsoft Windows 2016 への Core インストールで表示される場合があります。原典では Windows 2016 は[サポート対象外][platforms]です。同 OS を使う必要がある場合は、(1) ダウンロード済みインストールアーカイブを展開し、(2) Greengrass ディレクトリの `bin/greengrass.xml.template` を開き、(3) 末尾の `</service>` の直前に `<autoRefresh>false</autoRefresh>` を追加します。以下は原典 XML の末尾抜粋です。

~~~xml
    </log>
    <autoRefresh>false</autoRefresh>
</service>
~~~

### TLSAuthException とルート CA

原典「com.aws.greengrass.util.exceptions.TLSAuthException: Failed to get trust manager」（[p. 2507][p2507]）。ルート CA ファイルなしで Core をインストールすると表示される場合があります。

~~~text
2022-06-05T10:00:39.556Z [INFO] (main) com.aws.greengrass.lifecyclemanager.Kernel: service-loaded. {serviceName=DeploymentService}
2022-06-05T10:00:39.943Z [WARN] (main) com.aws.greengrass.componentmanager.ClientConfigurationUtils: configure-greengrass-mutual-auth. Error during configure greengrass client mutual auth. {}
com.aws.greengrass.util.exceptions.TLSAuthException: Failed to get trust manager
~~~

インストーラに渡す設定ファイルの `rootCaPath` に有効なルート CA ファイルを指定したことを確認します。[コアデバイスの単台登録](../core-device/single-device.md)

### IoT Jobs の購読警告

原典「com.aws.greengrass.deployment.IotJobsHelper: No connection available during subscribing to Iot Jobs descriptions topic. Will retry in sometime」（[p. 2507][p2507]）。Core が AWS IoT Core に接続してデプロイジョブ通知を購読できない場合に出ます。

1. コアのインターネット接続と、設定済み AWS IoT データエンドポイントの到達性を確認します。[通信先とファイアウォール](../security/connectivity.md)
2. Greengrass ログで、他の根本原因を示すエラーを確認します。

### インストーラの IAM 認証と認可

**software.amazon.awssdk.services.iam.model.IamException: The security token included in the request is invalid**（[pp. 2507–2508][p2507]）。自動プロビジョニングでインストーラが無効な AWS セッショントークンを使う場合に発生します。

- 一時認証情報の場合は、トークンの正しさと全体をコピーしたことを確認します。
- 長期認証情報の場合は、以前の一時トークンが残っていないことを確認します。原典の順序は、(1) 実行環境に合うコマンドで環境変数を解除し、(2) `~/.aws/credentials` に `aws_session_token` 行が存在すれば削除する、です。

Linux / Unix

~~~bash
unset AWS_SESSION_TOKEN
~~~

Windows コマンドプロンプト

~~~bat
set AWS_SESSION_TOKEN=
~~~

PowerShell

~~~powershell
Remove-Item Env:\AWS_SESSION_TOKEN
~~~

p. 2508 の対象フィールド（例示認証値を伏せています）

~~~ini
aws_session_token = <SESSION_TOKEN>
~~~

インストーラに AWS 認証情報を指定しない方法として、原典は[手動リソースプロビジョニング][manual-provisioning]と [AWS IoT フリートプロビジョニング](../core-device/fleet-provisioning.md)を案内しています。

**software.amazon.awssdk.services.iot.model.IotException: User: \<user> is not authorized to perform: iot:GetPolicy**（[p. 2508][p2508]）。自動プロビジョニングでインストーラが必要な許可を持たない AWS 認証情報を使用すると発生します。認証情報の IAM アイデンティティを確認し、不足している場合は必要な許可を付与します。[インストーラの最小 IAM ポリシーと認証情報](../core-device/single-device.md)

### シャドウ同期と証明書の権限

原典「Error: com.aws.greengrass.shadowmanager.sync.model.FullShadowSyncRequest: Could not execute cloud shadow get request」（[p. 2509][p2509]）。Shadow Manager でデバイスシャドウを AWS IoT Core と同期するときの HTTP 403 は、コアデバイスの AWS IoT ポリシーに `GetThingShadow` の許可がないことを示します。原典のログ例です。

~~~text
com.aws.greengrass.shadowmanager.sync.model.FullShadowSyncRequest: Could not execute cloud shadow get request. {thing name=MyGreengrassCore, shadow name=MyShadow}
2021-07-14T21:09:02.456Z [ERROR] (pool-2-thread-109) com.aws.greengrass.shadowmanager.sync.SyncHandler: sync. Skipping sync request. {thing name=MyGreengrassCore, shadow name=MyShadow}
com.aws.greengrass.shadowmanager.exception.SkipSyncRequestException:
software.amazon.awssdk.services.iotdataplane.model.IotDataPlaneException:
null (Service: IotDataPlane, Status Code: 403, Request ID: f6e713ba-1b01-414c-7b78-5beb3f3ad8f6, Extended Request ID: null)
~~~

同期には `iot:GetThingShadow`、`iot:UpdateThingShadow`、`iot:DeleteThingShadow` が必要です。[AWS IoT Core ポリシーアクション][iot-actions]を参照し、[コアデバイスの AWS IoT ポリシー](../security/device-identity.md#コアデバイスの-aws-iot-ポリシーを更新する)を確認して不足する許可を追加します。[シャドウ同期の前提条件](../integration/device-shadows.md#前提条件)

### PKCS11 とハードウェアセキュリティ

- **com.aws.greengrass.security.provider.pkcs11.PKCS11CryptoKeyService: Private key or certificate with label \<label> does not exist**（[pp. 2510–2511][p2510]）。PKCS#11 プロバイダーが指定した鍵・証明書を HSM で検出またはロードできない場合です。(1) 設定したスロット・ユーザー PIN・ラベルで HSM に鍵と証明書が保存されているか、(2) 両方が同じラベルか、(3) HSM がオブジェクト ID をサポートする場合は両方が同じ ID かを確認します。トークンの詳細照会とスロット・ラベル・ID の変更方法は HSM のマニュアルを参照します。
- **java.lang.NoClassDefFoundError: com/aws/greengrass/security/CryptoKeySpi**（[p. 2512][p2512]）。ハードウェアセキュリティ統合をサポートしない旧版で Core をインストールした場合に発生し得ます。Nucleus v2.5.3 以降が必要です。
- **com.aws.greengrass.security.provider.pkcs11.PKCS11CryptoKeyService: CKR_OPERATION_NOT_INITIALIZED**（[p. 2512][p2512]）。Core をシステムサービスとして実行して TPM2 ライブラリを使用する場合に出ます。PKCS#11 ストアの場所を示す環境変数を Core の systemd サービスファイルに追加する必要があります。[PKCS#11 プロバイダーの要件][pkcs11]

### Secrets Manager のデプロイ権限

**software.amazon.awssdk.services.secretsmanager.model.SecretsManagerException: User: \<user> is not authorized to perform: secretsmanager:GetSecretValue on resource: \<arn>**（[p. 2511][p2511]）。Secrets Manager コンポーネントで配布するシークレットをトークン交換 IAM ロールで取得できないと、デプロイが失敗して Greengrass ログに出ます。

1. トークン交換ロールに対象シークレットの `secretsmanager:GetSecretValue` の許可を追加します。原典のポリシーステートメント例です。

   ~~~json
   {
       "Effect": "Allow",
       "Action": [
           "secretsmanager:GetSecretValue"
       ],
       "Resource": [
           "arn:aws:secretsmanager:us-west-2:123456789012:secret:MyGreengrassSecret-abcdef"
       ]
   }
   ~~~

2. デプロイを再適用します。変更を加えずに[デプロイを改訂](../deployment/failure-and-recovery.md#展開の改訂)し、改訂版の受信時に取得を再試行させるか、[Core ソフトウェアを再起動](../core-device/service-and-persistence.md#aws-iot-greengrass-core-ソフトウェアを実行する)してデプロイを再試行させます。シークレットをダウンロードするとデプロイが成功します。

**software.amazon.awssdk.services.secretsmanager.model.SecretsManagerException: Access to KMS is not allowed**（[p. 2512][p2512]）。KMS キーで暗号化されたシークレットを配布し、トークン交換 IAM ロールに必要な許可がない場合も、デプロイが失敗して Greengrass ログに出ます。原典の対処はトークン交換ロールへの `kms:Decrypt` の追加です。[Secrets Manager の暗号化と復号][kms-secret]、[コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可)

### Nucleus v2.12.3 でデプロイが変わらない

原典「Greengrass core device stuck on nucleus v2.12.3」（[pp. 2513–2515][p2513]）。v2.12.3 からデプロイが変わらないとき、原典は `Greengrass.jar` を v2.12.2 のものに置き換える手順を示しています。次の表は実行順で、`GreengrassInstaller` は使用する展開先です。手順 5 は p. 2514 末尾、各 OS のコマンドは p. 2515 に続きます。

| 順番 | Linux / Unix | Windows CMD | PowerShell |
| --- | --- | --- | --- |
| 1. Core を停止 | `sudo systemctl stop greengrass` | `sc stop "greengrass"` | `Stop-Service -Name "greengrass"` |
| 2. 2.12.2 の ZIP を取得 | `curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-2.12.2.zip > greengrass-2.12.2.zip` | `curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-2.12.2.zip > greengrass-2.12.2.zip` | `iwr -Uri https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-2.12.2.zip -OutFile greengrass-2.12.2.zip` |
| 3. 展開して ZIP を削除 | `unzip greengrass-2.12.2.zip -d GreengrassInstaller && rm greengrass-2.12.2.zip` | `mkdir GreengrassInstaller && tar -xf greengrass-2.12.2.zip -C GreengrassInstaller && del greengrass-2.12.2.zip` | `Expand-Archive -Path greengrass-2.12.2.zip -DestinationPath .\GreengrassInstaller` の後に `rm greengrass-2.12.2.zip` |
| 4. v2.12.3 の JAR を上書き | `sudo cp ./GreengrassInstaller/lib/Greengrass.jar /greengrass/v2/packages/artifacts-unarchived/aws.greengrass.Nucleus/2.12.3/aws.greengrass.nucleus/lib` | `robocopy ./GreengrassInstaller/lib/Greengrass.jar /greengrass/v2/packages/artifacts-unarchived/aws.greengrass.Nucleus/2.12.3/aws.greengrass.nucleus/lib /E` | `cp -Path ./GreengrassInstaller/lib/Greengrass.jar -Destination /greengrass/v2/packages/artifacts-unarchived/aws.greengrass.Nucleus/2.12.3/aws.greengrass.nucleus/lib` |
| 5. Core を起動 | `sudo systemctl start greengrass` | `sc start "greengrass"` | `Start-Service -Name "greengrass"` |

手順 4 の CMD は原典と公開版の表記です。`robocopy` はコピー元ディレクトリとコピー先ディレクトリを取り、ファイル名は別引数です。原典ではコピー元ディレクトリの位置に JAR ファイルが書かれているため、そのまま実行できる例として扱いません。[Microsoft の robocopy 構文][robocopy]

[通常の Nucleus 更新動作](updates.md#greengrass-nucleus-の更新動作)

### Nucleus v2.14.0 の systemd テンプレート

原典「Greengrass nucleus v2.14.0 systemd template issue」（[p. 2515][p2515]）。既定の systemd サービステンプレートで Linux に Nucleus v2.14.0 を入れた場合に起こり得ます。原典の順序は次のとおりです。

1. コアの systemd サービスファイルを v2.13.0 以前の形に戻します。

   ~~~bash
   sudo sed -i 's|ExecStart=/bin/sh -c "\(.*\) >> .*/logs/loader.log 2>&1"|ExecStart=/bin/sh \1|' /etc/systemd/system/greengrass.service
   ~~~

2. デーモンを再読み込みしてからサービスを再起動します。

   ~~~bash
   sudo systemctl daemon-reload
   sudo systemctl restart greengrass
   ~~~

[通常の OTA 更新とサービスの前提条件](updates.md#要件)

## AWS IoT Greengrass クラウドの問題

原典のこの節はコンソールまたは API 操作時のレスポンスを扱います（[pp. 2515–2517][p2515]）。

### 公開時にレシピまたは S3 成果物が拒否される

**An error occurred (AccessDeniedException) when calling the CreateComponentVersion operation: User: arn:aws:iam::123456789012:user/\<username> is not authorized to perform: null**（[p. 2516][p2516]）。コンソールまたは `CreateComponentVersion` でバージョンを作成した際の例です。このメッセージはレシピの JSON または YAML が無効なことを示します。構文を確認し、必要ならチェッカーを使って問題を特定し、修正して再試行します。原典はオンラインチェッカーも選択肢に挙げています。

**Invalid Input: Encountered following errors in Artifacts: {\<s3ArtifactUri> = Specified artifact resource cannot be accessed}**（[p. 2516][p2516]）。コンソールまたは `CreateComponentVersion` で、レシピの S3 成果物が無効な場合に表示されます。

1. バケットがコンポーネント作成先と同じ AWS リージョンにあるか確認します。成果物のクロスリージョンリクエストはサポートされません。
2. 成果物の URI が有効な S3 オブジェクト URL で、その URL に成果物が存在するか確認します。
3. AWS アカウントにその URL の成果物へのアクセス許可があるか確認します。[成果物の S3 配置と取得権限](../components/artifacts.md)

### クラウド上の INACTIVE と GetDeployment の 404

**INACTIVE deployment status**（[p. 2516][p2516]）。`ListDeployments` の呼び出しに必要な依存権限が不足すると、状態が表示されても `INACTIVE` が正確でない場合があります。AWS IoT Greengrass V2 のサービス認可リファレンスで `ListDeployments` の依存アクションを確認し、必要な許可に従います。[サービス認可リファレンス][service-auth]

原典「CreateDeployment は成功レスポンスを返しますが、GetDeployment は 404 エラーを返します」（[p. 2517][p2517]）。モノやモノグループを対象に `CreateDeployment` を呼ぶと HTTP 200 と有効なデプロイ ID が返る一方、その ID の `GetDeployment` が `ResourceNotFoundException` になり、コンソールには「デプロイが見つかりません」が表示されることがあります。以前のデプロイも置き換えなしで `INACTIVE` になる場合があります。

同じモノに同時に `CreateDeployment` が送られ、競合でクラウド側の記録に失敗する場合があります。コアは AWS IoT デバイスシャドウを通じてデプロイを受け取り適用でき、クラウドに記録がなくても端末側は処理が進み得ます。後続デプロイでも 404 が続く場合があります。原典の対処は同じモノへのリクエストの直列化または間隔の確保と、すでに影響を受けたターゲットの古いデプロイレコードの削除です。

## コアデバイスデプロイの問題

原典同名節（[pp. 2517–2528][p2517]）。この節の各項目はコアデバイスに出るログまたは観測できる症状に対応します。

### S3 から成果物をダウンロードできない

**Error: com.aws.greengrass.componentmanager.exceptions.PackageDownloadException: Failed to download artifact**（[pp. 2518–2519][p2518]）。コアがデプロイ適用時に成果物をダウンロードできず、デプロイが失敗します。ログのスタックトレースを使って内訳を特定します。

- **software.amazon.awssdk.services.s3.model.S3Exception: null (Service: S3, Status Code: 403, Request ID: null, ...)**（[p. 2519][p2519]）。レシピが参照する S3 オブジェクト URL に成果物がない場合は、アップロード済みであることと、URI が実際の URL と一致することを確認します。Core の取得権限がない場合は、コアのトークン交換ロールに、成果物がある S3 オブジェクト URL の `s3:GetObject` が許可されているか確認します。
- **software.amazon.awssdk.services.s3.model.S3Exception: Access Denied (Service: S3, Status Code: 403, Request ID: \<requestID>**（[p. 2519][p2519]、見出しの閉じ括弧は原典表記どおり）。続く `reason: Failed to determine S3 bucket location` が手掛かりです。コアのトークン交換ロールに、成果物がある S3 **バケット**の `s3:GetBucketLocation` が許可されているか確認します。

[コアデバイスの成果物取得権限](../components/artifacts.md#コアデバイスの取得権限)と[トークン交換ロールの S3 権限](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)を参照してください。

### 取得した成果物のチェックサムが一致しない

**Error: com.aws.greengrass.componentmanager.exceptions.ArtifactChecksumMismatchException: Integrity check for downloaded artifact failed. Probably due to file corruption.**（[p. 2520][p2520]）。取得ファイルのチェックサムと、コンポーネント作成時に AWS IoT Greengrass が計算したチェックサムが異なるため、デプロイが失敗します。

1. S3 で作成後にファイルが変わったか確認します。変わっていればコアが期待する以前の版に戻します。復元できない場合や新しいファイルを使う場合は、その成果物でコンポーネントの新しい版を作ります。
2. コアのインターネット接続を確認します。ダウンロード中に破損した可能性がある場合は、新しいデプロイを作成して再試行します。

### コンポーネントバージョンを解決できない

**Error: com.aws.greengrass.componentmanager.exceptions.NoAvailableComponentVersionException: Failed to negotiate component \<name> version with cloud and no local applicable version satisfying requirement \<requirements>**（[pp. 2520–2521][p2520]）。コアはクラウドとローカルのコンポーネントを探します。ログに各ターゲットと要求バージョンが含まれます。ターゲットはモノ、モノグループ、またはコアのローカルデプロイを表す `LOCAL_DEPLOYMENT` です。

- 複数ターゲットの要求が競合する場合。例として、`com.example.HelloWorld` の `1.0.0` と `1.0.1` をそれぞれ必須とするデプロイは、両方を満たせず失敗します。
- クラウドまたはローカルに該当バージョンがない場合。コンポーネントが削除されている可能性があります。
- 版要件を満たすバージョンがあっても、コアのプラットフォームと互換性がない場合。
- コアの AWS IoT ポリシーに `greengrass:ResolveComponentCandidates` がない場合。エラーの `Status Code: 403` を確認し、不足する許可を[コアの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)に従って追加します。

原典のデプロイ側の対処は、互換版を含めるか非互換コンポーネントを削除することです。[クラウドデプロイの改訂](../deployment/failure-and-recovery.md#展開の改訂)、[ローカルデプロイの作成](../components/develop-and-publish.md#ローカルデプロイで-aws-iot-greengrass-コンポーネントをテストする)

### プラットフォーム互換性がない

**software.amazon.awssdk.services.greengrassv2data.model.ResourceNotFoundException: The latest version of Component \<componentName> doesn't claim platform \<coreDevicePlatform> compatibility**（[p. 2521][p2521]）。対象コンポーネントにコア互換のプラットフォームが登録されていない場合です。カスタムコンポーネントは[レシピのマニフェスト](../components/recipe-lifecycle.md#レシピリファレンス)を追加または更新します。AWS 提供コンポーネントは別の版で互換性を確認し、互換版がなければ AWS IoT Greengrass タグ付きの AWS re:Post または AWS サポートを利用します。

### Nucleus のマイナーバージョン更新が解決できない

**com.aws.greengrass.componentmanager.exceptions.PackagingException: The deployment attempts to update the nucleus from aws.greengrass.Nucleus-\<version> to aws.greengrass.Nucleus-\<version> but no component of type nucleus was included as target component**（[p. 2522][p2522]）。最新のマイナー版より古い Nucleus 上で Nucleus 依存コンポーネントをデプロイすると発生し得ます。Core は最新の互換版にコンポーネントを自動更新しようとしますが、AWS 提供コンポーネントの一部が Nucleus の特定マイナー版に依存するため、自動で新しいマイナー版にできません。[Nucleus の更新動作][nucleus-update]

デプロイを改訂して、現在稼働する Nucleus の版を明示するか、新しいマイナー版を指定します。後者では Nucleus の特定マイナー版に依存する AWS 提供コンポーネントの版もすべて更新します。[AWS 提供コンポーネント][aws-components]

### 再起動を伴うデプロイで起動ディレクトリが見つからない

**Error: com.aws.greengrass.deployment.exceptions.DeploymentException: Unable to process deployment. Greengrass launch directory is not set up or Greengrass is not set up as a system service**（[pp. 2522–2523][p2522]）。コアを別グループへ移した後、Greengrass の再起動が必要なデプロイで元のグループに戻した場合に出ます。原典は起動ディレクトリの再作成と、v2.9.6 以降へのアップグレードを強く推奨しています。Linux の起動ディレクトリ再作成例 `fix_directory.sh` です。

~~~bash
#!/bin/bash

set -e

GG_ROOT=$1
GG_VERSION=$2

CURRENT="$GG_ROOT/alts/current"

if [ ! -L "$CURRENT" ]; then
   mkdir -p $GG_ROOT/alts/directory_fix
   echo "Relinking $GG_ROOT/alts/directory_fix to $CURRENT"
   ln -sf $GG_ROOT/alts/directory_fix $CURRENT
fi

TARGET=$(readlink $CURRENT)

if [[ ! -d "$TARGET" ]]; then
   echo "Creating directory: $TARGET"
   mkdir -p "$TARGET"
fi

DISTRO_LINK="$TARGET/distro"
DISTRO="$GG_ROOT/packages/artifacts-unarchived/aws.greengrass.Nucleus/$GG_VERSION/aws.greengrass.nucleus/"
echo "Relinking Nucleus artifacts to $DISTRO_LINK"
ln -sf $DISTRO $DISTRO_LINK
~~~

実行と出力の原典例です。

~~~text
[root@ip-172-31-27-165 ~]# ./fix_directory.sh /greengrass/v2 2.9.5
Relinking /greengrass/v2/alts/directory_fix to /greengrass/v2/alts/current
Relinking Nucleus artifacts to /greengrass/v2/alts/directory_fix/distro
~~~

### 大きなデプロイドキュメントの取得が続く

**Info: com.aws.greengrass.deployment.exceptions.RetryableDeploymentDocumentDownloadException: Greengrass Cloud Service returned an error when getting full deployment configuration**（[p. 2524][p2524]）。モノ対象で **7 KB**、モノのグループ対象で **31 KB** を超えるドキュメントは、取得に `greengrass:GetDeploymentConfiguration` が必要です。この許可がない場合は無期限に再試行し、`IN_PROGRESS` が続きます。原典の対処は[コアの AWS IoT ポリシー](../security/device-identity.md#コアデバイスの-aws-iot-ポリシーを更新する)への同アクションの追加です。

### モノグループの階層を取得できない

**Warn: com.aws.greengrass.deployment.DeploymentService: Failed to get thing group hierarchy**（[p. 2524][p2524]）。デプロイ受信時にコアの AWS IoT ポリシーに `greengrass:ListThingGroupsForCoreDevice` がない場合に表示されます。コアはこの権限で所属グループを特定し、コアが外れたグループのコンポーネントを削除します。

- Nucleus v2.5.0 ではデプロイが失敗します。
- v2.5.1 以降ではデプロイは続き、対象コンポーネントは削除されません。

原典の対処は、外れたグループのコンポーネントを削除できるようにコアの AWS IoT ポリシーに同許可を追加することです。[グループから外れた場合の動作](../deployment/targets.md#モノのグループからデバイスを削除する)

### デプロイによってコアデバイスからコンポーネントが予期せず削除されます

原典同名節（[pp. 2525–2528][p2525]）。Nucleus v2.18.2 以前では、特定のシーケンスでコアがグループごとの配布記録を失い、デプロイがコンポーネントを孤立とみなして削除し、実行も停止します。v2.18.3 で修正されました。

**記録消失の確認（p. 2525）**。`/greengrass/v2/config/effectiveConfig.yaml` で原因を判定します。個々の削除済みコンポーネントはこの確認では特定できません。

1. `services` の `main` サービスの `dependencies` を確認します。内部状態の損傷は消失に至る条件の一つです。正常なデプロイを完了した機器には `DeploymentService`、`FleetStatusService`、`TelemetryAgent`、`UpdateSystemPolicyService` が含まれます。正常完了歴があるのにこれらがなければ内部状態は損傷しています。成功歴のない機器では Nucleus だけの一覧は正常です。
2. `services` の `DeploymentService` で `GroupToRootComponents` を確認します。少なくとも一つのデプロイを受信した正常な機器では、各グループと配布コンポーネントが記録されています。コンポーネントがインストールされ稼働中で、記録が空か欠けていれば消失しています。

**記録を失った後の動作（pp. 2525–2526）**。削除が起きるのは、ローカルデプロイが実行された場合（独自の変更のみ保持。起動時にローカルデプロイするフリートでは再起動直後にも発生）と、複数グループ所属機器で一部グループだけにデプロイされた場合（対象グループは復元され、対象外のコンポーネントが削除）です。デプロイがなければインストール済みコンポーネントは稼働し続け、無期限に影響がない場合があります。欠落した記録を持つグループが次回デプロイの対象なら、完全なリストが保持され、自動で復旧します。

> **重要（p. 2526）** 復旧まではローカルデプロイを実行しません。起動時のコンポーネントがローカルデプロイを送信する場合は、再起動する前に復旧します。そのローカルデプロイではコンポーネントが削除されます。

**復旧（pp. 2526–2527）**。再起動では復元されません。所属する各モノグループを対象にデプロイを作成して、各グループの完全なリストから記録を再構築します。ローカルデプロイは他グループの情報を保持しないため復旧には使えません。

> **重要（p. 2527）** 各デプロイで復元するのは対象グループのみです。一つのグループに配布すると再配布前の他グループのコンポーネントが削除されることがあるため、所属するすべてのグループに対してデプロイを作成します。

各復旧デプロイの正常完了を確認します。失敗して v2.18.3 より前にロールバックすると再び記録を失い、復旧のやり直しが必要です。復旧が成功すれば v2.18.2 以前でも内部状態が復元され、デプロイ失敗やロールバックで再発しません。Core を再インストールすると再発し得ます。予防には Nucleus v2.18.3 以降へアップグレードします。

> **注記（p. 2527）** 記録を失った可能性のある機器の Nucleus アップグレードをモニタリングします。失敗して修正前へロールバックすると、すぐ再び記録を失い得ます。コンポーネントの損失を防ぐため、失敗直後に所属する各グループへデプロイを作成します。

**記録を失う条件（pp. 2527–2528）**。次のすべてを順に満たします。

1. 正常なデプロイの完了歴がありません。
2. 最初のデプロイがアクティベーション後に失敗し、ロールバックします。
3. 後続のデプロイで内部状態が損傷します。
4. その後デバイスが再起動します。

最初のデプロイが正常に完了した機器ではこの事象は起きません。[ロールバックと配布失敗の確認](../deployment/failure-and-recovery.md)

### 取得開始の INFO が繰り返し出る

**Info: com.aws.greengrass.deployment.DeploymentDocumentDownloader: Calling Greengrass cloud to get full deployment configuration**（[p. 2528][p2528]）。エラーが DEBUG レベルで出るため、INFO だけでは原因が表示されず複数回出る場合があります。大きなドキュメント受信時に無期限の再試行と `IN_PROGRESS` が続く場合は、[大きなデプロイドキュメントの取得](#大きなデプロイドキュメントの取得が続く)の条件と対処に従います。

### Greengrass データプレーンが 403 を返す

**Caused by: software.amazon.awssdk.services.greengrassv2data.model.GreengrassV2DataException: null (Service: GreengrassV2Data, Status Code: 403, Request ID: \<some_request_id>, Extended Request ID: null)**（[p. 2528][p2528]）。データプレーン API に対し `iot:Connect` の許可がない場合に出ます。原典は正しい [AWS IoT ポリシーの作成手順][create-iot-policy]を案内しています。[コアデバイスの AWS IoT ポリシー](../security/device-identity.md#コアデバイスの-aws-iot-ポリシーを更新する)

## コアデバイスコンポーネントの問題

### 実行ユーザーの PATH でコマンドが見つからない

原典「`Warn: '<command>' is not recognized as an internal or external command`」（[p. 2529][p2529]）。Core がライフサイクルスクリプトのコマンドを実行できないと、対象コンポーネントのログにこの警告が出て、状態が `BROKEN` になります。`ggc_user` など、実際にコンポーネントを実行するユーザーの `PATH` 内に実行可能ファイルがあるか確認します。

Windows で実行可能ファイルのフォルダーが `PATH` にない場合、原典は次の選択肢を示しています。

- システム全体で必要な場合は、承認されたフォルダーを全ユーザー向けのシステム `PATH` に登録し、コンポーネントを再起動します。Nucleus 2.5.0 では、変更後に Core ソフトウェアを再起動して更新後の `PATH` を反映します。それでも反映されなければデバイスを再起動して再確認します。
- 当該コンポーネントの実行ユーザーだけに必要な場合は、そのユーザーの `PATH` に承認されたフォルダーを設定します。

[コンポーネントのファイルログ](logging-and-monitoring.md#コンポーネントのログファイルを確認する) ｜ [実行ユーザーの設定](../components/runtime-permissions.md#コンポーネントを実行するユーザーを設定する) ｜ [Core の実行方法](../core-device/service-and-persistence.md#aws-iot-greengrass-core-ソフトウェアを実行する)

### Python の出力がコンポーネントログに現れない

原典「Python スクリプトはメッセージをログに記録しません」（[p. 2530][p2530]）。対象コンポーネントのファイルログに Python の標準出力（`stdout`）や標準エラー（`stderr`）が現れない場合は、Python の出力バッファを確認します。原典の選択肢は次のとおりです。

- 起動時に `-u` を指定し、両方のストリームのバッファリングを無効にします。原典例は Linux／Unix の `python3 -u hello_world.py` と Windows の `py -3 -u hello_world.py` です。
- コンポーネントのレシピの `Setenv` で `PYTHONUNBUFFERED` を空でない文字列に設定し、両方のストリームのバッファリングを無効にします。
- ストリームをフラッシュします。原典は、出力のたびにフラッシュする例と、出力後にまとめてフラッシュできる例を示しています。

~~~python
import sys

print('Hello, error!', file=sys.stderr, flush=True)
~~~

~~~python
import sys

print('Hello, error!', file=sys.stderr)
sys.stderr.flush()
~~~

[コンポーネントのファイルログ](logging-and-monitoring.md#コンポーネントのログファイルを確認する)

### TES から AWS 認証情報を取得できない

原典「com.aws.greengrass.tes.CredentialRequestHandler: Error in retrieving AwsCredentials from TES (HTTP 400)」（[pp. 2533–2534][p2533]）。HTTP 400 はトークン交換 IAM ロールが存在しないか、AWS IoT 認証情報プロバイダーにそのロールを引き受ける信頼関係がないことを示します。

1. エラーに含まれるコアのロールエイリアスから、開発用コンピューターでロールを特定します。原典の例では `MyGreengrassCoreTokenExchangeRoleAlias` をエラー中の名前へ置き換えます。応答に IAM ロールの ARN が含まれます。

   ~~~bash
   aws iot describe-role-alias --role-alias MyGreengrassCoreTokenExchangeRoleAlias
   ~~~

   ~~~json
   {
       "roleAliasDescription": {
           "roleAlias": "MyGreengrassCoreTokenExchangeRoleAlias",
           "roleAliasArn": "arn:aws:iot:us-west-2:123456789012:rolealias/MyGreengrassCoreTokenExchangeRoleAlias",
           "roleArn": "arn:aws:iam::123456789012:role/MyGreengrassV2TokenExchangeRole",
           "owner": "123456789012",
           "credentialDurationSeconds": 3600,
           "creationDate": "2021-02-05T16:46:18.042000-08:00",
           "lastModifiedDate": "2021-02-05T16:46:18.042000-08:00"
       }
   }
   ~~~

2. ロール名を実際の名前へ置き換え、ロールが存在することを確認します。`NoSuchEntity` が返れば、原典はロールを作成するよう案内しています。[コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可)

   ~~~bash
   aws iam get-role --role-name MyGreengrassV2TokenExchangeRole
   ~~~

3. 前の応答の `AssumeRolePolicyDocument` で `credentials.iot.amazonaws.com` に `sts:AssumeRole` が許可されているかを確認します。不足していれば信頼関係を追加します。[IAM の概要][iam]

   ~~~json
   {
       "Version": "2012-10-17",
       "Statement": [
           {
               "Effect": "Allow",
               "Principal": {
                   "Service": "credentials.iot.amazonaws.com"
               },
               "Action": "sts:AssumeRole"
           }
       ]
   }
   ~~~

**com.aws.greengrass.tes.CredentialRequestHandler: Error in retrieving AwsCredentials from TES (HTTP 403)**（[p. 2535][p2535]）。コアの AWS IoT ポリシーがロールエイリアスへの `iot:AssumeRoleWithCertificate` を許可していない場合です。エラーのロールエイリアスについて[コアデバイスの AWS IoT ポリシー](../security/device-identity.md#コアデバイスの-aws-iot-ポリシーを更新する)を確認し、必要な許可を追加します。[最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)

**com.aws.greengrass.tes.CredentialsProviderError: Could not load credentials from any providers**（[p. 2535][p2535]）。コンポーネントが AWS 認証情報をリクエストする際に TES へ接続できない場合です。

1. コンポーネントが `aws.greengrass.TokenExchangeService` への依存関係を宣言しているかを確認し、なければ追加して再デプロイします。
2. Docker 実行時は[コンテナのネットワーク設定と環境変数](../components/runtime-permissions.md#docker-コンテナコンポーネントで-aws-認証情報を使用する-linux)を確認します。
3. Node.js の場合は `dns.setDefaultResultOrder` に `ipv4first` を設定します。
4. `/etc/hosts` で `::1` から始まり `localhost` を含むエントリを調べます。原典は該当エントリの削除により、誤ったアドレスで TES に接続していたか確認する方法を示しています。

**Received error when attempting to retrieve ECS metadata: Could not connect to the endpoint URL: "\<tokenExchangeServiceEndpoint>"**（[p. 2536][p2536]）。コンポーネントが TES の稼働なしに AWS 認証情報をリクエストした場合です。

1. `aws.greengrass.TokenExchangeService` への依存関係を確認し、なければ追加して再デプロイします。
2. `install` ライフサイクルで認証情報を使用しているか確認します。`install` 中の TES の可用性は保証されません。使用箇所を `startup` または `run` に移して、再デプロイします。

### Windows 実行ユーザーのパスワードが期限切れ

原典「java.io.IOException: Cannot run program "cmd" ...: [LogonUser] The password for this account has expired.」（[pp. 2537–2538][p2537]）。Windows のコンポーネント実行ユーザー（原典例は `ggc_user`）のパスワードが期限切れになると、Core はそのユーザーでコンポーネントプロセスを起動できません。コアと対象コンポーネントのログを同時刻で照合し、`LogonUser` が期限切れを報告しているか確認します。設定された実行ユーザーと、管理者が確認するアカウントの有効期限を照合します。

- **正規の復旧手順の参照**。管理者による対象ユーザーのパスワード更新と、LocalSystem の資格情報マネージャー側の登録の同期は、[原典 pp. 2537–2538][p2537] の「Greengrass システムユーザーのパスワードを更新するには」を参照します。[コンポーネント実行ユーザーの Windows 前提](../components/runtime-permissions.md#windows-デバイスでコンポーネントユーザーをセットアップする)
- **原典のヒント（[p. 2538][p2538]）**。Windows の構成によっては期限が設定されます。運用では期限を追跡し、既存の期限ポリシーに沿って失効前に更新します。期限設定の別の選択肢は原典のヒントにあります。

## デプロイの権限エラーコード

原典「詳細なデプロイエラーコード › アクセス許可エラー」（[pp. 2544–2545][p2544]）。クラウドの失敗詳細で下位コードを確認し、同じモノ・時刻の `greengrass.log` と照合します。一般的な 403 では、操作と権限の主体を詳細コードで特定します。

| エラーコード | 印刷ページ | 条件と確認先 |
| --- | --- | --- |
| `ACCESS_DENIED` | [2544][p2544] | AWS サービスの操作が権限不足で 403。具体的な下位コードを確認。 |
| `GET_DEPLOYMENT_CONFIGURATION_ACCESS_DENIED` | [2544][p2544] | 大きなデプロイ設定を取得するコアの IoT ポリシーで `greengrass:GetDeploymentConfiguration` を確認。[取得が続く場合](#大きなデプロイドキュメントの取得が続く) |
| `GET_COMPONENT_VERSION_ARTIFACT_ACCESS_DENIED` | [2544][p2544] | コアの IoT ポリシーで `greengrass:GetComponentVersionArtifact` が許可されているか確認。 |
| `RESOLVE_COMPONENT_CANDIDATES_ACCESS_DENIED` | [2544][p2544] | コアの IoT ポリシーで `greengrass:ResolveComponentCandidates` が許可されているか確認。[版の解決](#コンポーネントバージョンを解決できない) |
| `S3_ACCESS_DENIED` | [2544][p2544] | S3 の操作が 403。下位コードとコアのログを確認。[S3 のエラー](#s3-から成果物をダウンロードできない) |
| `S3_HEAD_OBJECT_ACCESS_DENIED`／`S3_GET_OBJECT_ACCESS_DENIED` | [2545][p2545] | オブジェクトの有無とレシピの URI を照合し、トークン交換ロールで該当オブジェクトの `s3:GetObject` が許可されているか確認。 |
| `S3_GET_BUCKET_LOCATION_ACCESS_DENIED` | [2545][p2545] | トークン交換ロールで対象バケットの `s3:GetBucketLocation` が許可されているか確認してから再試行。 |
| `MISSING_MQTT_CONNECT_POLICY` | [2545][p2545] | IoT 接続先切替デプロイのプリフライト。コアの IoT ポリシーで通常のクライアント ID とプリフライト用 `thing-name#endpoint-switch` の `iot:Connect` 許可を確認。ワイルドカードの原典例は同ページ参照。 |
| `CREDENTIALS_ENDPOINT_AUTH_FAILURE` | [2545][p2545] | 同じプリフライトで認証情報プロバイダーが 401／403／404 を返す。宛先リージョンのロールエイリアス、デバイス証明書と IoT ポリシーの `iot:AssumeRoleWithCertificate` を照合。 |

p. 2544 では `GetDeploymentConfiguration` の許可名にコロンが重複しています。上表は同じガイドの [p. 2524][p2524] の表記に従います。

## 実行ユーザーとログに関係するステータスコード

原典「詳細なコンポーネントのステータスコード」（[pp. 2560–2561][p2560]）。コアのコンポーネント状態の詳細でライフサイクル段階を特定し、実行ユーザー設定または対象コンポーネントのエラーログを確認します。[コンポーネントの状態](status-and-events.md#コアデバイスのコンポーネントステータスを確認する)

| 印刷ページ | ステータスコード | 原典の条件と確認先 |
| --- | --- | --- |
| [2560][p2560] | `INSTALL_MISSING_DEFAULT_RUNWITH` | インストールで使用するユーザー／グループを決められない。有効な `runWith` または Nucleus の既定を確認。 |
| [2560][p2560] | `STARTUP_MISSING_DEFAULT_RUNWITH` | 起動で使用するユーザー／グループを決められない。同じ実行ユーザー設定を確認。 |
| [2561][p2561] | `RUN_MISSING_DEFAULT_RUNWITH` | 実行で使用するユーザー／グループを決められない。同じ実行ユーザー設定を確認。 |
| [2560][p2560] | `INSTALL_IO_ERROR`／`STARTUP_IO_ERROR` | インストール中／起動中の I/O エラー。対象コンポーネントのエラーログで詳細を確認。 |
| [2561][p2561] | `RUN_IO_ERROR` | 実行中の I/O エラー。対象コンポーネントのエラーログで詳細を確認。 |
| [2560][p2560] | `STARTUP_ERROR` | 起動スクリプトで失敗。コンポーネントログのコードと発生段階を確認。原典の対処文はインストールスクリプトも確認して再デプロイするよう案内。 |
| [2561][p2561] | `RUN_ERROR` | 実行スクリプトで失敗。コンポーネントログのコードと実行スクリプトの問題を確認して再デプロイ。 |

実行ユーザーの指定箇所は[実行ユーザー設定](../components/runtime-permissions.md#コンポーネントを実行するユーザーを設定する)を参照してください。個別指定はデプロイの `runWith`、コア単位の既定は Nucleus にあります。

## A9E向け設計補足

### 症状から最初の確認先を選ぶ

A9E 側の最初の確認先は、起動時なら[サービス／起動環境のログ](logging-and-monitoring.md#システムサービスログにアクセスする)、コア稼働後なら [Nucleus とコンポーネントのファイルログ](logging-and-monitoring.md#ファイルシステムログにアクセスする)です。CloudWatch Logs は送信を設定済みの場合に時刻とモノ名をそろえて参照します。クラウド側では、API のレスポンス、ターゲットのデプロイ、モノ単位のジョブ実行とコアのヘルスを[配布状態・コンポーネント状態・ヘルスとイベント](status-and-events.md#デプロイのステータスを確認する)で照合します。

| 分類・手掛かり | 最初に見るログ・状態 | 見分ける条件と原典の対処 |
| --- | --- | --- |
| 接続・IoT Core 接続不可、`IotJobsHelper` の購読警告 | `greengrass.log`、モノのジョブ実行状態 | 設定済みデータエンドポイントまでの到達性、証明書の 4 アクション、プロキシ利用時のロールを確認。購読警告では前後のエラーを探す。[接続](#aws-iot-core-に接続できない)、[IoT Jobs](#iot-jobs-の購読警告) |
| 認証・`TLSAuthException` | インストーラ出力、`greengrass.log`、`rootCaPath` | ルート CA ファイルの欠落・無効を確認し、インストーラ設定に有効なファイルを指定。[TLS](#tlsauthexception-とルート-ca) |
| 認証・権限・`IamException`、`iot:GetPolicy` | インストーラ出力とインストーラの認証情報の出所 | 無効な一時トークン／長期認証情報への古いトークン混在と、IAM アイデンティティの許可不足を区別。[インストーラ IAM](#インストーラの-iam-認証と認可) |
| 認証・権限・`PKCS11CryptoKeyService`、`CryptoKeySpi` | `greengrass.log`、インストーラ出力、サービスの環境 | HSM のラベル・ID、ハードウェア統合対応版、TPM2 のストア設定のどれが該当するかを確認。[PKCS#11](#pkcs11-とハードウェアセキュリティ) |
| 認証・権限・`FullShadowSyncRequest`、`SecretsManagerException`、`GreengrassV2DataException` | `greengrass.log` のサービス名、ステータス、失敗操作 | Shadow Manager とデータプレーンの 403 はコアの IoT ポリシー、シークレット取得と KMS 復号はトークン交換 IAM ロールの対象アクションを確認。[シャドウ](#シャドウ同期と証明書の権限)、[Secrets Manager](#secrets-manager-のデプロイ権限)、[データプレーン](#greengrass-データプレーンが-403-を返す) |
| 認証・権限・TES HTTP 400／403、`CredentialsProviderError`、ECS metadata | `greengrass.log` と対象コンポーネントログ、ロールエイリアス | 400 はロールの存在・信頼、403 はコア証明書の許可を確認。ローカルの接続失敗は依存宣言・実行環境・ライフサイクルも確認。[TES](#tes-から-aws-認証情報を取得できない) |
| 成果物取得・公開時の `AccessDeniedException`（`perform: null`）／`Invalid Input` | `CreateComponentVersion` の応答と公開レシピ | 前者はレシピ構文。後者は同一リージョン、オブジェクト URL と存在、公開時のアクセス許可を確認。[公開時の失敗](#公開時にレシピまたは-s3-成果物が拒否される) |
| 成果物取得・`PackageDownloadException` | `greengrass.log` の内側の S3 例外、端末のジョブ状態 | `403 / Request ID: null` なら URI・オブジェクトの存在と `s3:GetObject`。`Access Denied` と `Failed to determine S3 bucket location` ならバケットへの `s3:GetBucketLocation`。[S3 ダウンロード](#s3-から成果物をダウンロードできない) |
| 成果物取得・`ArtifactChecksumMismatchException` | `greengrass.log` と公開時の成果物・ダイジェスト | 公開後の変更と転送時破損を判別。期待版の復元、新版の作成、接続確認後の配布を選ぶ。[チェックサム](#取得した成果物のチェックサムが一致しない) |
| 起動・デプロイ・Core のセットアップ不可／サービス起動不可、CRT の共有オブジェクト、メモリ不足、Windows サービスのセットアップ不可 | インストーラ出力、起動ログ、サービスの実行環境 | Java の `PATH`、サービス登録、`/tmp` のマウントと CRT 設定、JVM のメモリ、対応 OS を照合。[サービス起動](#コアデバイスのセットアップとサービス起動)、[CRT](#crt-の一時ディレクトリ)、[メモリ](#メモリ不足エラー)、[Windows](#windows-サービスのセットアップに失敗しました) |
| 起動・デプロイ・`User root is not allowed to execute`／`Could not determine user/group to run with` | `greengrass.log` と対象コンポーネントログ、実行ユーザー設定 | ユーザー・グループへの切替許可不足と既定ユーザー未設定を判別。[実行ユーザー](#実行ユーザーとグループ) |
| 起動・デプロイ・`BROKEN` とコマンド未検出／Windows `LogonUser` の期限切れ | 対象コンポーネントログ、Windows 実行ユーザーの `PATH` またはコアログ | コマンドの探索先とアカウントの期限切れを区別。[PATH](#実行ユーザーの-path-でコマンドが見つからない)、[Windows の認証期限](#windows-実行ユーザーのパスワードが期限切れ) |
| ログ確認・Python の標準出力／標準エラーが見えない | 対象コンポーネントのファイルログとライフサイクルの起動設定 | バッファの無効化と明示的なフラッシュを比較。[Python ログ](#python-の出力がコンポーネントログに現れない) |
| 起動・デプロイ・CLI が入らない、v2.12.3 で配布が変わらない、v2.14.0 のテンプレート | インストーラ出力、グループの既存デプロイ、Nucleus の版・サービス設定 | CLI の手動配布と版固有の復旧手順は、それぞれの前提が一致するときに参照。[CLI](#greengrass-cli-をインストールできない)、[v2.12.3](#nucleus-v2123-でデプロイが変わらない)、[v2.14.0](#nucleus-v2140-の-systemd-テンプレート) |
| 起動・デプロイ・`ThrottlingException`、不正確な `INACTIVE`、作成後 404 | クラウドの API 応答、同じターゲットへの発行記録、端末ジョブ状態 | 多数のデプロイでのスロットリング、依存権限不足、同じモノへの同時呼び出しを区別。[スロットリング](#listdeployments-のスロットリング)、[クラウド状態](#クラウド上の-inactive-と-getdeployment-の-404) |
| 起動・デプロイ・`NoAvailableComponentVersionException`、互換性の `ResourceNotFoundException`、`PackagingException` | `greengrass.log` のターゲット／版要求、クラウド版・ローカル版、マニフェストと Nucleus の版 | 競合・版の欠落・互換性・候補解決の 403・Nucleus のマイナー版を確認。[版の解決](#コンポーネントバージョンを解決できない)、[プラットフォーム](#プラットフォーム互換性がない)、[Nucleus 更新](#nucleus-のマイナーバージョン更新が解決できない) |
| 起動・デプロイ・`Unable to process deployment`、`Failed to get thing group hierarchy`、コンポーネントの予期しない削除 | `greengrass.log`、クラウドのグループ変更履歴、`effectiveConfig.yaml` | 再起動を伴って元のグループに戻る、グループ一覧の許可不足、既知版でグループ記録消失の三つを判別。[起動ディレクトリ](#再起動を伴うデプロイで起動ディレクトリが見つからない)、[階層](#モノグループの階層を取得できない)、[記録消失](#デプロイによってコアデバイスからコンポーネントが予期せず削除されます) |
| 起動・デプロイ・`RetryableDeploymentDocumentDownloadException`、`Calling Greengrass cloud to get full deployment configuration` | `greengrass.log` の INFO と DEBUG、モノの `IN_PROGRESS` | ターゲット種別ごとのサイズ閾値と `greengrass:GetDeploymentConfiguration` の許可を確認。[設定取得](#大きなデプロイドキュメントの取得が続く)、[INFO の再出力](#取得開始の-info-が繰り返し出る) |

### 架空の配布障害をクラウドと A9E で追う

架空のモノ `a9e-unit-07` が、`com.example.A9EAgent` の `1.4.0` を含むデプロイを受け取り、端末ジョブが `FAILED` になったとします。

1. クラウド側のデプロイ ID、ターゲット、事象時刻、モノ単位のジョブ実行結果を控えます。公開済みの `1.4.0` のレシピから S3 バケットとオブジェクトキーを特定します。API の受付成功と端末の適用結果はそれぞれ確認します。[状態確認](status-and-events.md#デプロイのステータスを確認する)
2. A9E 側の同時刻の `greengrass.log` に、対象コンポーネントの `PackageDownloadException`、S3 の `Access Denied`、`reason: Failed to determine S3 bucket location` が並んでいたとします。ジョブを受信して成果物取得まで進んだ証拠です。サービスが起動しない場合や、IoT Jobs を購読できない場合のログと区別します。
3. クラウド側の設定記録で、A9E が使うロールエイリアスが指す IAM ロールを特定します。そのロールには対象オブジェクトの `s3:GetObject` があり、対象バケットの `s3:GetBucketLocation` が欠けているとします。原典 p. 2519 の条件と一致します。変更を承認された担当者が対象バケットの不足権限を是正した後は、再配布のジョブ実行結果と A9E の成果物取得・コンポーネント状態を照合します。この例の復旧結果は仮定です。[AWS IoT ロールと認証](../security/iam-token-exchange.md#三つのポリシーを確認する)、[S3 取得エラー](#s3-から成果物をダウンロードできない)

~~~mermaid
flowchart TD
    Job["クラウドのモノ単位ジョブを確認"] --> Local["A9E の同時刻の greengrass.log と照合"]
    Local --> Download{"Failed to download artifact があるか"}
    Download -->|いいえ| Other["起動・接続・デプロイ解決の該当症状を確認"]
    Download -->|はい| Reason{"403 のスタックトレースを確認"}
    Reason -->|バケット位置を判定できない| Bucket["対象バケットの s3:GetBucketLocation"]
    Reason -->|S3 403 と Request ID null| Object["レシピの URI・オブジェクトの存在・s3:GetObject"]
    Reason -->|その他| Stack["例外の詳細と対象コンポーネントを再確認"]
~~~

*A9E 向け補足図　成果物の取得に失敗したときの照合。判断の根拠は原典の印刷 pp. 2501、2518–2520。*

### 資料からは確定できない A9E 固有の条件

A9E で採用する Nucleus／Nucleus Lite とその版、ABOS の版、ホスト／コンテナの配置、サービスマネージャーとサービス名、実行ユーザー／グループ、実際の Greengrass ルート・ログの配置と保持、時刻同期、マウントへの制約は未確認です。例で仮定したモノ・グループ、証明書とルート CA、リージョン、経路・プロキシ、IoT ポリシー、ロールエイリアスと IAM ロール、成果物バケット・キー、CloudWatch 送信設定も A9E の実装の確認が必要です。[A9E のログ](../../../a9e/software/logging.md)、[時刻同期](../../../a9e/os/time-sync.md)、[サービス起動と設定の永続化](../core-device/service-and-persistence.md)、[証明書管理](../security/certificate-management.md)

[分類別目次](../README.md#運用保守) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[ja]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/troubleshooting.html
[en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/troubleshooting.html
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[uninstall]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/uninstall-greengrass-core-v2.html
[cli-install]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/gg-cli.html
[platforms]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-component-platforms
[manual-provisioning]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manual-installation.html
[iot-actions]: https://docs.aws.amazon.com/ja_jp/iot/latest/developerguide/iot-policy-actions.html
[pkcs11]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/pkcs11-provider-component.html#pkcs11-provider-component-requirements
[kms-secret]: https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html
[robocopy]: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy
[service-auth]: https://docs.aws.amazon.com/service-authorization/latest/reference/list_awsiotgreengrassv2.html
[nucleus-update]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-greengrass-core-v2.html
[aws-components]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/public-components.html
[create-iot-policy]: https://docs.aws.amazon.com/ja_jp/iot/latest/developerguide/create-iot-policy.html
[iam]: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_manage_modify.html
[list-deployments]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ListDeployments.html
[p2501]: ../../../../greengrass-v2-developer-guide.pdf#page=2525
[p2503]: ../../../../greengrass-v2-developer-guide.pdf#page=2527
[p2504]: ../../../../greengrass-v2-developer-guide.pdf#page=2528
[p2505]: ../../../../greengrass-v2-developer-guide.pdf#page=2529
[p2506]: ../../../../greengrass-v2-developer-guide.pdf#page=2530
[p2507]: ../../../../greengrass-v2-developer-guide.pdf#page=2531
[p2508]: ../../../../greengrass-v2-developer-guide.pdf#page=2532
[p2509]: ../../../../greengrass-v2-developer-guide.pdf#page=2533
[p2510]: ../../../../greengrass-v2-developer-guide.pdf#page=2534
[p2511]: ../../../../greengrass-v2-developer-guide.pdf#page=2535
[p2512]: ../../../../greengrass-v2-developer-guide.pdf#page=2536
[p2513]: ../../../../greengrass-v2-developer-guide.pdf#page=2537
[p2515]: ../../../../greengrass-v2-developer-guide.pdf#page=2539
[p2516]: ../../../../greengrass-v2-developer-guide.pdf#page=2540
[p2517]: ../../../../greengrass-v2-developer-guide.pdf#page=2541
[p2518]: ../../../../greengrass-v2-developer-guide.pdf#page=2542
[p2519]: ../../../../greengrass-v2-developer-guide.pdf#page=2543
[p2520]: ../../../../greengrass-v2-developer-guide.pdf#page=2544
[p2521]: ../../../../greengrass-v2-developer-guide.pdf#page=2545
[p2522]: ../../../../greengrass-v2-developer-guide.pdf#page=2546
[p2524]: ../../../../greengrass-v2-developer-guide.pdf#page=2548
[p2525]: ../../../../greengrass-v2-developer-guide.pdf#page=2549
[p2528]: ../../../../greengrass-v2-developer-guide.pdf#page=2552
[p2529]: ../../../../greengrass-v2-developer-guide.pdf#page=2553
[p2530]: ../../../../greengrass-v2-developer-guide.pdf#page=2554
[p2533]: ../../../../greengrass-v2-developer-guide.pdf#page=2557
[p2535]: ../../../../greengrass-v2-developer-guide.pdf#page=2559
[p2536]: ../../../../greengrass-v2-developer-guide.pdf#page=2560
[p2537]: ../../../../greengrass-v2-developer-guide.pdf#page=2561
[p2538]: ../../../../greengrass-v2-developer-guide.pdf#page=2562
[p2544]: ../../../../greengrass-v2-developer-guide.pdf#page=2568
[p2545]: ../../../../greengrass-v2-developer-guide.pdf#page=2569
[p2560]: ../../../../greengrass-v2-developer-guide.pdf#page=2584
[p2561]: ../../../../greengrass-v2-developer-guide.pdf#page=2585
