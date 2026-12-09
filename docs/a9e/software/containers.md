# コンテナの構成・起動設定・基本操作

A9E では、アプリケーションとその実行環境をコンテナイメージとして配布し、Armadillo Base OS（ABOS）上で Podman を使ってコンテナを作成・実行します。手動で起動を試す場合は A9E のホスト上で操作し、運用機への配布・更新には [SWUpdate](../os/swupdate.md) を使います。ATDE でイメージに組み込むファイルは [コンテナ内ファイルの配置と操作](container-files.md) を参照してください。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §6.9–§6.9.2 | [385–400](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=385) | [イメージとコンテナ](#イメージとコンテナ)、[基本操作](#基本操作)、[イメージを導入・更新する](#イメージを導入更新する) |
| §6.9.3 | [400–402](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=400) | [関連データを一括削除する](#関連データを一括削除する) |
| §6.9.4 | [402–412](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=402) | [起動設定](#起動設定)、[ホストとコンテナの境界](#ホストとコンテナの境界) |
| §6.9.5–§6.9.6 | [412–415](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=412) | [イメージを導入・更新する](#イメージを導入更新する) |
| §6.9.7–§6.9.8 | [415–420](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=415) | [ネットワークとサーバー](#ネットワークとサーバー) |
| §6.9.9–§6.9.10 | [420–422](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=420) | [ホストとコンテナの境界](#ホストとコンテナの境界) |

## イメージとコンテナ

イメージはアプリケーションとライブラリなどの実行環境をまとめたひな型です。コンテナは、そのイメージを基に、名前や実行コマンド、アクセスできるデバイスなどを指定して作成する実行単位です。同じイメージから複数のコンテナを作成でき、コンテナは ABOS のカーネルを共有しながら分離されたユーザー空間で動作します（§6.9.1–§6.9.2.1、pp.386–387）。

### 最小構成で起動する

A9E のホスト上に `/etc/atmark/containers/my_container.conf` を作り、次の項目を設定します。イメージ取得にはレジストリーへの接続が必要です。

```sh
set_image docker.io/alpine
set_command ls /
```

```mermaid
flowchart TD
    Config["A9E ホストで設定を作成<br/>/etc/atmark/containers/my_container.conf<br/>set_image docker.io/alpine<br/>set_command ls /"]
    Pull["podman pull docker.io/alpine<br/>イメージを取得"]
    Start["podman_start my_container<br/>コンテナを作成し、内部で ls / を実行"]
    Logs["podman logs my_container<br/>コンテナ内の / の一覧を確認"]
    Config --> Pull --> Start --> Logs
```

出典は [v1.18.0 §6.9.2.1 図 6.34「コンテナを作成する実行例」、p.386（手順と注記は pp.386–387）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=386) です。図中の実行例を実行順に示しています。

既定の取得設定では、イメージが手元にないと起動はエラーになります。起動に失敗した場合は `podman_start -v my_container` で実際の `podman run` の引数を確認し、`podman logs my_container` で出力を確認します。初期状態での直接編集やイメージの取得はメモリー上の変更です。再起動後も試す場合は [設定とイメージの保存先](container-files.md#起動設定と実行時データの保存先) を確認してください。

## 基本操作

以下は A9E のホストで実行する操作です（§6.9.2.2–§6.9.2.10、pp.387–394）。

| 目的 | コマンド・注意点 |
| --- | --- |
| 一覧を見る | `podman images` はイメージ、`podman ps` は実行中のコンテナ、`podman ps -a` は停止済みを含むコンテナを表示します。 |
| 作成済みのコンテナを起動・停止する | `podman start <名前>` で起動し、`-a` を付けると出力を接続先で確認できます。停止は `podman stop <名前>` です。起動設定から作成して起動する場合は `podman_start <名前>` を使います。 |
| 実行中のコンテナ内で操作する | `podman exec -it <名前> sh` でシェルを起動します。シェルから抜けるには `exit` を使います。 |
| 変更をイメージに残す | `podman commit <名前> <イメージ名>:<タグ>` でコンテナ内の差分をイメージとして保存できます。繰り返すとイメージが肥大化するため、再現可能なビルドには Dockerfile、継続的に書き込むデータには [ボリューム](container-files.md#起動設定と実行時データの保存先) を使います。 |
| 個別に削除する | 停止したコンテナは `podman rm <名前>` で削除します。イメージは、それを使うコンテナを先に削除し、`podman rmi <イメージ ID>` で削除します。SWU で導入した読み取り専用イメージを開発時に削除する場合は `abos-ctrl podman-rw rmi` を使います。 |

## 起動設定

ABOS はホストの `/etc/atmark/containers/*.conf` を読み、ブート時の自動起動に使います。ファイル名から拡張子を除いた名前を `podman_start` に渡します。再起動後も使う設定とイメージは保存が必要です。設定の一覧はホスト上の `podman_start --long-help` でも確認できます（§6.9.4、p.402）。

| 設定項目 | 用途・適用条件 | 原典 |
| --- | --- | --- |
| `set_image`、`set_command` | イメージ名を指定します。展開済み rootfs を使う場合は `set_image --rootfs <パス>` を指定します。コマンドを省略するとイメージの既定値を使います。 | §6.9.4.1、p.402、§6.9.4.18、p.410 |
| `set_autostart` | 省略時はブート時に自動起動します。`no` なら自動起動せず `podman_start <名前>` で起動します。`create` ならブート時に作成まで行い、`podman start <名前>` で起動できます。更新時のイメージの自動削除を避けるため、自動起動しないイメージも設定ファイルに記載します。 | §6.9.4.17、pp.409–410 |
| `set_pull` | 既定値は `never` で未取得ならエラーになります。`missing` は未取得時のみ取得し、`always` は起動前に毎回更新を確認します。 | §6.9.4.11、p.407 |
| `set_restart` | 停止時の再起動方針です。既定値は `on-failure` で、`always` や `no` も指定できます。`podman stop` または `podman kill` で手動停止した場合は再起動しません。 | §6.9.4.12、pp.407–408 |
| `set_readonly yes` | コンテナのファイルシステムの書き込みを禁止して tmpfs の消費を抑えます。既定は書き込み可能です。アプリケーションが書き込むパスと [ボリューム](container-files.md#起動設定と実行時データの保存先) を確認してから選びます。 | §6.9.4.10、p.407 |
| `add_ports`、`set_pod`、`set_network`、`set_ip` | ポート転送、所属する pod、ネットワーク、固定 IP を指定します。設定先は [ネットワークとサーバー](#ネットワークとサーバー) を参照してください。 | §6.9.4.2、pp.402–403、§6.9.4.7–§6.9.4.9、pp.406–407 |
| `add_devices`、`add_hotplugs`、`add_volumes` | ホストのデバイス、起動後に挿抜するデバイス、ホスト側の保存領域をコンテナに公開します。 | §6.9.4.3–§6.9.4.5、pp.403–406 |
| `add_armadillo_env` | 製品名、シリアル番号などを環境変数として渡します。ABOS 3.18.5-at.7 以降で使えます。 | §6.9.4.6、p.406 |
| `set_init no`、`set_log_max_size` | 前者はシグナルを中継する `podman-init` を無効化します。PID 1 のシグナルの扱いに注意してください。後者は `/run` の Podman ログの上限を指定し、超えるとログがクリアされます。既定は 1 MB です。 | §6.9.4.13–§6.9.4.14、p.408 |
| `add_hook`、`add_pre_command` | 前者は Podman の指定ステージでコマンドを実行します。原典記載の ABOS 3.19.1-at.4 では `set_restart` による再起動時の `poststop` は最初の停止時のみ実行されます。後者は ABOS 3.20.3-at.5 以降で起動直前にホストで実行し、一つでも失敗すると起動しません。 | §6.9.4.15、p.408、§6.9.4.19、p.410 |
| `set_healthcheck` | ABOS 3.19.2-at.5 以降で正常性を定期確認します。既定は 1 分間隔、3 回連続失敗でコンテナを初期状態から再起動します。アクションには停止、本体再起動、ロールバックなども選べます。 | §6.9.4.16、pp.408–409 |
| `create_abosweb_token` | ABOS 3.23.3-at.5 以降で、コンテナ起動ごとに指定権限の ABOS Web REST API トークンを作ります。 | §6.9.4.20、pp.410–412 |
| `add_args` | 起動設定の専用項目にない引数を `podman run` に渡します。pod や network の設定で使う場合は、それぞれの作成コマンドに渡します。 | §6.9.2.12–§6.9.2.13、pp.395–396、§6.9.4.21、p.412 |

## ホストとコンテナの境界

- **ファイル**。ホスト側の起動設定とコンテナイメージ、コンテナ内の設定ファイル、実行時の書き込み先はそれぞれ配置が異なります。共有・永続化するパスを `add_volumes` で明示します。[配置と保存先](container-files.md)
- **デバイス**。`add_devices <ホストパス>:<コンテナパス>` で公開し、起動後の挿抜が必要な場合は `add_hotplugs` に `input`、`video4linux`、`sd` などを指定します。全権限と全デバイスを公開する `--privileged` は開発時に限り、運用時は必要なアクセスだけを渡します（§6.9.2.18、p.400、§6.9.4.3–§6.9.4.5、pp.403–406）。
- **ホストの設定**。原典は [ABOS Web REST API](../os/network.md#rest-api-で設定する) を推奨しています。`create_abosweb_token` はホスト側の `/var/run/abos-web/tokens/` にトークンを生成し、コンテナ内の環境変数から参照できるようにし、サーバー証明書を `/run/abosweb.crt` にマウントします（§6.9.4.20、pp.410–412）。
- **他のコンテナの管理**。必要な場合はホスト側の Podman サービスを有効にし、`/run/podman` をコンテナにマウントして `podman --remote` を使います。このソケットはホストの Podman を管理できるため、公開先を管理を担当するコンテナに限定します（§6.9.2.14、pp.396–397）。
- **電源操作と異常検知**。コンテナからホストの BusyBox init にシグナルを送って停止・再起動する手順には、`add_args --pid=host` による PID 名前空間の共有が必要です。ハードウェアウォッチドッグを利用する場合は `add_devices` で `/dev/watchdogN` を渡します。原典の `/dev/watchdog0` の例では、タイマーの起動後に 60 秒間キックされないと本体が再起動します（§6.9.9–§6.9.10、pp.420–422）。

## ネットワークとサーバー

| 用途 | 設定・確認方法 |
| --- | --- |
| コンテナの IP を確認する | ホストの `podman inspect <名前>` またはコンテナ内の `ip addr show eth0` を使います（§6.9.7.1、pp.415–416）。 |
| 外部からコンテナへ接続する | 例えば `add_ports 8080:80` ではホストの TCP 8080 からコンテナの 80 に転送します。UDP は `/udp` を付けます。pod を使う場合は pod 側に設定します（§6.9.4.2、pp.402–403）。 |
| ネットワーク名前空間を共有する | `set_type pod` の設定ファイルを作り、コンテナの `set_pod <名前>` で参加します。同じ pod のコンテナは `localhost` で通信できます。ポート、ネットワーク、IP は pod 側に設定します（§6.9.2.12、p.395）。 |
| 別のサブネットや固定 IP を使う | 既定の `10.88.0.0/16` と既存ネットワークが重複するときなどは、`set_type network` に続けて `set_subnet <CIDR>` を設定したネットワークを作成します。コンテナ側で `set_network <名前>` と必要に応じて `set_ip <アドレス>` を指定します。`set_network none` はループバックのみ、`set_network host` はホストのネットワーク名前空間を使用します（§6.9.2.13、p.396、§6.9.4.8–§6.9.4.9、pp.406–407、§6.9.7.2、pp.416–417）。 |

Alpine の構築例は HTTP（Apache、lighttpd）、FTP（vsftpd）、Samba、SQLite を用途別に参照できます。サービスを外部へ公開する場合は、サービスの待ち受けとホストからの転送設定を確認します。[§6.9.8、pp.417–420](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=417)

## イメージを導入・更新する

- **ABOSDE で標準イメージを導入する**。インストール用プロジェクトを作成し、`Generate at-debian-image container setup swu` または `Generate alpine container setup swu` を実行し、`container_setup/` 以下に生成された SWU を A9E にインストールします。ABOSDE では SBOM（ソフトウェア部品表）も生成されるため、リリース時は SBOM の設定ファイルと `.desc` の内容を確認します（§6.9.5.1、pp.412–414、§6.9.6、p.415）。
- **ビルドや取得を手動で試す**。Dockerfile と `podman build` でビルドを再現でき、配布済みの tar は `podman load -i` で読み込めます。A9E 向けに準備するイメージはアーキテクチャ（arm64）を確認します。開発中に eMMC を使う場合は `abos-ctrl podman-storage --disk` へ切り替え、運用時は既定の `--tmpfs` に戻します。`abos-ctrl podman-storage` でコピーを選ぶと、書き込み可能な領域から読み取り専用領域へイメージを取り込めます。SWUpdate 時は、起動設定に記載されていない不要な読み取り専用イメージが自動で削除されます（§6.9.2.7、pp.390–391、§6.9.2.16–§6.9.2.17、pp.397–400、§6.9.5.2–§6.9.5.3、p.414）。
- **運用機へ配布する**。`podman image save` で作った tar を SWU に組み込む（`swdesc_embed_container`）、USB に置く（`swdesc_usb_container`）、またはレジストリーから取得させる（`swdesc_pull_container`）方式があります。差分配布には `podman_partial_image` を利用できます。SWUpdate で導入したイメージは app パーティションの読み取り専用領域に展開されます（§6.9.2.7、pp.390–391、§6.9.2.15–§6.9.2.17、pp.397–400）。[更新対象から方式を選ぶ](../os/swupdate.md#更新対象から方式を選ぶ)

## 関連データを一括削除する

全コンテナとイメージを初期化する場合は ABOSDE の `Generate Container Clear Swu` で `~/mkswu/container_clear.swu` を生成・インストールする方法と、ホストから `abos-ctrl container-clear` を実行する方法があります。ログやデータベースを含む両方のボリューム領域、起動設定も削除対象です。`/etc/sw-versions` と `/etc/swupdate.watch` の `container` を含む行も削除されます。個別に削除する場合は [基本操作](#基本操作) を参照してください。[§6.9.3、pp.400–402](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=400)
