# A9E のアプリケーション方式と設計

[Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) のページ番号に従います。

| 原典の節 | ページ | 内容 |
| --- | --- | --- |
| §3.7 | [192–201](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=192) | 開発範囲、データ配置、間欠動作、ログ |
| §3.15、§3.16、§3.17 | [244–299](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=244) | ゲートウェイコンテナ、CUI、C 言語の開発 |
| §6.10 | [422–483](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=422) | ゲートウェイコンテナの機能、設定、実行、構成 |
| §6.11 | [483](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=483) | ゲートウェイコンテナの改造例 |

## アプリケーション方式を選ぶ

| 方式 | 用途・適用条件 | 主な成果物 | A9E への組み込み |
| --- | --- | --- | --- |
| ゲートウェイコンテナ（Python、§3.15、pp.244–266） | 標準の接点入出力や Modbus RTU を使った計測・クラウド連携。独自の処理は Python のメインファイルを変更して追加する。 | 配布コンテナを利用し、`app/config/` の設定と `app/src/` を用意する。 | 標準機能は配布 SWU を ABOS Web でインストールして設定する。ABOSDE で開発した構成は開発用 SWU と SSH で確認し、リリース用 SWU で配布する。 |
| CUI（シェルスクリプトまたは Python、§3.16、pp.266–282） | 画面表示を必要としない独自処理やサービス。 | 実行用コンテナイメージ、`app/src/`、Python の場合は `app/startup.sh`、起動設定 `config/app.conf`。 | 開発用 SWU をインストールし、ABOSDE から SSH で転送・実行する。リリース用 SWU の起動設定により自動起動する。 |
| C 言語（§3.17、pp.282–299） | 既存 C 資産の移植や、機能・開発環境の要件から C が必要な処理。 | 実行用コンテナイメージ、`app/build/` の実行ファイル、`app/lib/` の共有ライブラリ、`app/startup.sh`、`config/app.conf`。 | ATDE のビルド用コンテナでコンパイルし、開発用 SWU と SSH で確認する。リリース用 SWU で実行環境と成果物を配布する。 |

環境は [ATDE・VS Code・ABOSDE](development-environment.md) で準備します。各方式の具体的なビルドと配布は [ビルドと組み込み](build-and-install.md) を参照してください。

## 開発する範囲

ABOS は、アプリケーションを基本的に Podman コンテナで実行します。Podman には Docker との基本的な互換性があり、アットマークテクノ配布の Debian イメージや用途に適した別のディストリビューションのイメージを使えます。

```mermaid
flowchart TB
    subgraph APP["APP"]
        Container["コンテナ"]
    end
    subgraph ABOS["Armadillo Base OS"]
        Alpine["Alpine Linux"] ~~~ Kernel["Linux カーネル"] ~~~ Boot["ブートローダー"]
    end
    APP ~~~ ABOS
    subgraph Legend["凡例"]
        Develop["開発が必要"] ~~~ Maintain["開発不要<br/>アットマークテクノがメンテナンス"]
    end
    classDef develop fill:#007985,color:#fff
    class Container,Develop develop
```

出典は [v1.18.0 §3.7.1 図 3.149「開発者が開発するもの、開発しなくていいもの」、p.192](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=192) です。

```mermaid
flowchart TB
    subgraph APP["APP"]
        subgraph GW["ゲートウェイコンテナ"]
            App["ゲートウェイコンテナアプリケーション"]
        end
    end
    subgraph ABOS["Armadillo Base OS"]
        Alpine["Alpine Linux"] ~~~ Kernel["Linux カーネル"] ~~~ Boot["ブートローダー"]
    end
    APP ~~~ ABOS
    subgraph Legend["凡例"]
        Initial["初期開発が必要<br/>アットマークテクノがメンテナンス"]
        Maintain["開発不要<br/>アットマークテクノがメンテナンス"]
    end
    classDef initial fill:#bde2e6,stroke:#007985,color:#162329
    class GW,Initial initial
```

出典は [v1.18.0 §3.7.1 図 3.150「ゲートウェイコンテナ使用時、開発者が開発するもの、開発しなくていいもの」、p.193](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=193) です。

