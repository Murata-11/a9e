# Greengrass V2 の Nucleus とコンポーネントの更新・保守

## 原典と収録範囲

原典は同梱の『AWS IoT Greengrass デベロッパーガイド、バージョン 2』です。PDF ページはファイルの先頭を 1 として数えます。

| 原典の章・節 | 印刷ページと収録範囲 | PDF ページ |
| --- | --- | --- |
| AWS IoT Greengrass コアデバイスのセットアップ › AWS IoT Greengrass Core ソフトウェア (OTA) を更新する | pp. 476–480。p. 476 中段の OTA 見出しから、p. 480 冒頭の「OTA 更新の実行」末尾まで。更新動作の表は pp. 478–479 にまたがる。 | [500–504][p476] |
| コンポーネント › AWS IoT Greengrass コンポーネントをデバイスにデプロイする › デプロイ／デプロイオプション | pp. 1547–1549。「デプロイ」の通知・延期は p. 1547、「デプロイオプション」は p. 1547 下部に始まり、コンポーネントとデプロイポリシーは p. 1548 まで続く。停止・ロールアウト・ジョブタイムアウト、S3 の重要事項、トピック一覧は p. 1549 の「デプロイの作成」直前まで。 | [1571–1573][p1547] |
| 同章 › デプロイの作成 › AWS CLI 手順 5 | 補足 pp. 1555–1558。手順 5 の見出しから p. 1558 冒頭の `deployment.json` の例の末尾まで。 | [1579–1582][p1555] |
| Greengrass nucleus、他のコンポーネント、および AWS IoT Core と通信する › コンポーネントライフサイクルの操作 | 補足 pp. 1821–1824。「SubscribeToComponentUpdates」から「DeferComponentUpdate」の応答まで。 | [1845–1848][p1821] |

印刷 pp. 476–480 と pp. 1547–1549 の上記対象部分には、構成図・フロー図・状態遷移図はありません。pp. 478–479 にある 3 列 4 行の表は下に収録しました。表の脚注はありません。対象の OTA・デプロイオプション本文に独立したコマンドや設定例はありません。補足の CLI 手順 5 にある設定例は既存ページを参照します。

原典の著作権表示は Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. AWS 公開文書に基づく改編は [CC BY-SA 4.0][cc]、AWS 文書内のコードは [MIT-0][mit] です。AWS 原典の日本語の語順と改行を整え、ページをまたぐ表の行を結合し、重複する説明をリンクで補いました。根拠の節を付けて IPC と版条件の補足を加え、A9E 向けの例と図を作成しました。[AWS Site Terms（License and Site Access）][terms] ｜ [OTA の公開版][ota] ｜ [デプロイオプションの公開版][options] ｜ [デプロイの作成の公開版][create] ｜ [IPC の公開版][ipc]

## AWS IoT Greengrass Core ソフトウェア (OTA) を更新する

印刷 [p. 476][p476]。Core ソフトウェアは Greengrass Nucleus とその他のオプションコンポーネントで構成されます。これらをデバイスにデプロイして、ソフトウェアをネットワーク経由で更新（OTA）できます。OTA は Core ソフトウェアの組み込み機能です。セキュリティ上の脆弱性の修正、安定性の問題への対処、新機能や改善機能の配布に使います。

