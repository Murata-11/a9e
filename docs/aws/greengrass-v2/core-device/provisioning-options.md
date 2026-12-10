# Greengrass V2 のプロビジョニング方式を選ぶ

## 原典との対応

章は「AWS IoT Greengrass コアデバイスのセットアップ」です。ページ番号は本文に印刷された番号です。リンクは該当する PDF ページを開きます。

| 原典の節 | 本文ページ | このページ |
| --- | --- | --- |
| AWS IoT Greengrass Core ソフトウェアをインストール | [282–284](../../../../greengrass-v2-developer-guide.pdf#page=306)、[285 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=309)のトピック一覧末尾まで | [インストールの概要](#インストールの概要) |
| 自動リソースプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする | [285](../../../../greengrass-v2-developer-guide.pdf#page=309)、[286 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=310)のトピック一覧末尾まで | [自動プロビジョニング](#自動プロビジョニング) |
| 手動リソースプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする | [301](../../../../greengrass-v2-developer-guide.pdf#page=325)の節見出し以降、[302 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=326)のトピック一覧末尾まで | [手動プロビジョニング](#手動プロビジョニング) |
| AWS IoT フリートプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする | [340](../../../../greengrass-v2-developer-guide.pdf#page=364)の節見出し以降、[341](../../../../greengrass-v2-developer-guide.pdf#page=365)、[342 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=366)の前提条件まで | [フリートプロビジョニング](#フリートプロビジョニング) |
| カスタムリソースプロビジョニングを使用して AWS IoT Greengrass Core ソフトウェアをインストールする | [388](../../../../greengrass-v2-developer-guide.pdf#page=412)の節見出し以降、[389 冒頭](../../../../greengrass-v2-developer-guide.pdf#page=413)の前提条件まで | [カスタムプロビジョニング](#カスタムプロビジョニング) |

出典は AWS の『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の日本語 PDF と対応する公開版です。Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. 日本語 PDF と英語公開版を照合し、訳文の語順を整えた独自の日本語と Markdown に改編しました。原典に対応する説明に加え、比較表、追加資料への参照、A9E の判断フローと架空例を追記しました。AWS 公開文書に基づく改編部分は CC BY-SA 4.0 で提供します。AWS 公開文書内のコードは MIT-0 の対象です。このページで参照する引数名や設定項目名は識別子です。[AWS 公開版][install] ｜ [AWS Site Terms](https://aws.amazon.com/terms/) ｜ [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ｜ [MIT-0](https://spdx.org/licenses/MIT-0.html)

## インストールの概要

AWS IoT Greengrass は AWS の機能をエッジに拡張します。エッジデバイスは生成したデータに基づいてアクションを実行し、管理、分析、耐久性のあるストレージには AWS クラウドを使用します。エッジデバイスに Core ソフトウェアをインストールすると、AWS IoT Greengrass と AWS クラウドを利用できます。

> [!IMPORTANT]
> ダウンロードとインストールの前に、コアデバイスが AWS IoT Greengrass Core ソフトウェア v2.0 をインストールして実行するための[要件][requirements]を満たすことを確認します。

付属のインストーラーでデバイスを Greengrass コアデバイスとして設定します。実行時にルートフォルダーや AWS リージョンなどを指定できます。必要な AWS IoT・IAM リソースをインストーラーに作成させることや、カスタムコンポーネントの開発に使用するデバイスへローカル開発ツールをデプロイすることも選べます。

AWS クラウドに接続して稼働するには、次のリソースを使います。

- **AWS IoT のモノ**。IoT のモノとしてデバイスを登録すると、デバイスはデジタル証明書を使って AWS に認証でき、AWS IoT および AWS IoT Greengrass と通信できます。[デバイス認証と認可](../security/device-identity.md)
- **AWS IoT モノのグループ（任意）**。コアデバイスのフリートを管理します。コンポーネントは個別のデバイスにもグループにもデプロイできます。デバイスをグループに加えると、そのグループのコンポーネントをデバイスにデプロイできます。[デバイスへのデプロイ][deploy]
- **IAM ロール**。コアデバイスは AWS IoT Core の認証情報プロバイダーを通じて IAM ロールを使い、AWS サービスの呼び出しを認可します。このロールで AWS IoT とのやり取り、Amazon CloudWatch Logs へのログ送信、Amazon S3 からのカスタムコンポーネントのアーティファクトのダウンロードが可能になります。[コアデバイスの認可](../security/iam-token-exchange.md)
- **AWS IoT ロールエイリアス**。コアデバイスはエイリアスで使用する IAM ロールを識別します。エイリアスが参照するロールを変更しても、デバイス側の設定を維持できます。[AWS サービスへの直接呼び出しの認可][role-alias]

原典は次の順にインストール方式を案内しています（本文 pp. 283–284）。

1. **クイックインストール（自動）**。最少の手順でコアを準備する方式です。必要な AWS IoT・IAM リソースをインストーラーが作成するため、AWS アカウント内の作成に使う AWS 認証情報をインストーラーに渡します。ファイアウォールやネットワークプロキシの背後でのインストールには使えません。その場合は手動方式を検討します。[自動方式の詳細][automatic]
2. **手動インストール**。AWS リソースを利用者が用意する場合や、ファイアウォールまたはプロキシの背後でインストールする場合に選びます。利用者が AWS IoT・IAM リソースを作成するため、インストーラーへの AWS リソース作成権限の付与は不要です。ポート 443 での接続やネットワークプロキシ経由の接続を設定できます。秘密鍵と証明書を HSM、TPM、その他の暗号化要素に保管して Core ソフトウェアから利用する構成も選べます。[手動方式の詳細][manual]
3. **AWS IoT フリートプロビジョニング**。同等のデバイスをフリートとして展開したり、車両やスマートホーム機器のように製造後に顧客が有効化したりする場合に、テンプレートから AWS リソースを作成します。デバイスはクレーム証明書で認証してプロビジョニングを行い、通常運用時の AWS クラウド接続に使用する X.509 クライアント証明書などを取得します。クレーム証明書は製造時にハードウェアに埋め込むかフラッシュに書き込めます。同じクレーム証明書と鍵を複数のデバイスのプロビジョニングに使うことができ、ポート 443 やネットワークプロキシでの接続も設定できます。[フリート方式の詳細][fleet]
4. **カスタムプロビジョニング**。独自の X.509 クライアント証明書を発行する場合やプロビジョニングを細かく制御する場合は、必要な AWS リソースを準備するカスタム Java アプリケーションを作成できます。Greengrass は、アプリケーションと Core ソフトウェアのインストーラーが情報を交換するための実装可能なインターフェイスを提供します。[カスタム方式の詳細][custom]

AWS IoT Greengrass は Core ソフトウェアを実行する[コンテナ化された環境][docker]も提供します。Docker コンテナで Greengrass を実行する場合は Dockerfile を使用します。

**原典のトピック順**（本文 pp. 284–285）: [自動](#自動プロビジョニング) → [手動](#手動プロビジョニング) → [フリート](#フリートプロビジョニング) → [カスタム](#カスタムプロビジョニング) → [インストーラー引数][installer-args]。

## 自動プロビジョニング

本文 p. 285 の冒頭では、Core ソフトウェアに含まれるインストーラーが、コアの動作に必要な AWS IoT のモノ、モノのグループ、IAM ロール、AWS IoT ロールエイリアスを準備できると説明しています。ローカル開発ツールもデプロイできるため、同じデバイスでカスタムコンポーネントを開発・テストできます。リソースのプロビジョニングとデプロイの作成には、インストーラーが使用できる AWS 認証情報が必要です。

デバイスに AWS 認証情報を渡せない場合は、コアの稼働に必要な AWS リソースを別途プロビジョニングできます。そのコアへの開発ツールのデプロイも可能です。インストーラー実行時にデバイスへ与える権限を減らせます。[手動方式の詳細][manual]

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが Core ソフトウェア v2.0 のインストールと実行の[要件][requirements]を満たしていることを確認します。

> [!NOTE]
> 非 root ユーザーでのインストールと実行は、[非 root コアデバイスの設定][non-root]を参照します。

**原典のトピック順**（本文 pp. 285–286）: デバイス環境のセットアップ → デバイスへの AWS 認証情報の提供 → Core ソフトウェアのダウンロード → インストール。[自動方式の詳細][automatic]

## 手動プロビジョニング

本文 pp. 301–302 の冒頭では、付属のインストーラーでコアを設定する前に、デバイスが使用する AWS IoT・IAM リソースを作成できると説明しています。手動で用意した場合、インストーラーに AWS 認証情報を渡す必要はありません。

ポート 443 で AWS に接続するか、ネットワークプロキシを利用するようにデバイスを設定できます。ファイアウォールやネットワークプロキシの背後にコアを設置する場合などに必要になる設定です。[ポートとプロキシ](../security/connectivity.md)

PKCS#11 経由で HSM を使う構成では、秘密鍵と証明書ファイルを安全に保管し、ソフトウェアでの露出や複製を防ぎます。保管先には HSM、TPM、その他の暗号化要素を利用できます。この機能は Linux デバイスに限られます。[ハードウェアセキュリティ統合](../security/certificate-management.md#ハードウェアセキュリティ統合)

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが Core ソフトウェア v2.0 のインストールと実行の[要件][requirements]を満たしていることを確認します。

**原典のトピック順**（本文 p. 302）: AWS IoT エンドポイントの取得 → IoT のモノの作成 → モノの証明書の作成 → モノの証明書の設定 → トークン交換ロールの作成 → デバイスへの証明書のダウンロード → デバイス環境のセットアップ → Core ソフトウェアのダウンロード → インストール。[手動方式の詳細][manual]

## フリートプロビジョニング

本文 pp. 340–342 の冒頭では、Greengrass nucleus コンポーネント v2.4.0 以降を対象としています。AWS IoT は、デバイスが初めて接続した際に X.509 デバイス証明書と秘密鍵を生成し、安全にデバイスに配信するように設定できます。AWS IoT は Amazon ルート認証局（CA）により署名されたクライアント証明書を提供します。プロビジョニングするコアのモノのグループ、モノのタイプ、アクセス許可も設定できます。AWS IoT がデバイスごとにどうプロビジョニングするかはテンプレートで定義し、生成するモノ、ポリシー、証明書の各リソースを指定します。[プロビジョニングテンプレート][templates]

Greengrass の AWS IoT フリートプロビジョニングプラグインは、AWS IoT フリートプロビジョニングで作成したリソースを利用して Core ソフトウェアをインストールできるようにします。プラグインはクレーム方式を使います。デバイスはクレーム証明書とそれに対応する秘密鍵で、通常運用に使う固有の X.509 デバイス証明書と秘密鍵を取得します。製造時の組み込みにより、顧客が後でデバイスをオンラインにして有効化できます。複数台に同じクレーム証明書と秘密鍵を使用できます。[クレームによるプロビジョニング][claim]

> [!NOTE]
> Nucleus のフリートプロビジョニングプラグインは、秘密鍵と証明書ファイルの HSM 保管に対応していません。Nucleus で HSM を使う場合は手動プロビジョニングを選びます。Nucleus Lite v2.5.0 以降は、ネイティブのフリートプロビジョニングで TPM をサポートします（本文 p. 341）。

AWS アカウント側で、AWS IoT がコアデバイスのプロビジョニングに使用するリソースを先に準備します。準備するものには、プロビジョニングテンプレート、クレーム証明書、トークン交換 IAM ロールが含まれます。一度作成したこれらのリソースは、フリート内の複数のコアデバイスに再利用できます。[フリート方式の AWS 側設定][fleet-setup]

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが Core ソフトウェア v2.0 のインストールと実行の[要件][requirements]を満たしていることを確認します。

**原典のトピック順**（本文 p. 341）: 前提条件 → AWS IoT エンドポイントの取得 → デバイスへの証明書のダウンロード → デバイス環境のセットアップ → Core ソフトウェアのダウンロード → フリートプロビジョニングプラグインのダウンロード → Core ソフトウェアのインストール → コアデバイスの AWS IoT フリートプロビジョニングの設定 → フリートプロビジョニングプラグインの設定 → プラグインの変更ログ。[フリート方式の詳細][fleet]

**前提条件**（本文 p. 342 冒頭）。フリートプロビジョニングを事前に設定します。この手順を一度完了すれば、任意の数のデバイスでフリート方式のインストールを行えます。[フリート方式の AWS 側設定][fleet-setup]

## カスタムプロビジョニング

本文 pp. 388–389 の冒頭では、Greengrass nucleus コンポーネント v2.4.0 以降を対象としています。Core ソフトウェアのインストーラーは、必要な AWS リソースをプロビジョニングするカスタムプラグイン向けの Java インターフェイスを提供します。独自の X.509 クライアント証明書を使ったり、他の方式がサポートしない複雑なプロビジョニング手順を実行したりできます。[独自のクライアント証明書][own-certs]

インストール時に実行するプラグインは JAR ファイルにしてインストーラーに渡します。インストーラーがプラグインを実行し、プラグインがコアデバイスの AWS リソースを定義するプロビジョニング設定を返した後、インストーラーがその情報でデバイス上の Core ソフトウェアを設定します。[カスタム方式とプラグイン開発][custom]

> [!IMPORTANT]
> ダウンロード前に、コアデバイスが Core ソフトウェア v2.0 のインストールと実行の[要件][requirements]を満たしていることを確認します。

**原典のトピック順**（本文 p. 389）: 前提条件 → デバイス環境のセットアップ → Core ソフトウェアのダウンロード → Core ソフトウェアのインストール → カスタムプロビジョニングプラグインの開発。[カスタム方式の詳細][custom]

**前提条件**（本文 p. 389 冒頭）。`DeviceIdentityInterface` を実装したプラグインの JAR が必要です。プラグインはシステム設定と nucleus 設定パラメーターの値を返します。プラグインが返さない値は、インストール時の設定ファイルで提供します。[カスタム方式の詳細][custom]

## 4 方式の比較

AWS アカウントの設定を変更する権限、初回接続に使うデバイスの認証情報、登録後にデバイスが使う権限をそれぞれ確認します。比較表の入力と再利用の補足は、各方式の冒頭に加え、以下の詳細資料に基づきます。

| 方式 | 適用場面 | 必要な権限と入力 | 既存リソースの扱い | 登録主体 |
| --- | --- | --- | --- | --- |
| 自動 | 最少の手順で対応環境のコアをセットアップ。プロキシやファイアウォールの背後は手動を検討 | リソースを作成する AWS 認証情報。開発ツールを付ける場合はデプロイ作成権限も必要。リージョン、モノ名、必要に応じてグループやポリシー、ロール、エイリアスの名前を指定 | 指定したモノ、モノのグループ、IoT ポリシー、IAM ロール、ロールエイリアスを探索し、不足分を作成。既存グループの有効なデプロイは追加したコアに適用される。モノの再利用と既存証明書の引き継ぎは別に扱う。[本文 pp. 297–298](../../../../greengrass-v2-developer-guide.pdf#page=321) | デバイス上のインストーラーが、渡された AWS 認証情報で準備 |
| 手動 | 事前登録済みリソースを採用。443／プロキシを必要とする設置、対応する Linux 上での HSM／TPM 利用 | 管理者側に必要な IoT・IAM の作成・関連付け権限。インストーラーの入力はモノ名、IoT データ／認証情報エンドポイント、証明書・鍵・ルート CA の参照、ロールエイリアスなど。インストーラーへの AWS 認証情報の提供は不要 | 管理者が必要なリソースを準備・照合し、既存の登録と証明書・ポリシーの関連、ロールエイリアスの参照を確認して使う。[本文 pp. 301–302](../../../../greengrass-v2-developer-guide.pdf#page=325) ｜ [手動方式の詳細][manual] | AWS 側の作業者が登録し、デバイス上のインストーラーが設定済みリソースを利用 |
| フリート | 類似機器の量産や、設置後の初回オンライン時の登録 | 管理者がテンプレート、クレーム証明書とポリシー、AWS IoT が引き受けるプロビジョニングロール、運用時のトークン交換 IAM ロールなどを準備。Nucleus のプラグイン側はクレーム証明書と鍵、ルート CA、IoT エンドポイント、テンプレート名と必要なパラメーター、ロールエイリアスを設定。クレーム用ポリシーで初回登録の操作を許可 | テンプレート、クレーム、トークン交換ロールを複数台に再利用。既存グループや IoT ポリシーをテンプレートから参照可能。既存のモノの属性やグループなどの扱いはテンプレートの `OverrideSettings` を確認。通常運用の証明書・鍵は個体別。[事前設定][fleet-setup] ｜ [プラグイン設定][fleet-config] ｜ [テンプレート][templates] | デバイスがクレームで初回登録を要求し、AWS IoT がテンプレートに従って処理 |
| カスタム | 独自の証明書発行や台帳照合など、他方式で扱えない登録処理をインストール時に組み込む | Nucleus では `DeviceIdentityInterface` を実装する JAR、プラグイン設定と戻り値、戻り値にない項目の設定ファイルが必要。AWS API を使う場合の認証経路と権限はプラグインまたは委託先の実装で定める | 既存の証明書やモノ、ロールを参照する条件と、新規作成・重複検知・再試行時の扱いを実装で定義。[本文 pp. 388–389](../../../../greengrass-v2-developer-guide.pdf#page=412) ｜ [プラグイン開発][custom] | 自組織のプラグインが登録処理を担い、インストーラーが返された設定を反映 |

## ランタイム・OS・鍵保管の適用条件

次は方式の比較に使う AWS の互換性情報です。本文 pp. 9–10 の表と各方式の冒頭、鍵保管の節を照合しています。

- **Nucleus（Java）**。互換性表の Linux と Windows では 4 方式が候補です。フリートとカスタムの章が記載する Nucleus の最小バージョンは v2.4.0 です。手動方式の PKCS#11 ハードウェア統合は Linux 上で Nucleus v2.5.3 以降が必要です。Nucleus のフリートプラグインでは HSM 保管を利用できません。[インストールの互換性表](../fundamentals/runtime-selection.md#インストール) ｜ [ハードウェア統合](../security/certificate-management.md#ハードウェアセキュリティ統合)
- **Nucleus Lite（C）**。互換性表の Lite は Linux で自動方式が非対応、手動・フリート・カスタムが対応です。該当する Lite の配布物・バージョンが提供する方式を確認します。Java のカスタムプラグインとフリートプラグインの手順は Nucleus のものです。Lite のネイティブなフリート方式では v2.5.0 以降で TPM を利用でき、Lite の PKCS#11 構成では対応する OpenSSL プロバイダーを使います。[インストールの互換性表](../fundamentals/runtime-selection.md#インストール) ｜ [Lite のコンポーネント資料][lite] ｜ [Lite の TPM 設定][lite-tpm]

A9E での方式の採用は、型番、ABOS 版、実行場所、起動方式、鍵保管先を決めてから判断します。ABOS ホストの標準的なサービス管理には OpenRC が使われます。Lite のホスト直接導入は、AWS が示す systemd 条件を満たす根拠が得られるまで保留です。コンテナの場合も、Java または Lite の実行要件、起動・再起動の管理、機器からの鍵へのアクセスと保持領域を採用構成で確認します。A9E のセキュアエレメントを Greengrass が使用できるかは、対象機器、対応ライブラリやプロバイダー、暗号方式、アクセス権に依存します。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [ABOS の構成](../../../a9e/os/abos.md#abos-の構成) ｜ [鍵保管の要件](../security/certificate-management.md#要件)

## A9E向け設計補足

### 方式を選ぶ判断フロー

独自 CA を使う場合でも、事前に発行・登録して運用できるなら手動方式を検討できます。カスタム方式を選ぶ基準は、独自の登録処理をインストール時に組み込む必要があるかです。フローは本ページ用に作成しました。

```mermaid
flowchart TD
    start["ランタイム、OS、通信経路、鍵保管要件を確認"] --> compatible{"実行要件と対応方式を確認できたか"}
    compatible -->|いいえ| hold["採用を保留して実行条件を照合"]
    compatible -->|はい| hsm{"Nucleus で HSM 保管が必須か"}
    hsm -->|はい| manual["手動方式"]
    hsm -->|いいえ| customRequired{"導入時に独自の登録処理が必要か"}
    customRequired -->|はい| custom["対応するカスタム方式"]
    customRequired -->|いいえ| fleetRequired{"多数の同種機器を初回接続時に登録するか"}
    fleetRequired -->|はい| fleet["対応するフリート方式"]
    fleetRequired -->|いいえ| quick{"自動対応環境で直結でき、AWS 認証情報を渡せるか"}
    quick -->|はい| auto["自動方式"]
    quick -->|いいえ| manual
```

判定根拠は、AWS のインストール導入部（本文 pp. 282–284）と、Nucleus の HSM 制約および Lite の TPM 対応の注記（本文 p. 341）です。HSM 必須で独自処理や未対応の制約もある場合は、手動で事前登録できるかを照合し、全条件を満たす構成が確定するまで採用を保留します。フリートとカスタムの候補も、対象ランタイム・ネットワーク・鍵保管の条件を満たす場合に採用します。

### 架空例 1 — 社内ネットワークに A9E を 1 台導入

ファイアウォールの内側に設置する 1 台が承認済みプロキシを使う想定です。管理担当がモノ、個体用証明書と IoT ポリシー、トークン交換ロールとエイリアスを準備し、設置担当はリソース作成権限を持たず Core を設定します。自動に必要な接続条件とインストーラーへの権限委譲を満たせないため、手動方式を選びます。根拠は本文 pp. 283、301–302 です。実際のプロキシのプロトコル、接続先と CA の信頼設定、ABOS での起動方式と鍵の保持場所は個別に確認します。[手動方式][manual] ｜ [通信条件](../security/connectivity.md) ｜ [単台登録の A9E 詳細ページは未作成（Issue #40）](https://github.com/Murata-11/a9e/issues/40)

### 架空例 2 — 同一構成の A9E を量産して設置先で初回登録

初回オンライン時に各個体を同じテンプレートで登録する想定です。製造側が個体 ID と対応するモノ名を決め、登録を許可する個体を台帳で管理します。導入した機器はクレームを使って登録し、通常運用には個体別の証明書と鍵を使うため、フリート方式を選びます。根拠は本文 pp. 284、340–342 です。製造時のクレームの安全な組み込みと鍵保管、出荷先からの初回通信、台帳と登録時のパラメーター照合、再登録・クレームの無効化条件は別途確定します。A9E 上で TPM 保管を必須とする場合は対応する Lite と TPM の組み合わせを確認し、Nucleus のフリートプラグインで HSM 保管が必要になる構成は手動の事前登録を再検討します。[フリート方式][fleet] ｜ [A9E の量産手段](../../../a9e/other/mass-production.md) ｜ [フリート登録の A9E 詳細ページは未作成（Issue #41）](https://github.com/Murata-11/a9e/issues/41)

## 詳細文書

| 方式 | 現存する詳細資料 | リポジトリでの続き |
| --- | --- | --- |
| 自動 | [AWS 手順][automatic]・[インストーラー引数][installer-args] | A9E の単台登録ページは未作成。[Issue #40](https://github.com/Murata-11/a9e/issues/40) |
| 手動 | [AWS 手順][manual]・[デバイス認証と認可](../security/device-identity.md)・[IAM ロールとトークン交換](../security/iam-token-exchange.md) | A9E の単台登録ページは未作成。[Issue #40](https://github.com/Murata-11/a9e/issues/40) |
| フリート | [AWS 手順][fleet]・[共通リソースの作成][fleet-setup]・[プラグイン設定][fleet-config] | A9E のフリート登録ページは未作成。[Issue #41](https://github.com/Murata-11/a9e/issues/41) |
| カスタム | [AWS 手順とプラグイン開発][custom]・[証明書の保管と発行元](../security/certificate-management.md#保管方式と発行元の選択) | A9E 専用のカスタム方式の詳細ページは未作成。 |

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[install]: https://docs.aws.amazon.com/greengrass/v2/developerguide/install-greengrass-core-v2.html
[requirements]: https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-requirements
[deploy]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manage-deployments.html
[role-alias]: https://docs.aws.amazon.com/iot/latest/developerguide/authorizing-direct-aws.html
[automatic]: https://docs.aws.amazon.com/greengrass/v2/developerguide/quick-installation.html
[manual]: https://docs.aws.amazon.com/greengrass/v2/developerguide/manual-installation.html
[fleet]: https://docs.aws.amazon.com/greengrass/v2/developerguide/fleet-provisioning.html
[custom]: https://docs.aws.amazon.com/greengrass/v2/developerguide/custom-provisioning.html
[docker]: https://docs.aws.amazon.com/greengrass/v2/developerguide/run-greengrass-docker.html
[installer-args]: https://docs.aws.amazon.com/greengrass/v2/developerguide/configure-installer.html
[non-root]: https://docs.aws.amazon.com/greengrass/v2/developerguide/setup-greengrass-non-root.html
[templates]: https://docs.aws.amazon.com/iot/latest/developerguide/provision-template.html
[claim]: https://docs.aws.amazon.com/iot/latest/developerguide/provision-wo-cert.html#claim-based
[fleet-setup]: https://docs.aws.amazon.com/greengrass/v2/developerguide/fleet-provisioning-setup.html
[fleet-config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/fleet-provisioning-configuration.html
[own-certs]: https://docs.aws.amazon.com/iot/latest/developerguide/device-certs-your-own.html
[lite]: https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-lite-component.html
[lite-tpm]: https://docs.aws.amazon.com/greengrass/v2/developerguide/gg-lite-with-tpm-tutorial.html
