# 外部ポートとケース

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | 内容 |
| --- | --- | --- |
| §2.4 | [52–56](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=52) | ケース・基板上の位置、モデル別の端子、スイッチ、LED |
| §3.5–§3.5.2 | [139–144](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=139) | ケースの部品、組み立て、分解 |

## コネクタの位置と用途

表の番号と左右は、原典図でケースまたは基板を見た向きに従います。Wi-SUN 非搭載モデルは[図 2.10・表 2.6（pp.53–54）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=53)、Wi-SUN モデルは[図 2.11・表 2.7（pp.55–56）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=55)で位置を確認できます。

| 図の番号・基板表示 | 図での位置 | 形状と用途 |
| --- | --- | --- |
| 1・CON1 | ケースの LAN・端子台側。基板 A side の RJ-45 の左 | DC ジャック。プラグは内径 2.1 mm、外径 5.5 mm。開発セットの AC アダプターは 12 V / 2 A |
| 2・CON2 | ケースの LAN・端子台側。基板 A side の DC ジャックと端子台の間 | RJ-45。有線 LAN |
| 3・CON3 | ケースの LAN・端子台側。基板 A side の RJ-45 の右 | 12 ピン端子台。絶縁入出力、RS-485、DC 給電 |
| 4・CON4 | 基板 A side 上辺、ユーザースイッチと USB Type-C の間 | microSD スロット。外部ストレージ、ブートローダーの復旧など |
| 5・CON5 | 基板 A side 上辺、microSD と USB Type-A の間 | USB Type-C。[シリアルコンソール](../os/serial-console.md)接続用 |
| 6・CON6 | ケースのアンテナ側。基板 A side 上辺の USB Type-C の右 | USB 2.0 Type-A ホスト。[USB メモリ](specifications.md#使用可能なストレージ)などを接続 |
| 7・CON7 | 基板 A side 上辺、USB Type-A と ANT2 の間 | nanoSIM スロット。LTE 搭載モデルのみ |
| 8・CON9 | 基板 B side の右側 | RTC バックアップ用電池ホルダー。CR1220 などに対応 |
| 9・CON10（Wi-SUN 非搭載） | 基板 A side 右端 | 拡張インターフェース。2.54 mm ピッチの 34 ピンヘッダーを実装可能 |
| 9（Wi-SUN 搭載） | 基板 A side の Wi-SUN 拡張基板と ANT1 の間 | U.FL–MS156 変換ケーブル。外付けアンテナを使う AG9124-C06D0 のみ |
| 10・ANT1 | ケースのアンテナ側の左。基板 A side 左上 | WLAN/BT/TH 用は RP-SMA メス。AG9124-C06D0 では Wi-SUN 用の SMA メス。WLAN・外付け Wi-SUN のいずれも搭載しないモデルには未搭載 |
| 11・ANT2 | ケースのアンテナ側の右。基板 A side 右上 | LTE 用 SMA メス。LTE 搭載モデルのみ |

CON3 の信号は図の左から `DATA+`、`DATA-`、`GND`、`DO1A`、`DO1B`、`DO2A`、`DO2B`、`DI1`、`DI2`、`COM`、`VIN`、`GND` の順です。**DC ジャック（CON1）と端子台（CON3）からの同時給電は禁止です。** AG9134-C03D0 は ANT1 を WLAN/BT/TH に使用し、Wi-SUN には内蔵アンテナを使用します。型番ごとの搭載機能は[製品ラインアップ](specifications.md#製品ラインアップ)を参照してください。

ケース装着時は DC ジャック、RJ-45、端子台、USB Type-A、および搭載モデルのアンテナ端子が外側に出ています。microSD、USB コンソール、nanoSIM は対応するケース開口部のカバーを外してアクセスします。基板裏面の RTC 電池ホルダーにアクセスする場合は[ケースの分解](#ケースの分解)を参照してください。

## スイッチと LED

| 図の番号・基板表示 | 図での位置 | 用途・設定 |
| --- | --- | --- |
| 12・SYS | 基板 A side 左下の LED 列、左 | 緑色。電源の入力状態 |
| 13・APP | 同 LED 列、中央 | 緑色。アプリケーションの状態 |
| 14・WWAN | 同 LED 列、右 | 緑色。LTE 通信状態。WLAN モデルと LAN モデルではユーザーが自由に利用可能 |
| 15・SW1 | 基板 A side 上辺、ANT1 側と microSD の間 | ユーザー用のタクトスイッチ |
| 16・SW2 | 基板 A side 左下、LED 列の下 | DIP スイッチで eMMC と microSD の起動先を選択。向きは[§3.6.15.1 図 3.130（p.179）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=179)を参照 |
| 17・SW3 | 基板 A side 下辺、RJ-45 と端子台の間 | DIP スイッチで RS-485 の内蔵 120 Ω 終端抵抗を ON/OFF。A9E が信号線の最遠端にあるときは ON にする。向きは[§3.6.10.3 図 3.115（p.170）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=170)を参照 |

## ケースの組み立て

ねじを使わないスナップフィット方式です。部品の位置と名称は[図 3.73・表 3.17（pp.140–141）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=140)で確認できます。フックはケースを DIN レールに固定するための部品です。

1. 基板をケーストップに入れます。
2. ケースボトムをケーストップにはめ込み、基板を固定します。
3. ケースボトムにフックをはめ込みます。差し込む向きと装着後の位置は[図 3.74（p.141）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=141)と[図 3.75（p.142）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=142)を参照してください。
4. カバーパーツ A～D をケーストップにはめ込みます。LED ライトパイプが外れた場合は、カバーパーツ C の丸穴に差し込みます（図 3.73、表 3.17）。

組み立て順の出典は [§3.5.1（p.142）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=142)です。

## ケースの分解

けがや部品の破損を防ぐためにマイナスドライバーなどの工具を使い、ツメに強い力をかけないようにします。

1. フックのツメを押しながら、ケースボトムからフックを引き出します。[図 3.76（p.143）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=143)
2. ケースの隙間にマイナスドライバーを差し込み、ケースボトムのツメ 4 か所を順に外します。[図 3.77（p.143）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=143)
3. 基板を取り出します。Cat.1 bis+WLAN、Cat.1 bis、WLAN モデルではアンテナコネクタがケース開口部から突き出しているため、反対側の LAN コネクタ側から先に基板を出します。[§3.5.2（p.143）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=143)
4. ケースの隙間にマイナスドライバーを差し込み、カバーパーツのツメ各 1 か所を外します。[図 3.78（p.144）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=144)
