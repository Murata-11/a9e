# 周辺機器インターフェース

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。モデル別の基板上の位置は[§3.6 冒頭、図 3.79–3.82・表 3.18–3.19（pp.144–147）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=144)と[外部ポートとケース](../ports.md)を参照してください。

| 用途 | 端子・適用条件 | 原典 |
| --- | --- | --- |
| microSD | CON4。起動先は SW2 で選択 | [§3.6.1、pp.147–149](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=147)、[§3.6.15、p.179](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=179) |
| USB ホスト | CON6（Type-A、USB 2.0） | [§3.6.7、pp.158–162](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=158) |
| 接点入出力 | CON3、各 2 点。外部電源が必要 | [§3.6.8–§3.6.9、pp.163–168](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=163) |
| UART | CON5 は USB コンソール、CON3 は RS-485、CON10 は拡張用 | [§3.6.10、pp.168–171](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=168) |
| GPIO・I²C・PWM | CON10 で拡張。Wi-SUN 搭載モデルでは CON10 を使用不可 | [§3.6.11–§3.6.13、pp.171–176](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=171) |
| RTC | 基板上の RTC。バックアップ電池は CON9 | [§3.6.14、pp.176–179](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=176) |
| スイッチ・LED | SW1、SYS・APP・WWAN。WWAN LED のユーザー開放は LAN・WLAN モデル | [§3.6.16–§3.6.17、pp.179–184](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=179) |
| 拡張基板・電気的仕様 | CON10、電源・信号の定格、ケースと基板形状 | [§3.4、pp.117–139](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=117)、[§3.6.18、pp.184–185](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=184) |
| 電源入力・電圧監視 | CON1 または CON3 の電源入力。IIO で監視 | [§3.6.20、pp.188–189](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=188)、[§3.6.22、pp.190–192](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=190) |

## USB ホスト

