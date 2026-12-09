# 省電力・間欠動作と起床条件

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。給電と外部電源の切断については [電源入力・電圧と温度の監視・安全な電源切断](power.md) を参照してください。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §3.7.3–§3.7.3.6 | [194–196](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=194) | [動作モードと起床条件](#動作モードと起床条件)、[状態遷移図](#状態遷移図) |
| §6.1.1 | [352–353](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=352) | [Shutdown に移行する](#shutdown-に移行する) |
| §6.1.2–§6.1.3 | [353–356](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=353) | [Deep Sleep に移行する](#deep-sleep-に移行する)、[SMS で起床する](#sms-で起床する) |
| §6.1.4–§6.1.5 | [356–359](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=356) | [コンテナ終了をトリガにする](#コンテナ終了をトリガにする)、[コンテナからスリープ秒数を指定する](#コンテナからスリープ秒数を指定する) |
| §6.1.6 | [359–360](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=359) | [遷移を一時停止または無効化する](#遷移を一時停止または無効化する) |

## 動作モードと起床条件

バッテリー駆動などで消費電力を抑えるには、Active の時間を短くし、再起動にかかる時間と必要な起床条件に応じて遷移先を選びます。

| モード | CPU | LTE モジュール（搭載モデル） | LED / 有線 LAN | USB・RS-485 など | Active に戻る条件 |
| --- | --- | --- | --- | --- | --- |
| Active | 動作 | 通信 | 動作 / 動作 | 通電 | 電源投入後に Linux が起動して到達する通常動作。 |
| Shutdown | 停止 | 停止 | 消灯 / 停止 | 停止 | 電源の切断・再接続。または `aiot-alarm-poweroff` で予約した RTC アラーム。Linux の起動が必要。 |
| Deep Sleep | 待機（Suspend-to-RAM） | 動作、LTE 通信は停止 | 消灯 / 停止 | 通電 | SW1 押下、RTC アラーム、GPIO 割り込み、USB デバイス接続、UART データ受信。Linux の再起動が不要で、数秒程度で復帰可能。 |
| Deep Sleep(SMS) | 待機（Suspend-to-RAM） | 待機、LTE データ通信は停止 | 消灯 / 停止 | 通電 | Deep Sleep の起床条件に加え、SMS 受信。SMS を受信できる LTE 構成で使用。 |

出典は [§3.7.3.1–§3.7.3.6 図 3.151・表 3.50、pp.195–196](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=195) です。CON10 の ONOFF 信号を使う構成は [外部からの電源制御](interfaces/peripherals.md#外部からの電源制御) を参照してください。

### 状態遷移図

```mermaid
flowchart TD
    Unplugged["電源未接続"]
    Shutdown("Shutdown")
    Sms("Deep Sleep (SMS)")
    Active("Active")
    Sleep("Deep Sleep")

    Unplugged -->|電源接続| Active
    Active -->|"aiot-alarm-poweroff / poweroff コマンド"| Shutdown
    Shutdown -->|RTC アラーム| Active
    Shutdown -->|電源切断| Unplugged

    Active -->|"aiot-sleep コマンド"| Sleep
    Sleep -->|"SW1 押下<br/>RTC アラーム<br/>GPIO 割り込み<br/>USB デバイス接続<br/>UART データ受信"| Active

    Active -->|"aiot-sleep-sms コマンド"| Sms
    Sms -->|"SMS 受信<br/>SW1 押下<br/>RTC アラーム<br/>GPIO 割り込み<br/>USB デバイス接続<br/>UART データ受信"| Active

    Active -. 電源切断（非推奨） .-> Unplugged
    Sleep -. 電源切断（非推奨） .-> Unplugged
    Sms -. 電源切断（非推奨） .-> Unplugged
```

出典は [v1.18.0 §3.7.3.1 図 3.151「状態遷移図」、p.195](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=195) です。

## Shutdown に移行する

通常の `poweroff` では RTC アラームを予約しません。予約起床するには [RTC の日時を設定](interfaces/peripherals.md#rtc-とユーザー入出力) してから `aiot-alarm-poweroff +300` のように実行します。現在時刻からの秒数は 180 秒以上です。RTC 未設定によるエラーが出ると Shutdown に移行しません。

## Deep Sleep に移行する

`aiot-sleep` の前に `aiot-set-wake-trigger` で起床条件を指定します。条件は OR で、SW1 は標準で有効です。原典の図 3.151 は USB デバイス接続も起床条件に挙げています。§6.1.2 のコマンド表に記載されている設定項目は以下のとおりです。

| 起床条件 | 設定例・適用条件 |
| --- | --- |
| RS-485 で UART データ受信 | `aiot-set-wake-trigger rs485 enabled`。UART0（`/dev/ttyrpmsg1`）を使用。 |
| GPIO 割り込み | `aiot-set-wake-trigger gpio enabled`。 |
| SW1 押下 | `aiot-set-wake-trigger sw1 enabled`。 |
| 外付け RTC アラーム（分単位） | `aiot-set-wake-trigger rtc enabled +300`。60 秒以上を指定し、毎分 00 秒に起床。 |
| SoC 内蔵 RTC アラーム（秒単位） | `aiot-set-wake-trigger rtc_sec enabled +45`。5 秒以上を指定。 |

RTC を起床条件に使う前に RTC の日時を設定します。`aiot-set-wake-trigger all disabled` で設定した起床要因を解除できます。SW1 による起床は残ります。

Cat.1 bis モデルで LTE 接続中に Deep Sleep を使った場合、復帰時に ping で LTE の導通を確認します。宛先は `/etc/atmark/connection-recover.conf` の `PING_DEST_IP` があればその値、なければ `8.8.8.8` です。[§3.7.3.5、p.196](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=196)

### SMS で起床する

`aiot-sleep-sms` を実行すると、SMS 受信による起床が強制的に有効になります。ほかの条件は `aiot-set-wake-trigger` で事前設定できます。送信サービスの制限やネットワーク状態で、SMS の送信や受信検知に失敗したり、検知が遅れたりするため、原典は RTC などでの周期起床との併用を推奨しています。

§6.1.3 には、LTE の省電力設定の初期値で SMS の検知から起床まで最長 3 分かかるとの記載があります。§6.16.5.2 の表 6.31 では `psm` と `edrx` の初期値はともに `disable` と記載されているため、実際の `/etc/atmark/sim7672-boot.conf` の設定を確認します。短縮が必要で両設定のいずれかが有効な場合は、無効化を検討します。[§6.16.5.2、pp.529–530](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=529)

LTE モジュール内の SMS 保存領域に空きがない場合、`aiot-sleep-sms` は SMS を 1 件削除してから移行します。必要な受信内容はコマンド実行前に別のファイルなどへ保存します。

## コンテナ終了をトリガにする

コンテナ設定の `set_command` で指定したプロセスが終了すると、終了通知をトリガに省電力モードへ移行できます。指定した条件で起床すると、コンテナも自動で開始します。ABOS の `/etc/atmark/power-utils.conf` を設定します。

| 項目 | 設定値 |
| --- | --- |
| `TARGET` | 対象コンテナ名。既定は `a9e-gw-container`。 |
| `MODE` | `NONE`（既定、間欠動作 OFF）、`SHUTDOWN`、`SLEEP`。 |
| `WAKEUP` | `RTC:秒数`、`SW1`、`GPIO`、`UART`、`SMS`。遷移先で使える条件を選ぶ。 |

例えば `MODE='SHUTDOWN'`、`WAKEUP='RTC:300'` の場合、コンテナ終了から 300～359 秒で起床します。外付け RTC の分単位アラームを使うためです。`RTC:秒数` の下限は `SHUTDOWN` で 180 秒、`SLEEP` で 60 秒です。

任意のコンテナを対象にする場合は `TARGET` を変更し、`/etc/atmark/containers/<コンテナ名>.conf` に次の終了フックを設定します。

```sh
add_hook --stage poststop -- /usr/bin/pwu_notify container_stop
```

変更した `power-utils.conf` とコンテナ設定をそれぞれ `persist_file` で保存します。[§6.1.4 表 6.2–6.4・図 6.5–6.6、pp.357–358](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=357)

### コンテナからスリープ秒数を指定する

コンテナ終了後から秒単位で待機する場合は、対象コンテナと終了通知を設定したうえで、コンテナ設定に原典の次の行を追加し、`persist_file` で保存します。

```sh
[ -e /etc/atmark/power-utils ] || mkdir /etc/atmark/power-utils
add_volume /etc/atmark/power-utils:/tmp/power-utils
```

アプリケーションは自発終了する前に、コンテナ内の `/tmp/power-utils/sleep_secs` に 5～3600 の秒数を書き込みます。このファイルがある場合はファイルの指定を優先してスリープし、指定時間後に起床してコンテナを再始動します。起床時にファイルは削除されます。ファイルがない場合は `MODE` と `WAKEUP` の設定が適用されます。[§6.1.5 図 6.7、p.359](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=359)

### 遷移を一時停止または無効化する

`aiot-sleep` と `aiot-alarm-poweroff` による遷移を、更新やデバッグ中に制御できます。

| 設定 | 動作 | 解除 |
| --- | --- | --- |
| `power-utils inhibit_sleep` | 実行した遷移コマンドをブロックする。解除後に保留中の遷移が進む。 | `power-utils allow_sleep` または再起動。 |
| `power-utils disable_sleep` | 遷移コマンドをエラー終了させる。コンテナ終了通知を受けても遷移させたくないデバッグ時に使う。 | `power-utils enable_sleep` または再起動。 |

出典は [§6.1.6 図 6.8–6.11、pp.359–360](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=359) です。