拡張基板でピン設定などを変更するときは Device Tree オーバーレイ（DTBO）を追加します。デバイス用のドライバーが必要な場合は [Linux カーネルをビルドする](build-and-install.md#linux-カーネルをビルドする) を参照してください。

## データ・通信・電源・ログを設計する

| 項目 | 設計時に確認すること |
| --- | --- |
| ユーザーデータ | 保存するデータを `/var/app/volumes/` 以下に集約します。アプリ更新と連動させたい設定は `/var/app/rollback/volumes/` 以下に置きます。保存範囲は [設定とデータの永続化](../os/persistence.md) を参照してください。 |
| LTE | 長時間の通信断を想定し、未送信データのキャッシュと再送を設計します。 |
| 省電力・間欠動作 | バッテリー駆動などでは処理完了からスリープ・シャットダウンへ移る時点、起床トリガー、起床後の処理を決めます。[状態遷移図（原典 図 3.151、p.195）](../hardware/power-management.md#状態遷移図) と [動作モードと起床条件](../hardware/power-management.md#動作モードと起床条件)を参照してください。 |
| ログ | コンテナ独自のログを保存する場合はユーザーデータ領域をマウントし、容量とローテーションを設計します。ホストの syslog を使う場合は `add_volumes /dev/log:/dev/log` でソケットを渡し、コンテナ内から `logger` でホストの `/var/log/messages` に送れます。ABOS のソフトウェア版とロールバック状況は `/var/at-log/atlog` に記録されます。syslog の保持設定は `/etc/conf.d/syslog` を参照してください（§3.7.4.1–§3.7.4.3、pp.196–199）。 |

ハードウェアウォッチドッグは既定で 10 秒でタイムアウトし、システムをリセットします。コンテナには `add_armadillo_env` で LAN1 の MAC アドレスやシリアル番号を、`add_args --env=名前=値` で任意の環境変数を渡せます。待受ポートを決める際は ABOS Web（TCP 58080）と avahi（UDP 5353）の既定ポートを確認します（§3.7.4.4–§3.7.4.6、pp.199–201）。関連する設定は [ホストとコンテナの境界](containers.md#ホストとコンテナの境界)と [ネットワークとサーバー](containers.md#ネットワークとサーバー)を参照してください。

## ゲートウェイコンテナの設定と運用

標準機能で扱える対象は、RS-485（Modbus RTU）のレジスタ読み書き、接点入力 2 ch のポーリング・エッジ検出、接点出力 2 ch、アプリケーション LED、ユーザースイッチです。CPU 温度のポーリング、ログ、通信断時のキャッシュも設定できます。クラウド接続先は AWS IoT Core、Azure IoT、SORACOM Harvest です。SORACOM には対応 SIM が必要です（§3.15.4、§6.10.1）。

| 設定ファイル | A9E 側で設定する項目 |
| --- | --- |
| `cloud_agent.conf` | `[CLOUD]` の `SERVICE` と `[LOG]` の `FILE_LOG`・`STREAM_LOG`。AWS はリージョン、制御用／デバイスデータ用エンドポイント、登録情報、証明書、PKCS#11 の鍵ラベルなど（表 3.64）。Azure は DPS エンドポイントと ID スコープ、鍵・証明書パス（表 3.65）。SORACOM は Harvest エンドポイント（表 3.66）。AWS のアカウント ID、アクセスキー、シークレットキーはデバイス登録後にクリアされます。 |
| `sensing_mgr.conf` | `[DEFAULT]` の `cloud_config`、`send_cloud`、`cache`、`send_interval`、`data_send_oneshot`、`wait_container_stop`。各セクションでファイル／コンソールログ、CPU 温度、DI の監視方式・周期・エッジ、DO の出力方式、RS-485 の通信条件・レジスタを指定します（§3.15.4.3、pp.252–259）。 |

開発時は `app/config/`、A9E 上では `/var/app/rollback/volumes/gw_container/config/` を編集します。設定は起動時に読み込まれるので、実行中なら `podman stop a9e-gw-container` で停止し、編集後に `podman_start a9e-gw-container` で起動します。設定項目や証明書パスは、インストール済みゲートウェイコンテナの版に対応するマニュアルで確認してください（§6.10.8–§6.10.9、p.445）。

送信データには接点入力、RS-485、ユーザースイッチなどの値が含まれます。クラウドからの設定変更・制御を使う場合は、許可設定と接続先が対応する操作を確認します（§6.10.9–§6.10.10、pp.445–482）。ファイルログはホストの `/var/app/volumes/gw_container/device/log/` に `sensing_mgr.log` と `cloud_agent.log` として出力され、自動ローテーションで 10 ファイルを超えると古いものから削除されます（§6.10.12、p.482）。

### 接点出力のタイミング

```mermaid
sequenceDiagram
    participant Cloud as クラウド
    participant GW as ゲートウェイコンテナ
    participant DO as 接点出力
    Cloud->>GW: (1) 出力要求を取り込む
    Note over GW,DO: output_delay_time 経過
    GW->>DO: (2) 指定レベルに切り替える
    Note over GW,DO: output_time 経過
    GW->>DO: (3) 元のレベルに戻す
```

出典は [v1.18.0 §3.15.4.3 図 3.216「DO の出力タイミング」、p.257](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=257) です。

`output_time=0` は出力値を固定します。安全な電源切断の通知などに接点出力を割り当てる場合は、ゲートウェイコンテナの対象チャネルを `output_state=disable` に設定します。この設定ではクラウドからの要求も無視されます。

### コンテナ内外の配置

`/usr/bin/gw-app.sh` が起動スクリプトです。標準アプリケーションはコンテナ内の `/usr/lib/python3.12/site-packages/atgateway/` にあります。以下は §6.10.13（pp.482–483）のマウントです。

| A9E ホスト | コンテナ | 内容 |
| --- | --- | --- |
| `/var/app/rollback/volumes/gw_container/cert` | `/cert/ca` | CA など認証関連ファイル |
| `/var/app/rollback/volumes/gw_container/config` | `/config` | 設定 |
| `/var/app/rollback/volumes/gw_container/src` | `/root/gw_container` | メイン関数 |
| `/var/app/volumes/gw_container/device/cert` | `/cert/device` | デバイス証明書関連ファイル |
| `/var/app/volumes/gw_container/device/log` | `/log` | ログ |

### 独自処理を追加する

§6.11（p.483）の拡張例は `app/example/` のファイル一式を `app/src/` にコピーして使います。メインファイルを変更する例で、5 秒ごとに `Count_value` を増やし、100 に達すると 0 に戻します。カウントの出力はログで確認します。
