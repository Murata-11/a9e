# Greengrass V2 の秘密鍵・証明書の保管、交換、失効

## 原典との対応

| 原典の章・節 | 本文ページ | このページ |
| --- | --- | --- |
| AWS IoT Greengrass コアデバイスのセットアップ › AWS IoT Greengrass Core ソフトウェアを設定する › プライベート CA によって署名されたデバイス証明書を使用する | [474 後半–475 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=498)（次の MQTT 設定見出しの直前まで） | [プライベート CA によって署名されたデバイス証明書を使用する](#プライベート-ca-によって署名されたデバイス証明書を使用する) |
| セキュリティ › データ保護 › ハードウェアセキュリティ統合 | [2133–2145 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=2157)（「関連情報」末尾まで） | [ハードウェアセキュリティ統合](#ハードウェアセキュリティ統合) |
| セキュリティ › データ保護 › データ暗号化 › Greengrass Core Device のキー管理 | [2133](../../../../greengrass-v2-developer-guide.pdf#page=2157)（ハードウェアセキュリティ統合の直前にある鍵保管の説明） | [保管方式と発行元の選択](#保管方式と発行元の選択) |

出典は *AWS IoT Greengrass デベロッパーガイド、バージョン 2* および下記の *AWS IoT Core デベロッパーガイド* と API リファレンスです。Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. 日本語 PDF と英語公開版を照合し、対象節の内容を独自の日本語と Markdown で再構成しました。章節の対応表、保管方式の比較表、IoT Core の補足、架空の A9E 例と判断フローを追加し、原典の部分 JSON では省略記号をコード外に移しました。原典のコンソール例と CLI 例（マージ文字列を含む）の `userPin` 値は `<PKCS11_USER_PIN>` に変更しており、この値の一致は照合範囲から除き、設定例は構造と参照先を文書上で確認しています。ファイルパス、オブジェクトラベル、バージョン、スロット ID、設定の構造は原典の例に従います。AWS 公開文書に基づく改編には CC BY-SA 4.0、対応する AWS コード例には MIT-0 が適用されます。[設定の公開版][configure] ｜ [ハードウェア統合の公開版][hardware] ｜ [AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html)

## 保管方式と発行元の選択

| 選択 | 適用対象と要件 | 制約と確認箇所 |
| --- | --- | --- |
| ファイルで保管 | コアデバイスの証明書と対応する秘密鍵をファイルで参照。Nucleus では `system.certificateFilePath` と `system.privateKeyPath` で実際の位置を確認 | ファイルシステムのアクセス権による秘密鍵の安全な保管は利用者の責任。実行ユーザーと保守権限、永続領域、更新・復元時の扱いを決める |
| HSM などに保管 | 対応する HSM や TPM 上でコアの鍵と証明書を利用。Nucleus は PKCS#11 プロバイダーコンポーネント、Nucleus Lite は組み込み PKCS#11 と OpenSSL プロバイダーを使う | ランタイム、ライブラリ、暗号方式、スロット・オブジェクト、鍵の権限と導入経路に条件がある。Windows コアは対象外。Moquette のローカル MQTT 用の鍵と証明書は HSM 保管の対象外 |
| プライベート CA で発行 | 自組織などの CA でデバイス証明書を署名する発行・信頼の選択。鍵はファイルまたは適合したハードウェアで保管できる | AWS IoT Core へのクライアント証明書登録と認可が必要。Nucleus には下記のデータプレーン設定も適用する |

原典は、IoT クライアント鍵と IoT 証明書が AWS IoT Core 接続時の TLS ハンドシェイクの認証に使われ、コアの秘密鍵・コアデバイス証明書とも呼ばれると説明しています。公開鍵・秘密鍵を安全に保管する責任は利用者にあります。

`rootCaPath` が参照する AWS サーバー検証用の信頼情報、デバイス証明書に署名する CA、コアデバイスの秘密鍵は、それぞれ役割が異なります。IoT Core ではデバイス証明書を使用するアカウント・リージョンで登録します。既存証明書の手動登録は署名 CA が未登録でも可能です。初回接続時の自動登録を使う場合は署名 CA の登録が必要です。[本文 p. 2133、鍵と証明書](../../../../greengrass-v2-developer-guide.pdf#page=2157) ｜ [デバイス認証と認可](device-identity.md#x509-証明書) ｜ [クライアント証明書の登録][register] ｜ [手動登録][register-manual]

## プライベート CA によって署名されたデバイス証明書を使用する

独自のプライベート CA を使う Nucleus では、設定 `greengrassDataPlaneEndpoint` の値に `iotdata` を指定します。デプロイ時の設定更新で指定する方法と、インストール時にインストーラー引数 `--init-config` で指定する方法があります。これにより、Greengrass データプレーンは `iotDataEndpoint` で指定できる IoT データエンドポイントと同じ接続先を使います。

また、Nucleus の設定更新をデプロイして、デバイスの IoT 接続を別の AWS アカウントまたはリージョンに切り替える場合にも `iotdata` が必要です。指定せずに切り替えると Greengrass データプレーンは元のアカウントにひも付いたままとなり、コンポーネントのアーティファクトの取得やコントロールプレーン操作が中断します。[本文 pp. 474–475](../../../../greengrass-v2-developer-guide.pdf#page=498) ｜ [設定の公開版][configure]

## ハードウェアセキュリティ統合

Greengrass Core は、PKCS#11 経由で HSM や TPM に保存したデバイスの秘密鍵と証明書を利用できます。ソフトウェアへの鍵の露出や複製を防ぐための構成です。コアは秘密鍵と X.509 証明書で AWS IoT と AWS IoT Greengrass への接続を認証します。Secret Manager コンポーネントはコアへデプロイするシークレットの暗号化・復号にその鍵を使います。HSM を指定した場合は、これらの処理で HSM のオブジェクトが使われます。

**注記**　Nucleus は v2.5.3 以降が必要です。Windows コアデバイスではこの機能を使用できません。Nucleus Lite v2.5.0 以降には PKCS#11 が組み込まれているため、PKCS#11 プロバイダーコンポーネントは不要です。Lite では PKCS#11 デバイス用の OpenSSL プロバイダーを設定します。[Nucleus Lite の PKCS#11 サポート][lite]

Moquette MQTT ブローカーはローカル MQTT サーバー証明書の秘密鍵を、ファイルシステム上のコンポーネントの作業フォルダーに置きます。原典ではこのローカル用の秘密鍵と証明書の HSM 保管はサポート対象外です。

**ヒント**　対応機器の検索先として原典は [AWS Partner Device Catalog](https://devices.amazonaws.com/search?kw=%22HSI%22&page=1) を案内しています。[本文 pp. 2133–2134](../../../../greengrass-v2-developer-guide.pdf#page=2157)

### 要件

- ランタイムは Nucleus v2.5.3 以降、または Nucleus Lite v2.5.0 以降。Nucleus の PKCS#11 プロバイダーコンポーネントは Core ソフトウェアをインストールするときにダウンロードして導入できます。Lite には前述の例外と専用手順が適用されます。
- HSM は PKCS#1 v1.5 の署名方式に対応する RSA 2048 ビット以上の鍵、または ECC 鍵をサポートする必要があります。**注記**　ECC を使う Nucleus は v2.5.6 以降が必要です。HSM と Secret Manager を組み合わせる場合は RSA 鍵が必要です。
- Greengrass Core が実行時に `libdl` でロードできる PKCS#11 ライブラリが必要です。原典の必須 API は以下の順です。

```text
C_Initialize
C_Finalize
C_GetSlotList
C_GetSlotInfo
C_GetTokenInfo
C_OpenSession
C_GetSessionInfo
C_CloseSession
C_Login
C_Logout
C_GetAttributeValue
C_FindObjectsInit
C_FindObjects
C_FindObjectsFinal
C_DecryptInit
C_Decrypt
C_DecryptUpdate
C_DecryptFinal
C_SignInit
C_Sign
C_SignUpdate
C_SignFinal
C_GetMechanismList
C_GetMechanismInfo
C_GetInfo
C_GetFunctionList
```

- PKCS#11 仕様のスロットラベルでハードウェアモジュールを解決できる必要があります。鍵と証明書は同じ HSM スロットに置き、両方をオブジェクトラベルで解決できるようにします。オブジェクト ID に対応する HSM では、鍵と証明書のオブジェクトラベルとオブジェクト ID をそろえます。
- 秘密鍵に `sign` と `decrypt` の権限が必要です。オプションの Secret Manager コンポーネントを使用する場合、バージョン 2.1.0 以降と、鍵の追加権限 `unwrap`、`wrap` が必要です。[本文 pp. 2134–2136](../../../../greengrass-v2-developer-guide.pdf#page=2158)

### ハードウェアセキュリティのベストプラクティス

1. モジュール内蔵の乱数生成器で秘密鍵を HSM 内に直接生成します。鍵を外部で生成してインポートする方法に比べ、HSM の外に秘密鍵を置かずに済みます。
2. 鍵は変更不可、エクスポート不可に設定します。
3. ベンダー推奨のプロビジョニングツールで、HSM によって保護された鍵から証明書署名要求（CSR）を作成します。AWS IoT のコンソールまたは API でクライアント証明書を発行します。

**注記**　原典は、HSM 内で生成した秘密鍵には鍵のローテーションに関する一般的なベストプラクティスを適用しないとしています。以下の「証明書の交換」は有効期限などを考慮して別途判断します。[本文 pp. 2136–2137](../../../../greengrass-v2-developer-guide.pdf#page=2160)

### ハードウェアセキュリティを使って Nucleus を新規インストールする

HSM 内で生成した鍵を利用するようにインストール時点で構成し、秘密鍵を HSM 内に留めます。原典の順序は次のとおりです。

1. HSM 内に秘密鍵を生成する。
2. その鍵を用いて CSR を作成する。
3. CSR から、AWS IoT または別のルート CA が署名した証明書を発行する。[独自 CA によるクライアント証明書][own-ca]
4. AWS IoT 証明書をダウンロードし、HSM にインポートする。
5. PKCS#11 プロバイダーコンポーネントと HSM 内の鍵・証明書を指定した設定ファイルで Core ソフトウェアをインストールする。

Nucleus では AWS リソースを手動で用意する [手動リソースプロビジョニング][install-manual] と、リソースの作成を自動化しハードウェアセキュリティを設定する Java アプリケーションを開発する [カスタムリソースプロビジョニング][install-custom] が選べます。Nucleus の自動リソースプロビジョニングと AWS IoT フリートプロビジョニングでは、ハードウェアセキュリティを使ったインストールはサポートされません。Nucleus Lite v2.5.0 以降はフリートプロビジョニングとの組み合わせがサポートされます。[本文 pp. 2137–2138](../../../../greengrass-v2-developer-guide.pdf#page=2161)

### 既存の Nucleus コアデバイスでハードウェアセキュリティを設定する

既存の秘密鍵と証明書を HSM に移す方法です。コアデバイスのファイルシステムへの root アクセスが必要です。Core ソフトウェアを停止して設定する間、コアデバイスはオフラインとなり利用できません。全体の順序は、HSM の初期化、プロバイダーのデプロイ、Core の停止、鍵と証明書のインポート、Core 設定の更新、Core の起動です。[本文 p. 2138](../../../../greengrass-v2-developer-guide.pdf#page=2162)

#### ステップ 1　HSM を初期化する

モジュールの手順書に従って PKCS#11 トークンを初期化します。スロット ID とトークンのユーザー PIN は次のプロバイダー設定に使うため、所定の方法で保管します。[本文 pp. 2138–2139](../../../../greengrass-v2-developer-guide.pdf#page=2162)

#### ステップ 2　PKCS#11 プロバイダーコンポーネントをデプロイする

対象は一つ以上のコアデバイスです。コンソールの手順は次の順序です。[本文 pp. 2139–2140](../../../../greengrass-v2-developer-guide.pdf#page=2163)

1. AWS IoT Greengrass コンソールのナビゲーションで **Components** を選ぶ。
2. **Public components** タブから `aws.greengrass.crypto.Pkcs11Provider` を選ぶ。
3. コンポーネントページで **Deploy** を選ぶ。
4. **Add to deployment** で改訂する既存デプロイまたは新規デプロイを選び、**Next** に進む。
5. 新規の場合、**Specify target** の **Deployment target** で対象コアデバイスまたはモノグループを選び、**Next** に進む。
6. **Select components** の **Public components** で `aws.greengrass.crypto.Pkcs11Provider` を選び、**Next** に進む。
7. **Configure components** で対象コンポーネントを選び、次の順で設定する。
   1. **Configure component** を選ぶ。
   2. ダイアログの設定更新にあるマージ欄へ、下表の対象機器固有の値を入れる。初期化したトークンのスロット ID とユーザー PIN を指定する。後続のインポート先はここで指定したスロット。
   3. **Confirm** でダイアログを閉じて **Next** に進む。
8. **Configure advanced settings** は既定値のまま **Next** に進む。
9. **Review** で **Deploy** を選ぶ。原典のコンソール手順では最大 1 分かかる場合がある。

コンソールのマージ例と CLI の構成更新に共通する項目は次のとおりです。

| 項目 | 意味 |
| --- | --- |
| `name` | PKCS#11 構成の名前 |
| `library` | Core が `libdl` でロードする PKCS#11 実装ライブラリの絶対パス |
| `slot` | 秘密鍵とデバイス証明書が入るスロット ID。スロットインデックス、スロットラベルとはそれぞれ異なる |
| `userPin` | そのスロットへアクセスするユーザー PIN |

```json
{
  "name": "softhsm_pkcs11",
  "library": "/usr/lib/softhsm/libsofthsm2.so",
  "slot": 1,
  "userPin": "<PKCS11_USER_PIN>"
}
```

AWS CLI では `components` に対象コンポーネントと設定更新を含めたデプロイドキュメントを準備し、[デプロイの作成][deploy] に従って新規作成または既存デプロイを改訂します。下記は原典の部分例です。ドキュメント全体には対象やほかのコンポーネントなどの設定が入り得ます。対象機器の値に置き換え、後のインポート用にスロット ID と PIN を保管します。[本文 pp. 2140–2141](../../../../greengrass-v2-developer-guide.pdf#page=2164)

```json
{
  "components": {
    "aws.greengrass.crypto.Pkcs11Provider": {
      "componentVersion": "2.0.0",
      "configurationUpdate": {
        "merge": "{\"name\":\"softhsm_pkcs11\",\"library\":\"/usr/lib/softhsm/libsofthsm2.so\",\"slot\":1,\"userPin\":\"<PKCS11_USER_PIN>\"}"
      }
    }
  }
}
```

デプロイには数分かかる場合があります。Greengrass サービスの [デプロイステータス][deployment-status] と [Core ログ][logging] でコンポーネントの配布結果を確認します。失敗した場合は対象の各コアを [トラブルシューティング][troubleshooting] します。[本文 p. 2142](../../../../greengrass-v2-developer-guide.pdf#page=2166)

#### ステップ 3　コアデバイスの設定を更新する

Core の設定ファイルは AWS に接続するための秘密鍵と証明書の位置を指定します。HSM へのインポート後に、参照先をファイルパスから PKCS#11 URI に変えます。次は原典の Nucleus 手順と記載例です。[本文 pp. 2142–2145](../../../../greengrass-v2-developer-guide.pdf#page=2166)

1. Core ソフトウェアを停止します。systemd のサービスとして構成した場合の例です。

   ```bash
   sudo systemctl stop greengrass.service
   ```

2. 鍵と証明書のファイル位置を確認します。自動・フリートプロビジョニングでは `/greengrass/v2/privKey.key` と `/greengrass/v2/thingCert.crt`、手動プロビジョニングの既定は `/greengrass/v2/private.pem.key` と `/greengrass/v2/device.pem.crt` です。実際の場所は `/greengrass/v2/config/effectiveConfig.yaml` の `system.privateKeyPath` と `system.certificateFilePath` で確認します。
3. モジュールの手順書に従い、初期化時のスロット ID とユーザー PIN を用いて秘密鍵と証明書を HSM にインポートします。この手順では鍵と証明書に同じオブジェクトラベルとオブジェクト ID を指定し、後の URI 設定に使うラベルを控えます。ID に関する HSM の対応条件は [要件](#要件) を参照してください。
4. 設定ファイルを変更して、両方の参照先に HSM 内のオブジェクトを指定します。
   1. 復旧に備えて設定ファイルをバックアップします。

      ```bash
      sudo cp /greengrass/v2/config/effectiveConfig.yaml ~/ggc-config-backup.yaml
      ```

   2. エディターで設定ファイルを開きます。GNU nano を使う例です。`/greengrass/v2` は実際の Greengrass ルートに読み替えます。

      ```bash
      sudo nano /greengrass/v2/config/effectiveConfig.yaml
      ```

   3. `system.privateKeyPath` に `pkcs11:object=iotdevicekey;type=private` を設定します。`iotdevicekey` はインポート時に使ったラベルに置き換えます。
   4. `system.certificateFilePath` に `pkcs11:object=iotdevicekey;type=cert` を設定します。ここでも同じラベルを使います。

   更新後の `system` の例です。

   ```yaml
   system:
     certificateFilePath: "pkcs11:object=iotdevicekey;type=cert"
     privateKeyPath: "pkcs11:object=iotdevicekey;type=private"
     rootCaPath: "/greengrass/v2/rootCA.pem"
     rootpath: "/greengrass/v2"
     thingName: "MyGreengrassCore"
   ```

5. 更新した `effectiveConfig.yaml` を `Greengrass.jar` の `--init-config` で適用します。`/greengrass/v2` は実際の Greengrass ルートに読み替えます。

   ```bash
   sudo java -Droot="/greengrass/v2" \
     -jar /greengrass/v2/alts/current/distro/lib/Greengrass.jar \
     --start false \
     --init-config /greengrass/v2/config/effectiveConfig.yaml
   ```

6. Core を起動します。systemd でサービスとして構成した場合の例です。[Core ソフトウェアの実行][run-core]

   ```bash
   sudo systemctl start greengrass.service
   ```

7. Core ログで起動とクラウド接続を確認します。Core は鍵と証明書で AWS IoT と AWS IoT Greengrass に接続します。続く INFO は原典が挙げる接続成功時のログ例です。

   ```bash
   sudo tail -f /greengrass/v2/logs/greengrass.log
   ```

   ```text
   2021-12-06T22:47:53.702Z [INFO] (Thread-3)
    com.aws.greengrass.mqttclient.AwsIotMqttClient: Successfully connected to AWS IoT
    Core. {clientId=MyGreengrassCore5, sessionPresent=false}
   ```

8. オプションとして、HSM 内の鍵と証明書で Core が動作することを確認した後、旧ファイルを削除します。パスは実際に使用したファイルに置き換えます。

   ```bash
   sudo rm /greengrass/v2/privKey.key
   sudo rm /greengrass/v2/thingCert.crt
   ```

### PKCS#11 をサポートしないハードウェア

PKCS#11 ライブラリは通常ベンダー提供またはオープンソースです。たとえば TPM 1.2 のような規格準拠機器では既存のオープンソース実装を利用できる場合があります。対応ライブラリがない機器や独自プロバイダーを作る場合について、原典は AWS エンタープライズサポートの担当者への相談を案内しています。[本文 p. 2145](../../../../greengrass-v2-developer-guide.pdf#page=2169)

### 関連情報

原典が挙げる規格は [PKCS #11 Cryptographic Token Interface Usage Guide Version 2.4.0](https://docs.oasis-open.org/pkcs11/pkcs11-ug/v2.40/pkcs11-ug-v2.40.html)、[RFC 7512](https://www.rfc-editor.org/rfc/rfc7512)、[PKCS #1: RSA Encryption Version 1.5（RFC 2313）](https://www.rfc-editor.org/rfc/rfc2313) です。[本文 p. 2145](../../../../greengrass-v2-developer-guide.pdf#page=2169)

## 証明書の交換、無効化、失効

以下は AWS IoT Core に登録した **クライアント証明書** を対象とする運用です。交換は端末が提示する証明書の切り替えです。無効化と失効は IoT Core 上の個々の証明書の状態変更です。有効期限は証明書自体に設定された期限で、`REVOKED` は IoT Core 上の状態を指します。[X.509 クライアント証明書][x509] ｜ [クライアント証明書の管理][manage]

| 操作 | 適用条件と操作の前提 | 再有効化・切り戻し | 接続への影響と出典 |
| --- | --- | --- | --- |
| 交換 | 有効期限前の更新、発行元の変更、侵害後の復旧など。新証明書と対応する秘密鍵を準備し、接続先のアカウント・リージョンで登録して `ACTIVE` にする。必要なモノへの関連付けと IoT ポリシーを用意してから端末の参照先を切り替える | 交換だけでは旧証明書の状態は変わらない。旧証明書が有効期限内で、状態・権限・対応鍵に問題がなく、漏えい等の疑いがない場合に旧構成へ戻す余地がある | 新証明書を使う TLS 接続で結果を確認する。既存セッションの状態からは新証明書の成否を判断できない。再接続や再起動に必要な停止時間は導入構成で確認する。[X.509][x509] ｜ [登録][register] ｜ [モノ・ポリシーの関連付け][attach] ｜ [期限到来時の交換順序][expiring] |
| 無効化（`INACTIVE`） | 一時停止、または計画交換後に旧証明書を停止する場合。対象の登録済み証明書 ID を特定し、状態変更権限で `UpdateCertificate` を実行する | `ACTIVE` へ戻せる。期限、対応鍵、関連付け、ポリシーなどの接続条件は別途満たす | `ACTIVE` から変更すると、その証明書を使用中の全デバイスは数分以内に切断される。非アクティブな証明書では再接続できない。[有効化・無効化][activate] ｜ [UpdateCertificate][update] |
| 失効（`REVOKED`） | 登録済み証明書で不審な活動を検知した場合など、今後の使用を恒久的に止める。対象証明書 ID と影響範囲を確認し、状態変更権限で失効する。AWS 側の状態変更の対象はデバイス証明書 | 再有効化できず、ほかの状態にも戻せない。復旧には別の有効な証明書が必要 | `ACTIVE` だった場合は数分以内にその証明書を使う全デバイスを切断し、その証明書での再接続はできない。[クライアント証明書の失効][revoke] ｜ [UpdateCertificate][update] |

## A9E向け設計補足

### 運用中の A9E で期限前に証明書を交換する架空例

同一アカウント・リージョンで稼働する `a9e-example-01` を想定します。Nucleus がファイルで秘密鍵と証明書を参照し、プライベート CA を継続利用します。期限到来前の保守枠で 1 台ずつ切り替えます。侵害が疑われる場合の恒久的な遮断は、上表の失効手順として扱います。[本文 pp. 474–475](../../../../greengrass-v2-developer-guide.pdf#page=498) ｜ [本文 p. 2133](../../../../greengrass-v2-developer-guide.pdf#page=2157) ｜ [本文 p. 2142](../../../../greengrass-v2-developer-guide.pdf#page=2166) ｜ [期限到来時の交換順序][expiring]

1. **切り替え前**。旧証明書の登録先、証明書 ID・状態・期限、対応するモノと対象デプロイのモノ／グループを確認します。新しい証明書を同じアカウント・リージョンに登録し、同じモノへ関連付け、必要な AWS IoT ポリシーと同じクライアント ID での許可を確認します。用いている場合は、ロールエイリアスに対する `iot:AssumeRoleWithCertificate` も新証明書のポリシーで確認します。新証明書を有効にし、証明書と対応する鍵の配置先、機器への適用方法、保守枠と復旧経路を決めます。[モノ・ポリシーの関連付け][attach] ｜ [トークン交換の認可](iam-token-exchange.md#三つのポリシーを確認する)
2. **切り替え**。保守枠で `system.certificateFilePath` と `system.privateKeyPath` が新しいペアを参照するよう適用し、Core を再接続させます。`iotDataEndpoint`、信頼する AWS サーバーの CA、`greengrassDataPlaneEndpoint: iotdata` は意図した構成になっているか確認します。更新の適用方法は採用した Nucleus と起動方式に従います。[本文 pp. 474–475](../../../../greengrass-v2-developer-guide.pdf#page=498) ｜ [本文 pp. 2142–2145](../../../../greengrass-v2-developer-guide.pdf#page=2166)
3. **切り替え後**。端末の有効設定と `greengrass.log` を見て、新しい構成で Core が起動し MQTT に再接続したことを確かめます。AWS IoT の接続ログを取得済みなら、対象クライアント ID の新規 `Connect` 成功と `principalId` を新証明書 ID と照合します。さらに対象コアのデプロイ結果、利用している MQTT の送受信と、利用している場合は新規のトークン交換やアーティファクト取得を確認します。アーティファクトの取得に失敗した場合は [デプロイ時の切り分け](../components/artifacts.md#失敗時の確認箇所) で証明書から一時認証情報を得る段階と S3 にアクセスする段階を確認します。ログや状態の確認には証明書本体や秘密鍵の出力を要しません。[Core ログ][logging] ｜ [AWS IoT 接続ログ][connection-logs] ｜ [デプロイステータス][deployment-status]
4. **旧証明書の扱い**。確認が通れば旧証明書を `INACTIVE` にし、旧証明書の利用が残っていないことと新構成の稼働を確認してから、対象のモノから旧証明書の関連付けを解除します。確認が通らなければ旧証明書を無効化する前に切り替えを止め、旧構成の継続使用が許容される場合に旧設定へ戻します。[期限到来時の交換順序][expiring] ｜ [UpdateCertificate][update]

```mermaid
flowchart TD
  Prepare["新証明書を登録・有効化<br/>モノ・ポリシーを関連付け"]
  Switch["保守枠で参照先を切り替え<br/>Core を再接続"]
  Check{"新証明書での接続と<br/>必要な機能を確認できたか"}
  Disable["旧証明書を無効化<br/>稼働を再確認して関連付け解除"]
  Hold["旧証明書の無効化を保留<br/>旧構成の使用が許容される場合は復旧"]
  Prepare --> Switch --> Check
  Check -->|確認できた| Disable
  Check -->|確認できない| Hold
```

図　期限前の証明書交換における架空の A9E の判断フロー。このページで作成した図。対象の原典節には再現対象の図がありません。順序の根拠は AWS の [期限到来時の交換手順][expiring] と Greengrass ガイドの [本文 pp. 2142–2145](../../../../greengrass-v2-developer-guide.pdf#page=2166)。

### 資料からは確定できない A9E 固有の条件

- 実機の型番、ABOS と Nucleus の版、ホスト・コンテナの実行境界、サービス名、実行ユーザー、鍵の保存先と権限、再起動や OS 更新・ロールバック後の永続性を確認する必要があります。保守枠で許容できる停止時間と、AWS 接続が切れた場合の現地復旧経路も導入時の判断事項です。[ABOS の構成](../../../a9e/os/abos.md#ホスト-os-とコンテナの役割) ｜ [設定とデータの永続化](../../../a9e/os/persistence.md)
- A9E の製品資料にある NXP SE050 と cloud agent の PKCS#11 鍵ラベルは、それぞれ本体の仕様と cloud agent の設定です。Greengrass での適合性は未検証です。HSM 方式を選ぶには、採用 ABOS・ランタイムでのライブラリのロード、必要 API・鍵の方式と権限、ラベルと ID の解決、鍵・証明書の格納方法、ホストまたはコンテナからのアクセス、および再起動後や更新後の TLS・デプロイ・必要なコンポーネントの動作を確認する必要があります。[A9E 本体仕様](../../../a9e/hardware/specifications.md) ｜ [cloud agent の設定](../../../a9e/software/application-design.md) ｜ [原典の HSM 要件](#要件)

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[configure]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-greengrass-core-v2.html
[hardware]: https://docs.aws.amazon.com/greengrass/v2/developerguide/hardware-security.html
[lite]: https://github.com/aws-greengrass/aws-greengrass-lite/blob/main/docs/PKCS11_SUPPORT.md
[own-ca]: https://docs.aws.amazon.com/iot/latest/developerguide/device-certs-your-own.html
[install-manual]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manual-installation.html
[install-custom]: https://docs.aws.amazon.com/greengrass/v2/developerguide/custom-provisioning.html
[deploy]: https://docs.aws.amazon.com/greengrass/v2/developerguide/create-deployments.html
[deployment-status]: https://docs.aws.amazon.com/greengrass/v2/developerguide/check-deployment-status.html
[logging]: https://docs.aws.amazon.com/greengrass/v2/developerguide/monitor-logs.html
[troubleshooting]: https://docs.aws.amazon.com/greengrass/v2/developerguide/troubleshooting.html
[run-core]: https://docs.aws.amazon.com/greengrass/v2/developerguide/run-greengrass-core-v2.html
[x509]: https://docs.aws.amazon.com/iot/latest/developerguide/x509-client-certs.html
[manage]: https://docs.aws.amazon.com/iot/latest/developerguide/manage-device-cert.html
[register]: https://docs.aws.amazon.com/iot/latest/developerguide/register-device-cert.html
[register-manual]: https://docs.aws.amazon.com/iot/latest/developerguide/manual-cert-registration.html
[attach]: https://docs.aws.amazon.com/iot/latest/developerguide/attach-to-cert.html
[activate]: https://docs.aws.amazon.com/iot/latest/developerguide/activate-or-deactivate-device-cert.html
[revoke]: https://docs.aws.amazon.com/iot/latest/developerguide/revoke-ca-cert.html
[update]: https://docs.aws.amazon.com/iot/latest/apireference/API_UpdateCertificate.html
[expiring]: https://docs.aws.amazon.com/iot-device-defender/latest/devguide/audit-chk-device-cert-approaching-expiration.html
[connection-logs]: https://docs.aws.amazon.com/iot/latest/developerguide/cwl-format.html
