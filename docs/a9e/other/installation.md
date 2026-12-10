# A9E を現地に設置・保守する

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §5.2.1–§5.2.2、§5.2.6 | [341](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=341)、[343](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=343) | [設置環境と配線](#設置環境と配線) |
| §5.2.3–§5.2.5 | [341–343](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=341) | [アンテナと電波品質](#アンテナと電波品質) |
| §5.2.7–§5.2.9 | [343–345](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=343) | [表示と個体識別](#表示と個体識別)、[電源の切断](#電源の切断) |
| §5.7 | [350](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=350) | [eMMC の寿命を確認する](#emmc-の寿命を確認する) |
| §5.8 | [350–351](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=350) | [部品変更と生産終了の通知](#部品変更と生産終了の通知) |
| §6.30 | [581](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=581) | [長期保管時のデータ保持](#長期保管時のデータ保持) |

## 設置環境と配線

- 水・湿気・ほこり・油煙の多い場所を避け、動作温湿度はモデル別の仕様を確認します。発熱部への接触や無線機器との近接には使用上の制約があります。[主要仕様](../hardware/specifications.md#主要仕様) ｜ [安全上の注意](safety-and-warranty.md)
- ケーブルは強く引っ張らず、ゆるやかに曲げ、束ねる場合は締め付けを避けます。接続先と電気的条件はモデル別に確認します。[コネクタの位置と用途](../hardware/ports.md#コネクタの位置と用途) ｜ [電気的仕様](../hardware/interfaces/peripherals.md#電気的仕様)
- 静電気対策には、基板の GND を固定穴などで金属筐体に接続し、筐体を接地する方法があります。屋外に露出するケーブルでは、雷サージ対策として通信相手との GND 接続を強化し、シールド付きケーブルを使用します。[§3.4.3、p.118](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=118)

## アンテナと電波品質

WLAN/BT/TH および LTE 用の外付けアンテナは対応モデルの端子を使います。原典の指向性イメージでは、アンテナを上から見ると中心の周りに広がり、正面から見ると軸の左右に広がります。一般的な λ/2 ダイポール、λ/4 モノポールのイメージであり、実際のアンテナの測定特性を示すものではありません。[端子の位置と用途](../hardware/ports.md#コネクタの位置と用途) ｜ [図 5.1、p.342](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=342) ｜ [図 5.2、p.343](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=343)

LTE の受信状況は鉄板、鉄筋コンクリート、電波シールドフィルム付きガラスのほか、周囲の無線機器や人通り、基地局との距離と方向でも変わります。設置先で WWAN LED を使って電波状況を確認します。[表 3.42、p.182](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=182)

## 表示と個体識別

- LAN のリンクや通信状態は CON2 の LAN LED、本体の状態は SYS・APP・WWAN LED で確認します。WWAN LED の用途はモデルによって異なります。[表 3.22、p.150](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=150) ｜ [表 3.42、p.182](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=182)
- 設置前にシリアルナンバーと MAC アドレスを記録します。ケース裏または基板のシールに記載があり、モデルごとの位置・記載内容は納入仕様書を参照します。

| 確認する情報 | ABOS のコマンドと表示 |
| --- | --- |
| シリアルナンバー | `device-info -s`。原典では ABOS v3.18.4-at.7 以降に標準搭載と記載されています。古い環境では ABOS の更新を推奨しています。更新できない場合の旧手段は `get-board-info -s` です。 |
| 現在の MAC アドレス | `ip addr` で、対象インターフェースの `link/ether` を確認します。変更した値もこちらで確認します。 |
| 出荷時の Ethernet MAC アドレス | `device-info -m` で `eth0` の出荷時の値を確認します。 |

コンテナ内でシリアルナンバーが必要な場合は、起動設定に `add_args --env=SERIALNUM=$(device-info -s)` を追記すると、起動時に `SERIALNUM` が設定されます。[図 5.5–5.6、pp.344–345](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=344)

## 電源の切断

通常は `poweroff` を実行し、コンソールに `reboot: Power down` が表示されてから給電を止めます。ストレージへの書き込み中に電源を切るとデータが破損するおそれがあります。

- LTE 非搭載の場合は、Podman コンテナの保存先が tmpfs で、eMMC や接続ストレージに書き込んでいないときに直接切断できます。
- LTE 搭載の場合は、モジュールのシャットダウン処理のため `poweroff` が必要です。コンソールを確認できず、スイッチなどで電源オフ操作をした場合は、WWAN LED が消灯してから AC アダプタを抜きます。

[§3.1.7.5、pp.100–102](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=100) ｜ [シャットダウン通知を使った電源切断](../hardware/power.md#安全に電源を切断する) ｜ [再投入までの待ち時間](../hardware/power.md#再投入までの待ち時間)

## eMMC の寿命を確認する

eMMC の内部コントローラーは劣化した領域を予備領域に置き換えます。予備領域を使い切ると書き込めなくなる場合があります。ABOS に導入済みの `emmc-utils` を使い、内蔵 eMMC の `EXT_CSD_PRE_EOL_INFO` を確認します。

```sh
mmc extcsd read /dev/mmcblk0 | grep EXT_CSD_PRE_EOL_INFO
```

| 値 | 原典の表 5.1 での意味 |
| --- | --- |
| `0x01` | 定常状態 |
| `0x02` | 予備領域を 80% 以上使用 |
| `0x03` | 予備領域を 90% 以上使用 |

Armadillo Twin を利用している場合は、デバイス監視でも予備領域の使用状況を確認できます。[デバイス監視アラートを管理する](https://manual.armadillo-twin.com/management-device-monitoring-alert/)

## 長期保管時のデータ保持

NAND フラッシュは書き込み後に長期間読み出さないと電荷が抜けることがあります。原典では 1～3 年程度を例示しており、高温環境や長期未使用では、保持期間内に電荷の補充が必要です。エラーを訂正する ECC にも訂正限界があります。A9E は eMMC に給電されている間に内部で読み出しによる電荷の補充（データリテンション処理）を自動実行します。

## 部品変更と生産終了の通知

部品変更（PCN）や生産終了（EOL）は Armadillo サイトで確認できます。ユーザー登録すると変更通知をメールで受け取れます。運用を終える機器の扱いは [廃棄とデータ消去](disposal.md) を確認してください。[変更通知（PCN）／EOL 通知](https://armadillo.atmark-techno.com/change_notification)
