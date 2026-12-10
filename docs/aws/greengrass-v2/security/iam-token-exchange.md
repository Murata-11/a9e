# Greengrass V2 の IAM ロールとトークン交換

Greengrass コアデバイスは X.509 証明書で AWS IoT に認証し、トークン交換ロールの一時認証情報を取得します。カスタムコンポーネントはローカルのトークン交換サービスを通じてこれを受け取り、S3 などの AWS API リクエストに署名します。この構成ではコアデバイスに長期の AWS アクセスキー ID とシークレットアクセスキーを保存する必要がありません。

## 原典との対応

| 原典の章・節 | 本文ページ | このページ |
| --- | --- | --- |
| コンポーネント › AWSが提供したコンポーネント › トークン交換サービス | [1327–1331](../../../../greengrass-v2-developer-guide.pdf#page=1351) | [トークン交換サービス](#トークン交換サービス) |
| セキュリティ › ID とアクセス管理 › コアデバイスが AWS サービスとやり取りできるように認可する | [2176–2180](../../../../greengrass-v2-developer-guide.pdf#page=2200) | [コアデバイスの認可](#コアデバイスの認可) |
| 同節 › コアデバイスに対するサービスロールのアクセス許可 | [2177–2179](../../../../greengrass-v2-developer-guide.pdf#page=2201) | [バージョン別の既定ポリシー](#バージョン別の既定ポリシー) |
| 同節 › コンポーネントのアーティファクトの S3 バケットへのアクセスを許可する | [2179–2180](../../../../greengrass-v2-developer-guide.pdf#page=2203)、手順の続きは [2181 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=2205) | [S3 アーティファクトを取得するための権限](#s3-アーティファクトを取得するための権限) |

出典は AWS IoT Greengrass デベロッパーガイド、バージョン 2（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates.）です。日本語版 PDF を照合し、AWS 公開版に基づく文章を独自の日本語で再構成しました。説明の表形式化、英語版で確認した OS 名の補足、JSON のインデントと CLI の PDF 折り返しの整形、Mermaid 図と架空例の追加を行いました。AWS 公開版文書に基づく改編部分は CC BY-SA 4.0、公開版に対応する AWS のコード例は MIT-0 です。[トークン交換サービス][tes] ｜ [コアデバイスの認可][role] ｜ [AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html)

## トークン交換サービス

### 証明書から AWS API 呼び出しまで

`aws.greengrass.TokenExchangeService`（TES）はコアデバイス上のローカルサーバーです。Nucleus の `iotRoleAlias` を使って AWS IoT 認証情報プロバイダーへ接続し、ロールに基づく AWS 認証情報をコンポーネントの SDK に渡します。SDK は `AWS_CONTAINER_CREDENTIALS_FULL_URI` でローカル URI を見つけ、`AWS_CONTAINER_AUTHORIZATION_TOKEN` でローカルの要求を認可します。AWS API への署名には、TES から受け取る有効期限付きのアクセスキー ID、シークレットアクセスキー、セッショントークンを使います。[AWS サービスとのやり取り][interact] ｜ [AWS IoT 認証情報プロバイダー][provider]

```mermaid
sequenceDiagram
    participant SDK as コンポーネントの AWS SDK
    participant TES as トークン交換サービス<br/>コア上のローカルサーバー
    participant IoT as AWS IoT 認証情報プロバイダー
    participant Alias as AWS IoT ロールエイリアス
    participant STS as AWS STS
    participant Role as IAM トークン交換ロール
    participant Service as AWS サービス

    SDK->>TES: ローカル URI に認可トークン付きで要求
    Note over TES,IoT: AWS 側の一時認証情報を取得する場合
    TES->>IoT: X.509 証明書で相互 TLS、iotRoleAlias を指定
    IoT->>IoT: 証明書と IoT ポリシーの許可を確認
    IoT->>Alias: 指定されたエイリアスを解決
    Alias-->>IoT: 対応する IAM ロール ARN
    IoT->>STS: 対応するロールの引き受けを要求
    STS->>Role: 信頼ポリシーを評価
    STS-->>IoT: 一時 AWS 認証情報
    IoT-->>TES: 一時 AWS 認証情報
    TES-->>SDK: 一時 AWS 認証情報
    SDK->>Service: 一時認証情報で署名した API 要求
    Note over Role,Service: ロールの権限などから<br/>操作と対象を評価
```

図「証明書から AWS API 呼び出しまで」は、認証と認可が成功する場合の新規作図です。原典の「トークン交換サービス」本文 [p. 1327](../../../../greengrass-v2-developer-guide.pdf#page=1351) と「コアデバイスが AWS サービスとやり取りできるように認可する」本文 [pp. 2176–2177](../../../../greengrass-v2-developer-guide.pdf#page=2200) の記述を接続し、STS と署名の流れを [AWS IoT 認証情報プロバイダーの公開ガイド][provider] で補いました。

**重要**　SDK にこの認証情報取得方式が追加されたのは 2016 年 7 月 13 日です。同日以降に作成された SDK バージョンを使います。[本文 p. 1328](../../../../greengrass-v2-developer-guide.pdf#page=1352) ｜ [サポートされている AWS SDK](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html#task-iam-roles-minimum-sdk)

**注記**　SDK のデフォルト認証情報チェーンは、存在する別の認証情報を使用する場合があります。Amazon ECS では `AWS_CONTAINER_CREDENTIALS_RELATIVE_URI` が `AWS_CONTAINER_CREDENTIALS_FULL_URI` より優先されるため、TES の認証情報を使えない場合があります。[本文 p. 1328](../../../../greengrass-v2-developer-guide.pdf#page=1352) ｜ [標準化された認証情報プロバイダー](https://docs.aws.amazon.com/sdkref/latest/guide/standardized-credentials.html)

### バージョン、タイプ、OS、依存関係

原典対象のバージョン系列は `2.0.x` です。TES はジェネリックコンポーネント（`aws.greengrass.generic`）で、Nucleus がライフサイクルスクリプトを実行します。TES 自体に依存関係はありません。TES を利用する側のカスタムコンポーネントはレシピの `ComponentDependencies` に `aws.greengrass.TokenExchangeService` を指定します。対応 OS は Linux と Windows です。日本語版 PDF の OS 一覧には「Linux」「Server」と印刷されているため、2 項目目は英語公開版の「Windows」と原典の Windows 用ログ手順を照合して記載しています。[本文 pp. 1328–1329](../../../../greengrass-v2-developer-guide.pdf#page=1352) ｜ [英語公開版の OS 一覧](https://docs.aws.amazon.com/greengrass/v2/developerguide/token-exchange-service-component.html#token-exchange-service-component-os) ｜ [コンポーネントタイプ](https://docs.aws.amazon.com/greengrass/v2/developerguide/develop-greengrass-components.html#greengrass-component-types) ｜ [AWS サービスとのやり取り][interact]

### 設定

デプロイ時に変更できます。`port` は TES への接続ポートで、変更すると TES が再起動します。`credentialRetryInSec` は認証情報要求のエラー種別ごとの再試行間隔を秒単位で指定します。[本文 pp. 1329–1330](../../../../greengrass-v2-developer-guide.pdf#page=1353)

| `credentialRetryInSec` のキー | 対象 | 既定値（秒） | 有効範囲（秒） |
| --- | --- | ---: | ---: |
| `clientError` | HTTP 4xx | 120 | 10～42900 |
| `serverError` | HTTP 5xx | 60 | 10～42900 |
| `unknownError` | 接続エラーおよび HTTP 4xx・5xx の範囲外 | 300 | 10～42900 |

原典の設定マージ例です。出典は [本文 p. 1330](../../../../greengrass-v2-developer-guide.pdf#page=1354) です。

```json
{
  "port": 2020,
  "credentialRetryInSec": {
    "clientError": 30,
    "serverError": 45,
    "unknownError": 60
  }
}
```

### ローカルログファイル

TES は Greengrass nucleus と同じ `greengrass.log` を使用します。既定ルートでのパスは Linux で `/greengrass/v2/logs/greengrass.log`、Windows で `C:\greengrass\v2\logs\greengrass.log` です。コア上でリアルタイムに追跡する原典の例では、ルートが異なる場合はそれぞれ `/greengrass/v2` と `C:\greengrass\v2` を実際のルートに置き換えます。[本文 pp. 1330–1331](../../../../greengrass-v2-developer-guide.pdf#page=1354)

Linux

```bash
sudo tail -f /greengrass/v2/logs/greengrass.log
```

Windows（PowerShell）

```powershell
Get-Content C:\greengrass\v2\logs\greengrass.log -Tail 10 -Wait
```

### 変更ログ

[本文 p. 1331](../../../../greengrass-v2-developer-guide.pdf#page=1355)

| バージョン | 変更 |
| --- | --- |
| 2.0.3 | 当初のバージョン |

## コアデバイスの認可

| 設定方法 | 設定内容と選択条件 |
| --- | --- |
| インストーラーで自動プロビジョニング | `--provision true` で、ロール、権限ポリシー、ロールを指す IoT ロールエイリアスなどを準備する。ロール名とエイリアス名は指定可能。名前を省略すると `GreengrassV2TokenExchangeRole` と `GreengrassV2TokenExchangeRoleAlias` が使われ、既定の権限ポリシーは `GreengrassV2TokenExchangeRoleAccess`。信頼先は `credentials.iot.amazonaws.com`。 |
| 既存のコアで設定 | Greengrass nucleus の `iotRoleAlias` に使用する AWS IoT ロールエイリアス名を設定する。有効なデバイス証明書、エイリアスを許可する IoT ポリシー、エイリアスの参照先ロールとその両ポリシーを確認する。 |

**重要**　自動作成される最小アクセス許可に S3 オブジェクトの読み取りは含まれません。S3 上のアーティファクトや、コンポーネントが実行時に使うデータに応じ、ロールの権限を追加します。[本文 pp. 2176–2177](../../../../greengrass-v2-developer-guide.pdf#page=2200) ｜ [インストーラーの設定](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/install-greengrass-v2.html)

### 三つのポリシーを確認する

| 確認するもの | 許可と対象 | 確認する担当者と設定箇所 |
| --- | --- | --- |
| 証明書に付く AWS IoT ポリシー | `iot:AssumeRoleWithCertificate` を使用するロールエイリアスの ARN（`arn:aws:iot:<region>:<account-id>:rolealias/<alias-name>`）に許可する。 | AWS IoT のデバイス登録担当。AWS IoT Core でコアの証明書にアタッチされたポリシーと、ロールエイリアスが参照する IAM ロール ARN を照合する。Greengrass のデプロイ担当は Nucleus の `iotRoleAlias` とエイリアス名を照合する。 |
| IAM ロールの信頼ポリシー | サービスプリンシパル `credentials.iot.amazonaws.com` に `sts:AssumeRole` を許可する。 | IAM 管理担当。IAM のトークン交換ロールの信頼関係を確認する。 |
| AWS リソースへのアクセス権限 | トークン交換ロールの権限ポリシーで必要な API アクションと対象 ARN を許可する。実効権限を判断する際は対象サービス側のポリシーと明示的な拒否も確認する。 | IAM 管理担当が IAM ロールの「許可」、S3 などのリソース所有者がバケットポリシーなどのリソース側設定を確認する。コンポーネント開発担当が API と対象を提示する。 |

信頼先と権限の出典は [本文 pp. 2176–2179](../../../../greengrass-v2-developer-guide.pdf#page=2200) です。IoT 側の設定と信頼ポリシーのアクションは [コアデバイスの最小 AWS IoT ポリシー](device-identity.md#コアデバイスの最小-aws-iot-ポリシー) と [AWS IoT 認証情報プロバイダー][provider] を参照してください。

### バージョン別の既定ポリシー

Greengrass Core ソフトウェアがロールを作成する場合、ロール名に `Access` を連結したポリシー名が既定です。原典のポリシーでコアは AWS に接続し、ログを送信できます。許可アクションは Nucleus のバージョンにより変わります。後述する S3 オブジェクトの取得権限を選ぶときは、既定の `s3:GetBucketLocation` と区別します。[本文 pp. 2177–2179](../../../../greengrass-v2-developer-guide.pdf#page=2201)

**Greengrass nucleus v2.5.0 以降**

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

**v2.4.x**

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iot:DescribeCertificate",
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

**v2.4.0 より前**

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iot:DescribeCertificate",
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogStreams",
        "iot:Connect",
        "iot:Publish",
        "iot:Subscribe",
        "iot:Receive",
        "s3:GetBucketLocation"
      ],
      "Resource": "*"
    }
  ]
}
```

### S3 アーティファクトを取得するための権限

配置担当とコアデバイスの責務、オブジェクト ARN のスコープ、デプロイ時の確認箇所は [成果物の S3 配置と取得権限](../components/artifacts.md#コアデバイスの取得権限) を参照してください。

コアデバイスが S3 上のコンポーネントアーティファクトをデプロイ時にダウンロードするには、トークン交換ロールに対象オブジェクトの `s3:GetObject` が必要です。以下は原典の管理手順です。コマンドは AWS リソースを変更する操作の参照例です。[本文 pp. 2179–2180](../../../../greengrass-v2-developer-guide.pdf#page=2203) ｜ [手順 3 の続き、本文 p. 2181 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=2205)

1. `component-artifact-policy.json` を用意します。原典の例は指定バケット内の全オブジェクトを許可します。`amzn-s3-demo-bucket` は対象バケット名に置き換えます。

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": ["s3:GetObject"],
         "Resource": "arn:aws:s3:::amzn-s3-demo-bucket/*"
       }
     ]
   }
   ```

2. JSON ファイルを指定して管理ポリシーを作成し、出力のポリシーメタデータから ARN を控えます。

   Linux／Unix

   ```bash
   aws iam create-policy \
     --policy-name MyGreengrassV2ComponentArtifactPolicy \
     --policy-document file://component-artifact-policy.json
   ```

   Windows コマンドプロンプト（CMD）

   ```bat
   aws iam create-policy ^
     --policy-name MyGreengrassV2ComponentArtifactPolicy ^
     --policy-document file://component-artifact-policy.json
   ```

   PowerShell

   ```powershell
   aws iam create-policy `
     --policy-name MyGreengrassV2ComponentArtifactPolicy `
     --policy-document file://component-artifact-policy.json
   ```

3. コアで使っているロール名と手順 2 で控えたポリシー ARN に置き換え、ポリシーをロールにアタッチします。原典では、コマンドが出力なしで正常終了すればアタッチは成功し、コアに対象バケットのアーティファクトを取得する権限が加わります。

   Linux／Unix

   ```bash
   aws iam attach-role-policy \
     --role-name GreengrassV2TokenExchangeRole \
     --policy-arn arn:aws:iam::123456789012:policy/MyGreengrassV2ComponentArtifactPolicy
   ```

   Windows コマンドプロンプト（CMD）

   ```bat
   aws iam attach-role-policy ^
     --role-name GreengrassV2TokenExchangeRole ^
     --policy-arn arn:aws:iam::123456789012:policy/MyGreengrassV2ComponentArtifactPolicy
   ```

   PowerShell

   ```powershell
   aws iam attach-role-policy `
     --role-name GreengrassV2TokenExchangeRole `
     --policy-arn arn:aws:iam::123456789012:policy/MyGreengrassV2ComponentArtifactPolicy
   ```

## A9E向け設計補足

### 既知の S3 オブジェクトを読む架空例

A9E 上の架空のコンポーネント `com.example.a9e.ConfigReader` が、同一 AWS アカウントの汎用 S3 バケットにある設定ファイル `config/line-a.json` を、既知のキーで `GetObject` する設計です。バケット名は架空の `amzn-s3-demo-a9e-config`、暗号化は SSE-S3、要求はバージョン ID なし、他のポリシーによる拒否はないものとします。

1. 開発担当がレシピの TES 依存関係と、SDK がローカル URI・認可トークンを使う起動構成を確認します。別の認証情報が SDK に優先される構成も確認します。[トークン交換サービス、本文 pp. 1327–1328](../../../../greengrass-v2-developer-guide.pdf#page=1351)
2. IoT 担当と IAM 担当が、コアの証明書から所定のエイリアスに `iot:AssumeRoleWithCertificate` が許可され、エイリアスが参照するロールを `credentials.iot.amazonaws.com` が引き受けられることを確認します。[コアデバイスの認可、本文 pp. 2176–2177](../../../../greengrass-v2-developer-guide.pdf#page=2200)
3. IAM 担当は、実行時の読み取りに必要な `s3:GetObject` を次のオブジェクト ARN 一つに限定します。S3 リソース所有者は、バケット側の条件がこのアクセスを妨げないことを確認します。原典のアーティファクト用バケット全体の例から、アクションを維持して対象だけを絞っています。[S3 バケットへのアクセスを許可する、本文 pp. 2179–2180](../../../../greengrass-v2-developer-guide.pdf#page=2203) ｜ [S3 API の必要権限][s3-actions]

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::amzn-s3-demo-a9e-config/config/line-a.json"
    }
  ]
}
```

| 用途・条件 | 権限の選び方 |
| --- | --- |
| 既知のキーを直接読む | この例の追加許可は上記の `s3:GetObject`。一覧・バケット列挙・書き込みを行わないため、その操作の許可は不要。 |
| キーを一覧で探す設計に変わる | `s3:ListBucket` をバケット ARN に対して検討し、必要なプレフィックスに絞る。 |
| 対象が SSE-KMS または別アカウントになる | SSE-KMS では `kms:Decrypt` と KMS キー側の許可を確認する。別アカウントの S3 ではロール側とバケット側双方の許可を確認する。 |
| 同じコアが S3 からデプロイ用アーティファクトも取得する | ランタイム用の設定ファイルと、デプロイ用のオブジェクトを別々に特定し、各 ARN の `s3:GetObject` を判断する。 |

TES を使うコンポーネントはコアに設定されたトークン交換ロールの権限を共有します。オブジェクト ARN を限定すると、そのロールが使える対象は絞れます。コンポーネントごとに権限を隔離する要件がある場合は、この共有ロールの設定だけで足りるかを別途評価します。[AWS サービスとのやり取り][interact] ｜ [S3 API の必要権限][s3-actions] ｜ [S3 のアクセス管理](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-overview.html)

**A9E・実環境で未確認**　この例は Nucleus を前提としています。A9E の ABOS と Nucleus の採用構成、SDK のバージョン・認証情報チェーン、ホストやコンテナからの TES 到達性、AWS への通信・時刻同期、実際のポリシー評価と S3 の応答は文書照合の範囲外です。確認には構成選定と実環境が必要です。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [Nucleus と Nucleus Lite の選定](../fundamentals/runtime-selection.md)

[Greengrass V2 の分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[tes]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/token-exchange-service-component.html
[role]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-service-role.html
[interact]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interact-with-aws-services.html
[provider]: https://docs.aws.amazon.com/iot/latest/developerguide/authorizing-direct-aws.html
[s3-actions]: https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-with-s3-policy-actions.html
