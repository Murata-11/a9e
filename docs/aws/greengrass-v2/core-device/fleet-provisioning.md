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

出典は AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』日本語 PDF（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates）と対応する AWS 公開版です。AWS 公開文書の改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、掲載する AWS コード例は [MIT-0](https://spdx.org/licenses/MIT-0.html) に従います。PDF の改行・字下げと日本語の語順を整え、見出し・表・相互参照を Markdown 用に編集しました。説明は独自の文章で記述し、注意事項は本文で現れる各箇所に掲載しています。紙面の折り返し・字下げと、表・リスト・コードフェンスへの変換は表示上の編集です。pp. 371、382–383 の応答例は、入れ子のポリシー文書を JSON 文字列のまま保持するため改行をエスケープしています。p. 366 の原典出力と補正版、p. 386 の項目説明と公開実装資料による説明は各箇所に併記しています。

p. 358 の公開例にあるプロキシの架空認証値4項目に限り、承認済みの例外としてプレースホルダーを使います。p. 383 の証明書 ARN は、個別 ID の扱いを該当手順に記載しています。A9E 向けの対応列、補足図、合成例はこの文書で追加した説明です。外部資料の本文や画像は転載せず、参照リンクを掲載しています。[対象 PDF][p340] ｜ [AWS 公開版のインストール][install] ｜ [AWS 公開版のリソース準備][setup] ｜ [AWS Site Terms](https://aws.amazon.com/terms/)

## 導入と前提条件

Greengrass nucleus コンポーネント v2.4.0 以降で利用できます。

AWS IoT フリートプロビジョニングでは、デバイスが AWS IoT に初めて接続したときに、X.509 デバイス証明書と秘密鍵を生成して安全にデバイスへ配信するように設定できます。AWS IoT は Amazon ルート認証局（CA）が署名したクライアント証明書を提供します。フリートで登録するコアデバイスのモノグループ、モノタイプ、権限を設定できます。各デバイスの登録方法はテンプレートで定義し、プロビジョニング時に作成するモノ、ポリシー、証明書リソースを指定します。[本文 p. 340][p340] ｜ [プロビジョニングテンプレート][templates]

Greengrass のフリートプロビジョニングプラグインを使うと、AWS IoT フリートプロビジョニングが作成した AWS リソースで Core ソフトウェアをインストールできます。プラグインはクレーム方式を使用し、デバイスはクレーム証明書と秘密鍵で登録して、通常運用に使う一意の X.509 デバイス証明書と秘密鍵を取得します。クレームのペアは製造時に埋め込むことができ、複数台で同じペアを使えます。設置先で端末がオンラインになったときに各端末をアクティブにできます。[本文 p. 340][p340] ｜ [クレームによるプロビジョニング][claim]

> [!NOTE]
> Nucleus のクレームプラグインは証明書・秘密鍵の HSM 保管に対応していません。Nucleus で HSM を使う場合は手動プロビジョニングを選びます。Nucleus Lite v2.5.0 以降ではネイティブのフリートプロビジョニングで TPM を利用できます。[本文 p. 341][p341] ｜ [保管方式](../security/certificate-management.md#保管方式と発行元の選択)

フリートプロビジョニングで Core ソフトウェアをインストールする前に、AWS IoT がコアデバイスの登録に使うリソースを AWS アカウントに用意します。このリソースにはテンプレート、クレーム証明書、トークン交換 IAM ロールが含まれます。一度作成すれば同じフリートの複数台で再利用できます。[本文 p. 341][p341] ｜ [AWS 側のリソース準備](#aws-側のリソース準備)

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが Core ソフトウェア v2.0 を**インストールして実行する**ための[デバイス要件](../fundamentals/a9e-requirements.md#デバイスの要件)を満たすことを確認してください。

#### 原典のトピック順

1. [前提条件](#前提条件)
2. [AWS IoT エンドポイントを取得する](#aws-iot-エンドポイントを取得する)
3. [デバイスに証明書をダウンロードする](#デバイスに証明書をダウンロードする)
4. [デバイス環境をセットアップする（Linux）](#linux-デバイスをセットアップする)
5. [AWS IoT Greengrass Core ソフトウェアをダウンロードする](#aws-iot-greengrass-core-ソフトウェアをダウンロードする)
6. [AWS IoT フリートプロビジョニングプラグインをダウンロードする](#aws-iot-フリートプロビジョニングプラグインをダウンロードする)
7. [AWS IoT Greengrass Core ソフトウェアのインストール](#core-ソフトウェアをインストールする)
8. [Greengrass コアデバイスの AWS IoT フリートプロビジョニングを設定する](#aws-側のリソース準備)
9. [AWS IoT フリートプロビジョニングプラグインを設定する](#プラグイン設定とリソースの対応)
10. [AWS IoT フリートプロビジョニングプラグインの変更ログ](#プラグインの変更ログ)

### 前提条件

実施順では先に [AWS 側のリソース準備](#aws-側のリソース準備)を済ませます。この準備を一度完了すると、フリートプロビジョニングを使って任意の台数に Core ソフトウェアをインストールできます。以下のコマンドは原典照合用です。[本文 p. 342][p342]

### AWS IoT エンドポイントを取得する

対象アカウントの AWS IoT エンドポイントを取得して保存します。デバイスはこの接続先を使って AWS IoT に接続します。[本文 p. 342][p342]

1. AWS IoT データエンドポイントを取得します。成功時は次のような応答から `endpointAddress` を保存します。

   ```bash
   aws iot describe-endpoint --endpoint-type iot:Data-ATS
   ```

   ```json
   {
     "endpointAddress": "device-data-prefix-ats.iot.us-west-2.amazonaws.com"
   }
   ```

2. AWS IoT 認証情報エンドポイントを取得します。成功時も `endpointAddress` を保存します。

   ```bash
   aws iot describe-endpoint --endpoint-type iot:CredentialProvider
   ```

   ```json
   {
     "endpointAddress": "device-credentials-prefix.credentials.iot.us-west-2.amazonaws.com"
   }
   ```

### デバイスに証明書をダウンロードする

クレーム証明書と秘密鍵は、AWS リソースをプロビジョニングして X.509 デバイス証明書を取得するリクエストの認証に使います。製造時に埋め込むか、インストール時にコピーできます。この手順では端末にクレームのペアをコピーし、Amazon ルート CA 証明書もダウンロードします。[本文 pp. 342–345][p342]

> [!IMPORTANT]
> コアデバイス上を含め、プロビジョニングクレームの秘密鍵を常に保護してください。Amazon CloudWatch のメトリクスとログで、クレーム証明書を使った未許可のデバイス登録など、不正使用の兆候を監視することを AWS は推奨しています。悪用を検出したらクレーム証明書を無効にし、その証明書でプロビジョニングできない状態にします。
>
> 登録できるデバイスの種類や台数を制御するには、テンプレートを作るときに事前プロビジョニングフックを指定できます。この Lambda 関数は登録時に端末が渡すテンプレートパラメータを検証します。例えば端末 ID をデータベースと照合し、その個体に登録を許可するか判断します。[本文 p. 343][p343] ｜ [AWS IoT のモニタリング][monitor] ｜ [事前プロビジョニングフック][hook]

1. クレーム証明書と秘密鍵を端末にコピーします。開発用コンピューターと端末で SSH・SCP が有効なら、開発用コンピューターの `claim-certs` ディレクトリから `scp` で転送できます。`device-ip-address` は端末の IP アドレスに置き換えます。

   ```bash
   scp -r claim-certs/ device-ip-address:~
   ```

2. 端末に Greengrass ルートフォルダーを作ります。後でこの場所に Core ソフトウェアをインストールします。`/greengrass/v2` は使用するフォルダーに置き換えます。

   ```bash
   sudo mkdir -p /greengrass/v2
   ```

3. Linux ではルートの親フォルダーの許可を設定します。`/greengrass` は実際の親フォルダーに置き換えます。

   ```bash
   sudo chmod 755 /greengrass
   ```

4. `claim-certs` を Greengrass ルートフォルダーへ移動します。`/greengrass/v2` は使用するルートフォルダーに置き換えます。

   ```bash
   sudo mv ~/claim-certs /greengrass/v2
   ```

5. Amazon ルート CA 証明書を取得します。AWS IoT の証明書は既定で Amazon ルート CA 証明書に関連付けられます。

   ```bash
   sudo curl -o /greengrass/v2/AmazonRootCA1.pem https://www.amazontrust.com/repository/AmazonRootCA1.pem
   ```

### Linux デバイスをセットアップする

Linux 端末を AWS IoT Greengrass V2 のコアデバイスとして使うため、次の順に環境を準備します。[本文 pp. 345–347][p345]

1. Java 8 以降が必要です。AWS は [Amazon Corretto][corretto] または [OpenJDK][openjdk] の長期サポート版を推奨しています。ディストリビューションに対応する導入コマンドを選び、`java -version` を実行して確認します。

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

#### AWS IoT Greengrass Core ソフトウェアをダウンロードする

最新版の配布先は次の手順の URL です。[本文 pp. 350–353][p350]

> [!NOTE]
> 特定版を取得する場合は `https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-version.zip` の `version` 部分をダウンロードする版に置き換えます。

1. コアデバイスで `greengrass-nucleus-latest.zip` という名前に保存します。

   ```bash
   curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-nucleus-latest.zip > greengrass-nucleus-latest.zip
   ```

   ダウンロードすると [Core ソフトウェアのライセンス契約][core-license]に同意したものとされます。

2. 任意で Greengrass nucleus のソフトウェア署名を確認します。

   > [!NOTE]
   > この署名確認は Greengrass nucleus 2.9.5 以降で利用できます。

   1. Greengrass nucleus アーティファクトに対して次を実行します。

      ```bash
      jarsigner -verify -certs -verbose greengrass-nucleus-latest.zip
      ```

   2. `jarsigner` の検証結果を読みます。署名済みの場合の出力例は `jar verified.`、未署名の場合の出力例は `jar is unsigned.` です。
   3. `-certs` を `-verify` および `-verbose` と併用すると署名者証明書の詳細も出力します。

3. ZIP を解凍します。`GreengrassInstaller` を使用する展開先に置き換えます。

   ```bash
   unzip greengrass-nucleus-latest.zip -d GreengrassInstaller && rm greengrass-nucleus-latest.zip
   ```

4. 任意で `java -jar ./GreengrassInstaller/lib/Greengrass.jar --version` を実行し、Core ソフトウェアの版を確認します。

   > [!IMPORTANT]
   > v2.4.0 より前の Nucleus はインストール後も展開フォルダー内のファイルを使うので、このフォルダーを削除しないでください。原典の最新版をダウンロードした場合は v2.4.0 以降がインストールされ、インストール後に削除できます。[本文 pp. 352–353][p350]

#### AWS IoT フリートプロビジョニングプラグインをダウンロードする

最新版の配布先は以下のコマンドの URL です。[本文 pp. 353–354][p353]

> [!NOTE]
> 特定版を取得する場合は `https://d2s8p88vqu9w66.cloudfront.net/releases/aws-greengrass-FleetProvisioningByClaim/fleetprovisioningbyclaim-version.jar` の `version` を対象版に置き換えます。各版の詳細は [変更ログ](#プラグインの変更ログ)を参照してください。

クレームプラグインはオープンソースです。コードは GitHub から参照できます。[プラグインのソース][plugin]

デバイス上でクレームプラグインを `aws.greengrass.FleetProvisioningByClaim.jar` という名前で保存します。`GreengrassInstaller` は使用するフォルダーに置き換えます。

```bash
curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/aws-greengrass-FleetProvisioningByClaim/fleetprovisioningbyclaim-latest.jar > GreengrassInstaller/aws.greengrass.FleetProvisioningByClaim.jar
```

ダウンロードすると [Core ソフトウェアのライセンス契約][core-license]に同意したものとされます。

### Core ソフトウェアをインストールする

インストーラーの引数で次の動作を指定します。[本文 pp. 354–355][p354] ｜ [インストーラー引数][args]

- プラグインで AWS リソースをプロビジョニングする部分設定ファイルからインストールします。Core ソフトウェアの設定ファイルには端末の各 Greengrass コンポーネントの設定が含まれます。インストーラーは部分設定ファイルとプラグインが作成する AWS リソースから完全な設定を作ります。
- コンポーネントを実行するシステムユーザーを `ggc_user`、Linux のシステムグループを `ggc_group` と指定します。インストーラーが端末上でユーザーとグループを作成します。
- 起動時に実行するシステムサービスとして Core ソフトウェアを設定します。この設定には Linux の systemd が必要です。

> [!NOTE]
> 搭載メモリーが限られる場合は、Nucleus の `jvmOptions` に JVM ヒープサイズのオプションを指定して Core ソフトウェアのメモリー割り当てを調整できます。[JVM オプション][jvm]

1. `java -jar ./GreengrassInstaller/lib/Greengrass.jar --version` で版を確認します。パスは展開先に置き換えます。
2. `nano GreengrassInstaller/config.yaml` などでインストーラーに渡す `config.yaml` を作り、次の Linux 用の部分設定を入れます。[本文 pp. 355–357][p355] ｜ [プラグイン設定](#プラグイン設定とリソースの対応)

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

   次の値を設定します。[本文 p. 357][p357]

   - `2.18.4` をダウンロードした Core ソフトウェアの版に置き換えます。
   - `/greengrass/v2` が現れる各箇所を Greengrass のルートフォルダーに置き換えます。
   - `us-west-2` をテンプレートなどのリソースを作成した AWS リージョンに置き換えます。
   - `iotDataEndpoint` と `iotCredentialEndpoint` に、取得したデータ用と認証情報用のエンドポイントをそれぞれ指定します。
   - `GreengrassCoreTokenExchangeRoleAlias` と `GreengrassFleetProvisioningTemplate` を、作成したロールエイリアス名とテンプレート名にそれぞれ置き換えます。
   - `claimCertificatePath` と `claimCertificatePrivateKeyPath` に、端末上のクレーム証明書と対応する秘密鍵のパスをそれぞれ指定します。
   - `templateParameters` を登録時に渡すパラメータと値に置き換えます。このテンプレート例の入力は `ThingName` と `ThingGroupName` です。

   > [!NOTE]
   > この部分設定では、ポートやネットワークプロキシなどの Nucleus オプションもカスタマイズできます。p. 358 の Linux 例は、初回登録用のプラグインと運用用の Nucleus をそれぞれ 443 / HTTP プロキシ向けに設定します。下の例では架空のプロキシ認証値4項目だけを置き換えています。[Nucleus の設定][nucleus-config] ｜ [通信先とプロキシ](../security/connectivity.md#ポートとプロキシの設定)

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

   `--setup-system-service true` を指定し、サービスのセットアップと起動が成功すると `Successfully set up Nucleus as a system service` と出力します。サービス設定を選ばず正常にインストールした場合、成功メッセージは出ません。

   > [!NOTE]
   > `--provision true` を指定せずに実行したインストーラーでは、ローカル開発ツールのデプロイに `deploy-dev-tools` 引数を使用できません。Greengrass CLI を端末に直接デプロイする手順を参照してください。[本文 p. 361][p361] ｜ [Greengrass CLI][gg-cli]

4. ルートフォルダーのファイルを確認します。成功時は `config`、`packages`、`logs` などのフォルダーがあります。[本文 pp. 361–362][p361]

   ```bash
   ls /greengrass/v2
   ```

サービスとしてインストールした場合はインストーラーが Core ソフトウェアを実行します。それ以外の場合は手動で起動します。

[Core の起動][run] ｜ [Core の設定][configure] ｜ [コンポーネント開発][develop] ｜ [コンポーネントのデプロイ][deploy] ｜ [Greengrass CLI][gg-cli]

## AWS 側のリソース準備

端末が AWS IoT に登録してコアデバイスとして動作できるように、インストールに先立ち AWS アカウント内に以下のリソースを一度用意します。[本文 pp. 362–364][p362] ｜ [AWS のリソース準備][setup]

- コアデバイスが AWS サービスを呼び出すためのトークン交換用 IAM ロール。
- トークン交換用 IAM ロールを指す AWS IoT ロールエイリアス。
- 任意で、運用中の AWS IoT および AWS IoT Greengrass の呼び出しを許可する AWS IoT ポリシーを事前に用意します。そのポリシーでは対象のロールエイリアスに対し `iot:AssumeRoleWithCertificate` を許可します。
- AWS IoT フリートプロビジョニングテンプレート。AWS IoT モノ、ポリシー、証明書の各リソースを記述します。
  - モノに既存のモノグループの一覧を指定すると、端末がオンラインになったときに各グループ向けのコンポーネントのデプロイを受け取れます。
  - AWS IoT ポリシーには既存ポリシーの名前か、ポリシードキュメントのどちらかを指定します。前者では同じポリシーでフリートの権限を管理し、後者では端末ごとに一意のポリシーを作成して個別に管理します。
  - AWS IoT 証明書は、`AWS::IoT::Certificate::Id` で参照した証明書をコアデバイスに関連付けます。[ジャストインタイムプロビジョニング][jitp]
- テンプレートで登録するための AWS IoT プロビジョニングクレーム証明書と秘密鍵。製造時に端末に埋め込んでおくと、オンラインになったときに端末が自分を登録できます。

> [!IMPORTANT]
> コアデバイス上を含め、プロビジョニングクレームの秘密鍵を常に保護してください。Amazon CloudWatch のメトリクスとログで、クレーム証明書を使った未許可のデバイス登録など、不正使用の兆候を監視することを AWS は推奨しています。悪用を検出したらクレーム証明書を無効にし、その証明書でプロビジョニングできない状態にします。
>
> 登録する端末や台数を制御するため、テンプレート作成時に事前プロビジョニングフックを指定できます。この Lambda 関数は登録時に端末が渡すテンプレートパラメータを検証します。例えば端末 ID をデータベースと照合して、個体の登録を許可するか判断します。[本文 pp. 363–364][p363] ｜ [AWS IoT のモニタリング][monitor] ｜ [事前プロビジョニングフック][hook]

- クレーム証明書にアタッチする AWS IoT ポリシー。端末にフリートプロビジョニングテンプレートで登録する権限を与えます。

設定手順は [トークン交換ロール](#トークン交換ロールを作成する)、[AWS IoT ポリシー](#aws-iot-ポリシーを作成する)、[テンプレート](#フリートプロビジョニングテンプレートを作成する)、[クレーム証明書と秘密鍵](#クレーム証明書と秘密鍵を作成する)の順です。

### トークン交換ロールを作成する

コアデバイスは AWS サービスへの呼び出しを認可する IAM サービスロールとしてトークン交換ロールを使います。デバイスは AWS IoT 認証情報プロバイダーからこのロールの一時 AWS 認証情報を取得します。これにより AWS IoT との通信、CloudWatch Logs へのログ送信、Amazon S3 上のカスタムコンポーネントのアーティファクト取得が可能になります。アーティファクト取得にはロールの権限に許可を追加します。

AWS IoT ロールエイリアスで参照先のトークン交換ロールを変えられるので、端末の設定を保ったままロールを切り替えられます。この手順で IAM ロールとロールエイリアスを作成します。既にコアデバイスを設定している場合は、そのロールとエイリアスを再利用できます。[本文 pp. 364–369][p364] ｜ [コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可) ｜ [AWS サービスへの直接呼び出しの認可][role-alias]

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

      **原典に印刷された応答例（出力の参照用、本文 p. 366）**。紙面では `Role` を閉じる括弧で終わり、外側のオブジェクトの閉じ括弧が欠けています。行の字下げを整え、括弧の有無は原典のまま示します。[本文 p. 366][p366]

      ```text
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
      ```

      **補正版（ローカルで構文確認した JSON）**。原典の例の末尾に外側の `}` を1つ追加しています。フィールド名、値、入れ子は上の例と同じです。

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
      > このポリシーが付与する S3 権限はバケットの場所の取得です。Amazon S3 のアーティファクトを定義するカスタムコンポーネントをデプロイするには、コアデバイスがアーティファクトを取得できるようにロールに許可を追加します。アーティファクト用バケットが未作成なら、作成後に許可を追加できます。[S3 アーティファクトの権限](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)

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

2. 作成するエイリアスの名前と手順 1 で作成したトークン交換ロールの ARN を指定してエイリアスを作ります。成功応答の `roleAlias` は端末の設定、`roleAliasArn` は IoT ポリシーのリソース指定に使います。[本文 pp. 368–369][p364]

   ```bash
   aws iot create-role-alias --role-alias GreengrassCoreTokenExchangeRoleAlias --role-arn arn:aws:iam::123456789012:role/GreengrassV2TokenExchangeRole
   ```

   ```json
   {
     "roleAlias": "GreengrassCoreTokenExchangeRoleAlias",
     "roleAliasArn": "arn:aws:iot:us-west-2:123456789012:rolealias/GreengrassCoreTokenExchangeRoleAlias"
   }
   ```

   > [!NOTE]
   > ロールエイリアスの作成には、トークン交換用 IAM ロールを AWS IoT に渡す許可が必要です。作成時にエラーを受け取ったら、作業する AWS ユーザーにその許可があるか確認してください。[本文 pp. 368–369][p364] ｜ [IAM のロールを渡す権限][passrole]

### AWS IoT ポリシーを作成する

AWS IoT のモノとして登録したデバイスは、デジタル証明書で AWS に認証できます。証明書に関連付けた一つ以上の AWS IoT ポリシーが、その証明書で使える許可を定めます。これらの許可で AWS IoT や AWS IoT Greengrass と通信します。

フリートプロビジョニングでは、デバイスが AWS IoT に接続してデバイス証明書を作成・取得します。テンプレートで、すべての証明書に同じポリシーを付けるか、端末ごとに新しいポリシーを作るかを指定できます。この節ではフリート共通の運用ポリシーを事前作成します。デバイスごとに新しいポリシーを作る場合は、この手順を省き、テンプレートでポリシードキュメントを定義します。

原典例はすべての MQTT トピックと Greengrass 操作を許可します。これによりカスタムアプリケーションや、将来追加される Greengrass 操作に対応できます。ユースケースに応じて許可範囲を絞れます。`iot:AssumeRoleWithCertificate` の対象はトークン交換ロールを参照するロールエイリアスの ARN です。[本文 pp. 369–371][p369] ｜ [コアデバイスの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー)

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

テンプレートには、プラグインでコアデバイスを登録する際に必要な AWS IoT リソースを定義します。

- モノリソースには既存のモノグループを一覧で指定できます。コアが Greengrass に初めて接続すると、所属する各グループのデプロイを受け取ります。端末がオンラインになった時点で最新ソフトウェアを届ける用途に使えます。
- ポリシーリソースには、フリート全体で使う既存ポリシーの名前か、デバイスごとに一意のポリシーを作成するポリシードキュメントを指定します。
- 証明書リソースでは `AWS::IoT::Certificate::Id` を参照し、コアデバイスに証明書を関連付けます。

AWS IoT がテンプレートに従って AWS アカウントの IoT リソースを作成・更新するにはアクセス許可が必要です。このために AWS IoT サービスが引き受ける IAM ロールを作成し、テンプレートの作成時に指定します。AWS の管理ポリシー `AWSIoTThingsRegistration` には登録に使う一連の許可が含まれます。用途に合わせて範囲を絞ったカスタムポリシーも選べます。[本文 pp. 372–378][p372] ｜ [プロビジョニングテンプレート][templates] ｜ [ジャストインタイムプロビジョニング][jitp] ｜ [デプロイ][deploy]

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
   1. `nano greengrass-fleet-provisioning-template.json` などでファイルを作ります。以下は既存の共有運用ポリシーを指定する原典例です。`ThingName` がモノ名、`ThingGroupName` が既存モノグループ名になり、モノと関連付く証明書に `GreengrassV2IoTThingPolicy` が付きます。[本文 pp. 375–377][p375]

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

      > [!NOTE]
      > `MyThing`、`MyPolicy`、`MyCertificate` はテンプレート内のリソース仕様を識別する任意の名前です。AWS IoT が作成するリソースにはこれらの名前は使われません。例の名前をそのまま使うか、テンプレート内で対象が分かる名前に置き換えられます。

      `OverrideSettings` は既存のリソースとの競合時の扱いを指定します。この例では列挙した各プロパティに `REPLACE` を指定しています。量産で同名のモノが存在する場合の判断は [A9E 向け設計補足](#a9e-向け設計補足)を参照してください。

   2. `GreengrassFleetProvisioningTemplate` を作成するテンプレート名に、説明をそのテンプレートの説明に、プロビジョニングロールの ARN を先に作成したロールの ARN に置き換えます。`--enabled` で有効化します。[本文 pp. 377–378][p375]

      ```bash
      aws iot create-provisioning-template \
        --template-name GreengrassFleetProvisioningTemplate \
        --description "A provisioning template for Greengrass core devices." \
        --provisioning-role-arn "arn:aws:iam::123456789012:role/GreengrassFleetProvisioningRole" \
        --template-body file://greengrass-fleet-provisioning-template.json \
        --enabled
      ```

      > [!NOTE]
      > 事前プロビジョニングフックを作成した場合は、その Lambda 関数の ARN を `--pre-provisioning-hook` で指定します。追加引数の例は `--pre-provisioning-hook targetArn=arn:aws:lambda:us-west-2:123456789012:function:GreengrassPreProvisioningHook` です。

      成功時の応答例です。

      ```json
      {
        "templateArn": "arn:aws:iot:us-west-2:123456789012:provisioningtemplate/GreengrassFleetProvisioningTemplate",
        "templateName": "GreengrassFleetProvisioningTemplate",
        "defaultVersionId": 1
      }
      ```

### クレーム証明書と秘密鍵を作成する

クレームは通常運用に使う個体証明書を取得するための初回登録用 X.509 証明書と秘密鍵です。クレーム証明書に、証明書発行と指定テンプレートによる登録を許可するポリシーをアタッチします。登録可能なテンプレートはこのポリシーで許可されたものに限られます。この手順ではクレーム証明書を作成し、前の手順で作成したテンプレートとともに使用するよう設定します。[本文 pp. 378–383][p378] ｜ [デバイスプロビジョニング MQTT API][mqtt-api]

#### クレームの注意事項

> [!IMPORTANT]
> コアデバイス上を含め、プロビジョニングクレームの秘密鍵を常に保護してください。Amazon CloudWatch のメトリクスとログで、クレーム証明書を使った未許可のデバイス登録など、不正使用の兆候を監視することを AWS は推奨しています。悪用を検出したらクレーム証明書を無効にし、その証明書でプロビジョニングできない状態にします。
>
> 登録する端末や台数を制御するため、テンプレート作成時に事前プロビジョニングフックを指定できます。この Lambda 関数は登録時に端末が渡すテンプレートパラメータを検証します。例えば端末 ID をデータベースと照合して、個体の登録を許可するか判断します。[本文 pp. 378–379][p378] ｜ [AWS IoT のモニタリング][monitor] ｜ [事前プロビジョニングフック][hook]

1. `mkdir claim-certs` で出力先を作ります。
2. Amazon ルート CA が署名したクレーム証明書、公開鍵、秘密鍵を保存し、有効状態にします。成功応答に含まれる証明書 ARN は手順 4 の入力に使います。[本文 pp. 379–380][p378]

   ```bash
   aws iot create-keys-and-certificate \
     --certificate-pem-outfile "claim-certs/claim.pem.crt" \
     --public-key-outfile "claim-certs/claim.public.pem.key" \
     --private-key-outfile "claim-certs/claim.private.pem.key" \
     --set-as-active
   ```

3. クレーム証明書を使って一意のデバイス証明書を作成し、指定テンプレートで登録できるように AWS IoT ポリシーを作ります。次のポリシーはデバイスプロビジョニング MQTT API へのアクセスを許可します。ポリシーは手順 4 でクレーム証明書にアタッチします。[デバイスプロビジョニング MQTT API][mqtt-api]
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

4. `GreengrassProvisioningClaimPolicy` をアタッチするポリシーの名前に置き換え、`--target` の ARN を手順 2 のクレーム証明書 ARN に置き換えます。成功時の出力はありません。[本文 p. 383][p383]

   ```bash
   aws iot attach-policy --policy-name GreengrassProvisioningClaimPolicy --target arn:aws:iot:us-west-2:123456789012:cert/aa0b7958770878eabe251d8a7ddd547f4889c524c9b574ab9fbf65f32248b1d4
   ```

   **p. 383 の公開例。** `--target` は AWS 公開版のサンプル証明書 ARN です。`cert/` に続く値は証明書リソースを識別し、API の秘密鍵は別の `keyPair` フィールドで返されます。実環境では `--target` を手順 2 で作成した自分のプロビジョニングクレーム証明書の ARN に差し替えます。[本文 p. 383][p383] ｜ [AWS 公開版（日本語）][setup-claim] ｜ [AWS 公開版（英語）][setup-claim-en] ｜ [Certificate API][certificate-api] ｜ [CreateKeysAndCertificate API][create-keys-api]

このクレーム証明書と対応する秘密鍵を使い、端末が Greengrass コアデバイスとして登録・プロビジョニングできるようになります。Core ソフトウェアのインストール前に、製造工程でクレームのペアを組み込むか、デバイスにコピーします。[本文 p. 383][p383] ｜ [Core ソフトウェアのインストール](#core-ソフトウェアをインストールする)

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
| `claimCertificatePath` | `provisioningTemplate` が示す登録テンプレートのクレーム証明書のパス。例は `/greengrass/v2/claim-certs/claim.pem.crt`。 | 割り当てられたクレームを使用 |
| `claimCertificatePrivateKeyPath` | `provisioningTemplate` が示す登録テンプレートのクレーム証明書秘密鍵のパス。例は `/greengrass/v2/claim-certs/claim.private.pem.key`。 | 配布と端末上のアクセスを管理 |

**`provisioningTemplate`（p. 384）**。この名前のテンプレートに AWS IoT モノ、AWS IoT ポリシー、AWS IoT 証明書を指定します。モノに既存グループの一覧を指定すると、各デバイスはオンライン時にグループ向けのコンポーネントを受け取れます。ポリシーは既存ポリシーの名前によるフリート共通管理か、ポリシードキュメントから作る個体別管理を選べます。証明書の関連付けには `AWS::IoT::Certificate::Id` を使います。[本文 p. 384][p384] ｜ [テンプレート][templates] ｜ [ジャストインタイムプロビジョニング][jitp]

**`claimCertificatePath` と `claimCertificatePrivateKeyPath`（pp. 384–385）**。指定したテンプレート用のクレーム証明書と、対応する秘密鍵のパスです。[クレーム作成 API の参照先][create-claim]

> [!IMPORTANT]
> コアデバイス上を含め、プロビジョニングクレームの秘密鍵を常に保護してください。Amazon CloudWatch のメトリクスとログで、クレーム証明書を使った未許可のデバイス登録など、不正使用の兆候を監視することを AWS は推奨しています。悪用を検出したらクレーム証明書を無効にし、その証明書でプロビジョニングできない状態にします。
>
> 登録する端末や台数を制御するため、テンプレート作成時に事前プロビジョニングフックを指定できます。この Lambda 関数は登録時に端末が渡すテンプレートパラメータを検証します。例えば端末 ID をデータベースと照合して、個体の登録を許可するか判断します。[本文 p. 385][p385] ｜ [AWS IoT のモニタリング][monitor] ｜ [事前プロビジョニングフック][hook]

| 設定 | 対応するリソース・制約 | 量産時の扱い |
| --- | --- | --- |
| `rootCaPath` | Amazon ルート CA 証明書のパス | 採用する信頼ストアに合わせる |
| `templateParameters` | オプションのパラメータマップ。原典のサンプルテンプレートでは `ThingName` と `ThingGroupName` を渡す | `ThingName` は端末別、`ThingGroupName` は所属先に合わせる |
| `deviceId` | オプション。初回 MQTT 接続のクライアント ID。既定はランダムな UUID | 指定する場合は接続時の ID。登録するモノ名は `templateParameters.ThingName` で渡す |
| `mqttPort` | オプション。登録時の MQTT ポート番号。既定は `8883` | ネットワーク条件に応じて指定。運用側の `mqtt.port` とそれぞれ確認 |
| `proxyUrl` | オプション。`scheme://userinfo@host:port` 形式。詳細は下記 | 登録経路で必要な場合に指定 |

**`templateParameters`（p. 385）**。登録テンプレートに渡すオプションのパラメータマップです。[テンプレートのパラメータ][template-params]

**`proxyUrl`（p. 386）**。オプションのプロキシ URL で、形式は `scheme://userinfo@host:port` です。HTTPS の場合はフリートプロビジョニングプラグイン 1.1.0 以降が必要です。

- `scheme` は `http` または `https` です。

  > [!IMPORTANT]
  > HTTPS プロキシを使用するコアデバイスは Greengrass nucleus v2.5.0 以降を実行する必要があります。HTTPS プロキシを設定する場合は、コアデバイスの Amazon ルート CA 証明書にプロキシサーバーの CA 証明書を追加してください。[本文 p. 386][p386] ｜ [HTTPS プロキシの信頼設定](../security/connectivity.md#ネットワークプロキシを設定する)

- `userinfo` はオプションのユーザー名とパスワードの情報です。これらを URL に含める場合、コアデバイスは別に指定したユーザー名とパスワードを無視します。
- `host` はプロキシのホスト名または IP アドレスです。
- `port` はオプションです。省略時は `http` が 80、`https` が 443 です。

| 設定 | 対応するリソース・制約 | 量産時の扱い |
| --- | --- | --- |
| `proxyUserName` | オプション。プロキシ認証のユーザー名 | 端末に渡す認証値は保護 |
| `proxyPassword` | オプション。p. 386 の説明は「ユーザー名」となっています。Linux 設定例 p. 358 と[プラグインの README][plugin] で説明される用途はプロキシ認証のパスワード | 端末に渡す認証値は保護 |
| `csrPath` | オプション。CSR からデバイス証明書を発行する際の証明書署名要求ファイルのパス | CSR 方式を選ぶときに個体ごとに用意 |
| `csrPrivateKeyPath` | 通常はオプション。`csrPath` 指定時は必須。CSR の生成に使った秘密鍵のパス | 各 CSR に対応する鍵を設定 |
| `certificatePath` | オプション。ダウンロードした個体証明書の保存先 | 個体の永続領域に配置 |
| `privateKeyPath` | オプション。ダウンロードした個体秘密鍵の保存先 | 個体の永続領域で保護 |

**`csrPath` と `csrPrivateKeyPath`（pp. 386–387）**。オプションの CSR ファイルを指定する場合は、CSR の生成に実際に使用した秘密鍵のパスも必須です。[クレームによるプロビジョニング][claim]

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
[p343]: ../../../../greengrass-v2-developer-guide.pdf#page=367
[p357]: ../../../../greengrass-v2-developer-guide.pdf#page=381
[p361]: ../../../../greengrass-v2-developer-guide.pdf#page=385
[p363]: ../../../../greengrass-v2-developer-guide.pdf#page=387
[p366]: ../../../../greengrass-v2-developer-guide.pdf#page=390
[p384]: ../../../../greengrass-v2-developer-guide.pdf#page=408
[p385]: ../../../../greengrass-v2-developer-guide.pdf#page=409
[nucleus-config]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html
[setup-claim]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/fleet-provisioning-setup.html
[corretto]: https://aws.amazon.com/corretto/
[openjdk]: https://openjdk.java.net/
[setup-claim-en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/fleet-provisioning-setup.html
[certificate-api]: https://docs.aws.amazon.com/iot/latest/apireference/API_Certificate.html
[create-keys-api]: https://docs.aws.amazon.com/iot/latest/apireference/API_CreateKeysAndCertificate.html
