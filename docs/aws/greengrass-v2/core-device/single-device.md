# Greengrass V2 コアデバイスを 1 台登録する

方式選定で自動リソースプロビジョニングを選んだ場合に、Java 版 Greengrass nucleus の Linux 向け手順を参照するページです。AWS 側で登録先と権限を決めてから、A9E の採用環境で Linux 向けの手順を適用できるか判断します。[プロビジョニング方式を選ぶ](provisioning-options.md) ｜ [A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md)

## 原典との対応

章は「AWS IoT Greengrass コアデバイスのセットアップ」です。本文ページは原典に印刷された番号です。

| 原典の節 | 本文ページ | PDF ページ |
| --- | --- | --- |
| AWS アカウントのセットアップ（原典表示「のセットアップ AWS アカウント」） | 282、見出しの直後に下記のインストール概要が始まる | [306][pdf282] |
| AWS IoT Greengrass Core ソフトウェアをインストール（自動方式の前にある導入部） | 282–284、285 冒頭 | [306–309][pdf282] |
| 自動リソースプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする | 285–286 冒頭（導入・トピック） | [309–310][pdf285] |
| デバイス環境をセットアップする › Linux デバイスをセットアップする | 286–288 冒頭 | [310–312][pdf286] |
| デバイスに AWS 認証情報を提供する | 290 後半–293 冒頭 | [314–317][pdf290] |
| AWS IoT Greengrass Core ソフトウェアをダウンロードする | 293–296 冒頭 | [317–320][pdf293] |
| AWS IoT Greengrass Core ソフトウェアのインストール | 296–301（関連情報の末尾、手動の節の直前まで） | [320–325][pdf296] |

