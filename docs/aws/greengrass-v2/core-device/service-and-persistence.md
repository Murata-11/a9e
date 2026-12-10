# Greengrass V2 のサービス起動と設定の永続化

Java 版 Greengrass nucleus の Linux 起動方式を選び、A9E 上で設定・認証用ファイル・コンポーネントのデータをどこに保存するかを判断するためのページです。[ランタイムの選定](../fundamentals/runtime-selection.md) ｜ [A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md)

## 原典との対応

AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』の章「AWS IoT Greengrass コアデバイスのセットアップ」を参照します。本文ページは印刷番号です。実行節は指定の pp. 410–413 から p. 414 冒頭の成功メッセージまで続きます。サービス設定節の共通部分は p. 454 に始まり、Linux 小節は pp. 455–456 の Windows 見出し直前で終わります。

| 原典の見出し・段落・注意・例 | 本文ページ | PDF ページ | 収録先 |
| --- | --- | --- | --- |
| AWS IoT Greengrass Core ソフトウェアを実行する。導入の 2 段落、Windows の重要事項、トピック一覧 | 410–411 | [434–435][p410] | [実行の概要とトピック](#aws-iot-greengrass-core-ソフトウェアを実行する) |
| AWS IoT Greengrass Core ソフトウェアがシステムサービスとして実行されているかどうかを確認する。インストーラーの引数・成功出力、既設端末の確認手順、Linux/Unix のコマンド・出力・見つからない場合の案内、Windows CMD と PowerShell のコマンド・出力 | 411–412 | [435–436][p411] | [サービスとして登録済みか確認する](#サービスとして登録済みか確認する) |
| AWS IoT Greengrass Core ソフトウェアをシステムサービスとして実行する。サービスマネージャーの説明と Linux/Unix・CMD・PowerShell の起動例 | 413 | [437][p413] | [登録済みのサービスを起動する](#登録済みのサービスを起動する) |
| システムサービスなしで AWS IoT Greengrass Core ソフトウェアを実行する。Linux での条件、端末セッションの制約、ルートフォルダの置換、起動コマンド・成功出力 | 413–414 冒頭 | [437][p413]–[438][p414] | [サービスなしで起動する](#サービスなしで起動する) |
| AWS IoT Greengrass Core ソフトウェアを設定する › Greengrass nucleus をシステムサービスとして設定する。サービスを要する 4 つの用途、Windows の重要事項、Linux・Windows のトピック一覧 | 454–455 冒頭 | [478–479][p454] | [サービスを必要とする用途](#greengrass-nucleus-をシステムサービスとして設定する) |
| 同 › nucleus をシステムサービスとして設定する (Linux)。init の種類、インストーラーによる構成、手動 unit の全項目、設定後に使う 5 コマンド | 455–456 前半 | [479][p455]–[480][p456] | [Linux の設定と操作](#nucleus-をシステムサービスとして設定する-linux) |

対象は p. 410 の実行見出し以降、p. 414 の Docker 見出し直前までと、p. 454 のサービス設定見出し以降、p. 456 の Windows 設定見出し直前までです。該当範囲の紙面には、見出し、本文、箇条書き、重要事項、コード・出力の枠があり、原典表と構成図・フロー図・状態遷移図はありません。確認根拠は [実行節の紙面][p410] と [サービス設定節の紙面][p454] です。

出典は Amazon Web Services, Inc. and/or its affiliates（Copyright © 2026）の上記 PDF と対応する AWS 公開版です。AWS 公開文書に基づく改編部分は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、掲載する AWS のコマンドと unit 例は [MIT-0](https://spdx.org/licenses/MIT-0.html) に従います。説明、注意事項、出力例のフィールド表は独自の日本語で構成し、章節の対応、比較、A9E の判断例を追加しました。コマンドと unit は原典の字下げを Markdown 用に調整しました。出力例の版ごとの表示差は該当箇所に記載します。[AWS 公開版の実行節][run] ｜ [AWS 公開版の設定節][configure] ｜ [AWS Site Terms](https://aws.amazon.com/terms/)

## AWS IoT Greengrass Core ソフトウェアを実行する

インストール後に Core ソフトウェアを起動すると、デバイスを AWS IoT Greengrass に接続できます。インストール時に systemd のサービスとして設定する選択肢があります。その場合、インストーラーが Core をその場で起動し、以降のデバイス起動時にも実行されるよう設定します。[本文 p. 410][p410] ｜ [インストール方式の選定](provisioning-options.md)

> **重要（p. 410）**
>
> Windows コアデバイスでは Core ソフトウェアをシステムサービスとして設定する必要があります。

本文 p. 411 のトピックは [サービスとして登録済みか確認する](#サービスとして登録済みか確認する)、[登録済みのサービスを起動する](#登録済みのサービスを起動する)、[サービスなしで起動する](#サービスなしで起動する) の順です。

### サービスとして登録済みか確認する

インストール時に `--setup-system-service true` を指定します。この自動設定に Linux では systemd が必要です。インストーラーは Core を起動し、ブート時の起動を設定します。サービス設定に成功したときの出力は `Successfully set up Nucleus as a system service` です。既設端末でインストーラー出力を参照できない場合は、サービスマネージャーで状態を調べます。[本文 pp. 411–412][p411]

**Linux/Unix（systemd）**

```sh
sudo systemctl status greengrass.service
```

サービスとして登録され、稼働中の端末に対する原典の出力例です。紙面の出力をフィールドごとに表にしました。

| 表示される情報 | 原典例での内容 |
| --- | --- |
| サービス名・説明 | `greengrass.service`、`Greengrass Core` |
| Loaded | `loaded`、`/etc/systemd/system/greengrass.service`、`enabled`、`vendor preset: disabled` |
| Active | `active (running)`。例の起動時刻は `Thu 2021-02-11 01:33:44 UTC`、経過表示は `4 days ago` |
| Main PID | `16107 (sh)` |
| CGroup | `/system.slice/greengrass.service` |
| CGroup のプロセス | PID `16107` は `/bin/sh /greengrass/v2/alts/current/distro/bin/loader`。PID `16111` は `java -Dlog.store=FILE -Droot=/greengrass/v2 -jar /greengrass/v2/alts/current/distro/lib/Greengrass...` |

PDF では先頭記号が `#`、CGroup 配下が `##` で表示されます。公開版では先頭が丸印、配下はツリー記号です。Java 行は両方の例で末尾が省略されています。実機での PID、時刻、パス、列の表示は環境によって異なります。`enabled` はブート時の有効化、`active (running)` は照会時点の稼働を示します。`systemctl` または `greengrass.service` が見つからない場合、原典は AWS の systemd サービスとしてインストールされていないケースとして [ローダー実行](#サービスなしで起動する) を案内しています。別の init で独自に登録したサービスの有無は、その init で確認します。[本文 pp. 411–412][p411] ｜ [AWS 公開版][run]

**Windows CMD**

```cmd
sc query greengrass
```

サービスとして登録され稼働中の例は、`SERVICE_NAME` が `greengrass`、`TYPE` が `10 WIN32_OWN_PROCESS`、`STATE` が `4 RUNNING` です。状態に `STOPPABLE, NOT_PAUSABLE, ACCEPTS_SHUTDOWN` が付き、`WIN32_EXIT_CODE` と `SERVICE_EXIT_CODE` は各 `0 (0x0)`、`CHECKPOINT` と `WAIT_HINT` は各 `0x0` です。[本文 p. 412](../../../../greengrass-v2-developer-guide.pdf#page=436)

**Windows PowerShell**

```powershell
Get-Service greengrass
```

サービスとして登録され稼働中の例は、`Status` が `Running`、`Name` と `DisplayName` が各 `greengrass` です。[本文 p. 412](../../../../greengrass-v2-developer-guide.pdf#page=436)

### 登録済みのサービスを起動する

サービスとしてインストール済みなら、OS のサービスマネージャーで起動、停止、管理を行えます。p. 413 の起動コマンドは Linux/Unix（systemd）が `sudo systemctl start greengrass.service`、Windows CMD が `sc start greengrass`、PowerShell が `Start-Service greengrass` です。Linux での停止・状態確認と自動起動設定は [Linux の設定と操作](#nucleus-をシステムサービスとして設定する-linux) を参照してください。[本文 p. 413][p413]

### サービスなしで起動する

Linux コアデバイスで Core をシステムサービスとしてインストールしていない場合は、ローダーで起動できます。原典の置換案内には `/greengrass/v2` と `C:\greengrass\v2` が併記されています。この手順のコマンドは Linux 用なので、`/greengrass/v2` を使用中の Greengrass ルートに読み替えます。Windows では p. 410 のサービス必須条件が適用されます。端末から実行する場合は、稼働を継続する間そのセッションを開いたままにします。

```sh
sudo /greengrass/v2/alts/current/distro/bin/loader
```

正常起動時の出力は `Launched Nucleus successfully.` です。専用の停止・状態照会コマンドはこの小節にはありません。継続中の状態確認と停止の方法は [Linux の起動方式を比較する](#linux-の起動方式を比較する) を参照してください。[本文 pp. 413–414][p413]

## Greengrass nucleus をシステムサービスとして設定する

原典 p. 454 は、次の用途にデバイスの init によるシステムサービスの設定を求めています。

1. デバイスのブート時に Core を立ち上げる。多数の端末を持つフリートの運用に向きます。
2. プラグインコンポーネントをインストールして実行する。一部の AWS 提供コンポーネントはこの型で、nucleus と直接やり取りします。[コンポーネントタイプ][types]
3. コアデバイス上の Core ソフトウェアに OTA（over-the-air）更新を適用する。[Core の OTA 更新][ota]
4. デプロイでコンポーネントが新しいバージョンになるか、特定の設定パラメータが更新されたとき、コンポーネントが Core またはコアデバイスを再起動できるようにする。[ブートストラップのライフサイクル][bootstrap]

> **重要（p. 454）**
>
> Windows コアデバイスでは Core ソフトウェアをシステムサービスとして設定する必要があります。

原典のトピックは [Linux](#nucleus-をシステムサービスとして設定する-linux)、[Windows（本文 p. 456 開始）][p456] の順です。

### nucleus をシステムサービスとして設定する (Linux)

Linux の初期化方式には原典に挙がる initd、systemd、SystemV などがあります。インストーラーに `--setup-system-service true` を渡す方法は systemd 用です。インストール時にサービスを起動し、次回以降のブートで起動するように設定します。サービスは手動でも構成できます。原典の systemd unit 例は次のとおりです。[本文 p. 455][p455]

```ini
[Unit]
Description=Greengrass Core

[Service]
Type=simple
PIDFile=/greengrass/v2/alts/loader.pid
RemainAfterExit=no
Restart=on-failure
RestartSec=10
ExecStart=/bin/sh /greengrass/v2/alts/current/distro/bin/loader

[Install]
WantedBy=multi-user.target
```

ここでの `RestartSec=10` は障害による再起動までの待機 10 秒です。`PIDFile` は例に記載されるファイルの指定です。systemd はその指定だけで PID ファイルを作成しません。`Type=simple` では通常、`ExecStart` のプロセスをメインプロセスとして扱い、起動要求の成功だけでは Java プロセスの初期化完了は分かりません。`RemainAfterExit=no` は主プロセス終了後も稼働とみなす設定を行わず、`WantedBy=multi-user.target` は有効化時の依存先です。原典の unit 値は変えず、状態を解釈するための説明を添えています。[systemd.service の仕様][systemd-service] ｜ [systemd.unit の仕様][systemd-unit]

サービス設定後の操作は、原典の掲載順で以下のとおりです。ブート時の設定と今回の起動・停止はそれぞれ独立した操作です。

| 操作 | コマンド | 本文ページ |
| --- | --- | ---: |
| サービスの状態を確認 | `sudo systemctl status greengrass.service` | [455][p455] |
| ブート時に nucleus を起動するよう有効化 | `sudo systemctl enable greengrass.service` | [455][p455] |
| ブート時の nucleus 起動を無効化 | `sudo systemctl disable greengrass.service` | [456][p456] |
| Core ソフトウェアを起動 | `sudo systemctl start greengrass.service` | [456][p456] |
| Core ソフトウェアを停止 | `sudo systemctl stop greengrass.service` | [456][p456] |

## A9E向け設計補足

### Linux の起動方式を比較する

| 判断項目 | systemd サービス | サービスなしでローダー実行 |
| --- | --- | --- |
| 適用条件 | 起動対象の Linux 実行環境で systemd がサービスを管理できる。インストーラーの自動構成、または手動での unit 設定を使う | Java 版 Nucleus を動かせる Linux で Greengrass のシステムサービスを設定していない。インストール済みの Greengrass ルートとローダー、実行権限が必要 |
| 起動 | インストーラーが起動、または `sudo systemctl start greengrass.service`。自動起動は登録と有効化を確認 | `sudo /greengrass/v2/alts/current/distro/bin/loader`。端末から起動した場合はセッションを維持 |
| 停止 | `sudo systemctl stop greengrass.service` | **補足**。v2.18.4 の Linux ローダーは自身が受けた `SIGTERM` を Java 子プロセスに中継して終了を待つ。停止権限を持つ監督プロセスから対象のローダー PID を特定して `SIGTERM` を送る設計とし、子プロセスも終了することを確認する。採用版でのシグナル処理は未確認 |
| 状態確認 | `sudo systemctl status greengrass.service`。稼働中の例は `active (running)` | 起動時は `Launched Nucleus successfully.`。**補足**。稼働中は監督側のプロセス表示（例として `ps`）で同じルートのローダーと Java プロセスを確認し、ログで初期化や接続を確かめる |
| 制約 | ブート起動、プラグイン、Core の OTA、デプロイに伴う再起動を求める場合はサービス設定が必要。systemd のコマンドは systemd の管理下で使用する | 原典がサービスを求める 4 用途を要件に含まない、対話的な起動確認に適する。ブート時の起動・監視や再起動を設計する場合は別途起動方式を選ぶ |

ローダーの停止方法は AWS 公開実装 v2.18.4 を参照した補足で、対象節の例は端末セッションを維持して起動するところまでです。プロセスの稼働確認に加え、接続確認が必要な場合はログも参照します。[実行節 pp. 410–414][p410] ｜ [設定節 pp. 454–456][p454] ｜ [v2.18.4 のローダー実装][loader-code] ｜ [Greengrass のログ][logs]

### 設定・証明書・コンポーネントデータの保存先

Greengrass のルート（原典例は `/greengrass/v2`）は実行ファイルや状態を参照する基準です。ABOS 上での保持は、そのパスが実際にどの領域に書き込まれるかで決まります。ホスト rootfs の通常の変更は OverlayFS の RAM 上位層に入り、再起動前に eMMC へ反映するか永続媒体に置く必要があります。運用機には SWUpdate で配置し、次回の OS 更新で引き継ぐ rootfs ファイルは保持設定を判断します。`POST` は更新の最後に旧ファイルをコピーするため、同じ更新で新しい内容に置き換える場合は更新を分けます。[OverlayFS と開発時の永続化](../../../a9e/os/persistence.md#persist_file-で開発時の変更を保存する) ｜ [更新時の保持](../../../a9e/os/persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する)

| 対象 | Greengrass 側の場所と意味 | 再起動・電源断後の保持条件 | ABOS 更新後の保持条件 | A9E での確認点（未確認） |
| --- | --- | --- | --- | --- |
| 設定 | `--init-config` に渡す初期設定と、実行中のルート配下 `config/` を区別する。v2.18.4 の実装では `config.tlog` が設定のトランザクションログ、`effectiveConfig.yaml` が有効設定の YAML 出力。サービス定義やコンテナ起動設定は OS 側にある | 同じ実行ルートと設定状態を保持し、同じパスを参照して起動する。ブート時の起動が必要ならサービス登録やコンテナ起動設定も保存 | 永続データ領域から同じパスを参照するか、新しい rootfs へ必要なファイルを引き継ぐ。起動定義、ランタイム、UID/GID、マウントも更新後に整合させる | 採用版の実ファイル、設定の書き込み先、起動時に参照するルートとマウント順、デプロイ設定の反映、ロールバック時の互換性 |
| デバイス証明書・秘密鍵・ルート CA | `system.certificateFilePath`、`system.privateKeyPath`、`system.rootCaPath` を参照。ファイルの命名・位置は登録方式や設定で変わる。HSM を採用する場合は、対応する鍵・証明書をトークン、プロバイダー、参照設定で利用 | ファイルなら端末ごとの証明書と対応する鍵、ルート CA と参照先を永続化。HSM なら同じトークンのオブジェクトと起動環境からのアクセスを維持 | 更新後も同じ端末の有効な組み合わせと設定を参照できるようにする。ロールバックで古い失効済みの組に戻らないかも確認 | 実パスまたはトークン、所有者・権限、マウント、更新や復元時の鍵の露出防止、証明書の更新とロールバックの整合 |
| コンポーネントのデータ | `{work:path}` はコンポーネントの作業ディレクトリ（Nucleus v2.0.4 以降）。v2.18.4 の既定構成ではルート配下の `work/<コンポーネント名>`。アプリケーションが別のパスに書く場合は、その書き込み先を確認する | 必要な状態を永続媒体に書き込み、再起動後も同じコンポーネントと権限からアクセスできるようにする | ABOS のユーザーデータ領域への配置または明示マウントを検討する。デプロイ、アプリの更新・削除、ABOS の更新・ロールバックで使うデータの寿命を別々に決める | 実際の書き込み先、マウント、UID/GID、容量、データ形式の互換性、書き込み中の停止・電源断からの復旧 |

設定の見方と実装の根拠は [AWS の実効設定の確認方法][effective-config] と [Nucleus v2.18.4 の設定ファイル実装][kernel-code] です。証明書の格納例は [既存コアの証明書の位置](../security/certificate-management.md#ステップ-3コアデバイスの設定を更新する)（本文 pp. 2142–2145）を参照してください。作業ディレクトリは [レシピの work:path][recipe-work] と [v2.18.4 のルート配下のパス定義][root-path-code]、[コンポーネント別のディレクトリ実装][paths-code] を参照してください。

ABOS では `/var/app/volumes` に置いたデータは SWUpdate 中・更新後に保持され、ロールバックでも更新前の状態には戻りません。`/var/app/rollback/volumes` に置いたデータは更新中・更新後に保持され、コンテナをロールバックすると以前の状態に戻ります。起動設定、書き込み先、コンテナから見えるパスの対応づけは ABOS 側の構成作業です。Greengrass のサービス登録がこれらの領域への配置を行うことは、対象節の手順に含まれません。[ABOS のユーザーデータ保存先](../../../a9e/os/persistence.md#ユーザーデータの保存先) ｜ [コンテナの起動設定と実行時データ](../../../a9e/software/container-files.md#起動設定と実行時データの保存先)

### 標準 ABOS の A9E で試作から運用へ進む例

標準 ABOS の A9E 1 台で、Java 版 Nucleus とセンサーデータを記録するコンポーネントを検討する想定です。

1. **試作**。AWS の Linux ローダー方式（本文 pp. 413–414）を、対応する Java と依存関係を満たす環境での対話的な起動確認の候補にします。サービスが必要な 4 用途を試作の要件に含めるなら、先にサービス管理方式を選びます。
2. **運用時の自動起動**。標準 ABOS ホストのマニュアルは OpenRC の `rc-service` と `rc-update` で状態確認・起動停止・ブート起動を管理しています。既存の SSH 例では OpenRC のブート登録を eMMC に保存します。Greengrass は採用環境で実際の init を確認し、systemd が動作する場合は AWS の systemd 手順を候補にします。標準ホスト上の OpenRC 用サービス定義、停止時のシグナル中継、Core OTA とデプロイ時再起動は未確認です。Podman を選ぶ場合は ABOS の起動設定、コンテナ内の監督とログ、ホスト側ボリュームを確認します。コンテナが自動起動するという条件だけでは AWS の Greengrass システムサービス要件を満たすかは未確認です。[製品マニュアル §3.7.4.6、pp. 200–201][abos-openrc] ｜ [SSH の自動起動（§6.14、p. 521）](../../../a9e/os/ssh.md#ssh-サーバーを自動起動する) ｜ [ABOS のコンテナ起動設定（§6.9.4）](../../../a9e/software/containers.md#起動設定)
3. **保存先**。ロールバックしても残したいセンサー記録には `/var/app/volumes` から明示的に割り当てる場所を候補にします。アプリのバージョンと揃えて戻す必要がある設定は `/var/app/rollback/volumes` を候補にし、Greengrass の設定と鍵が旧版・新版のどちらでも参照できるかを確かめます。実行ルート、証明書・鍵の配置、コンポーネントのデータパス、アクセス権、ABOS 更新・ロールバック後の結果は未確認です。[ABOS の永続化（§3.3.5、pp. 114–116、§6.2、pp. 360–365、§6.5、pp. 382–383）](../../../a9e/os/persistence.md)

```mermaid
flowchart TD
    A["Java 版 Nucleus を動かす環境を確認"] --> B{"ブート起動・プラグイン・Core OTA・<br/>デプロイに伴う再起動が必要か"}
    B -->|"はい"| C["対象の init でサービス構成を確認"]
    B -->|"いいえ・対話的な試作"| D["Linux のローダー起動を候補にする"]
    C --> E{"実行環境に systemd があるか"}
    E -->|"はい"| F["AWS の systemd 手順を候補にする"]
    E -->|"いいえ"| G["採用するサービス管理と対応機能を確認"]
    D --> H["設定・証明書と鍵・データの実パスを確認"]
    F --> H
    G --> H
    H --> I["ABOS の再起動・更新・ロールバックごとに保持条件を確認"]
```

A9E 向けの設計補足図です。AWS の判断根拠は本文 pp. 410–414 と pp. 454–456、ABOS の判断根拠は製品マニュアル §3.3.5、§3.7.4.6、§6.2、§6.5 です。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[p410]: ../../../../greengrass-v2-developer-guide.pdf#page=434
[p411]: ../../../../greengrass-v2-developer-guide.pdf#page=435
[p413]: ../../../../greengrass-v2-developer-guide.pdf#page=437
[p414]: ../../../../greengrass-v2-developer-guide.pdf#page=438
[p454]: ../../../../greengrass-v2-developer-guide.pdf#page=478
[p455]: ../../../../greengrass-v2-developer-guide.pdf#page=479
[p456]: ../../../../greengrass-v2-developer-guide.pdf#page=480
[abos-openrc]: ../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=200
[run]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/run-greengrass-core-v2.html
[configure]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/configure-greengrass-core-v2.html#configure-system-service
[types]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-components.html#component-types
[ota]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/update-greengrass-core-v2.html
[bootstrap]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html#recipe-lifecycle-bootstrap
[systemd-service]: https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
[systemd-unit]: https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
[loader-code]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/scripts/loader#L44-L50
[kernel-code]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/src/main/java/com/aws/greengrass/lifecyclemanager/Kernel.java
[root-path-code]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/src/main/java/com/aws/greengrass/lifecyclemanager/KernelCommandLine.java#L60-L61
[paths-code]: https://github.com/aws-greengrass/aws-greengrass-nucleus/blob/v2.18.4/src/main/java/com/aws/greengrass/util/NucleusPaths.java
[recipe-work]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/component-recipe-reference.html#recipe-variable-work-path
[effective-config]: https://docs.aws.amazon.com/greengrass/v2/developerguide/troubleshooting.html
[logs]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/monitor-logs.html
