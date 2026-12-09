# SWUpdate でソフトウェアを更新する

SWUpdate は、開発・製造・運用時にネットワークやストレージ経由で A9E のソフトウェアを更新する仕組みです。作業用 PC で `mkswu` が署名付き SWU イメージを作り、A9E 上の `swupdate` が検証してインストールします。SWU は 1 回の更新に使う配布ファイルで、イメージ、チェックサム、実行するスクリプト、書き込み先、U-Boot 環境変数やバージョンの情報を含められます。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | ---: | --- |
| §3.3.3–§3.3.4 | 108–114 | [インストール方法を選ぶ](#インストール方法を選ぶ)、[署名と暗号化](#署名と暗号化)、[A/B 更新とロールバック](rollback.md) |
| §5.4 | 347–349 | [SWU イメージを作る](#swu-イメージを作る) |
| §6.3 | 365–373 | [更新対象から方式を選ぶ](#更新対象から方式を選ぶ)、[差分更新](#差分更新)、[ABOS の一括更新](#abos-の一括更新)、[インストールに失敗したとき](#インストールに失敗したとき) |
| §6.4 | 373–382 | [desc の設定とコマンド](#desc-の設定とコマンド)、[更新完了後の挙動](#更新完了後の挙動) |
| §6.5、§6.23 | 382–383、555 | [ABOS の一括更新](#abos-の一括更新)、[保持ファイルの設定](persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する) |
| §6.6 | 383 | [SWU イメージを作る](#swu-イメージを作る) |
| §6.7–§6.8 | 383–385 | [署名と暗号化](#署名と暗号化)、[署名鍵と証明書を切り替える](#署名鍵と証明書を切り替える) |

## 更新対象から方式を選ぶ

| 更新対象 | 選ぶ方式 | 適用条件・注意点 |
| --- | --- | --- |
| アプリケーションのコンテナ | コンテナ更新 | イメージを SWU に同梱、外部メディアに配置、またはレジストリから取得する。自動起動用の `.conf` も変更する場合は ABOS のファイル更新を伴う |
| ユーザーデータ | 差分更新 | `/var/app/rollback/volumes` を使う。二面化されていない `/var/app/volumes` への直接更新は、書き込みの中断や稼働中の読み取りで不完全なデータが見えるため非推奨。共有領域の更新が必要な場合は、次回起動時にアプリケーション側で更新済みデータを移す |
| ABOS の設定・ファイル | 差分更新 | `--extra-os` や `extra_os.<名前>` を使う。次の一括更新でも必要なファイルは保持設定を確認する |
| ABOS 本体 | 一括更新 | 新しい rootfs を構成する。アットマークテクノ提供の ABOS 更新 SWU を適用するか、自作する場合は `swdesc_tar --base-os` などで `base_os` を指定する |
| ブートローダー | ブートローダー更新 | `swdesc_boot` があれば SWU 内のイメージを更新先の B 面に書き込む。指定がなければ稼働中の A 面のブートローダーを B 面にコピーする。バージョンは自動設定される |

図の A 面は更新開始時に稼働中の面、B 面は更新先です。更新を重ねると物理パーティションの役割は交互に入れ替わります。[eMMC のパーティション](storage.md#emmc-のパーティション) と [ロールバック時の状態確認](rollback.md#ロールバック状態を確認する) も参照してください。

## インストール方法を選ぶ

| 用途 | 方法 | 適用条件・設定 |
| --- | --- | --- |
| 手元の機器をブラウザで更新する | ABOS Web の SWU インストール | 対象機器の ABOS Web に接続できること。開発中は VS Code の ABOSDE から同じ機能を利用できる |
| 手元で媒体を差して自動更新する | USB メモリまたは microSD カード | vfat または ext4 にフォーマットし、ルートディレクトリに `.swu` を置く。媒体の接続で自動更新され、既定では完了後に再起動する |
| 媒体上の SWU を選んで手動更新する | `swupdate -i /mnt/swu/update.swu` | 実際のデバイスを確認してマウントする。自動更新を避けるため SWU は媒体のサブディレクトリに置く |
| 複数台を遠隔から管理する | Armadillo Twin | 対象機器を登録して SWU を配信する。原典は OTA 更新に Armadillo Twin を推奨する |
| Web サーバーの SWU を手動で取り込む | `swupdate -d '-u https://server.example/update.swu'` | 対象機器から配信 URL に到達できること |
| Web サーバーの SWU を定期取得する | `swupdate-url` | サービスを有効化し、`/etc/swupdate.watch` に 1 行 1 URL、`/etc/conf.d/swupdate-url` に `schedule` と `rdelay` を設定する。設定とランレベルへの登録を `persist_file` で永続化する。初期設定 SWU に `enable_swupdate_url.desc` を組み込む方法もある |

定期取得の原典例は `rc-update add swupdate-url`、`schedule="0 tomorrow"`、`rdelay="21600"` です。自動更新の実行結果は `/var/log/messages` で確認できます。

## SWU イメージを作る

```mermaid
flowchart TD
    Desc["desc ファイル"] --> Build[["mkswu 実行"]]
    Build --> Swu(["SWU ファイル"])
    Swu --> Install[["SWU ファイルを Armadillo へインストール"]]
```

出典は [v1.18.0 §5.4.2 図 5.10、p.348](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=348) です。

原典の例では、インストール済みのコンテナを 1.0.0 から 1.0.1 に更新します。対象イメージを `podman save` で `sample_container_image.tar` に書き出し、作業用 PC で起動設定を `container_start/etc/atmark/containers/sample_container.conf` に配置します。

```bash
# sample_container_update.desc
swdesc_option version=1.0.1
swdesc_usb_container "sample_container_image.tar"
swdesc_files --extra-os "container_start"
```

`swdesc_usb_container` を使うと tar は SWU に同梱されません。更新に使う外部メディアに tar を用意します。後続の `swdesc_files` で設定を更新先の `/etc/atmark/containers/` に配置します。

```sh
mkswu -o sample_container_update.swu sample_container_update.desc
mkswu --show sample_container_update.swu
```

`mkswu --show` はコンポーネント名、バージョン、処理や暗号化の有無を確認するために使います。表示は `.desc` に似ていますが、そのままビルド入力にできません。サンプルは作業用 PC の `/usr/share/mkswu/examples/` にあります。SWU の作成時には SBOM も生成できます（原典 §6.36.2）。

## 差分更新

図 6.21〜6.24 の `example.swu` は、順にユーザーデータの配置、`--extra-os` による自動起動設定の配置、`swdesc_embed_container` によるコンテナの展開を行います。ここで使うバージョンは `1.2.3.4` です。

```mermaid
flowchart TD
    subgraph A["A 面（稼働中）"]
        AO["ABOS（example.swu）"]
        AU["ユーザーデータ領域"]
    end
    subgraph B["B 面（停止中）"]
        BO["ABOS"]
        BU["ユーザーデータ領域"]
    end
    AO <-->|比較| BO
    BO --- Check
    Check{"① A 面と B 面の ABOS が<br/>同期済みか"}
    Check -->|同期済み| Keep["コピーを省略"]
    Check -->|未同期| Copy["A 面の ABOS を<br/>B 面にコピー"]
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685,color:#172a41
```

出典は [v1.18.0 §6.3.2 図 6.21、p.367](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=367) です。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（稼働中）"]
            direction TB
            AO["ABOS<br/>example.swu"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（停止中）"]
            direction TB
            BC["コンテナ my_project"]
            BO["ABOS<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BC ~~~ BO ~~~ BU
        end
        A ~~~ B
    end
    Step["② desc に記述した順に swdesc_* を実行<br/>ABOS への書き込みには --extra-os を指定"] --- Faces
    style Step fill:#fff3c7,stroke:#927328,color:#392f1b
    style Faces fill:none,stroke:none
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685
    class BC container
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    classDef container fill:#cbdcf2,stroke:#496989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.2 図 6.22、p.367](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=367) です。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（稼働中）"]
            direction TB
            AO["ABOS<br/>example.swu"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（停止中）"]
            direction TB
            BC["コンテナ my_project"]
            BO["ABOS<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BC ~~~ BO ~~~ BU
        end
        A ~~~ B
    end
    Step["③ swdesc_option POST_ACTION で完了後の挙動を指定<br/>既定は reboot"] --- Faces
    style Step fill:#fff3c7,stroke:#927328,color:#392f1b
    style Faces fill:none,stroke:none
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685
    class BC container
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    classDef container fill:#cbdcf2,stroke:#496989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.2 図 6.23、p.368](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=368) です。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（停止中）"]
            direction TB
            AO["ABOS<br/>example.swu"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（稼働中）"]
            direction TB
            BC["コンテナ my_project"]
            BO["ABOS<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BC ~~~ BO ~~~ BU
        end
        A -->|"④ 更新成功後、次回起動時に B 面へ切り替え"| B
    end
    style Faces fill:none,stroke:none
    style B fill:#d9f5f2,stroke:#357e78,color:#17383a
    style A fill:#f6f7f9,stroke:#6b7685
    class BC container
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    classDef container fill:#cbdcf2,stroke:#496989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.2 図 6.24、p.369](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=369) です。

## ABOS の一括更新

`base_os` では更新先の既存 rootfs を消去し、SWU のイメージと `/etc/swupdate_preserve_files` の保持対象から新しい rootfs を作ります。原典の `baseos.swu` の例はバージョン `3.19` を指定し、`swdesc_tar --base-os baseos.tar.zst` で展開します。続いてユーザーデータと `--extra-os` を使った自動起動設定を配置します。

```mermaid
flowchart TD
    subgraph A["A 面（稼働中）"]
        AO["ABOS<br/>/etc/swupdate_preserve_files<br/>/root/example.txt<br/>POST /root/example_post.txt"]
        SWU["baseos.swu"]
        AU["ユーザーデータ領域"]
    end
    subgraph B["B 面（停止中）"]
        Pre["① POST 指定なしをコピー<br/>/root/example.txt"]
        OS["② ABOS を展開<br/>swdesc_tar --base-os"]
        Post["③ POST 指定をコピー<br/>/root/example_post.txt"]
        BU["ユーザーデータ領域"]
        Pre --> OS --> Post
    end
    AO --> Pre
    SWU --> OS
    AO --> Post
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685,color:#172a41
```

出典は [v1.18.0 §6.3.3 図 6.25、p.370](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=370) です。

通常のパス指定はイメージ展開前、`POST` 指定は更新の最後にコピーされます。後者は旧ファイルが最終的に上書きするため、同じパスを変更したいときは OS 更新とファイル更新を分けます。既定では `/etc/atmark`、SWUpdate、`sshd`、ネットワークの設定が保持されます。[保持ルールの書き方](persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する) と [更新前のファイルを取り出す方法](rollback.md#更新前のファイルを取り出す) を参照してください。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（稼働中）"]
            direction TB
            AO["ABOS<br/>baseos.swu<br/>/etc/swupdate_preserve_files<br/>/root/example.txt<br/>POST /root/example_post.txt"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（停止中）"]
            direction TB
            BO["新しい ABOS<br/>/root/example.txt<br/>/root/example_post.txt<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BO ~~~ BU
        end
        A ~~~ B
    end
    Step["④ desc に記述した順に swdesc_* を実行<br/>ABOS への書き込みには --extra-os を指定"] --- Faces
    style Step fill:#fff3c7,stroke:#927328,color:#392f1b
    style Faces fill:none,stroke:none
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.3 図 6.26、p.371](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=371) です。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（稼働中）"]
            direction TB
            AO["ABOS<br/>baseos.swu<br/>/etc/swupdate_preserve_files<br/>/root/example.txt<br/>POST /root/example_post.txt"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（停止中）"]
            direction TB
            BO["新しい ABOS<br/>/root/example.txt<br/>/root/example_post.txt<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BO ~~~ BU
        end
        A ~~~ B
    end
    Step["⑤ swdesc_option POST_ACTION で完了後の挙動を指定<br/>既定は reboot"] --- Faces
    style Step fill:#fff3c7,stroke:#927328,color:#392f1b
    style Faces fill:none,stroke:none
    style A fill:#d9f5f2,stroke:#357e78,color:#17383a
    style B fill:#f6f7f9,stroke:#6b7685
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.3 図 6.27、p.372](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=372) です。

```mermaid
flowchart TB
    subgraph Faces[" "]
        direction LR
        subgraph A["A 面（停止中）"]
            direction TB
            AO["ABOS<br/>baseos.swu<br/>/etc/swupdate_preserve_files<br/>/root/example.txt<br/>POST /root/example_post.txt"]
            AU["ユーザーデータ領域"]
            AO ~~~ AU
        end
        subgraph B["B 面（稼働中）"]
            direction TB
            BO["新しい ABOS<br/>/root/example.txt<br/>/root/example_post.txt<br/>/etc/atmark/containers/my_project.conf"]
            BU["ユーザーデータ領域<br/>/var/app/rollback/volumes/my_project"]
            BO ~~~ BU
        end
        A -->|"⑥ 更新成功後、次回起動時に B 面へ切り替え"| B
    end
    style Faces fill:none,stroke:none
    style B fill:#d9f5f2,stroke:#357e78,color:#17383a
    style A fill:#f6f7f9,stroke:#6b7685
    classDef os fill:#cdebe7,stroke:#357e78,color:#17383a
    classDef data fill:#dbe7f6,stroke:#486989,color:#172a41
    class AO,BO os
    class AU,BU data
```

出典は [v1.18.0 §6.3.3 図 6.28、p.372](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=372) です。

## desc の設定とコマンド

`swdesc_option component=<名前> version=<バージョン>` または個別の `swdesc_*` に `--version <名前> <バージョン>` を指定します。コンポーネント名を省略すると `.desc` のファイル名が使われます。

| コンポーネント | 用途 |
| --- | --- |
| `base_os` | rootfs の一括更新。 `swdesc_tar --base-os` でも指定できる |
| `extra_os.<名前>` | rootfs の差分更新。 `--extra-os` でコンポーネント名に接頭辞を付けられる |
| コンテナ名など任意の名前 | rootfs を変更しないコンテナやユーザーデータの更新 |

各コンポーネントは未導入か、バージョンが上がる場合に適用されます。既定ではダウングレードを拒否します。 `--install-if=different` では値が異なれば適用するため、古いバージョンも対象になります。現在の値は `/etc/sw-versions` で確認します。複数コンポーネントを含む SWU では一部のみ適用されることがあります。書式は `x[.y[.z[-t]]]` または各項が 0〜65535 の `x.y.z.t` です。独自のサフィックスにはベンダーが使用する `-at.<数字>` を避けます。

| 用途 | コマンドと注意点 |
| --- | --- |
| ファイルを配置する | `swdesc_files` はファイルやディレクトリ、`swdesc_tar` は既存 tar を展開する。 `--dest` で展開先、`swdesc_files --basedir` でアーカイブ内の相対パスの基準を設定する。OS の更新では既定が `/`、通常のアプリ用コンポーネントでは `/var/app/rollback/volumes/` が基準になる。所有者・モード・時刻を残すには `--preserve-attributes` を使う（`base_os` では自動適用） |
| 更新先で処理する | `swdesc_command`、`swdesc_script`、`swdesc_exec` を選ぶ。 `swdesc_exec` では転送したファイルを `$1` で参照する。更新先のマウントに対して処理するため `persist_file` や `sync` は不要。コマンドが失敗すると更新も失敗する |
| 稼働中の面で処理する | `swdesc_command_nochroot`、`swdesc_script_nochroot`、`swdesc_exec_nochroot` は更新先で処理できない特殊な場合に限る。稼働中の環境を直接変更し、起動不能になる可能性がある |
| コンテナを配布する | `swdesc_embed_container` は tar を同梱、`swdesc_usb_container` は別置きの tar を展開、`swdesc_pull_container` は更新先でレジストリから取得する |
| コンテナ構成を初期化する | `swdesc_option CONTAINER_CLEAR` は既存の全コンテナと `/etc/atmark/containers/*.conf` を削除する。通常運用では未使用イメージが自動で削除される |

原典 §6.4.11 には、`enable_sshd.desc` による SSH の有効化、`OS_update.desc` を使った自作 ABOS の更新、`POST /boot` と `POST /lib/modules` による既存カーネルの保持、`network_settings.desc` による設定の例があります。NetworkManager の `.nmconnection` を配る場合はモードを `0600` にします。独自 ABOS のバージョンによっては、その後ベンダーの更新が適用されないことがあります。

## 更新完了後の挙動

| `swdesc_option POST_ACTION=` の値 | 完了後の動作 |
| --- | --- |
| `reboot` | 本体を再起動する。既定値 |
| `container` | コンテナのみを更新したときにコンテナを再起動する。ABOS の一括更新や `--extra-os` による変更を伴う場合は本体が再起動する |
| `poweroff` | 本体をシャットダウンする |
| `wait` | 自動再起動を行わず、次回起動時に更新先に切り替える |

端末側の既定動作は `/etc/atmark/baseos.conf` の `MKSWU_POST_ACTION` で変更できます。SWU 側に設定がある場合はそちらが優先されます。 `NOTIFY_STARTING_CMD`、`NOTIFY_SUCCESS_CMD`、`NOTIFY_FAIL_CMD` ではインストール中、成功、失敗を通知するコマンドを指定できます。

## 署名と暗号化

`mkswu` は作業用 PC の署名鍵と証明書を使って、SWU 内の命令ファイル `sw-description` に署名します。A9E の `swupdate` は `/etc/swupdate.pem` の証明書で署名を検証し、SHA-256 のチェックサムでペイロードの完全性を確認します。署名を検証できない SWU はインストールできません。[初期設定 SWU の導入](abos.md#初期設定のインストール) も参照してください。

`mkswu --init` で暗号化を有効にするとペイロードは AES で暗号化されます。コマンドやメタデータを含む `sw-description` は平文のため、ネットワークで配信する場合は HTTPS などで通信経路も保護します。

| 作業用 PC の `~/mkswu/mkswu.conf` | 用途 |
| --- | --- |
| `DESCRIPTION` | ログに残すイメージの説明 |
| `PRIVKEY` / `PUBKEY` | 署名鍵と証明書のパス。 `PUBKEY` は複数の証明書をカンマで区切れる |
| `PRIVKEY_PASS` | 自動処理用のパスフレーズ指定。原典は他プロセスから値が見える可能性のある `pass:` や `env:` より `file:` を推奨する |
| `ENCRYPT_KEYFILE` | ペイロード暗号化に使う鍵ファイル |

## 署名鍵と証明書を切り替える

1. 作業用 PC で `mkswu --genkey` を実行します。新証明書が `PUBKEY` に加わり、次に使う鍵が `NEW_PRIVKEY` に記録されます。この段階の署名には既存の `PRIVKEY` を使います。
2. `UPDATE_CERTS=yes` と新旧両方を含む `PUBKEY` を設定し、`POST_ACTION=container` 以外で既存鍵により署名した SWU を配布します。各端末の `abos-ctrl certificates list` で新証明書が登録されたことを確認します。
3. 配布対象で新証明書を確認できたら、`PRIVKEY` を新しい鍵に切り替えます。旧証明書を削除する場合は `PUBKEY` から外し、`UPDATE_CERTS=yes` の SWU を適用して、同じコマンドで確認します。証明書更新時には、メーカー管理分を除き `PUBKEY` の一覧にない証明書が削除されます。

## インストールに失敗したとき

`/var/log/messages` の `swupdate` のエラーを確認します。例えば `Signature verification failed` では署名と機器側の証明書を照合し、空き容量不足や SWU 内容の不備は各メッセージで原因を絞ります。SWU の検証・書き込みに失敗した場合の対処は [メーカーの SWUpdate FAQ](https://armadillo.atmark-techno.com/faq/swupdate-troubleshooting-abos)、更新先に切り替わった後の起動不良は [ロールバック](rollback.md) を参照してください。