出典は『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の日本語 PDF と対応する AWS 公開版です。Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. AWS 公開文書に基づく改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、掲載する AWS コード例は [MIT-0](https://spdx.org/licenses/MIT-0.html) です。日本語 PDF の語順と PDF 上の改行を整え、Linux と共通の記述を Markdown に改編しました。Windows 専用の手順・注記は範囲外です。架空の認証サンプル値をリポジトリの規約に沿って置き換えています。AWS 側の準備と入力の対照表、A9E 向け設計補足を追記しました。[AWS のセットアップ][setup] ｜ [インストール概要][install] ｜ [AWS の自動方式][automatic] ｜ [AWS Site Terms](https://aws.amazon.com/terms/)

## AWS アカウントのセットアップ

本文 p. 282 のこの見出しの直後に「AWS IoT Greengrass Core ソフトウェアをインストールします。」が続きます。AWS はこの見出しの下にアカウント作成の手順を掲載していません。[原典 p. 282][pdf282] ｜ [AWS のセットアップ][setup]

### インストールの概要

AWS IoT Greengrass は AWS をエッジに拡張します。エッジデバイスは生成したデータに基づいて処理を行い、管理、分析、耐久性のあるストレージに AWS クラウドを使えます。エッジデバイスに Core ソフトウェアを入れて AWS クラウドと統合します。

> [!IMPORTANT]
> ダウンロードとインストールの前に、コアデバイスが AWS IoT Greengrass Core ソフトウェア v2.0 をインストールして実行する[要件](../fundamentals/a9e-requirements.md#デバイスの要件)を満たすことを確認します。

付属のインストーラーでデバイスをコアとして設定します。実行時にルートフォルダーと AWS リージョンなどを指定できます。必要な AWS IoT・IAM リソースをインストーラーに作成させることや、カスタムコンポーネント開発用のローカル開発ツールをデプロイすることも選べます。

Core ソフトウェアが AWS クラウドに接続して処理を行うには、次のリソースが必要です。

- **AWS IoT のモノ**。モノとして登録したデバイスはデジタル証明書で認証を受け、AWS IoT と AWS IoT Greengrass に通信できます。[デバイス認証と認可](../security/device-identity.md)
- **AWS IoT モノグループ（任意）**。コアのフリートをまとめて管理します。ソフトウェアコンポーネントの配布先は個体またはグループを選択でき、追加したモノにはグループのコンポーネントを配布できます。[デプロイ][deploy]
- **IAM ロール**。コアは AWS IoT Core 認証情報プロバイダーを通じて、AWS サービスの呼び出しに必要な権限を得ます。このロールにより、AWS IoT とのやり取り、Amazon CloudWatch Logs への送信、Amazon S3 からのカスタムコンポーネントのアーティファクト取得を認可できます。[コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可)
- **AWS IoT ロールエイリアス**。コアが使用する IAM ロールを指します。ロールを変更してもデバイス設定を維持できます。[AWS サービスへの直接呼び出しの認証][role-alias]

| インストール方式 | 原典の適用条件と制約（本文 pp. 283–284） |
| --- | --- |
| クイック | 手順を最小限にしたいときに選択します。インストーラーが AWS IoT・IAM リソースを作成するため、対象アカウントに作成できる AWS 認証情報が必要です。ファイアウォールやネットワークプロキシの向こう側でのインストールには使えません。その場合は手動方式を検討します。 |
| 手動 | 必要な AWS IoT・IAM リソースを利用者が作成する場合や、ファイアウォールやプロキシの向こう側で導入する場合に選びます。インストーラーへの AWS リソース作成権限の付与が不要です。ポート 443 またはプロキシ経由の接続や、HSM、TPM、その他の暗号化要素を使った秘密鍵・証明書の保管と使用を設定できます。 |
| AWS IoT フリート | 類似するデバイスをフリートとして用意する場合や、車両やスマートホームデバイスのように購入者が後で有効化する機器に向きます。テンプレートから AWS リソースを作成し、クレーム証明書で認証して通常接続用の X.509 クライアント証明書などを得ます。製造時にクレームをハードウェアに埋め込むか書き込めます。同じクレーム証明書と鍵で複数台を登録でき、ポート 443 やプロキシも選べます。 |
| カスタム | 独自の X.509 クライアント証明書を作る場合や登録処理を細かく制御したい場合に、必要な AWS リソースを準備する Java アプリケーションを用意します。AWS はアプリケーションとインストーラーで情報を交換するための実装用インターフェイスを提供します。 |

AWS IoT Greengrass は Core ソフトウェアを実行するコンテナ環境も提供します。Docker で動かす場合は Dockerfile を使います。[Docker での実行][docker]

本文 pp. 284–285 のトピック順は、[自動](#自動リソースプロビジョニング)、[手動](provisioning-options.md#手動プロビジョニング)、[フリート](provisioning-options.md#フリートプロビジョニング)、[カスタム](provisioning-options.md#カスタムプロビジョニング)、[インストーラー引数][installer]です。

## 自動リソースプロビジョニング

インストーラーで AWS IoT のモノ、モノグループ、IAM ロール、AWS IoT ロールエイリアスを準備すると、コアを短い手順で設定できます。開発ツールもデプロイでき、そのデバイスをカスタムコンポーネントの開発・テストに使えます。リソースの準備とデプロイ作成には AWS 認証情報が必要です。デバイスに認証情報を提供できない場合は、必要な AWS リソースを先に用意する[手動方式](provisioning-options.md#手動プロビジョニング)を選べます。開発ツールは別途デプロイでき、インストール時にデバイスへ渡す権限を減らせます。

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが AWS IoT Greengrass Core ソフトウェア v2.0 のインストール・実行[要件](../fundamentals/a9e-requirements.md#デバイスの要件)を満たすことを確認します。

> [!NOTE]
> 非 root ユーザーでインストールして実行する構成には、AWS の[非 root コアデバイスの設定][non-root]を参照します。

原典のトピック順は、[環境準備](#デバイス環境をセットアップする)、[認証情報](#デバイスに-aws-認証情報を提供する)、[ダウンロード](#aws-iot-greengrass-core-ソフトウェアをダウンロードする)、[インストール](#aws-iot-greengrass-core-ソフトウェアのインストール)です。実施計画では先に AWS 側の登録先と認証経路を決めます。

### AWS 側で事前に準備するもの

| 準備項目 | AWS 側の判断・入力 | インストーラーへの渡し方 |
| --- | --- | --- |
| アカウントとリージョン | 利用を許可されたアカウントと、AWS IoT／Greengrass の検索・作成先リージョンを決めます。 | アカウントは認証情報で、リージョンは `--aws-region` で指定します。IAM ロール自体はアカウント単位です。 |
| インストール用の権限 | 採用する Nucleus 版に対応する[最小 IAM ポリシー][minimal]を基に、プロビジョニングに必要な AWS IoT・IAM 操作を実行できる主体を用意します。開発ツールをデプロイする場合だけ、同資料の `DeployDevTools` の権限も必要です。 | IAM Identity Center、引き受けた IAM ロール、IAM ユーザーのいずれかから、[該当する環境変数](#デバイスに-aws-認証情報を提供する)を渡します。 |
| リソース名と再利用の方針 | モノ名、任意のグループ名、IoT ポリシー名、トークン交換ロール名とエイリアス名を決めます。既存名を使う場合は、対象アカウント、権限、エイリアスの参照先、グループの有効なデプロイを先に照合します。 | 後述の[引数と AWS リソースの対照表](#引数と-aws-リソースの対照表)の名前を指定します。自動方式では対応するモノ、グループ、ポリシー、ロール、エイリアスを事前作成せずに進められます。 |
| カスタムコンポーネントの S3 取得権限（該当時） | アーティファクトを S3 から取得する構成では、取得用の権限をコアの IAM ロールに追加する計画を立てます。S3 バケットが未作成なら作成後に権限を追加できます。 | インストール用の認証情報の権限と、稼働時のトークン交換ロールの権限を別々に設定します。[S3 アーティファクトを取得するための権限](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限) |

## デバイス環境をセットアップする

本文 pp. 286–288 の Linux デバイス向け手順です。以下のディストリビューション別コマンドは AWS の例です。ABOS への適用条件は[設計補足](#abos-で確定が必要な条件)を参照します。

1. Core ソフトウェアの実行に必要な Java ランタイムを導入します。Java 8 以降が必要で、AWS は [Amazon Corretto](https://aws.amazon.com/corretto/) または [OpenJDK](https://openjdk.org/) の長期サポート版を推奨しています。AWS が示す導入例は次のとおりです。

   **Debian／Ubuntu ベース**

   ```sh
   sudo apt install default-jdk
   ```

   **Red Hat ベース**

   ```sh
   sudo yum install java-11-openjdk-devel
   ```

   **Amazon Linux 2**

   ```sh
   sudo amazon-linux-extras install java-openjdk11
   ```

   **Amazon Linux 2023**

   ```sh
   sudo dnf install java-11-amazon-corretto -y
   ```

   導入後は、Linux 上で実際に使われる Java の版を表示します。

   ```sh
   java -version
   ```

   Debian ベースの出力例です。

   ```text
   openjdk version "11.0.9.1" 2020-11-04
   OpenJDK Runtime Environment (build 11.0.9.1+1-post-Debian-1deb10u2)
   OpenJDK 64-Bit Server VM (build 11.0.9.1+1-post-Debian-1deb10u2, mixed mode)
   ```

2. （任意）コンポーネント実行用の既定システムユーザーとグループを作成します。`--component-default-user` を指定すると、インストール時にインストーラーに作成を任せることもできます。[インストーラー引数][installer]

   ```sh
   sudo useradd --system --create-home ggc_user
   sudo groupadd --system ggc_group
   ```

3. Core ソフトウェアの実行ユーザー（通常は root）が、任意のユーザーとグループとして `sudo` で実行できることを確認します。

   a. `/etc/sudoers` を開きます。

   ```sh
   sudo visudo
   ```

   b. 実行ユーザーの権限を AWS の例と照合します。

   ```sudoers
   root    ALL=(ALL:ALL) ALL
   ```

4. （任意）コンテナ化された Lambda 関数を実行する場合は、cgroups v1 を有効にし、メモリとデバイスの cgroups を有効にしてマウントします。コンテナ化された Lambda 関数を使わない場合は省略できます。必要な場合は次の Linux カーネルパラメーターで起動します。

   ```text
   cgroup_enable=memory cgroup_memory=1 systemd.unified_cgroup_hierarchy=0
   ```

   パラメーターの確認方法と設定方法は OS とブートローダーの資料に従い、設定を永続化します。[Lambda 関数の要件][lambda]

5. [デバイスの要件](../fundamentals/a9e-requirements.md#デバイスの要件)に従って、残りの依存関係をインストールします。

## デバイスに AWS 認証情報を提供する

本文 pp. 290–293 の手順です。インストーラーが必要な AWS IoT・IAM リソースを準備できるよう、[最小 IAM ポリシー][minimal]に従って AWS 認証情報を端末に渡します。AWS はプロビジョニングに必要な最小限の権限だけを持つ IAM ロールの一時認証情報を推奨しています。

> [!NOTE]
> インストーラーは、ここで渡した AWS 認証情報を保存・保管しません。

A9E 側の Linux シェルで、以下のうち一つを選択します。例の値はプレースホルダーです。

- **IAM Identity Center の一時認証情報（推奨）**。Identity Center から、選択したロールに対応するアクセスキー ID、シークレットアクセスキー、セッショントークンを取得します。[一時認証情報の手動更新][identity-center]

  ```sh
  export AWS_ACCESS_KEY_ID="<ACCESS_KEY_ID>"
  export AWS_SECRET_ACCESS_KEY="<SECRET_ACCESS_KEY>"
  export AWS_SESSION_TOKEN="<SESSION_TOKEN>"
  ```

- **引き受けた IAM ロールの一時認証情報**。ロールのセッションからアクセスキー ID、シークレットアクセスキー、セッショントークンを取得します。[一時認証情報のリクエスト][sts]

  ```sh
  export AWS_ACCESS_KEY_ID="<ACCESS_KEY_ID>"
  export AWS_SECRET_ACCESS_KEY="<SECRET_ACCESS_KEY>"
  export AWS_SESSION_TOKEN="<SESSION_TOKEN>"
  ```

- **IAM ユーザーの長期認証情報**。アクセスキー ID とシークレットアクセスキーを取得します。プロビジョニング専用の IAM ユーザーを用意して後から削除することもできます。付与する権限は[最小 IAM ポリシー][minimal]を参照します。[IAM ユーザーのアクセスキー管理][iam-keys]

  ```sh
  export AWS_ACCESS_KEY_ID="<ACCESS_KEY_ID>"
  export AWS_SECRET_ACCESS_KEY="<SECRET_ACCESS_KEY>"
  ```

  プロビジョニング用に作成したユーザーは、作業後に削除できます（任意）。既存ユーザーのキーを使った場合、古い値が無効になるようキーを更新できます（任意）。[アクセスキーの更新][rotate-keys]

## AWS IoT Greengrass Core ソフトウェアをダウンロードする

本文 pp. 293–296 の手順です。最新の配布物は [greengrass-nucleus-latest.zip][zip] です。

> [!NOTE]
> 特定のバージョンを取得する場合は、下記 URL の `version` を必要な版に置き換えます。
>
> `https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-version.zip`

1. コアデバイス上で `greengrass-nucleus-latest.zip` にダウンロードします。

   ```sh
   curl -s https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-nucleus-latest.zip > greengrass-nucleus-latest.zip
   ```

   ダウンロードすると [Greengrass Core ソフトウェアのライセンス契約][core-license]に同意したものと見なされます。

2. （任意）Nucleus の配布 ZIP の署名を確認します。

   > [!NOTE]
   > 署名検証は Greengrass nucleus バージョン 2.9.5 以降で利用できます。

   a. 次のコマンドでアーティファクトの署名を検証します。

   ```sh
   jarsigner -verify -certs -verbose greengrass-nucleus-latest.zip
   ```

   b. 出力から署名の有無を判断します。署名されている ZIP では `jar verified.`、署名されていない ZIP では `jar is unsigned.` が表示されます。

   c. `-verify` と `-verbose` に加えて `-certs` を指定すると、署名者証明書の詳細も出力されます。

3. ZIP をデバイス上で解凍します。`GreengrassInstaller` は使用するフォルダー名に置き換えます。

   ```sh
   unzip greengrass-nucleus-latest.zip -d GreengrassInstaller && rm greengrass-nucleus-latest.zip
   ```

4. （任意）Core ソフトウェアのバージョンを表示します。

   ```sh
   java -jar ./GreengrassInstaller/lib/Greengrass.jar --version
   ```

> [!IMPORTANT]
> Greengrass nucleus v2.4.0 より前は、インストール後も実行時に展開先のファイルを使用するため、このフォルダーを削除しません。AWS の最新配布物で v2.4.0 以降をインストールした場合は、インストール後に展開先を削除できます。

## AWS IoT Greengrass Core ソフトウェアのインストール

本文 pp. 296–301 の手順です。AWS の例では、必要な AWS リソースを用意し、コンポーネントを `ggc_user` と `ggc_group` で実行するよう指定します。Linux ではインストーラーにそのシステムユーザーとグループの作成を任せられます。また、OS の起動時に実行されるサービスとして設定します。Linux でインストーラーによるサービス設定を使うには systemd が必要です。

開発デバイスにローカル開発ツールをデプロイする場合は `--deploy-dev-tools true` を指定します。インストール後、デプロイに最大 1 分かかることがあります。[インストーラー引数][installer]

> [!NOTE]
> メモリが限られるデバイスでは、nucleus コンポーネントの設定パラメーター `jvmOptions` に JVM ヒープサイズのオプションを設定して、Core ソフトウェアのメモリ割り当てを制御できます。[JVM オプション][jvm]

### 引数と AWS リソースの対照表

原典のインストール手順 1 の置換項目 a～h を順に示します。AWS 側の入力値とローカル設定を照合してからインストーラーを起動します。

| 順 | 引数または入力 | 原典の値 | 端末での設定、または AWS 側での作成・関連付け・再利用 |
| --- | --- | --- | --- |
| a | `-Droot` | `/greengrass/v2` | Core ソフトウェアのインストール先ルート。 |
| b | `-jar` の展開先 | `GreengrassInstaller` | インストーラーを解凍したフォルダーのパス。 |
| c | `--aws-region` | `region` | AWS リソースの検索・作成先リージョン。 |
| d | `--thing-name` | `MyGreengrassCore` | 同名のモノがなければ作成し、あれば使用します。インストーラーがデバイスの証明書を取得し、モノとして認証できるようにします。デバイス証明書はモノに、IoT ポリシーは証明書に関連付けます。**注記** モノ名にはコロン（`:`）を含められません。 |
| e | `--thing-group-name` | `MyGreengrassCoreGroup` | 任意のグループがなければ作成してモノを追加し、あれば既存グループに追加します。有効なデプロイがある既存グループでは、コアが指定されたソフトウェアを取得して実行します。**注記** モノグループ名にはコロン（`:`）を含められません。 |
| f | `--thing-policy-name` | `GreengrassV2IoTThingPolicy` | AWS IoT／Greengrass への通信を許可する IoT ポリシー。既存なら使用し、なければ同名の広い許可を持つポリシーを作成します。ユースケースに応じて許可を絞れます。[コアデバイスの最小 AWS IoT ポリシー](../security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー) |
| g | `--tes-role-name` | `GreengrassV2TokenExchangeRole` | コアが稼働時に一時認証情報を得るための IAM ロール。既存なら使用し、なければロールと `GreengrassV2TokenExchangeRoleAccess` ポリシーを作り、ポリシーをロールに付けます。 |
| h | `--tes-role-alias-name` | `GreengrassCoreTokenExchangeRoleAlias` | 稼働時に使う AWS IoT ロールエイリアス。既存なら参照先を照合し、なければインストーラーが作成して指定した IAM ロールを指すよう設定します。 |

関連付けの内訳は、AWS の[最小 IAM ポリシー][minimal]にある証明書と鍵の作成、モノへのプリンシパルのアタッチ、ポリシーのアタッチ、グループへの追加と対応します。プロビジョニング用の IAM 主体と稼働時のロールの使い分けは[デバイス認証と認可](../security/device-identity.md)と[コアデバイスの認可](../security/iam-token-exchange.md#コアデバイスの認可)を参照します。

| 残りの指定 | 原典の値と用途 |
| --- | --- |
| `sudo -E` | root で実行し、認証情報を渡した環境変数を保持する指定です。採用する `sudo` の設定で保持できることを確認します。 |
| `-Dlog.store=FILE` | ログをファイルに記録します。 |
| `--component-default-user ggc_user:ggc_group` | コンポーネントを実行する Linux ユーザーとグループを指定します。 |
| `--provision true` | AWS リソースの自動プロビジョニングを有効にします。 |
| `--setup-system-service true` | systemd を使用する Linux で Core ソフトウェアをサービスとして設定し、実行します。 |
| `--deploy-dev-tools true`（任意） | 開発用に `aws.greengrass.Cli` のデプロイを作成します。原典の基本コマンドには指定されていません。 |

### インストーラーの実行と出力

1. 引数値を使用する環境に合わせて置き換え、インストーラーを実行します。次は原典の Linux／Unix 例です。

   ```sh
   sudo -E java -Droot="/greengrass/v2" -Dlog.store=FILE \
     -jar ./GreengrassInstaller/lib/Greengrass.jar \
     --aws-region region \
     --thing-name MyGreengrassCore \
     --thing-group-name MyGreengrassCoreGroup \
     --thing-policy-name GreengrassV2IoTThingPolicy \
     --tes-role-name GreengrassV2TokenExchangeRole \
     --tes-role-alias-name GreengrassCoreTokenExchangeRoleAlias \
     --component-default-user ggc_user:ggc_group \
     --provision true \
     --setup-system-service true
   ```

   指定したオプションと処理に応じて、次の出力を確認します。

   | 条件 | 成功時の出力 |
   | --- | --- |
   | `--provision` を指定し、リソースの設定に成功 | `Successfully configured Nucleus with provisioned resource details` |
   | `--deploy-dev-tools` を指定し、デプロイの作成に成功 | `Configured Nucleus to deploy aws.greengrass.Cli component` |
   | `--setup-system-service true` を指定し、サービスの設定と起動に成功 | `Successfully set up Nucleus as a system service` |
   | `--setup-system-service true` を指定せず、ソフトウェアの起動に成功 | `Launched Nucleus successfully` |

2. Greengrass nucleus v2.0.4 以降では、次の権限設定を省略できます。最新配布物も v2.0.4 以降です。それより前の版では `/greengrass/v2` を指定したルートフォルダー、`/greengrass` をその親フォルダーに置き換えます。

   ```sh
   sudo chmod 755 /greengrass/v2 && sudo chmod 755 /greengrass
   ```

システムサービスとしてインストールすると、インストーラーが Core ソフトウェアを起動します。それ以外の構成では手動で実行します。[Core ソフトウェアの実行][run-core]

> [!NOTE]
> インストーラーが作成する IAM ロールは、既定では S3 内のコンポーネントアーティファクトにアクセスできません。S3 内のアーティファクトを指定するカスタムコンポーネントを配布する場合は、コアによる取得をロールで許可します。バケットがなければ、作成後に許可を追加できます。[S3 アーティファクトを取得するための権限](../security/iam-token-exchange.md#s3-アーティファクトを取得するための権限)

> [!NOTE]
> Core ソフトウェアが AWS クラウドに接続すると、そのデバイスがコアデバイスとして認識されます。

原典の関連情報は、[Core ソフトウェアの設定][configure]、[コンポーネント開発][develop]、[コンポーネントのデプロイ][deploy]、[Greengrass CLI][cli] の順です。

## A9E向け設計補足

### 自動方式を選べる条件

| 判断点 | 自動方式を続ける条件 | 条件を満たせない場合 |
| --- | --- | --- |
| AWS に接続する経路 | AWS が本文 p. 283 で示すクイックインストールの通信条件を満たし、対象リージョンのサービスに接続できる。 | ファイアウォールやプロキシの向こう側での導入は手動方式を検討します。[通信先・ポート・プロキシ](../security/connectivity.md) |
| 登録時の認証 | 端末に最小権限の AWS 認証情報を一時的に提供できる（本文 pp. 285、290–293）。 | AWS 側で事前にリソースを用意する手動方式を検討します。[方式の比較](provisioning-options.md#4-方式の比較) |
| ランタイムと起動方法 | 自動方式対応の Java 版 Nucleus を動かせる。AWS のコマンド例のようにサービスを自動設定するなら、実行環境に systemd がある（本文 pp. 286、296）。 | Nucleus Lite は自動方式に非対応です。Java 版でサービス設定を行わない場合、手動起動の方法と再起動後の起動・監視方式を別途設計します。[ランタイムと OS の適用条件](provisioning-options.md#ランタイムos鍵保管の適用条件) |
| グループへの追加 | 有効なデプロイの内容を把握し、追加直後の適用を許容できる（本文 pp. 297–298）。 | 単体の運用でグループが不要なら省略できます。グループが必要なら登録前に配布内容を確認します。 |

### 架空の A9E を 1 台登録する場合

対象は機器 ID `a9e-demo-001` の 1 台です。AWS への直接接続、Java 版 Nucleus の実行要件、systemd、永続領域を満たす Linux 実行環境を採用できた場合の例です。AWS 側では東京リージョン `ap-northeast-1`、IAM Identity Center の一時認証情報、新規のモノ `a9e-demo-001`、有効な配布を含まない新規グループ `a9e-lab` を選びます。ポリシー名を `A9EDemoIoTPolicy`、トークン交換ロール名を `A9EDemoTokenExchangeRole`、エイリアス名を `A9EDemoTokenExchangeRoleAlias` とし、開発ツールの自動配布は指定しません。最小 IAM ポリシーの IAM リソース指定も、このアカウントとロール名に対応させます。[最小 IAM ポリシー][minimal]

A9E 側では [環境準備](#デバイス環境をセットアップする)と[一時認証情報の設定](#デバイスに-aws-認証情報を提供する)を行い、[基本コマンド](#インストーラーの実行と出力)のリージョンと 5 つのリソース名を上記の入力に置き換える想定です。コアのルートフォルダーは `/greengrass/v2`、展開先は `GreengrassInstaller`、既定ユーザー・グループは `ggc_user:ggc_group` のまま使える条件を確認します。例は未実行です。

| 確認する状態 | 確認先と判定 |
| --- | --- |
| A9E 上でサービスが稼働している | systemd を採用した環境で `Successfully set up Nucleus as a system service` を確認し、その後 `sudo systemctl status greengrass.service` で `active (running)` を確認します。起動失敗時はローカルサービスの出力と `/greengrass/v2/logs/greengrass.log` を調べます。[systemd での状態確認][run-core] |
| AWS IoT のリソースが関連付いている | 対象アカウントと `ap-northeast-1` の AWS IoT Core でモノ `a9e-demo-001`、証明書、証明書に付く IoT ポリシー、グループ `a9e-lab` への所属を照合します。ロールエイリアスが指定した IAM ロールを参照することも確認します。[デバイス認証と認可](../security/device-identity.md) ｜ [IAM ロールとトークン交換](../security/iam-token-exchange.md) |
| AWS IoT Greengrass がコアとして認識している | 同じアカウントとリージョンの AWS IoT コンソールで Greengrass の「コアデバイス」一覧を開き、`a9e-demo-001` が表示されていることを確認します。接続の判断には状態とその更新時刻を確認します。AWS IoT のモノが存在しても、Greengrass 側のコア認識は初回クラウド接続後です。[コアデバイスの状態確認][device-status] |

この判断の原典は、クイック方式の接続制約（本文 p. 283）、登録の権限と Linux 環境（pp. 285–288、290–293）、引数とグループの扱い（pp. 296–298）、インストーラー出力とクラウド側の認識（pp. 299–301）です。

### ABOS で確定が必要な条件

| 未確定の条件 | 導入前に採用構成で確認する内容 |
| --- | --- |
| 実行場所、Java、依存関係 | 対象型番・ABOS 版とホスト／コンテナの選択を確定し、CPU、ユーザーランド、対応する Java、`sudo`、`useradd`、`groupadd`、`curl`、`unzip`、署名を検証する場合の `jarsigner`、メモリとストレージを確認します。AWS のパッケージ管理コマンドは対象ディストリビューションの例です。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) |
| 起動方式と権限 | A9E 製品マニュアル v1.18.0 §3.7.4.6（本文 pp. 200–201）では ABOS ホストのサービス管理に OpenRC を使います。systemd を前提とする AWS の自動サービス設定は、実行環境で systemd を確認できる場合に適用します。実行環境の起動監視、再起動後の挙動、コンポーネント実行用 UID/GID、`sudo` のユーザー切替と環境変数保持は未検証です。[ABOS の構成](../../../a9e/os/abos.md#abos-の構成) ｜ [ホストとコンテナ](../../../a9e/os/abos.md#ホスト-os-とコンテナの役割) |
| 設定と秘密鍵の保持 | 選定したルートパスの書き込みと権限を確かめ、コアの設定、デバイス証明書と秘密鍵、ログを再起動・SWU 更新・ロールバック後にどの領域で保持するか確認します。[ABOS の永続化](../../../a9e/os/persistence.md) ｜ [鍵の保管](../security/certificate-management.md) |
| 通信と時刻 | 配置先の DNS、AWS 向けの必要なポート、プロキシ等を介さない接続条件、TLS 用の時刻同期と CA 信頼設定を確認します。[通信先とポート](../security/connectivity.md) ｜ [A9E の時刻同期](../../../a9e/os/time-sync.md) |
| コンテナ化 Lambda（該当時） | 原典の cgroups v1、メモリ・デバイス cgroup、ブートローダーでの永続化を採用構成で確認します。架空例ではコンテナ化 Lambda を使いません。[デバイス環境の準備](#デバイス環境をセットアップする) |

[方式選定](provisioning-options.md) ｜ [分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[pdf282]: ../../../../greengrass-v2-developer-guide.pdf#page=306
[pdf285]: ../../../../greengrass-v2-developer-guide.pdf#page=309
[pdf286]: ../../../../greengrass-v2-developer-guide.pdf#page=310
[pdf290]: ../../../../greengrass-v2-developer-guide.pdf#page=314
[pdf293]: ../../../../greengrass-v2-developer-guide.pdf#page=317
[pdf296]: ../../../../greengrass-v2-developer-guide.pdf#page=320
[setup]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/setting-up.html
[install]: https://docs.aws.amazon.com/greengrass/v2/developerguide/install-greengrass-core-v2.html
[automatic]: https://docs.aws.amazon.com/greengrass/v2/developerguide/quick-installation.html
[installer]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-installer.html
[minimal]: https://docs.aws.amazon.com/greengrass/v2/developerguide/provision-minimal-iam-policy.html
[deploy]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html
[role-alias]: https://docs.aws.amazon.com/iot/latest/developerguide/authorizing-direct-aws.html
[docker]: https://docs.aws.amazon.com/greengrass/v2/developerguide/run-greengrass-docker.html
[non-root]: https://docs.aws.amazon.com/greengrass/v2/developerguide/setup-greengrass-non-root.html
[lambda]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/setting-up.html#greengrass-v2-lambda-requirements
[identity-center]: https://docs.aws.amazon.com/singlesignon/latest/userguide/howtogetcredentials.html#how-to-get-temp-credentials
[sts]: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp_request.html
[iam-keys]: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html
[rotate-keys]: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html#Using_RotateAccessKey
[zip]: https://d2s8p88vqu9w66.cloudfront.net/releases/greengrass-nucleus-latest.zip
[core-license]: https://greengrass-release-license.s3.us-west-2.amazonaws.com/greengrass-license-v1.pdf
[jvm]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html#configure-jvm-options
[run-core]: https://docs.aws.amazon.com/greengrass/v2/developerguide/run-greengrass-core-v2.html
[configure]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html
[develop]: https://docs.aws.amazon.com/greengrass/v2/developerguide/develop-components.html
[cli]: https://docs.aws.amazon.com/greengrass/v2/developerguide/gg-cli.html
[device-status]: https://docs.aws.amazon.com/greengrass/v2/developerguide/device-status.html
