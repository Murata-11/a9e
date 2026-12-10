# コアデバイスの X.509 証明書と AWS IoT ポリシー

原典は AWS IoT Greengrass デベロッパーガイド、バージョン 2 の「セキュリティ」章「デバイス認証と認可」本文 pp. 2145–2160（PDF pp. 2169–2184）です。最小ポリシーの JSON を完結させるため、同じ例の末尾だけ本文 p. 2161（PDF p. 2185）を参照します。各節の位置は [原典索引](../guide-index.md) を参照してください。

出典とライセンス：Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. AWS Site Terms は docs.aws.amazon.com の文書に CC BY-SA 4.0、掲載コードに MIT-0 を指定しています。このページの AWS 文書に基づく改編部分は CC BY-SA 4.0、転載したコード例は MIT-0 です。日本語版 PDF の記述を独自の日本語で再構成し、説明の表形式化、PDF の折り返しの除去、CLI レスポンスの JSON 表現の正規化、関係図と A9E 向け補足の追加を行いました。[原典 PDF（本文 p. 2145）](../../../../greengrass-v2-developer-guide.pdf#page=2169) ｜ [AWS 公開版](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/device-auth.html) ｜ [AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html)

## デバイス認証と認可

Greengrass のコアデバイスには、AWS IoT Core レジストリのモノ、アクティブな X.509 デバイス証明書、証明書にアタッチされた AWS IoT ポリシーが必要です。この組み合わせで AWS IoT Core と Greengrass に接続し、コンポーネントと設定のデプロイを受け取ります。原典はデバイスをコアとクライアントに分類しています。このページで扱うのはコア側の認証と権限です。[本文 pp. 2145–2146](../../../../greengrass-v2-developer-guide.pdf#page=2169)

```mermaid
flowchart TD
    A9E["A9E の Greengrass コア"]
    Thing["AWS IoT のモノ"]
    Cert["X.509 デバイス証明書"]
    Policy["AWS IoT ポリシー"]
    Authn["TLS のデバイス認証"]
    Authz["接続・発行などの操作認可"]

    A9E -->|"対応するレジストリ項目"| Thing
    A9E -->|"証明書と秘密鍵を使用"| Cert
    Cert -->|"モノへの関連付け"| Thing
    Policy -->|"証明書へのアタッチ"| Cert
    Cert -->|"ACTIVE などの要件を確認"| Authn
    Authn -->|"認証済みの操作要求"| Authz
    Policy -->|"アクション・対象・条件"| Authz
```

出典：関係図は本ページで作成。関係の根拠は原典「デバイス認証と認可」本文 pp. 2145–2146、「AWS IoT ポリシー」pp. 2148–2149、「コアデバイスの AWS IoT ポリシーを更新する」pp. 2153–2155。[本文 p. 2145](../../../../greengrass-v2-developer-guide.pdf#page=2169) ｜ [本文 p. 2148](../../../../greengrass-v2-developer-guide.pdf#page=2172) ｜ [本文 p. 2153](../../../../greengrass-v2-developer-guide.pdf#page=2177)

| 確認する関係・状態 | 判断できること |
| --- | --- |
| コアが使う証明書と対応する秘密鍵、AWS IoT 側の証明書登録・`ACTIVE`、有効期限 | TLS のデバイス認証の前提。サーバー側も、コアが信頼するルート CA で検証する。 |
| 証明書 → モノ | 接続で使う証明書を目的のレジストリ項目に対応付ける。この対応を確認してから、そのコア向けのモノ名や ARN でポリシーの対象を照合する。 |
| AWS IoT ポリシー → 同じ証明書 | 証明書で認証したコアに操作を認可する。MQTT 接続そのものは `iot:Connect`、発行・受信・購読と Greengrass の各データプレーン操作にはそれぞれのアクションとリソースが必要。 |

証明書の登録、有効化、期限内という要件と、モノ・ポリシーの関連付けの意味は AWS IoT Core ガイドも参照できます。[X.509 クライアント証明書](https://docs.aws.amazon.com/iot/latest/developerguide/x509-client-certs.html) ｜ [証明書へのモノまたはポリシーの関連付け](https://docs.aws.amazon.com/iot/latest/developerguide/attach-to-cert.html)

## X.509 証明書

X.509 は公開鍵と証明書に記載された ID を対応付ける公開鍵基盤の規格です。信頼される認証機関（CA）が、管理する一つ以上の CA 証明書を使ってデバイス証明書を発行します。原典は発行用 CA 証明書へのアクセス権限が CA に限られると説明しています。これとは別に、検証側は公開されたルート CA 証明書を取得します。[本文 pp. 2145–2147](../../../../greengrass-v2-developer-guide.pdf#page=2169)

登録済みデバイス証明書と暗号鍵を使った TLS 相互認証は、コアの AWS IoT クライアントがインターネット経由で AWS IoT Core／Greengrass に接続するときと、ローカル MQTT ブローカーがクライアントデバイスとの接続を受けるときに関係します。原典ではコアの証明書の保存先は Greengrass ルートフォルダです。クラウド接続の検証用には Amazon Root CA 1 などの Amazon Trust Services（ATS）のルート CA が推奨されています。詳細の参照先は AWS IoT Core 開発者ガイドの「サーバー認証用の CA 証明書」です。[本文 pp. 2146–2147「X.509 証明書」「認証機関 (CA) 証明書」](../../../../greengrass-v2-developer-guide.pdf#page=2170) ｜ [サーバー認証用の CA 証明書](https://docs.aws.amazon.com/iot/latest/developerguide/server-authentication.html#server-authentication-certs)

クライアントデバイスのサポートを有効にしたコアでは、ローカル MQTT サーバー証明書を生成し、コアの CA 証明書で署名します。コアは CA 証明書を Greengrass クラウドに保存し、検出したクライアントはそれを取得してローカル MQTT サーバーを検証します。コア CA の有効期間は 5 年です。MQTT サーバー証明書は既定 7 日、設定範囲 2～10 日で、有効期限の 24 時間前に新しい証明書を生成し、ブローカーを再起動します。接続中のクライアントは全て切断され、短時間後に再接続できます。更新周期はサーバー証明書と秘密鍵を盗まれた場合のコアのなりすましを抑えるための設定です。これらの日数はローカル MQTT 側の証明書に適用されます。[本文 p. 2147「ローカル MQTT ブローカー上での証明書ローテーション」](../../../../greengrass-v2-developer-guide.pdf#page=2171) ｜ [原典の「ローカル IoT デバイスとやり取りする」](../../../../greengrass-v2-developer-guide.pdf#page=1946)

## AWS IoT ポリシー

AWS IoT Core のデータプレーンは MQTT 接続、トピックの購読・発行、デバイスシャドウ取得などを扱います。Greengrass のデータプレーンは依存関係の解決やパブリックアーティファクトのダウンロードなどを扱います。AWS IoT ポリシーの JSON は IAM ポリシーに似た形式で、一つ以上のステートメントがあり、`Effect`（`Allow` または `Deny`）、`Action`（対象操作）、`Resource`（対象リソース）を指定します。リソースのパターンに使えるポリシー側のワイルドカードは `*` で、MQTT の `+` と `#` はポリシーでリテラルとして扱われます。[本文 pp. 2148–2149](../../../../greengrass-v2-developer-guide.pdf#page=2172) ｜ [IAM のリソース ARN とワイルドカード](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_resource.html#reference_policies_elements_resource_wildcards) ｜ [AWS IoT ポリシー](https://docs.aws.amazon.com/iot/latest/developerguide/iot-policies.html) ｜ [AWS IoT ポリシーアクション](https://docs.aws.amazon.com/iot/latest/developerguide/iot-policy-actions.html)

> [!IMPORTANT]
> 原典はコアデバイスまたは Greengrass データプレーン操作の AWS IoT ポリシーでモノのポリシー変数 `iot:Connection.Thing.*` を使えないとしています。共通の名前で絞り込む場合の原典例は `MyGreengrassDevice*`（`MyGreengrassDevice1`、`MyGreengrassDevice2` など）です。下の JSON の `Condition` の有無と、この変数の制約は別々に確認します。

> [!NOTE]
> AWS IoT Core ではモノのグループにポリシーをアタッチできます。Greengrass データプレーンの許可は、対象のモノに関連する証明書にアタッチしたポリシーに追加します。

### コアデバイスのアクション

原典「AWS IoT Greengrass V2 ポリシーアクション」のコア側 9 アクションです。リソース型がある場合は ARN で対象を表せます。空欄の代わりに「指定なし」とした版の条件は、原典の当該アクション説明に Nucleus の数値版が記載されていないことを示します。[本文 pp. 2149–2152](../../../../greengrass-v2-developer-guide.pdf#page=2173)

| アクション | リソース型・原典 ARN | 評価される操作・条件 | 本文 |
| --- | --- | --- | --- |
| `greengrass:GetComponentVersionArtifact` | `componentVersion`、`arn:aws:greengrass:region:account-id:components:component-name:versions:component-version` | パブリックまたはアーティファクトを含む Lambda コンポーネントのデプロイで、ダウンロード用の署名付き URL を取得。既にコアにあるアーティファクトは再ダウンロードしない。版の指定なし。 | 2149 |
| `greengrass:ResolveComponentCandidates` | 型なし、`*` | コンポーネントを指定するデプロイの受信時に、コンポーネント・版・プラットフォームの要件を解決。競合または候補なしではエラーになり、デバイスでデプロイが失敗する。版の指定なし。 | 2149 |
| `greengrass:GetDeploymentConfiguration` | 型なし、`*` | Nucleus v2.3.0 以降。モノ宛て 7 KB 超、モノグループ宛て 31 KB 超のデプロイ文書の署名付き URL を取得。文書にはコンポーネント設定、デプロイポリシー、デプロイメタデータが含まれる。 | 2150 |
| `greengrass:ListThingGroupsForCoreDevice` | コアの `thing`、`arn:aws:iot:region:account-id:thing/core-device-thing-name` | Nucleus v2.5.0 以降。デプロイ受信時にグループ階層を取得。前回以降にデプロイ対象のグループから外れた場合、そのデプロイで導入したコンポーネントを削除する。 | 2150 |
| `greengrass:VerifyClientDeviceIdentity` | 型なし、`*` | クライアントデバイス認証コンポーネントを実行するコアが MQTT 接続を受信したとき、提示された AWS IoT デバイス証明書を Greengrass クラウドに送って ID を検証する。 | 2150–2151 |
| `greengrass:VerifyClientDeviceIoTCertificateAssociation` | クライアントの `thing`、`arn:aws:iot:region:account-id:thing/client-device-thing-name` | 同コンポーネントが MQTT 接続を承認する際、クライアントと証明書の関連付けを検証。アカウントに紐づく Greengrass サービスロールにも `iot:DescribeCertificate` が必要。 | 2151 |
| `greengrass:PutCertificateAuthorities` | 型なし、`*` | 同コンポーネントを導入・実行してローカル CA を作成し、クライアントが検出時に取得してコアの検証に使う CA 証明書をアップロードする。 | 2151–2152 |
| `greengrass:GetConnectivityInfo` | コアの `thing`、`arn:aws:iot:region:account-id:thing/core-device-thing-name` | 同コンポーネントの導入・実行時に接続情報を取得し、CA 証明書の生成とアップロードに利用。コントロールプレーンからの表示については原典が Greengrass V1 API リファレンスを案内している。 | 2152 |
| `greengrass:UpdateConnectivityInfo` | コアの `thing`、`arn:aws:iot:region:account-id:thing/core-device-thing-name` | IP 検出コンポーネントの実行時に、ローカル接続に必要な情報を検出し、クライアントが取得できるようクラウドへ送る。手動更新については原典が Greengrass V1 API リファレンスを案内している。 | 2152 |

原典の関連項目は、デプロイ文書と Nucleus の機能、ローカル MQTT に関わるコンポーネントとサービスロールの詳細を示しています。[コンポーネントのデプロイ](../../../../greengrass-v2-developer-guide.pdf#page=1562) ｜ [Nucleus](../../../../greengrass-v2-developer-guide.pdf#page=664) ｜ [クライアントデバイス認証コンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=721) ｜ [IP 検出コンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=888) ｜ [Greengrass サービスロール](../../../../greengrass-v2-developer-guide.pdf#page=2209) ｜ [V1 GetConnectivityInfo](https://docs.aws.amazon.com/greengrass/v1/apireference/getconnectivityinfo-get.html) ｜ [V1 UpdateConnectivityInfo](https://docs.aws.amazon.com/greengrass/v1/apireference/updateconnectivityinfo-put.html)

## コアデバイスの AWS IoT ポリシーを更新する

原典は AWS IoT Greengrass／AWS IoT コンソールまたは AWS IoT API を確認・更新手段として挙げ、CLI の例も示しています。インストーラでリソースを準備したコアでは `greengrass:*` の許可が付くため、利用するアクションに絞るときにこの手順を参照します。原典の手順とコマンドを読むための節です。[本文 pp. 2153–2158](../../../../greengrass-v2-developer-guide.pdf#page=2177)

### コンソールでの確認と更新

1. AWS IoT Greengrass コンソールのナビゲーションで **Core devices** を開く。
2. 一覧から対象のコアデバイスを選ぶ。
3. コアデバイス詳細の **Thing** を選び、AWS IoT コンソールのモノ詳細を開く。
4. モノ詳細で **Certificates** を選ぶ。
5. 一覧から対象のアクティブな証明書を選ぶ。
6. 証明書詳細で **Policies** を選ぶ。
7. 対象ポリシーを選ぶ。必要な許可は、そのアクティブな証明書に付くいずれのポリシーにも追加できる。

   > インストーラでリソースを準備した場合は 2 本の AWS IoT ポリシーがあり、クイックインストーラ既定の `GreengrassV2IoTThingPolicy` があれば原典はそちらを推奨しています。共有ポリシーへの許可追加は、それを使う他のコアにも及びます。

8. ポリシー概要で **Edit active version** を選ぶ。
9. 許可の追加・削除・編集を行う。
10. 新版を有効にする場合は **Policy version status** の **Set the edited version as the active version for this policy** を選ぶ。
11. **Save as new version** を選ぶ。

### AWS CLI での確認と更新

1. `aws iot list-thing-principals --thing-name MyGreengrassCore` で対象モノのプリンシパルを列挙する。原典の応答例では `principals` に `arn:aws:iot:us-west-2:123456789012:cert/certificateId` が入る。プリンシパルには証明書のほか別の識別子もあり得る。
2. `aws iot describe-certificate --certificate-id certificateId --query 'certificateDescription.status'` で状態を確認する。各証明書の ARN 末尾にある 16 進の ID で `certificateId` を置き換える。アクティブな場合、出力は `"ACTIVE"`。
3. `aws iot list-principal-policies --principal arn:aws:iot:us-west-2:123456789012:cert/certificateId` で、その証明書 ARN にアタッチされたポリシーを列挙する。原典レスポンスの `policies` には次の 2 件がある。

   | `policyName` | `policyArn` |
   | --- | --- |
   | `GreengrassTESCertificatePolicyMyGreengrassCoreTokenExchangeRoleAlias` | `arn:aws:iot:us-west-2:123456789012:policy/GreengrassTESCertificatePolicyMyGreengrassCoreTokenExchangeRoleAlias` |
   | `GreengrassV2IoTThingPolicy` | `arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy` |

4. 表示・更新するポリシーを選ぶ。インストーラの 2 本構成、クイックインストーラ既定名と他のコアへの影響はコンソール手順 7 の注記と同じ。
5. `aws iot get-policy --policy-name GreengrassV2IoTThingPolicy` で対象ポリシーの文書を取得する。レスポンスの `policyDocument` はシリアライズされた JSON 文字列。

   ```json
   {
     "policyName": "GreengrassV2IoTThingPolicy",
     "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy",
     "policyDocument": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"iot:Connect\",\"iot:Publish\",\"iot:Subscribe\",\"iot:Receive\",\"greengrass:*\"],\"Resource\":\"*\"}]}",
     "defaultVersionId": "1",
     "creationDate": "2021-02-05T16:03:14.098000-08:00",
     "lastModifiedDate": "2021-02-05T16:03:14.098000-08:00",
     "generationId": "f19144b798534f52c619d44f771a354f1b957dfa2b850625d9f1d0fde530e75f"
   }
   ```

6. ポリシー文書の文字列を JSON オブジェクトに変換して `iot-policy.json` に保存する。原典はコンバータまたは変換ツールを挙げ、ローカルの `jq` がある場合の例を示している。例の `>>` は追記。

   ```bash
   aws iot get-policy --policy-name GreengrassV2IoTThingPolicy --query 'policyDocument' | jq fromjson >> iot-policy.json
   ```

7. 必要な許可を追加・削除・編集する。原典の Linux／GNU nano の例は `nano iot-policy.json`。編集結果の参照先は次節の最小ポリシー。
8. 新版として保存し、既定版に設定する。

   ```bash
   aws iot create-policy-version --policy-name GreengrassV2IoTThingPolicy --policy-document file://iot-policy.json --set-as-default
   ```

   ```json
   {
     "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy",
     "policyDocument": "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"iot:Connect\",\"iot:Publish\",\"iot:Subscribe\",\"iot:Receive\",\"greengrass:*\"],\"Resource\":\"*\"}]}",
     "policyVersionId": "2",
     "isDefaultVersion": true
   }
   ```

   手順 5 と 8 の応答例は広い権限を示し、基本動作用のポリシー例は次節にある。両方の `policyDocument` は PDF の折り返しとエスケープに由来する表示を整え、`Version` の日付に見える末尾の空白を除いた。

AWS CLI リファレンスでは、原典の手順 3 の `list-principal-policies` は非推奨です。同じ証明書に付くポリシーを列挙する現行の操作として `list-attached-policies` が案内されています。[AWS CLI リファレンス](https://docs.aws.amazon.com/cli/latest/reference/iot/list-principal-policies.html)

## コアデバイスの最小 AWS IoT ポリシー

次は原典の基本動作用例です。すべてのステートメントの `Effect` は `Allow` です。値は原典のサンプルで、各 ARN をそのまま示しています。末尾 2 ステートメントは本文 p. 2161 の新しい節見出しより前に続きます。[本文 pp. 2158–2160](../../../../greengrass-v2-developer-guide.pdf#page=2182) ｜ [本文 p. 2161 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=2185)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["iot:Connect"],
      "Resource": "arn:aws:iot:us-east-1:123456789012:client/core-device-thing-name*"
    },
    {
      "Effect": "Allow",
      "Action": ["iot:Receive", "iot:Publish"],
      "Resource": [
        "arn:aws:iot:us-east-1:123456789012:topic/$aws/things/core-device-thing-name/greengrass/health/json",
        "arn:aws:iot:us-east-1:123456789012:topic/$aws/things/core-device-thing-name/greengrassv2/health/json",
        "arn:aws:iot:us-east-1:123456789012:topic/$aws/things/core-device-thing-name/jobs/*",
        "arn:aws:iot:us-east-1:123456789012:topic/$aws/things/core-device-thing-name/shadow/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": ["iot:Subscribe"],
      "Resource": [
        "arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/things/core-device-thing-name/jobs/*",
        "arn:aws:iot:us-east-1:123456789012:topicfilter/$aws/things/core-device-thing-name/shadow/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": "iot:AssumeRoleWithCertificate",
      "Resource": "arn:aws:iot:us-east-1:123456789012:rolealias/token-exchange-role-alias-name"
    },
    {
      "Effect": "Allow",
      "Action": [
        "greengrass:GetComponentVersionArtifact",
        "greengrass:ResolveComponentCandidates",
        "greengrass:GetDeploymentConfiguration",
        "greengrass:ListThingGroupsForCoreDevice"
      ],
      "Resource": "*"
    }
  ]
}
```

### 例のアクション・リソース・条件キー

下表の「条件キーなし」は JSON のステートメントに `Condition` が無いことを示します。機能を使う場合や Nucleus の版による適用条件は、`Condition` のキーとは別に記載します。

| アクション | 例の `Resource` | `Condition` のキー | 原典で対応する Nucleus／機能・制約 |
| --- | --- | --- | --- |
| `iot:Connect` | `client/core-device-thing-name*` | なし | 同じ証明書で追加 MQTT 接続を開く場合にも使用する。原典の 150 件の同時購読例では、1～50 は `MyCoreDevice`、51～100 は `MyCoreDevice#2`、101～150 は `MyCoreDevice#3`。50 件ごとに接尾辞の番号が増える。末尾の `*` は接尾辞付き接続も許可する。 |
| `iot:Receive`、`iot:Publish` | `topic/` の `greengrass/health/json`、`greengrassv2/health/json`、`jobs/*`、`shadow/*` | なし | MQTT の送受信、ジョブ、シャドウおよびヘルス通知。原典本文でテレメトリを無効にしたときに外せると明示するのは `$aws/things/core-device-thing-name/greengrass/health/json` への発行許可。アプリケーションやクライアントとのメッセージ交換に使うトピックは用途に合わせる。 |
| `iot:Subscribe` | `topicfilter/` の `jobs/*` と `shadow/*` | なし | MQTT 購読のフィルター。受信の `topic/` ARN と区別する。追加の購読は必要なトピックフィルターを指定する。 |
| `iot:AssumeRoleWithCertificate` | 指定の `rolealias/` ARN | なし | トークン交換ロールの一時 AWS 認証情報を得る。インストール時の二つ目の IoT ポリシーにこの権限のみがある場合、同じ許可を主ポリシーに含めれば二つ目をデタッチ・削除できる。AWS サービス上の操作は引き受けた IAM ロールの権限で評価される。 |
| `greengrass:GetComponentVersionArtifact` | `*` | なし | パブリック／Lambda アーティファクト。アクション定義上は個別の `componentVersion` ARN を指定できる。 |
| `greengrass:ResolveComponentCandidates` | `*` | なし | コンポーネントを指定したデプロイの解決。リソース型なし。 |
| `greengrass:GetDeploymentConfiguration` | `*` | なし | **Nucleus v2.3.0 以降**の大規模デプロイ文書。リソース型なし。 |
| `greengrass:ListThingGroupsForCoreDevice` | `*` | なし | **Nucleus v2.5.0 以降**のグループ離脱時のコンポーネント削除。アクション定義上はコアの `thing/` ARN を指定できる。 |
| 更新手順の応答例の `iot:Connect`、`iot:Publish`、`iot:Subscribe`、`iot:Receive`、`greengrass:*` | `*` | なし | 本文 pp. 2156–2158 の広い許可の例。コアの基本動作用例のように操作・リソースを絞った許可を検討する際の比較対象。 |

> [!IMPORTANT]
> Nucleus v2.3.0 と v2.5.0 の項目は、該当する機能の追加許可を原典が明示する境界です。指定節には Nucleus Lite 各版の最小権限表や、この例の条件キーを追加した場合の動作は示されていません。採用するランタイム、版、機能に照らして判断します。[ランタイムの選定](../fundamentals/runtime-selection.md)

購読・発行のトピックの絞り込み、テレメトリの切り替え、トークン交換ロールの設定には、原典が案内する関連項目を参照できます。[パブリッシュ／サブスクライブポリシーの例](https://docs.aws.amazon.com/iot/latest/developerguide/pub-sub-policy.html) ｜ [システムヘルステレメトリ](../../../../greengrass-v2-developer-guide.pdf#page=1625) ｜ [コアデバイスに AWS サービスとのやり取りを許可する](../../../../greengrass-v2-developer-guide.pdf#page=2200)

## A9E向け設計補足

### A9E 1 台を登録する架空例

センサー値の送信とコンポーネントのリモート配布に使う A9E 1 台を想定します。比較のため、Nucleus v2.5.0 以降でグループ配布を行い、ローカル MQTT クライアント連携は使わない構成とします。モノは `A9E-Example-01`、ポリシーは `A9E-ExampleCorePolicy`、送信トピックは `a9e/example-01/telemetry` とします。いずれも架空の名前です。

| 確認箇所 | 架空例で確認すること |
| --- | --- |
| **Core devices → A9E-Example-01 → Thing → Certificates**（本文 pp. 2153–2154 の手順 1～5） | `A9E-Example-01` のモノ詳細に、そのコアが使う証明書が載ることを照合する。CLI で参照する箇所は `list-thing-principals` の `principals`。 |
| **証明書一覧または証明書詳細の状態**（本文 p. 2155 の手順 2） | 上と同じ証明書の状態が `ACTIVE` であることを確認する。CLI の確認値は `describe-certificate` の `certificateDescription.status`。 |
| **同じ証明書 → Policies → A9E-ExampleCorePolicy**（本文 pp. 2154–2156、コンソール手順 6～7／CLI 手順 3～5） | その証明書に対象ポリシーが付き、有効な版の操作・対象 ARN が構成に合うことを確認する。CLI では `list-principal-policies` と `get-policy` の `policyDocument`、`defaultVersionId` を照合する。 |

ポリシーを選ぶときは、基本動作用例を起点に、コア名に対応する接続 ID、ジョブとシャドウ、ロールエイリアス、デプロイ操作を確認します。架空例のテレメトリ送信には `iot:Publish` とトピック `a9e/example-01/telemetry` に対応する `topic/` ARN が必要です。大規模文書の取得やグループからの削除に備える場合は、表に記載した Nucleus の版と機能条件を確認します。ローカル MQTT クライアントのサポートを追加する設計では、[コアデバイスのアクション](#コアデバイスのアクション)の認証・接続情報に関係する権限とサービスロールを見直します。判断根拠は原典「AWS IoT ポリシー」本文 pp. 2148–2152 と「最低限の AWS IoT ポリシー」pp. 2158–2161 です。

### 資料からは確定できない条件

- 対象 A9E の ABOS、実行環境、Nucleus／Lite とその版、クライアント連携やジョブ・シャドウ・テレメトリの採用有無、実際のグループ配布と文書サイズ。
- 実際のリージョン、モノ名・MQTT クライアント ID、証明書の発行・登録・ローテーション方式、秘密鍵と証明書の保存場所・権限・更新時の永続化、ロールエイリアスと ARN の範囲。
- 実機が対象証明書と対応する秘密鍵を使用しているか、TLS 接続や各操作が成功するか、共有ポリシー変更の影響範囲。この例の結果は資料上の期待値です。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)
