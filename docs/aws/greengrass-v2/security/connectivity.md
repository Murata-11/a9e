# Greengrass V2 の通信先、ポート、ネットワークプロキシ

Greengrass コアデバイスとコンポーネントは、AWS サービスやその他のサイトに外向きの接続を開始します。プロキシ、ファイアウォール、Amazon VPC セキュリティグループで通信を制限する場合は、利用する機能、導入方式、Nucleus のバージョンに合わせて宛先とポートを選びます。以下の設定例は Greengrass Nucleus（`aws.greengrass.Nucleus`）向けです。

## 原典との対応

| 原典の章・節 | 本文ページ | このページ |
| --- | --- | --- |
| AWS IoT Greengrass コアデバイスのセットアップ › AWS IoT Greengrass Core ソフトウェアを設定する › ポート 443 での接続またはネットワークプロキシを通じた接続 | [466–473](../../../../greengrass-v2-developer-guide.pdf#page=490)、同節の `networkProxy` 項目定義は [474 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=498) まで | [接続方式の比較](#接続方式の比較)、[ポートとプロキシの設定](#ポートとプロキシの設定) |
| セキュリティ › プロキシまたはファイアウォールを介したデバイストラフィックを許可する | [2203–2210](../../../../greengrass-v2-developer-guide.pdf#page=2227) | [通信先と外向きポート](#通信先と外向きポート) |

出典は AWS IoT Greengrass デベロッパーガイド、バージョン 2（Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates.）です。リポジトリの日本語版 PDF を照合し、英語公開版の表現も確認したうえで、本文を独自の日本語で再構成しました。変更内容は比較表とサービス・プロトコル列の追加、PDF の折り返しの整形、プロキシ例の認証値のプレースホルダー化、公開実装との相違の注記、A9E の架空例と判断フローの追加です。AWS 公開版に基づく改編は CC BY-SA 4.0、対応する AWS のコード例は MIT-0 です。[接続設定の公開版][configure] ｜ [通信先の公開版][traffic] ｜ [AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html)

## 接続方式の比較

制限のあるネットワークでは、HTTPS 用の TCP 443 が開いていても MQTT 用の TCP 8883 が閉じていたり、外部通信すべてにプロキシ利用が求められたりします。TCP 443 の許可範囲は宛先とアプリケーションプロトコルも含めて確認します。プロキシ利用時は、端末からプロキシまでのポートと、プロキシから AWS までのポートを個別に確認します。[本文 pp. 466–468](../../../../greengrass-v2-developer-guide.pdf#page=490)

| 方式 | AWS 側の通信 | TLS・認証と適用条件 | Nucleus の設定 |
| --- | --- | --- | --- |
| 標準の直接接続 | AWS IoT Core の MQTT は TCP 8883。Greengrass データプレーンの HTTPS は TCP 8443。認証情報取得や S3 は TCP 443 | MQTT は TLS と X.509 クライアント証明書、データプレーンの HTTPS も証明書ベースのクライアント認証。Nucleus v2.0.3 以前の Greengrass データプレーンは 8443 への接続が必須 | MQTT と Greengrass データプレーンの既定ポートを使う |
| TCP 443 の直接接続 | MQTT と Greengrass データプレーンの HTTPS をそれぞれ 443 に設定 | MQTT の認証は下記の原典と実装の差を参照。HTTPS はクライアント証明書と TLS の ALPN（Application-Layer Protocol Negotiation）が必要。Nucleus v2.0.4 以降で、Java 8 Update 252 以降、または Java 9 以降の全更新が ALPN に対応 | `mqtt.port: 443`、`greengrassDataPlanePort: 443` |
| 管理者が許可した HTTP または HTTPS プロキシ | AWS 側のポートは各通信の設定による。443 の設定と組み合わせられる。旧版の MQTT には条件付きの宛先がある | HTTP・HTTPS プロキシは Basic 認証に対応。端末から HTTP プロキシまでの区間にはプロキシ用の TLS がない。HTTPS プロキシは Nucleus v2.5.0 以降とプロキシ CA に対する信頼設定が必要。AWS 側の TLS とクライアント認証の条件も確認する | `networkProxy` と AWS 側に必要なポート設定を組み合わせる |

**MQTT 443 の認証に関する資料差**　本文 p. 467 と [英語公開版][configure] の概要はデバイスのサービスロールで認証すると説明しています。一方、原典の設定例と同じ Nucleus v2.18.4 の標準実装では、指定ポートやプロキシ設定をデバイス ID の MQTT ビルダーに渡し、ファイルベースの既定プロバイダーはデバイス証明書と秘密鍵で相互 TLS を構成します。AWS IoT Core の標準データエンドポイントで X.509 を使う MQTT 443 の ALPN 名は `x-amzn-mqtt-ca` です。版ごとの認証方式を選定する際は、ポート番号に加えて使用する実装とサービスのプロトコル条件を確認します。[本文 p. 467](../../../../greengrass-v2-developer-guide.pdf#page=491) ｜ [v2.18.4 MQTT 実装][mqtt-source] ｜ [v2.18.4 既定の証明書プロバイダー][key-source] ｜ [AWS IoT Core のプロトコルとポート][protocols]

**旧版でプロキシを使う場合の重要事項**　本文 pp. 470–471 は Nucleus v2.4.0 以前を対象とし、デバイスのロールに `iot:Connect`、`iot:Publish`、`iot:Receive`、`iot:Subscribe` の許可を求めています。対象の旧方式では、プロキシ経由の MQTT 認証に X.509 を使えず、トークン交換サービスで得た AWS 認証情報を使用します。v2.3.0 の公開実装では、このプロキシ経由の経路を MQTT over WebSocket Secure（WSS）として構成します。この権限がなければクラウドからのデプロイの受信・インストールに必要な MQTT を利用できません。本文 p. 2208 も同じバージョン表記で条件付き宛先を挙げています。両節の英語公開版は `earlier than v2.4.0`（v2.4.0 未満）と記載し、v2.4.0 の公開実装はプロキシがある場合もデバイス証明書と秘密鍵を使う MQTT ビルダーを使用します。v2.4.0 ちょうどの許可判断にはこの差を記録し、採用ビルドに適用する条件を確認します。[本文 pp. 470–471](../../../../greengrass-v2-developer-guide.pdf#page=494) ｜ [本文 p. 2208](../../../../greengrass-v2-developer-guide.pdf#page=2232) ｜ [設定の英語版][configure] ｜ [通信先の英語版][traffic] ｜ [v2.3.0 の MQTT 実装][mqtt-source-230] ｜ [v2.4.0 の MQTT 実装][mqtt-source-240] ｜ [IAM ロールとトークン交換](iam-token-exchange.md)

## ポートとプロキシの設定

既存のコアデバイス 1 台またはグループには、デプロイで `aws.greengrass.Nucleus` の設定をマージします。デプロイ定義の `configurationUpdate.merge` にはシリアル化した JSON オブジェクトを文字列で指定します。新規インストール時は、手動、フリート、カスタムのいずれかのプロビジョニングでインストーラー引数 `--init-config` を使い、選んだ設定を初期設定に渡せます。[本文 pp. 468–472](../../../../greengrass-v2-developer-guide.pdf#page=492)

### MQTT を 443 に設定する

`mqtt` の設定更新で Nucleus は再起動します。原典のマージ内容とデプロイ例です。[本文 pp. 468–469](../../../../greengrass-v2-developer-guide.pdf#page=492)

```json
{
  "mqtt": {
    "port": 443
  }
}
```

```json
{
  "components": {
    "aws.greengrass.Nucleus": {
      "version": "2.18.4",
      "configurationUpdate": {
        "merge": "{\"mqtt\":{\"port\":443}}"
      }
    }
  }
}
```

### HTTPS を 443 に設定する

対象は Greengrass データプレーン用の HTTPS です。適用には Nucleus v2.0.4 以降と、上記の ALPN 対応の Java が必要です。原典のマージ内容とデプロイ例です。[本文 pp. 467、469–470](../../../../greengrass-v2-developer-guide.pdf#page=491)

```json
{
  "greengrassDataPlanePort": 443
}
```

```json
{
  "components": {
    "aws.greengrass.Nucleus": {
      "version": "2.18.4",
      "configurationUpdate": {
        "merge": "{\"greengrassDataPlanePort\":443}"
      }
    }
  }
}
```

### ネットワークプロキシを設定する

`networkProxy` の設定更新で Nucleus は再起動します。以下は本文のマージ内容とデプロイ例です。宛先と除外先は原典の例示用の値です。デプロイ例のユーザー名とパスワードはプレースホルダーに変更しています。本番では管理者が承認したプロキシと除外先を使用し、認証情報は管理手順に従って取り扱います。[本文 pp. 471–472](../../../../greengrass-v2-developer-guide.pdf#page=495)

```json
{
  "networkProxy": {
    "noProxyAddresses": "http://192.168.0.1,www.example.com",
    "proxy": {
      "url": "https://my-proxy-server:1100"
    }
  }
}
```

```json
{
  "components": {
    "aws.greengrass.Nucleus": {
      "version": "2.18.4",
      "configurationUpdate": {
        "merge": "{\"networkProxy\":{\"noProxyAddresses\":\"http://192.168.0.1,www.example.com\",\"proxy\":{\"url\":\"https://my-proxy-server:1100\",\"username\":\"<PROXY_USER>\",\"password\":\"<PROXY_PASSWORD>\"}}}"
      }
    }
  }
}
```

| `networkProxy` の項目 | 形式・条件 |
| --- | --- |
| `noProxyAddresses` | 任意。プロキシの対象から外す IP アドレスまたはホスト名をカンマで区切る |
| `proxy` | 接続先プロキシの設定を格納する |
| `proxy.url` | `scheme://userinfo@host:port`。スキームは `http` または `https`。ホスト名または IP アドレスを指定。ポートを省略した場合は HTTP が 80、HTTPS が 443 |
| URL 内の `userinfo` | 任意。ユーザー名とパスワードをここに指定すると、`proxy.username` と `proxy.password` は無視される |
| `proxy.username`、`proxy.password` | いずれも任意。プロキシ認証に使用するユーザー名とパスワード |

HTTPS プロキシには Nucleus v2.5.0 以降と、次の信頼設定が必要です。項目の定義は同じ節の本文 p. 474 冒頭に続きます。[本文 pp. 473–474 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=497)

Core ソフトウェアは `ALL_PROXY`、`HTTP_PROXY`、`HTTPS_PROXY`、`NO_PROXY` をコンポーネントに渡します。プロキシ経由の接続ではコンポーネントがこの設定を使用する必要があります。boto3、cURL、Python の `requests` などは通常これらの変数を参照します。コンポーネントが同名の環境変数を指定済みの場合、その指定が優先されます。[本文 p. 468](../../../../greengrass-v2-developer-guide.pdf#page=492)

### HTTPS プロキシの CA を信頼する

HTTPS プロキシを使用するには、管理者が配布したプロキシのサーバー証明書チェーンをコアデバイスが信頼する必要があります。プロキシ CA を追加していないと、プロキシ経由での通信時にエラーになることがあります。[本文 pp. 472–473](../../../../greengrass-v2-developer-guide.pdf#page=496)

1. コアデバイスの Amazon ルート CA ファイルを特定します。自動プロビジョニングでは `/greengrass/v2/rootCA.pem`、手動またはフリートプロビジョニングでは `/greengrass/v2/AmazonRootCA1.pem` にある場合があります。該当する場所にないときは `/greengrass/v2/config/effectiveConfig.yaml` の `system.rootCaPath` を参照します。
2. Amazon ルート CA ファイルにプロキシサーバー CA 証明書の内容を追加します。既存の Amazon ルート CA を信頼したまま、プロキシの証明書チェーンも検証できる構成にします。

原典の例は同じファイル内にプロキシ CA と Amazon ルート CA の PEM ブロックを示しています。以下には例示用の省略箇所が含まれます。実際の設定には正規に配布された証明書を使います。[本文 p. 473 の PEM 例](../../../../greengrass-v2-developer-guide.pdf#page=497)

```text
-----BEGIN CERTIFICATE-----
MIIEFTCCAv2gAwIQWgIVAMHSAzWG/5YVRYtRQOxXUTEpHuEmApzGCSqGSIb3DQEK
\nCwUAhuL9MQswCQwJVUzEPMAVUzEYMBYGA1UECgwP1hem9uLmNvbSBJbmMuMRww
... content of proxy CA certificate ...
+vHIRlt0e5JAm5\noTIZGoFbK82A0/nO7f/t5PSIDAim9V3Gc3pSXxCCAQoFYnui
GaPUlGk1gCE84a0X\n7Rp/lND/PuMZ/s8YjlkY2NmYmNjMCAXDTE5MTEyN2cM216
gJMIADggEPADf2/m45hzEXAMPLE=
-----END CERTIFICATE-----


-----BEGIN CERTIFICATE-----
MIIDQTCCAimgF6AwIBAgITBmyfz/5mjAo54vB4ikPmljZKyjANJmApzyMZFo6qBg
ADA5MQswCQYDVQQGEwJVUzEPMA0tMVT8QtPHRh8jrdkGA1UEChMGDV3QQDExBBKW
... content of root CA certificate ...
o/ufQJQWUCyziar1hem9uMRkwFwYVPSHCb2XV4cdFyQzR1KldZwgJcIQ6XUDgHaa
5MsI+yMRQ+hDaXJiobldXgjUka642M4UwtBV8oK2xJNDd2ZhwLnoQdeXeGADKkpy
rqXRfKoQnoZsG4q5WTP46EXAMPLE
-----END CERTIFICATE-----
```

## 通信先と外向きポート

表中のポートは接続先の TCP ポートです。`region` とエンドポイントのプレフィックスは対象アカウントとリージョンに合わせます。「必要」は原典の各表の適用範囲での値です。サービスとプロトコルの列を補い、同じ行に複数のプロトコルがある場合は行を分けています。[本文 pp. 2203–2210](../../../../greengrass-v2-developer-guide.pdf#page=2227)

### 基本操作のためのエンドポイント

AWS IoT の 2 つのアカウント固有の宛先を、対象アカウント・リージョンで取得し、後で使えるよう保存します。以下は原典の手順と成功時の応答例です。[本文 p. 2204](../../../../greengrass-v2-developer-guide.pdf#page=2228)

1. AWS IoT のデータエンドポイントを取得します。

   ```bash
   aws iot describe-endpoint --endpoint-type iot:Data-ATS
   ```

   ```json
   {
     "endpointAddress": "device-data-prefix-ats.iot.us-west-2.amazonaws.com"
   }
   ```

2. AWS IoT の認証情報エンドポイントを取得します。

   ```bash
   aws iot describe-endpoint --endpoint-type iot:CredentialProvider
   ```

   ```json
   {
     "endpointAddress": "device-credentials-prefix.credentials.iot.us-west-2.amazonaws.com"
   }
   ```

| サービス | 用途 | エンドポイントの形式 | プロトコル | ポート | 必要・適用条件 | 本文 |
| --- | --- | --- | --- | --- | --- | --- |
| AWS IoT Greengrass データプレーン | デプロイのインストール、クライアントデバイスに関する操作 | `greengrass-ats.iot.region.amazonaws.com` | HTTPS | 8443 または 443 | はい。v2.0.3 以前は 8443、443 の条件は上の比較表を参照 | [2204–2205](../../../../greengrass-v2-developer-guide.pdf#page=2228) |
| AWS IoT Core データプレーン | デバイス管理に使う MQTT 通信 | `device-data-prefix-ats.iot.region.amazonaws.com` | MQTT（TLS） | 8883 または 443 | はい（データプレーン宛先）。MQTT の設定で選択 | [2205](../../../../greengrass-v2-developer-guide.pdf#page=2229) |
| AWS IoT Core データプレーン | シャドウ同期などのデバイス管理 | `device-data-prefix-ats.iot.region.amazonaws.com` | HTTPS | 8443 または 443 | はい（同じ宛先）。該当する HTTPS データプレーン操作に使用するポート | [2205](../../../../greengrass-v2-developer-guide.pdf#page=2229) |
| AWS IoT 認証情報プロバイダー | S3 アーティファクト取得や他の操作に使う AWS 認証情報の取得 | `device-credentials-prefix.credentials.iot.region.amazonaws.com` | HTTPS | 443 | はい。アカウント固有の認証情報宛先 | [2206](../../../../greengrass-v2-developer-guide.pdf#page=2230) |
| Amazon S3 | デプロイに使うアーティファクトの取得 | `*.s3.amazonaws.com`、`*.s3.region.amazonaws.com` | HTTPS | 443 | はい。プレフィックスは AWS 側で管理され変更され得るため、原典はワイルドカード形式 | [2207](../../../../greengrass-v2-developer-guide.pdf#page=2231) |
| AWS IoT Core の旧版向け MQTT 宛先 | プロキシ経由の旧方式の MQTT 通信 | `data.iot.region.amazonaws.com` | MQTT over WSS（v2.3.0 の実装で確認） | 443 | いいえ（一般には任意）。該当旧版でプロキシを使う場合に必要。v2.4.0 の表記差は上の重要事項を参照 | [2208](../../../../greengrass-v2-developer-guide.pdf#page=2232) |

### 自動プロビジョニングを使用したインストール向けのエンドポイント

自動リソースプロビジョニングで Core ソフトウェアをインストールするときに使用します。[本文 pp. 2209–2210](../../../../greengrass-v2-developer-guide.pdf#page=2233)

| サービス | 用途 | エンドポイントの形式 | プロトコル | ポート | 必要・適用条件 |
| --- | --- | --- | --- | --- | --- |
| AWS IoT Core コントロールプレーン | IoT リソースの作成と既存リソース情報の取得 | `iot.region.amazonaws.com` | HTTPS | 443 | はい。自動プロビジョニング時 |
| IAM | IAM リソースの作成と既存リソース情報の取得 | `iam.amazonaws.com` | HTTPS | 443 | はい。自動プロビジョニング時 |
| AWS STS | AWS アカウント ID の取得 | `sts.region.amazonaws.com` | HTTPS | 443 | はい。自動プロビジョニング時 |
| AWS IoT Greengrass コントロールプレーン | コアデバイスへの Greengrass CLI コンポーネントのデプロイ | `greengrass.region.amazonaws.com` | HTTPS | 443 | いいえ。インストーラーで `--deploy-dev-tools` を使うときに必要 |

### AWS が提供するコンポーネントのエンドポイント

利用するコンポーネントに応じて外向きの宛先が増えます。AWS 提供コンポーネントについては各ページの「要件」で宛先とポートを確認します。組織で作成するコンポーネントについては、そのコンポーネントの実装・構成から必要な宛先を洗い出します。[本文 p. 2210](../../../../greengrass-v2-developer-guide.pdf#page=2234) ｜ [AWS が提供したコンポーネント](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/aws-provided-components.html)

## A9E向け設計補足

架空の工場に、手動プロビジョニング済みの A9E を Ethernet で 1 台設置します。Nucleus v2.18.4 と Java 17 を使い、IoT Core への MQTT、Greengrass の遠隔デプロイ、S3 アーティファクトの取得を想定します。工場の管理者は端末からインターネットへの直接接続を認めず、承認済み HTTPS プロキシから宛先ごとに TCP 443 を許可します。ローカルクライアント、その他の追加コンポーネント、自動プロビジョニング、`--deploy-dev-tools` はこの例の機能に含めません。

```mermaid
flowchart TD
    A["利用機能・導入方式・Nucleus 版を確定"] --> B["AWS 宛先、プロトコル、ポートを選定"]
    B --> C{"承認済みプロキシで宛先と TLS 条件を満たせるか"}
    C -->|はい| D["管理者が許可リストを確定"]
    D --> E["A9E の経路・プロキシ・CA・ポート設定を照合"]
    C -->|いいえ| F["設置を保留し、管理者と条件を確認"]
```

図「管理下のネットワークに設置する際の判断手順」は、本文 [pp. 466–474 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=490) と [pp. 2203–2210](../../../../greengrass-v2-developer-guide.pdf#page=2227) に基づく新規作図です。対象節内に転載・再現対象の構成図、フロー図、状態遷移図はありません。

| 担当 | この例で確認すること |
| --- | --- |
| ネットワーク管理者が正式な許可リストを判断 | A9E から指定のプロキシ FQDN・待受 TCP ポートへの経路を確認。プロキシから AWS へは Greengrass データプレーン、アカウント固有の IoT データと認証情報の 2 宛先、必要な S3 宛先を申請候補にする。申請には TCP 443 に加えて MQTT over TLS と HTTPS の区別、ALPN・クライアント証明書認証を維持できること、S3 プレフィックス変動への扱いを記載する。対象リージョンの実ホスト名、プロキシの許可条件、S3 の扱いを確定して承認する |
| A9E 側の担当者が本体設定を照合 | ABOS の使用インターフェース、DHCP または固定 IP、ルート・ゲートウェイ、DNS、時刻同期を確認。Nucleus をコンテナに配置する構成では実行環境側のルートと名前解決も確認。実効設定の `mqtt.port` と `greengrassDataPlanePort` が 443、`networkProxy.proxy.url` が承認済み HTTPS プロキシであること、除外設定・コンポーネントの環境変数が管理方針と一致すること、Java・Nucleus の版、IoT 宛先、デバイス証明書と鍵、`system.rootCaPath` の AWS CA と承認済みプロキシ CA を照合する |

実際の A9E の ABOS 版、割り当て IP、DNS・時刻同期の指定、AWS リージョンとアカウント固有の FQDN、S3 配信先、プロキシの接続・認証・CA の条件は原典から確定できません。管理者の承認と、上記の条件を満たす構成がそろってから設置可否を判断します。[A9E のネットワーク設定](../../../a9e/os/network.md) ｜ [A9E の時刻同期](../../../a9e/os/time-sync.md) ｜ [コアデバイスの証明書](device-identity.md#x509-証明書)

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[configure]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html#configure-alpn-network-proxy
[traffic]: https://docs.aws.amazon.com/greengrass/v2/developerguide/allow-device-traffic.html
[protocols]: https://docs.aws.amazon.com/iot/latest/developerguide/protocols.html#protocol-port-mapping
[mqtt-source]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/src/main/java/com/aws/greengrass/mqttclient/MqttClient.java#L203-L246
[key-source]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/src/main/java/com/aws/greengrass/security/SecurityService.java#L314-L325
[mqtt-source-240]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.4.0/src/main/java/com/aws/greengrass/mqttclient/MqttClient.java#L151-L172
[mqtt-source-230]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.3.0/src/main/java/com/aws/greengrass/mqttclient/MqttClient.java#L172-L199
