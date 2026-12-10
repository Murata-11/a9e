# ローカル IoT デバイス連携

原典は AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』日本語版の「ローカル IoT デバイスとやり取りする」です。印刷ページ番号に 24 を足すと、ファイルの先頭を 1 とする PDF 通し番号になります。章の導入と接続要件、サポート用コンポーネント、関連付け、オフライン認証は [印刷 pp. 1922–1946 前半（PDF 1946–1970）](../../../../greengrass-v2-developer-guide.pdf#page=1946) に収録されています。クラウド中継とコンポーネントとの通信は [印刷 pp. 1976 後半–1981（PDF 2000–2005）](../../../../greengrass-v2-developer-guide.pdf#page=2000) に収録されています。

p. 1946 の「コアデバイスのエンドポイントを管理」から p. 1976 冒頭までのエンドポイント管理、ブローカー選択・接続、通信テスト、Discovery RESTful API は参照範囲外です。p. 1976 はクラウド中継の見出しから収録しました。p. 1981 の送信手順 2 が最後で、[p. 1982（PDF 2006）](../../../../greengrass-v2-developer-guide.pdf#page=2006) からクライアントデバイスシャドウの別節が始まります。その節、IPv6 の設定、トラブルシューティングは参照範囲外です。

原典 © 2026 Amazon Web Services, Inc. and/or its affiliates. AWS 文書に由来する改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、原典由来のコマンド・設定コードは [MIT-0](https://spdx.org/licenses/MIT-0.html) です。改編内容は PDF のヘッダー・フッターと紙面折り返しの除去、日本語の語順・空白の整形、ページをまたぐ表・例の結合、見出し・注意枠・相互参照の Markdown 化です。コードの修正と識別子の取り扱いは [原典例の編集記録](#原典例の編集記録) に記載しています。[AWS Site Terms](https://aws.amazon.com/terms/) ｜ [対応する AWS 公開版](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/interact-with-local-iot-devices.html)

[A9E向け設計補足](#a9e向け設計補足) ｜ [原典索引](../guide-index.md) ｜ [分類別目次](../README.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

## ローカル IoT デバイスとやり取りする

印刷 [p. 1922（PDF 1946）](../../../../greengrass-v2-developer-guide.pdf#page=1946)

「クライアントデバイス」とは、MQTT 経由で Greengrass コアデバイスと接続および通信を行うローカル IoT デバイスです。クライアントデバイスをコアデバイスに接続すると、次の操作を実行できます。

- Greengrass コンポーネントの MQTT メッセージとやり取りする。

- クライアントデバイスと AWS IoT Core の間でメッセージやデータをリレーする。

- Greengrass コンポーネント内のクライアントデバイスシャドウとやり取りします。

- クライアントデバイスシャドウを AWS IoT Core と同期させる。

- ローカルメッセージングには IPv6 を使用します。

コアデバイスに接続する際、クライアントデバイスは「クラウド検出」を使用できます。クライアントデバイスは AWS IoT Greengrass クラウドサービスに接続して、接続可能なコアデバイスに関する情報を取得します。その後、コアデバイスに接続してメッセージを処理し、AWS IoT Core クラウドサービスにデータを同期させます。

コアデバイスを AWS IoT モノに接続して通信するための設定方法を説明するチュートリアルに沿って設定を行えます。このチュートリアルでは、クライアントデバイスを操作するカスタム Greengrass コンポーネントの開発方法についても説明します。詳細については、「チュートリアル:MQTT 経由でローカル IoT デバイスとやり取りする」を参照してください。

**トピック**

- [AWS から提供されるクライアントデバイスコンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=1947)

- [クライアントデバイスをコアデバイスに接続する](../../../../greengrass-v2-developer-guide.pdf#page=1949)

- [クライアントデバイスと AWS IoT Core の間で MQTT メッセージを中継する](../../../../greengrass-v2-developer-guide.pdf#page=2000)

- [コンポーネント内のクライアントデバイスとやり取りする](../../../../greengrass-v2-developer-guide.pdf#page=2003)

- [クライアントデバイスシャドウとやり取りして同期する](../../../../greengrass-v2-developer-guide.pdf#page=2006)

- [ローカルメッセージングに IPv6 を使用する](../../../../greengrass-v2-developer-guide.pdf#page=2010)

- [クライアントデバイスのトラブルシューティング](../../../../greengrass-v2-developer-guide.pdf#page=2015)

## AWS から提供されるクライアントデバイスコンポーネント

印刷 [pp. 1923–1925（PDF 1947–1949）](../../../../greengrass-v2-developer-guide.pdf#page=1947)

AWS IoT Greengrass は、コアデバイスにデプロイ可能な次のパブリックコンポーネントを提供します。これらのコンポーネントを使用すると、クライアントデバイスはコアデバイスに接続して通信できるようになります。

> **注記（p. 1923）**
>
> AWS が提供する複数のコンポーネントは、Greengrass nucleus の特定マイナーバージョンに依存します。この従属関係により、Greengrass nucleus を新しいマイナーバージョンに更新するとき、これらのコンポーネントを更新する必要があります。各コンポーネントが依存する nucleus の特定バージョンの情報については、対応するコンポーネントのトピックを参照してください。nucleus の更新の詳細については、「AWS IoT Greengrass Core ソフトウェア (OTA) を更新する」を参照してください。

コンポーネントにジェネリックと Lambda の両方のコンポーネントタイプがある場合、コンポーネントの現在のバージョンはジェネリックタイプであり、コンポーネントの以前のバージョンは Lambda タイプです。

| コンポーネント | 説明 | コンポーネントタイプ | サポートされる OS | オープンソース |
| --- | --- | --- | --- | --- |
| クライアントデバイス認証 | クライアントデバイスと呼ばれるローカル IoT デバイスがコアデバイスに接続できるようにします。 | プラグイン | Linux、Windows | あり |
| IP ディテクター | MQTT ブローカーの接続情報を AWS IoT Greengrass に報告し、クライアントデバイスが接続方法を検出できるようにします。 | プラグイン | Linux、Windows | あり |
| MQTT ブリッジ | クライアントデバイス、ローカル AWS IoT Greengrass パブリッシュ/サブスクライブ、AWS IoT Core の間で MQTT メッセージをリレーします。 | プラグイン | Linux、Windows | あり |
| MQTT 3.1.1 ブローカー (モケット) | クライアントデバイスとコアデバイスの間のメッセージを処理する、MQTT 3.1.1 ブローカーを実行します。 | プラグイン | Linux、Windows | あり |
| MQTT 5 ブローカー (EMQX) | クライアントデバイスとコアデバイスの間のメッセージを処理する、MQTT 5 ブローカーを実行します。 | ジェネリック | Linux、Windows | なし |
| シャドウマネージャー | コアデバイス上のシャドウとの対話を有効にします。AWS IoT デバイスシャドウサービスで、シャドウドキュメントのストレージとローカルシャドウ状態の同期も管理します。 | プラグイン | Linux、Windows | あり |

## クライアントデバイスをコアデバイスに接続する

印刷 [pp. 1925 後半–1946 前半（PDF 1949–1970）](../../../../greengrass-v2-developer-guide.pdf#page=1949)

クラウドディスカバリを設定して、クライアントデバイスをコアデバイスに接続することができます。クラウド検出を設定すると、クライアントデバイスは AWS IoT Greengrass クラウドサービスに接続して、接続できるコアデバイスに関する情報を取得できます。その後、クライアントデバイスは、正常に接続されるまで、各コアデバイスへの接続を試みることができます。

クラウドディスカバリを使用するには、以下の操作を行う必要があります。

- クライアントデバイスを、接続できるコアデバイスに関連付けます。

- クライアントデバイスが各コアデバイスに接続できる MQTT ブローカエンドポイントを指定します。

- クライアントデバイスへのサポートを可能にするコンポーネントをコアデバイスにデプロイします。

   オプションのコンポーネントをデプロイして、次の操作を行うこともできます。

   - クライアントデバイス、Greengrass コンポーネント、AWS IoT Core クラウドサービス間でメッセージを中継します。

   - コアデバイスの MQTT ブローカーエンドポイントを自動で管理します。

   - ローカルクライアントデバイスシャドウを管理し、シャドウを AWS IoT Core クラウドサービスと同期します。

また、コアデバイスの AWS IoT ポリシーを確認して更新し、クライアントデバイスの接続に必要なアクセス許可があることを確認する必要があります。詳細については、「要件」を参照してください。

クラウドディスカバリを設定したら、クライアントデバイスとコアデバイス間の通信をテストすることができます。詳細については、「クライアントデバイス通信をテストする」を参照してください。

**トピック**

- [要件](../../../../greengrass-v2-developer-guide.pdf#page=1951)

- [クライアントデバイスサポート用の Greengrass コンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=1964)

- [クラウドディスカバリを設定する (コンソール)](../../../../greengrass-v2-developer-guide.pdf#page=1966)

- [クラウドディスカバリを設定する (AWS CLI)](../../../../greengrass-v2-developer-guide.pdf#page=1966)

- [クライアントデバイスを関連付ける](../../../../greengrass-v2-developer-guide.pdf#page=1967)

- [オフライン時のクライアントの認証](../../../../greengrass-v2-developer-guide.pdf#page=1969)

- [コアデバイスのエンドポイントを管理](../../../../greengrass-v2-developer-guide.pdf#page=1970)

- [MQTT ブローカーを選択する](../../../../greengrass-v2-developer-guide.pdf#page=1978)

- [MQTT ブローカーを使用してクライアントデバイスを AWS IoT Greengrass Core デバイスに接続する](../../../../greengrass-v2-developer-guide.pdf#page=1979)

- [クライアントデバイス通信をテストする](../../../../greengrass-v2-developer-guide.pdf#page=1981)

- [Greengrass Discovery RESTful API](../../../../greengrass-v2-developer-guide.pdf#page=1993)

### 要件

印刷 [pp. 1927–1939（PDF 1951–1963）](../../../../greengrass-v2-developer-guide.pdf#page=1951)

クライアントデバイスをコアデバイスに接続するには、以下を使用する必要があります。

- コアデバイスで、Greengrass nucleus v2.2.0 以降が実行されている必要があります。

- コアデバイスが動作する AWS リージョンで、AWS アカウントの AWS IoT Greengrass に関連付けられた Greengrass サービスロール。詳細については、「Greengrass サービスロールを設定する」を参照してください。

- コアデバイスの AWS IoT ポリシーでは、次のアクセス許可を許可する必要があります。

   - greengrass:PutCertificateAuthorities

   - greengrass:VerifyClientDeviceIdentity

   - greengrass:VerifyClientDeviceIoTCertificateAssociation

   - greengrass:GetConnectivityInfo

   - greengrass:UpdateConnectivityInfo – (オプション) このアクセス許可は、コアデバイスのネットワーク接続情報を AWS IoT Greengrass クラウドサービスに報告する IP ディテクターコンポーネントを使用するために必要です。

   - iot:GetThingShadow、iot:UpdateThingShadow、iot:DeleteThingShadow – (オプション) これらのアクセス許可は、シャドウマネージャーコンポーネントを使用してクライアントデバイスシャドウを AWS IoT Core と同期するために必要です。この機能を使用するには、Greengrass nucleus v2.6.0 以降、シャドウマネージャー v2.2.0 以降、および MQTT ブリッジ v2.2.0 以降が必要です。

   詳細については、「AWS IoT モノのポリシーを設定する」を参照してください。

> **注記（p. 1927）**
>
> AWS IoT Greengrass Core ソフトウェアのインストール時にデフォルト AWS IoT ポリシーを使用した場合、コアデバイスにはすべての AWS IoT Greengrass アクション（`greengrass:*`）へのアクセスを許可する AWS IoT ポリシーがあります。

- クライアントデバイスとして接続できる AWS IoT モノ。詳細については、「AWS IoT Core デベロッパーガイド」の「AWS IoT リソースを作成する」を参照してください。

- クライアントデバイスは、クライアント ID を使用して接続する必要があります。クライアント ID はモノの名前です。他のクライアント ID は受け付けられません。

- 各クライアントデバイスの AWS IoT ポリシーは、 `greengrass:Discover` を許可する必要があります。詳細については、「クライアントデバイスの最小 AWS IoT ポリシー」を参照してください。

**トピック**

- [Greengrass サービスロールを設定する](../../../../greengrass-v2-developer-guide.pdf#page=1952)

- [AWS IoT モノのポリシーを設定する](../../../../greengrass-v2-developer-guide.pdf#page=1956)

#### Greengrass サービスロールを設定する

印刷 [pp. 1928–1932 前半（PDF 1952–1956）](../../../../greengrass-v2-developer-guide.pdf#page=1952)

Greengrass サービスロールは、AWS IoT Greengrass がユーザーに代わって AWS サービスのリソースにアクセスすることを許可する AWS Identity and Access Management (IAM) のサービスロールです。このロールにより、AWS IoT Greengrass はクライアントデバイスの ID を検証し、コアデバイス接続情報を管理できます。

このリージョンで Greengrass サービスロールを設定したことがない場合は、このリージョンで、AWS アカウントの AWS IoT Greengrass に Greengrass サービスロールを関連付ける必要があります。

AWS IoT Greengrass コンソールでコアデバイス検出の設定ページを使用すると、AWS IoT Greengrass が Greengrass サービスロールを自動的に設定します。それ以外の場合は、AWS IoT コンソールまたは AWS IoT Greengrass API を使用して手動で設定できます。

このセクションでは、Greengrass サービスロールが設定されているかどうかを確認します。設定されていない場合は、このリージョンで、AWS アカウントの AWS IoT Greengrass に関連付ける新しい Greengrass サービスロールを作成します。

##### Greengrass サービスロールを設定する (コンソール)

1. Greengrass サービスロールがこのリージョンで AWS アカウントの AWS IoT Greengrass に関連付けられているかどうかを確認します。以下の操作を実行します。

   - **a.** AWS IoT コンソールに移動します。

   - **b.** ナビゲーションペインで [設定] を選択します。

   - **c.** [Greengrass service role] (Greengrass サービスロール) セクションで、[Current service role] (現在のサービスロール) をクリックし、Greengrass サービスロールが関連付けられているかどうかを確認します。

      Greengrass サービスロールが関連付けられている場合、IP ディテクターコンポーネントを使用する要件を満たしています。「AWS IoT モノのポリシーを設定する」へ進んでください。

2. Greengrass サービスロールがこのリージョンで AWS アカウントの AWS IoT Greengrass に関連付けられていない場合は、Greengrass サービスロールを作成して関連付けます。以下の操作を実行します。

   - **a.** [IAM console] (IAM コンソール) に入ります。

   - **b.** [Roles (ロール)] を選択します。

   - **c.** [Create role] (ロールの作成) を選択します。

   - **d.** [Create role] (ロールの作成) ページで、次の手順を実行します。

      - **i.** [Trusted entity type] (信頼できるエンティティタイプ) で、[AWS のサービス] を選択します。

      - **ii.** [ユースケース] の下にある [その他の AWS のサービス のユースケース] で、[Greengrass] を選択し、さらに [Greengrass] を選択します。このオプションは、このロールを引き受けることができる信頼されたエンティティとして AWS IoT Greengrass を追加することを指定します。

      - **iii.** [次へ] を選択します。

      - **iv.** [Permissions policies] (アクセス許可ポリシー)で、AWSGreengrassResourceAccessRolePolicy を選択し、ロールにアタッチします。

      - **v.** [次へ] を選択します。

      - **vi.** [Role name] (ロール名) に、このロールの名前 (Greengrass_ServiceRole など) を入力します。

      - **vii.** [ロールの作成] を選択してください。

   - **e.** AWS IoT コンソールに移動します。

   - **f.** ナビゲーションペインで [設定] を選択します。

   - **g.** [Greengrass service role] (Greengrass サービスロール) セクションで、[Attach role] (ロールを添付する) を選択します。

   - **h.** [Update Greengrass service role] (Greengrass サービスロールを更新する) モーダルで作成した IAM ロールを選択し、[Attach role] (ロールを割り当てる) を選択します。

##### Greengrass サービスロールを設定する (AWS CLI)

1. Greengrass サービスロールがこのリージョンで AWS アカウントの AWS IoT Greengrass に関連付けられているかどうかを確認します。

   ```bash
   aws greengrassv2 get-service-role-for-account
   ```

   Greengrass サービスロールが関連付けられている場合、この動作により、ロールに関する情報が含まれたレスポンスが返されます。

   Greengrass サービスロールが関連付けられている場合、IP ディテクターコンポーネントを使用する要件を満たしています。「AWS IoT モノのポリシーを設定する」へ進んでください。

2. Greengrass サービスロールがこのリージョンで AWS アカウントの AWS IoT Greengrass に関連付けられていない場合は、Greengrass サービスロールを作成して関連付けます。以下の操作を実行します。

   - **a.** AWS IoT Greengrass がロールを引き受けることを許可する信頼ポリシーを持つロールを作成します。この例では、Greengrass_ServiceRole という名前のロールを作成しますが、別の名前を使用できます。また、信頼ポリシーには、aws:SourceArn およびaws:SourceAccount グローバル条件コンテキストキーも含めて、混乱した代理によるセキュリティ問題を防止することをお勧めします。条件コンテキストキーを使用すると、指定したアカウントと Greengrass ワークスペースからのリクエストのみを許可するようにアクセスを制限できます。混乱した代理に関する問題の詳細については、「サービス間の混乱した代理の防止」を参照してください。

      **Linux or Unix**

      ```bash
      aws iam create-role --role-name Greengrass_ServiceRole --assume-role-policy-document '{ "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Principal": {
              "Service": "greengrass.amazonaws.com"
            },
            "Action": "sts:AssumeRole",
            "Condition": {
              "ArnLike": {
                "aws:SourceArn": "arn:aws:greengrass:region:account-id:*"
              },
              "StringEquals": {
                "aws:SourceAccount": "account-id"
              }
            }
          }
        ]
      }'
      ```

      **Windows Command Prompt (CMD)**

      ```batch
      aws iam create-role --role-name Greengrass_ServiceRole --assume-role-policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Service\":\"greengrass.amazonaws.com\"},\"Action\":\"sts:AssumeRole\",\"Condition\":{\"ArnLike\":{\"aws:SourceArn\":\"arn:aws:greengrass:region:account-id:*\"},\"StringEquals\":{\"aws:SourceAccount\":\"account-id\"}}}]}"
      ```

      **PowerShell**

      ```powershell
      aws iam create-role --role-name Greengrass_ServiceRole --assume-role-policy-document '{ "Version": "2012-10-17",
        "Statement": [
          {
            "Effect": "Allow",
            "Principal": {
              "Service": "greengrass.amazonaws.com"
            },
            "Action": "sts:AssumeRole",
            "Condition": {
              "ArnLike": {
                "aws:SourceArn": "arn:aws:greengrass:region:account-id:*"
              },
              "StringEquals": {
                "aws:SourceAccount": "account-id"
              }
            }
          }
        ]
      }'
      ```

   - **b.** 出力のロールメタデータからロールの ARN をコピーします。ARN を使用して、ロールをアカウントに関連付けます。

   - **c.** AWSGreengrassResourceAccessRolePolicy ポリシーをロールにアタッチします。

      ```bash
      aws iam attach-role-policy --role-name Greengrass_ServiceRole --policy-arn arn:aws:iam::aws:policy/service-role/AWSGreengrassResourceAccessRolePolicy
      ```

   - **d.** AWS IoT Greengrass の Greengrass サービスロールを AWS アカウントに関連付けます。role-arn をサービスロールの ARN に置き換えます。

      ```bash
      aws greengrassv2 associate-service-role-to-account --role-arn role-arn
      ```

      成功すると、次のレスポンスが返されます。

      ```json
      {
        "associatedAt": "timestamp"
      }
      ```

#### AWS IoT モノのポリシーを設定する

印刷 [pp. 1932 後半–1939（PDF 1956–1963）](../../../../greengrass-v2-developer-guide.pdf#page=1956)

> **運用補足** 原典の `greengrass:*` や `Resource: "*"` などによる広い許可は、原典の例を再現するために掲載しています。運用時は用途ごとに必要な操作と対象リソースだけを許可します。[架空例のトピックと権限](#架空例のトピックと権限)

コアデバイスは X.509 デバイス証明書を使用して、AWS への接続を許可します。デバイス証明書にAWS IoT ポリシーをアタッチして、コアデバイスのアクセス許可を定義します。詳細については、「AWS IoT データプレーンオペレーションの ポリシー」および「クライアントデバイスをサポートする最小 AWS IoT ポリシー」を参照してください。

クライアントデバイスをコアデバイスに接続するには、コアデバイスの AWS IoT ポリシーで次のアクセス許可を許可する必要があります。

- greengrass:PutCertificateAuthorities

- greengrass:VerifyClientDeviceIdentity

- greengrass:VerifyClientDeviceIoTCertificateAssociation

- greengrass:GetConnectivityInfo

- greengrass:UpdateConnectivityInfo – (オプション) このアクセス許可は、コアデバイスのネットワーク接続情報を AWS IoT Greengrass クラウドサービスに報告する IP ディテクターコンポーネントを使用するために必要です。

- iot:GetThingShadow、iot:UpdateThingShadow、 iot:DeleteThingShadow – (オプション) これらのアクセス許可は、シャドウマネージャーコンポーネントを使用してクライアントデバイスシャドウを AWS IoT Core と同期するために必要です。この機能を使用するには、Greengrass nucleus v2.6.0 以降、シャドウマネージャー v2.2.0 以降、および MQTT ブリッジ v2.2.0 以降が必要です。

このセクションでは、コアデバイスの AWS IoT ポリシーを確認し、不足している必要なアクセス許可を追加します。AWS IoT Greengrass Core ソフトウェアインストーラを使用してリソースをプロビジョニングした場合、コアデバイスにはすべての AWS IoT Greengrass アクション（`greengrass:*`）へのアクセスを許可する AWS IoT ポリシーがあります。この場合、シャドウマネージャーコンポーネントをデプロイしてデバイスシャドウを AWS IoT Core と同期する予定がある場合にのみ、AWS IoT ポリシーを更新する必要があります。それ以外の場合、このセクションはスキップできます。

##### AWS IoT モノのポリシーを設定する (コンソール)

1. AWS IoT Greengrass コンソールのナビゲーションメニューで、[Core devices] (コアデバイス)を選択します。

2. [Core devices] (コアデバイス) ページで、更新するコアデバイスを選択します。

3. コアデバイスの詳細ページで、コアデバイスの [Thing] (モノ) へのリンクを選択します。このリンクをクリックすると、AWS IoT コンソールの [thing details] (モノ詳細) ページが開きます。

4. [thing details] (モノ詳細) ページで、[Certificates] (証明書) を選択します。

5. [Certificates] (証明書) タブで、モノのアクティブな証明書を選択します。

6. [certificate details] (証明書詳細) ページで、[Policies] (ポリシー) を選択します。

7. ポリシータブで、確認および更新する AWS IoT ポリシーを選択します。コアデバイスのアクティブな証明書にアタッチされている任意のポリシーに、必要なアクセス許可を追加できます。

   > **注記（p. 1933）**
   >
   > AWS IoT Greengrass Core ソフトウェアインストーラを使用してリソースをプロビジョニングした場合、2 つの AWS IoT ポリシーがあります。存在する場合は、GreengrassV2IoTThingPolicy という名前のポリシーを選択することをお勧めします。クイックインストーラで作成するコアデバイスは、デフォルトでこのポリシー名を使用します。このポリシーにアクセス許可を追加すると、このポリシーを使用する他のコアデバイスにもこれらのアクセス許可が付与されます。

8. [policy overview] (ポリシーの概要) で、[Edit active version] (アクティブなバージョンの編集) を選択します。

9. 必要なアクセス許可についてポリシーを確認し、不足していれば必要なアクセス許可を追加します。

   - greengrass:PutCertificateAuthorities

   - greengrass:VerifyClientDeviceIdentity

   - greengrass:VerifyClientDeviceIoTCertificateAssociation

   - greengrass:GetConnectivityInfo

   - greengrass:UpdateConnectivityInfo – (オプション) このアクセス許可は、コアデバイスのネットワーク接続情報を AWS IoT Greengrass クラウドサービスに報告する IP ディテクターコンポーネントを使用するために必要です。

   - iot:GetThingShadow、iot:UpdateThingShadow、 iot:DeleteThingShadow – (オプション) これらのアクセス許可は、シャドウマネージャーコンポーネントを使用してクライアントデバイスシャドウを AWS IoT Core と同期するために必要です。この機能を使用するには、Greengrass nucleus v2.6.0 以降、シャドウマネージャー v2.2.0 以降、および MQTT ブリッジ v2.2.0 以降が必要です。

10. (オプション) コアデバイスがシャドウを AWS IoT Core と同期できるようにするには、次のステートメントをポリシーに追加します。クライアントデバイスシャドウとやり取りするが、AWS IoT Core とは同期しない場合は、このステップをスキップします。region および account-id は、使用するリージョンと、自分の AWS アカウント 番号に置き換えます。

    - このサンプルステートメントは、すべてのモノのデバイスシャドウへのアクセスを許可します。セキュリティのベストプラクティスに従うには、コアデバイスと、コアデバイスに接続するクライアントデバイスのみにアクセスを制限します。詳細については、「クライアントデバイスをサポートする最小 AWS IoT ポリシー」を参照してください。

    ```json
    {
      "Effect": "Allow",
      "Action": [
        "iot:GetThingShadow",
        "iot:UpdateThingShadow",
        "iot:DeleteThingShadow"
      ],
      "Resource": [
        "arn:aws:iot:region:account-id:thing/*"
      ]
    }
    ```

    このステートメントを追加した後のポリシードキュメントは、次の例のようになります。

    **JSON**

    ```json
    {
      "Version":"2012-10-17",
      "Statement": [
        {
          "Effect": "Allow",
          "Action": [
            "iot:Connect",
            "iot:Publish",
            "iot:Subscribe",
            "iot:Receive",
            "greengrass:*"
          ],
          "Resource": "*"
        },
        {
          "Effect": "Allow",
          "Action": [
            "iot:GetThingShadow",
            "iot:UpdateThingShadow",
            "iot:DeleteThingShadow"
          ],
          "Resource": [
            "arn:aws:iot:us-east-1:123456789012:thing/*"
          ]
        }
      ]
    }
    ```

11. 新しいポリシーバージョンをアクティブなバージョンとして設定するには、[Policy version status] (ポリシーバージョンのステータス) で、[Set the edited version as the active version for this policy] (編集したバージョンをこのポリシーのアクティブバージョンとして設定) を選択します。

12. [Save as new version] (新しいバージョンとして保存) を選択します。

##### AWS IoT モノのポリシーを設定する (AWS CLI)

1. コアデバイスの AWS IoT モノのプリンシパルを一覧表示します。モノのプリンシパルはX.509 デバイス証明書またはその他の識別子にすることができます。以下のコマンドを実行して、MyGreengrassCore をコアデバイスの名前に置き換えます。

   ```bash
   aws iot list-thing-principals --thing-name MyGreengrassCore
   ```

   この動作は、コアデバイスのモノのプリンシパルをリスト表示するレスポンスを返します。

   ```json
   {
       "principals": [
           "arn:aws:iot:us-west-2:123456789012:cert/certificateId"
       ]
   }
   ```

2. コアデバイスのアクティブな証明書を特定します。以下のコマンドを実行して、アクティブな証明書が見つかるまで、certificateId を前の手順からの各証明書の ID に置き換えます。証明書 ID は、証明書 ARN の末尾にある 16 進数の文字列です。--query 引数は、証明書のステータスのみを出力するように指定しています。

   ```bash
   aws iot describe-certificate --certificate-id certificateId --query 'certificateDescription.status'
   ```

   この操作では、証明書の状態が文字列で返されます。例えば、証明書がアクティブな場合、この操作は "ACTIVE" を出力します。

3. 証明書にアタッチされている AWS IoT ポリシーを一覧表示します。次のコマンドを実行し、証明書 ARN を証明書の ARN に置き換えます。

   ```bash
   aws iot list-principal-policies --principal arn:aws:iot:us-west-2:123456789012:cert/certificateId
   ```

   オペレーションは、証明書にアタッチされている AWS IoT ポリシーを一覧表示するレスポンスを返します。

   ```json
   {
       "policies": [
           {
               "policyName": "GreengrassTESCertificatePolicyMyGreengrassCoreTokenExchangeRoleAlias",
               "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassTESCertificatePolicyMyGreengrassCoreTokenExchangeRoleAlias"
           },
           {
               "policyName": "GreengrassV2IoTThingPolicy",
               "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy"
           }
       ]
   }
   ```

4. 表示して更新するポリシーを選択します。

   > **注記（p. 1937）**
   >
   > AWS IoT Greengrass Core ソフトウェアインストーラを使用してリソースをプロビジョニングした場合、2 つの AWS IoT ポリシーがあります。存在する場合は、GreengrassV2IoTThingPolicy という名前のポリシーを選択することをお勧めします。クイックインストーラで作成するコアデバイスは、デフォルトでこのポリシー名を使用します。このポリシーにアクセス許可を追加すると、このポリシーを使用する他のコアデバイスにもこれらのアクセス許可が付与されます。

5. ポリシーのドキュメントを取得します。以下のコマンドを実行して、GreengrassV2IoTThingPolicy をポリシーの名前に置き換えます。

   ```bash
   aws iot get-policy --policy-name GreengrassV2IoTThingPolicy
   ```

   この操作は、ポリシーのドキュメントとポリシーに関するその他の情報が含まれるレスポンスを返します。ポリシードキュメントは、文字列としてシリアル化された JSON オブジェクトです。

   ```json
   {
       "policyName": "GreengrassV2IoTThingPolicy",
       "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy",
       "policyDocument": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": [\n                \"iot:Connect\",\n                \"iot:Publish\",\n                \"iot:Subscribe\",\n                \"iot:Receive\",\n                \"greengrass:*\"\n],\n      \"Resource\": \"*\"\n    }\n  ]\n}",
       "defaultVersionId": "1",
       "creationDate": "2021-02-05T16:03:14.098000-08:00",
       "lastModifiedDate": "2021-02-05T16:03:14.098000-08:00",
       "generationId": "f19144b798534f52c619d44f771a354f1b957dfa2b850625d9f1d0fde530e75f"
   }
   ```

6. オンラインコンバータまたはその他のツールを使用して、ポリシードキュメント文字列を JSONオブジェクトに変換し、iot-policy.json という名前のファイルに保存します。

   例えば、jq ツールがインストールされている場合には、次のコマンドを実行してポリシードキュメントを取得し、JSON オブジェクトに変換してから、ポリシードキュメントを JSON オブジェクトとして保存することができます。

   ```bash
   aws iot get-policy --policy-name GreengrassV2IoTThingPolicy --query 'policyDocument' | jq fromjson >> iot-policy.json
   ```

   > **運用補足** 実際のポリシーを外部サービスに送信せず、原典が併記する `jq fromjson` でローカル変換します。

7. 必要なアクセス許可についてポリシーを確認し、不足していれば必要なアクセス許可を追加します。

   例えば、Linux ベースのシステムでは、次のコマンドを実行し、GNU nano を使用してファイルを開きます。

   ```bash
   nano iot-policy.json
   ```

   - greengrass:PutCertificateAuthorities

   - greengrass:VerifyClientDeviceIdentity

   - greengrass:VerifyClientDeviceIoTCertificateAssociation

   - greengrass:GetConnectivityInfo

   - greengrass:UpdateConnectivityInfo – (オプション) このアクセス許可は、コアデバイスのネットワーク接続情報を AWS IoT Greengrass クラウドサービスに報告する IP ディテクターコンポーネントを使用するために必要です。

   - iot:GetThingShadow、iot:UpdateThingShadow、 iot:DeleteThingShadow – (オプション) これらのアクセス許可は、シャドウマネージャーコンポーネントを使用してクライアントデバイスシャドウを AWS IoT Core と同期するために必要です。この機能を使用するには、Greengrass nucleus v2.6.0 以降、シャドウマネージャー v2.2.0 以降、および MQTT ブリッジ v2.2.0 以降が必要です。

8. 変更をポリシーの新しいバージョンとして保存します。以下のコマンドを実行して、GreengrassV2IoTThingPolicy をポリシーの名前に置き換えます。

   ```bash
   aws iot create-policy-version --policy-name GreengrassV2IoTThingPolicy --policy-document file://iot-policy.json --set-as-default
   ```

   成功すると、次の例に類似したレスポンスが返されます。

   ```json
   {
       "policyArn": "arn:aws:iot:us-west-2:123456789012:policy/GreengrassV2IoTThingPolicy",
       "policyDocument": "{\n  \"Version\": \"2012-10-17\",\n  \"Statement\": [\n    {\n      \"Effect\": \"Allow\",\n      \"Action\": [\n\t\t\"iot:Connect\",\n\t\t\"iot:Publish\",\n\t\t\"iot:Subscribe\",\n\t\t\"iot:Receive\",\n\t\t\"greengrass:*\"\n      ],\n      \"Resource\": \"*\"\n    }\n  ]\n}",
       "policyVersionId": "2",
       "isDefaultVersion": true
   }
   ```

### クライアントデバイスサポート用の Greengrass コンポーネント

印刷 [pp. 1940–1942 前半（PDF 1964–1966）](../../../../greengrass-v2-developer-guide.pdf#page=1964)

> **重要（p. 1940）**
>
> コアデバイスでクライアントデバイスをサポートするため、Greengrass nucleus v2.2.0 以降が実行されている必要があります。

クライアントデバイスがコアデバイスに接続して通信できるようにするには、コアデバイスに次の Greengrass コンポーネントをデプロイします。

- クライアントデバイス認証 (aws.greengrass.clientdevices.Auth)

   クライアントデバイス認証コンポーネントをデプロイして、クライアントデバイスを認証し、クライアントデバイスのアクションを認可します。このコンポーネントを使用すると、AWS IoT モノをコアデバイスに接続できます。

   このコンポーネントを使用するには、いくつかの設定が必要です。クライアントデバイスのグループを指定して、MQTT を介した接続や通信などの各グループが実行することができる操作を指定する必要があります。詳細については、「クライアントデバイス認証コンポーネントの設定」を参照してください。

- MQTT 3.1.1 ブローカー (モケット) (aws.greengrass.clientdevices.mqtt.Moquette)

   軽量な MQTT ブローカーを実行するため、Moquette MQTT ブローカーコンポーネントをデプロイします。Moquette MQTT ブローカーは MQTT 3.1.1 に準拠しており、QoS 0、QoS 1、QoS 2、保持されたメッセージ、Last Will メッセージ、および永続サブスクリプションに対するローカルサポートが含まれます。

   使用するにあたり、このコンポーネントを設定する必要はありません。ただし、このコンポーネントが MQTT ブローカを操作するポートを設定することができます。デフォルトではポート 8883 が使用されます。

- MQTT 5 ブローカー (EMQX) (aws.greengrass.clientdevices.mqtt.EMQX)

   > **注記（p. 1940）**
   >
   > EMQX MQTT 5 ブローカーを使用するには、Greengrass nucleus v2.6.0 以降と、クライアントデバイス認証 v2.2.0 以降を使用する必要があります。

   クライアントデバイスとコアデバイス間の通信で MQTT 5.0 機能を使用するために、EMQX MQTT ブローカーコンポーネントをデプロイします。EMQX MQTT ブローカーは MQTT 5.0 に準拠しており、セッションとメッセージの有効期限、ユーザープロパティ、共有サブスクリプション、トピックエイリアスなどのサポートが含まれます。

   使用するにあたり、このコンポーネントを設定する必要はありません。ただし、このコンポーネントが MQTT ブローカを操作するポートを設定することができます。デフォルトではポート 8883 が使用されます。

- MQTT ブリッジ (aws.greengrass.clientdevices.mqtt.Bridge)

   (オプション) MQTT ブリッジコンポーネントをデプロイして、クライアントデバイス (ローカル MQTT)、ローカルパブリッシュ/サブスクライブ、および AWS IoT Core MQTT 間でメッセージを中継します。クライアントデバイスを AWS IoT Core と同期し、Greengrass コンポーネントからクライアントデバイスとやり取りするようにこのコンポーネントを設定します。

   このコンポーネントを使用するには、設定する必要があります。このコンポーネントがメッセージをリレーするトピックマッピングを指定する必要があります。詳細については、「MQTT ブリッジコンポーネントの設定」を参照してください。

- IP ディテクター (aws.greengrass.clientdevices.IPDetector)

   (オプション) IP ディテクターコンポーネントをデプロイして、コアデバイスの MQTT ブローカーエンドポイントを AWS IoT Greengrass クラウドサービスに自動的にレポートします。ルータがコアデバイスに MQTT ブローカポートを転送する場合など、複雑なネットワーク設定がある場合には、このコンポーネントを使用することはできません。

   使用するにあたり、このコンポーネントを設定する必要はありません。

- シャドウマネージャー (aws.greengrass.ShadowManager)

   > **注記（p. 1941）**
   >
   > クライアントデバイスのシャドウを管理するには、Greengrass nucleus v2.6.0 以降、シャドウマネージャー v2.2.0 以降、および MQTT ブリッジ v2.2.0 以降を使用する必要があります。

   (オプション) シャドウマネージャーコンポーネントをデプロイして、コアデバイスのクライアントのデバイスシャドウを管理します。Greengrass コンポーネントは、クライアントデバイスとのやり取りのため、クライアントのデバイスシャドウを取得、更新、削除します。シャドウマネージャーコンポーネントを設定して、クライアントデバイスシャドウを AWS IoT Core クラウドサービスと同期させることもできます。

   このコンポーネントをクライアントのデバイスシャドウとともに使用するには、クライアントデバイスとシャドウマネージャー間でメッセージを伝達するように、(ローカルの公開/サブスクライブを使用する) MQTT ブリッジコンポーネントを設定する必要があります。それ以外の場合、このコンポーネントの使用には設定を必要としませんが、デバイスシャドウを同期する際には設定が必要となります。

> **注記（p. 1942）**
>
> デプロイする MQTT ブローカーコンポーネントは、1 つだけにすることをお勧めします。MQTT ブリッジと IP ディテクターコンポーネントは、一度に 1 つの MQTT ブローカーコンポーネントとのみ動作します。デプロイする MQTT ブローカーコンポーネントが複数ある場合は、それぞれが異なるポートを使用する設定を行う必要があります。

### クラウドディスカバリを設定する (コンソール)

印刷 [p. 1942（PDF 1966）](../../../../greengrass-v2-developer-guide.pdf#page=1966)

AWS IoT Greengrass コンソールを使用して、クライアントデバイスを関連付けたり、コアデバイスエンドポイントを管理したり、コンポーネントをデプロイしてクライアントデバイスをサポートしたりできます。詳細については、「ステップ 2: クライアントデバイスのサポートを有効にする」を参照してください。

### クラウドディスカバリを設定する (AWS CLI)

印刷 [p. 1942（PDF 1966）](../../../../greengrass-v2-developer-guide.pdf#page=1966)

AWS Command Line Interface (AWS CLI) を使用して、クライアントデバイスを関連付け、コアデバイスエンドポイントを管理し、コンポーネントをデプロイしてクライアントデバイスをサポートできます。詳細については、次を参照してください。

- [クライアントデバイスとの関連付けを管理する (AWS CLI)](../../../../greengrass-v2-developer-guide.pdf#page=1968)

- [コアデバイスのエンドポイントを管理](../../../../greengrass-v2-developer-guide.pdf#page=1970)

- [AWS から提供されるクライアントデバイスコンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=1947)

- [デプロイの作成](../../../../greengrass-v2-developer-guide.pdf#page=1573)

### クライアントデバイスを関連付ける

印刷 [pp. 1943–1945 前半（PDF 1967–1969）](../../../../greengrass-v2-developer-guide.pdf#page=1967)

クラウドディスカバリを使用するには、クライアントデバイスをコアデバイスに関連付けて、コアデバイスを検出できるようにします。その後、Greengrass ディスカバリ API を使用して、関連するコアデバイスの接続情報と証明書を取得することができます。

同様に、コアデバイスを検出しないようにする場合は、クライアントデバイスのコアデバイスとの関連付けを外します。

**トピック**

- [クライアントデバイスとの関連付けを管理する (コンソール)](../../../../greengrass-v2-developer-guide.pdf#page=1967)

- [クライアントデバイスとの関連付けを管理する (AWS CLI)](../../../../greengrass-v2-developer-guide.pdf#page=1968)

- [クライアントデバイスとの関連付けを管理する (API)](../../../../greengrass-v2-developer-guide.pdf#page=1969)

#### クライアントデバイスとの関連付けを管理する (コンソール)

AWS IoT Greengrass コンソールを使用して、クライアントデバイスの関連付けを表示、追加、削除できます。

**クライアントデバイスのコアデバイスとの関連付けを表示するには (コンソール)**

1. AWS IoT Greengrass コンソールに移動します。

2. [Core devices] (コアデバイス) を選択します。

3. 管理するコアデバイスを選択します。

4. コアデバイスの詳細ページで、[Client devices] (クライアントデバイス) タブを選択します。

5. 関連付けられたクライアントデバイス セクションでは、コアデバイスに関連付けられているクライアントデバイス (AWS IoT モノ) を確認できます。

**クライアントデバイスをコアデバイスと関連付けるには (コンソール)**

1. AWS IoT Greengrass コンソールに移動します。

2. [Core devices] (コアデバイス) を選択します。

3. 管理するコアデバイスを選択します。

4. コアデバイスの詳細ページで、[Client devices] (クライアントデバイス) タブを選択します。

5. [Associated client devices] (関連付けられているクライアントデバイス) セクションで、[Associate client devices] (クライアントデバイスを関連付ける) を選択します。

6. [Associate client devices with core device] (クライアントデバイスをコアデバイスに関連付ける)モーダルで、関連付ける各クライアントデバイスに対して次の操作を行います。

   - **a.** クライアントデバイスとして関連付ける AWS IoT モノの名前を入力します。

   - **b.** [Add] (追加) を選択します。

7. [関連付ける] を選択します。

   関連付けたクライアントデバイスで Greengrass ディスカバリ API を使用して、このコアデバイスを検出できるようになりました。

**クライアントデバイスのコアデバイスとの関連付けを外すには (コンソール)**

1. AWS IoT Greengrass コンソールに移動します。

2. [Core devices] (コアデバイス) を選択します。

3. 管理するコアデバイスを選択します。

4. コアデバイスの詳細ページで、[Client devices] (クライアントデバイス) タブを選択します。

5. [Associated client devices] (関連付けられているクライアントデバイス) セクションで、関連付けを外す各クライアントデバイスを選択します。

6. [関連付け解除] を選択してください。

7. 確認モーダルで、[Disassociate] (関連付け解除) を選択します。

   関連付けを外したクライアントデバイスからは、Greengrass ディスカバリ API を使用して、このコアデバイスを検出できなくなります。

#### クライアントデバイスとの関連付けを管理する (AWS CLI)

AWS Command Line Interface (AWS CLI) を使用して、コアデバイスのクライアントデバイスの関連付けを管理できます。

**クライアントデバイスのコアデバイスとの関連付けを表示するには (AWS CLI)**

- 次のコマンドを使用します: `list-client-devices-associated-with-core-device`。

**クライアントデバイスをコアデバイスと関連付けるには (AWS CLI)**

- 次のコマンドを使用します: `batch-associate-client-device-with-core-device`。

**クライアントデバイスのコアデバイスとの関連付けを外すには (AWS CLI)**

- 次のコマンドを使用します: `batch-disassociate-client-device-from-core-device`。

#### クライアントデバイスとの関連付けを管理する (API)

AWS API を使用して、コアデバイスのクライアントデバイスの関連付けを管理できます。

**コアデバイスのクライアントデバイスの関連付けを表示するには (AWS API)**

- 次の操作を使用します: `ListClientDevicesAssociatedWithCoreDevice`。

**クライアントデバイスをコアデバイスに関連付けるには (AWS API)**

- 次の操作を使用します: `BatchAssociateClientDeviceWithCoreDevice`。

**コアデバイスからクライアントデバイスの関連付けを解除するには (AWS API)**

- 次の操作を使用します: `BatchDisassociateClientDeviceFromCoreDevice`。

### オフライン時のクライアントの認証

印刷 [pp. 1945 後半–1946 前半（PDF 1969–1970）](../../../../greengrass-v2-developer-guide.pdf#page=1969)

オフライン認証では、AWS IoT Greengrass コアデバイスがクラウドに接続されていない場合でも、クライアントデバイスがコアデバイスに接続できるように Core デバイスを設定できます。オフライン認証を使用する場合、Greengrass デバイスは、部分的にオフラインの環境でも引き続き動作します。

クラウド接続を使ってクライアントデバイスのオフライン認証を準備するには、以下が必要です。

- クライアントデバイス認証コンポーネントがデプロイされた AWS IoT Greengrass Core デバイス。オフライン認証には、バージョン 2.3.0 以降を使用する必要があります。

- クライアントデバイスの初回接続中におけるコアデバイス用のクラウド接続。

#### クライアントの認証情報の保存

クライアントデバイスが初めてコアデバイスに接続すると、コアデバイスは AWS IoT Greengrass サービスを呼び出します。呼び出されると、Greengrass は、そのクライアントデバイスの登録を AWS IoT モノとして検証します。また、デバイスに有効な証明書があることも検証します。その後、そのコアデバイスがこの情報をローカルに保存します。

次回デバイスが接続されると、Greengrass コアデバイスは AWS IoT Greengrass サービスでクライアントデバイスの検証を試みます。AWS IoT Greengrass に接続できない場合、コアデバイスはローカルに保存されたデバイス情報を使用してクライアントデバイスを検証します。

Greengrass コアデバイスが認証情報を保存する期間を設定できます。「クライアントデバイス認証コンポーネントの設定」で `clientDeviceTrustDurationMinutes` 設定オプションを設定することで、タイムアウトを 1 分から 2,147,483,647 分に設定できます。デフォルトは 1 分です。これにより、オフライン認証は事実上オフになります。このタイムアウトを設定するときは、セキュリティのニーズを考慮することをお勧めします。また、クラウドから切断されている間におけるコアデバイスの想定実行時間も考慮する必要があります。

コアデバイスは次の 3 つのタイミングで認証情報のストアを更新します。

1. デバイスが初めてコアデバイスに接続するとき。

2. クライアントデバイスがコアデバイスに再接続するとき (コアデバイスがクラウドに接続されている場合)。

3. 認証情報ストア全体を更新するために 1 日に 1 回 (コアデバイスがクラウドに接続されている場合)。

Greengrass コアデバイスは、認証情報ストアを更新するときに、`ListClientDevicesAssociatedWithCoreDevice` オペレーションを使用します。Greengrass は、このオペレーションによって返されたデバイスのみを更新します。クライアントデバイスをコアデバイスと関連付けるには、「クライアントデバイスを関連付ける」を参照してください。

`ListClientDevicesAssociatedWithCoreDevice` オペレーションを使用するには、AWS IoT Greengrass を実行する AWS アカウントに関連付けられた AWS Identity and Access Management (IAM) ロールに、このオペレーションのアクセス許可を追加する必要があります。詳細については、「コアデバイスが AWS サービスとやり取りできるように認可する」を参照してください。

## クライアントデバイスと AWS IoT Core の間で MQTT メッセージを中継する

印刷 [pp. 1976 後半–1978（PDF 2000–2002）](../../../../greengrass-v2-developer-guide.pdf#page=2000)

クライアントデバイスと AWS IoT Core の間で MQTT メッセージや他のデータをリレーできます。クライアントデバイスは、コアデバイスに実行する MQTT ブローカーコンポーネントに接続します。デフォルトでは、コアデバイスはクライアントデバイスと AWS IoT Core の間で MQTT メッセージやデータを中継しません。クライアントデバイスは、デフォルトで MQTT を介して相互にのみ通信できます。

クライアントデバイスと AWS IoT Core の間で MQTT メッセージを中継するには、以下を実行するように MQTT ブリッジコンポーネントを設定します。

- クライアントデバイスから AWS IoT Core にメッセージを中継します。

- AWS IoT Core からクライアントデバイスにメッセージを中継します。

> **注記（p. 1976）**
>
> MQTT ブリッジは、クライアントデバイスが QoS 0 を使用してローカル MQTT ブローカーでパブリッシュおよびサブスクライブしていても、AWS IoT Core には QoS 1 を使用してパブリッシュおよびサブスクライブします。その結果、ローカル MQTT ブローカーのクライアントデバイスから AWS IoT Core に MQTT メッセージを中継するときに、追加のレイテンシーが発生することがあります。コアデバイスにおける MQTT 設定の詳細については、「MQTT タイムアウトとキャッシュ設定を設定する」を参照してください。

**トピック**

- [MQTT ブリッジコンポーネントの設定とデプロイ](#mqtt-ブリッジコンポーネントの設定とデプロイ)

- [MQTT メッセージのリレー](../../../../greengrass-v2-developer-guide.pdf#page=2002)

### MQTT ブリッジコンポーネントの設定とデプロイ

印刷 [pp. 1977–1978 冒頭（PDF 2001–2002）](../../../../greengrass-v2-developer-guide.pdf#page=2001)

MQTT ブリッジコンポーネントは、それぞれメッセージソースとメッセージの送信先を指定するトピックマッピングのリストを使用します。クライアントデバイスと AWS IoT Core の間でメッセージを中継するには、MQTT ブリッジコンポーネントをデプロイし、コンポーネント設定で各ソーストピックと宛先トピックを指定します。

MQTT ブリッジコンポーネントをコアデバイスまたはコアデバイスのグループにデプロイするには、aws.greengrass.clientdevices.mqtt.Bridge コンポーネントを含むデプロイを作成します。デプロイの MQTT ブリッジコンポーネント設定で、トピックマッピング `mqttTopicMapping` を指定します。

次の例では、クライアントデバイスから AWS IoT Core への  clients/+/hello/world トピックフィルターに一致するトピックに関するメッセージをリレーするように、MQTT ブリッジコンポーネントを設定するデプロイを定義します。`merge` 設定の更新には、シリアル化された JSON オブジェクトが必要です。詳細については、「コンポーネント設定の更新」を参照してください。

**Console**

```json
{
  "mqttTopicMapping": {
    "HelloWorldIotCore": {
      "topic": "clients/+/hello/world",
      "source": "LocalMqtt",
      "target": "IotCore"
    }
  }
}
```

**AWS CLI**

```json
{
  "components": {
    "aws.greengrass.clientdevices.mqtt.Bridge": {
      "version": "2.0.0",
      "configurationUpdate": {
        "merge": "{\"mqttTopicMapping\":{\"HelloWorldIotCore\":{\"topic\":\"clients/+/hello/world\",\"source\":\"LocalMqtt\",\"target\":\"IotCore\"}}}"
      }
    }
  }
}
```

### MQTT メッセージのリレー

印刷 [p. 1978（PDF 2002）](../../../../greengrass-v2-developer-guide.pdf#page=2002)

クライアントデバイスと AWS IoT Core の間で MQTT メッセージを中継するには、MQTT Bridge コンポーネントを設定してデプロイし、中継するトピックを指定します。

**例: クライアントデバイスから AWS IoT Core へトピックのメッセージを中継する**

次の MQTT ブリッジコンポーネント設定では、クライアントデバイスから AWS IoT Core への clients/+/hello/world/event トピックフィルターに一致するトピックに関するメッセージのリレーを指定します。

```json
{
  "mqttTopicMapping": {
    "HelloWorldEvent": {
      "topic": "clients/+/hello/world/event",
      "source": "LocalMqtt",
      "target": "IotCore"
    }
  }
}
```

**例: AWS IoT Core からクライアントデバイスへトピックのメッセージを中継する**

次の MQTT ブリッジコンポーネント設定では、AWS IoT Core からクライアントデバイスへの clients/+/hello/world/event/response トピックフィルターに一致するトピックに関するメッセージのリレーを指定します。

```json
{
  "mqttTopicMapping": {
    "HelloWorldEventConfirmation": {
      "topic": "clients/+/hello/world/event/response",
      "source": "IotCore",
      "target": "LocalMqtt"
    }
  }
}
```

## コンポーネント内のクライアントデバイスとやり取りする

印刷 [pp. 1979–1981（PDF 2003–2005）](../../../../greengrass-v2-developer-guide.pdf#page=2003)

コアデバイスに接続されたクライアントデバイスとやり取りするカスタム Greengrass コンポーネントを作成できます。たとえば以下を実行するコンポーネントを作成できます。

- クライアントデバイスからの MQTT メッセージを処理し、AWS クラウドの送信先にデータを送信します。

- MQTT メッセージをクライアントデバイスに送信して、アクションを開始します。

クライアントデバイスは、コアデバイス上で動作する MQTT ブローカーコンポーネントを経由して、コアデバイスへの接続と通信を行います。デフォルトでは、クライアントデバイスは MQTT を介してのみ相互に通信でき、Greengrass コンポーネントはこれらの MQTT メッセージの受信や、クライアントデバイスへのメッセージの送信を行うことはできません。

Greengrass コンポーネントはコアデバイスで通信を行うために、ローカルパブリッシュ/サブスクライブインターフェイスを使用します。Greengrass コンポーネントでクライアントデバイスと通信するには、MQTT ブリッジコンポーネントを設定して以下を実行します。

- クライアントデバイスからローカルのパブリッシュ/サブスクライブへ MQTT メッセージをリレーします。

- ローカルのパブリッシュ/サブスクライブからクライアントデバイスへ MQTT メッセージをリレーします。

Greengrass コンポーネント内のデバイスシャドウとやり取りすることもできます。詳細については、「クライアントデバイスシャドウとやり取りして同期する」を参照してください。

**トピック**

- MQTT ブリッジコンポーネントの設定とデプロイ

- [クライアントデバイスから MQTT メッセージを受信する](../../../../greengrass-v2-developer-guide.pdf#page=2005)

- [MQTT メッセージをクライアントデバイスに送信する](../../../../greengrass-v2-developer-guide.pdf#page=2005)

### MQTT ブリッジコンポーネントの設定とデプロイ（ローカル Pub/Sub）

印刷 [pp. 1979–1981 冒頭（PDF 2003–2005）](../../../../greengrass-v2-developer-guide.pdf#page=2003)

MQTT ブリッジコンポーネントは、それぞれメッセージソースとメッセージの送信先を指定するトピックマッピングのリストを使用します。クライアントデバイスと通信するには、MQTT ブリッジコンポーネントをデプロイし、コンポーネント設定で各送信元および送信先のトピックを指定します。

MQTT ブリッジコンポーネントをコアデバイスまたはコアデバイスのグループにデプロイするには、aws.greengrass.clientdevices.mqtt.Bridge コンポーネントを含むデプロイを作成します。デプロイの MQTT ブリッジコンポーネント設定で、トピックマッピング `mqttTopicMapping` を指定します。

以下の例は、クライアントデバイスからローカルのパブリッシュ/サブスクライブブローカーに clients/MyClientDevice1/hello/world トピックをリレーするように、MQTT ブリッジコンポーネントを設定するデプロイを定義するものです。`merge` 設定の更新には、シリアル化された JSON オブジェクトが必要です。詳細については、「コンポーネント設定の更新」を参照してください。

**Console**

```json
{
  "mqttTopicMapping": {
    "HelloWorldPubsub": {
      "topic": "clients/MyClientDevice1/hello/world",
      "source": "LocalMqtt",
      "target": "Pubsub"
    }
  }
}
```

**AWS CLI**

```json
{
  "components": {
    "aws.greengrass.clientdevices.mqtt.Bridge": {
      "version": "2.0.0",
      "configurationUpdate": {
        "merge": "{\"mqttTopicMapping\":{\"HelloWorldPubsub\":{\"topic\":\"clients/MyClientDevice1/hello/world\",\"source\":\"LocalMqtt\",\"target\":\"Pubsub\"}}}"
      }
    }
  }
}
```

MQTT トピックワイルドカードを使用すると、トピックフィルターに一致するトピックでメッセージをリレーできます。MQTT ブリッジ v2.2.0 以降を使用していて、ソースブローカーがローカルのパブリッシュ/サブスクライブの場合、MQTT トピックワイルドカードをトピックフィルターで使用できます。詳細については、「MQTT ブリッジコンポーネントの設定」を参照してください。

### クライアントデバイスから MQTT メッセージを受信する

印刷 [p. 1981（PDF 2005）](../../../../greengrass-v2-developer-guide.pdf#page=2005)

MQTT Bridge コンポーネントがクライアントデバイスからメッセージを受信するように設定した、ローカルのパブリッシュ/サブスクライブトピックにサブスクライブできます。

カスタムコンポーネントのクライアントデバイスから MQTT メッセージを受信するには

1. MQTT ブリッジコンポーネントの設定とデプロイを行い、クライアントデバイスが発行を行う MQTT トピックから、ローカルのパブリッシュ/サブスクライブトピックにメッセージをリレーします。

2. ローカルパブリッシュ/サブスクライブ IPC インターフェイスを使用して、MQTT ブリッジがメッセージをリレーするトピックにサブスクライブします。詳細については、「ローカルメッセージをパブリッシュ/サブスクライブする」および「SubscribeToTopic」を参照してください。

クライアントデバイスの接続とテストのチュートリアルには、クライアントデバイスからのメッセージにサブスクライブするコンポーネントを作成するセクションがあります。詳細については、「ステップ 4: クライアントデバイスと通信するコンポーネントを開発する」を参照してください。

### MQTT メッセージをクライアントデバイスに送信する

印刷 [p. 1981（PDF 2005）](../../../../greengrass-v2-developer-guide.pdf#page=2005)

MQTT Bridge コンポーネントがクライアントデバイスにメッセージを送信するように設定した、ローカルのパブリッシュ/サブスクライブトピックに発行できます。

カスタムコンポーネントのクライアントデバイスに MQTT メッセージを発行するには

1. MQTT ブリッジコンポーネントの設定とデプロイを行い、ローカルのパブリッシュ/サブスクライブトピックから、クライアントデバイスがサブスクライブを行う MQTT トピックにメッセージをリレーします。

2. ローカルパブリッシュ/サブスクライブ IPC インターフェイスを使用して、MQTT ブリッジがメッセージをリレーするトピックに発行します。詳細については、「ローカルメッセージをパブリッシュ/サブスクライブする」および「PublishToTopic」を参照してください。

## 原典例の編集記録

| 原典の印刷ページ | フィールドまたは例 | 編集と扱い |
| --- | --- | --- |
| 1930–1932 | `--assume-role-policy-document`、サービスロール CLI | 紙面で分割された引数名と ARN を結合。CMD の引用符エスケープを Windows の CLI 引数表記に整形し、`Version` の日付に混入した空白を除去。Linux/Unix、CMD、PowerShell の 3 例を保持。 |
| 1934–1939 | `policyArn`、`policyDocument`、証明書 ARN | 改ページ・折り返しを結合し、応答内の `policyDocument` を JSON 文字列として再エスケープ。入れ子の `Version` の日付に混入した空白を除去。 |
| 1938 | GetPolicy 応答の `generationId` | ポリシー世代を表す応答メタデータです。公開サンプルの文字列が同梱 PDF と一致したため原典どおりに掲載。[印刷 p. 1938（PDF 1962）](../../../../greengrass-v2-developer-guide.pdf#page=1962) ｜ [GetPolicy API](https://docs.aws.amazon.com/iot/latest/apireference/API_GetPolicy.html) ｜ [AWS 公開例](https://docs.aws.amazon.com/greengrass/v2/developerguide/connect-client-devices.html) |
| 1935–1939 | `123456789012`、`certificateId`、`role-arn`、モノ名・ポリシー名 | 公開例の固定サンプル ID、既存のプレースホルダー、例示名を保持。証明書 ARN と ID はリソース識別子です。認証に使用する秘密鍵、パスワード、アクセストークン、認証値のリテラルは収録範囲の例にありません。 |
| 1977–1978 | Cloud 中継例の `configurationUpdate.merge` | `topic` の終端の引用符をエスケープし、改行されたフィルターを結合。省略マーカー `...` は、ほかのコンポーネント設定が入り得る位置を示すための原典の表示なのでコード外に移動。 |
| 1980 | ローカル中継例の `configurationUpdate.merge` | 内側のオブジェクトの先頭に欠けていた `{` を補い、折り返されたトピック名を結合。省略マーカー `...` をコード外に移動。 |

2 つの AWS CLI のブリッジ例はデプロイ文書のうちブリッジ設定を示す部分です。原典の `components` 内の `...` の位置には、別のコンポーネントを設定する場合にそのエントリーが入ります。両例の `2.0.0` は原典の例示バージョンです。採用するバージョン間の依存関係は各コンポーネントの仕様で確認します。

## A9E向け設計補足

### 接続とメッセージ経路

対象紙面（印刷 pp. 1922–1946 前半、1976 後半–1981）には構成図・フロー図・状態遷移図がありません。以下は架空の A9E ゲートウェイを描いた補足図です。AWS IoT Greengrass クラウドサービスは登録・検出・身元検証を扱い、AWS IoT Core MQTT はクラウド側のメッセージ経路を担います。

```mermaid
flowchart TB
    Client["登録済みセンサー"]
    Peer["登録済みローカル受信機"]
    GG["AWS IoT Greengrass<br/>関連付け・検出・身元検証"]
    Cloud["AWS IoT Core<br/>クラウド MQTT"]
    subgraph Core["A9E：Greengrass コアデバイス"]
        direction TB
        Broker["ローカル MQTT ブローカー<br/>Moquette または EMQX"]
        Auth["Client device auth<br/>認証・ローカル操作の認可"]
        IP["IP Detector<br/>自動報告を選ぶ場合"]
        Bridge["MQTT Bridge<br/>中継する場合"]
        Pub["ローカル Pub/Sub"]
        App["Greengrass コンポーネント"]
        Shadow["Shadow Manager<br/>シャドウを管理する場合"]
        Broker -->|"接続・操作の判定"| Auth
        Broker <-->|"LocalMqtt"| Bridge
        Bridge <-->|"Pubsub の指定トピック"| Pub
        Pub <-->|"IPC"| App
        Pub <-->|"シャドウトピックを設定時"| Shadow
    end
    Client <-->|"オンライン検出と接続情報"| GG
    IP -->|"到達用エンドポイントを報告"| GG
    Auth -->|"オンライン時に検証"| GG
    Client -->|"LAN・TLS MQTT で発行"| Broker
    Broker <-->|"LAN の TLS MQTT<br/>表示器の購読と配信"| Peer
    Bridge <-->|"IotCore の指定トピック・QoS 1"| Cloud
```

独自補足図「接続とメッセージ経路」。根拠は「ローカル IoT デバイスとやり取りする」p. 1922、「クライアントデバイスをコアデバイスに接続する」pp. 1925–1928、「クライアントデバイスサポート用の Greengrass コンポーネント」pp. 1940–1942、「クライアントデバイスを関連付ける」pp. 1943–1945、「MQTT メッセージのリレー」pp. 1976–1978、「コンポーネント内のクライアントデバイスとやり取りする」pp. 1979–1981。両矢印は利用可能な方向を示し、ブリッジでは方向ごとのマッピングが必要です。

| 目的 | 設定先と適用条件 |
| --- | --- |
| 接続先を見つける | Greengrass クラウドでクライアントとコアを関連付ける。クライアントの AWS IoT ポリシーに `greengrass:Discover`、コア接続情報に到達可能な MQTT エンドポイントを設定する。IP Detector の自動報告を選ぶ場合はコアに `greengrass:UpdateConnectivityInfo` が必要。ポート転送などの複雑な構成は手動管理を参照。 |
| クライアントの身元を確認する | コアの Client device auth とローカル MQTT ブローカーを使用する。クライアントは登録済み AWS IoT モノの名前を MQTT クライアント ID に使用し、有効な証明書で接続する。AWS IoT 側のコア証明書のポリシーと、アカウント／リージョンの Greengrass サービスロールの役割は [要件](#要件) を参照。 |
| MQTT 操作を認可する | Client device auth の `deviceGroups` で、対象モノに適用する `mqtt:connect`／`mqtt:publish`／`mqtt:subscribe` と各リソースを設定する。クライアント公開用の `mqtt:topic:` と購読用の `mqtt:topicfilter:`、接続用の `mqtt:clientId:` を使い分ける。 |
| オフラインで再接続する | 正規に登録・関連付け済みのクライアントについて、Client device auth v2.3.0 以降と初回のクラウド検証を前提に、Auth の `security.clientDeviceTrustDurationMinutes` で保持期限を決める。 |
| ローカルでデータを交換する | 同じブローカー上のクライアント間であれば既定のローカル MQTT を使う。コア上のコンポーネントも参加する場合は `LocalMqtt` と `Pubsub` の間を必要な方向に中継し、コンポーネントにローカル Pub/Sub IPC のアクセス許可を設定する。 |
| クラウドにデータを中継する | `mqttTopicMapping` で `LocalMqtt` と `IotCore` の間を方向ごとに設定し、コアの AWS IoT ポリシーでクラウド側の MQTT 操作を許可する。 |

[クライアントデバイス認証の設定](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/client-device-auth-component.html#client-device-auth-component-configuration) ｜ [ブリッジの設定](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/mqtt-bridge-component.html#mqtt-bridge-component-configuration)

### オフライン再接続の判定

```mermaid
flowchart TD
    Start["登録・関連付け済みのクライアントが接続"]
    Online{"Greengrass サービスに到達可能？"}
    Verified{"モノの登録と証明書をサービスで確認できた？"}
    Store["検証情報をローカルに保存・更新"]
    First{"このコアへの初回接続？"}
    Cached{"Auth v2.3.0 以降で有効期限内の<br/>保存済み検証情報を利用できる？"}
    Check{"保存情報でクライアントを検証できた？"}
    Policy["Auth のローカル操作ポリシーで認可を判定"]
    Deny["接続を認証できない"]
    Start --> Online
    Online -->|"はい"| Verified
    Verified -->|"はい"| Store --> Policy
    Verified -->|"いいえ"| Deny
    Online -->|"いいえ"| First
    First -->|"はい：クラウド接続が必要"| Deny
    First -->|"いいえ：再接続"| Cached
    Cached -->|"はい"| Check
    Cached -->|"いいえ"| Deny
    Check -->|"はい"| Policy
    Check -->|"いいえ"| Deny
```

独自補足図「オフライン再接続の判定」。根拠は「オフライン時のクライアントの認証」pp. 1945–1946 と Auth の説明 p. 1940。関連付け済み端末の保存情報は、オンラインでの初回接続と再接続、およびオンライン時の 1 日 1 回の更新で維持されます。定期更新の対象は `ListClientDevicesAssociatedWithCoreDevice` が返す端末です。期限は 1–2,147,483,647 分、既定は 1 分です。障害中に必要な再接続時間と、証明書の状態変更をクラウドで再確認できない時間を合わせて評価します。クライアントは有効な接続先と信頼材料を事前に取得済みとし、運用上必要なクラウド検出・中継・更新はそれぞれクラウド接続を前提にします。

### 架空例のトピックと権限

A9E `a9e-gw-demo` をコア、温度センサー `sensor-demo` と現場表示器 `display-demo` をクライアントとします。初回はオンラインで 2 台を関連付け、各モノ名で登録済み証明書を使って接続します。表示用の測定値は同じ LAN の表示器へ、クラウド側で集約するイベントは AWS IoT Core へ送ります。以下のモノ名とトピックは架空です。

| トピック | 設定箇所と経路 | 必要な許可 |
| --- | --- | --- |
| `a9e/demo/local/temperature` | センサーの MQTT 発行先、表示器の MQTT 購読先。センサー → A9E のローカルブローカー → 表示器。ブリッジのマッピングは不要。 | Auth の各グループにそれぞれのモノ名の `mqtt:connect`。センサーにこのトピックの `mqtt:publish`、表示器にこのフィルターの `mqtt:subscribe`。 |
| `a9e/demo/local/alarm` | センサーの MQTT 発行先と A9E 内の監視コンポーネントの IPC 購読先。ローカルブローカー → Bridge の `LocalMqtt` → `Pubsub` → IPC。 | Auth でセンサーの当該トピックへの発行と、コンポーネントの `accessControl` で `aws.greengrass.ipc.pubsub` の `aws.greengrass#SubscribeToTopic` を当該トピックに限定。 |
| `a9e/demo/cloud/event` | センサーの MQTT 発行先。ローカルブローカー → Bridge の `LocalMqtt` → `IotCore`。 | Auth でセンサーの発行を許可。コアの AWS IoT ポリシーでコアの `iot:Connect` とクラウド側の当該 `topic` ARN への `iot:Publish` を許可。クラウド受信者には別途購読・受信の許可が必要。 |
| `a9e/demo/cloud/event/ack` | クラウド発行者 → AWS IoT Core → Bridge の `IotCore` → `LocalMqtt` → センサー。 | クラウド発行者の `iot:Publish` と、コアの `iot:Subscribe`（当該 `topicfilter` ARN）／`iot:Receive`（当該 `topic` ARN）。Auth でセンサーの当該フィルターへの購読を許可。 |

中継設定例は `aws.greengrass.clientdevices.mqtt.Bridge` のコンソール設定更新に入れます。デプロイ文書で指定するときは同じオブジェクトを JSON 文字列にして `configurationUpdate.merge` に入れます。

```json
{
  "mqttTopicMapping": {
    "LocalAlarmToComponent": {
      "topic": "a9e/demo/local/alarm",
      "source": "LocalMqtt",
      "target": "Pubsub"
    },
    "SendCloudEvent": {
      "topic": "a9e/demo/cloud/event",
      "source": "LocalMqtt",
      "target": "IotCore"
    },
    "ReturnCloudAcknowledgment": {
      "topic": "a9e/demo/cloud/event/ack",
      "source": "IotCore",
      "target": "LocalMqtt"
    }
  }
}
```

この例の判断根拠は「要件」pp. 1927–1939、「クライアントデバイスサポート用の Greengrass コンポーネント」pp. 1940–1942、クラウド中継 pp. 1976–1978 とローカル Pub/Sub 中継 pp. 1979–1981 です。AWS IoT MQTT とローカル IPC の認可の違いは [ローカル IPC と AWS IoT Core MQTT](ipc-and-mqtt.md)、コア証明書の権限は [コアデバイスの X.509 証明書と AWS IoT ポリシー](../security/device-identity.md) を参照します。

### A9E で追加確認する条件

- **ABOS と機器**。対象節のサポート表は Linux と Windows の区分です。採用機種と ABOS イメージの CPU、ランタイム・実行要件、コンテナ境界、常駐プロセスと MQTT の待ち受け、時刻同期、再起動・更新後の設定・状態の永続化、メモリとストレージの余裕は条件ごとに確認が必要です。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [起動と永続化](../core-device/service-and-persistence.md)
- **Nucleus／Lite と版**。対象節に記載された最低バージョンは nucleus 用です。Lite でのクライアントデバイス対応は採用版の互換性表と各コンポーネント仕様を確認します。採用するランタイム・ブローカー・Auth・Bridge の組み合わせと、必要な IPC・シャドウ機能を確認します。[Nucleus と Nucleus Lite の選定](../fundamentals/runtime-selection.md)
- **接続する製品とネットワーク**。センサー・表示器の MQTT バージョン、証明書と CA の運用、モノ名をクライアント ID に設定できるか、最終的な LAN 経路・DNS・ポート・フィルタリング、オフラインからの再接続・再起動時の状態は、資料から確定できません。クラウド中継の滞留や再送の要件も、実装と運用条件の確認が必要です。[接続先・ポート・プロキシ](../security/connectivity.md)
