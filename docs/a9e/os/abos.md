# Armadillo Base OS の基本と初期設定

対象は Armadillo-IoT ゲートウェイ A9E です。開発を始めるには、まず microSD のインストールディスクで本体を**初期化して ABOS を更新**し、次に `initial_setup.swu` で**ユーザー固有の初期設定をインストール**します。アプリケーションとその依存パッケージはコンテナに置き、ホスト OS はコンテナの起動・権限管理、ネットワーク、ソフトウェア更新を担当します。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典のページ表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | ---: | --- |
| §2.1.3 Armadillo Base OS とは | 42–44 | [ABOS の構成](#abos-の構成) |
| §2.1.4 メンテナンスポリシーとアップデートの推奨 | 44 | [メンテナンスと後方互換性](#メンテナンスと後方互換性) |
| §3.1.4 Armadillo の初期化と ABOS のアップデート | 70–76 | [初期化と ABOS の更新](#初期化と-abos-の更新) |
| §3.1.5 Armadillo に初期設定をインストールする | 76–86 | [初期設定のインストール](#初期設定のインストール) |
| §3.3.1 一般的な Linux OS 搭載組み込み機器との違い | 107 | [ホスト OS とコンテナの役割](#ホスト-os-とコンテナの役割) |
| §3.3.2 ABOS 搭載機器のソフトウェア開発手法 | 108 | [作業用 PC での開発](#作業用-pc-での開発) |

## ABOS の構成

Armadillo Base OS（ABOS）はアットマークテクノが提供する A9E に搭載される専用 Linux ディストリビューションです。ホスト側の機能を絞り、Podman によるコンテナ管理、ネットワーク管理、ソフトウェア更新を備えます。原典 §2.1.3 本文のカーネル表記は Linux 6.12 です。図 2.4 と図 2.5 には Linux Kernel 5.10 とあるため、再現図には原図の表記を残しています。図 2.4 の容量と配信サーバーは原典の構成例です。

```mermaid
flowchart TB
    Cloud["Cloud の配信サーバー<br/>例：Eclipse hawkBit"]
    subgraph Disk["eMMC（3.5 GB）"]
        direction TB
        subgraph App["App（2.7 GB）"]
            direction LR
            Vol0["コンテナ volume 0<br/>二面化"]
            Vol1["コンテナ volume 1<br/>二面化"]
            VolMore["…"]
            VolN["コンテナ volume N<br/>二面化"]
        end
        Log["log（50 MB）"]
        Firm["firm（200 MB）"]
        OS["OS：Armadillo Base OS<br/>300 MB × 2（二面化）"]
        Boot["Bootloader：U-Boot<br/>32 MB × 2（二面化）"]
    end
    Detail["ABOS の内訳<br/>ソフトウェアアップデート<br/>ネットワークマネージャー<br/>コンテナエンジン（Podman）<br/>Linux Kernel 5.10（原図表記）<br/>約 200 MB、圧縮配信時は約 100 MB 以下"]
    SE["Secure Element（NXP SE050）<br/>鍵・証明書、主にデバイス認証に利用"]
    Cloud <-->|ソフトウェアアップデートと連携| Detail
    Cloud -->|配信・検証| App
    Cloud -->|配信・検証| OS
    Cloud -->|配信・検証| Boot
    Detail -.-|内訳| OS
    Disk ~~~ SE
```

出典：[v1.18.0 §2.1.3 図 2.4、p.42](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=42)

アプリケーションとライブラリはコンテナ単位で分離し、それぞれ更新できます。ホスト側は全コンテナに共通するコンテナエンジンと Linux カーネルを提供します。コンテナごとにアクセス権限を設定できます。セキュアエレメントはデバイス認証などに利用でき、セキュア環境 OP-TEE も利用できます。

```mermaid
flowchart TB
    subgraph Apps["アプリケーションをコンテナ単位で管理"]
        direction LR
        C0["コンテナ 0<br/>app / lib"]
        S1["分離"]
        C1["コンテナ 1<br/>app / lib"]
        S2["分離"]
        More["…"]
        S3["分離"]
        CN["コンテナ N<br/>app / lib"]
        C0 ~~~ S1 ~~~ C1 ~~~ S2 ~~~ More ~~~ S3 ~~~ CN
    end
    subgraph Host["Armadillo Base OS"]
        direction TB
        Engine["コンテナエンジン"]
        Kernel["Linux Kernel 5.10（原図表記）"]
        Engine ~~~ Kernel
    end
    Apps ~~~ Host
```

出典：[v1.18.0 §2.1.3 図 2.5、p.43](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=43)

ABOS はネットワーク、USB メモリ、microSD カード、Armadillo Twin を経由した更新、更新時の署名検証、差分更新に対応します。OS、ブートローダー、コンテナ領域の二面化により、更新に失敗したときに更新前の状態へ戻せます。図 2.6 は電源断などで更新が失敗した例です。ファイルシステムはストレージへの書き込みを抑えて消耗を減らし、ABOS は運用ログの記録機能も標準で備えます。

```mermaid
flowchart LR
    Source["配信サーバー<br/>NEW"]
    subgraph Apply["アップデートを適用"]
        New["NEW<br/>起動対象"]
        Old["OLD<br/>旧版を保持"]
        New <--> Old
    end
    subgraph Failed["電源断などでアップデートに失敗"]
        Broken["NEW<br/>破損"]
        Held["OLD<br/>旧版を保持"]
        Broken ~~~ Held
    end
    subgraph Back["アップデート前の状態にロールバック"]
        Restored["OLD<br/>起動対象"]
        Damaged["NEW<br/>破損"]
        Restored <--> Damaged
    end
    Source -->|配信| Apply
    Apply -->|再起動| Failed
    Failed -->|起動中| Back
```

出典：[v1.18.0 §2.1.3 図 2.6、p.43](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=43)

## メンテナンスと後方互換性

原典 v1.18.0 §2.1.4、§2.1.4.1、p.44。

- アットマークテクノは[製品のサポート期限](https://armadillo.atmark-techno.com/abos-support-timeline)に沿って、セキュリティ更新、バグ修正、機能追加を提供します。緊急時を除き月末に[製品アップデート](https://armadillo.atmark-techno.com/news/software-updates)を公開し、ユーザー登録するとメールで通知を受け取れます。ネットワークに接続して長期運用する場合は、継続的に最新版を使うことが推奨されています。最新版を利用しない場合の注意点は [§1.2.4、p.35](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=35) を参照してください。
- `abos-ctrl`、sysfs ノード、`podman` などの API は原則として後方互換です。ホストとコンテナのライブラリやパッケージは分離されます。カーネルやホスト側の Alpine パッケージの変更は処理タイミングに影響し得るため、運用機に更新を配布する前にテスト環境でアプリケーションコンテナと組み合わせて評価します。

## 初期化と ABOS の更新

原典 v1.18.0 §3.1.4、pp.70–76。古い ABOS ではマニュアルにある機能が使えない場合があるため、開発前のセットアップでは A9E 用の標準インストールディスクイメージを使って eMMC のソフトウェアを初期化し、ABOS を最新版にします。eMMC 上のソフトウェアを初期化する操作なので、残す必要があるデータや設定は事前に退避してください。

### 初期化インストールディスクを作る

原典 §3.1.4.1、pp.70–73。1 GB 以上の microSD カードと ATDE を用意します。ATDE または Linux のコマンドライン、あるいは Windows で作成する場合は [§6.33、p.584](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=584) を参照してください。

1. [A9E 用インストールディスクイメージ](https://armadillo.atmark-techno.com/resources/software/armadillo-iot-a9e/disc-image)から「Armadillo Base OS インストールディスクイメージ」を入手し、ZIP を展開します。
2. VirtualBox の **デバイス → USB** から対象カードを ATDE に接続します。内蔵リーダーが一覧に出ない場合は USB 接続のカードリーダーを使います。
3. 展開した `.img` を右クリックし、**アプリを指定して開く → ディスクイメージライター**を選びます。**転送先**に対象の microSD を指定します。ATDE のシステムディスク（`VBOX HARDDISK`、`/dev/atde13-vg*` など）や別のデバイスを選ぶと上書きされます。必要に応じて挿抜前後の一覧を比較し、対象を確認します。
4. **リストアを開始**を押し、確認画面で転送先を再確認して **リストア**を押します。パスワードの入力を求められたら入力し、書き込み完了後にカードを取り外します。各画面は [図 3.13–3.18、pp.71–73](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=71) で確認できます。

### インストールディスクで起動する

原典 §3.1.4.2、pp.73–76。

```mermaid
flowchart LR
    Card["④ 初期化用<br/>microSD カード"]
    subgraph A9E["① Armadillo-IoT ゲートウェイ A9E"]
        Slot["CON4"]
        Switch["③ 起動デバイス設定<br/>スイッチ（SW2）"]
        DC["DC 電源入力"]
    end
    Move["SW2 を右へ操作"]
    AC["AC 100 V"]
    Adapter["② AC アダプタ<br/>12 V / 2.0 A"]
    Card -->|挿入| Slot
    Move -->|SD 側| Switch
    AC --- Adapter --- DC
```

出典：[v1.18.0 §3.1.4.2 図 3.19、p.75](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=75)

```mermaid
flowchart LR
    Emmc["← ① eMMC 側へ<br/>eMMC から起動"]
    Switch["A9E の SW2<br/>基板上の白い eMMC / SD 表記が目印"]
    SD["② SD 側へ →<br/>microSD から起動"]
    Emmc --- Switch --- SD
```

出典：[v1.18.0 §3.1.4.2 図 3.20、p.76](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=76)

1. SW2 を SD 側に設定し、初期化用 microSD を CON4 に挿入します。
2. AC アダプタを接続して電源を入れます。システム LED（SYS）が点灯・点滅し、約 1 分で eMMC の初期化が完了して電源が切れ、SYS が消灯します。
3. SYS の消灯後に電源を取り外し、SW2 を eMMC 側に戻し、microSD を外します。

電源の再投入前にコンデンサの放電を待ちます。待たずに再投入すると起動不良の原因になります。開発セット付属 AC アダプタでの目安は次のとおりです（原典 p.74、表 3.2）。

| 対象 | DC プラグ側での切断後 | AC プラグ側での切断後 |
| --- | ---: | ---: |
| 一般の製品リビジョン | 約 2 分 | 約 3 分 |
| AG9130 E 以降、AG9120 D 以降、AG9110 / AG9100 B 以降 | 約 10 秒 | 約 1 分 |

この電源制約に関するメーカー通知は PCN No.2026-006 です。

## 初期設定のインストール

原典 v1.18.0 §3.1.5、pp.76–86。初期化した A9E で、ユーザーが開発したアプリケーションをインストール・更新するには、先に `initial_setup.swu` でユーザー固有の証明書、ログインパスワードなどを導入します。

### initial_setup.swu を作る

原典 §3.1.5.1、pp.77–78。ATDE 上の VS Code で ABOSDE の **COMMON PROJECT COMMAND → Generate Initial Setup Swu** を実行します。生成先は `~/mkswu/initial_setup.swu` です。

| 設定項目 | 選択・入力内容 |
| --- | --- |
| 証明書のコモンネーム | 会社や製品を識別できる任意の名前 |
| 証明書の鍵のパスフレーズ | 鍵を保護する 4–1024 文字のパスフレーズを 2 回入力 |
| SWU イメージの暗号化 | 既定は無効。暗号化する場合は `y` を選び、`swupdate.aes-key` も生成される。詳細は [§6.7、p.383](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=383) |
| アットマークテクノ作成イメージのインストール | 既定は許可。メーカー作成の更新を許可しない場合は `n` |
| `root` のパスワード | 2 回入力 |
| `atmark` のパスワード | 2 回入力。空欄の場合はアカウントをロック |
| Base OS・更新可能なコンテナの自動更新 | 既定は無効。有効にすると `atmark-techno-dl.com` に更新の有無を定期的に確認し、更新を自動でインストールする |
| ABOS Web のパスワード | このページの導入手順や原典の Python アプリケーション動作確認で ABOS Web を使う場合に設定。空欄の場合はサービスを無効化。導入後の変更方法は [§3.8.6、p.208](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=208) |

`root`、`atmark`、ABOS Web のパスワードは 8 文字以上とし、辞書に載っている単語や単調な文字列を避けます。生成後は `~/mkswu/` の `mkswu.conf` と鍵・証明書の `swupdate.*` を安全にバックアップします。署名鍵を失うと、機器の `/etc/swupdate.pem` を変更しない限り、新たに作成する更新をインストールできなくなります。

初回生成時のプロンプトと出力ファイルは [図 3.22、pp.77–78](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=78) で確認できます。モジュールを追加して初期設定イメージを再構築する場合は、`mkswu` に `~/mkswu/initial_setup.desc` と追加するモジュールの `.desc` ファイルを順に渡します。

自動更新の選択とは別に、既定で `avahi-daemon`（mDNS によるホスト名の通知）、`chronyd`（NTP による時刻同期）、`armadillo-twin-agentd`（Armadillo Twin の契約状態確認）が起動して外部と通信します。

### ABOS Web から導入する

原典 §3.1.5.2–§3.1.5.4、pp.79–86。A9E と作業用 PC は同一 LAN に接続します。A9E は SW2 を eMMC 側に戻した状態で起動します。A9E を社内 LAN やインターネットに直接接続できない環境では、ATDE と A9E をリンクローカルアドレスで 1 対 1 接続する構成も使えます。構成例は [§3.1.5.2、p.81](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=81)、ABOS Web 以外の SWU の導入方法は [§3.3.4.5、pp.111–112](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=111) を参照してください。

```mermaid
flowchart LR
    PC["③ 作業用 PC"]
    Hub["④ LAN HUB"]
    subgraph A9E["① Armadillo-IoT ゲートウェイ A9E"]
        LAN["LAN 接続口"]
        Switch["⑥ 起動デバイス設定<br/>スイッチ（SW2）"]
        DC["DC 電源入力"]
    end
    Move["SW2 を左へ操作"]
    AC["AC 100 V"]
    Adapter["② AC アダプタ<br/>12 V / 2.0 A"]
    PC ---|⑤ Ethernet ケーブル| Hub
    Hub ---|⑤ Ethernet ケーブル| LAN
    Move -->|eMMC 側| Switch
    AC --- Adapter --- DC
```

出典：[v1.18.0 §3.1.5.2 図 3.23、p.79（機器凡例は p.80 に続く）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=79)

1. 配線して A9E を起動し、約 1 分後に ABOSDE でローカルネットワークをスキャンします。表示されない場合は約 1 分待って再スキャンし、ATDE のネットワークがブリッジ接続か確認します。
2. ABOSDE の一覧から対象機器の ABOS Web を開きます。ブラウザから直接開く場合は `https://armadillo.local:58080` を使えます。同一 LAN に複数台ある場合は `armadillo-2.local` などが割り当てられるため、本体ラベルの LAN または WLAN の MAC アドレスと照合します。
3. 初回の登録画面で、SWU 生成時に設定した ABOS Web のパスワードを **パスワード**と**パスワード（確認）**に入力して **登録**を押します。登録完了画面の **トップページ**を開きます。以降はログイン画面から接続します。登録画面とログイン画面は [図 3.27–3.29、pp.82–83](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=82) に掲載されています。
4. トップページの **SWU インストール**を開き、**参照…**から `~/mkswu/initial_setup.swu` を選び、**インストール**を押します。数分後に **インストールが成功しました。** と表示され、A9E と ABOS Web が再起動します。再起動後にページを更新するとログイン画面に戻ります。操作を終えてログアウトするには、サイドメニューの **ログアウト**を選びます。インストール画面と成功表示は [図 3.31–3.32、p.85](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=85) で確認できます。

IP アドレスを指定して直接開く場合も、ABOS Web の既定ポートは TCP `58080` です。原典 p.86 のホスト名と IP アドレスの例ではポート表記が異なるため、§3.7.4.6 の表 3.51（p.200）と §3.8.2 の直接アクセス例（p.202）で既定値を確認できます。IP アドレスを直接指定する方法は、ATDE が NAT 接続の場合にも利用できます。

## ホスト OS とコンテナの役割

原典 v1.18.0 §3.3.1、p.107。

| 対象 | 役割 |
| --- | --- |
| ホスト OS | カーネル、コンテナエンジン、起動・権限管理、Network Manager、ソフトウェア更新などを提供する。所定の場所に配置したコンテナ起動用設定ファイルに基づいてコンテナを自動起動する |
| アプリケーションコンテナ | アプリケーション本体と、その実行に必要なディストリビューション固有のパッケージやライブラリを持つ |
| eMMC のユーザーデータ領域 | ホストのルートファイルシステムは overlayfs 構成。アプリのログや画像などは内部のユーザーデータディレクトリに保存できる |
| セキュアエレメント | 対応する暗号方式の認証鍵や証明書を安全に保存・利用する |

```mermaid
---
config:
  flowchart:
    nodeSpacing: 16
    rankSpacing: 28
    padding: 8
---
flowchart TB
    subgraph Linux["一般的な Linux OS 搭載機器"]
        direction TB
        subgraph Userland["SW：ユーザーランド（Debian など）"]
            LA["アプリ本体"]
            LP["パッケージ例<br/>aws-sdk、python/pip、libmodbus<br/>busybox/coreutils、libc"]
            LS["Systemd（アプリ起動管理）"]
            LN["Network Manager"]
        end
        LK["SW：Linux カーネル"]
        subgraph LHW["HW"]
            Store["ストレージ<br/>データ・ログ、設定、鍵・証明書"]
            LIO["RS485 / DI・DO など"]
            LNet["Ethernet / WLAN / LTE"]
        end
        LS --> LA
        LA --> LN
        LA --> Store
        LA --> LIO
        LN --> LNet
        Userland ~~~ LK ~~~ LHW
    end
    subgraph ABOS["Armadillo Base OS 搭載製品"]
        direction TB
        subgraph Container["SW：コンテナアプリ（Debian / Alpine）"]
            AA["アプリ本体"]
            AP["パッケージ例<br/>aws-sdk、python/pip、libmodbus<br/>busybox/coreutils、libc"]
        end
        subgraph AHost["SW：ABOS（コンテナから空間分離）"]
            subgraph Engine["コンテナエンジン／コンテナ起動用設定ファイル"]
                Start["起動管理"]
                Perm["権限管理"]
            end
            Services["Twin-Agent<br/>ソフトウェアアップデート"]
            AN["Network Manager"]
            AK["Linux カーネル"]
        end
        subgraph AHW["HW"]
            AES["セキュアエレメント<br/>鍵・証明書"]
            subgraph Emmc["eMMC（権限分離）"]
                HLog["ABOS イベントログ"]
                UData["アプリデータ・ログ<br/>設定ファイル"]
            end
            AIO["RS485 / DI・DO など"]
            ANet["Ethernet / WLAN / LTE"]
        end
        Start --> AA
        AA --> Perm
        Perm --> AN
        Perm --> AES
        Perm --> UData
        Perm --> AIO
        AN --> ANet
        Container ~~~ AHost ~~~ AHW
    end
    Linux ~~~ ABOS
```

出典：[v1.18.0 §3.3.1、p.107（節冒頭の図、図番号なし）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=107)

## 作業用 PC での開発

原典 v1.18.0 §3.3.2、p.108。ソフトウェアは基本的に作業用 PC で開発します。ATDE はアットマークテクノが提供する開発用の仮想マシンイメージで、ABOSDE はその中で使う VS Code 拡張機能です。ABOS Web でネットワークを設定し、ABOSDE でコンテナと自動起動設定の作成、コンテナ内のパッケージ導入、アプリ本体の開発を行えます。

```mermaid
---
config:
  flowchart:
    nodeSpacing: 24
    rankSpacing: 24
    padding: 8
---
flowchart TB
    subgraph Linux["一般的な Linux OS 搭載組み込み機器"]
        direction TB
        LBoot["起動"] --> LNet["ネットワーク設定"]
        LNet --> LPkg["apt などでディストリビューション固有の<br/>パッケージをインストール"]
        LPkg --> LLib["pip などで言語固有の<br/>ライブラリをインストール"]
        LLib --> LDev["アプリケーションの開発"]
        LDev --> LCheck["アプリケーションの動作確認"]
        LCheck --> LAuto["アプリケーションの自動実行用ファイル作成<br/>Systemd Unit ファイルなど"]
        LAuto --> LOverlay["overlayfs 化"]
        LOverlay --> LTest["システム全体のテスト"]
    end
    subgraph ABOS["Armadillo Base OS 搭載製品"]
        direction TB
        ABoot["起動"] --> ANet["ネットワーク設定<br/>専用ツール：ABOS Web（設定用 Web UI）"]
        subgraph Dev["専用ツール：ABOSDE（VS Code 用開発拡張機能）"]
            ASetup["コンテナ起動用設定ファイル・コンテナの作成"]
            subgraph Container["コンテナ"]
                APkg["apt などでディストリビューション固有の<br/>パッケージをインストール"]
                ALib["pip などで言語固有の<br/>ライブラリをインストール"]
                ADev["アプリケーションの開発"]
                ACheck["アプリケーションの動作確認"]
                APkg --> ALib --> ADev --> ACheck
            end
            ASetup --> APkg
        end
        ANet --> ASetup
        ACheck --> ATest["システム全体のテスト"]
    end
    classDef tool fill:#fff2a8,stroke:#987b00,color:#241d00
    class ANet,Dev tool
```

出典：[v1.18.0 §3.3.2、p.108（節冒頭の図、図番号なし）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=108)