CON6 は USB 2.0 の High-Speed（480 Mbps）、Full-Speed（12 Mbps）、Low-Speed（1.5 Mbps）に対応します。信号配列は表 3.24、VBUS の電圧と最大出力電流は[電気的仕様](#電気的仕様)を参照してください。認識されない場合は[原典 §3.9（p.230）の USB 接続許可設定](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=230)を確認します。

| 機器 | コンテナの設定 | 利用時の注意 |
| --- | --- | --- |
| USB シリアル | `add_hotplugs ttyUSB` | `/dev/ttyUSBN` の番号は接続順で変わるため、原典例では `/dev/serial/by-id/` を使う |
| USB カメラ | `add_hotplugs video4linux` | `/dev/videoN` の番号は変わり得るため、原典例では `/dev/v4l/by-id/` を使う |
| USB メモリ | ホストでマウントして `add_volumes` で共有、または `add_hotplugs sd` と `SYS_ADMIN` でコンテナ内からマウント | `/dev/sdN` は認識順で変わるため、マウント前に対象を確認する |

CON6 の VBUS は `/sys/devices/platform/usb0-vbus/state` に `enabled` または `disabled` を書き込んで切り替えます（既定は `enabled`）。コンテナの既定の `/sys` は読み取り専用なので、原典例では `add_volumes /sys` を使用します。[§3.6.7.3、図 3.95–3.104（pp.159–162）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=159)

## 接点入出力

CON3 の接点入力（DI）はフォトカプラで絶縁され、電流シンク出力の機器を接続できます。COM はプラスコモンです。接点出力（DO）は無極性のフォトリレー出力です。どちらも外部から給電します。DI の定格は DC 8–26.4 V、DO の定格は 1 点あたり最大 48 V・500 mA です。[表 3.7、表 3.12（pp.126–128）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=126)

| 信号 | CON3 のピン番号 | GPIO チップとライン |
| --- | --- | --- |
| DI1、DI2、COM | 8、9、10 | `gpiochip1` の 12（DI1）、14（DI2） |
| DO1、DO2 | 4・5、6・7 | `gpiochip1` の 0（DO1）、1（DO2） |

> 原典 §3.6.8.2 と §3.6.9.2 の本文には、同節の信号配列表と異なるピン番号の記載があります。上表は表 3.25・3.27・3.28・3.30 および内部回路図 3.105・3.109 と一致する番号を採用しています。配線時は端子名と信号配列表を照合してください。

コンテナには `add_devices /dev/gpiochip1` を設定し、libgpiod の `gpioget --numeric DI1` で入力を読み、`gpioset -t0 DO1=0` などで出力を設定します。GPIO の値は 0 が Low、1 が High です。DI が開放されている場合は 1 を読みます。[§3.6.8.3、§3.6.9.3（pp.164–168）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=164)

## UART と RS-485

- **CON5** は USB Type-C の[シリアルコンソール](../../os/serial-console.md)です。USB シリアル変換 IC を介して LPUART4 に接続され、A9E 側のデバイスは `/dev/ttyLP0` です。USB コンソールの推奨給電電圧は 3–5.25 V（標準 5 V）です。フォーマットとピン配列は[§3.6.10.1、表 3.31（p.168）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=168)を参照してください。
- **CON3** の 1–3 番ピン（DATA+、DATA-、GND）は LPUART0 を使う RS-485 です。半二重で最大 1 Mbps、ホストのデバイスは `/dev/ttyrpmsg1` です。コンテナには `add_devices /dev/ttyrpmsg1` を設定します。ポート設定が適用されるまではバスに High が出力されます。A9E が信号線の最遠端にある場合は SW3 を ON にして 120 Ω 終端を有効にします。[§3.6.10.2–§3.6.10.5、図 3.114–3.117・表 3.32–3.33（pp.169–171）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=169)
- **CON10** はピンの割り当てで UART を拡張できます。1.8 V の入出力条件を確認し、ピンと使用可能な機能を[拡張基板と CON10](#拡張基板と-con10)のマルチプレクス表で照合します。

CON3 の電線は原典の表 3.26・3.29・3.33・3.48 を参照してください。剥き長さは 5–6 mm、推奨締め付けトルクは 0.2 N·m で、使用する電線で確認してから設定します。電線の先端への予備はんだや端子台への過度な力を避け、振動・衝撃のある設置場所では定期的な増し締めを行います。

## GPIO

CON10 で最大 20 ポートを拡張できます。ホスト OS の `/dev/gpiochip0`–`/dev/gpiochip5` から対象のチップを選び、コンテナには `add_devices /dev/gpiochipN` を設定します。libgpiod の `gpiodetect`、`gpioinfo` でチップとライン名を確認します。原典例の CON10 34 番ピン（PTA14）は `gpiochip0` のライン 14（`CON10_34`）です。

GPIO の操作には libgpiod を使います。sysfs GPIO クラス（`/sys/class/gpio/`）は使用しないでください。入力・出力のしきい値やプル抵抗は[電気的仕様](#電気的仕様)を参照してください。[§3.6.11、図 3.118–3.121（pp.171–173）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=171)

## I2C

標準状態で `CONFIG_I2C_CHARDEV` が有効です。コンテナには対象の `/dev/i2c-N` を `add_devices` で渡します。原典の最大転送レートは 384 kbps です。

| バス | 用途 |
| --- | --- |
| `/dev/i2c-1` | RTC（`0x32`）、USB Hub（`0x2C`） |
| `/dev/i2c-6` | セキュアエレメント（`0x48`） |
| `/dev/i2c-7` | CON10 の 12 番（SCL）、14 番（SDA）。各信号は 4.7 kΩ で 1.8 V にプルアップ |

ユーザードライバから制御する場合は、対象デバイスのカーネルドライバを無効にする必要があります。原典の `i2cdetect` の例は拡張用 I2C7 が対象です。[§3.6.12、表 3.34・図 3.122–3.123（pp.173–174）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=173)、[表 3.45（pp.184–185）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=184)

## PWM

CON10 で最大 9 ポートを出力できます。Device Tree をカスタマイズして対象ピンを PWM に割り当て、`/sys/class/pwm/` からチャンネルをエクスポートし、`period`、`duty_cycle`、`enable` を設定します。周期は同じ TPM インスタンス内で共有され、パルス幅はチャンネルごとに設定できます。ピン、分解能、最大周期は表 3.35、コンテナからの設定例は図 3.124–3.125 を参照してください。[§3.6.13（pp.174–176）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=174)

## microSD と起動先

CON4 は microSD、microSDHC、microSDXC、microSDIO に対応します。カード電源は PTA2 が High のとき供給されます。ケースの microSD カバー付近を外から強く押すとカードのロックが外れる場合があります。ピン配列と注意点は表 3.20・図 3.83 を参照してください。[§3.6.1（pp.147–149）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=147)

SW2 は基板の `eMMC` 側で eMMC、`SD` 側で microSD から起動します。[§3.6.15、図 3.130（p.179）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=179)

コンテナ内でカードをマウントする原典例では `add_hotplugs mmc` と `SYS_ADMIN` を設定します。デバイスの確認、マウント、取り外しは[ストレージ構成と microSD の操作](../../os/storage.md#microsd-のマウントと取り外し)を参照してください。

## RTC とユーザー入出力

- **RTC** は I2C1 上の RV-8803-C7 です。`/dev/rtc` は `/dev/rtc0` へのリンクで、アラーム割り込みも RTC デバイスから利用できます。CON9 に CR1220 を接続すると本体電源断後も時刻を保持できます。バックアップ電源の推奨範囲は 2.4–3.6 V です。電池の装着状態と異物の有無を目視確認します。原典例では `add_devices /dev/rtc` を設定し、時刻を書く場合は `SYS_TIME` を付与して `hwclock` を使用します。[§3.6.14、表 3.37・図 3.126–3.129（pp.176–179）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=176)
- **SW1** は押下・解放を `gpio-keys` 経由で通知します。`/dev/input/by-path/platform-gpio-keys-event` を使い、`evtest` でイベントコード 148（`KEY_PROG1`）を確認できます。`eventN` の番号は検出順で変動します。[§3.6.16、表 3.39–3.40・図 3.131–3.132（pp.179–181）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=179)
- **LED** は `/sys/class/leds/{sys,app,wwan}` の `brightness` や `trigger` で制御します。APP をコンテナで制御する場合は、起動後に点灯を設定するホスト側の `/etc/local.d/zzz_ready.start` を原典の手順に従って削除します。LAN・WLAN モデルの WWAN LED はユーザーが利用できます。標準の点灯・点滅の意味は表 3.42 を参照してください。[§3.6.17（pp.181–184）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=181)

## 拡張基板と CON10

CON10 には GPIO、UART、I²C、CAN、PWM などに割り当てられる i.MX 8ULP のピンがあります。割り当ては[製品のマルチプレクス表](https://armadillo.atmark-techno.com/resources/documents/armadillo-iot-a9e/manual-multiplex)で確認し、必要に応じて[原典 §6.28（p.562）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=562)に従って Device Tree を変更します。Wi-SUN モデルでは Wi-SUN 拡張基板が CON10 を使用します。信号配列は[§3.6.18、表 3.44–3.45（pp.184–185）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=184)を参照してください。

垂直実装は製品付属ケースに収める構成です。一般的なソケットを使うと嵌合高さは約 11 mm で、φ2.3 mm の取り付け穴 2 箇所を使い、M2 スペーサーとねじで固定できます。推奨コネクタと部品高さは表 3.5・図 3.54–3.55 を参照してください。

```mermaid
flowchart BT
    Board["A9E 基板"] --- Header["CON10 ストレートピンヘッダー"]
    Header --- Socket["ストレートピンソケット"]
    Socket --- Extension["拡張基板（A9E 基板の上側）"]
    Board --- Spacer["固定穴 2 箇所と M2 スペーサー"] --- Extension
```
出典 [原典 §3.4.4.1、図 3.53（p.119）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=119)。

水平実装は A6E 標準ケースセットロング（9M、OP-CASEA6E-PLA-20）を使う構成です。推奨コネクタと部品の配置禁止領域・高さ制限は表 3.6・図 3.57–3.59 を参照してください。

```mermaid
flowchart LR
    Board["A9E 基板"] --- Header["CON10 ライトアングルピンヘッダー"]
    Header --- Socket["ライトアングルピンソケット"]
    Socket --- Extension["拡張基板（A9E 基板の横）"]
```
出典 [原典 §3.4.4.3、図 3.56（p.121）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=121)。

放射ノイズ対策として、両基板の GND を太い導線や金属スペーサーで接続し、配線を短くします。未使用ピンの Low 出力、使用ピンと GND 間のコンデンサ、シールドの接続条件は原典 §3.4.2 を参照してください。ESD や屋外配線への雷サージ対策は §3.4.3、ケース・基板・アンテナの寸法は §3.4.6、オプション品の参照先は §3.4.7 に掲載されています。[§3.4.1–§3.4.3（p.118）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=118)、[§3.4.6–§3.4.7（pp.133–139）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=133)

## 電気的仕様

使用する端子の推奨動作条件と絶対最大定格の両方を確認してください。絶対最大定格は瞬時にも超えられない上限・下限です。電源出力は端子の上限に加え、原典の電源構成に示されたレギュレータおよび電源スイッチの上限も確認します。

| 確認する項目 | 参照先 |
| --- | --- |
| VIN、GPIO、RS-485、DI、DO、USB コンソール、RTC バックアップの絶対最大定格 | [§3.4.5.1、表 3.7（p.126）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=126) |
| VIN、USB コンソール、RTC バックアップ、使用温度の推奨動作条件 | [§3.4.5.2、表 3.8（p.126）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=126) |
| 電源出力電圧、CON10 の電源別許容電流と信号の電圧・プル抵抗、CON3 の定格 | [§3.4.5.3、表 3.9–3.12（pp.126–128）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=126) |
| 電源回路、投入・切断順序、動作モード別と再起動時の給電 | [§3.4.5.4–§3.4.5.7（pp.128–131）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=128) |

CON10 の拡張信号は 1.8 V 系で、9 番ピンの ONOFF は `VDD_VBAT18` 系です。表 3.11 のしきい値・駆動電流は SoC のピン種別とドライブ設定で異なります。CON10 の電源別許容電流は VIN 3 A、5 V 0.5 A、3.3 V と 1.8 V が各 0.25 A です。USB ホストの VBUS は 4.85–5.15 V、CON6 の電源スイッチ出力は最大 1 A です（表 3.9、図 3.63）。

## 電源入力と監視

推奨入力は DC 8–26.4 V（標準 12 V）です。CON1 はセンタープラス、内径 2.1 mm・外径 5.5 mm、CON3 は 11 番（VIN）と 12 番（GND）です。**CON1 と CON3 からの同時給電は禁止です。** CON1 では DC プラグを接続してから AC プラグをコンセントに挿します。電源を再投入する場合は、表 3.49 とその前後の注記で製品リビジョン・切断箇所ごとの待ち時間を確認してください。電線や極性は[§3.6.20、図 3.142・表 3.47–3.48（pp.188–189）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=188)を参照してください。

### 電源回路の構成

図 3.63 の給電経路を、電源入力と PMIC、周辺機器と外部端子に分けて示します。両図の VIN と VDD_5V は同じ電源ラインです。実線は給電、破線はイネーブル信号を示します。

```mermaid
flowchart TD
    In1["CON1"] -->|ダイオード経由| VIN(("VIN 3 A max."))
    In2["CON3 11 番"] --> VIN
    VIN --> Fuse["4 A ヒューズ<br/>100% / 4 h、200% / 5 s、300% / 0.2 s"]
    Fuse --> Main["DC/DC 6 A max."] --> Five(("VDD_5V"))
    Five --> PMIC["PMIC"]
    PMIC -->|"LDO_SNVS_3V0、LSW1_1V8、BUCK2_1V0<br/>BUCK3_1V0、LDO2_3V3、LSW4_1V1"| CPU["i.MX 8ULP"]
    CPU --> Bat["VDD_VBAT18"]
    PMIC -->|LDO4_1V8| ExtSW["電源スイッチ 250 mA"]
    PMIC -. LSW3_1V8 で EN .-> ExtSW
    ExtSW --> Ext["EXT_1V8"]
    PMIC --> Core(("BUCK1_1V8"))
    Core --> CPU & RAM["LPDDR4x"] & SE["セキュアエレメント"] & eMMC["eMMC"]
    PMIC --> Mother(("LDO3_3V3"))
    Mother --> CPU & eMMC & PHY["Ethernet PHY"]
    PMIC -->|BUCK4_1V1、LDO1_0V6| CPU & RAM
    PMIC -->|LSW2_1V8| PHY
```
出典 [原典 §3.4.5.4、図 3.63（p.129）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=129)。電源入力と PMIC の範囲。

```mermaid
flowchart LR
    VIN(("VIN")) -->|3 A max.| Pin12["CON10 1・2 番"]
    Five(("VDD_5V")) -->|0.5 A max.| Pin5["CON10 5 番"]
    Five --> Diode5V["ダイオード"] --> RTC["RTC"]
    Backup["CON9 RTC_BAT"] --> DiodeBat["ダイオード"] --> RTC

    Five --> Reg33["DC/DC 1.5 A max."] --> Rail33(("VDD_3V3"))
    Five --> Reg18["DC/DC 1.5 A max."] --> Rail18(("VDD_1V8"))
    Five --> Reg38["DC/DC 1.5 A max."] --> Rail38(("VDD_3V8"))
    PTC7["PTC7<br/>EXT_1V8 プルアップ"] -.-> Reg33
    PTC8["PTC8<br/>EXT_1V8 プルアップ"] -.-> Reg18
    PTC9["PTC9"] -.-> Reg38
    Rail33 --> SDSW["電源スイッチ<br/>400 mA max."] -->|VDD_SD| SD["CON4 4 番"]
    Five --> USBSW["電源スイッチ<br/>1 A max."] -->|USB0_VBUS| USB["CON6 1 番"]
    PTA2["PTA2"] -.-> SDSW
    PTA3["PTA3"] -.-> USBSW
    Rail18 --> Bridge["UART/USB 変換 IC"]
    Console["CON5 A4・A9・B4・B9"] -->|VBUS_CNSL| Bridge
    Rail18 --> WLAN["WLAN/BT/TH モジュール"]
    Rail33 --> WLAN
    Rail38 --> LTE["LTE モジュール"]
    Rail18 -->|0.25 A max.| Pin10["CON10 10 番"]
    Rail33 -->|0.25 A max.| Pin33["CON10 33 番"]
```
出典 [原典 §3.4.5.4、図 3.63（p.129）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=129)。周辺機器と外部端子の範囲。

### 電源シーケンス

```mermaid
flowchart TD
    subgraph SupplyOn["電源オン"]
        direction TB
        On["VIN 投入（7.0 V typ. で VDD_5V 立ち上がり開始）"] --> FiveUp["VDD_5V 立ち上がり（2.85 V typ. を通過）"]
        FiveUp -->|"2.85 V 到達から 20 ms max."| LdoUp["LDO_SNVS_3V0 立ち上がり"]
        LdoUp --> BatUp["VDD_VBAT18 立ち上がり"]
        BatUp --> RequestUp["i.MX 8ULP が PMIC_ON_REQ をアサート"]
        RequestUp -->|"34 ms typ."| RailsUp["PMIC が電源を立ち上げる（VDD_1V8、VDD_3V3）"]
        RequestUp -->|"53 ms typ."| ResetUp["RESET0_B 解除"]
        RailsUp --> ResetUp
        ResetUp --> Active["アクティブモード"]
    end
    subgraph SupplyOff["電源オフ"]
        direction TB
        Stop["poweroff"] --> RequestDown["i.MX 8ULP が PMIC_ON_REQ を Low にする"]
        RequestDown -->|"55 µs typ."| ResetDown["RESET0_B アサート"]
        ResetDown --> Shutdown["シャットダウンモード"]
        RequestDown -->|"9 ms typ."| RailsDown["PMIC が電源を立ち下げる（VDD_1V8、VDD_3V3）"]
        VinDown["VIN 切断"] --> FiveDown["VDD_5V 立ち下がり"]
        FiveDown --> LdoDown["LDO_SNVS_3V0 立ち下がり"]
        LdoDown --> BatDown["VDD_VBAT18 立ち下がり"]
    end
    SupplyOn ~~~ SupplyOff
```
出典 [原典 §3.4.5.5、図 3.64（p.130）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=130)。

シャットダウン中も VIN が供給されている間は `VDD_5V` と `VDD_VBAT18` が残ります。DeepSleep と DeepSleep(SMS) ではこれらに加え `VDD_3V3` と `VDD_1V8` も供給されます。再起動時に一度オフになるのは `VDD_3V3` と `VDD_1V8` です。[表 3.13–3.14（pp.130–131）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=130)

### 外部からの電源制御

```mermaid
flowchart LR
    Pin["CON10 9 番ピン"] --- OnOff(("ONOFF"))
    RTC["RTC INT"] --- OnOff
    Supply["VDD_VBAT18"] ---|"100 kΩ プルアップ（表 3.45）"| OnOff
    OnOff --> CPU["i.MX 8ULP"]
    CPU -->|PMIC_ON_REQ| PMIC["PMIC"]
    PMIC -->|RESET0_B| CPU
```
出典 [原典 §3.4.5.8、図 3.65（p.131）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=131)。

ONOFF はオープンドレインなどで GND に落とします。アクティブ中に 5 秒以上 Low を保持するとシャットダウンへ、シャットダウン中に 500 ms 以上 Low を保持するとアクティブへ移ります。復帰時はソフトウェアで切断中の電源を除いて供給されます。VIN を切断してもコンデンサの残留電荷でシャットダウンが保持されるため、再給電の待ち時間は製品リビジョンと切断箇所に応じて原典の表 3.16 と注記を確認してください。[§3.4.5.8（pp.131–132）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=131)

### 入力電圧を監視する

コンテナには `add_volumes /sys` を設定し、`/sys/bus/iio/devices/iio:deviceX/label` が `vin` のデバイスを探します。番号は検出順で変動します。同じディレクトリの `in_voltage0_raw` と `in_voltage0_scale` を読み、`raw × scale × (910 + 56) / 56` で mV に換算します。計測点は電源入力のダイオードの後段で、負荷に応じて DC ジャックでの電圧より数百 mV 低くなるため、しきい値にこの差を見込みます。[§3.6.22、図 3.144–3.148（pp.190–192）](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=190)
