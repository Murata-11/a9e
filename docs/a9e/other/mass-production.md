# 量産時のイメージ書き込み

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) の第4章（pp.321–340）と §6.33（pp.584–587）です。ページ番号はマニュアルの印刷ページです。

## 量産工程と調達方法

```mermaid
flowchart LR
    subgraph customer["お客様"]
        order["発注"]
        delivery["納品"] --> receiving["受入検査"] --> assembly["組み立て"]
        parts(["別部品"]) --> assembly
        assembly --> install["ソフト書込・設定"] --> test["機能検査"] --> pack["梱包・出荷"]
    end
    subgraph atmark["アットマークテクノ"]
        accept["受注"] -->|リードタイム| ship["出荷"]
    end
    order -->|販売代理店経由| accept
    ship -->|販売代理店経由| delivery
```
出典：A9E 製品マニュアル v1.18.0、図 4.1「Armadillo 量産時の概略図」、p.321。

図は工程の一例です。製品仕様や製造要件に応じて工程の順序や有無が変わります。発注から納品までのリードタイムを販売代理店またはアットマークテクノに確認し、量産日程と在庫を計画します。Armadillo Twin で運用管理する場合は別途契約が必要です（§4.1–§4.1.3、pp.321–322）。

```mermaid
flowchart TB
    subgraph bto["BTO サービスを利用"]
        direction LR
        btoVendor["アットマークテクノが実施<br/>Armadillo の機能検査<br/>標準イメージ書き込み<br/>SIM・SD カード・RTC 電池等の取り付け<br/>お客様の出荷イメージ書き込み"]:::vendor
        btoCustomer["お客様が実施<br/>お客様の拡張基板や筐体の組み立て<br/>お客様製品としての機能検査"]:::customer
        btoVendor ~~~ btoCustomer
    end
    subgraph standard["標準ラインアップ"]
        direction LR
        standardVendor["アットマークテクノが実施<br/>Armadillo の機能検査<br/>標準イメージ書き込み"]:::vendor
        standardCustomer["お客様が実施<br/>SIM・SD カード・RTC 電池等の取り付け<br/>お客様の出荷イメージ書き込み<br/>お客様の拡張基板や筐体の組み立て<br/>お客様製品としての機能検査"]:::customer
        standardVendor ~~~ standardCustomer
    end
    bto ~~~ standard
    classDef vendor fill:#e7efff,stroke:#486aaa,color:#172b56;
    classDef customer fill:#e7f4dc,stroke:#63883e,color:#243718;
```
出典：A9E 製品マニュアル v1.18.0、図 4.2「BTO サービスで対応する範囲」、p.323。

