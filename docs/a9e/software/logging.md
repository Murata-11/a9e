# A9E のログを保存・確認する

通信やアプリケーションの挙動を調べるには `/var/log/messages`、更新やロールバックの履歴を追うには `/var/at-log/atlog` を確認します。障害調査に備え、アプリケーションのログも保存する設計にします。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §3.7.4–§3.7.4.3 | [196–199](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=196) | [ログの参照先](#ログの参照先)、[コンテナのログを保存する](#コンテナのログを保存する) |
| §3.7.4.4–§3.7.4.6 | [199–201](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=199) | [ログ設計とあわせて確認する設定](#ログ設計とあわせて確認する設定) |
| §6.31.1–§6.31.4 | [581–582](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=581) | [動作ログを取り出す](#動作ログを取り出す) |
| §6.31.5–§6.31.6 | [582–583](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=582) | [ログの参照先](#ログの参照先)、[ABOS Web でログを確認する](#abos-web-でログを確認する) |

## ログの参照先

| 調べたい内容 | 現行ファイル | ローテート先 | 最大ファイルサイズ |
| --- | --- | --- | --- |
| Ethernet、LTE、WLAN などの通信や通常のシステムログ | `/var/log/messages` | `/var/log/messages.0` | 4 MiB |
| LTE 再接続サービスの動作。LTE 搭載モデルでサービスが稼働し、ABOS 3.19.1-at5 以降の場合 | `/var/log/connection-recover.log` | `/var/log/connection-recover.log.0` | 128 KiB |
| Armadillo Twin Agent の動作 | `/var/log/armadillo-twin-agent/agent_log` | `/var/log/armadillo-twin-agent/agent_log.1` | 1 MiB |
| インストール済みバージョン、SWUpdate の実行日とバージョン変更、`abos-ctrl` や U-Boot によるロールバック日、ウォッチドッグによる再起動日 | `/var/at-log/atlog` | `/var/at-log/atlog.1` | 3 MiB |

各ログの保持は現行と直前の最大 2 ファイルです。次のローテートで直前のファイルが上書きされます（§6.31.2、§6.31.5、表 6.42）。

## コンテナのログを保存する

ABOS の `syslogd` を使う場合は、コンテナ自動起動設定 `/etc/atmark/containers/<コンテナ名>.conf` に `add_volumes /dev/log:/dev/log` を追加し、`podman_start <コンテナ名>` で起動します。ホストの UNIX ドメインソケット `/dev/log` がコンテナから使えるようになります。

- シェルではコンテナ内で `logger -t example "Test log message"` を実行します。
- Python ではコンテナ内の `logging` に `logging.handlers.SysLogHandler(address="/dev/log")` を設定します。原典の Alpine コンテナ例では `apk add python3` で Python を導入します。
- ホストで `tail -n 1 /var/log/messages` を実行して受信を確認します。ローテートと古いログの削除は `syslogd` が行います。

保存先やサイズを変更するときは、出力先ディレクトリを作成し、ホストの `/etc/conf.d/syslog` に `SYSLOGD_OPTS` を設定します。原典の例は `SYSLOGD_OPTS="-t -s 8192 -O /var/app/volumes/log/messages"` です。`-s` はサイズ設定、`-O` は出力先です。適用前に実機の `syslogd --help` で `-s` の単位を確認してください。原典の図 3.155 の説明はバイト表記ですが、BusyBox の `syslogd` は KB 単位で受け取ります。設定は `persist_file -P /etc/conf.d/syslog` で永続化し、`rc-service syslog restart` で反映して変更先のファイルを確認します。

アプリケーションが自分でファイルに書く場合は、ホストの `/var/app/volumes` 配下に保存します。コンテナからは該当ディレクトリをマウントして使い、パーティション容量に合わせてローテートと古いログの削除を実装します。[設定とデータの永続化](../os/persistence.md)

## 動作ログを取り出す

- ABOS が起動する場合は `/var/at-log/atlog` を任意のディレクトリにコピーします。過去分が必要なら `atlog.1` も確認します。各行の形式は `日時 armadillo ログレベル 機能: メッセージ` です（図 6.238、p.582）。
- eMMC のルートファイルシステムが壊れて起動できない場合は、ログ用パーティションが残っていれば [microSD から起動](../hardware/interfaces/peripherals.md#microsd-と起動先)して取り出せます。
- `/var/at-log` はルートファイルシステムと別の eMMC 汎用パーティション（GPP）`/dev/mmcblk0gp1` です。起動時に自動検査され、論理障害が見つかった場合はデータを `/dev/mmcblk0gp2` にコピーした後、`gp1` を FAT でフォーマットします。

## ABOS Web でログを確認する

[ABOS Web](../os/network.md#abos-web-にアクセスする)の「設定管理」→「ログ情報」を開きます。「ログを表示する」は `/var/log/messages` の最新 200 行を表示します。「ログをダウンロードする」は `/var/log` と `/var/at-log` をまとめた圧縮ファイルを取得します。

## ログ設計とあわせて確認する設定

- **ウォッチドッグ**。i.MX 8ULP の WDOG は U-Boot が有効にし、標準タイムアウトは 10 秒です。キックが途絶えるとシステムがリセットされます。設定は `ioctl` で変更でき、停止はできません。API は Linux カーネルの `Documentation/watchdog/watchdog-api.rst` を参照してください（§3.7.4.4）。
- **コンテナへの識別情報の受け渡し**。起動設定の `add_armadillo_env` で LAN1（`eth0`）の MAC アドレスやシリアル番号などを環境変数に渡せます。任意の値は `add_args --env=MY_ENV=my_value` で設定し、コマンド出力を使う場合は値に `$(コマンド)` を指定します（§3.7.4.5）。
- **既定で開くポート**。ABOS Web は TCP 58080、avahi（mDNS）は UDP 5353 を使います。使わないサービスは停止します。ABOS Web の停止・起動は原典 §6.12.10–§6.12.11、avahi の停止・登録解除・永続化と再開は図 3.158–3.159（p.201）を参照してください。
