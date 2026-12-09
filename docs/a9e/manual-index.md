# 製品マニュアルの索引

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。各トピックの文書化にあわせて、原典の節とMarkdownページの対応を追記します。

| 章 | 章題 | 開始ページ |
| --- | --- | ---: |
| 1 | はじめに | 27 |
| 2 | 製品概要 | 39 |
| 3 | 開発編 | 61 |
| 4 | 量産編 | 321 |
| 5 | 運用編 | 341 |
| 6 | 応用編 | 352 |

## 節とナレッジページの対応

| 原典の節 | 節題 | ページ | ナレッジページ |
| --- | --- | ---: | --- |
| §1.2 | 注意事項 | 31–38 | [安全上の注意と保証](other/safety-and-warranty.md) |
| §1.2.5 | 本製品を廃棄する場合について | 35–36 | [運用終了時の回収と廃棄](other/disposal.md#運用終了時の回収と廃棄) |
| §2.1.3 | Armadillo Base OS とは | 42–44 | [ABOS の構成](os/abos.md#abos-の構成) |
| §2.1.4 | Armadillo Base OS のメンテナンスポリシーとアップデートの推奨 | 44 | [メンテナンスと後方互換性](os/abos.md#メンテナンスと後方互換性) |
| §2.2–§2.2.2 | 製品ラインアップ、開発セット、量産用 | 46–48 | [製品ラインアップ](hardware/specifications.md#製品ラインアップ) |
| §2.3 | 仕様 | 48–52 | [主要仕様](hardware/specifications.md#主要仕様) |
| §2.4 | インターフェースレイアウト | 52–56 | [コネクタの位置と用途](hardware/ports.md#コネクタの位置と用途)、[スイッチと LED](hardware/ports.md#スイッチと-led) |
| §2.5 | ブロック図 | 56–58 | [ブロック図](hardware/specifications.md#ブロック図) |
| §2.6 | 使用可能なストレージデバイス | 59 | [使用可能なストレージ](hardware/specifications.md#使用可能なストレージ) |
| §2.7 | ストレージデバイスのパーティション構成 | 59–60 | [eMMC のパーティション](os/storage.md#emmc-のパーティション) |
| §2.8 | ソフトウェアのライセンス | 60 | [ABOS のライセンスを確認する](software/sbom-and-licenses.md#abos-のライセンスを確認する) |
| §3.1.1 | 準備するもの | 61 | [準備するもの](software/development-environment.md#準備するもの) |
| §3.1.2 | 仮想環境のセットアップ | 62–68 | [ATDE をセットアップする](software/development-environment.md#atde-をセットアップする) |
| §3.1.3 | VS Code のセットアップ | 68–69 | [VS Code に ABOSDE を追加する](software/development-environment.md#vs-code-に-abosde-を追加する) |
| §3.1.4 | Armadillo の初期化と ABOS のアップデート | 70–76 | [初期化と ABOS の更新](os/abos.md#初期化と-abos-の更新) |
| §3.1.5 | Armadillo に初期設定をインストールする | 76–86 | [初期設定のインストール](os/abos.md#初期設定のインストール) |
| §3.1.7 | シリアルコンソールを使用する | 96–102 | [シリアルコンソール](os/serial-console.md) |
| §3.2 | アプリケーション開発の流れ | 104–106 | [開発から A9E への組み込みまで](software/development-environment.md#開発から-a9e-への組み込みまで) |
| §3.3.1 | 一般的な Linux OS 搭載組み込み機器との違い | 107 | [ホスト OS とコンテナの役割](os/abos.md#ホスト-os-とコンテナの役割) |
| §3.3.2 | Armadillo Base OS 搭載機器のソフトウェア開発手法 | 108 | [作業用 PC での開発](os/abos.md#作業用-pc-での開発) |
| §3.3.3–§3.3.4.2、§3.3.4.5 | アップデート機能、SWU、署名、インストール | 108–110、111–114 | [SWUpdate](os/swupdate.md)、[インストール方法を選ぶ](os/swupdate.md#インストール方法を選ぶ) |
| §3.3.4.3–§3.3.4.4 | A/B アップデートとロールバック | 110–111 | [ABOS の更新とロールバック](os/rollback.md) |
| §3.3.5 | ファイルの取り扱いについて | 114–116 | [設定とデータの永続化](os/persistence.md) |
| §3.4–§3.4.3、§3.4.6–§3.4.7 | ハードウェア設計、信頼性、放射ノイズ、ESD、形状図、オプション品 | 117–118、133–139 | [拡張基板と CON10](hardware/interfaces/peripherals.md#拡張基板と-con10)、[アンテナ接続](hardware/interfaces/communication.md#bto-で外付けアンテナを使う) |
| §3.4.4–§3.4.4.5 | 拡張基板の接続とアンテナの利用 | 118–125 | [拡張基板と CON10](hardware/interfaces/peripherals.md#拡張基板と-con10)、[アンテナ接続](hardware/interfaces/communication.md#bto-で外付けアンテナを使う) |
| §3.4.5–§3.4.5.8 | 電気的仕様、電源回路・シーケンス・外部制御 | 126–132 | [電気的仕様](hardware/interfaces/peripherals.md#電気的仕様)、[電源入力と監視](hardware/interfaces/peripherals.md#電源入力と監視) |
| §3.5–§3.5.2 | ケースの組み立てと分解方法 | 139–144 | [ケースの組み立て](hardware/ports.md#ケースの組み立て)、[ケースの分解](hardware/ports.md#ケースの分解) |
| §3.6 | モデル別のインターフェース配置 | 144–147 | [通信インターフェース](hardware/interfaces/communication.md)、[周辺機器インターフェース](hardware/interfaces/peripherals.md) |
| §3.6.1、§3.6.15 | SD カード、起動デバイス | 147–149、179 | [microSD と起動先](hardware/interfaces/peripherals.md#microsd-と起動先) |
| §3.6.2–§3.6.6 | Ethernet、無線 LAN、Bluetooth、TH、LTE | 149–158 | [通信インターフェース](hardware/interfaces/communication.md) |
| §3.6.7 | USB デバイス | 158–162 | [USB ホスト](hardware/interfaces/peripherals.md#usb-ホスト) |
| §3.6.8–§3.6.9 | 接点入出力 | 163–168 | [接点入出力](hardware/interfaces/peripherals.md#接点入出力) |
| §3.6.10 | UART、USB コンソール、RS-485 | 168–171 | [UART と RS-485](hardware/interfaces/peripherals.md#uart-と-rs-485) |
| §3.6.11–§3.6.13 | GPIO、I²C、PWM | 171–176 | [GPIO](hardware/interfaces/peripherals.md#gpio)、[I²C](hardware/interfaces/peripherals.md#i2c)、[PWM](hardware/interfaces/peripherals.md#pwm) |
| §3.6.14、§3.6.16–§3.6.17 | RTC、ユーザースイッチ、LED | 176–184 | [RTC とユーザー入出力](hardware/interfaces/peripherals.md#rtc-とユーザー入出力) |
| §3.6.18 | 拡張インターフェース | 184–185 | [拡張基板と CON10](hardware/interfaces/peripherals.md#拡張基板と-con10) |
| §3.6.19、§3.6.21 | Wi-SUN、EnOcean | 185–188、189–190 | [Wi-SUN と EnOcean](hardware/interfaces/communication.md#wi-sun-と-enocean) |
| §3.6.20、§3.6.22 | 電源入力、入力電圧監視 | 188–189、190–192 | [電源入力](hardware/power.md#電源入力)、[入力電圧を監視する](hardware/power.md#入力電圧を監視する) |
| §3.7 | ソフトウェアの設計 | 192–201 | [アプリケーション方式と設計](software/application-design.md) |
| §3.7.3 | 省電力・間欠動作の設計 | 194–196 | [動作モードと起床条件](hardware/power-management.md#動作モードと起床条件) |
| §3.7.4–§3.7.4.6 | ログの設計 | 196–201 | [ログの参照先](software/logging.md#ログの参照先)、[コンテナのログを保存する](software/logging.md#コンテナのログを保存する) |
| §3.8 | ネットワーク設定 | 201–230 | [ネットワーク設定](os/network.md) |
| §3.12 | Network Time Protocol (NTP, ネットワーク・タイム・プロトコル) の設定 | 241–242 | [CLI で時刻同期を設定](os/time-sync.md#cli-で設定する) |
| §3.14–§3.14.2 | ABOSDE によるアプリケーションの開発 | 242–244 | [ABOSDE で開発手順を選ぶ](software/development-environment.md#abosde-で開発手順を選ぶ) |
| §3.15 | ゲートウェイコンテナアプリケーションの開発 | 244–266 | [ゲートウェイコンテナの設定と運用](software/application-design.md#ゲートウェイコンテナの設定と運用)、[開発から書き込みまで](software/build-and-install.md#開発から書き込みまで) |
| §3.16 | CUI アプリケーションの開発 | 266–282 | [方式の比較](software/application-design.md#アプリケーション方式を選ぶ)、[CUI プロジェクトの構成](software/build-and-install.md#cui-プロジェクトの構成) |
| §3.17 | C 言語によるアプリケーションの開発 | 282–299 | [方式の比較](software/application-design.md#アプリケーション方式を選ぶ)、[C 言語プロジェクトの構成](software/build-and-install.md#c-言語プロジェクトの構成) |
| §3.18–§3.18.8 | コンテナ内ファイルの表示と操作 | 299–311 | [コンテナ内ファイルの配置と操作](software/container-files.md) |
| §3.19–§3.19.1 | SBOM 生成に関わる設定を行う | 311–312 | [SWU と同時に SBOM を生成する](software/sbom-and-licenses.md#swu-と同時に-sbom-を生成する) |
| §3.20–§3.20.3.2 | 生成した SBOM をスキャンする | 312–316 | [OSV-Scanner で既知の脆弱性を確認する](software/sbom-and-licenses.md#osv-scanner-で既知の脆弱性を確認する)、[GPLv3 と AGPLv3 を確認する](software/sbom-and-licenses.md#sbom-内の-gplv3-と-agplv3-を確認する) |
| §3.22 | ユーザー設定とユーザーデータを一括削除する | 317–320 | [削除対象](other/disposal.md#削除される設定とデータ)、[一括削除の手順](other/disposal.md#一括削除を実行する)、[処理の追加](other/disposal.md#削除時の処理を追加する) |
| §4.1–§4.2 | 量産工程と BTO サービス | 321–323 | [量産工程と調達方法](other/mass-production.md#量産工程と調達方法) |
| §4.3 | 量産時のイメージ書き込み手法 | 323–324 | [書き込み方式を選ぶ](other/mass-production.md#書き込み方式を選ぶ) |
| §4.4 | インストールディスクを用いてイメージ書き込みする | 324–339 | [インストールディスクで書き込む](other/mass-production.md#インストールディスクで書き込む) |
| §4.5 | SWUpdate を用いてイメージ書き込みする | 339–340 | [SWUpdate で書き込む](other/mass-production.md#swupdate-で書き込む) |
| §4.6 | イメージ書き込み後の動作確認 | 340 | [書き込み後の確認](other/mass-production.md#書き込み後の確認) |
| §5.2 | Armadillo を設置する | 341–345 | [現地設置](other/installation.md) |
| §5.3 | ABOSDE で開発したアプリケーションの更新 | 346–347 | [リリースと運用中の更新](software/build-and-install.md#リリースと運用中の更新) |
| §5.4 | Armadillo のソフトウェアをアップデートする | 347–349 | [SWU イメージを作る](os/swupdate.md#swu-イメージを作る) |
| §5.6 | Armadillo Twin を利用してソフトウェアの脆弱性チェックを行う | 350 | [Armadillo Twin で運用中も確認する](software/sbom-and-licenses.md#armadillo-twin-で運用中も確認する) |
| §5.7 | eMMC の寿命を確認する | 350 | [eMMC の寿命を確認する](other/installation.md#emmc-の寿命を確認する) |
| §5.8 | 本製品の部品変更情報を知る | 350–351 | [部品変更と生産終了の通知](other/installation.md#部品変更と生産終了の通知) |
| §5.9 | Armadillo を廃棄する | 351 | [運用終了時の回収と廃棄](other/disposal.md#運用終了時の回収と廃棄) |
| §6.1 | 省電力・間欠動作機能を使う | 352–360 | [省電力・間欠動作と起床条件](hardware/power-management.md) |
| §6.2 | persist_file について | 360–365 | [開発時の変更を保存する](os/persistence.md#persist_file-で開発時の変更を保存する) |
| §6.3 | swupdate を使用してアップデートする | 365–373 | [更新対象から方式を選ぶ](os/swupdate.md#更新対象から方式を選ぶ)、[差分更新](os/swupdate.md#差分更新)、[ABOS の一括更新](os/swupdate.md#abos-の一括更新) |
| §6.4 | mkswu の .desc ファイルを編集する | 373–382 | [desc の設定とコマンド](os/swupdate.md#desc-の設定とコマンド)、[更新完了後の挙動](os/swupdate.md#更新完了後の挙動) |
| §6.5 | swupdate_preserve_files について | 382–383 | [OS 更新をまたいで保持する](os/persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する)、[ABOS の一括更新](os/swupdate.md#abos-の一括更新) |
| §6.6 | SWU イメージの内容の確認 | 383 | [SWU イメージを作る](os/swupdate.md#swu-イメージを作る) |
| §6.7–§6.8 | SWUpdate の暗号化、署名鍵と証明書の更新 | 383–385 | [署名と暗号化](os/swupdate.md#署名と暗号化)、[署名鍵と証明書を切り替える](os/swupdate.md#署名鍵と証明書を切り替える) |
| §6.9–§6.9.2 | コンテナの概要、Podman と基本操作 | 385–400 | [イメージとコンテナ](software/containers.md#イメージとコンテナ)、[基本操作](software/containers.md#基本操作) |
| §6.9.3 | コンテナとコンテナに関連するデータを削除する | 400–402 | [関連データを一括削除する](software/containers.md#関連データを一括削除する) |
| §6.9.4 | コンテナ起動設定ファイルを作成する | 402–412 | [起動設定](software/containers.md#起動設定)、[起動設定と実行時データの保存先](software/container-files.md#起動設定と実行時データの保存先) |
| §6.9.5–§6.9.6 | アットマークテクノ提供イメージと Alpine イメージの導入 | 412–415 | [イメージを導入・更新する](software/containers.md#イメージを導入更新する) |
| §6.9.7–§6.9.8 | コンテナのネットワークとサーバー | 415–420 | [ネットワークとサーバー](software/containers.md#ネットワークとサーバー) |
| §6.9.9–§6.9.10 | コンテナからの電源操作と異常検知 | 420–422 | [ホストとコンテナの境界](software/containers.md#ホストとコンテナの境界) |
| §6.10 | ゲートウェイコンテナの利用 | 422–483 | [設定と運用](software/application-design.md#ゲートウェイコンテナの設定と運用)、[標準コンテナの導入](software/build-and-install.md#開発から書き込みまで) |
| §6.11 | ゲートウェイコンテナアプリケーションの改造 | 483 | [独自処理を追加する](software/application-design.md#独自処理を追加する) |
| §6.12.1–§6.12.2、§6.12.10–§6.12.12 | ABOS Web の機能・アクセス制限・サービス管理 | 484、513–515 | [ABOS Web にアクセスする](os/network.md#abos-web-にアクセスする) |
| §6.12.5 | 時刻設定 | 488–490 | [ABOS Web で時刻同期を設定](os/time-sync.md#abos-web-で設定する) |
| §6.12.6.1–§6.12.6.4、§6.12.6.7–§6.12.6.12 | REST API の認証とネットワーク設定 | 490–494、497–508 | [ネットワークを REST API で設定](os/network.md#rest-api-で設定する) |
| §6.12.6.13 | Rest API : 時刻の設定 | 508–509 | [時刻同期を REST API で設定](os/time-sync.md#rest-api-で設定する) |
| §6.14 | ssh 経由で Armadillo Base OS にアクセスする | 521 | [SSH](os/ssh.md) |
| §6.15 | 入力電圧監視サービス (power-alertd) を使用する | 521–522 | [power-alertd でしきい値を監視する](hardware/power.md#power-alertd-でしきい値を監視する) |
| §6.16 | コマンドラインからネットワーク設定を行う | 522–543 | [ネットワーク設定の CLI 参照先](os/network.md#用途から設定箇所を選ぶ) |
| §6.16.1–§6.16.4 | 接続可能なネットワーク・nmcli・有線 LAN | 523–527 | [接続詳細設定と nmcli](os/network.md#接続詳細設定と-nmcli) |
| §6.16.5.3–§6.16.5.7 | SIM 契約に応じた LTE コネクション設定 | 530–531 | [SIM 契約に応じた LTE 設定](os/network.md#sim-契約に応じた-lte-設定) |
| §6.16.5.11 | LTE 再接続サービス | 532–535 | [LTE 再接続サービス](os/network.md#lte-再接続サービス) |
| §6.16.6–§6.16.7 | 無線 LAN クライアントとアクセスポイント | 537–541 | [WLAN](os/network.md#wlan) |
| §6.16.8 | ファイアウォールの設定方法 | 541–543 | [IP フィルタリング](os/network.md#ip-フィルタリング) |
| §6.17 | コマンドラインからストレージを使用する | 543–545 | [microSD のマウントと取り外し](os/storage.md#microsd-のマウントと取り外し)、[パーティション変更とフォーマット](os/storage.md#microsd-のパーティション変更とフォーマット) |
| §6.18 | コマンドラインから CPU の測定温度を取得する | 545 | [CPU 温度を読む](hardware/power.md#cpu-温度を読む) |
| §6.21 | 動作中の Armadillo の温度を測定する | 551–554 | [運用時の負荷で温度を記録する](hardware/power.md#運用時の負荷で温度を記録する) |
| §6.22 | 電源を安全に切るタイミングを通知する | 554–555 | [安全に電源を切断する](hardware/power.md#安全に電源を切断する) |
| §6.23 | Armadillo Base OS をアップデートする | 555 | [ABOS の一括更新](os/swupdate.md#abos-の一括更新)、[更新前のファイルを取り出す](os/rollback.md#更新前のファイルを取り出す) |
| §6.24 | ロールバック状態を確認する | 555–556 | [ロールバック状態を確認する](os/rollback.md#ロールバック状態を確認する) |
| §6.29 | ブートローダー、Linux カーネル、Alpine Linux のビルド | 572–581 | [ABOS の構成要素をビルドする](software/build-and-install.md#abos-の構成要素をビルドする) |
| §6.30 | eMMC のデータリテンション | 581 | [長期保管時のデータ保持](other/installation.md#長期保管時のデータ保持) |
| §6.31–§6.31.6 | 動作ログ | 581–583 | [動作ログを取り出す](software/logging.md#動作ログを取り出す)、[ABOS Web でログを確認する](software/logging.md#abos-web-でログを確認する) |
| §6.32 | ATDE のバックアップと移行 | 583–584 | [ATDE をバックアップ・移行する](software/development-environment.md#atde-をバックアップ移行する) |
| §6.33–§6.33.2 | ATDE・Linux の CUI や Windows でインストールディスクを作成する | 584–587 | [イメージを microSD に書き込む](other/mass-production.md#イメージを-microsd-に書き込む) |
| §6.34 | シリアル通信ソフトウェア(minicom) | 587–591 | [Linux・ATDE で minicom を使う](os/serial-console.md#linuxatde-で-minicom-を使う) |
