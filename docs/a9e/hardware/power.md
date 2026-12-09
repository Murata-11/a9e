# 電源入力・電圧と温度の監視・安全な電源切断

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §3.6.20 | [188–189](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=188) | [電源入力](#電源入力)、[再投入までの待ち時間](#再投入までの待ち時間) |
| §3.6.22 | [190–192](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=190) | [入力電圧を監視する](#入力電圧を監視する) |
| §6.15 | [521–522](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=521) | [power-alertd でしきい値を監視する](#power-alertd-でしきい値を監視する) |
| §6.18 | [545](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=545) | [CPU 温度を読む](#cpu-温度を読む) |
| §6.21 | [551–554](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=551) | [運用時の負荷で温度を記録する](#運用時の負荷で温度を記録する) |
| §6.22 | [554–555](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=554) | [安全に電源を切断する](#安全に電源を切断する) |

[省電力モードと起床条件](power-management.md)も参照してください。

## 電源入力

A9E の入力範囲は DC 8～26.4 V です。CON1 と CON3 は VIN を共有するため、**どちらか一方から給電します**。[主要仕様](specifications.md#主要仕様)・[電源回路の構成](interfaces/peripherals.md#電源回路の構成)

| 接続先 | 接続条件 |
| --- | --- |
| CON1（DC ジャック） | センタープラス、プラグの内径 2.1 mm・外径 5.5 mm。DC プラグを本体に接続してから AC プラグをコンセントに挿す。 |
| CON3（端子台） | 11 番が VIN（＋）、12 番が GND。電線は UL 26～18 AWG または IEC 0.12～0.9 mm²、被覆剥き長さは 5～6 mm。使用可能なフェルール端子はミスミ MFL25-5BE。 |

```mermaid
flowchart LR
    Minus{"−"} --- Outer["外周接点"]
    Center["中心接点"] --- Plus{"＋"}
```

出典は [v1.18.0 §3.6.20.1 図 3.142「AC アダプタの極性マーク」、p.188](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=188) です。

CON3 の推奨ねじ締めトルクは 0.2 N·m です。使用する電線で確認してトルクを設定します。振動や衝撃のある場所では定期的に増し締めします。電線先端への予備はんだや、端子台に過度な力を加えることは避けてください。[表 3.47–3.48 と注意事項、pp.188–189](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=188)

### 再投入までの待ち時間

開発セット付属の AC アダプターでは、電源切断後に次の時間を目安に待ちます。コンデンサーに電荷が残った状態で再投入すると、電源シーケンスが守られず、起動しない場合があります。

| 製品リビジョン | DC プラグ側で切断 | AC プラグ側で切断 |
| --- | --- | --- |
| AG9130 E 以降、AG9120 D 以降、AG9110 B 以降、AG9100 B 以降 | 約 10 秒 | 約 1 分 |
| 上記の緩和条件に該当しない場合 | 約 2 分 | 約 3 分 |

出典は [§3.6.20.1 表 3.49 と注記、p.189](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=189) です。原典は PCN No.2026-006 も参照しています。

## 入力電圧を監視する

計測点は電源回路のダイオードの後段です。DC ジャックの入力より数百 mV 程度低い値になり、その差は処理負荷やインターフェースに流れる電流で変わります。しきい値を決める際はこの電圧降下を見込みます。

1. コンテナから読む場合は、コンテナ設定に `add_volumes /sys` を追加し、ABOS の `/sys` をコンテナの `/sys` にマウントします。
2. 起動後に `/sys/bus/iio/devices/iio:deviceX/label` が `vin` のデバイスを探します。番号 `X` は検出順で変わります。
3. 同じディレクトリの `in_voltage0_raw` と `in_voltage0_scale` を読み、`raw × scale × (910 + 56) / 56` で mV に換算します。原典の例では `raw = 1594`、`scale = 0.439453125` で約 12,083 mV です。

出典は [§3.6.22.1 図 3.144–3.148、pp.190–191](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=190) です。

### power-alertd でしきい値を監視する

バッテリー駆動などで入力が変動する場合、ABOS の `power-alertd` で周期的に電圧を測り、しきい値に達したときに通知やシャットダウンを行えます。`/etc/atmark/power-alertd.conf` の `POWER_ALERTD_ARGS` に監視条件とアクションを指定します。例えば `POWER_ALERTD_ARGS="-u 11000 -a COMMAND"` は 11,000 mV 以下で指定のコマンドを実行する設定です。`COMMAND` は実行するコマンドに置き換えます。

| 設定 | 動作 |
| --- | --- |
| `-o` / `--over` | 指定電圧以上でアクションを実行。 |
| `-u` / `--under` | 指定電圧以下でアクションを実行。 |
| `-c` | 指定電圧以下でアクションを実行し、60 秒後に `poweroff`。 |
| `--oneshot` | `-u` または `-o` の条件に達したとき、アクション実行後にサービスを終了。 |
| `-i` / `--interval` | 計測周期を秒で指定。省略時は 60 秒。 |
| `-a` / `--action` | 条件成立時に実行する処理。 |

表 6.26 では `-o` が 2 行に記載されているため、このページの一回実行には `--oneshot` を記載しています。[§6.15.1 表 6.26、p.522](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=522)

設定を保存し、起動時にサービスを有効にします。

```sh
persist_file -P /etc/atmark/power-alertd.conf
rc-update add power-alertd default
persist_file -P /etc/runlevels/default/power-alertd
```

自動起動を無効にする場合は `rc-update del power-alertd default` と `persist_file -d /etc/runlevels/default/power-alertd` を実行します。[§6.15.1–§6.15.2 図 6.138–6.141、p.522](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=522)

## CPU 温度を読む

A9E は i.MX 8ULP の TEMPMON（Temperature Monitor）を使用します。ABOS 上で `cat /sys/class/thermal/thermal_zone0/temp` を実行すると、測定温度をミリ℃で取得できます。例えば `50000` は 50 ℃です。A9E の初期設定では測定温度が 95 ℃以上に達すると、Linux カーネルが `/sbin/poweroff` を実行してシステムを停止します。

### 運用時の負荷で温度を記録する

筐体、放熱材、負荷によって測定温度は変わります。運用と同等の環境で温度を記録し、A9E のサーマルシャットダウン温度までの余裕を確認します。

- 原典の導入手順は `apk upgrade`、`apk add atmark-thermal-profiler` の順です。インストール直後から 30 秒ごとに `/var/log/thermal_profile.csv` に追記します。手動で開始・停止するときは `rc-service atmark-thermal-profiler start` または `rc-service atmark-thermal-profiler stop` を使います。
- CSV では `DATE` を時刻軸として CPU 温度（℃）と、対応製品では `SOC_TEMP`（℃）を確認します。CPU 温度列は表 6.36 で `CPU_TEMP`、ログ例では `CPU_TMEP` と表記されているため、実際のヘッダーを確認します。`ONESHOT=1` はシャットダウン時の測定、`LOAD_AVE` は直近 1 分の負荷です。高温になった時刻は `CPU_1`～`CPU_5` と `USE_1`～`USE_5` を見て、CPU 使用率の高いプロセスを調べます。
- §6.21.5 の trip point と温度グラフは Armadillo-IoT ゲートウェイ G4 の例です。A9E の初期値は [CPU 温度を読む](#cpu-温度を読む) を参照してください。
- 記録中は eMMC に継続して書き込みます。開発時の解析に使い、`persist_file -a` で導入を永続化した場合は運用前に削除します。遠隔で温度や CPU 負荷率を参照する方法は [Armadillo Twin のデバイス監視アラート](https://manual.armadillo-twin.com/management-device-monitoring-alert/) を参照してください。

## 安全に電源を切断する

ABOS の `signal_indicator` はシャットダウンの終盤に、Device Tree で指定した GPIO を Low から High に変えます。この**立ち上がり以降**に外部電源を切断できます。給電を続けると SoC への給電停止時に出力が Low に戻るため、外部機器では立ち上がりを検出します。

| 通知出力 | `/boot/overlays.txt` に追加する DTS overlay | 適用条件 |
| --- | --- | --- |
| CON3 の接点出力 1 | `armadillo_iotg_a9e-stdwn-ind-do1.dtbo` | ゲートウェイコンテナが接点出力 1 を使わないように設定する。 |
| CON10 の 26 番ピン | `armadillo_iotg_a9e-stdwn-ind-con10-pin26.dtbo` | CON10 が利用でき、26 番ピンを通知に割り当てられる構成で使う。接点出力 1 をゲートウェイコンテナで使用する場合はこちらを選ぶ。 |

1. いずれかの overlay を `fdt_overlays` の既存リストに空白区切りで追加します。他のピンを使う場合は Device Tree の作成とビルドが必要です。
2. `persist_file -vp /boot/overlays.txt` で保存し、再起動します。U-Boot が起動時に overlay を適用します。[§6.28.4、p.570](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=570)
3. シャットダウン時にコンソールへ `Signaling external devices we are shutting down ...` が出力されるタイミングで、通知出力が Low から High に変わることを確認します。[§6.22.2 図 6.211、p.555](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=555)
4. 電源を切断し、再投入する場合は [再投入までの待ち時間](#再投入までの待ち時間) を守ります。
