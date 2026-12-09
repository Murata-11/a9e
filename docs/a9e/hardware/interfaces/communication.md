# 通信インターフェース

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。型番と搭載機能は[製品ラインアップ](../specifications.md#製品ラインアップ)、端子と LED の位置は[外部ポートとケース](../ports.md)を参照してください。

| 通信方式 | 適用条件と端子 | OS 上の入口 | 原典 |
| --- | --- | --- | --- |
| Ethernet | 全モデル、CON2（RJ-45） | `eth0` | [§3.6.2、pp.149–150](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=149) |
| 無線 LAN | WLAN/BT/TH コンボモジュール搭載モデル、ANT1 | `mlan0`（STA）、`uap0`（AP） | [§3.6.3、pp.150–151](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=150) |
| Bluetooth | 同コンボモジュール搭載モデル、ANT1 | `hci0` | [§3.6.4、pp.151–153](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=151) |
| TH | 同コンボモジュール搭載モデル、ANT1 | `wpan0` | [§3.6.5、pp.153–156](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=153) |
| LTE | Cat.1 bis 搭載モデル、CON7（nanoSIM）と ANT2 | `ppp0`、AT コマンド用 `/dev/ttyCommModem` | [§3.6.6、pp.156–158](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=156) |
| Wi-SUN | Wi-SUN 拡張基板搭載モデル。AG9134-C03D0 は内蔵アンテナ、AG9124-C06D0 は ANT1 | `/dev/ttyLP3` | [§3.6.19、pp.185–188](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=185) |
| EnOcean | UART 接続の EnOcean 機器を使う場合 | 対応する UART。原典例は `/dev/ttyLP2` | [§3.6.21、pp.189–190](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=189) |

[RS-485](peripherals.md#uart-と-rs-485) と [USB シリアル](peripherals.md#usb-ホスト) は周辺機器インターフェースを参照してください。

## Ethernet

CON2 は 10BASE-T / 100BASE-TX、全二重・半二重、自動ネゴシエーション、AUTO-MDIX に対応します。カテゴリ 5 以上のケーブルを使用します。信号配列と未使用ペアの終端は[表 3.21（p.149）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=149)を参照してください。

緑の LED は 100 Mbps で点灯し、10 Mbps または未接続で消灯します。黄の LED はリンク確立で点灯、送受信中に点滅します。リンクの有無は黄の LED で確認します。[表 3.22・図 3.84（p.150）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=150)

DHCP または固定 IP、ゲートウェイ、DNS は [ABOS のネットワーク設定](../../os/network.md#用途から設定箇所を選ぶ)で設定します（原典 §3.8、§6.16.4）。

## 無線 LAN

LBES5PL2EL は IEEE 802.11a/b/g/n/ac/ax に対応し、最大リンク速度は 601 Mbps です。インフラストラクチャモード（STA/AP）とアドホックモードに対応し、原典のチャンネル範囲は 2.4 GHz が 1–13、5 GHz が 36–48、52–64、100–140 です。ファームウェアは `linux-firmware-imx-wifi-iw612` に含まれます。

ANT1 には RP-SMA オスのアンテナを接続します。50 Ω 同軸ケーブルで延長するとケーブル損失が生じます。同じ端子を Bluetooth と TH にも使用します。[§3.6.3.1（p.150）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=150)

子機側の SSID・認証設定、AP 側の SSID・パスフレーズや IP 設定は [WLAN 設定](../../os/network.md#wlan)を参照してください（原典 §3.8.8、§6.16.6–§6.16.7）。

## Bluetooth と TH

**Bluetooth と TH（IEEE 802.15.4）は同時に使用できません。** どちらもコンボモジュールと ANT1 を使用します。

- **Bluetooth** はバージョン 5.3、Low Energy、EDR に対応します。原典の環境では BlueZ などのディストリビューション提供パッケージは Coded PHY（Long Range）に非対応です。標準出荷状態のホストには BlueZ が入っていないため、原典ではコンテナをホストネットワーク（`set_network host`）と `NET_ADMIN` で起動し、コンテナ内に BlueZ を導入し、`dbus-daemon --system` と `bluetoothd` を起動してから `bluetoothctl` でスキャン・ペアリングします。[§3.6.4、図 3.85–3.87（pp.151–153）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=151)
- **TH（Thread）** はコンテナにホストネットワーク、`NET_ADMIN`、`NET_RAW` を設定し、`/dev/spidev0.0`、`/dev/gpiochip2`、`/dev/gpiochip5`、`/dev/net/tun` を渡します。コンテナ内で `openthread-nxp-iwxxx` を使い、`ot-daemon` の SPI・リセット・割り込み設定を原典例に合わせます。ネットワークを構築する場合と既存ネットワークへ参加する場合の `ot-ctl` 設定はそれぞれ図 3.90、図 3.91 を参照してください。[§3.6.5.3、図 3.88–3.91（pp.153–156）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=153)

## LTE

SIMCom SIM7672G または SIM7672JP を搭載します。CON7 の nanoSIM は切り欠きを奥（挿入方向）に、刻印面を上にして挿入します。ANT2 には SMA オスのアンテナを接続します。50 Ω 同軸ケーブルの延長による損失と、付属品以外のアンテナの認証・通信性能を確認してください。[§3.6.6.1、表 3.23・図 3.92（pp.156–157）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=156)

モデムは起動時に電源が入り、終了時に切れます。他の USB デバイスの接続により `/dev/ttyACM0` の番号は変わり得ます。AT コマンド用のリンク `/dev/ttyCommModem` は ModemManager が作成します。手動で `wwan-force-restart`（リセット・電源投入）または `wwan-poweroff` を実行する場合は、リセット処理の重複を避けるために LTE 再接続サービスを先に停止します。[§3.6.6.2–§3.6.6.3、図 3.93–3.94（p.158）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=158)

APN、認証、SIM 契約に応じたプロファイルと再接続サービスの設定は [WWAN（LTE）](../../os/network.md#wwanlte)を参照してください（原典 §3.8.7、§6.16.5）。

## Wi-SUN と EnOcean

- **Wi-SUN** は DDL D15-0013 を使用し、B ルート、HAN、Enhanced HAN に対応します（sleeping end device support を除く）。AG9124-C06D0 の ANT1 は SMA オスのアンテナを接続し、50 Ω 同軸ケーブルで延長できます。コンテナには `add_devices /dev/ttyLP3` を設定し、115200 bps、8N1、フロー制御なしでコマンドを送受信します。電源制御用の `/sys/devices/platform/wisun-power-en-with-reset/state` は既定が `enabled` で、`disabled` でオフにできます。モジュールのコマンド一覧は表 3.46 を参照してください。[§3.6.19（pp.185–188）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=185)
- **EnOcean** は接続した UART に対応するデバイスファイルを `add_devices` でコンテナに渡します。原典の例は `/dev/ttyLP2` です。CON10 経由で UART を割り当てる場合は[拡張基板と CON10](peripherals.md#拡張基板と-con10)の信号レベルとマルチプレクス表を確認してください。[§3.6.21、図 3.143（pp.189–190）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=189)

## BTO で外付けアンテナを使う

BTO で WLAN/BT/TH コンボモジュールまたは LTE モジュールを非搭載にした構成では、対応する ANT1 または ANT2 を拡張基板の無線モジュールに接続できます。基板の U.FL 端子の位置は図 3.62（p.125）、ケースとアンテナの寸法は §3.4.6（pp.133–139）を参照してください。BTO で RP-SMA メスまたは SMA メスを選択できます。

```mermaid
flowchart LR
    subgraph Extension["拡張基板"]
        Radio["無線モジュール"] --- RF["U.FL などの端子"]
    end
    subgraph A9E["A9E 基板側"]
        UFL["基板上の U.FL"] --- ANT["ANT1"]
    end
    RF ---|同軸ケーブル| UFL
    ANT --- Antenna["外付けアンテナ"]
```
出典 [原典 §3.4.4.5、図 3.60（p.124）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=124)。ANT1 は WLAN/BT/TH コンボモジュールを非搭載にした場合に使用します。

```mermaid
flowchart LR
    subgraph Extension["拡張基板"]
        Radio["無線モジュール"] --- RF["U.FL などの端子"]
    end
    subgraph A9E["A9E 基板側"]
        UFL["基板上の U.FL"] --- ANT["ANT2"]
    end
    RF ---|同軸ケーブル| UFL
    ANT --- Antenna["外付けアンテナ"]
```
出典 [原典 §3.4.4.5、図 3.61（p.125）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=125)。ANT2 は LTE モジュールを非搭載にした場合に使用します。
