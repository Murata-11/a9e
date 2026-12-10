# コンポーネントの実行ユーザー、成果物の権限、Docker コンテナ

実行ユーザーの選択、取得済みファイルのアクセス制御、Docker デーモンの操作権限、レジストリや AWS サービスの認証を整理します。ここで扱う実行設定は Greengrass Nucleus を対象とします。Nucleus Lite の対応範囲は [ランタイムの選択](../fundamentals/runtime-selection.md) を参照してください。

## 原典と収録範囲

原典は AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』保存版（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates、PDF 作成日 2026-12-04）です。本文ページは印刷番号、PDF ページはファイルの先頭を 1 とする物理番号です。

| 原典の章・節 | 本文ページ | PDF ページ |
| --- | --- | --- |
| コアデバイスのセットアップ › AWS IoT Greengrass Core ソフトウェアを設定する › コンポーネントを実行するユーザーを設定する | 460 の対象見出しから 463 末尾 | [484–487](../../../../greengrass-v2-developer-guide.pdf#page=484) |
| 同 › デフォルトのコンポーネントユーザーを設定する（節末の続き） | 464 冒頭から「コンポーネントのシステムリソース制限を設定する」の直前まで | [488 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=488) |
| コンポーネント › Docker コンテナの実行（直前の「AWS サービスとやり取り」のコードが終わった後から、「AWS IoT Greengrass コンポーネントレシピリファレンス」の直前まで） | 1479 の対象見出しから 1502 末尾 | [1503–1526](../../../../greengrass-v2-developer-guide.pdf#page=1503) |

本文 pp. 460–461 の表は改ページをつないで掲載します。注記、ヒント、警告、重要事項のアイコンは文中ラベルで示します。指定範囲に構成図、フロー図、状態遷移図はありません。

AWS 公開ガイド由来の文章は [CC BY-SA 4.0][cc]、コード・設定例は [MIT-0][mit] です。[AWS Site Terms][terms] の License and Site Access に基づきます。出典は上記の保存版および [AWS の実行ユーザー節][aws-user]、[Docker 節][aws-docker] です。変更は日本語表現と見出しの整形、改ページ・折り返しの連結、参照先のリンク化、表と注意の Markdown 化、下記の認証値の置換です。「原典例」はこの改編箇所を含みます。訂正版と A9E 向けの判断材料は各原典例と区別して記載します。

## コンポーネントを実行するユーザーを設定する

本文 pp. 460–462、PDF pp. 484–486。Core ソフトウェアとコンポーネントプロセスに別のシステムユーザーとグループを設定できます。Core を root または管理者で実行する場合でも、その権限をコンポーネントに付与せずに済みます。分類の詳細は [コンポーネントタイプ](recipe-lifecycle.md#コンポーネントタイプ) を参照してください。

| コンポーネントタイプ | コンポーネントユーザを設定する |
| --- | --- |
| nucleus | ❌ いいえ |
| プラグイン | ❌ いいえ |
| ジェネリック | ✅ はい |
| Lambda (非コンテナ化) | ✅ はい |
| Lambda (コンテナ化) | ✅ はい |

通常の名前付きユーザーはデプロイ設定で指定する前に作成します。Windows では LocalSystem の資格情報マネージャーにユーザー名とパスワードも登録します。Linux は名前または ID を使い、グループを指定する場合は `user:group` とします。グループがなければそのユーザーのプライマリグループを使います。

Linux ではデバイスに存在しない数値 UID を指定する方式もあります。同じ UID のプロセス同士はシグナルを送れるため、他のプロセスと共有しない未割当 UID で動かすことで、他コンポーネントへのシグナル送信を防げます。グループも未割当の数値 GID を指定できます。A9E で採用する場合は UID/GID を他プロセスや将来のアカウント割り当てと重複させず、必要なファイル権限を確認します。

1. **コンポーネント単位**。デプロイ設定の対象コンポーネントに `runWith` を指定します。Linux は `posixUser`、Windows は `windowsUser` を使います。設定したコンポーネントには指定の実行ユーザーが適用されます。[デプロイの作成の runWith][deploy]
2. **コアデバイス単位**。コンポーネントの指定がなければ、Nucleus の `runWithDefault` に設定したコアデバイスの既定ユーザーを適用します。

> **原典注記（p. 462）** Windows では少なくとも 1 人の既定ユーザーが必要です。Linux で実行ユーザーの指定がない場合、Core が root で稼働しているとコンポーネントを実行しないため、既定ユーザーを設定します。Core が非 root で稼働している場合は、その Core のユーザーでコンポーネントを実行します。

### Windows デバイスでコンポーネントユーザーをセットアップする

本文 pp. 462–463、PDF pp. 486–487。原典の手順は次の順です。

1. デバイス上の LocalSystem アカウント用にコンポーネントユーザーを作成します。

   ```batch
   net user /add component-user COMPONENT_USER_PASSWORD_PLACEHOLDER
   ```

2. [Microsoft PsExec][psexec] を用いて、コンポーネントユーザーのユーザー名とパスワードを LocalSystem の資格情報マネージャーに登録します。

   ```batch
   psexec -s cmd /c cmdkey /generic:component-user /user:component-user /pass:COMPONENT_USER_PASSWORD_PLACEHOLDER
   ```

> **原典注記（p. 463）** Windows の Nucleus は LocalSystem で実行されます。このアカウントに登録するため PsExec が必要です。資格情報マネージャーの GUI を使うと、現在サインイン中のアカウントに登録されます。

**認証値の差分（本文 p. 462、PDF p. 486）** AWS 公開例の架空のパスワードを、`net user /add` の末尾引数と `cmdkey /pass:` の値で `COMPONENT_USER_PASSWORD_PLACEHOLDER` に置き換えました。置換を認める範囲は、今回の作業指示とリポジトリ README が指定する例示認証値です。この 2 フィールドは原典との差分です。`component-user` は例のアカウント名です。以下の Docker 例の認証変数には変数名だけが入り、認証値のリテラルはありません。

### デフォルトのコンポーネントユーザーを設定する

本文 p. 463–464 冒頭、PDF pp. 487–488 冒頭。デプロイで `aws.greengrass.Nucleus` の設定を更新し、コアデバイスの既定の実行ユーザーを指定します。

> **原典注記（p. 463）** Core ソフトウェアのインストール時に `--component-default-user` を指定する方法もあります。[インストーラーの引数][installer]

**原典例（Linux、p. 463）**

```json
{
  "runWithDefault": {
    "posixUser": "ggc_user:ggc_group"
  }
}
```

**原典例（Windows、pp. 463–464 冒頭）**

```json
{
  "runWithDefault": {
    "windowsUser": "ggc_user"
  }
}
```

> **原典注記（p. 464 冒頭）** Windows ではユーザーが存在し、そのユーザー名とパスワードが LocalSystem の資格情報マネージャーに登録されている必要があります。[Windows の設定](#windows-デバイスでコンポーネントユーザーをセットアップする)

**原典例（Linux のデプロイ、p. 464 冒頭）** `ggc_user` を既定ユーザー、`ggc_group` を既定グループにします。`configurationUpdate.merge` にはシリアライズ済み JSON オブジェクトを渡します。

```json
{
  "components": {
    "aws.greengrass.Nucleus": {
      "version": "2.18.4",
      "configurationUpdate": {
        "merge": "{\"runWithDefault\":{\"posixUser\":\"ggc_user:ggc_group\"}}"
      }
    }
  }
}
```

## Docker コンテナの実行

本文 p. 1479、PDF p. 1503。コンポーネントで使えるイメージの保存先は、Amazon ECR のパブリックまたはプライベートリポジトリ、パブリック Docker Hub、パブリック Docker Trusted Registry、S3 バケットです。カスタムコンポーネントのアーティファクトにイメージの URI を含め、コアデバイスが取得したイメージを実行します。ECR と Docker Hub の取得には [Docker アプリケーションマネージャー][dam] を使用でき、同コンポーネントは ECR プライベートリポジトリの認証情報も管理します。

- [要件](#要件)
- [Amazon ECR または Docker Hub のパブリックイメージ](#amazon-ecr-または-docker-hub-のパブリックイメージから-docker-コンテナを実行する)
- [Amazon ECR のプライベートイメージ](#amazon-ecr-のプライベートイメージから-docker-コンテナを実行)
- [Amazon S3 のイメージ](#amazon-s3-のイメージから-docker-コンテナの実行)
- [プロセス間通信](#docker-コンテナコンポーネントでプロセス間通信の使用)
- [AWS 認証情報（Linux）](#docker-コンテナコンポーネントで-aws-認証情報を使用する-linux)
- [ストリームマネージャー（Linux）](#docker-コンテナコンポーネント-linux-でストリームマネージャーの使用)

### 要件

本文 pp. 1480–1483、PDF pp. 1504–1507。

- Greengrass コアデバイスを用意します。未準備の場合は [Greengrass V2 の開始チュートリアル][getting-started] を参照します。
- コアデバイスに直接 [Docker Engine][engine] 1.9.1 以降を導入してからデプロイします。保存版は 29.6.0 まで（20.10、24.0、25.0、27.5 など）が AWS IoT Greengrass Core ソフトウェアで動作するとしています。
- **原典ヒント（p. 1480）** コンポーネントのインストール時に Engine を導入する方法もあります。次の原典例は Debian 系（Ubuntu など）で Docker Engine を導入してからイメージをロードします。導入と Docker CLI の実行には、ライフサイクルで `RequiresPrivilege: true` が必要になることがあります。[レシピリファレンス](recipe-lifecycle.md#レシピリファレンス)

  ```bash
  apt-get install docker-ce docker-ce-cli containerd.io && docker load -i {artifacts:path}/hello-world.tar
  ```
- ライフサイクルを実行するシステムユーザーに root／管理者権限を与えるか、非 root／非管理者で Docker を操作できるよう設定します。Linux では `docker`、Windows では `docker-users` にユーザーを加える方式を原典が例示しています。いずれもホスト権限が変わる操作です。設計時の扱いは [ホスト権限と認証の境界](#ホスト権限と認証の境界) を参照してください。
  - Linux／Unix で `ggc_user` またはコンポーネント用の非 root ユーザーを追加する原典例です。[Docker を非 root ユーザーとして管理][docker-group]

    ```bash
    sudo usermod -aG docker ggc_user
    ```
  - Windows の管理者 CMD と PowerShell から `ggc_user` またはコンポーネント用ユーザーを追加する原典例です。

    ```batch
    net localgroup docker-users ggc_user /add
    ```

    ```powershell
    Add-LocalGroupMember -Group docker-users -Member ggc_user
    ```
- コンテナ内からアクセスするファイルは [ボリューム][volume] としてマウントします。ライフサイクルの実行ユーザーとは別に、マウント先を使うコンテナ内プロセスのアクセス権も確認します。
- Greengrass Core ソフトウェアがネットワークプロキシを使う場合は、Docker にも同じプロキシを設定します。

構成に応じて次の要件を追加します。

- **Docker Compose**。コアデバイスに [Docker Compose][compose] を入れ、Compose ファイルをコンポーネントと同じ AWS アカウント・リージョンの S3 バケットに保存します。`docker-compose up` の例は次節です。
- **プロキシ配下の Greengrass**。Docker デーモンでも [プロキシ][daemon-proxy] を設定します。
- **Amazon ECR または Docker Hub**。Docker アプリケーションマネージャーをコンポーネントの依存関係に含め、デプロイ前に Docker デーモンを起動します。イメージの URI をアーティファクトに含めます。一般形式は `docker:registry/image[:tag|@digest]` です（角括弧と縦線は選択表記）。
  - プライベート ECR は `docker:account-id.dkr.ecr.region.amazonaws.com/repository/image[:tag|@digest]`。
  - パブリック ECR は `docker:public.ecr.aws/repository/image[:tag|@digest]`。
  - パブリック Docker Hub は `docker:name[:tag|@digest]`。
- **プライベート ECR**。加えてトークン交換サービスを依存関係に含めます。Greengrass デバイスのロールに `ecr:GetAuthorizationToken`、`ecr:BatchGetImage`、`ecr:GetDownloadUrlForLayer` を許可します。プライベートリポジトリはコアデバイスと同じ AWS リージョンに置きます。

  **原典の IAM ポリシー例（p. 1482）**

  ```json
  {
    "Version":"2012-10-17",
    "Statement": [
      {
        "Action": [
          "ecr:GetAuthorizationToken",
          "ecr:BatchGetImage",
          "ecr:GetDownloadUrlForLayer"
        ],
        "Resource": [
          "*"
        ],
        "Effect": "Allow"
      }
    ]
  }
  ```

- **S3 上の Docker イメージまたは Compose ファイル**。Greengrass デバイスのロールに `s3:GetObject` を許可し、コアが成果物をダウンロードできるようにします。

  **原典の IAM ポリシー例（p. 1483）**

  ```json
  {
    "Version":"2012-10-17",
    "Statement": [
      {
        "Action": [
          "s3:GetObject"
        ],
        "Resource": [
          "*"
        ],
        "Effect": "Allow"
      }
    ]
  }
  ```

- **IPC、AWS 認証情報、ストリームマネージャー**。コンテナの実行時に追加のオプションを指定します。具体的なオプションはそれぞれの原典節を参照してください。

### Amazon ECR または Docker Hub のパブリックイメージから Docker コンテナを実行する

本文 pp. 1484–1487 前半、PDF pp. 1508–1511 前半。カスタムコンポーネントから Docker Compose で起動する原典手順です。

1. Compose ファイルを作成して S3 にアップロードし、Greengrass デバイスのロールに Compose ファイルへの `s3:GetObject` を許可します。原典例はパブリック ECR の Amazon CloudWatch エージェントと Docker Hub の MySQL イメージを使用します。

   **原典例（p. 1484、YAML）**

   ```yaml
   version: "3"
   services:
     cloudwatchagent:
       image: "public.ecr.aws/cloudwatch-agent/cloudwatch-agent:latest"
     mysql:
       image: "mysql:8.0"
   ```

2. コアデバイス用のカスタムコンポーネントを作成します。以下のレシピでは、Docker アプリケーションマネージャーを依存関係に、パブリック ECR イメージ、パブリック Docker Hub イメージ、Compose ファイルをそれぞれアーティファクトに指定します。`Run` の `docker-compose up` が指定イメージからコンテナを作成・起動します。

   **原典例（p. 1485、JSON）**

   ```json
   {
     "RecipeFormatVersion": "2020-01-25",
     "ComponentName": "com.example.MyDockerComposeComponent",
     "ComponentVersion": "1.0.0",
     "ComponentDescription": "A component that uses Docker Compose to run images from public Amazon ECR and Docker Hub.",
     "ComponentPublisher": "Amazon",
     "ComponentDependencies": {
       "aws.greengrass.DockerApplicationManager": {
         "VersionRequirement": "~2.0.0"
       }
     },
     "Manifests": [
       {
         "Platform": {
           "os": "all"
         },
         "Lifecycle": {
           "Run": "docker-compose -f {artifacts:path}/docker-compose.yaml up"
         },
         "Artifacts": [
           {
             "URI": "docker:public.ecr.aws/cloudwatch-agent/cloudwatch-agent:latest"
           },
           {
             "URI": "docker:mysql:8.0"
           },
           {
             "URI": "s3://amzn-s3-demo-bucket/folder/docker-compose.yaml"
           }
         ]
       }
     ]
   }
   ```

   **原典例（pp. 1485–1486、YAML）**

   ```yaml
   ---
   RecipeFormatVersion: '2020-01-25'
   ComponentName: com.example.MyDockerComposeComponent
   ComponentVersion: '1.0.0'
   ComponentDescription: 'A component that uses Docker Compose to run images from public Amazon ECR and Docker Hub.'
   ComponentPublisher: Amazon
   ComponentDependencies:
     aws.greengrass.DockerApplicationManager:
       VersionRequirement: ~2.0.0
   Manifests:
     - Platform:
         os: all
       Lifecycle:
           Run: docker-compose -f {artifacts:path}/docker-compose.yaml up
       Artifacts:
         - URI: "docker:public.ecr.aws/cloudwatch-agent/cloudwatch-agent:latest"
         - URI: "docker:mysql:8.0"
         - URI: "s3://amzn-s3-demo-bucket/folder/docker-compose.yaml"
   ```

   > **原典注記（p. 1486）** IPC、AWS 認証情報、ストリームマネージャーには起動時の追加オプションが必要です。

3. コンポーネントをローカルにデプロイしてテストします。**原典の重要事項（p. 1486）** デプロイ前に Docker デーモンをインストールして起動します。デプロイ後は `docker container ls` で稼働を確認します。
4. 準備できたコンポーネントを AWS IoT Greengrass にアップロードし、他のコアデバイスにデプロイします。[コンポーネントの公開手順][publish]

### Amazon ECR のプライベートイメージから Docker コンテナを実行

本文 pp. 1487–1489（パブリック節の後から S3 節の直前まで）、PDF pp. 1511–1513。

1. コアデバイス用のカスタムコンポーネントを作成します。Docker アプリケーションマネージャーがプライベートリポジトリの取得に使う認証情報を管理し、トークン交換サービスが ECR とのやり取りに使う AWS 認証情報を提供します。プライベート ECR のイメージをアーティファクトに、`docker run` をライフサイクルに指定します。

   **原典例（pp. 1487–1488、JSON）**

   ```json
   {
     "RecipeFormatVersion": "2020-01-25",
     "ComponentName": "com.example.MyPrivateDockerComponent",
     "ComponentVersion": "1.0.0",
     "ComponentDescription": "A component that runs a Docker container from a private Amazon ECR image.",
     "ComponentPublisher": "Amazon",
     "ComponentDependencies": {
       "aws.greengrass.DockerApplicationManager": {
         "VersionRequirement": "~2.0.0"
       },
       "aws.greengrass.TokenExchangeService": {
         "VersionRequirement": "~2.0.0"
       }
     },
     "Manifests": [
       {
         "Platform": {
           "os": "all"
         },
         "Lifecycle": {
           "Run": "docker run account-id.dkr.ecr.region.amazonaws.com/repository[:tag|@digest]"
         },
         "Artifacts": [
           {
             "URI": "docker:account-id.dkr.ecr.region.amazonaws.com/repository[:tag|@digest]"
           }
         ]
       }
     ]
   }
   ```

   **原典例（pp. 1488–1489、YAML）**

   ```yaml
   ---
   RecipeFormatVersion: '2020-01-25'
   ComponentName: com.example.MyPrivateDockerComponent
   ComponentVersion: '1.0.0'
   ComponentDescription: 'A component that runs a Docker container from a private Amazon ECR image.'
   ComponentPublisher: Amazon
   ComponentDependencies:
     aws.greengrass.DockerApplicationManager:
       VersionRequirement: ~2.0.0
     aws.greengrass.TokenExchangeService:
       VersionRequirement: ~2.0.0
   Manifests:
     - Platform:
         os: all
       Lifecycle:
           Run: docker run account-id.dkr.ecr.region.amazonaws.com/repository[:tag|@digest]
       Artifacts:
         - URI: "docker:account-id.dkr.ecr.region.amazonaws.com/repository[:tag|@digest]"
   ```

   > **原典注記（p. 1489）** IPC、AWS 認証情報、ストリームマネージャーには起動時の追加オプションが必要です。

2. コンポーネントをローカルにデプロイしてテストします。**原典の重要事項（p. 1489）** デプロイ前に Docker デーモンをインストールして起動します。デプロイ後は `docker container ls` で稼働を確認します。
3. コンポーネントを AWS IoT Greengrass にアップロードし、他のコアデバイスにデプロイします。[コンポーネントの公開手順][publish]

### Amazon S3 のイメージから Docker コンテナの実行

本文 pp. 1489–1493（S3 節から IPC 節の直前まで）、PDF pp. 1513–1517。

1. `docker save` でコンポーネントアーティファクト用のイメージアーカイブを作成します。イメージ名 `hello-world` とアーカイブ名 `hello-world.tar` は対象に合わせます。

   ```bash
   docker save hello-world > artifacts/com.example.MyDockerComponent/1.0.0/hello-world.tar
   ```

2. コアデバイス用のカスタムコンポーネントを作成します。`install` の `docker load` はアーカイブを読み込み、`Run` の `docker run` はコンテナを作成して起動します。`--rm` は終了時にコンテナをクリーンアップします。

   **原典例（pp. 1490–1491、JSON）**

   ```json
   {
     "RecipeFormatVersion": "2020-01-25",
     "ComponentName": "com.example.MyS3DockerComponent",
     "ComponentVersion": "1.0.0",
     "ComponentDescription": "A component that runs a Docker container from an image in an S3 bucket.",
     "ComponentPublisher": "Amazon",
     "Manifests": [
       {
         "Platform": {
           "os": "linux"
         },
         "Lifecycle": {
           "install": {
             "Script": "docker load -i {artifacts:path}/hello-world.tar"
           },
           "Run": {
             "Script": "docker run --rm hello-world"
           }
         }
       }
     ]
   }
   ```

   **原典例（p. 1491、YAML）**

   ```yaml
   ---
   RecipeFormatVersion: '2020-01-25'
   ComponentName: com.example.MyS3DockerComponent
   ComponentVersion: '1.0.0'
   ComponentDescription: 'A component that runs a Docker container from an image in an S3 bucket.'
   ComponentPublisher: Amazon
   Manifests:
     - Platform:
         os: linux
       Lifecycle:
         install:
           Script: docker load -i {artifacts:path}/hello-world.tar
         Run:
           Script: docker run --rm hello-world
   ```

   > **原典注記（p. 1491）** IPC、AWS 認証情報、ストリームマネージャーには起動時の追加オプションが必要です。

3. コンポーネントをローカルにデプロイしてテストします。デプロイ後は `docker container ls` で稼働を確認します。
4. アーカイブを S3 にアップロードし、レシピに URI を追加します。コンポーネントを AWS IoT Greengrass にアップロードして他のコアデバイスにデプロイできます。[コンポーネントの公開手順][publish] URI 追加後の原典例です。

   **原典例（p. 1492、JSON）**

   ```json
   {
     "RecipeFormatVersion": "2020-01-25",
     "ComponentName": "com.example.MyS3DockerComponent",
     "ComponentVersion": "1.0.0",
     "ComponentDescription": "A component that runs a Docker container from an image in an S3 bucket.",
     "ComponentPublisher": "Amazon",
     "Manifests": [
       {
         "Platform": {
           "os": "linux"
         },
         "Lifecycle": {
           "install": {
             "Script": "docker load -i {artifacts:path}/hello-world.tar"
           },
           "Run": {
             "Script": "docker run --rm hello-world"
           }
         },
         "Artifacts": [
           {
             "URI": "s3://amzn-s3-demo-bucket/artifacts/com.example.MyDockerComponent/1.0.0/hello-world.tar"
           }
         ]
       }
     ]
   }
   ```

   **原典例（pp. 1492–1493、YAML）**

   ```yaml
   ---
   RecipeFormatVersion: '2020-01-25'
   ComponentName: com.example.MyS3DockerComponent
   ComponentVersion: '1.0.0'
   ComponentDescription: 'A component that runs a Docker container from an image in an S3 bucket.'
   ComponentPublisher: Amazon
   Manifests:
     - Platform:
         os: linux
       Lifecycle:
         install:
           Script: docker load -i {artifacts:path}/hello-world.tar
         Run:
           Script: docker run --rm hello-world
       Artifacts:
         - URI: s3://amzn-s3-demo-bucket/artifacts/com.example.MyDockerComponent/1.0.0/hello-world.tar
   ```

### Docker コンテナコンポーネントでプロセス間通信の使用

本文 pp. 1493–1496（IPC 節から AWS 認証情報節の直前まで）、PDF pp. 1517–1520。

AWS IoT Device SDK または AWS IoT Greengrass コンポーネント SDK の IPC ライブラリを使って Nucleus、他のコンポーネント、AWS IoT Core と通信できます。[IPC のガイド][ipc]

- `AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT` が示す IPC ソケットをコンテナにマウントします。
- `SVCUID` と `AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT` を Nucleus から渡された値に設定します。コンポーネントはこれらを使って Nucleus への接続を認証します。

**原典例。MQTT メッセージを AWS IoT Core (Python) に発行する（pp. 1493–1496）**

- `accessControl` が全 MQTT トピックへの発行を許可します。[IPC の認可][ipc-auth]・[IoT Core MQTT IPC の認可][ipc-mqtt]
- アーティファクトに S3 の TAR アーカイブを指定し、`install` でロードします。
- `Run` の `-v` は IPC ソケットをマウントします。最初の 2 個の `-e` は IPC に必要な環境変数を設定し、続く `-e` は例の MQTT 設定を渡します。`--rm` で終了時にクリーンアップします。

**原典例（pp. 1494–1495、JSON）**

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.python.docker.PublishToIoTCore",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "Uses interprocess communication to publish an MQTT message to IoT Core.",
  "ComponentPublisher": "Amazon",
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "topic": "test/topic/java",
      "message": "Hello, World!",
      "qos": "1",
      "accessControl": {
        "aws.greengrass.ipc.mqttproxy": {
          "com.example.python.docker.PublishToIoTCore:pubsub:1": {
            "policyDescription": "Allows access to publish to IoT Core on all topics.",
            "operations": [
              "aws.greengrass#PublishToIoTCore"
            ],
            "resources": [
              "*"
            ]
          }
        }
      }
    }
  },
  "Manifests": [
    {
      "Platform": {
        "os": "all"
      },
      "Lifecycle": {
        "install": "docker load -i {artifacts:path}/publish-to-iot-core.tar",
        "Run": "docker run -v $AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT:$AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT -e SVCUID -e AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT -e MQTT_TOPIC=\"{configuration:/topic}\" -e MQTT_MESSAGE=\"{configuration:/message}\" -e MQTT_QOS=\"{configuration:/qos}\" --rm publish-to-iot-core"
      },
      "Artifacts": [
        {
          "URI": "s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.PublishToIoTCore/1.0.0/publish-to-iot-core.tar"
        }
      ]
    }
  ]
}
```

**原典例（pp. 1495–1496、YAML）**

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.python.docker.PublishToIoTCore
ComponentVersion: 1.0.0
ComponentDescription: Uses interprocess communication to publish an MQTT message to IoT Core.
ComponentPublisher: Amazon
ComponentConfiguration:
  DefaultConfiguration:
    topic: 'test/topic/java'
    message: 'Hello, World!'
    qos: '1'
    accessControl:
      aws.greengrass.ipc.mqttproxy:
        'com.example.python.docker.PublishToIoTCore:pubsub:1':
          policyDescription: Allows access to publish to IoT Core on all topics.
          operations:
            - 'aws.greengrass#PublishToIoTCore'
          resources:
            - '*'
Manifests:
  - Platform:
      os: all
    Lifecycle:
      install: 'docker load -i {artifacts:path}/publish-to-iot-core.tar'
      Run: |
        docker run \
          -v $AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT:$AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT \
          -e SVCUID \
          -e AWS_GG_NUCLEUS_DOMAIN_SOCKET_FILEPATH_FOR_COMPONENT \
          -e MQTT_TOPIC="{configuration:/topic}" \
          -e MQTT_MESSAGE="{configuration:/message}" \
          -e MQTT_QOS="{configuration:/qos}" \
          --rm publish-to-iot-core
    Artifacts:
      - URI: s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.PublishToIoTCore/1.0.0/publish-to-iot-core.tar
```

### Docker コンテナコンポーネントで AWS 認証情報を使用する (Linux)

本文 pp. 1496–1499（AWS 認証情報節からストリームマネージャー節の直前まで）、PDF pp. 1520–1523。トークン交換サービスは、ローカルサーバーを介してコアデバイスのトークン交換ロールの AWS 認証情報を提供します。[AWS サービスとやり取りする][aws-services]・[トークン交換サービス](../security/iam-token-exchange.md#トークン交換サービス)

> **原典注記（p. 1496）** この節の例は Linux コアデバイス専用です。

- `--network=host` でコンテナをホストネットワークに接続し、ローカルのトークン交換サービスに到達させます。原典はこのオプションを Linux 用 Docker に限定しています。
- `AWS_CONTAINER_CREDENTIALS_FULL_URI` と `AWS_CONTAINER_AUTHORIZATION_TOKEN` を、Nucleus がコンポーネントに提供した値に設定します。AWS SDK はこれらを使って一時認証情報を取得します。

> **原典警告（p. 1497）** ホストネットワークを使うと、コンテナからホストのすべてのローカルネットワークインターフェイスにアクセスでき、ネットワークの分離が弱まります。[Docker のホストネットワーク][host-network]

**原典例。Docker コンテナコンポーネント (Python) で S3 バケットを一覧表示（pp. 1497–1499）** トークン交換サービスを依存関係に加え、S3 の TAR アーカイブをアーティファクトに指定します。`install` がイメージをロードし、`Run` は `--network=host` で TES に到達させ、`-e` で必要な環境変数を渡し、`--rm` で終了時にクリーンアップします。

**原典例（p. 1498、JSON）**

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.python.docker.ListS3Buckets",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "Uses the token exchange service to lists your S3 buckets.",
  "ComponentPublisher": "Amazon",
  "ComponentDependencies": {
    "aws.greengrass.TokenExchangeService": {
      "VersionRequirement": "^2.0.0",
      "DependencyType": "HARD"
    }
  },
  "Manifests": [
    {
      "Platform": {
        "os": "linux"
      },
      "Lifecycle": {
        "install": "docker load -i {artifacts:path}/list-s3-buckets.tar",
        "Run": "docker run --network=host -e AWS_CONTAINER_AUTHORIZATION_TOKEN -e AWS_CONTAINER_CREDENTIALS_FULL_URI --rm list-s3-buckets"
      },
      "Artifacts": [
        {
          "URI": "s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.ListS3Buckets/1.0.0/list-s3-buckets.tar"
        }
      ]
    }
  ]
}
```

**原典例（pp. 1498–1499、YAML）**

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.python.docker.ListS3Buckets
ComponentVersion: 1.0.0
ComponentDescription: Uses the token exchange service to lists your S3 buckets.
ComponentPublisher: Amazon
ComponentDependencies:
  aws.greengrass.TokenExchangeService:
    VersionRequirement: ^2.0.0
    DependencyType: HARD
Manifests:
  - Platform:
      os: linux
    Lifecycle:
      install: 'docker load -i {artifacts:path}/list-s3-buckets.tar'
      Run: |
        docker run \
          --network=host \
          -e AWS_CONTAINER_AUTHORIZATION_TOKEN \
          -e AWS_CONTAINER_CREDENTIALS_FULL_URI \
          --rm list-s3-buckets
    Artifacts:
      - URI: s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.ListS3Buckets/1.0.0/list-s3-buckets.tar
```

### Docker コンテナコンポーネント (Linux) でストリームマネージャーの使用

本文 pp. 1499–1502（ストリームマネージャー節の開始から節末まで）、PDF pp. 1523–1526。ストリームマネージャーコンポーネントはデータストリームを管理・処理し、大量の IoT データを AWS に転送できます。アプリケーションはストリームマネージャー SDK を使って接続します。[データストリームの管理][stream]

> **原典注記（p. 1499）** この節の例は Linux コアデバイス専用です。

- `--network=host` により、ローカル TLS 接続を介してストリームマネージャーとやり取りします。原典はこのオプションを Linux 用 Docker に限定しています。
- クライアント認証を要求する（既定の）場合、原典本文は `AWS_CONTAINER_CREDENTIALS_FULL_URI` を Nucleus が提供する値に設定するよう記載しています。原典レシピにある変数との違いは [原典例の差分と訂正](#原典例の差分と訂正) を参照してください。[ストリームマネージャーの設定][stream-config]
- 既定以外のポートを使う場合は、IPC でストリームマネージャーの設定からポートを取得します。Docker コンテナの起動には IPC 用の追加オプションが必要です。[アプリケーションコードからの接続][stream-connect]・[コンテナの IPC 設定](#docker-コンテナコンポーネントでプロセス間通信の使用)

> **原典警告（p. 1500）** ホストネットワークを使うと、コンテナからホストのすべてのローカルネットワークインターフェイスにアクセスでき、ネットワークの分離が弱まります。[Docker のホストネットワーク][host-network]

**原典例。Docker コンテナコンポーネント (Python) で S3 バケットにファイルをストリーミング（pp. 1500–1502）**

- ストリームマネージャーを依存関係に、S3 上の TAR アーカイブをアーティファクトに指定し、`install` でイメージをロードします。
- `Run` は `--network=host` でストリームマネージャーに到達させます。最初の `-e` は `AWS_CONTAINER_AUTHORIZATION_TOKEN`、以降の `-e` は例の環境変数を設定します。`-v` で作業フォルダをマウントし、S3 への転送対象となるファイルを同フォルダに作成します。`--rm` で終了時にクリーンアップします。

**原典例（pp. 1501–1502、JSON）**

```json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.python.docker.StreamFileToS3",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "Creates a text file and uses stream manager to stream the file to S3.",
  "ComponentPublisher": "Amazon",
  "ComponentDependencies": {
    "aws.greengrass.StreamManager": {
      "VersionRequirement": "^2.0.0",
      "DependencyType": "HARD"
    }
  },
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "bucketName": ""
    }
  },
  "Manifests": [
    {
      "Platform": {
        "os": "linux"
      },
      "Lifecycle": {
        "install": "docker load -i {artifacts:path}/stream-file-to-s3.tar",
        "Run": "docker run --network=host -e AWS_CONTAINER_AUTHORIZATION_TOKEN -e BUCKET_NAME=\"{configuration:/bucketName}\" -e WORK_PATH=\"{work:path}\" -v {work:path}:{work:path} --rm stream-file-to-s3"
      },
      "Artifacts": [
        {
          "URI": "s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.StreamFileToS3/1.0.0/stream-file-to-s3.tar"
        }
      ]
    }
  ]
}
```

**原典例（p. 1502、YAML）**

```yaml
RecipeFormatVersion: '2020-01-25'
ComponentName: com.example.python.docker.StreamFileToS3
ComponentVersion: 1.0.0
ComponentDescription: Creates a text file and uses stream manager to stream the file to S3.
ComponentPublisher: Amazon
ComponentDependencies:
  aws.greengrass.StreamManager:
    VersionRequirement: ^2.0.0
    DependencyType: HARD
ComponentConfiguration:
  DefaultConfiguration:
    bucketName: ''
Manifests:
  - Platform:
      os: linux
    Lifecycle:
      install: 'docker load -i {artifacts:path}/stream-file-to-s3.tar'
      Run: |
        docker run \
          --network=host \
          -e AWS_CONTAINER_AUTHORIZATION_TOKEN \
          -e BUCKET_NAME="{configuration:/bucketName}" \
          -e WORK_PATH="{work:path}" \
          -v {work:path}:{work:path} \
          --rm stream-file-to-s3
    Artifacts:
      - URI: s3://amzn-s3-demo-bucket/artifacts/com.example.python.docker.StreamFileToS3/1.0.0/stream-file-to-s3.tar
```

## 原典例の差分と訂正

| 原典の箇所 | 原典例の状態 | 設計・運用で確認すること |
| --- | --- | --- |
| p. 462 Windows の設定 | 例示パスワードの 2 フィールドをプレースホルダーに置換。 | 置換の対象と適用根拠は [Windows の設定](#windows-デバイスでコンポーネントユーザーをセットアップする) に記録。 |
| pp. 1484–1486 パブリック Compose | Compose の MySQL 例には初期化用の設定がありません。 |`mysql:8.0` はイメージの起動条件を別途確認し、実運用の認証値はレシピに埋め込みません。 |
| pp. 1482、1487–1489 プライベート ECR | 一般形式は `repository/image`、レシピ例は `repository[:tag\|@digest]`。選択表記はそのまま載せています。 | ECR の実際のリポジトリ名（名前空間を含む場合もある）を使い、`:tag` と `@digest` の一方を指定します。`docker:` はアーティファクト URI 用です。 |
| pp. 1490–1493 S3 | コンポーネント名は `com.example.MyS3DockerComponent`、保存コマンドと S3 オブジェクトキー上のディレクトリ名は `com.example.MyDockerComponent`。ローカル用の例には `Artifacts` がありません。 | ローカル投入時は実際のコンポーネント名・バージョンに対応する成果物を提供し、公開版は取得できる URI とロード対象のファイル名を一致させます。TAR は `docker load` が読み込むため、ZIP 用の `Unarchive` は指定しません。 |
| pp. 1499–1502 ストリームマネージャー | 認証の説明では `AWS_CONTAINER_CREDENTIALS_FULL_URI`、オプション説明と原典レシピでは `AWS_CONTAINER_AUTHORIZATION_TOKEN` を渡します。 | 保存版内の差分です。対象版の SDK とコンポーネントの認証方式を確認するまで、動作を確定しません。原典本文の記載を根拠に TES の環境変数を一律に渡したり、クライアント認証を無効にしたりしません。 |

**設計用の具体例（プライベート ECR のアーティファクト URI）** 原典の選択記法を具体化した例です。レジストリは架空で、固定したタグを使います。実際のレシピでは同じイメージ参照をライフサイクルの Docker CLI に渡します。

```yaml
Artifacts:
  - URI: "docker:111122223333.dkr.ecr.ap-northeast-1.amazonaws.com/a9e/aggregate:1.0.0"
```

## A9E向け設計補足

### 成果物の所有者とアクセス権

取得時の IAM ロールと配置後の実行ユーザーは別の主体です。S3 の `s3:GetObject` はコアが取得するときに使います。配置後は、Core が設定する成果物の権限と、そのファイルを使うプロセスの実効 UID/GID を照合します。参照根拠は「コンポーネントを実行するユーザーを設定する」（本文 pp. 460–464 冒頭）と「レシピリファレンス › Artifacts › Permission」（[本文 pp. 1524–1525、PDF pp. 1548–1549](../../../../greengrass-v2-developer-guide.pdf#page=1548)）です。

| レシピの項目 | 既定 | アクセスへの影響 |
| --- | --- | --- |
| `Permission.Read` | `OWNER` | `OWNER` はコンポーネントに設定したシステム実行ユーザーに読み取りを許可。`ALL` は全ユーザーに読み取りを許可。`NONE` はこの項目から読み取りを付与しません。 |
| `Permission.Execute` | `NONE` | `OWNER` はコンポーネントに設定したシステム実行ユーザー、`ALL` は全ユーザーに実行と読み取りを許可。`NONE` では実行を許可しません。 |

`OWNER` は成果物を使うコンポーネントの実行ユーザーに対応します。Linux で実際の所有者 UID、グループ GID、モード、パス上の各ディレクトリの検索権限を確認します。`user:group` を指定しても、レシピの `Permission` にグループ限定の選択肢は加わりません。他コンポーネントから読む場合に `ALL` を使うと、依存先以外のローカルユーザーにもアクセスが広がります。書き込みは `Permission` では付与できません。変更するデータは用途ごとの作業ディレクトリにコピーします。展開時の権限とディレクトリの扱いは [レシピのアーティファクト定義](artifacts.md#レシピのアーティファクト定義) を参照してください。

### ホスト権限と認証の境界

| 構成 | 取得・アプリの認証 | ホスト側に必要な権限と影響 |
| --- | --- | --- |
| パブリック ECR／Docker Hub と Compose（pp. 1484–1487） | パブリックイメージの取得は Docker アプリケーションマネージャー。Compose ファイルはデバイスのロールで S3 から取得。 | デーモン操作、Compose と Compose ファイルの読み取り、各サービスが使うマウントの権限。 |
| パブリック Docker Trusted Registry（pp. 1479、1481–1482、[マネージャーの要件][dam]） | パブリック取得をサポート。保存版にはこのレジストリ専用のレシピやプライベート認証手順がありません。 | デーモン操作権限とレジストリへの到達性。 |
| プライベート ECR（pp. 1482–1483、1487–1489） | Docker アプリケーションマネージャーと TES。デバイスの IAM ロールで ECR の認証と取得を許可。 | デーモン操作権限。アプリにプル用の認証情報を渡す構成は不要です。 |
| S3 TAR（pp. 1483、1489–1493） | デバイスのロールに `s3:GetObject`。S3 から TAR を取得し、Docker アプリケーションマネージャーやレジストリログインを要件としません。 | `docker load` を呼ぶ実行ユーザーに TAR の読み取りとデーモン操作、起動するプロセスには必要なマウントだけ。 |
| コンテナ内の IPC（pp. 1493–1496） | IPC ソケット、`SVCUID` とソケットパス、用途に合う `accessControl`。IoT Core に発行する場合はデバイス側 IoT ポリシーも対象トピックに合わせます。 | ソケットへのアクセスをコンテナに渡すため、使うアプリと IPC 操作・リソースを限定します。 |
| コンテナ内の AWS SDK（pp. 1496–1499） | レジストリ認証とは別にアプリが TES のエンドポイントと認可トークンを使用。S3 一覧の原典例を実運用で使う場合には `s3:ListAllMyBuckets` の影響を評価します。 | 原典の `--network=host` はネットワーク分離を弱めます。S3 上の TAR の取得権限と、アプリが使う AWS 操作の権限を個別に見積もります。 |
| コンテナ内のストリームマネージャー（pp. 1499–1502） | Stream Manager SDK のクライアント認証を維持し、非既定ポートの取得には IPC を使用。S3 への書き込みはエクスポート側に対象バケット・キーへの権限が必要。 | 原典例はホストネットワークと作業ディレクトリのマウントを追加。書き込み範囲を作業ディレクトリに限定します。 |

Linux の rootful Docker では、`docker` グループによるデーモンアクセスは root 相当の強い権限です。共通の `ggc_user` をこのグループに入れると、そのユーザーを共有するコンポーネントに操作権限が広がります。`RequiresPrivilege: true` を指定したライフサイクルは Nucleus と同じユーザーで動きます。Nucleus が root なら対象のスクリプトも root で実行されます。コンテナ内の非 root ユーザー指定とは別の設定です。A9E では通常のホスト実行ユーザーにデーモンアクセスを与えず、Docker 操作が必要な信頼済みコンポーネントと機器に限定します。Rootless Docker は別構成として、採用版の Greengrass と Docker CLI／ソケット構成の互換性を確認します。[Docker のグループ権限][docker-group]

原典の ECR・S3 ポリシーはどちらも `Resource: ["*"]` です。運用時は `ecr:GetAuthorizationToken` の `*` と、リポジトリ ARN で絞れる取得アクションを別のステートメントにします。S3 の取得は対象オブジェクトへ、IPC の発行権限は必要な操作とトピックへ制限します。一覧表示のためだけの広域権限を、ファイル取得用途のロールに加える必要はありません。[ECR のアクションとリソース][ecr-iam]・[S3 成果物の取得権限](artifacts.md#コアデバイスの取得権限)

### A9E での選択例

架空の設備で、成果物 `thresholds.json` を参照して計測データをローカルで集計する想定です。標準 ABOS のコンテナ基盤は Podman です。[製品マニュアル v1.18.0 §2.1.3、§2.1.4.1（本文 pp. 42–44）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=42)・[ABOS の構成](../../../a9e/os/abos.md#abos-の構成)

| 選択 | 適用条件とファイルアクセス | 判断に使う原典 |
| --- | --- | --- |
| ホスト上のジェネリックコンポーネント | AArch64 の実行物と既存のホストライブラリで動作するなら候補。専用の `a9e_reader:a9e_reader` を `runWith.posixUser` に設定し、`thresholds.json` は `Read: OWNER`／`Execute: NONE`。出力は別の専用作業ディレクトリへ。Docker グループやホストネットワークは不要。 | 実行ユーザー pp. 460–464 冒頭、レシピの `Permission` pp. 1524–1525。 |
| コンテナ内の集計処理 | 追加ライブラリをイメージで配布したい場合の候補。Arm64 イメージを用意し、設定だけを読み取り専用でマウントする。コンテナ内 UID/GID がホストにマップされた後に、設定ファイルとパスに必要な権限を持つことを確認する。書き込みは出力先のみに付与し、アプリにはデーモンソケットを渡さない。 | Docker の要件 pp. 1480–1483、パブリック／プライベート／TAR の各配布構成 pp. 1484–1493、追加接続を使う場合は pp. 1493–1502。 |

合成例では、入力ファイルの所有者が UID 12001、モードが `0400`、親ディレクトリを通過できると仮定します。ホストの実効 UID が 12001 なら読み取れます。コンテナの実効 UID がホストで別の UID にマップされると、読み取り専用でマウントしてもアクセスは拒否されます。ホスト実行と同じアクセスを与える場合は UID マッピングまたは専用の共有ディレクトリを設計します。書き込みが必要な出力先は入力と分けます。

Greengrass の Docker 構成として選ぶ場合、対象 A9E に原典の Docker Engine と必要に応じて Compose があり、デーモンへのアクセス、レジストリのリージョン・到達性、デプロイ時の取得権限が成り立つことが条件です。標準 ABOS の Podman 用にアプリを配布する方式は [ABOS のコンテナ管理](../../../a9e/software/containers.md) に従います。Podman や Docker 互換 CLI の存在だけで、Docker アプリケーションマネージャーや原典の Compose レシピの互換性は判断できません。

次の判断フローは上の設計例を図にしたものです。

```mermaid
flowchart TD
  Start["A9E で計測データを集計"] --> Host{"ホストの ABI とライブラリで動くか"}
  Host -->|はい| Process["専用ユーザーでホスト実行"]
  Host -->|いいえ| Engine{"Arm64 イメージと対応 Docker Engine を使えるか"}
  Engine -->|はい| Container["必要なファイルのみマウントしてコンテナ実行"]
  Engine -->|確認できない| Pending["Greengrass の Docker 構成は保留"]
  Process --> Files["ファイルの所有者と実効 UID/GID を確認"]
  Container --> Files
```

A9E 向け設計図。根拠は「コンポーネントを実行するユーザーを設定する」本文 pp. 460–464 冒頭、「Docker コンテナの実行 › 要件」本文 pp. 1480–1483、および製品マニュアル §2.1.3 です。

**未確認の条件**。対象実機の ABOS・Nucleus・エンジンの版、Docker／Compose の起動可否、CPU・ストレージ容量、UID/GID マッピング、実ファイルの所有者と権限、ネットワーク／プロキシ／レジストリ接続、AWS アカウントの IAM・IoT・レジストリポリシー、取得・起動・IPC・ストリーム出力は未確認です。このページの例は原典照合、静的な構文検査、合成データとローカルの表示確認に用います。

[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[terms]: https://aws.amazon.com/terms/
[aws-user]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/configure-greengrass-core-v2.html
[aws-docker]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/run-docker-container.html
[deploy]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_ComponentDeploymentSpecification.html
[psexec]: https://learn.microsoft.com/sysinternals/downloads/psexec
[installer]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-installer.html
[dam]: https://docs.aws.amazon.com/greengrass/v2/developerguide/docker-application-manager-component.html
[getting-started]: https://docs.aws.amazon.com/greengrass/v2/developerguide/getting-started.html
[engine]: https://docs.docker.com/engine/
[docker-group]: https://docs.docker.com/engine/install/linux-postinstall/#manage-docker-as-a-non-root-user
[volume]: https://docs.docker.com/engine/storage/volumes/
[daemon-proxy]: https://docs.docker.com/engine/daemon/proxy/
[compose]: https://docs.docker.com/compose/
[publish]: develop-and-publish.md#コアデバイスにデプロイするコンポーネントをパブリッシュ
[ipc]: https://docs.aws.amazon.com/greengrass/v2/developerguide/interprocess-communication.html
[ipc-auth]: https://docs.aws.amazon.com/greengrass/v2/developerguide/interprocess-communication.html#ipc-authorization-policies
[ipc-mqtt]: https://docs.aws.amazon.com/greengrass/v2/developerguide/ipc-iot-core-mqtt.html
[aws-services]: https://docs.aws.amazon.com/greengrass/v2/developerguide/interact-with-aws-services.html
[host-network]: https://docs.docker.com/engine/network/drivers/host/
[stream]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-data-streams.html
[stream-config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-stream-manager.html
[stream-connect]: https://docs.aws.amazon.com/greengrass/v2/developerguide/use-stream-manager-in-custom-components.html
[ecr-iam]: https://docs.aws.amazon.com/service-authorization/latest/reference/list_ecr.html