原典のトピックは [要件](#要件)、[コアデバイスの考慮事項](#コアデバイスの考慮事項)、[Greengrass nucleus の更新動作](#greengrass-nucleus-の更新動作)、[OTA 更新の実行](#ota-更新の実行) の順です。

### 要件

印刷 [p. 477][p477]。OTA で Core ソフトウェアを更新するには、次の条件を満たします。

1. コアデバイスが AWS クラウドに接続し、デプロイを受信できること。
2. コアデバイスが正しく設定され、AWS IoT Core と AWS IoT Greengrass に対する認証用の証明書とキーでプロビジョニングされていること。
3. Core ソフトウェアをシステムサービスとして設定し、そのサービスとして実行していること。`Greengrass.jar` を直接実行する構成では OTA 更新は機能しません。[Greengrass nucleus をシステムサービスとして設定する](../core-device/service-and-persistence.md#greengrass-nucleus-をシステムサービスとして設定する)

### コアデバイスの考慮事項

印刷 [pp. 477–478][p477]。Core ソフトウェアの OTA を始める前に、対象コアと接続中のクライアントに対する次の影響を確認します。

- Greengrass Nucleus が停止します。
- コア上で実行中のすべてのコンポーネントが停止します。ローカルリソースへの書き込みを正しく終了できないと、リソースが不整合な状態で残る可能性があります。使用中のリソースの後処理が終わるまで IPC で更新延期を求められます。[更新通知・待機・延期](#更新通知待機延期)
- Nucleus の停止中、コアは AWS クラウドとローカルデバイスの両方との接続を失い、クライアントデバイスのメッセージをルーティングしません。
- 長寿命 Lambda をコンポーネントとして実行している場合は、動的な状態が失われ、保留中の作業はすべて破棄されます。

Nucleus の版変更後は Core ソフトウェアが全コンポーネントを含めて再起動し、変更を適用します。原典は自動更新に伴う予期しない再起動にも注意を促しています。コア OS の再起動の要否は、個別の [ブートストラップのライフサイクル](../components/recipe-lifecycle.md#コンポーネントライフサイクル) で確認します。停止中に失ったクラウド接続とクライアント接続は、再起動後にそれぞれ確認します。復旧までの時間や再接続の手順は、ネットワークとクライアント実装で確認します。初めからオフラインだったコアへの配布は次回の Greengrass 接続時に届きます（「デプロイ」、印刷 [p. 1547][p1547]）。[オフライン端末への配布と再接続](../deployment/offline-devices.md#デプロイ)

### Greengrass nucleus の更新動作

印刷 [pp. 477–479][p477]。Greengrass はデプロイしたコンポーネントの依存先ごとに、サポートされる最新版をインストールします。グループに新しいデバイスを追加するか、そのデバイスを対象にするデプロイを更新すると、AWS 提供のパブリックコンポーネントの新しいパッチ版が自動配布される場合があります。Nucleus のパッチ適用時期を制御するには、依存関係で暗黙に解決させる代わりに、デプロイ設定に Nucleus の特定版を直接含めます。[レシピの依存関係](../components/versions-and-platforms.md#バージョンと依存関係の指定)

**重要（p. 478）** Core ソフトウェアは、Nucleus の版を更新するか、ブートストラップのライフサイクルステップを持つコンポーネントを含むデプロイでは、障害処理ポリシーを無視します。Nucleus の更新が失敗したコアは以前の設定にロールバックします。`DO_NOTHING` を設定していてもロールバックし、コアを動作可能な状態に保ちます。[一般の障害処理とブートストラップの例外](../deployment/failure-and-recovery.md#デプロイの作成の手順-5)

原典の更新動作表（印刷 [pp. 478–479][p478]）。第 1 行のデプロイ設定は p. 479 の冒頭まで続きます。

| アクション | Deployment configuration | nucleus の更新動作 |
| --- | --- | --- |
| 既存のデプロイを改訂せず、対象のモノグループに新しいデバイスを追加 | Nucleus の直接指定なし。AWS 提供コンポーネントを少なくとも 1 つ直接含めるか、AWS 提供コンポーネントまたは Nucleus に依存するカスタムコンポーネントを含める。 | 新しいデバイスに、全コンポーネントの依存関係を満たす Nucleus の最新パッチ版をインストールする。既存デバイスのインストール済みの版は更新しない。 |
| 既存のデプロイを改訂せず、対象のモノグループに新しいデバイスを追加 | Nucleus の特定版を直接含める。 | 新しいデバイスに指定版をインストールする。既存デバイスのインストール済みの版は更新しない。 |
| 新規デプロイを作成するか、既存デプロイを改訂 | Nucleus の直接指定なし。AWS 提供コンポーネントを少なくとも 1 つ直接含めるか、AWS 提供コンポーネントまたは Nucleus に依存するカスタムコンポーネントを含める。 | 対象グループへ新たに追加するデバイスも含め、すべての対象に全コンポーネントの依存関係を満たす Nucleus の最新パッチ版をインストールする。 |
| 新規デプロイを作成するか、既存デプロイを改訂 | Nucleus の特定版を直接含める。 | 対象グループへ新たに追加するデバイスも含め、すべての対象に指定版をインストールする。 |

**版の制約（関連節）** 稼働中の版と候補版を確認します。新しいマイナー版が必要なのに直接指定がない場合は `UNAUTHORIZED_NUCLEUS_MINOR_VERSION_UPDATE` が発生し得ます。既存版で要求を満たせる場合はその版を明示します。新しいマイナー版が必要な場合はデプロイにその Nucleus 版を含め、特定マイナー版に依存する AWS 提供コンポーネントも対応版に更新します。複数ターゲットの版指定とレシピの依存範囲も照合します。「コアデバイスデプロイの問題」、印刷 [p. 2522][p2522]、「リクエストエラー」、印刷 [p. 2546][p2546]。[配布先と依存関係の解決](../deployment/targets.md#コンポーネント依存の解決)

版固有の症状は、[Nucleus v2.12.3 でデプロイが変わらない場合](troubleshooting.md#nucleus-v2123-でデプロイが変わらない)（印刷 pp. 2513–2515）と、[v2.14.0 の既定 systemd テンプレートの問題](troubleshooting.md#nucleus-v2140-の-systemd-テンプレート)（印刷 p. 2515）を参照してください。

### OTA 更新の実行

印刷 [p. 480][p480]。インストールする版の `aws.greengrass.Nucleus` を含むデプロイを作成します。既存ターゲットを改訂する場合は、継続利用するコンポーネントと設定を確認します。[デプロイの作成][create] ｜ [展開の改訂](../deployment/failure-and-recovery.md#展開の改訂)

## デプロイオプション

「デプロイ」（印刷 [p. 1547][p1547]）では継続配布を定義しています。オンラインの対象はデプロイを受け取り、オフラインの対象は次に接続したときに受け取ります。既存の対象グループへ加えたコアには、そのグループの最新デプロイが送られます。各モノまたはモノグループの有効なデプロイは一度に 1 件で、新しいリビジョンが以前のリビジョンに代わります。既定ではコアが配布の適用前に各コンポーネントへ通知し、コンポーネントは電池残量が少ない場合や中断できない処理の実行中などに延期できます。作成時の設定で通知を省略できます。[オフラインとリビジョンの扱い](../deployment/offline-devices.md#デプロイ) ｜ [延期チュートリアルの導入（印刷 pp. 485–486）][p485]

「デプロイオプション」（印刷 [pp. 1547–1549][p1547]）では、更新を受け取るデバイスとその配布方法を次の順で設定します。

1. **AWS IoT Greengrass コンポーネント（pp. 1547–1548）**。対象のコア上にインストールして実行するソフトウェアモジュールを定義します。サポート対象のプラットフォームでのみ配布されるため、複数プラットフォームが混在するグループを対象にできます。Greengrass はカスタムおよび AWS 提供コンポーネントの依存先を特定し、併せてデプロイします。[コンポーネントの開発][develop] ｜ [AWS 提供コンポーネント][provided]

   コンポーネントごとに版と設定更新を定義します。対象にすでにあるコンポーネントは既存設定、初回は既定設定に変更を適用します。設定値を既定値に戻すリセットと、新しい値を加えるマージを指定できます。異なるターゲットのデプロイが互換性のある版を指定した場合、デプロイの作成タイムスタンプ順に設定を適用します。[コンポーネント設定の更新][config]

   **重要（p. 1548）** 依存先ごとにサポートされる最新版が解決され、新しいデバイスの所属追加やデプロイの更新に伴って AWS 提供のパブリックコンポーネントのパッチ版が自動配布される場合があります。Nucleus などの自動更新に伴う予期しない再起動を避けるには、必要な版をデプロイに直接指定します。[Greengrass nucleus の更新動作](#greengrass-nucleus-の更新動作)
2. **デプロイポリシー（p. 1548）**。安全に適用できる時点と失敗時の処理を設定します。コンポーネントから更新可能と報告されるまで待つか、適用に失敗したコアを以前の設定へ戻すかを指定できます。[更新通知・待機・延期](#更新通知待機延期) ｜ [失敗時のポリシー](../deployment/failure-and-recovery.md#デプロイの作成の手順-5)
3. **設定を停止（p. 1548 末尾–p. 1549）**。定義した基準に達するとデプロイを停止し、失敗として扱います。例えば、指定した最小数のデバイスが配布を受信した後、適用に失敗した割合が閾値に達した場合に停止できます。[中止条件](../deployment/rollout-policies.md#中止条件)
4. **ロールアウト設定（p. 1549）**。対象への配布速度を定義し、最小と最大のレートの範囲で指数的に速度を上げられます。[展開速度](../deployment/rollout-policies.md#展開速度)
5. **タイムアウト設定（p. 1549）**。デバイスごとにデプロイの適用に使える最大時間を定義します。指定時間を超えるとそのデバイスでの適用が失敗します。[実行中のタイムアウト](../deployment/rollout-policies.md#実行中のタイムアウト)

**重要（p. 1549）** カスタムコンポーネントのアーティファクトを S3 に置くと、Core ソフトウェアが配布時に AWS クラウドからダウンロードします。コアデバイスのロールは既定では S3 バケットにアクセスできないため、該当バケットからのダウンロード権限をロールに付けます。[コアデバイスの取得権限](../components/artifacts.md#コアデバイスの取得権限)

原典のトピックは [デプロイの作成][create]、[サブデプロイを作成する](../deployment/targets.md#サブデプロイを作成する)、[展開の改訂](../deployment/failure-and-recovery.md#展開の改訂)、[デプロイをキャンセルする](../deployment/failure-and-recovery.md#デプロイをキャンセルする)、[デプロイのステータスを確認する](../deployment/offline-devices.md#デプロイのステータスを確認する) の順です。

### 更新通知・待機・延期

印刷 [pp. 1555–1558][p1555]「デプロイの作成」の AWS CLI 手順 5 では、任意の `deploymentPolicies` の中に `componentUpdatePolicy` を指定します。リソースの後処理や再起動前の重要な処理に時間が必要なコンポーネントは、次の選択肢で制御します。

| 設定 | 適用条件・動作 | 既定値・単位 |
| --- | --- | --- |
| `action: NOTIFY_COMPONENTS` | 停止・更新の前に各コンポーネントへ通知し、準備の報告を待つ。コンポーネントは `SubscribeToComponentUpdates` で購読できる。 | `action` は任意。既定値は `NOTIFY_COMPONENTS`。 |
| `action: SKIP_NOTIFY_COMPONENTS` | 更新前の通知も準備完了の待機も行わない。 | 通知を省略する場合に指定。 |
| `timeoutInSeconds` | 通知を受けた各コンポーネントが `DeferComponentUpdate` で応答できる時間。無応答のまま期限に達すればコアはデプロイを進める。 | 60 秒。型は整数、任意指定。 |
| `recheckAfterMs` | 更新前通知に対する `DeferComponentUpdate` のリクエストで指定する延期時間。正の値なら待機後に別の `PreComponentUpdateEvent` が送られ、`0` なら更新準備完了を通知する。 | 0 ミリ秒。 |

通知を使う場合は、クラウドデプロイで通知を有効にし、コンポーネントでイベント・エラー・ストリーム終了のハンドラーを用意します。購読要求に引数はありません。`messages` は `ComponentUpdatePolicyEvents` のストリームです。任意の更新前イベント `preUpdateEvent`（`PreComponentUpdateEvent`）には `deploymentId` と Nucleus の再起動要否を示す `isGgcRestarting` があり、任意の更新後イベント `postUpdateEvent`（`PostComponentUpdateEvent`）には `deploymentId` が入ります。**更新後イベントは Greengrass Nucleus v2.7.0 以降**が要件です。採用中の Nucleus 版で利用可否を確認します。ローカルデプロイは更新前通知を行いません。保存版の Nucleus Lite の互換性表では、購読と延期の両操作が利用不可です。[コンポーネントライフサイクルの操作、印刷 pp. 1821–1824][p1821] ｜ [Lite の IPC 可用性、印刷 p. 17](../fundamentals/runtime-selection.md#greengrass-nucleus-lite-の現在の制限事項)

応答には更新前イベントの `deploymentId` を使います。原典では任意の `message` を延期対象のコンポーネント名とし、既定値を要求元のコンポーネント名としています。操作のレスポンスには情報がありません。延期のチュートリアルでは低電池時に 30 秒（30,000 ミリ秒）を指定しています。[IPC の公開版][ipc] ｜ [延期のチュートリアル][defer]

設定検証の `configurationValidationPolicy.timeoutInSeconds` は既定 **30 秒**で、無応答ならデプロイを続行し、無効と報告すれば失敗します。通知に応答する時間、延期してから再通知する時間、設定検証の応答時間、IoT ジョブの適用期限は別の設定です。原典の設定例は通知待機 30 秒、設定検証 60 秒、障害処理 `ROLLBACK` を指定しています。[原典の完全な JSON 例と障害処理](../deployment/failure-and-recovery.md#デプロイの作成の手順-5) ｜ [通知ポリシー API][policy] ｜ [ジョブの実行期限](../deployment/rollout-policies.md#実行中のタイムアウト)

## A9E向け設計補足

### 運用中の 1 台で更新を確認する例

センサー記録を続ける架空の A9E `A9E-Pilot-01` を専用の先行モノグループに所属させます。Nucleus を `2.18.3` から `2.18.4` に更新し、`com.example.A9ECollector` は `1.2.0` を維持する想定です。以下は期待する観測値です。Nucleus が稼働中の実機で得た結果ではありません。

| 確認項目 | 更新前 | 更新後 |
| --- | --- | --- |
| バージョンと依存関係 | 稼働中の Nucleus `2.18.3`、収集コンポーネント `1.2.0`。対象グループと重複するほかのデプロイを確認し、維持するコンポーネントの依存範囲が Nucleus の対象版を許容することを確認。 | Nucleus `2.18.4`、収集コンポーネント `1.2.0` と収集コンポーネントの `RUNNING` を照合。インストール済み一覧では `componentName`、`componentVersion`、`lifecycleState`、`lastReportedTimestamp` を確認。 |
| サービスと接続 | 採用した監督方式で Core が稼働し、クラウドとクライアントに接続。収集データが保存されていることを確認。 | Core の再起動後にサービスの稼働、AWS 側への更新後の状態報告、ローカルクライアントの再接続とメッセージ中継、収集データへの書き込み再開をそれぞれ確認。 |
| 配布状態 | 旧 `deploymentId` と対象 `targetArn`、端末での成功状態 `SUCCEEDED` を基準として控える。改訂では既存の必要なコンポーネントを維持し、Nucleus `2.18.4` を明示する。 | 新しい `deploymentId` と同じ端末の `coreDeviceExecutionStatus` がグループ配布の `SUCCEEDED` に達したことを確認。モノ単体を対象にする場合の成功状態は `COMPLETED`。待機や失敗時は配布状態とログを照合する。 |

確認用の記載例です。`systemctl` の行は実行環境で AWS の systemd サービスを採用している場合に使います。AWS CLI の 2 行はオペレーター側の参照例です。クラウドの一覧では、更新後に端末から報告された時刻を照合します。[Linux のサービス状態の確認（印刷 p. 455）](../core-device/service-and-persistence.md#nucleus-をシステムサービスとして設定する-linux) ｜ [コンポーネント状態（印刷 pp. 1625–1626）](status-and-events.md#コアデバイスのコンポーネントステータスを確認する)

```bash
sudo systemctl status greengrass.service
aws greengrassv2 list-installed-components --core-device-thing-name A9E-Pilot-01 --topology-filter ALL
aws greengrassv2 list-effective-deployments --core-device-thing-name A9E-Pilot-01
```

停止前に収集ファイルを閉じる必要があるときは `NOTIFY_COMPONENTS` と IPC による延期を利用し、後処理が終わったら準備完了を返す設計にします。無応答では待機が満了して適用が始まるため、停止ライフサイクルの終了処理と保守時間帯も設計します。先行 1 台の版・稼働・端末別配布結果を確認してから配布範囲を広げます。失敗した場合は、ブートストラップのロールバック後に戻った版とサービス状態を確認し、同じ配布 ID の失敗詳細と Core ログを突き合わせます。[障害時の確認と再配布](../deployment/failure-and-recovery.md#配布前配布中配布後の判断例) ｜ [Greengrass のログ](logging-and-monitoring.md) ｜ [コアデバイスのコンポーネントステータスを確認する](status-and-events.md#コアデバイスのコンポーネントステータスを確認する) ｜ [デバイスへのデプロイのステータスを確認する](../deployment/offline-devices.md#デバイスへのデプロイのステータスを確認する)

```mermaid
flowchart TD
    Before["現行版・稼働状態・旧配布を照合"] --> Deploy["先行 1 台の対象配布に Nucleus の版を指定"]
    Deploy --> Notify["更新通知・必要に応じて後処理と延期"]
    Notify --> Apply["更新適用・Core 再起動"]
    Apply --> Result{"対象端末の配布結果"}
    Result -->|"適用成功"| Check["新しい版・サービスを確認<br/>クラウドとローカルの接続を確認"]
    Result -->|"失敗"| Recover["戻った版・サービス状態を確認<br/>配布の失敗詳細を確認"]
```

A9E 向けの独自補足図です。判断根拠は「コアデバイスの考慮事項」「Greengrass nucleus の更新動作」（印刷 [pp. 477–479][p477]）、「デプロイ」（[p. 1547][p1547]）、「デプロイの作成」の手順 5（[pp. 1555–1558][p1555]）と「デプロイのステータスを確認する」（印刷 [pp. 1576–1580](../deployment/offline-devices.md#デプロイのステータスを確認する)）です。通知待機中とデプロイ進行中は端末結果を追跡します。

### ABOS で別途確認する条件

- 標準 ABOS ホストのサービス管理は OpenRC が前提です。採用環境で Nucleus のサービス起動、正常停止、後処理、起動監督、OTA 時の再起動が成立するかを確認します。ホストでの OpenRC 登録やコンテナの自動起動だけで AWS の OTA 前提を満たすかは対象資料から確定できません。[サービス起動と設定の永続化](../core-device/service-and-persistence.md#標準-abos-の-a9e-で試作から運用へ進む例)
- Greengrass の起動ルート、設定、証明書・キーの配置と、収集データの保存先は採用した ABOS 構成で確認します。Greengrass のブートストラップによる設定ロールバックと、ABOS の SWUpdate・コンテナのロールバックでは、復元対象と永続領域が異なります。更新後に読めるデータの版や保持条件も個別に確認します。[ABOS のユーザーデータ保存先](../../../a9e/os/persistence.md#ユーザーデータの保存先) ｜ [Greengrass と ABOS の復旧範囲](../deployment/failure-and-recovery.md#greengrass-と-abos-の復旧範囲)

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[p476]: ../../../../greengrass-v2-developer-guide.pdf#page=500
[p477]: ../../../../greengrass-v2-developer-guide.pdf#page=501
[p478]: ../../../../greengrass-v2-developer-guide.pdf#page=502
[p480]: ../../../../greengrass-v2-developer-guide.pdf#page=504
[p485]: ../../../../greengrass-v2-developer-guide.pdf#page=509
[p1547]: ../../../../greengrass-v2-developer-guide.pdf#page=1571
[p1555]: ../../../../greengrass-v2-developer-guide.pdf#page=1579
[p1821]: ../../../../greengrass-v2-developer-guide.pdf#page=1845
[p2522]: ../../../../greengrass-v2-developer-guide.pdf#page=2546
[p2546]: ../../../../greengrass-v2-developer-guide.pdf#page=2570
[ota]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-greengrass-core-v2.html
[options]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-deployments.html#deployment-options
[create]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
[develop]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-greengrass-components.html
[provided]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/public-components.html
[config]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-component-configurations.html
[ipc]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/ipc-component-lifecycle.html
[defer]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-component-defer-updates.html
[policy]: https://docs.aws.amazon.com/greengrass/v2/APIReference/API_DeploymentComponentUpdatePolicy.html
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
