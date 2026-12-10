# Greengrass V2 の量産時の個体識別とフリート登録

Java 版 Greengrass nucleus の Linux 向けクレーム方式を扱います。先に AWS 側のテンプレート・ロール・登録用クレームを準備し、端末ごとにモノ名を設定します。初回登録で取得する個体別の証明書と秘密鍵が、その後の認証に使われます。[方式の選定](provisioning-options.md#フリートプロビジョニング) ｜ [単台の自動登録](single-device.md) ｜ [A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md)

## 原典との対応

章は「AWS IoT Greengrass コアデバイスのセットアップ」、対象の親節は「AWS IoT フリートプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする」（柱「フリートプロビジョニングを使って をインストールする」）です。本文ページは原典の印刷番号で、PDF ページはファイルの先頭を 1 として数えた番号です。

| 原典の節 | 本文ページ | PDF ページ |
| --- | --- | --- |
| 導入・前提条件 | 340（対象見出し以降）–342 | [364–366][p340] |
| AWS IoT エンドポイントを取得する | 342 | [366][p342] |
| デバイスに証明書をダウンロードする | 342–345 | [366–369][p342] |
| デバイス環境をセットアップする › Linux デバイスをセットアップする | 345–347（Windows 見出しの直前まで） | [369–371][p345] |
| AWS IoT Greengrass Core ソフトウェアをダウンロードする | 350–353 | [374–377][p350] |
| AWS IoT フリートプロビジョニングプラグインをダウンロードする | 353–354 | [377–378][p353] |
| AWS IoT Greengrass Core ソフトウェアのインストール | 354–362（関連情報まで） | [378–386][p354] |
| Greengrass コアデバイスの AWS IoT フリートプロビジョニングを設定する | 362–364（概要） | [386–388][p362] |
| 同 › トークン交換ロールを作成する | 364–369 | [388–393][p364] |
| 同 › AWS IoT ポリシーを作成する | 369–371 | [393–395][p369] |
| 同 › フリートプロビジョニングテンプレートを作成する | 372–378 | [396–402][p372] |
| 同 › プロビジョニングクレーム証明書とプライベートキーを作成する | 378–383 | [402–407][p378] |
| AWS IoT フリートプロビジョニングプラグインを設定する | 383–387 | [407–411][p383] |
| AWS IoT フリートプロビジョニングプラグインの変更ログ | 387 | [411][p387] |

p. 340 の前節末尾、p. 388 冒頭の変更ログの続き、および同ページから始まるカスタム方式は対象範囲外です。Windows 専用の環境設定（pp. 347–349）と、共通節に併記される Windows 専用コマンド・注記は対象外です。対象ページには再現対象となる原典図がありません。後述の Mermaid は手順とリソースの関係から作成した補足図です。

出典は AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』日本語 PDF（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）と対応する AWS 公開版です。AWS 公開文書の改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、掲載する AWS コード例は [MIT-0](https://spdx.org/licenses/MIT-0.html) に従います。PDF の改行・字下げと日本語の語順を整え、見出し・表・相互参照を Markdown 用に編集しました。共通注意の参照を集約し、レスポンス例のポリシー文字列を JSON として読めるように改行をエスケープしました。印刷上の不整合は該当箇所に記録しています。プロキシの架空認証値とクレーム証明書 ARN の個別 ID をプレースホルダーに置き換え、対応表、補足図、合成例を追加しました。[対象 PDF][p340] ｜ [AWS 公開版のインストール][install] ｜ [AWS 公開版のリソース準備][setup] ｜ [AWS Site Terms](https://aws.amazon.com/terms/)

## 導入と前提条件

Greengrass nucleus v2.4.0 以降で利用できます。AWS IoT への初回接続時に X.509 デバイス証明書と秘密鍵を生成し、安全に端末へ配信できます。AWS IoT は Amazon ルート CA が署名したクライアント証明書を提供します。テンプレートでモノ・ポリシー・証明書を定義でき、グループ・モノタイプ・権限を指定できます。フリートプロビジョニングプラグインはクレーム方式を使用します。製造時にクレーム証明書と秘密鍵を埋め込み、同じペアを複数台で利用して、端末がオンラインになったときに個別の証明書と秘密鍵を取得できます。[本文 pp. 340–342][p340] ｜ [クレームによるプロビジョニング][claim]

> [!NOTE]
> Nucleus のクレームプラグインは証明書・秘密鍵の HSM 保管に対応していません。Nucleus で HSM を使う場合は手動プロビジョニングを選びます。Nucleus Lite v2.5.0 以降ではネイティブのフリートプロビジョニングで TPM を利用できます。[本文 p. 341][p341] ｜ [保管方式](../security/certificate-management.md#保管方式と発行元の選択)

> [!IMPORTANT]
> ダウンロード前に Core ソフトウェア v2.0 の[デバイス要件](../fundamentals/a9e-requirements.md#デバイスの要件)を確認してください。

原典の章内では、以下の端末準備・インストールの後に AWS 側の準備が掲載されています。実施順では、先に [AWS 側のリソース準備](#aws-側のリソース準備)を一度完了します。そのリソースを再利用して複数台を登録できます。以下のコマンドは原典照合用です。作業ではコマンドによるサービス操作を実施していません。

### AWS IoT エンドポイントを取得する

対象アカウントとリージョンで、データ、認証情報の順にエンドポイントを取得し、それぞれの `endpointAddress` を保存します。データ側は MQTT 登録、認証情報側はトークン交換に関係します。[本文 p. 342][p342]

```bash
aws iot describe-endpoint --endpoint-type iot:Data-ATS
aws iot describe-endpoint --endpoint-type iot:CredentialProvider
```

```json
{
  "endpointAddress": "device-data-prefix-ats.iot.us-west-2.amazonaws.com"
}
```

```json
{
  "endpointAddress": "device-credentials-prefix.credentials.iot.us-west-2.amazonaws.com"
}
```

### デバイスに証明書をダウンロードする

クレーム証明書と秘密鍵は初回登録リクエストの認証に使います。製造時に埋め込む方法と、インストール時にコピーする方法があります。Amazon ルート CA 証明書も用意します。クレーム秘密鍵の保護、CloudWatch での監視、悪用時の無効化と任意の事前フックについては [クレームの注意事項](#クレームの注意事項)を参照してください。[本文 pp. 342–345][p342]

1. 開発用コンピューターと端末で SSH・SCP が有効な場合の転送例です。`device-ip-address` を端末の IP アドレスに置き換えます。

   ```bash
   scp -r claim-certs/ device-ip-address:~
   ```

2. 端末に Greengrass ルートフォルダーを作ります。`/greengrass/v2` はインストール先に置き換えます。
3. Linux ではルートの親フォルダーの許可を設定します。`/greengrass` は実際の親フォルダーに置き換えます。
4. `claim-certs` を Greengrass ルートフォルダーへ移動します。
5. Amazon ルート CA 証明書を取得します。AWS IoT の証明書は既定で Amazon ルート CA 証明書に関連付けられます。

   ```bash
   sudo mkdir -p /greengrass/v2
   sudo chmod 755 /greengrass
   sudo mv ~/claim-certs /greengrass/v2
   sudo curl -o /greengrass/v2/AmazonRootCA1.pem https://www.amazontrust.com/repository/AmazonRootCA1.pem
   ```

### Linux デバイスをセットアップする

1. Java 8 以降が必要です。AWS は Amazon Corretto または OpenJDK の長期サポート版を推奨しています。ディストリビューションに対応する導入コマンドを選び、`java -version` を実行して確認します。

   | ディストリビューション | 導入例 |
   | --- | --- |
   | Debian / Ubuntu ベース | `sudo apt install default-jdk` |
   | Red Hat ベース | `sudo yum install java-11-openjdk-devel` |
   | Amazon Linux 2 | `sudo amazon-linux-extras install java-openjdk11` |
   | Amazon Linux 2023 | `sudo dnf install java-11-amazon-corretto -y` |

   Debian ベースでの出力例です。

   ```text
   openjdk version "11.0.9.1" 2020-11-04
   OpenJDK Runtime Environment (build 11.0.9.1+1-post-Debian-1deb10u2)
   OpenJDK 64-Bit Server VM (build 11.0.9.1+1-post-Debian-1deb10u2, mixed mode)
   ```

2. 任意で既定のコンポーネント実行ユーザーとグループを作ります。インストーラーの `--component-default-user` でインストール時に作成させることもできます。

   ```bash
   sudo useradd --system --create-home ggc_user
   sudo groupadd --system ggc_group
   ```

3. Core ソフトウェアの実行ユーザー（通常は root）が任意のユーザー・グループでコマンドを実行できる sudo 権限を持つか、`sudo visudo` で `/etc/sudoers` を開き確認します。原典の例は `root    ALL=(ALL:ALL) ALL` です。
4. コンテナ化した Lambda を実行する場合は cgroups v1 を有効にし、メモリとデバイスの cgroups を有効化・マウントします。該当する場合のカーネルパラメータは `cgroup_enable=memory cgroup_memory=1 systemd.unified_cgroup_hierarchy=0` です。OS とブートローダーの手順に沿って確認し、永続設定します。該当しなければ省略できます。
5. [デバイス要件](../fundamentals/a9e-requirements.md#デバイスの要件)に挙げられたその他の依存関係をインストールします。

[本文 pp. 345–347][p345] ｜ [インストーラー引数][args]

### Core ソフトウェアとプラグインをダウンロードする

**Core ソフトウェア（pp. 350–353）**

1. 端末に ZIP をダウンロードします。特定版では URL の末尾を `greengrass-version.zip` とし、`version` を対象版に置き換えます。ダウンロードにより [Core ソフトウェアのライセンス契約][core-license]に同意したものとされます。

   ```bash
   curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-nucleus-latest.zip > greengrass-nucleus-latest.zip
   ```

2. 任意で署名を確認します（Nucleus 2.9.5 以降）。`jarsigner -verify -certs -verbose greengrass-nucleus-latest.zip` の署名済み出力例は `jar verified.`、未署名の出力例は `jar is unsigned.` です。`-certs` を `-verify` と `-verbose` とともに指定すると署名者証明書の詳細も出ます。
3. ZIP を解凍します。`GreengrassInstaller` は利用する展開先に置き換えます。

   ```bash
   unzip greengrass-nucleus-latest.zip -d GreengrassInstaller && rm greengrass-nucleus-latest.zip
   ```

4. 任意で `java -jar ./GreengrassInstaller/lib/Greengrass.jar --version` を実行します。

> [!IMPORTANT]
> v2.4.0 より前の Nucleus はインストール後も展開フォルダー内のファイルを利用します。このフォルダーを削除しないでください。原典の最新 ZIP で v2.4.0 以降を導入した場合はインストール後に削除できます。[本文 pp. 350–353][p350]

**クレームプラグイン（pp. 353–354）**

展開先を `GreengrassInstaller` に指定し、クレームプラグインをこのファイル名で保存します。版を固定する場合は URL の末尾を `fleetprovisioningbyclaim-version.jar` とし、`version` をダウンロードする版に置き換えます。[変更ログ](#プラグインの変更ログ)で差分を参照できます。原典はダウンロードに伴う Core ソフトウェアのライセンス同意も記載しています。プラグインのソースは公開されています。[本文 pp. 353–354][p353] ｜ [プラグインのソース][plugin]

```bash
curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/aws-greengrass-FleetProvisioningByClaim/fleetprovisioningbyclaim-latest.jar > GreengrassInstaller/aws.greengrass.FleetProvisioningByClaim.jar
```

### Core ソフトウェアをインストールする

部分設定とプラグインが作成する AWS リソースからインストーラーが完全なコンポーネント設定を生成し、指定に従って `ggc_user:ggc_group` を作成します。起動時に実行するシステムサービスとして設定する Linux 例には systemd が必要です。メモリーが限られる場合は Nucleus の `jvmOptions` で JVM ヒープを設定できます。[本文 pp. 354–362][p354] ｜ [インストーラー引数][args] ｜ [JVM オプション][jvm]

1. `java -jar ./GreengrassInstaller/lib/Greengrass.jar --version` で版を確認します。パスは展開先に置き換えます。
2. `nano GreengrassInstaller/config.yaml` などで部分設定を作ります。版を実際の Nucleus に、ルートと各パスを端末上の値に置き換えます。テンプレートを作ったリージョン、取得した二つのエンドポイント、ロールエイリアス名、テンプレート名、クレーム証明書と秘密鍵のパス、およびテンプレートが要求する端末ごとの値を指定します。[本文 pp. 355–357][p355]

   ```yaml
   ---
   services:
     aws.greengrass.Nucleus:
       version: "2.18.4"
     aws.greengrass.FleetProvisioningByClaim:
       configuration:
         rootPath: "/greengrass/v2"
         awsRegion: "us-west-2"
         iotDataEndpoint: "device-data-prefix-ats.iot.us-west-2.amazonaws.com"
         iotCredentialEndpoint: "device-credentials-prefix.credentials.iot.us-west-2.amazonaws.com"
         iotRoleAlias: "GreengrassCoreTokenExchangeRoleAlias"
         provisioningTemplate: "GreengrassFleetProvisioningTemplate"
         claimCertificatePath: "/greengrass/v2/claim-certs/claim.pem.crt"
         claimCertificatePrivateKeyPath: "/greengrass/v2/claim-certs/claim.private.pem.key"
         rootCaPath: "/greengrass/v2/AmazonRootCA1.pem"
         templateParameters:
           ThingName: "MyGreengrassCore"
           ThingGroupName: "MyGreengrassCoreGroup"
   ```

   任意の 443 / HTTP プロキシ構成では、初回登録用（プラグイン）と運用用（Nucleus）に各設定があります。以下は p. 358 の Linux 例です。架空の認証値はプレースホルダーで表記しています。[本文 pp. 357–359][p355] ｜ [通信先とプロキシ](../security/connectivity.md#ポートとプロキシの設定)

   ```yaml
   ---
   services:
     aws.greengrass.Nucleus:
       version: "2.18.4"
       configuration:
         mqtt:
           port: 443
         greengrassDataPlanePort: 443
         networkProxy:
           noProxyAddresses: "http://192.168.0.1,www.example.com"
           proxy:
             url: "http://my-proxy-server:1100"
             username: "<PROXY_USERNAME>"
             password: "<PROXY_PASSWORD>"
     aws.greengrass.FleetProvisioningByClaim:
       configuration:
         rootPath: "/greengrass/v2"
         awsRegion: "us-west-2"
         iotDataEndpoint: "device-data-prefix-ats.iot.us-west-2.amazonaws.com"
         iotCredentialEndpoint: "device-credentials-prefix.credentials.iot.us-west-2.amazonaws.com"
         iotRoleAlias: "GreengrassCoreTokenExchangeRoleAlias"
         provisioningTemplate: "GreengrassFleetProvisioningTemplate"
         claimCertificatePath: "/greengrass/v2/claim-certs/claim.pem.crt"
         claimCertificatePrivateKeyPath: "/greengrass/v2/claim-certs/claim.private.pem.key"
         rootCaPath: "/greengrass/v2/AmazonRootCA1.pem"
         templateParameters:
           ThingName: "MyGreengrassCore"
           ThingGroupName: "MyGreengrassCoreGroup"
         mqttPort: 443
         proxyUrl: "http://my-proxy-server:1100"
         proxyUserName: "<PROXY_USERNAME>"
         proxyPassword: "<PROXY_PASSWORD>"
   ```

   HTTPS プロキシにはプラグイン 1.1.0 以降と Nucleus v2.5.0 以降が必要です。プラグインの設定に加えて、トップレベルの `system.rootCaPath` を指定し、信頼するルート CA ファイルにプロキシの CA 証明書も追加します。[本文 pp. 359–360、386][p359]

   ```text
   ---
   system:
     rootCaPath: "/greengrass/v2/AmazonRootCA1.pem"
   services:
     ...
   ```

3. `--trusted-plugin` でプラグイン JAR、`--init-config` で部分設定を渡して実行します。`-Droot` をルートフォルダー、`GreengrassInstaller` を展開先に置き換えます。`-Dlog.store=FILE` はファイルログ、`--setup-system-service true` はシステムサービスのセットアップを指定します。[本文 pp. 360–361][p359]

   ```bash
   sudo -E java -Droot="/greengrass/v2" -Dlog.store=FILE \
     -jar ./GreengrassInstaller/lib/Greengrass.jar \
     --trusted-plugin ./GreengrassInstaller/aws.greengrass.FleetProvisioningByClaim.jar \
     --init-config ./GreengrassInstaller/config.yaml \
     --component-default-user ggc_user:ggc_group \
     --setup-system-service true
   ```

   サービスのセットアップと起動が成功すると `Successfully set up Nucleus as a system service` と出力します。サービス設定を選ばず正常にインストールした場合、成功メッセージは出ません。`--provision true` を指定しない場合は `deploy-dev-tools` 引数で開発ツールを配布できません。Greengrass CLI の直接デプロイを参照してください。

4. `ls /greengrass/v2` でルートを確認します。成功時は `config`、`packages`、`logs` などのフォルダーができます。サービスとして導入した場合はインストーラーが起動し、それ以外では手動起動します。[本文 pp. 361–362][p359]

[Core の起動][run] ｜ [Core の設定][configure] ｜ [コンポーネント開発][develop] ｜ [コンポーネントのデプロイ][deploy] ｜ [Greengrass CLI][gg-cli]

## AWS 側のリソース準備

インストールに先立ち一度実施する準備です。トークン交換用 IAM ロールとその AWS IoT ロールエイリアス、運用時の IoT ポリシー、フリートプロビジョニングテンプレート、クレーム証明書と秘密鍵、クレームに付ける IoT ポリシーを用意します。運用時の IoT ポリシーは、共有ポリシーを事前作成するか、テンプレートにポリシードキュメントを定義して各端末向けに作成します。モノグループを指定する場合、グループは事前に存在する必要があります。テンプレートが扱うリソースを作成・更新するための IAM ロールも用意します。[本文 pp. 362–364][p362] ｜ [AWS のリソース準備][setup]

### トークン交換ロールを作成する

デバイスは AWS IoT 認証情報プロバイダーから一時 AWS 認証情報を取得し、CloudWatch Logs へのログ送信などを行います。独自コンポーネントの S3 アーティファクトへのアクセスは権限を別途付与します。エイリアスの参照先を変えることで、デバイスの設定を保ったままロールを変更できます。設定済みコアデバイスのロールとエイリアスの再利用も可能です。[本文 pp. 364–369][p364] ｜ [コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可) ｜ [AWS サービスへの直接呼び出しの認可][role-alias]

1. IAM ロールを作成します。
   1. `nano device-role-trust-policy.json` などで信頼ポリシーを書きます。引き受けるサービスは `credentials.iot.amazonaws.com` です。

      ```json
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
      ```

   2. 以下でロールを作ります。ロール名は作成する名前に置き換えます。成功応答の `Role` には `Path`、`RoleName`、`RoleId`、`Arn`、`CreateDate`、`AssumeRolePolicyDocument` が含まれます。次のエイリアス作成に使うのは `Role.Arn` です。[本文 pp. 365–366][p364]

      ```bash
      aws iam create-role --role-name GreengrassV2TokenExchangeRole --assume-role-policy-document file://device-role-trust-policy.json
      ```

      p. 366 の成功レスポンス例です。原典で欠けている外側の閉じ括弧を補っています。

      ```json
      {
        "Role": {
          "Path": "/",
          "RoleName": "GreengrassV2TokenExchangeRole",
          "RoleId": "AROAZ2YMUHYHK5OKM77FB",
          "Arn": "arn:aws:iam::123456789012:role/GreengrassV2TokenExchangeRole",
          "CreateDate": "2021-02-06T00:13:29+00:00",
          "AssumeRolePolicyDocument": {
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
        }
      }
      ```

   3. `nano device-role-access-policy.json` などでロールの権限ポリシーを書きます。[本文 pp. 366–367][p364]

      ```json
      {
        "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Action": [
              "logs:CreateLogGroup",
              "logs:CreateLogStream",
              "logs:PutLogEvents",
              "logs:DescribeLogStreams",
              "s3:GetBucketLocation"
            ],
            "Resource": "*"
          }
        ]
      }
      ```

      > [!NOTE]
      > このポリシーが付与する S3 権限はバケットの場所の取得です。アーティファクトの取得には追加の権限が必要です。バケットが未作成なら、作成後に許可を追加できます。[S3 アーティファクトの権限](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)

   4. ポリシー名を置き換えてポリシーを作ります。成功応答は `Policy` の `PolicyName`、`PolicyId`、`Arn`、`Path`、`DefaultVersionId`、`AttachmentCount`、`PermissionsBoundaryUsageCount`、`IsAttachable`、`CreateDate`、`UpdateDate` を返す例です。[本文 pp. 367–368][p364]

      ```bash
      aws iam create-policy --policy-name GreengrassV2TokenExchangeRoleAccess --policy-document file://device-role-access-policy.json
      ```

      成功時の原典レスポンス例です。

      ```json
      {
        "Policy": {
          "PolicyName": "GreengrassV2TokenExchangeRoleAccess",
          "PolicyId": "ANPAZ2YMUHYHACI7C5Z66",
          "Arn": "arn:aws:iam::123456789012:policy/GreengrassV2TokenExchangeRoleAccess",
          "Path": "/",
          "DefaultVersionId": "v1",
          "AttachmentCount": 0,
          "PermissionsBoundaryUsageCount": 0,
          "IsAttachable": true,
          "CreateDate": "2021-02-06T00:37:17+00:00",
          "UpdateDate": "2021-02-06T00:37:17+00:00"
        }
      }
      ```

   5. ロール名と直前の IAM ポリシーの ARN を指定してアタッチします。成功時の出力はありません。[本文 p. 368][p364]

      ```bash
      aws iam attach-role-policy --role-name GreengrassV2TokenExchangeRole --policy-arn arn:aws:iam::123456789012:policy/GreengrassV2TokenExchangeRoleAccess
      ```

2. エイリアス名と手順 1 のトークン交換ロールの ARN を指定してエイリアスを作ります。成功応答の `roleAlias` は端末の設定、`roleAliasArn` は IoT ポリシーのリソース指定に使います。作成者にはトークン交換ロールを AWS IoT に渡す権限が必要です。エラー時は [IAM のロールを渡す権限][passrole]を確認します。[本文 pp. 368–369][p364]

   ```bash
   aws iot create-role-alias --role-alias GreengrassCoreTokenExchangeRoleAlias --role-arn arn:aws:iam::123456789012:role/GreengrassV2TokenExchangeRole
   ```

   ```json
   {
     "roleAlias": "GreengrassCoreTokenExchangeRoleAlias",
     "roleAliasArn": "arn:aws:iot:us-west-2:123456789012:rolealias/GreengrassCoreTokenExchangeRoleAlias"
   }
   ```

### AWS IoT ポリシーを作成する

運用ポリシーは個体証明書に付けます。共通ポリシーとして事前作成する手順です。デバイスごとに新しいポリシーを作る場合は、この手順を省き、テンプレートでポリシードキュメントを定義します。原典例は全 MQTT トピックと Greengrass 操作を許可しており、用途に応じて絞り込めます。`iot:AssumeRoleWithCertificate` の対象はトークン交換ロールを参照するロールエイリアスの ARN です。[本文 pp. 369–371][p369] ｜ [コアデバイスの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)

1. `nano greengrass-v2-iot-policy.json` などでファイルを作成し、`iot:AssumeRoleWithCertificate` の ARN を実際に作成したエイリアスの ARN に対応させます。原典は入力例に `us-east-1`、応答例に `us-west-2` を使っています。構成時は利用する一つのリージョンの値で揃えます。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "iot:Publish",
           "iot:Subscribe",
           "iot:Receive",
           "iot:Connect",
           "greengrass:*"
         ],
         "Resource": [
           "*"
         ]
       },
       {
         "Effect": "Allow",
         "Action": "iot:AssumeRoleWithCertificate",
         "Resource": "arn:aws:iot:us-east-1:123456789012:rolealias/GreengrassCoreTokenExchangeRoleAlias"
       }
     ]
   }
   ```

2. ポリシー名を置き換えて作成します。成功応答例には `policyName`、`policyArn`、`policyDocument`（ポリシーを格納した文字列）、`policyVersionId`（例は文字列の `"1"`）があります。テンプレートの `PolicyName` には名前を渡します。

   ```bash
   aws iot create-policy --policy-name GreengrassV2IoTThingPolicy --policy-document file://greengrass-v2-iot-policy.json
   ```

   以下は原典の成功レスポンス例です。`policyDocument` の改行を JSON 文字列のエスケープ表現に整えています。

   ```json
   {
     "policyName": "GreengrassV2IoTThingPolicy",
     "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy",
     "policyDocument": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": [\n        \"iot:Publish\",\n        \"iot:Subscribe\",\n        \"iot:Receive\",\n        \"iot:Connect\",\n        \"greengrass:*\"\n      ],\n      \"Resource\": [\n        \"*\"\n      ]\n    },\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": \"iot:AssumeRoleWithCertificate\",\n      \"Resource\": \"arn:aws:iot:us-west-2:123456789012:rolealias/GreengrassCoreTokenExchangeRoleAlias\"\n    }\n  ]\n}",
     "policyVersionId": "1"
   }
   ```

### フリートプロビジョニングテンプレートを作成する

テンプレートは AWS IoT モノ、ポリシー、証明書を定義します。運用ポリシーは既存ポリシー名または個別に作るポリシードキュメントを指定し、証明書の関連付けには `AWS::IoT::Certificate::Id` を参照します。既存のモノグループを指定すると、コアは初回接続時に所属グループごとの Greengrass デプロイを受け取ります。AWS IoT がテンプレートに従ってリソースを作成・更新できるよう、サービスが引き受ける IAM ロールを設定します。[本文 pp. 372–378][p372] ｜ [プロビジョニングテンプレート][templates] ｜ [ジャストインタイムプロビジョニング][jitp] ｜ [デプロイ][deploy]

1. テンプレートのプロビジョニング用 IAM ロールを準備します。
   1. `nano aws-iot-trust-policy.json` などで信頼ポリシーを書きます。引き受けるサービスは `iot.amazonaws.com` です。

      ```json
      {
        "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Principal": {
              "Service": "iot.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
          }
        ]
      }
      ```

   2. ロール名を置き換えて作成します。p. 374 の成功応答として掲載されたブロックは `Version` と `Statement` を持つ IoT ポリシー形式で、作成した IAM ロールの ARN を示していません。テンプレート作成に使うロール ARN は [IAM CLI の create-role 応答][create-role]の `Role.Arn` を確認します。

      ```bash
      aws iam create-role --role-name GreengrassFleetProvisioningRole --assume-role-policy-document file://aws-iot-trust-policy.json
      ```

      p. 374 で成功レスポンス例の位置に印刷されているポリシーです。

      ```json
      {
        "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Action": [
              "iot:Connect",
              "iot:Publish",
              "iot:Subscribe",
              "iot:Receive"
            ],
            "Resource": "*"
          }
        ]
      }
      ```

   3. AWS 管理ポリシー `AWSIoTThingsRegistration` の登録権限を確認し、管理ポリシーを使うか、用途に絞ったカスタムポリシーを作ります。
   4. ロール名を指定してアタッチします。カスタムを選んだ場合は対応する IAM ポリシー ARN を指定します。成功時の出力はありません。

      ```bash
      aws iam attach-role-policy --role-name GreengrassFleetProvisioningRole --policy-arn arn:aws:iam::aws:policy/service-role/AWSIoTThingsRegistration
      ```

2. 任意で事前プロビジョニングフックを作ります。登録リクエストのテンプレートパラメータを検証し、登録可能なデバイスの種類や台数を管理する Lambda 関数です。[本文 pp. 374–375][p372] ｜ [事前プロビジョニングフック][hook]
3. テンプレートを作ります。
   1. `nano greengrass-fleet-provisioning-template.json` などでファイルを作ります。以下は既存の共有運用ポリシーを指定する原典例です。`ThingName` がモノ名、`ThingGroupName` が既存モノグループ名になり、モノと関連付く証明書に `GreengrassV2IoTThingPolicy` が付きます。`MyThing`、`MyPolicy`、`MyCertificate` はテンプレート内での識別名です。[本文 pp. 375–377][p375]

      ```json
      {
        "Parameters": {
          "ThingName": {
            "Type": "String"
          },
          "ThingGroupName": {
            "Type": "String"
          },
          "AWS::IoT::Certificate::Id": {
            "Type": "String"
          }
        },
        "Resources": {
          "MyThing": {
            "OverrideSettings": {
              "AttributePayload": "REPLACE",
              "ThingGroups": "REPLACE",
              "ThingTypeName": "REPLACE"
            },
            "Properties": {
              "AttributePayload": {},
              "ThingGroups": [
                {
                  "Ref": "ThingGroupName"
                }
              ],
              "ThingName": {
                "Ref": "ThingName"
              }
            },
            "Type": "AWS::IoT::Thing"
          },
          "MyPolicy": {
            "Properties": {
              "PolicyName": "GreengrassV2IoTThingPolicy"
            },
            "Type": "AWS::IoT::Policy"
          },
          "MyCertificate": {
            "Properties": {
              "CertificateId": {
                "Ref": "AWS::IoT::Certificate::Id"
              },
              "Status": "Active"
            },
            "Type": "AWS::IoT::Certificate"
          }
        }
      }
      ```

      `OverrideSettings` は既存のリソースとの競合時の扱いを指定します。この例では列挙した各プロパティに `REPLACE` を指定しています。量産で同名のモノが存在する場合の判断は [A9E 向け設計補足](#a9e-向け設計補足)を参照してください。

   2. テンプレート名、説明、先に作成したプロビジョニングロールの ARN を指定します。`--enabled` で有効化します。事前フックを用意したときは、追加引数 `--pre-provisioning-hook targetArn=arn:aws:lambda:us-west-2:123456789012:function:GreengrassPreProvisioningHook` で ARN を指定します。[本文 pp. 377–378][p375]

      ```bash
      aws iot create-provisioning-template \
        --template-name GreengrassFleetProvisioningTemplate \
        --description "A provisioning template for Greengrass core devices." \
        --provisioning-role-arn "arn:aws:iam::123456789012:role/GreengrassFleetProvisioningRole" \
        --template-body file://greengrass-fleet-provisioning-template.json \
        --enabled
      ```

      ```json
      {
        "templateArn": "arn:aws:iot:us-west-2:123456789012:provisioningtemplate/GreengrassFleetProvisioningTemplate",
        "templateName": "GreengrassFleetProvisioningTemplate",
        "defaultVersionId": 1
      }
      ```

### クレーム証明書と秘密鍵を作成する

クレームは通常運用に使う個体証明書を取得するための初回登録用 X.509 証明書と秘密鍵です。クレーム証明書に、証明書発行と指定テンプレートによる登録を許可するポリシーをアタッチします。登録可能なテンプレートはこのポリシーで許可されたものに限られます。[本文 pp. 378–383][p378] ｜ [デバイスプロビジョニング MQTT API][mqtt-api]

#### クレームの注意事項

> [!IMPORTANT]
> クレーム秘密鍵は端末上を含め常に保護します。AWS は Amazon CloudWatch のメトリクスとログで不正な登録などを監視し、悪用を検出した場合はクレーム証明書を無効にしてプロビジョニングに使えないようにすることを勧めています。
>
> 登録する個体や台数を制御するため、テンプレートに任意の事前フックを設定できます。AWS の例は、Lambda で端末から渡されたテンプレートパラメータのデバイス ID をデータベースと照合します。[本文 pp. 343、363–364、378–379、385][p378] ｜ [AWS IoT のモニタリング][monitor] ｜ [事前プロビジョニングフック][hook]

1. `mkdir claim-certs` で出力先を作ります。
2. Amazon ルート CA が署名したクレーム証明書、公開鍵、秘密鍵を保存し、有効状態にします。成功応答に含まれる証明書 ARN は手順 4 の入力に使います。[本文 pp. 379–380][p378]

   ```bash
   aws iot create-keys-and-certificate \
     --certificate-pem-outfile "claim-certs/claim.pem.crt" \
     --public-key-outfile "claim-certs/claim.public.pem.key" \
     --private-key-outfile "claim-certs/claim.private.pem.key" \
     --set-as-active
   ```

3. クレーム用の IoT ポリシーを作ります。
   1. `nano greengrass-provisioning-claim-iot-policy.json` などでファイルを作ります。例のリージョン、アカウント ID、テンプレート名を、準備した AWS リソースに対応させます。`iot:Publish`・`iot:Receive` の ARN は `topic/`、`iot:Subscribe` の ARN は `topicfilter/` を指定します。この例は通常運用ポリシーとは権限の目的が異なります。[本文 pp. 380–381][p378]

      ```json
      {
        "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Action": "iot:Connect",
            "Resource": "*"
          },
          {
            "Effect": "Allow",
            "Action": [
              "iot:Publish",
              "iot:Receive"
            ],
            "Resource": [
              "arn:aws:iot:us-east-1:123456789012:topic/$aws/certificates/create/*",
              "arn:aws:iot:us-east-1:123456789012:topic/$aws/provisioning-templates/GreengrassFleetProvisioningTemplate/provision/*"
            ]
          },
          {
            "Effect": "Allow",
            "Action": "iot:Subscribe",
            "Resource": [
              "arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/certificates/create/*",
              "arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/provisioning-templates/GreengrassFleetProvisioningTemplate/provision/*"
            ]
          }
        ]
      }
      ```

   2. ポリシー名を置き換えて作成します。成功応答例には `policyName`、`policyArn`（例は `us-west-2`）、`policyDocument`（例は `us-east-1` のトピック ARN を含む文字列）、`policyVersionId`（例は `"1"`）があります。構成時は対象リージョンで揃えます。[本文 pp. 381–383][p378]

      ```bash
      aws iot create-policy --policy-name GreengrassProvisioningClaimPolicy --policy-document file://greengrass-provisioning-claim-iot-policy.json
      ```

      以下は原典の成功レスポンス例です。`policyDocument` の改行を JSON 文字列のエスケープ表現に整えています。

      ```json
      {
        "policyName": "GreengrassProvisioningClaimPolicy",
        "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassProvisioningClaimPolicy",
        "policyDocument": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": \"iot:Connect\",\n      \"Resource\": \"*\"\n    },\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": [\n        \"iot:Publish\",\n        \"iot:Receive\"\n      ],\n      \"Resource\": [\n        \"arn:aws:iot:us-east-1:123456789012:topic/$aws/certificates/create/*\",\n        \"arn:aws:iot:us-east-1:123456789012:topic/$aws/provisioning-templates/GreengrassFleetProvisioningTemplate/provision/*\"\n      ]\n    },\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": \"iot:Subscribe\",\n      \"Resource\": [\n        \"arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/certificates/create/*\",\n        \"arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/provisioning-templates/GreengrassFleetProvisioningTemplate/provision/*\"\n      ]\n    }\n  ]\n}",
        "policyVersionId": "1"
      }
      ```

4. ポリシーの名前と手順 2 のクレーム証明書の ARN を指定してアタッチします。成功時の出力はありません。クレーム証明書と秘密鍵を製造時に埋め込むか、インストール前にコピーします。[本文 p. 383][p383]

   ```bash
   aws iot attach-policy --policy-name GreengrassProvisioningClaimPolicy --target 'arn:aws:iot:us-west-2:123456789012:cert/<CLAIM_CERTIFICATE_ID>'
   ```

## プラグイン設定とリソースの対応

次のキーは `services.aws.greengrass.FleetProvisioningByClaim.configuration` 配下です。指定した値に対応する AWS リソース、Linux 上のパス、端末ごとの変更点を示します。[本文 pp. 383–387][p383] ｜ [クレーム作成 API の参照先][create-claim]

| 設定 | 対応するリソース・制約 | 量産時の扱い |
| --- | --- | --- |
| `rootPath` | Linux の Greengrass ルート。例は `/greengrass/v2`。インストーラーの `-Droot` と対応 | 同じ実行環境なら共通 |
| `awsRegion` | プラグインがリソースの登録に使うリージョン | テンプレートやエンドポイントと一致させる |
| `iotDataEndpoint` | `describe-endpoint --endpoint-type iot:Data-ATS` の `endpointAddress` | 対象アカウント・リージョン内で共通 |
| `iotCredentialEndpoint` | `describe-endpoint --endpoint-type iot:CredentialProvider` の `endpointAddress` | 同上 |
| `iotRoleAlias` | 認証情報プロバイダーが引き受けるトークン交換 IAM ロールを参照するエイリアスの**名前**。運用ポリシーにはその ARN に対する `iot:AssumeRoleWithCertificate` を指定 | 運用権限を共有する構成では共通 |
| `provisioningTemplate` | 有効なテンプレートの**名前**。モノ・IoT ポリシー・証明書の指定を持ち、クレーム用 IoT ポリシーがそのテンプレートを許可 | 対象フリートで共通 |
| `claimCertificatePath` | 登録用クレーム証明書のパス。例は `/greengrass/v2/claim-certs/claim.pem.crt` | 割り当てられたクレームを使用 |
| `claimCertificatePrivateKeyPath` | 上のクレーム証明書と対になる秘密鍵のパス。例は `/greengrass/v2/claim-certs/claim.private.pem.key`。[クレームの注意事項](#クレームの注意事項)を適用 | 配布と端末上のアクセスを管理 |
| `rootCaPath` | Amazon ルート CA 証明書のパス | 採用する信頼ストアに合わせる |
| `templateParameters` | オプションのパラメータマップ。原典のサンプルテンプレートでは `ThingName` と `ThingGroupName` を渡す | `ThingName` は端末別、`ThingGroupName` は所属先に合わせる |
| `deviceId` | オプション。初回 MQTT 接続のクライアント ID。既定はランダムな UUID | 指定する場合は接続時の ID。登録するモノ名は `templateParameters.ThingName` で渡す |
| `mqttPort` | オプション。登録時の MQTT ポート番号。既定は `8883` | ネットワーク条件に応じて指定。運用側の `mqtt.port` とそれぞれ確認 |
| `proxyUrl` | オプション。`scheme://userinfo@host:port` 形式。詳細は下記 | 登録経路で必要な場合に指定 |
| `proxyUserName` | オプション。プロキシ認証のユーザー名 | 端末に渡す認証値は保護 |
| `proxyPassword` | オプション。p. 386 の説明は「ユーザー名」となっています。Linux 設定例 p. 358 と[プラグインの README][plugin] で説明される用途はプロキシ認証のパスワード | 端末に渡す認証値は保護 |
| `csrPath` | オプション。CSR からデバイス証明書を発行する際の証明書署名要求ファイルのパス | CSR 方式を選ぶときに個体ごとに用意 |
| `csrPrivateKeyPath` | `csrPath` 指定時は必須。CSR の生成に使った秘密鍵のパス | 各 CSR に対応する鍵を設定 |
| `certificatePath` | オプション。ダウンロードした個体証明書の保存先 | 個体の永続領域に配置 |
| `privateKeyPath` | オプション。ダウンロードした個体秘密鍵の保存先 | 個体の永続領域で保護 |

`proxyUrl` の `scheme` は `http` または `https`、`host` はホスト名または IP アドレスです。任意の `port` を省略した場合は HTTP が 80、HTTPS が 443 です。任意の `userinfo` に認証情報を指定した場合、別のユーザー名・パスワード指定は無視されます。HTTPS プロキシにはプラグイン 1.1.0 以降、Nucleus v2.5.0 以降、`system.rootCaPath` の指定、およびルート CA ファイルへのプロキシ CA の追加が必要です。[本文 pp. 359–360、386][p386]

テンプレート側では `Parameters.ThingName` が `MyThing.Properties.ThingName`、`Parameters.ThingGroupName` が `MyThing.Properties.ThingGroups` に解決されます。`Parameters.AWS::IoT::Certificate::Id` は AWS IoT が初回の証明書発行と登録で扱う ID で、`MyCertificate.Properties.CertificateId` が参照します。これは端末から個体入力として渡す項目とは区別します。証明書は `Status: "Active"` になり、テンプレートの `MyPolicy.Properties.PolicyName` で示す運用ポリシーがその証明書に付きます。[本文 pp. 372、375–377][p375] ｜ [テンプレートのパラメータ][template-params] ｜ [デバイスプロビジョニング MQTT API][mqtt-api]

### プラグインの変更ログ

| バージョン | 変更 |
| --- | --- |
| 1.2.2 | バグ修正と機能向上<br>• カスタムコアデバイス証明書 (`certificatePath`) とプライベートキー (`privateKeyPath`) パスのサポートを追加しました。 |
| 1.2.1 | バグ修正と機能向上<br>• Greengrass nucleus のスタートアップ中にフリートプロビジョニングプラグインがオフラインになる問題を修正しました。フリートプロビジョニングプラグインは MQTT 接続コールを無期限に再試行するようになりました。 |
| 1.2.0 | バグ修正と機能向上<br>• プライベートキーの設定可能なパスを使用した証明書署名リクエストを介するデバイスプロビジョニングのサポートを追加しました。<br>• 軽微な修正と改善。 |

[本文 p. 387][p387]。対象ページに脚注はありません。変更ログの続きは [本文 p. 388 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=412)を参照してください。

## A9E 向け設計補足

### 初回登録から個体証明書での接続まで

```mermaid
flowchart TD
    A["製造・導入時<br/>クレーム証明書と秘密鍵を配布"] --> B["A9E のプラグイン<br/>クレームで初回 MQTT 接続"]
    C["クレーム用 IoT ポリシー<br/>クレーム証明書にアタッチ"] -->|"証明書発行と指定テンプレートの登録を許可"| B
    B --> D["AWS IoT で個体証明書を発行<br/>通常の例では個体秘密鍵も取得"]
    D --> E["登録要求<br/>所有権トークンと ThingName・ThingGroupName"]
    E --> F{"事前フックを設定済みか"}
    F -->|"はい"| G{"パラメータの照合を許可したか"}
    G -->|"いいえ"| H["登録を拒否"]
    F -->|"いいえ"| I["AWS IoT が指定テンプレートを評価"]
    G -->|"はい"| I
    J["テンプレート用 IAM ロール<br/>iot.amazonaws.com が引き受け"] -->|"リソース準備・更新権限"| I
    I --> K["個体のモノ<br/>ThingName と既存モノグループの所属"]
    I --> L["個体の X.509 証明書を有効化<br/>AWS::IoT::Certificate::Id で参照"]
    I --> M["運用用 AWS IoT ポリシー<br/>共有参照または個体別作成"]
    L -->|"プリンシパルとして関連付け"| K
    M -->|"アタッチ"| L
    L -->|"登録成功後"| N["個体証明書と対応する秘密鍵で<br/>コアが通常接続"]
    N --> O["認証情報プロバイダー経由で<br/>エイリアスが参照するロールの一時認証情報を取得"]
```

**補足図「クレームによる初回登録と個体資格情報の関連付け」**。作図根拠は原典「フリートプロビジョニングを使って をインストールする」pp. 340–341、354、362–364、372–383、383–387 の文章と設定例です。原典の図番号・図題はありません。登録要求の所有権トークンとフックの拒否分岐は補足の AWS IoT Core 仕様に基づきます。[原典 p. 340][p340] ｜ [テンプレート pp. 372–378][p372] ｜ [MQTT API][mqtt-api] ｜ [事前フック][hook]

### 選択肢と適用条件

| 設計判断 | 適用条件と判断材料 | 原典 |
| --- | --- | --- |
| クレーム方式を使用 | Linux 環境で Nucleus v2.4.0 以降を使い、初回登録までクレーム秘密鍵を保護できる。複数台共有が可能。漏えい時は同じクレームを持つ未登録端末に影響 | 導入、pp. 340–341、クレーム、pp. 378–379 |
| 鍵の HSM 保管が必要 | Nucleus のクレームプラグインは HSM 格納非対応。Nucleus の手動方式を検討する。Lite v2.5.0 以降の TPM は Lite のネイティブ方式の条件 | 導入、p. 341 |
| 運用ポリシーを共有／個体別に作成 | 共有なら既存のポリシー名を参照し、フリート一括で管理。個体別ならテンプレートのポリシードキュメントから作成し、個体ごとの権限を管理 | リソース準備、pp. 363、369–372、384 |
| モノグループを指定／指定しない | 指定する場合はグループを先に用意し、初回接続で受け取る既存デプロイの対象を確認。この例のテンプレートには `ThingGroupName` を渡す。指定しない設計ではテンプレートからその参照と不要な入力を外す | テンプレート、pp. 372、375–376 |
| 事前フックを使用 | 許可された台帳・台数・所属先を検証する場合に選択。個体識別子を申告するだけでは物理個体の真正性が確定しないため、量産での識別子の取得・照合方法も決める | クレーム、pp. 343、363–364、378–379、385、テンプレート pp. 374–378 |
| AWS 発行の鍵を受領／CSR で発行 | 基本例は AWS IoT で発行された証明書と秘密鍵を取得。CSR を使う場合はプラグイン 1.2.0 以降で端末ごとの CSR とそれを生成した秘密鍵を指定 | 導入、p. 340、プラグイン設定と変更ログ、pp. 386–387 |
| 標準接続／443・プロキシ | プラグイン MQTT 既定は 8883。443・プロキシを使うなら登録時と運用時の両方に指定。HTTPS の場合は版と CA の各条件を満たす | インストール、pp. 357–360、プラグイン設定、p. 386 |

CSR を使う設計では、クレーム用ポリシーの発行先も選んだ MQTT API に合わせます。p. 381 の例が許可する証明書発行系列は `$aws/certificates/create/` です。CSR の発行には `$aws/certificates/create-from-csr/` 系列と、使用するペイロード形式・応答トピックに対する許可を確認します。[デバイスプロビジョニング MQTT API][mqtt-api]

### 2 台を登録する合成例

同一フリートの 2 台を既存のモノグループ `a9e-demo-line-01` に所属させ、共有運用ポリシーを使う設計例です。次の台帳 ID は合成値です。採用する識別子とモノ名の変換を台帳に記録し、名前の衝突、すでに登録済みの個体、所属誤りを登録前に検査します。`REPLACE` を含む原典例では、既存モノに対する再登録や交換の扱いを工場の運用として決めます。

| 照合項目 | 合成端末 1 | 合成端末 2 |
| --- | --- | --- |
| 製造台帳で採番した個体 ID | `DEMO-0001` | `DEMO-0002` |
| `templateParameters.ThingName` | `a9e-demo-0001` | `a9e-demo-0002` |
| `templateParameters.ThingGroupName` | `a9e-demo-line-01` | `a9e-demo-line-01` |
| AWS IoT のモノに付く個体証明書 ID | `<DEVICE_CERTIFICATE_ID_1>` | `<DEVICE_CERTIFICATE_ID_2>` |
| 証明書に付く運用 IoT ポリシー | `GreengrassV2IoTThingPolicy` | `GreengrassV2IoTThingPolicy` |
| Greengrass のコアデバイス一覧で照合する名前 | `a9e-demo-0001` | `a9e-demo-0002` |

下記は上の Linux 部分設定の `templateParameters` だけを差し替える断片です。共通設定（リージョン、エンドポイント、ロールエイリアス、テンプレート、クレーム参照パス、CA）は合成フリート内で共通とします。

```yaml
templateParameters:
  ThingName: "a9e-demo-0001"
  ThingGroupName: "a9e-demo-line-01"
```

```yaml
templateParameters:
  ThingName: "a9e-demo-0002"
  ThingGroupName: "a9e-demo-line-01"
```

登録後の照合手順は、端末の Greengrass ルートの有効な設定とログでモノ名・個体証明書の参照先を確認し、AWS IoT のモノ詳細でそれぞれのプリンシパルと所属グループを照合する順です。AWS IoT の証明書詳細では、端末ごとに異なる証明書 ID、状態が `ACTIVE`、運用ポリシーのアタッチを確認します。Greengrass のコアデバイス一覧では、対応するモノ名で登録されたコアと接続状態を確認します。照合記録には個体 ID、モノ名、証明書 ID、グループ、確認結果を残します。[原典のインストール確認 p. 362][p362] ｜ [証明書とモノの確認先](../security/device-identity.md#a9e-1-台を登録する架空例)

登録用クレームはアクセス制御した配布経路で払い出し、端末上の秘密鍵を実行に必要な主体だけが読めるようにします。共有の粒度、棚卸し、保持期間、入れ替え、悪用検知時の無効化と未登録端末への代替配布を決めます。個体秘密鍵は端末ごとに保護して再利用を避け、永続領域への保存、交換、失効、修理時の対応を決めます。台帳、ログ、共通イメージやリポジトリには実際の秘密鍵やプロキシ認証値を残さず、台帳は証明書 ID で照合します。[原典のクレーム保護 pp. 378–379][p378] ｜ [証明書の交換、無効化、失効](../security/certificate-management.md#証明書の交換無効化失効)

### 資料から確定できない A9E 固有の条件

- 識別子の取得元、製造台帳の採番・重複防止、既存モノへの再登録、初期化・修理・交換時の引き継ぎと証明書処理。
- 採用する ABOS 版とホスト／コンテナの配置、JDK と依存関係、サービス管理と自動起動、証明書・設定・ログの永続領域。製品マニュアル v1.18.0 §3.7.4.6 の ABOS ホストは OpenRC を扱うため、原典の systemd 例を採用できるかは実行環境ごとに判断します。
- 初回登録の作業場所・ネットワーク、フリートの境界、クレームを共有する単位、秘密鍵の配布権限と保管、監視と無効化の責任者、事前フックの照合方法。

[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [A9E 製品マニュアル v1.18.0](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf)

### 未実施の確認

実機へのクレーム配布、Linux インストールと起動、接続や再起動時の永続性、AWS IoT への登録と証明書の発行・関連付け、事前フックと無効化時の実際の挙動は未確認です。この作業で扱う確認範囲は、原典照合、ローカルでの Markdown・Mermaid 表示、および合成入力の設定構造と照合先です。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[p340]: ../../../../greengrass-v2-developer-guide.pdf#page=364
[p341]: ../../../../greengrass-v2-developer-guide.pdf#page=365
[p342]: ../../../../greengrass-v2-developer-guide.pdf#page=366
[p345]: ../../../../greengrass-v2-developer-guide.pdf#page=369
[p350]: ../../../../greengrass-v2-developer-guide.pdf#page=374
[p353]: ../../../../greengrass-v2-developer-guide.pdf#page=377
[p354]: ../../../../greengrass-v2-developer-guide.pdf#page=378
[p355]: ../../../../greengrass-v2-developer-guide.pdf#page=379
[p359]: ../../../../greengrass-v2-developer-guide.pdf#page=383
[p362]: ../../../../greengrass-v2-developer-guide.pdf#page=386
[p364]: ../../../../greengrass-v2-developer-guide.pdf#page=388
[p369]: ../../../../greengrass-v2-developer-guide.pdf#page=393
[p372]: ../../../../greengrass-v2-developer-guide.pdf#page=396
[p375]: ../../../../greengrass-v2-developer-guide.pdf#page=399
[p378]: ../../../../greengrass-v2-developer-guide.pdf#page=402
[p383]: ../../../../greengrass-v2-developer-guide.pdf#page=407
[p386]: ../../../../greengrass-v2-developer-guide.pdf#page=410
[p387]: ../../../../greengrass-v2-developer-guide.pdf#page=411
[install]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/fleet-provisioning.html
[setup]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/fleet-provisioning-setup.html
[claim]: https://docs.aws.amazon.com/iot/latest/developerguide/provision-wo-cert.html#claim-based
[templates]: https://docs.aws.amazon.com/iot/latest/developerguide/provision-template.html
[template-params]: https://docs.aws.amazon.com/iot/latest/developerguide/provision-template.html#parameters-section
[jitp]: https://docs.aws.amazon.com/iot/latest/developerguide/jit-provisioning.html
[hook]: https://docs.aws.amazon.com/iot/latest/developerguide/pre-provisioning-hook.html
[mqtt-api]: https://docs.aws.amazon.com/iot/latest/developerguide/fleet-provision-api.html
[monitor]: https://docs.aws.amazon.com/iot/latest/developerguide/monitoring_overview.html
[create-claim]: https://docs.aws.amazon.com/iot/latest/apireference/API_CreateProvisioningClaim.html
[role-alias]: https://docs.aws.amazon.com/iot/latest/developerguide/authorizing-direct-aws.html
[passrole]: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_passrole.html
[create-role]: https://docs.aws.amazon.com/cli/latest/reference/iam/create-role.html#output
[args]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-installer.html
[jvm]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html#configure-jvm-options
[run]: https://docs.aws.amazon.com/greengrass/v2/developerguide/run-greengrass-core-v2.html
[configure]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html
[develop]: https://docs.aws.amazon.com/greengrass/v2/developerguide/develop-greengrass-components.html
[deploy]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html
[gg-cli]: https://docs.aws.amazon.com/greengrass/v2/developerguide/gg-cli.html
[plugin]: https://github.com/aws-greengrass/aws-greengrass-fleet-provisioning-by-claim
[core-license]: https://greengrass-release-license.s3.us-west-2.amazonaws.com/greengrass-license-v1.pdf