| 調達方法 | 納品時の状態と準備 | 参照 |
| --- | --- | --- |
| 標準ラインアップ品 | 量産モデルを選び、AC アダプタなど付属しないオプション品を別途用意する。標準 ABOS のバージョンは指定できず、開発時に評価した版と異なる場合がある。アプリケーションコンテナは未導入のため、納品後に自社で書き込む。 | §4.2.1–§4.2.1.1、p.323。[製品ラインアップ](../hardware/specifications.md#製品ラインアップ) |
| BTO（Build to Order） | 有償メニューからモジュール、ケースや AC アダプタの有無、支給する SD・SIM カードの取り付け、指定イメージの書き込みなどを選ぶ。製品ごとの対応可否、支給品、書き込み用イメージの受け渡し、残る自社工程を発注前に確認する。 | §4.2.2、p.323。[アットマークテクノの BTO サービス](https://armadillo.atmark-techno.com/services/customize/bto) |

## 書き込み方式を選ぶ

量産ではインストールディスクを基本とします。SWUpdate は稼働中の機器を更新する機能ですが、microSD カードを使わずに量産イメージを書き込む場合にも使えます（§4.3、pp.323–324、表 4.1）。

| 方式 | 適用条件と注意点 | 準備・参照手順 |
| --- | --- | --- |
| インストールディスク | 開発済みの実機を複製する。前後処理用のテンプレートを利用でき、microSD 上のスクリプトを製造担当者が編集できる。稼働中の環境を複製する方式なので、標準イメージから同じ環境を構築する手順は別途記録する。 | 開発済み A9E、書き込み先 A9E、microSD。生成方法に応じて ATDE・VS Code・USB メモリ、または A9E のインターネット接続を用意する。[インストールディスクで書き込む](#インストールディスクで書き込む)（§4.4、pp.324–339） |
| SWUpdate | microSD のためにケースを開ける必要がなく、初回アップデートを別工程にする必要がない。SWU の変更には `mkswu` と `.desc` の知識が必要。ログ取得などの前後処理は必要に応じて記述する。 | ATDE などの `mkswu` 実行環境、対象機が受け付ける署名で SWU を作成できる鍵、コンテナアーカイブ、自動起動設定、`.desc`。[SWUpdate で書き込む](#swupdate-で書き込む)（§4.5、pp.339–340） |

## インストールディスクで書き込む

### 複製元を準備する

1. ABOS を更新する前に、保持したい rootfs のファイルを `persist_file -p <ファイルのパス>` で `/etc/swupdate_preserve_files` に登録します。既定の保持対象と `podman commit` 済みのコンテナイメージは引き継がれます。原典の §4.4.1 の見出しは単数形ですが、実際のファイル名は複数形です（§4.4.1、pp.324–325）。[設定とデータの永続化](../os/persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する)
2. `abos-ctrl update` で `/etc/swupdate.watch` に指定された ABOS の SWU を適用します。既定の URL は最新版を指し、成功時は自動で再起動します。コマンドが使えない旧版や URL 未設定時は原典の `swupdate -d` による更新を参照します（§4.4.2、p.325）。
3. `passwd` と `passwd atmark` で量産用の強固なパスワードに変更し、`persist_file /etc/shadow` で永続化します（§4.4.3、pp.325–326）。
4. `podman ps -a` と `podman images` で確認し、開発用の不要なコンテナ・イメージを削除します。読み取り専用イメージの削除には `abos-ctrl podman-rw rmi` を使います。運用に必要なイメージと `/etc/atmark/containers/*.conf` の自動起動設定を残します（§4.4.4、pp.326–327）。
5. 運用時の eMMC 書き込みを減らすには、`abos-ctrl podman-storage --tmpfs` で `C` を選び、開発済みイメージを読み取り専用ストレージへコピーします。`abos-ctrl podman-rw image list` で移行を確認します（§4.4.5、p.327）。

### ディスクイメージを生成する

| 生成方法 | 準備物と手順 | 原典 |
| --- | --- | --- |
| VS Code | ATDE、ABOSDE 1.6.0 以上、mkswu 5.3 以上、abos-base 2.3 以上、空き 10 GB 以上の vfat または ext4 の USB メモリ。ABOSDE の **Generate Installer On USB Swu** で A9E を対象に `make_installer_usb.swu` を生成する。複製元 A9E に USB メモリを挿し、ABOS Web から SWU を適用する。USB メモリに生成した `installer.img` を [microSD に書き込む](#イメージを-microsd-に書き込む)。同名のファイルは上書きされる。 | §4.4.6–§4.4.8、pp.327–332、§6.12.4。[ABOSDE の導入](../software/development-environment.md#vs-code-に-abosde-を追加する) |
| A9E のコマンドライン | インターネット接続と空き 10 GB 以上の microSD を用意する。カードのデータを退避してから A9E で `abos-ctrl make-installer` を実行する。既存のインストーラーがない場合は標準イメージを取得してカードに上書きする。任意の第2パーティションのサイズを MB で指定し、不要なら `0` を選ぶ。`Installer updated successfully!` を確認してカードを抜く。 | §4.4.6、pp.327–328、§4.4.9.3、pp.334–335 |

### 起動制限と個体別設定

コマンドラインで生成する場合は、`abos-ctrl installer-setting` で JTAG、SD ブート、U-Boot プロンプトの無効化を個別に選べます。`abos-ctrl check-secure` で生成時の設定を確認し、必要なら生成前に `abos-ctrl installer-setting --reset` でリセットします。設定は生成したディスクで初期化する量産機に適用されます。JTAG と SD ブートは一度無効化すると再有効化できず、両方を無効化した機器は eMMC から起動できなくなった場合に復旧できないことがあります。U-Boot プロンプトの無効化は SD ブート時にも適用されます（§4.4.9.1–§4.4.9.2、pp.332–334）。

インストール時に `/etc/machine-id` と ABOS Web の TLS 鍵が再生成されます。SSH ホスト鍵は ABOS 3.19.1-at.3 以降で既存の鍵がある場合に再生成されます。それ以外の個体別設定やログ保存には `installer_overrides.sh.sample` をコピーして `installer_overrides.sh` を作り、第1パーティション `rootfs_0`（btrfs）または任意の第2パーティション `INST_DATA`（exFAT）の直下に置きます。両方に置いた場合は `INST_DATA` が優先されます。Windows で読み書きする場合は `INST_DATA` を使用します（§4.4.9.3–§4.4.9.4、pp.334–336）。

| 関数 | 実行タイミング |
| --- | --- |
| `preinstall` | eMMC のパーティション分割前 |
| `postinstall` | `send_log` を除くインストール処理の完了後 |
| `send_log` | 全インストール処理の完了後。指定先にログを保存できる |

固定 IP の割り当て例は §4.4.9.5（pp.336–338）を参照します。`ip_config.txt.sample` を `ip_config.txt` として使い、開始・終了 IP（`START_IP`、`END_IP`、両端を含む）と、必要に応じて `NETMASK`、`GATEWAY`、`DNS`、`IFACE` を設定します。割り当て結果は `allocated_ips.csv` に記録され、次の個体への割り当てに使うため削除しないでください。インストールログのパスは `send_log` 内の `LOG_FILE` に入り、第2パーティションなどへ保存できます（§4.4.9.6、pp.338–339）。

### イメージを microSD に書き込む

§6.33（pp.584–587）は、既存のイメージファイルをカードに書き込む手順です。標準の初期化イメージの例では 1 GB 以上の microSD と [A9E 用の標準イメージ](https://armadillo.atmark-techno.com/resources/software/armadillo-iot-a9e/disc-image) を用意します。量産用の `installer.img` を書き込む場合はそのイメージを収容できる容量を確保します。どの方法でも書き込み先は上書きされるため、対象カードを確認し、必要なデータを退避します。

| 作業環境 | 書き込み手順と注意点 | 原典 |
| --- | --- | --- |
| ATDE の GUI | [初期化インストールディスクを作る](../os/abos.md#初期化インストールディスクを作る) の手順で使用するイメージを指定する。 | §3.1.4.1、pp.70–73 |
| ATDE・Linux の CUI | カードを接続し、`ls /dev/sd?` と `sudo fdisk -l` でデバイスを確認する。マウント済みのパーティションをアンマウントし、展開済みの `.img` を `sudo dd if=installer.img of=/dev/sdX bs=1M oflag=direct status=progress` でカード全体へ書き込む。`/dev/sdX` は確認したカードで置き換える。完了後にカードを抜く。Windows ホストの VirtualBox ではカードを物理的に抜いてから USB 接続を解除する。先に解除した場合はイメージを書き直す。 | §6.33.1、pp.585–586、§4.4.8、p.332 |
| Windows | ZIP を展開し、[Win32 Disk Imager Renewal](https://github.com/dnobori/DN-Win32DiskImagerRenewal/releases/) の **Image File** に `.img`、**Device** に対象カードを指定する。**Write** で書き込み、完了ダイアログが出てからカードを抜く。Windows がパーティションテーブルを書き換える場合がある。eMMC にブートローダーがない場合や作成したディスクで起動できない場合は ATDE の GUI または ATDE・Linux の CUI を使う。 | §6.33.2、pp.586–587 |

### 量産機に適用する

開発に使用した個体とは別の A9E を用意し、上書きされる eMMC の必要なデータをバックアップします。電源を切った状態で microSD を挿し、起動デバイス設定スイッチ SW2 を ON にして起動すると、自動でインストールが始まります。`reboot: Power down` を確認したら電源を切り、カードを抜いて SW2 を OFF に戻してから再起動します（§4.4.8、pp.331–332、§4.4.10、p.339）。[インストールディスクで起動する](../os/abos.md#インストールディスクで起動する)

## SWUpdate で書き込む

ATDE 上の同じ作業ディレクトリにコンテナイメージアーカイブ（例 `sample-container-v1.0.0.tar`）と自動起動設定（例 `sample-container.conf`）を置きます。コンテナアーカイブの作り方は §6.9.2.7 を参照します（§4.5.1、p.339）。

| `.desc` の設定 | 量産用の設定例 |
| --- | --- |
| `swdesc_option component=sample-container`、`swdesc_option version=1` | 更新対象のコンポーネント名とバージョンを指定する。 |
| `swdesc_option POST_ACTION=poweroff` | 書き込み完了後に電源を切る。 |
| `swdesc_embed_container "sample-container-v1.0.0.tar"` | コンテナイメージを SWU に組み込む。 |
| `swdesc_files --extra-os --dest /etc/atmark/containers/ "sample-container.conf"` | コンテナの自動起動設定を所定のディレクトリへ配置する。 |

`mkswu` に `.desc` を渡して SWU を作成し、対象機が検証できる署名が付いていることを確認します。標準品の初回導入では、公開鍵やパスワードの初期設定を含む [初期設定のインストール](../os/abos.md#初期設定のインストール) を参照します。表のアプリケーション用 `.desc` 例が指定するのはコンテナと起動設定です。納品時の ABOS と評価済みの版が異なる場合は、量産で適用する ABOS も決めます（§4.2.1.1、p.323、§4.5.2、pp.339–340）。

SWU の内容確認は §6.6、`.desc` の書式は §6.4 を参照します。[SWU イメージを作る](../os/swupdate.md#swu-イメージを作る)、[署名と暗号化](../os/swupdate.md#署名と暗号化)、[インストール方法を選ぶ](../os/swupdate.md#インストール方法を選ぶ)

## 書き込み後の確認

いずれの方式でも書き込み後に量産機の電源を再投入し、期待したアプリケーションが動くことを確認します。インストールディスクを使う場合は、量産適用前にも開発機以外の個体でクローンの動作を確認します（§4.4.8、pp.331–332、§4.6、p.340）。
