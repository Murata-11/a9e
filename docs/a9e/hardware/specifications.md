# 製品ラインアップと主要仕様

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | 内容 |
| --- | --- | --- |
| §2.2–§2.2.2 | [46–48](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=46) | ラインアップ、開発セット、量産用 |
| §2.3 | [48–52](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=48) | 型番別の仕様、消費電力 |
| §2.5 | [56–58](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=56) | モデル別ブロック図 |
| §2.6 | [59](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=59) | ストレージの種類とデバイス名 |

## 製品ラインアップ

全モデルに有線 LAN があり、LTE Cat.1 bis、WLAN/BT/TH、Wi-SUN の搭載構成が異なります。型番は開発セットの[表 2.1（p.47）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=47)と量産用の[表 2.2（p.48）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=48)で確認できます。

| モデル | 開発セット | 量産用（ケース付き） | LTE | WLAN/BT/TH | Wi-SUN |
| --- | --- | --- | --- | --- | --- |
| Cat.1 bis+WLAN | `AG9130-C03D0` | `AG9130-C03Z` | 搭載 | 搭載 | — |
| Cat.1 bis | — | `AG9120-C02Z` | 搭載 | — | — |
| WLAN | `AG9110-C01D0` | `AG9110-C01Z` | — | 搭載 | — |
| LAN | `AG9100-C00D0` | `AG9100-C00Z` | — | — | — |
| Cat.1 bis+WLAN+Wi-SUN | `AG9134-C03D0` | BTO | 搭載 | 搭載 | 内蔵アンテナ |
| Cat.1 bis+Wi-SUN | `AG9124-C06D0` | BTO | 搭載 | — | 外付けアンテナ |

