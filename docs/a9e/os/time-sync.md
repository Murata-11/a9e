# 時刻同期

A9E のホスト OS は `chronyd` で NTP サーバーと時刻を同期します。設定と確認の方法は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) に基づきます。NTP サーバーへ到達できるネットワークが必要です。接続の設定は [ネットワーク設定](network.md) を参照してください。

| 用途 | 設定・確認箇所 | 原典 |
| --- | --- | --- |
| ブラウザで現在時刻・同期先・時刻差を確認する | [ABOS Web → 時刻設定](#abos-web-で設定する) | §6.12.5、pp.488–490 |
| 起動時・稼働中の同期先をファイルで管理する | [CLI の chrony 設定](#cli-で設定する) | §3.12、pp.241–242 |
| アプリケーションやスクリプトで時刻設定を扱う | [ABOS Web の REST API](#rest-api-で設定する) | §6.12.6.13、pp.508–509 |

## ABOS Web で設定する

トップページから「時刻設定」を開きます。「現在の状況」では現在時刻と NTP 同期状態を確認できます。

```mermaid
flowchart TD
    status["時刻設定の「現在の状況」<br/>A9E の現在時刻を表示"] --> synced{"NTP サーバーと同期中？"}
    synced -->|はい| server["サーバー IP とサーバー時刻との差を表示"]
    synced -->|いいえ| pc["未同期の表示と「PC と同期する」ボタン"]
    pc -->|ボタンを押す| adjust["A9E の時刻を作業用 PC に合わせる"]
```

出典は [§6.12.5 図 6.118・図 6.119、p.489](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=489) の状態表示と本文です。

「NTP 設定」では、稼働中の「NTP サーバー」と「起動時に時間を同期するサーバー」を別に指定します。稼働中の設定は「サーバー追加」で複数行を登録でき、空にした行は削除されます。起動時の設定を空欄にすると起動時同期が無効になります。「設定」で反映し、ABOS 標準の値は「デフォルトに戻す」で復元します。「PC と同期する」は作業用 PC の時刻を使う操作です。継続的な同期には NTP サーバーを設定します。

「タイムゾーンの設定」は ABOS ホストに適用されます。コンテナのタイムゾーンはコンテナ側で管理します。

原典は [§6.12.5、pp.488–490](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=488) です。

## CLI で設定する

ABOS 標準の設定は `/lib/chrony.conf.d/` にあります。同名のファイルを `/etc/chrony/conf.d/` に作ると、その標準ファイルに代わって読み込まれます。

| ファイル | 適用条件・設定例 |
| --- | --- |
| `/etc/chrony/conf.d/initstepslew.conf` | `chronyd` の起動時に使うサーバーを `initstepslew 10 <NTPサーバー>` のように設定。起動時の取得が不要なら空ファイルを置く |
| `/etc/chrony/conf.d/servers.conf` | サービス起動後に周期的に補正する同期先を `server <NTPサーバー> iburst` などで指定。複数行や `pool` も指定可能 |

```mermaid
flowchart TD
    boot{"起動時の時刻取得が必要？"}
    boot -->|はい| init["initstepslew.conf<br/>起動時の同期先を設定"]
    boot -->|いいえ| empty["空の initstepslew.conf<br/>を配置"]
    init --> servers["servers.conf<br/>稼働中の同期先を設定<br/>複数行または pool も可"]
    empty --> servers
    servers --> save["設定を永続化<br/>persist_file -rv /etc/chrony/conf.d"]
    save --> restart["chronyd を再起動<br/>rc-service chronyd restart"]
    restart --> verify["新しい同期先の使用を確認<br/>chronyc -n sources"]
```

出典は [§3.12 図 3.205、pp.241–242（図番号は p.242）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=241) の変更例と注記です。

設定後に `chronyc -n sources` を実行し、選択されたサーバー（原典の例では印が `^*`）を確認します。同期先が選ばれない場合は、サーバーへの経路と、ホスト名で指定している場合は DNS の名前解決を確認します。

原典は [§3.12、pp.241–242](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=241) です。

## REST API で設定する

[`curl` から ABOS Web に接続するための認証](network.md#rest-api-で設定する)を行ったうえで、操作に必要な権限を付けます。

| 用途 | メソッドとパス | 権限 | 主要な入力・出力 |
| --- | --- | --- | --- |
| 現在の同期状況を確認 | `GET /api/time/ntp_info` | `TimeView` | `time_now`（Unix 時刻）、`ntp_server_ip`（未同期は `null`）、`ntp_server_offset`（負の値は A9E が先行） |
| NTP の設定を確認 | `GET /api/time/ntp_config` | `TimeView` | `servers` と `initstepslew` |
| NTP の設定を変更 | `POST /api/time/ntp_config` | `TimeAdmin` | `servers` と `initstepslew`。省略時は変更なし、`off` で削除、`default` で ABOS 標準値に復元 |
| ホストのタイムゾーンを確認・設定 | `GET /api/time/timezone`、`POST /api/time/timezone` | 参照は `TimeView`、変更は `TimeAdmin` | `timezone`（例 `Asia/Tokyo`） |
| 現在時刻を強制設定 | `POST /api/time/set` | `TimeAdmin` | `timestamp`（Unix 時刻） |

原典は [§6.12.6.13、pp.508–509](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=508) です。

[製品ナレッジの目次](../README.md) ｜ [製品マニュアルの索引](../manual-index.md) ｜ [共通用語辞書](../../glossary.md)