- 開発セットには本体、USB Type-A オス–Type-C ケーブル、AC アダプター（12 V / 2 A）、搭載機能に対応した外付けアンテナが付属します。AG9124-C06D0 には LTE 用と同じアンテナが Wi-SUN 用としてもう 1 本付属します。
- 量産用はケース付き本体と対応するアンテナのセットです。量産ボードはケースなしです。モジュール構成やケースの有無、部品実装、ROM イメージ書き込み、AC アダプター同梱などは [BTO サービス](https://armadillo.atmark-techno.com/services/customize/bto) で指定できます。

## 主要仕様

型番別の数値と注記は[表 2.3（pp.49–50）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=49)、[表 2.4（pp.50–51）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50)、[表 2.5（pp.51–52）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=51)にあります。

| 項目 | 共通仕様 |
| --- | --- |
| SoC | NXP i.MX 8ULP。Arm Cortex-A35 × 2（800 MHz）、Arm Cortex-M33 × 1（216 MHz） |
| RAM / 内蔵ストレージ | LPDDR4x 1 GB（32 bit）、eMMC 3.8 GB（3.6 GiB、出荷時は pSLC 設定） |
| 有線 LAN | 100BASE-TX / 10BASE-T × 1、AUTO-MDIX 対応 |
| USB / SD | USB 2.0 High Speed ホスト × 1、USB Type-C シリアルコンソール × 1、microSD スロット × 1 |
| 接点入出力 / RS-485 | 接点入力 × 2（電流シンク出力に対応）、無極性の接点出力 × 2、2 線式 RS-485 × 1（Data+、Data-、GND）。内蔵 120 Ω 終端抵抗は SW3 で切り離し可能 |
| RTC / セキュアエレメント | RTC は CR1220 でバックアップ可能。最大月差 8 秒（−20～+60 ℃、経年変化を除く）。セキュアエレメントは NXP SE050 |
| 電源 / 環境 | DC 8～26.4 V、動作温度 −20～+60 ℃（結露なし）。基板 103 × 87 mm、ケース 106.2 × 90 × 32.2 mm（いずれも突起部・アンテナを除く） |

- LTE 対応モデルは nanoSIM と LTE 用外付けアンテナを使用します。WLAN/BT/TH 対応モデルは IEEE 802.11a/b/g/n/ac/ax、Bluetooth、TH に対応し、利用時は対応する外付けアンテナが必要です。
- Wi-SUN は B ルート、HAN、Enhanced HAN に対応します（sleeping end device support を除く）。Wi-SUN モデルは拡張基板が接続されているため、汎用の拡張インターフェースは使用できません。
- Wi-SUN 非搭載モデルでは、拡張端子の信号を i.MX 8ULP のピンマルチプレクスで選択します。原典の最大数は機能ごとに優先して割り当てた場合の値です（GPIO × 20、UART × 2、I2C × 2、CAN × 1、I2S × 1、TPM × 3、A/D × 7）。
- 消費電力の参考値は、全モデルのシャットダウン時が約 3 mW、ディープスリープ時が Wi-SUN 非搭載モデルで約 50 mW、Wi-SUN モデルで約 70 mW です。SMS 起床が可能な設定では LTE 搭載の Wi-SUN 非搭載モデルで約 55 mW、Wi-SUN モデルで約 75 mW です。通信時の値は型番、電波環境、接続する機器で変わります。原典の LTE 連続通信時の最大値は、電波強度が弱く周辺機器が未接続のときの参考値です。

## ブロック図

### Cat.1 bis・WLAN・LAN モデル

```mermaid
flowchart LR
    cpu["NXP i.MX 8ULP<br/>Cortex-A35 × 2（800 MHz）<br/>Cortex-M33（216 MHz）"]
    con4["CON4 microSD"] <-->|SDHC2| cpu
    con2["CON2 RJ45"] <--> phy["Ethernet PHY"]
    phy <-->|ENET0| cpu
    osc["25 MHz OSC"] --> phy
    con6["CON6 USB 2.0 ホスト Type-A"] <-->|USB0| cpu

    con1["CON1 DC ジャック"] ==>|VIN| dcdc["DC/DC"]
    dcdc ==> pmic["PMIC"]
    pmic ==>|電源 3 系統| cpu
    cpu --- clk24["24 MHz"]
    cpu --- clk32["32.768 kHz"]
    cpu <-->|DRAM 32 bit| ram["LPDDR4x 1 GB"]
    cpu <-->|SDHC0 8 bit| emmc["eMMC 3.8 GB"]
    cpu <-->|I2C6| se["セキュアエレメント"]

    cpu <-->|UART4| bridge["UART/USB"]
    bridge <--> con5["CON5 USB コンソール Type-C"]
    con5 ==>|VBUS_CNSL| bridge
    cpu <-->|I2C1| rtc["RTC"]
    rtc -->|RTC_INT/ONOFF| cpu
    con9["CON9 RTC バックアップ電池"] ==>|RTC_BAT| rtc
    sw2["SW2 起動デバイス設定"] -->|BOOT_CONFIG| cpu
    sw1["SW1 ユーザースイッチ"] -->|GPIO| cpu
    cpu -->|GPIO| led["緑色 LED：SYS / APP / WWAN"]

    con3["CON3 端子台 12 ピン"] ==>|VIN| vin["VIN 電源入力"]
    con3 <--> relay["フォトリレー × 2"]
    cpu -->|GPIO| relay
    con3 <--> opto["フォトカプラー × 2"]
    opto -->|GPIO| cpu
    con3 <--> bus((" "))
    bus <--> rs485["RS-485 トランシーバー"]
    bus --> sw3["SW3 終端抵抗設定"]
    rs485 <-->|UART0| cpu

    ant1["(1) ANT1 RP-SMA"] <--> wlan["(1) WLAN+BT+TH モジュール"]
    wlan <-->|SDHC1/UART6/SPI2/GPIO| cpu
    ant2["(2) ANT2 SMA"] <--> lte["(2) LTE モジュール"]
    sim["(2) CON7 nanoSIM"] <--> lte
    lte <-->|UART5/GPIO| cpu
    lte <-->|USB 1-1| hub["USB 2.0 ハブ"]
    hub <-->|USB1| cpu
    con10["CON10 拡張インターフェース 34 ピン"] <-->|USB 1-2| hub
    con10 <-->|GPIO/UART1,7/CAN0/I2C0,7/SPI1/ADC1/I2S1| cpu
    con10 -->|ONOFF| cpu
    con10 ==>|VIN| vin
```

出典は [v1.18.0 §2.5 図 2.12、p.57](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=57) です。

- (1) Cat.1 bis+WLAN モデルと WLAN モデルに WLAN+BT+TH モジュールと RP-SMA の ANT1 を搭載します。
- (2) Cat.1 bis+WLAN モデルと Cat.1 bis モデルに LTE モジュール、nanoSIM スロット、SMA の ANT2 を搭載します。

### Wi-SUN モデル

```mermaid
flowchart LR
    cpu["NXP i.MX 8ULP<br/>Cortex-A35 × 2（800 MHz）<br/>Cortex-M33（216 MHz）"]
    con4["CON4 microSD"] <-->|SDHC2| cpu
    con2["CON2 RJ45"] <--> phy["Ethernet PHY"]
    phy <-->|ENET0| cpu
    osc["25 MHz OSC"] --> phy
    con6["CON6 USB 2.0 ホスト Type-A"] <-->|USB0| cpu

    con1["CON1 DC ジャック"] ==>|VIN| dcdc["DC/DC"]
    dcdc ==> pmic["PMIC"]
    pmic ==>|電源 3 系統| cpu
    cpu --- clk24["24 MHz"]
    cpu --- clk32["32.768 kHz"]
    cpu <-->|DRAM 32 bit| ram["LPDDR4x 1 GB"]
    cpu <-->|SDHC0 8 bit| emmc["eMMC 3.8 GB"]
    cpu <-->|I2C6| se["セキュアエレメント"]

    cpu <-->|UART4| bridge["UART/USB"]
    bridge <--> con5["CON5 USB コンソール Type-C"]
    con5 ==>|VBUS_CNSL| bridge
    cpu <-->|I2C1| rtc["RTC"]
    rtc -->|RTC_INT/ONOFF| cpu
    con9["CON9 RTC バックアップ電池"] ==>|RTC_BAT| rtc
    sw2["SW2 起動デバイス設定"] -->|BOOT_CONFIG| cpu
    sw1["SW1 ユーザースイッチ"] -->|GPIO| cpu
    cpu -->|GPIO| led["緑色 LED：SYS / APP / WWAN"]

    con3["CON3 端子台 12 ピン"] ==>|VIN| vin["VIN 電源入力"]
    con3 <--> relay["フォトリレー × 2"]
    cpu -->|GPIO| relay
    con3 <--> opto["フォトカプラー × 2"]
    opto -->|GPIO| cpu
    con3 <--> bus((" "))
    bus <--> rs485["RS-485 トランシーバー"]
    bus --> sw3["SW3 終端抵抗設定"]
    rs485 <-->|UART0| cpu

    ant1["(1) ANT1 RP-SMA"] <--> wlan["(1) WLAN+BT+TH モジュール"]
    wlan <-->|SDHC1/UART6/SPI2/GPIO| cpu
    ant2["ANT2 SMA"] <--> lte["LTE モジュール"]
    sim["CON7 nanoSIM"] <--> lte
    lte <-->|UART5/GPIO| cpu
    lte <-->|USB 1-1| hub["USB 2.0 ハブ"]
    hub <-->|USB1| cpu
    cpu <-->|GPIO/UART1,7/I2C7| ext["拡張インターフェース"]
    ext <-->|GPIO/UART1,7/I2C7| wisun["Wi-SUN モジュール"]
    wisun <--> antSun["(2) ANT1 SMA（外付け）"]
    wisun --- intAnt["(1) Wi-SUN 内蔵アンテナ"]
```

出典は [v1.18.0 §2.5 図 2.13、p.58](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=58) です。

- (1) AG9134-C03D0 は WLAN+BT+TH モジュールを搭載し、RP-SMA の ANT1 を WLAN/BT/TH に使用します。Wi-SUN は内蔵アンテナを使用します。
- (2) AG9124-C06D0 は SMA の ANT1 に Wi-SUN 用外付けアンテナを接続します。

## 使用可能なストレージ

出典は [§2.6 表 2.8・表 2.9（p.59）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=59)です。

| デバイス | ディスクデバイス | 先頭パーティション | 接続先 |
| --- | --- | --- | --- |
| オンボード eMMC | `/dev/mmcblk0` | `/dev/mmcblk0p1` | 基板上 |
| オンボード eMMC のユーザー用 GPP | `/dev/mmcblk0gp3` | なし | 基板上 |
| microSD / microSDHC / microSDXC カード | `/dev/mmcblk2` | `/dev/mmcblk2p1` | CON4 |
| USB メモリ | `/dev/sd*` | `/dev/sd*1` | CON6（USB ホスト） |

- GPP は通常の eMMC 領域と独立したアドレス空間を持ちます。8 MiB の領域が 4 つあり、`gp0` は予約、`gp1` は動作ログ、`gp2` は動作ログ予備、`gp3` はユーザー用です。
- USB ハブ経由で複数の USB メモリを接続すると、認識順に `sda`、`sdb`、`sdc` などが割り当てられます。操作前に対象のデバイス名を確認します。
- カードのマウントやパーティション構成は[ストレージ構成と microSD の操作](../os/storage.md)、スロットの位置は[外部ポートとケース](ports.md#コネクタの位置と用途)を参照してください。
