# 共通用語辞書

Armadillo A9E と AWS の運用に関する用語・略称をまとめます。各項目には短い定義、関連するMarkdownページ、原典の版と節番号または公式資料へのリンクを記載します。

## Armadillo A9E

出典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。

| 用語・略称 | 定義 | 詳細 | 原典 |
| --- | --- | --- | --- |
| ABOS（Armadillo Base OS） | コンテナ管理、ネットワーク管理、ソフトウェア更新を備えるアットマークテクノの Linux ディストリビューション。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) | §2.1.3、pp.42–44 |
| ABOS Web | A9E のネットワーク設定や SWU イメージのインストールをブラウザから行う Web UI。 | [ABOS Web から導入する](a9e/os/abos.md#abos-web-から導入する) | §3.1.5.2–§3.1.5.4、pp.79–86、§3.3.2、p.108 |
| ABOSDE（Armadillo Base OS Development Environment） | コンテナや自動起動設定の作成、パッケージ導入、アプリケーション開発を行う VS Code 拡張機能。 | [ABOSDE の導入](a9e/software/development-environment.md#vs-code-に-abosde-を追加する) ｜ [開発手順の選択](a9e/software/development-environment.md#abosde-で開発手順を選ぶ) | §3.1.3.2、p.69、§3.14–§3.14.2、pp.242–244 |
| ATDE（Atmark Techno Development Environment） | アットマークテクノが提供する、クロス開発ツールを収録した仮想マシンイメージ。 | [ATDE のセットアップ](a9e/software/development-environment.md#atde-をセットアップする) ｜ [バックアップと移行](a9e/software/development-environment.md#atde-をバックアップ移行する) | §3.1.2、pp.62–68、§6.32、pp.583–584 |
| VS Code（Visual Studio Code） | ATDE 内で A9E 向けのアプリケーション開発に用いるエディター。 | [VS Code のセットアップ](a9e/software/development-environment.md#vs-code-に-abosde-を追加する) | §3.1.3、pp.68–69 |
| VirtualBox / Guest Additions | VirtualBox は作業用 PC で ATDE を動かす仮想化ソフトウェア。Guest Additions は共有フォルダーなどをサポートするゲスト側のソフトウェア。 | [ATDE のセットアップ](a9e/software/development-environment.md#atde-をセットアップする) | §3.1.2.1、p.62、§3.1.2.8–§3.1.2.9、pp.65–68 |
| OVA（仮想アプライアンス） | ATDE の配布や仮想マシン全体の移行に使用する `.ova` 形式。 | [ATDE のセットアップ](a9e/software/development-environment.md#atde-をセットアップする) ｜ [バックアップと移行](a9e/software/development-environment.md#atde-をバックアップ移行する) | §3.1.2.2–§3.1.2.3、pp.62–63、§6.32、p.583 |
| CUI（Character-based User Interface） | 文字ベースのユーザーインターフェース。ABOSDE の CUI アプリケーション開発ではシェルスクリプトまたは Python を使う。 | [方式の比較](a9e/software/application-design.md#アプリケーション方式を選ぶ) ｜ [開発手順の選択](a9e/software/development-environment.md#abosde-で開発手順を選ぶ) | §3.14、pp.242–244、§3.16、pp.266–282 |
| GW コンテナ（ゲートウェイコンテナ） | A9E のインターフェースを操作し、計測データをクラウドへ送信できる配布コンテナ。ABOSDE で Python を使って拡張できる。 | [開発手順の選択](a9e/software/development-environment.md#abosde-で開発手順を選ぶ) ｜ [設定と運用](a9e/software/application-design.md#ゲートウェイコンテナの設定と運用) | §3.14.1–§3.14.2、pp.242–244、§3.15、pp.244–266、§6.10、pp.422–483 |
| `syslogd` / `logger` | `syslogd` はホストのログを受信・保存するサービス。`logger` は syslog にメッセージを送るコマンド。 | [コンテナのログを保存する](a9e/software/logging.md#コンテナのログを保存する) | §3.7.4.2、pp.197–199 |
| ログローテート | ログが規定サイズに達したときに過去分へ切り替える処理。A9E の標準ログは現行と直前の最大 2 ファイルを保持する。 | [ログの参照先](a9e/software/logging.md#ログの参照先) | §6.31.2、pp.581–582、§6.31.5、pp.582–583 |
| `atlog` / GPP（General Purpose Partition） | `atlog` はバージョン変更やロールバックなどの動作ログ。eMMC の汎用パーティションをマウントした `/var/at-log` に保存される。 | [動作ログを取り出す](a9e/software/logging.md#動作ログを取り出す) | §6.31.1–§6.31.4、pp.581–582 |
| WDOG / WDT（Watchdog Timer） | 定期的にキックされなくなるとシステムをリセットする監視タイマー。 | [ウォッチドッグの設定](a9e/software/logging.md#ログ設計とあわせて確認する設定) | §3.7.4.4、p.199、§6.31.3、p.582 |
| SBOM（Software Bill of Materials） | ソフトウェアを構成するパッケージやライセンスなどを記録する部品表。 | [SWU と同時に SBOM を生成する](a9e/software/sbom-and-licenses.md#swu-と同時に-sbom-を生成する) | §3.19–§3.19.1、pp.311–312 |
| SPDX（Software Package Data Exchange） | ソフトウェア構成やライセンスの情報を交換する規格。ABOSDE は SPDX 2.3 の JSON 形式で SBOM を出力する。 | [SBOM の出力形式](a9e/software/sbom-and-licenses.md#swu-と同時に-sbom-を生成する) | §3.19–§3.19.1、pp.311–312 |
| OSV-Scanner | SBOM に記載されたソフトウェアを既知の脆弱性データと照合するツール。 | [OSV-Scanner で既知の脆弱性を確認する](a9e/software/sbom-and-licenses.md#osv-scanner-で既知の脆弱性を確認する) | §3.20–§3.20.2、pp.312–314 |
| GPLv3 / AGPLv3 / LGPLv3 | GNU 系のソフトウェアライセンス。原典の検出コマンドは GPLv3 と AGPLv3 を対象とし、LGPLv3 は対象外。 | [SBOM 内の GPLv3 と AGPLv3 を確認する](a9e/software/sbom-and-licenses.md#sbom-内の-gplv3-と-agplv3-を確認する) | §3.20.3、pp.314–316 |
| Armadillo Twin | Armadillo の運用管理サービス。登録済み SBOM の定期スキャンで新たに検出した脆弱性を管理画面に表示する。 | [Armadillo Twin で運用中も確認する](a9e/software/sbom-and-licenses.md#armadillo-twin-で運用中も確認する) | §5.6、p.350 |
| 初期化インストールディスク | A9E 用イメージを書き込んだ microSD カード。A9E を起動して eMMC のソフトウェアを初期化し、ABOS を更新する。 | [初期化と ABOS の更新](a9e/os/abos.md#初期化と-abos-の更新) | §3.1.4、pp.70–76 |
| 量産用インストールディスク（クローン用） | 開発済み A9E のシステムを複製し、別の個体の eMMC へ書き込む起動用 microSD。 | [インストールディスクで書き込む](a9e/other/mass-production.md#インストールディスクで書き込む) | §4.4–§4.4.10、pp.324–339 |
| `installer_overrides.sh` / `INST_DATA` | インストール処理の前後に個体別設定やログ保存を行うスクリプトと、その配置先にできる任意の exFAT パーティション。 | [起動制限と個体別設定](a9e/other/mass-production.md#起動制限と個体別設定) | §4.4.9.3–§4.4.9.6、pp.334–339 |
| JTAG / SD ブート | JTAG はハードウェアのデバッグ用インターフェース。SD ブートは microSD を起動元にする機能。量産用インストールディスクの設定で無効化できる。 | [起動制限と個体別設定](a9e/other/mass-production.md#起動制限と個体別設定) | §4.4.9.1、pp.332–333 |
| eMMC | A9E が通常起動に使う内蔵ストレージ。ブートローダー、ABOS、アプリケーション領域などを収める。 | [eMMC のパーティション](a9e/os/storage.md#emmc-のパーティション) ｜ [使用可能なストレージ](a9e/hardware/specifications.md#使用可能なストレージ) | §2.1.3、p.42、§2.6–§2.7、pp.59–60、§3.1.4.2、pp.73–76 |
| rootfs（ルートファイルシステム） | OS のディレクトリ階層のルートとなるファイルシステム。A9E は eMMC に A 面と B 面を持つ。 | [eMMC のパーティション](a9e/os/storage.md#emmc-のパーティション) | §2.7、p.59 |
| A/B アップデート | 稼働面と更新先の二面を交互に使い、書き込み中も稼働面を保持する方式。 | [ABOS の更新とロールバック](a9e/os/rollback.md) ｜ [eMMC のパーティション](a9e/os/storage.md#emmc-のパーティション) | §3.3.4.3、p.110、§2.7、pp.59–60 |
| GPP（General Purpose Partition） | eMMC の汎用パーティション。A9E では予約、動作ログ、ログ予備、ユーザーの各領域がある。 | [eMMC のパーティション](a9e/os/storage.md#emmc-のパーティション) ｜ [GPP の用途とデバイス名](a9e/hardware/specifications.md#使用可能なストレージ) | §2.6、p.59、§2.7、p.60 |
| SWU イメージ | SWUpdate が 1 回の更新で適用する配布形式（`.swu`）。更新対象、署名付きの命令ファイル、チェックサムなどを含む。 | [SWU イメージを作る](a9e/os/swupdate.md#swu-イメージを作る) ｜ [初期設定のインストール](a9e/os/abos.md#初期設定のインストール) | §3.3.4.1、pp.109–110、§5.4、pp.347–349 |
| `mkswu` / `.desc` | `.desc` に更新時の命令を記述し、作業用 PC の `mkswu` で署名付きの SWU イメージを生成する。 | [desc の設定とコマンド](a9e/os/swupdate.md#desc-の設定とコマンド) | §5.4.1–§5.4.3、pp.347–349、§6.4、pp.373–382 |
| `sw-description` | SWU 内の命令ファイル。 `mkswu` が署名し、A9E は `/etc/swupdate.pem` の証明書で検証する。 | [署名と暗号化](a9e/os/swupdate.md#署名と暗号化) | §6.7–§6.8、pp.383–385 |
| `base_os` / `extra_os` | `base_os` は ABOS の rootfs 一括更新、`extra_os.<名前>` は rootfs の差分更新を示すコンポーネント名。 | [desc の設定とコマンド](a9e/os/swupdate.md#desc-の設定とコマンド) | §6.4.1、pp.373–375 |
| `POST_ACTION` | 更新完了後に本体の再起動・停止、次回起動まで待機、コンテナのみ再起動などを選ぶ設定。 | [更新完了後の挙動](a9e/os/swupdate.md#更新完了後の挙動) | §6.4.10、p.379 |
| OTA（Over-the-Air） | 機器にネットワーク経由で更新を配信する方法。A9E の原典では Armadillo Twin を推奨する。 | [インストール方法を選ぶ](a9e/os/swupdate.md#インストール方法を選ぶ) | §3.3.4、p.109、§3.3.4.5、pp.111–114 |
| `initial_setup.swu` | 初期化後の A9E にユーザー固有の証明書やログインパスワードなどを導入する SWU イメージ。 | [初期設定のインストール](a9e/os/abos.md#初期設定のインストール) | §3.1.5、pp.76–86 |
| Podman | ABOS 上でコンテナイメージとコンテナを管理するソフトウェア。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) ｜ [Podman の基本操作](a9e/software/containers.md#基本操作) | §2.1.3、p.42、§2.1.4.1、p.44、§6.9.1–§6.9.2、pp.386–400 |
| ホスト OS | A9E 上でコンテナの実行基盤を提供し、ネットワークや機器側の更新を管理する OS。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §3.3.1、p.107 |
| コンテナ | イメージから作成し、アプリケーションをホスト OS や他のコンテナから分離して実行する単位。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) ｜ [イメージとコンテナ](a9e/software/containers.md#イメージとコンテナ) | §2.1.3、pp.42–43、§3.3.1、p.107、§6.9.1–§6.9.2.1、pp.386–387 |
| コンテナイメージ | アプリケーションとその実行環境をまとめた、コンテナ作成のひな型。 | [イメージとコンテナ](a9e/software/containers.md#イメージとコンテナ) | §6.9.2–§6.9.2.1、pp.386–387 |
| `podman_start` / コンテナ起動設定 | A9E の `/etc/atmark/containers/*.conf` に指定したイメージや実行コマンドなどを使い、コンテナを作成・起動する ABOS のコマンドと設定。 | [起動設定](a9e/software/containers.md#起動設定) | §6.9.2.1、pp.386–387、§6.9.4、pp.402–412 |
| pod | 同じネットワーク名前空間を共有するコンテナのグループ。 | [ネットワークとサーバー](a9e/software/containers.md#ネットワークとサーバー) | §6.9.2.12、p.395、§6.9.4.7、p.406 |
| ボリュームマウント | ホストのファイルやディレクトリをコンテナ内のパスで使う設定。ABOS の起動設定では `add_volumes` を使う。 | [起動設定と実行時データの保存先](a9e/software/container-files.md#起動設定と実行時データの保存先) | §6.9.2.6、pp.389–390、§6.9.4.4、pp.403–405 |
| `container/resources/` | SWU 作成時にコンテナ内へコピーするファイルを配置する、ATDE 上の ABOSDE プロジェクトのディレクトリ。 | [イメージに組み込むファイルを配置する](a9e/software/container-files.md#イメージに組み込むファイルを配置する) | §3.18.1、pp.299–300 |
| SBOM（Software Bill of Materials） | コンテナイメージなどに含まれるソフトウェア部品やライセンス情報を記録する部品表。 | [イメージを導入・更新する](a9e/software/containers.md#イメージを導入更新する) ｜ [リリースと運用中の更新](a9e/software/build-and-install.md#リリースと運用中の更新) ｜ [Alpine Linux のビルド](a9e/software/build-and-install.md#alpine-linux-ルートファイルシステムをビルドする) | §6.9.5.1、pp.413–414、§6.9.6.1、p.415、§3.16.7、p.281、§3.17.7、p.298、§6.29.3、p.580 |
| OverlayFS | ABOS で eMMC の下位層と RAM の上位層を重ね、統合した rootfs として見せる仕組み。 | [OverlayFS の読み書き](a9e/os/persistence.md#overlayfs-の読み書き) | §3.3.5、pp.114–115、§6.2、pp.360–362 |
| セキュアエレメント | 対応する認証鍵や証明書を安全に保存・利用するためのハードウェア。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §2.1.3、pp.42–44、§3.3.1、p.107 |
| ロールバック | A/B 更新で保持した以前の面に戻すこと。起動失敗時の自動切り替えと手動切り替えがある。 | [ABOS の更新とロールバック](a9e/os/rollback.md) ｜ [ユーザーデータの保存先](a9e/os/persistence.md#ユーザーデータの保存先) | §3.3.4.4、p.111、§6.24、pp.555–556 |
| `abos-ctrl status` / `rollback-status` | 起動中の面、最終更新、ロールバック状態を確認する ABOS のコマンドと表示項目。 | [ロールバック状態を確認する](a9e/os/rollback.md#ロールバック状態を確認する) | §6.24、pp.555–556 |
| SSH（Secure Shell） / OpenSSH | SSH はネットワーク経由で暗号化された接続を確立し、リモートログインなどを行うプロトコル。OpenSSH はその実装。 | [SSH で A9E に接続する](a9e/os/ssh.md) | §6.14、p.521 |
| `sshd` | A9E の OpenSSH サーバー。既定では停止しており、`default` ランレベルに登録すると起動時に実行される。 | [SSH サーバーを自動起動する](a9e/os/ssh.md#ssh-サーバーを自動起動する) | §6.14、p.521 |
| `persist_file` | ホスト rootfs の RAM 上の変更を eMMC に反映するコマンド。OS 更新用の保持ルールも登録できる。 | [開発時の変更を保存する](a9e/os/persistence.md#persist_file-で開発時の変更を保存する) ｜ [SSH の自動起動例](a9e/os/ssh.md#ssh-サーバーを自動起動する) ｜ [シリアルコンソールでの例](a9e/os/serial-console.md#起動ログとログイン) | §6.2、pp.360–365、§3.1.7.4、p.100、§6.14、p.521 |
| SWUpdate | A9E でソフトウェアの更新を適用する仕組み。端末の `swupdate` が SWU イメージを検証し、更新先へインストールする。 | [SWUpdate でソフトウェアを更新する](a9e/os/swupdate.md) ｜ [量産用 SWU](a9e/other/mass-production.md#swupdate-で書き込む) | §4.5、pp.339–340、§3.3.3–§3.3.4、pp.108–114、§6.3、pp.365–373 |
| `swupdate_preserve_files` | OS 更新で旧 rootfs からコピーするファイルとタイミングを指定する設定。 | [OS 更新をまたいで保持する](a9e/os/persistence.md#swupdate_preserve_files-で-os-更新をまたいで保持する) | §6.5、pp.382–383 |
| ユーザーデータディレクトリ | 電源断・SWUpdate 後もデータを保持する領域。`/var/app/volumes` と `/var/app/rollback/volumes` はロールバック時の扱いが異なる。 | [ユーザーデータの保存先](a9e/os/persistence.md#ユーザーデータの保存先) | §3.3.5.1、pp.115–116 |
| Btrfs / CoW（Copy-on-Write） | ユーザーデータ領域のファイルシステムと、変更内容を別の領域に書き出す仕組み。 | [ユーザーデータの保存先](a9e/os/persistence.md#ユーザーデータの保存先) | §3.3.5.1、pp.115–116 |
| シリアルコンソール | A9E の USB コンソールを介して、作業用 PC で起動ログを読み、ABOS にログインできる端末。 | [シリアルコンソールで A9E に接続する](a9e/os/serial-console.md) | §3.1.7、pp.96–102 |
| COM ポート | Windows がシリアルポートに割り当てる名前。Tera Term では A9E の USB コンソールに対応する COM 番号を選ぶ。 | [Windows で Tera Term を使う](a9e/os/serial-console.md#windows-で-tera-term-を使う) | §3.1.7.2、pp.97–98 |
| 8N1 | データ長 8 ビット、パリティなし、ストップビット 1 ビットを表すシリアル通信の表記。 | [配線と共通設定](a9e/os/serial-console.md#配線と共通設定) | §6.34.1、pp.588–590 |
| Tera Term / minicom | A9E のシリアルコンソールに接続する端末ソフトウェア。Windows では Tera Term、Linux・ATDE では minicom を使える。 | [Tera Term](a9e/os/serial-console.md#windows-で-tera-term-を使う) ｜ [minicom](a9e/os/serial-console.md#linuxatde-で-minicom-を使う) | §3.1.7.2、pp.97–98、§6.34、pp.587–591 |
| U-Boot | ABOS の起動前に動くブートローダー。シリアルコンソールから起動ログやプロンプトを確認できる。 | [起動ログとログイン](a9e/os/serial-console.md#起動ログとログイン) | §3.1.7.3、pp.98–99 |
| NetworkManager / `nmcli` | ネットワーク設定を接続プロファイルとして管理するサービスと、その CLI。 | [接続詳細設定と nmcli](a9e/os/network.md#接続詳細設定と-nmcli) | §6.16.2–§6.16.3、pp.523–527 |
| WWAN（Wireless Wide Area Network） | LTE などのモバイル回線による広域無線ネットワーク。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §3.8.7、pp.209–213 |
| APN（Access Point Name） | LTE データ通信で接続先のネットワークを指定する事業者提供の設定値。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §6.16.5.1・§6.16.5.3、pp.528–530 |
| MCC/MNC（Mobile Country Code / Mobile Network Code） | モバイル網の国と事業者を識別するコード。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §3.8.7、p.211、§6.16.5.5、p.531 |
| WLAN（Wireless Local Area Network） | Wi-Fi などの無線 LAN。A9E は対応モデルで子機または AP として動作する。 | [WLAN](a9e/os/network.md#wlan) ｜ [無線 LAN のハードウェア](a9e/hardware/interfaces/communication.md#無線-lan) | §3.8.8、pp.213–217、§3.6.3、pp.150–151 |
| AP（Access Point） / SSID（Service Set Identifier） | AP は無線 LAN の子機が接続する装置。SSID はその無線ネットワークの識別名。 | [WLAN](a9e/os/network.md#wlan) | §3.8.8、pp.213–217、§6.16.7、pp.538–541 |
| DHCP（Dynamic Host Configuration Protocol） | IP アドレスなどを自動配布するプロトコル。A9E はアドレスを取得するクライアントにも、配布するサーバーにもなれる。 | [DHCP サーバー](a9e/os/network.md#dhcp-サーバー) ｜ [接続詳細設定](a9e/os/network.md#接続詳細設定と-nmcli) | §3.8.9–§3.8.10、pp.217–221、§6.16.3.6、pp.525–526 |
| NAT（Network Address Translation） | ネットワーク間の中継でパケットの IP アドレスを変換する仕組み。 | [NAT とポートフォワーディング](a9e/os/network.md#nat-とポートフォワーディング) | §3.8.11、pp.221–223 |
| ポートフォワーディング | 指定ポートへの着信を、設定した宛先 IP アドレスとポートへ転送すること。 | [NAT とポートフォワーディング](a9e/os/network.md#nat-とポートフォワーディング) | §3.8.11、pp.221–223 |
| IP フィルタリング / `iptables` | IP アドレスやプロトコルなどを条件に受信・転送パケットを制御すること。ABOS Web の設定と CLI の手順は `iptables` を使う。 | [IP フィルタリング](a9e/os/network.md#ip-フィルタリング) | §3.8.12、pp.223–228、§6.16.8、pp.541–543 |
| VPN（Virtual Private Network） / OpenVPN | ネットワーク上に仮想的な専用接続を作る仕組み。ABOS Web は OpenVPN クライアントをコンテナで実行する。 | [VPN](a9e/os/network.md#vpn) | §3.8.13、pp.228–230、§6.12.6.12、pp.506–508 |
| NTP（Network Time Protocol） | ネットワーク上の時刻サーバーと機器の時刻を同期するプロトコル。 | [時刻同期](a9e/os/time-sync.md) | §3.12、pp.241–242、§6.12.5、pp.488–490 |
| `chronyd` / `chronyc` | ABOS の NTP 同期サービスと、同期先などを確認するクライアントコマンド。 | [CLI で時刻同期を設定](a9e/os/time-sync.md#cli-で設定する) | §3.12、pp.241–242 |
| DNS（Domain Name System） | ホスト名から IP アドレスなどを引く仕組み。A9E では DHCP から取得するか、接続プロファイルに DNS サーバーを指定する。 | [接続詳細設定と nmcli](a9e/os/network.md#接続詳細設定と-nmcli) | §6.16.3.7、p.526 |
| `hostapd` / `dnsmasq` | CLI で WLAN AP を構成するとき、無線 AP を動かすサービスと、子機にアドレスを配布する DNS・DHCP サービス。 | [WLAN](a9e/os/network.md#wlan) ｜ [DHCP サーバー](a9e/os/network.md#dhcp-サーバー) | §6.16.7、pp.538–541 |
| REST API | HTTP のメソッドとパスを使い、アプリケーションや CLI から ABOS Web の設定を参照・変更するインターフェース。 | [ネットワーク設定](a9e/os/network.md#rest-api-で設定する) ｜ [時刻同期](a9e/os/time-sync.md#rest-api-で設定する) | §6.12.6、pp.490–512 |
| BTO（Build to Order） | モジュールやケースの有無、部品実装、ROM イメージ書き込みなどを指定して量産用の機器を注文するサービス。 | [製品ラインアップ](a9e/hardware/specifications.md#製品ラインアップ) ｜ [アンテナ接続](a9e/hardware/interfaces/communication.md#bto-で外付けアンテナを使う) ｜ [量産工程と調達方法](a9e/other/mass-production.md#量産工程と調達方法) | §4.2、p.323、§2.2、pp.46–48、§3.4.4.5、pp.123–125 |
| LTE Cat.1 bis | A9E のモバイル通信対応モデルが搭載する LTE の端末カテゴリ。A9E では nanoSIM と LTE 用外付けアンテナを使用する。 | [主要仕様](a9e/hardware/specifications.md#主要仕様) ｜ [LTE インターフェース](a9e/hardware/interfaces/communication.md#lte) | §2.3、pp.49–52、§3.6.6、pp.156–158 |
| WLAN/BT/TH | 無線 LAN、Bluetooth、IEEE 802.15.4（TH）に対応する A9E のコンボモジュール。搭載モデルでは ANT1 に外付けアンテナを接続する。 | [製品ラインアップ](a9e/hardware/specifications.md#製品ラインアップ) ｜ [ANT1 の位置](a9e/hardware/ports.md#コネクタの位置と用途) ｜ [Bluetooth と TH](a9e/hardware/interfaces/communication.md#bluetooth-と-th) | §2.3–§2.4、pp.49–56、§3.6.3–§3.6.5、pp.150–156 |
| Wi-SUN | A9E の対応モデルが B ルート、HAN、Enhanced HAN に使う無線通信方式。モデルにより内蔵または外付けアンテナを使う。 | [主要仕様](a9e/hardware/specifications.md#主要仕様) ｜ [Wi-SUN モデルのブロック図](a9e/hardware/specifications.md#wi-sun-モデル) ｜ [Wi-SUN の接続と設定](a9e/hardware/interfaces/communication.md#wi-sun-と-enocean) | §2.3、pp.51–52、§2.5、p.58、§3.6.19、pp.185–188 |
| SMA / RP-SMA（Reverse Polarity SMA） | 外付けアンテナ用のコネクタ。A9E の ANT2 は LTE 用の SMA、ANT1 はモデルに応じて Wi-SUN 用の SMA または WLAN/BT/TH 用の RP-SMA。 | [コネクタの位置と用途](a9e/hardware/ports.md#コネクタの位置と用途) | §2.4、pp.53–56 |
| RS-485 | A9E の端子台で使える 2 線式のシリアル通信規格。内蔵の 120 Ω 終端抵抗は SW3 で切り替える。 | [端子台と信号](a9e/hardware/ports.md#コネクタの位置と用途) ｜ [SW3](a9e/hardware/ports.md#スイッチと-led) ｜ [UART と RS-485](a9e/hardware/interfaces/peripherals.md#uart-と-rs-485) | §2.3–§2.4、pp.49–56、§3.6.10、pp.168–171 |
| RTC（Real-Time Clock） | 日時を保持する基板上の時計。A9E では CON9 の電池からバックアップ給電できる。 | [RTC バックアップ電池の位置](a9e/hardware/ports.md#コネクタの位置と用途) ｜ [RTC の接続と設定](a9e/hardware/interfaces/peripherals.md#rtc-とユーザー入出力) ｜ [RTC アラームで起床](a9e/hardware/power-management.md#deep-sleep-に移行する) | §2.3–§2.4、pp.49–56、§3.6.14、pp.176–179、§6.1.2.2、pp.354–355 |
| pSLC（pseudo Single-Level Cell） | フラッシュメモリーを 1 セルあたり 1 ビットで使う方式。A9E の eMMC は出荷時に pSLC に設定される。 | [主要仕様](a9e/hardware/specifications.md#主要仕様) | §2.3、pp.49–52 |
| microSD / microSDHC / microSDXC | A9E の CON4 で使える着脱式ストレージカード。microSD は復旧や初期化にも使用できる。 | [使用可能なストレージ](a9e/hardware/specifications.md#使用可能なストレージ) | §2.4、pp.53–56、§2.6、p.59 |
| スナップフィット | ツメをはめ込んで部品を固定する方式。A9E のケーストップとボトムは 4 か所のツメで固定する。 | [ケースの組み立て](a9e/hardware/ports.md#ケースの組み立て) ｜ [ケースの分解](a9e/hardware/ports.md#ケースの分解) | §3.5–§3.5.2、pp.139–144 |
| Ethernet / AUTO-MDIX | Ethernet は有線 LAN の通信規格。A9E の AUTO-MDIX はケーブルに応じて送受信端子を自動で切り替える。 | [Ethernet](a9e/hardware/interfaces/communication.md#ethernet) | §3.6.2、pp.149–150 |
| nanoSIM | LTE の加入者情報を保持する小型 SIM カード。A9E では CON7 に挿入する。 | [LTE](a9e/hardware/interfaces/communication.md#lte) | §3.6.6.1、pp.156–157 |
| BLE（Bluetooth Low Energy） | Bluetooth の低消費電力通信方式。A9E ではコンボモジュール搭載モデルが対応する。 | [Bluetooth と TH](a9e/hardware/interfaces/communication.md#bluetooth-と-th) | §3.6.4、pp.151–153 |
| TH（Thread） | IEEE 802.15.4 を利用するネットワーク方式。A9E のコンボモジュールでは Bluetooth と排他で使用する。 | [Bluetooth と TH](a9e/hardware/interfaces/communication.md#bluetooth-と-th) | §3.6.4–§3.6.5、pp.151–156 |
| EnOcean | センサーなどの機器に使われる無線通信方式。原典では UART 接続した EnOcean デバイスを扱う。 | [Wi-SUN と EnOcean](a9e/hardware/interfaces/communication.md#wi-sun-と-enocean) | §3.6.21、pp.189–190 |
| GPIO（General-Purpose Input/Output） / libgpiod | 汎用デジタル入出力と、Linux の GPIO キャラクターデバイスを操作するライブラリ・ツール。 | [GPIO](a9e/hardware/interfaces/peripherals.md#gpio) | §3.6.11、pp.171–173 |
| UART（Universal Asynchronous Receiver/Transmitter） | 非同期シリアル通信用の送受信回路。A9E ではコンソールや RS-485、拡張用のシリアル接続に使う。 | [UART と RS-485](a9e/hardware/interfaces/peripherals.md#uart-と-rs-485) | §3.6.10、pp.168–171、§3.6.18、pp.184–185 |
| I²C（I2C） | クロック（SCL）とデータ（SDA）の 2 線でデバイスと通信するバス。A9E では拡張用 I2C7 などがある。 | [I²C](a9e/hardware/interfaces/peripherals.md#i2c) | §3.6.12、pp.173–174、§3.6.18、pp.184–185 |
| USB ホスト / VBUS | USB 周辺機器を接続する側のポートと、その給電線。A9E の CON6 は USB 2.0 ホストで、VBUS をオン・オフできる。 | [USB ホスト](a9e/hardware/interfaces/peripherals.md#usb-ホスト) | §3.6.7、pp.158–162 |
| DI / DO（Digital Input / Digital Output） | A9E の CON3 にある絶縁型の接点入力と接点出力。 | [接点入出力](a9e/hardware/interfaces/peripherals.md#接点入出力) | §3.6.8–§3.6.9、pp.163–168 |
| PWM（Pulse Width Modulation） | パルスの幅を変えて出力を制御する方式。A9E の同一 TPM 内では周期を共有する。 | [PWM](a9e/hardware/interfaces/peripherals.md#pwm) | §3.6.13、pp.174–176 |
| ピンマルチプレクス | 同じ端子に複数の機能候補を持たせ、用途に応じて GPIO や UART などを割り当てる仕組み。 | [拡張基板と CON10](a9e/hardware/interfaces/peripherals.md#拡張基板と-con10) | §3.4.4、pp.118–119、§3.6.18、pp.184–185 |
| ONOFF / PMIC（Power Management IC） | ONOFF は外部から電源状態を切り替える信号。PMIC は SoC の要求に従って電源を制御する IC。 | [外部からの電源制御](a9e/hardware/interfaces/peripherals.md#外部からの電源制御) | §3.4.5.5–§3.4.5.8、pp.130–132 |
| IIO（Industrial I/O） | Linux で A/D コンバーターなどを扱う仕組み。A9E はラベルが vin の IIO デバイスを使って入力電圧を監視する。 | [入力電圧を監視する](a9e/hardware/power.md#入力電圧を監視する) | §3.6.22、pp.190–192 |
| VIN / GND | VIN は正側の電源入力、GND は電源の基準電位。A9E の端子台では CON3 の 11 番と 12 番を使う。 | [電源入力](a9e/hardware/power.md#電源入力) | §3.6.20、pp.188–189 |
| `power-alertd` | 入力電圧を周期的に測り、設定したしきい値で通知などの処理を実行する ABOS サービス。 | [しきい値監視](a9e/hardware/power.md#power-alertd-でしきい値を監視する) | §6.15、pp.521–522 |
| TEMPMON（Temperature Monitor） | A9E の i.MX 8ULP に内蔵された温度センサー。 | [CPU 温度を読む](a9e/hardware/power.md#cpu-温度を読む) | §6.18、p.545 |
| サーマルシャットダウン | 温度が設定値に達したときにシステムを停止する保護機能。A9E の初期値は 95 ℃。 | [CPU 温度を読む](a9e/hardware/power.md#cpu-温度を読む) | §6.18、p.545 |
| `atmark-thermal-profiler` | 温度や CPU 使用率などを CSV に記録する ABOS の開発用ツール。 | [運用時の負荷で温度を記録する](a9e/hardware/power.md#運用時の負荷で温度を記録する) | §6.21、pp.551–554 |
| Active / Shutdown | Active は通常動作、Shutdown は Linux と CPU を停止する省電力モード。 | [動作モードと起床条件](a9e/hardware/power-management.md#動作モードと起床条件) | §3.7.3、pp.194–196、§6.1.1、pp.352–353 |
| Deep Sleep / Suspend-to-RAM | CPU を待機させ、メモリー上の実行状態を保持して起床後に再開するモード。 | [Deep Sleep に移行する](a9e/hardware/power-management.md#deep-sleep-に移行する) | §3.7.3.5、p.196、§6.1.2、pp.353–355 |
| Deep Sleep(SMS) / SMS（Short Message Service） | 携帯電話網の短いメッセージを受信して起床できる Deep Sleep モード。 | [SMS で起床する](a9e/hardware/power-management.md#sms-で起床する) | §3.7.3.6、p.196、§6.1.3、pp.355–356 |
| `power-utils` | A9E の省電力遷移を制御するコマンド。コンテナ終了時の間欠動作は `power-utils.conf` で設定する。 | [コンテナ終了をトリガにする](a9e/hardware/power-management.md#コンテナ終了をトリガにする) ｜ [遷移を一時停止または無効化する](a9e/hardware/power-management.md#遷移を一時停止または無効化する) | §6.1.4–§6.1.6、pp.356–360 |
| `signal_indicator` / DTS overlay | `signal_indicator` は安全な電源切断のタイミングを GPIO で通知する。起動時に Device Tree に適用する DTS overlay で通知出力を選ぶ。 | [安全に電源を切断する](a9e/hardware/power.md#安全に電源を切断する) | §6.22、pp.554–555 |
| `cloud_agent.conf` / `sensing_mgr.conf` | ゲートウェイコンテナのクラウド接続用設定と、インターフェース・送信動作用設定。 | [設定と運用](a9e/software/application-design.md#ゲートウェイコンテナの設定と運用) | §3.15.4、pp.248–259、§6.10.8、p.445 |
| Modbus RTU | A9E のゲートウェイコンテナが RS-485 経由で外部機器のレジスタ読み書きに用いる通信方式。 | [設定と運用](a9e/software/application-design.md#ゲートウェイコンテナの設定と運用) | §3.15.4.3、pp.257–259、§6.10.1、p.422 |
| Dockerfile | コンテナイメージの作成時に実行するパッケージ導入やリソースのコピーなどを記述するファイル。 | [コンテナと SWU の設定](a9e/software/build-and-install.md#コンテナと-swu-の設定) | §3.16.3.3、pp.269–271、§3.17.3.3、pp.285–287 |
| `development.swu` / `release.swu` | ABOSDE が生成する開発確認用と製品配布・運用更新用の SWU イメージ。 | [開発から書き込みまで](a9e/software/build-and-install.md#開発から書き込みまで) ｜ [リリースと運用中の更新](a9e/software/build-and-install.md#リリースと運用中の更新) | §3.15–§3.17、pp.244–299、§5.3、pp.346–347 |
| build-rootfs | ATDE 上で A9E 向け Alpine Linux ルートファイルシステムを構成し、アーカイブにするツール。 | [Alpine Linux のビルド](a9e/software/build-and-install.md#alpine-linux-ルートファイルシステムをビルドする) | §6.29.3、pp.577–581 |
| 活線挿抜 | 機器の通電中にコネクタなどを着脱すること。A9E で対応するのは LAN、USB、microSD のうち個別に禁止されていないもの。 | [設計と取扱い](a9e/other/safety-and-warranty.md#設計と取扱い) | §1.2.2、p.32 |
| ESD（Electrostatic Discharge）／雷サージ | ESD は帯電した物体などからの静電気放電。雷サージは雷に伴って配線に侵入しうる過渡的な異常電圧・電流。 | [設置環境と配線](a9e/other/installation.md#設置環境と配線) | §3.4.3、p.118、§5.2.6、p.343 |
| STA（Station） | 無線 LAN の子機モード。A9E では使用場所・周波数帯に応じて STA と AP の利用条件が異なる。 | [無線と通信回線の制約](a9e/other/safety-and-warranty.md#無線と通信回線の制約) | §1.2.2、p.34 |
| MAC アドレス | ネットワークインターフェースを識別するアドレス。A9E では稼働中の値と、出荷時に書き込まれた Ethernet の値を確認できる。 | [表示と個体識別](a9e/other/installation.md#表示と個体識別) | §5.2.8、pp.343–345 |
| `EXT_CSD_PRE_EOL_INFO` | eMMC の予備領域の使用状況を示す指標。A9E では `mmc extcsd read` の結果で確認する。 | [eMMC の寿命を確認する](a9e/other/installation.md#emmc-の寿命を確認する) | §5.7.2、p.350 |
| PCN（Product Change Notification）／EOL（End of Life） | PCN は製品の部品などの変更通知。EOL は製品の生産終了を指す。 | [部品変更と生産終了の通知](a9e/other/installation.md#部品変更と生産終了の通知) | §5.8、pp.350–351 |
| データリテンション／ECC（Error Correcting Code） | 原典でのデータリテンション処理は、読み出しによって NAND フラッシュの電荷を補う処理。ECC は読み出し時のデータ誤りを訂正する符号。 | [長期保管時のデータ保持](a9e/other/installation.md#長期保管時のデータ保持) | §6.30、p.581 |
| `abos-ctrl reset-default` | ABOS で所定のユーザー設定とユーザーデータを一括削除するコマンド。オプションなしで対象を確認し、`-f` を付けると実際に削除する。 | [一括削除を実行する](a9e/other/disposal.md#一括削除を実行する) | §3.22、pp.317–320 |
| `blkdiscard` | ブロックデバイスのデータ領域を破棄するコマンド。A9E のインストールディスクが eMMC の初期化に使用する。 | [運用終了時の回収と廃棄](a9e/other/disposal.md#運用終了時の回収と廃棄) | §5.9、p.351 |

## AWS IoT Greengrass V2

出典は [AWS IoT Greengrass デベロッパーガイド、バージョン 2](../greengrass-v2-developer-guide.pdf#page=26) です。本文ページと節の対応は [原典索引](aws/greengrass-v2/guide-index.md) を参照してください。

| 用語 | 定義 | 関連ページ | 原典 |
| --- | --- | --- | --- |
| AWS IoT モノ（Thing）／モノのグループ（Thing Group） | モノは実機や論理エンティティを表すレジストリ項目。モノのグループは複数のコアデバイスをまとめて管理・配布するときに使える。 | [AWS IoT モノ](aws/greengrass-v2/fundamentals/architecture.md#aws-iot-モノ) | 主要なコンセプト、p. 3 |
| デプロイターゲット（`targetArn`） | 配布対象の AWS IoT モノまたはモノグループを特定する ARN。サブデプロイの対象にはモノグループを指定する。 | [配布先の比較](aws/greengrass-v2/deployment/targets.md#配布先の比較) | コアデバイスのデプロイ、p. 1538、デプロイの作成、p. 1550、サブデプロイを作成する、pp. 1571–1572 |
| 継続デプロイ／リビジョン | 有効な配布は新たに対象グループへ加わった端末にも送られる。同じターゲットの新しいリビジョンはそのターゲットの以前の配布を置き換える。 | [継続デプロイと複数ターゲットの設定](aws/greengrass-v2/deployment/targets.md#継続デプロイと複数ターゲットの設定) | コアデバイスのデプロイ、p. 1538、デプロイ、p. 1547 |
| デプロイ状態（`deploymentStatus`）／AWS IoT ジョブ | 前者はリビジョン単位の配布状態、後者は対象に配布するジョブ。同じジョブの端末ごとの実行はモノ名で区別する。 | [配布全体と端末状態の読み方](aws/greengrass-v2/deployment/offline-devices.md#配布全体と端末状態の読み方) | デプロイのステータスを確認する、pp. 1576–1578 ｜ [Deployment](https://docs.aws.amazon.com/greengrass/v2/APIReference/API_Deployment.html) |
| 配布待ち（`QUEUED`） | 端末のジョブ実行がキューにあり、実行待ちの状態。端末の接続状態は別途確認する。 | [配布全体と端末状態の読み方](aws/greengrass-v2/deployment/offline-devices.md#配布全体と端末状態の読み方) | デバイスへのデプロイのステータスを確認する、pp. 1577–1578 ｜ [EffectiveDeployment](https://docs.aws.amazon.com/greengrass/v2/APIReference/API_EffectiveDeployment.html) |
| 端末への配布状態（`coreDeviceExecutionStatus`） | 配布リビジョンを個々のコアデバイスに適用した結果。モノグループへの成功は `SUCCEEDED`、モノへの成功は `COMPLETED`。 | [照会先と状態の対応](aws/greengrass-v2/operations/status-and-events.md#照会先と状態の対応) | デバイスへのデプロイのステータスを確認する、pp. 1577–1580 ｜ [EffectiveDeployment](https://docs.aws.amazon.com/greengrass/v2/APIReference/API_EffectiveDeployment.html) |
| コアデバイスのヘルス（`HEALTHY`／`UNHEALTHY`） | Greengrass Core ソフトウェアとコンポーネントの報告済みの健全性。`lastStatusUpdateTimestamp` は端末状態の最終更新時刻。 | [コアデバイスのヘルス状態を確認する](aws/greengrass-v2/operations/status-and-events.md#コアデバイスのヘルス状態を確認する) | コアデバイスのステータスを確認する、pp. 1624–1625 ｜ [GetCoreDevice](https://docs.aws.amazon.com/greengrass/v2/APIReference/API_GetCoreDevice.html) |
| コンポーネントのライフサイクル状態（`lifecycleState`） | インストール済みコンポーネントの実行段階やエラー状態。`lastStatusChangeTimestamp` は状態変化に基づく鮮度、`lastReportedTimestamp` はその状態を含むメッセージの最後の送信時刻。 | [コンポーネントステータスを確認する](aws/greengrass-v2/operations/status-and-events.md#コアデバイスのコンポーネントステータスを確認する) | コアデバイスのステータスを確認する、pp. 1625–1626 ｜ [InstalledComponent](https://docs.aws.amazon.com/greengrass/v2/APIReference/API_InstalledComponent.html) |
| Amazon EventBridge の Greengrass V2 状態変更イベント | 端末への配布結果またはコンポーネントの状態変更を伝えるベストエフォート通知。`detail-type` で 2 種類を識別し、`time` で発生順を確認する。 | [通知を照会結果に対応付ける](aws/greengrass-v2/operations/status-and-events.md#通知を照会結果に対応付ける) | デプロイとコンポーネントのヘルスステータス通知を受け取る、pp. 1616–1620 |
| ジョブ実行の時刻（`queuedAt`／`startedAt`／`lastUpdatedAt`） | 端末のジョブ実行のキュー投入・実行開始・最終更新の時刻。 | [配布全体と端末状態の読み方](aws/greengrass-v2/deployment/offline-devices.md#配布全体と端末状態の読み方) | デプロイのステータスを確認する、p. 1580 ｜ [JobExecution](https://docs.aws.amazon.com/iot/latest/apireference/API_JobExecution.html) |
| デプロイ結果の詳細（`detailed-deployment-status`／`deployment-failure-cause`） | 端末の適用結果と失敗理由を表す、AWS IoT ジョブ実行の詳細。 | [デバイスへのデプロイのステータスを確認する](aws/greengrass-v2/deployment/offline-devices.md#デバイスへのデプロイのステータスを確認する) | デプロイのステータスを確認する、pp. 1578–1580 |
| デプロイポリシー（`deploymentPolicies`） | コアでの更新通知、設定検証、適用に失敗した場合の処理を指定する設定。 | [デプロイポリシー](aws/greengrass-v2/deployment/rollout-policies.md#手順-5-デプロイポリシー) | デプロイの作成、pp. 1555–1558 |
| 障害処理ポリシー／失敗時ポリシー（`failureHandlingPolicy`） | コアが適用に失敗したときの処置。既定の `ROLLBACK` は以前の設定に戻し、`DO_NOTHING` は新設定を保持する。ブートストラップ失敗時は指定にかかわらず以前の設定に戻す。 | [デプロイの作成の手順 5](aws/greengrass-v2/deployment/failure-and-recovery.md#デプロイの作成の手順-5) | デプロイオプション p. 1548、デプロイの作成 pp. 1556–1558 |
| 手動キャンセル（`CancelDeployment`） | アクティブな Greengrass デプロイの未受信端末への配布を止める。適用済みのコンポーネントには変更を加えない。成功時のデプロイ状態は `CANCELED`。 | [デプロイをキャンセルする](aws/greengrass-v2/deployment/failure-and-recovery.md#デプロイをキャンセルする) | デプロイをキャンセルする、pp. 1575–1576 |
| 展開の改訂／再配布 | 改訂は既存ターゲットに新しいリビジョンを作る操作。再配布は修正した構成や検証済みの版を新規作成または改訂で再度届ける運用。 | [復旧操作の比較](aws/greengrass-v2/deployment/failure-and-recovery.md#復旧操作の比較) | 展開の改訂、pp. 1573–1575。再配布の判断は A9E 向け設計補足 |
| IoT ジョブ設定（`iotJobConfiguration`） | 通知速度、自動中止、端末単位の実行中タイムアウトを指定する設定。 | [ジョブ設定](aws/greengrass-v2/deployment/rollout-policies.md#手順-6-ジョブ設定) | デプロイの作成、pp. 1558–1559 |
| 固定・指数ロールアウト | 対象へのジョブ通知速度を台／分で制御する方式。固定は一定の上限、指数は指定条件に応じて上限まで増速する。 | [展開速度](aws/greengrass-v2/deployment/rollout-policies.md#展開速度) | デプロイオプション p. 1549、デプロイの作成 p. 1559 |
| 自動中止（`abortConfig`） | 指定種別の失敗割合と最低件数を基に、新規展開と待機中の実行を停止する設定。 | [中止条件](aws/greengrass-v2/deployment/rollout-policies.md#中止条件) ｜ [手動キャンセルとの比較](aws/greengrass-v2/deployment/failure-and-recovery.md#復旧操作の比較) | デプロイオプション pp. 1548–1549、デプロイの作成 p. 1559 |
| 実行中タイムアウト（`inProgressTimeoutInMinutes`） | 端末ごとのジョブ実行が `IN_PROGRESS` になってから数える分単位の期限。 | [実行中のタイムアウト](aws/greengrass-v2/deployment/rollout-policies.md#実行中のタイムアウト) | デプロイオプション p. 1549、デプロイの作成 p. 1559 |
| 先行配布 | 少数の対象で適用と動作を確認し、条件を通過してから別の対象への配布を開始する運用。 | [少数の先行配布から拡大する](aws/greengrass-v2/deployment/rollout-policies.md#少数の先行配布から拡大する) | A9E 向け設計補足。根拠はデプロイの作成、pp. 1555–1559 |
| サブデプロイ／親ターゲット（`parentTargetArn`） | 親デプロイの端末の一部を子モノグループで選ぶ配布。親ターゲットは親モノグループの ARN。Nucleus 2.9.0 以降で使用できる。 | [サブデプロイを作成する](aws/greengrass-v2/deployment/targets.md#サブデプロイを作成する) | サブデプロイを作成する、pp. 1569–1572 |
| ターゲットバージョン要件の競合 | 一台に適用される複数ターゲットが同じコンポーネントに両立しない版を要求し、デプロイを解決できない状態。 | [シナリオ 1](aws/greengrass-v2/deployment/targets.md#シナリオ-1ターゲットバージョン要件の競合) | コンポーネント依存の解決、pp. 1540–1542 |
| `greengrass:ListThingGroupsForCoreDevice` | コアデバイスが所属するモノグループの取得を許可する AWS IoT ポリシーアクション。グループ離脱後のデプロイ処理は、権限と Nucleus の版に依存する。 | [モノのグループからデバイスを削除する](aws/greengrass-v2/deployment/targets.md#モノのグループからデバイスを削除する) | モノのグループからデバイスを削除する、pp. 1546–1547、コアデバイスのアクション、p. 2150 |
| AWS IoT Core | AWS IoT のモノを管理するレジストリと、クラウド側の MQTT メッセージングを提供するサービス。 | [責務と通信経路](aws/greengrass-v2/fundamentals/architecture.md#責務と通信経路) | 主要なコンセプト、pp. 3–4、機能、p. 6 |
| Greengrass クラウドサービス | API とコンソールで、コアデバイスに配布するコンポーネントと構成を管理するサービス。 | [責務と通信経路](aws/greengrass-v2/fundamentals/architecture.md#責務と通信経路) | 仕組み、pp. 2–3、機能、pp. 5–6 |
| Greengrass コアデバイス | Greengrass Core ソフトウェアを動かし、コンポーネントを実行する AWS IoT のモノ。 | [Greengrass コアデバイス](aws/greengrass-v2/fundamentals/architecture.md#greengrass-コアデバイス) | 主要なコンセプト、p. 3 |
| Greengrass クライアントデバイス／Greengrass 検出 | クライアントデバイスはコアデバイスとローカル MQTT で通信する AWS IoT のモノ。検出で接続先のコアの情報を取得できる。 | [Greengrass クライアントデバイス](aws/greengrass-v2/fundamentals/architecture.md#greengrass-クライアントデバイス) | 主要なコンセプト、pp. 3–4 |
| クライアントデバイスの関連付け | Greengrass クラウド側で、クライアントが検出できるコアを登録する設定。 | [関連付け](aws/greengrass-v2/integration/local-iot-devices.md#クライアントデバイスを関連付ける) | クライアントデバイスを関連付ける、pp. 1943–1945 |
| Client device auth（`aws.greengrass.clientdevices.Auth`） | MQTT に接続するローカルクライアントの認証と、グループごとの MQTT 操作の認可を担う。 | [サポート用コンポーネント](aws/greengrass-v2/integration/local-iot-devices.md#クライアントデバイスサポート用の-greengrass-コンポーネント) | クライアントデバイスサポート用の Greengrass コンポーネント、p. 1940 |
| ローカル MQTT ブローカー（Moquette／EMQX） | コア上でクライアントの MQTT 接続とメッセージを処理する。Moquette は MQTT 3.1.1、EMQX は MQTT 5、既定ポートはどちらも 8883。 | [サポート用コンポーネント](aws/greengrass-v2/integration/local-iot-devices.md#クライアントデバイスサポート用の-greengrass-コンポーネント) | クライアントデバイスサポート用の Greengrass コンポーネント、pp. 1940–1941 |
| IP Detector（`aws.greengrass.clientdevices.IPDetector`） | クライアントがクラウド検出で取得できるよう、ローカル MQTT ブローカーの接続先を Greengrass に自動報告するオプションのコンポーネント。 | [接続とメッセージ経路](aws/greengrass-v2/integration/local-iot-devices.md#接続とメッセージ経路) | クライアントデバイスサポート用の Greengrass コンポーネント、pp. 1941–1942 |
| オフライン認証／`clientDeviceTrustDurationMinutes` | クラウド到達不能時に初回のオンライン検証で保存した情報を有効期限内の再接続に使う機能と、情報を信頼する時間（分）の設定。既定は 1 分。 | [オフライン認証](aws/greengrass-v2/integration/local-iot-devices.md#オフライン時のクライアントの認証) | オフライン時のクライアントの認証、pp. 1945–1946 |
| MQTT トピックマッピング（`mqttTopicMapping`） | MQTT Bridge が転送するトピックと転送元・転送先の組。転送元と転送先には `LocalMqtt`、`Pubsub`、`IotCore` の異なる値を指定する。 | [架空例のトピックと権限](aws/greengrass-v2/integration/local-iot-devices.md#架空例のトピックと権限) | MQTT ブリッジコンポーネントの設定とデプロイ、pp. 1977–1978、1979–1981 |
| Greengrass コンポーネント | コアデバイスに配布し、そこで動かすソフトウェアの単位。AWS が提供するものと独自に開発するものがある。 | [Greengrass コンポーネント](aws/greengrass-v2/fundamentals/architecture.md#greengrass-コンポーネント) | 主要なコンセプト、p. 4 |
| レシピ／アーティファクト／依存関係 | レシピはコンポーネントの詳細や設定を表す JSON または YAML。アーティファクトはソース、バイナリ、スクリプトなどの成果物。依存関係は他のコンポーネントとの更新・再起動の関連を定義する。 | [Greengrass コンポーネント](aws/greengrass-v2/fundamentals/architecture.md#greengrass-コンポーネント) | 主要なコンセプト、p. 4 |
| セマンティックバージョン（SemVer、`ComponentVersion`） | コンポーネント版を `major.minor.patch` で示す。Greengrass の各数値の上限は `999999`。 | [バージョンと依存関係の指定](aws/greengrass-v2/components/versions-and-platforms.md#バージョンと依存関係の指定) | レシピの形式、pp. 1505–1506 |
| `ComponentDependencies`／`VersionRequirement` | 依存先を名前で指定する辞書と、依存先に許容する単一版または npm 形式のバージョン範囲。 | [バージョンと依存関係の指定](aws/greengrass-v2/components/versions-and-platforms.md#バージョンと依存関係の指定) | レシピの形式、p. 1507 |
| `DependencyType`（`HARD`／`SOFT`） | 依存先の状態変化に対して親を再起動するかを指定する。既定の `HARD` は再起動し、`SOFT` は再起動しない。 | [バージョンと依存関係の指定](aws/greengrass-v2/components/versions-and-platforms.md#バージョンと依存関係の指定) | レシピの形式、p. 1507 |
| 依存関係の解決／候補版 | デプロイ先で要求される版とレシピ上の依存範囲を突き合わせ、利用できる適合版を探す処理。版が見つからなければデプロイは失敗する。 | [コンポーネント依存の解決](aws/greengrass-v2/components/versions-and-platforms.md#コンポーネント依存の解決) | コンポーネント依存の解決、pp. 1539–1545 |
| `ResolveComponentCandidates` | クラウドデプロイ時に Nucleus が候補版を照会する API。 | [コンポーネントの依存関係を解決する](aws/greengrass-v2/components/versions-and-platforms.md#コンポーネントの依存関係を解決する) | コンポーネント依存の解決、p. 1539 |
| マニフェスト（`Manifests`） | プラットフォーム要件、ライフサイクル、アーティファクトをまとめる定義。コアデバイスには要件を満たす最初の定義が適用される。 | [マニフェスト](aws/greengrass-v2/components/recipe-lifecycle.md#マニフェスト) | レシピの形式、pp. 1508–1511、1522–1526 |
| プラットフォーム属性（`Platform`） | OS、アーキテクチャ、ランタイムなど、デバイスとマニフェストの照合に使うキーと値。 | [マニフェストとプラットフォーム照合](aws/greengrass-v2/components/versions-and-platforms.md#マニフェストとプラットフォーム照合) | レシピの形式、pp. 1509–1511 |
| コンポーネントタイプ（`ComponentType`） | Core ソフトウェアがコンポーネントを実行する方式。ジェネリック、プラグイン、Lambda、Nucleus がある。 | [コンポーネントタイプ](aws/greengrass-v2/components/recipe-lifecycle.md#コンポーネントタイプ) | コンポーネントタイプ、pp. 1452–1453、レシピの形式、pp. 1507–1508 |
| コンポーネントライフサイクル（`Lifecycle`） | インストール、起動、停止、エラー回復などの処理を定義する。処理の進行は `STARTING`、`RUNNING` などの状態に表れる。 | [コンポーネントライフサイクル](aws/greengrass-v2/components/recipe-lifecycle.md#コンポーネントライフサイクル) | コンポーネントライフサイクル、p. 1451、レシピの形式、pp. 1511–1522 |
| グローバルライフサイクル／選択キー（`Selections`） | 選ばれたマニフェストにライフサイクルがない場合に参照するレシピ直下の定義。選択キーで部分を指定し、省略時は `all` を使う。 | [ライフサイクルの選択](aws/greengrass-v2/components/recipe-lifecycle.md#ライフサイクルの選択) | レシピの形式、pp. 1522–1523、1526–1528 |
| `run`／`startup` | コンポーネント起動時の排他的な処理。依存元を起動できる時期は、前者では処理の開始時、後者では正常終了または準備完了の報告後。 | [処理の順序と結果](aws/greengrass-v2/components/recipe-lifecycle.md#処理の順序と結果) | レシピの形式、pp. 1513–1516 |
| `UpdateState` | コンポーネントが `RUNNING` や `ERRORED` を報告する IPC 操作。 | [処理の順序と結果](aws/greengrass-v2/components/recipe-lifecycle.md#処理の順序と結果) | レシピの形式、p. 1515 |
| レシピ変数 | ライフサイクルなどで設定値、アーティファクトの場所、作業パスなどを参照する中括弧付きの式。 | [レシピ変数](aws/greengrass-v2/components/recipe-lifecycle.md#レシピ変数) | レシピ変数、pp. 1528–1531 |
| デプロイメント | コアデバイスまたはグループに、コンポーネントとその設定を継続的に適用する仕組み。 | [デプロイメント](aws/greengrass-v2/fundamentals/architecture.md#デプロイメント) | 主要なコンセプト、pp. 4–5 |
| Greengrass nucleus／Greengrass nucleus lite | Greengrass Core ソフトウェアの実行環境。V2.14 以降の選択肢には、Java 版の nucleus と C 版の nucleus lite がある。 | [Core ソフトウェアの実装](aws/greengrass-v2/fundamentals/architecture.md#aws-iot-greengrass-コアソフトウェア) ｜ [ランタイムの選択](aws/greengrass-v2/fundamentals/runtime-selection.md#nucleus-aws-iot-greengrass-ランタイムの選択) | 主要なコンセプト、p. 5、ランタイムの選択、pp. 15–16 |
| MQTT／MQTT ブリッジ | MQTT はパブリッシュ／サブスクライブ方式の通信プロトコル。ブリッジは、ローカル MQTT、コンポーネントのローカル Pub/Sub、AWS IoT Core の間で、設定された経路を中継する。 | [責務と通信経路](aws/greengrass-v2/fundamentals/architecture.md#責務と通信経路) | 主要なコンセプト、pp. 3–4、機能、p. 6 |
| IPC（Interprocess Communication） | コンポーネントが同じコアデバイス上の Greengrass の機能とやり取りするためのプロセス間通信。 | [Greengrass V2 の機能](aws/greengrass-v2/fundamentals/architecture.md#の機能-aws-iot-greengrass) ｜ [Lite の IPC 可用性](aws/greengrass-v2/fundamentals/runtime-selection.md#greengrass-nucleus-lite-の現在の制限事項) | 機能、p. 6、ランタイムの選択、pp. 16–18 |
| IPC クライアント V1／V2 | Java・Python の V2 は同期版と非同期版の操作を提供し、購読コールバックを別スレッドで処理する。V1 は非同期版のみ。 | [IPC クライアントのバージョン](aws/greengrass-v2/integration/ipc-and-mqtt.md#ipc-クライアントのバージョン) | IPC クライアントのバージョン、pp. 1663–1664 |
| IPC 認可ポリシー（`accessControl`） | コンポーネントが呼び出せる操作とリソースを IPC サービス単位で指定する設定。 | [IPC オペレーションの許可](aws/greengrass-v2/integration/ipc-and-mqtt.md#コンポーネントに-ipc-オペレーションの実行を許可する) | IPC オペレーションの許可、pp. 1671–1678 冒頭 |
| ローカル Pub/Sub（`aws.greengrass.ipc.pubsub`） | 同じコアデバイスのコンポーネント同士が `PublishToTopic` と `SubscribeToTopic` で通信する IPC サービス。 | [ローカル Pub/Sub](aws/greengrass-v2/integration/ipc-and-mqtt.md#ローカル-pubsub) | ローカル Pub/Sub、pp. 1695–1701、1709–1713 |
| デバイスシャドウ | AWS IoT のモノの目的の状態や報告された状態を保持する JSON ドキュメント。ローカル文書とクラウド文書がある。 | [シャドウと操作経路](aws/greengrass-v2/integration/device-shadows.md#デバイスシャドウとやり取り) | デバイスシャドウとやり取り、p. 2006 |
| クラシックシャドウ／名前付きシャドウ | クラシックはモノに固有の名前なし文書。名前付きはモノごとに複数作成でき、名前を指定して同期対象を選べる。 | [シャドウと同期方式を選ぶ](aws/greengrass-v2/integration/device-shadows.md#シャドウと同期方式を選ぶ) | デバイスシャドウとやり取り、p. 2006、設定、pp. 2010–2012 |
| Shadow Manager（`aws.greengrass.ShadowManager`） | ローカルシャドウサービスを有効にしてコアで文書を保存し、設定されたシャドウをクラウドと同期するコンポーネント。既定はローカル操作のみ。 | [ローカル操作の前提](aws/greengrass-v2/integration/device-shadows.md#コンポーネントのシャドウとやり取りする) | デバイスシャドウとやり取り、pp. 2006–2007 |
| `synchronize`／同期方向（`direction`） | 同期対象を指定する Shadow Manager 設定と、その中の同期方向。既定の双方向に加え、v2.2.0 以降は片方向も指定できる。 | [同期設定例](aws/greengrass-v2/integration/device-shadows.md#シャドウマネージャーコンポーネントを設定する) | 設定と同期方向、pp. 2010–2012 |
| `desired`／`reported`／`delta` | 目的の状態、デバイスの報告値、報告に未反映の目的の状態の差分。双方向同期で競合すると、目的の状態はクラウド値、報告値はローカル値を優先する。 | [状態データと権限の例](aws/greengrass-v2/integration/device-shadows.md#架空例の設定と権限) | シャドウマージの競合動作、pp. 2012–2013、AWS IoT Core のシャドウ文書仕様 |
| 受信モード（`receiveMode`） | Nucleus v2.6.0 以降のローカル購読で、購読元自身の発行を受信するかを選ぶ。MQTT ワイルドカードの有無で既定が異なる。 | [SubscribeToTopic のリクエスト](aws/greengrass-v2/integration/ipc-and-mqtt.md#subscribetotopic-のリクエスト) | SubscribeToTopic、pp. 1709–1711 |
| MQTT プロキシ（`aws.greengrass.ipc.mqttproxy`） | コンポーネントの `PublishToIoTCore` と `SubscribeToIoTCore` を AWS IoT Core との MQTT 接続に仲介する IPC サービス。 | [AWS IoT Core MQTT](aws/greengrass-v2/integration/ipc-and-mqtt.md#aws-iot-core-mqtt) | AWS IoT Core MQTT、pp. 1760–1768、1778–1780 |
| MQTT QoS（Quality of Service） | メッセージの配信条件。AWS IoT Core MQTT の発行・購読 IPC では最大 1 回（0）または少なくとも 1 回（1）を指定する。 | [経路と権限の比較](aws/greengrass-v2/integration/ipc-and-mqtt.md#経路と権限の比較) | PublishToIoTCore、pp. 1766–1767、SubscribeToIoTCore、p. 1778 |
| MQTT スプーラ | 発行待ちの MQTT メッセージを保管する Nucleus のキュー。原典の既定のメモリ割当は 2.5 MB。 | [PublishToIoTCore](aws/greengrass-v2/integration/ipc-and-mqtt.md#publishtoiotcore) | PublishToIoTCore、p. 1766 |
| `SubscribeToIoTCoreConnectionStatus` | コアデバイスと AWS IoT Core の現在の MQTT 接続状態と、その後の変化を受け取るローカル IPC 操作。 | [MQTT 接続状態の購読](aws/greengrass-v2/integration/ipc-and-mqtt.md#subscribetoiotcoreconnectionstatus) | SubscribeToIoTCoreConnectionStatus、pp. 1795–1796 |
| OTA（Over-the-Air） | リモートで行うソフトウェア更新。Greengrass Core ソフトウェアやカスタムコンポーネントを更新できる。 | [Core ソフトウェアの機能](aws/greengrass-v2/fundamentals/architecture.md#aws-iot-greengrass-コアソフトウェアでできること) ｜ [Core OTA 更新](aws/greengrass-v2/operations/updates.md#aws-iot-greengrass-core-ソフトウェア-ota-を更新する) | 機能、p. 6、Core ソフトウェアの OTA 更新、pp. 476–480 |
| コンポーネント更新ポリシー（`componentUpdatePolicy`） | 更新前にコンポーネントへ通知して応答を待つかと、応答の期限を定めるデプロイポリシー。 | [更新通知・待機・延期](aws/greengrass-v2/operations/updates.md#更新通知待機延期) | デプロイの作成、pp. 1555–1556 |
| `SubscribeToComponentUpdates`／`DeferComponentUpdate` | 更新通知を購読し、更新前の通知に準備完了または延期で応答する IPC 操作。 | [更新通知・待機・延期](aws/greengrass-v2/operations/updates.md#更新通知待機延期) | コンポーネントライフサイクルの操作、pp. 1821–1824 |
| MQTT5 拡張機能 | MQTT 5 の拡張機能。原典の互換性表では、Nucleus Lite が対応する AWS IoT とコンポーネント間の MQTT メッセージ交換から除外される。 | [メッセージング](aws/greengrass-v2/fundamentals/runtime-selection.md#メッセージング) | 機能の互換性、p. 7 |
| HSM（Hardware Security Module） | 対応するデバイスの秘密鍵と証明書を安全に保管・利用するハードウェア。 | [ハードウェアセキュリティ統合](aws/greengrass-v2/security/certificate-management.md#ハードウェアセキュリティ統合) | 機能の互換性、p. 8、ハードウェアセキュリティ統合、pp. 2133–2134 |
| PKCS#11／PKCS#11 URI | PKCS#11 は暗号トークンを利用するためのインターフェイス。URI は鍵・証明書などのオブジェクトを指定する識別子。 | [要件](aws/greengrass-v2/security/certificate-management.md#要件) | ハードウェアセキュリティ統合、pp. 2133–2136、2143–2144 |
| CSR（証明書署名要求） | 対応する秘密鍵を使って作成し、CA に証明書の発行を依頼するためのデータ。 | [ハードウェアセキュリティのベストプラクティス](aws/greengrass-v2/security/certificate-management.md#ハードウェアセキュリティのベストプラクティス) | ハードウェアセキュリティ統合、pp. 2136–2137 |
| プロビジョニング | コアデバイスの稼働に必要なデバイス登録、認証情報、IoT・IAM リソースを準備すること。自動、手動、フリート、カスタムの 4 方式がある。 | [4 方式の比較](aws/greengrass-v2/core-device/provisioning-options.md#4-方式の比較) ｜ [インストールの互換性表](aws/greengrass-v2/fundamentals/runtime-selection.md#インストール) | Core ソフトウェアをインストール、pp. 282–284、機能の互換性、pp. 9–10 |
| 自動リソースプロビジョニング | AWS 認証情報を渡したインストーラーがコアに必要な AWS リソースを準備する方式。 | [自動プロビジョニング](aws/greengrass-v2/core-device/provisioning-options.md#自動プロビジョニング) ｜ [Linux 向け単台登録](aws/greengrass-v2/core-device/single-device.md) | 自動リソースプロビジョニング、pp. 285–301 |
| プロビジョニング用 AWS 認証情報 | 自動方式で AWS リソースを作成・関連付けるためにインストーラーへ渡す AWS 認証情報。短期のロールセッションにはアクセスキー ID、シークレットアクセスキー、セッショントークンが含まれる。 | [認証情報の選択](aws/greengrass-v2/core-device/single-device.md#デバイスに-aws-認証情報を提供する) | デバイスに AWS 認証情報を提供する、pp. 290–293 |
| コンポーネントの既定ユーザー／グループ | Nucleus がコンポーネントを実行するときに使用するユーザーとグループ。Linux の例では `--component-default-user ggc_user:ggc_group` を指定する。 | [インストーラー引数](aws/greengrass-v2/core-device/single-device.md#引数と-aws-リソースの対照表) | Linux デバイスをセットアップする、p. 287、Core ソフトウェアのインストール、pp. 296、298 |
| Greengrass コアデバイスの認識 | Core ソフトウェアの AWS クラウド接続後に、AWS IoT Greengrass がデバイスをコアとして認識すること。 | [単台の登録確認](aws/greengrass-v2/core-device/single-device.md#架空の-a9e-を-1-台登録する場合) | Core ソフトウェアのインストール、p. 301 |
| 手動リソースプロビジョニング | 利用者が AWS IoT・IAM リソースを先に準備してから、デバイスを設定する方式。 | [手動プロビジョニング](aws/greengrass-v2/core-device/provisioning-options.md#手動プロビジョニング) | 手動リソースプロビジョニング、pp. 301–302 |
| AWS IoT フリートプロビジョニング／プロビジョニングテンプレート | AWS IoT がデバイスの登録要求に応じてリソースを準備する方式。テンプレートで各デバイスのモノ、ポリシー、証明書を定義する。 | [フリートプロビジョニング](aws/greengrass-v2/core-device/provisioning-options.md#フリートプロビジョニング) ｜ [Linux の登録テンプレート](aws/greengrass-v2/core-device/fleet-provisioning.md#フリートプロビジョニングテンプレートを作成する) | フリートプロビジョニング、pp. 340–342、372–378 |
| プロビジョニングクレーム証明書 | 初回登録時の認証に使う証明書。対応する秘密鍵とともに利用し、通常運用で使う個体別の証明書と秘密鍵を取得する。 | [フリートプロビジョニング](aws/greengrass-v2/core-device/provisioning-options.md#フリートプロビジョニング) ｜ [クレーム証明書と秘密鍵](aws/greengrass-v2/core-device/fleet-provisioning.md#クレーム証明書と秘密鍵を作成する) | フリートプロビジョニング、pp. 340、378–383 |
| テンプレートパラメータ（`templateParameters`） | 端末から登録テンプレートに渡す名前と値のマップ。原典例ではモノ名 `ThingName` と既存グループ名 `ThingGroupName` を入力する。 | [プラグイン設定とリソースの対応](aws/greengrass-v2/core-device/fleet-provisioning.md#プラグイン設定とリソースの対応) | インストール・テンプレート・プラグイン設定、pp. 356–357、375–376、385 |
| `AWS::IoT::Certificate::Id` | フリート登録時に AWS IoT が扱う証明書 ID。テンプレートの証明書リソースが参照し、発行した個体証明書をモノに関連付ける。 | [登録テンプレート](aws/greengrass-v2/core-device/fleet-provisioning.md#フリートプロビジョニングテンプレートを作成する) | テンプレート、pp. 372、375–376 |
| 事前プロビジョニングフック | 登録テンプレートに任意で指定し、端末が渡すパラメータを検証して登録の可否を判断する Lambda 関数。 | [登録テンプレート](aws/greengrass-v2/core-device/fleet-provisioning.md#フリートプロビジョニングテンプレートを作成する) | テンプレート、pp. 374–375、378 |
| プロビジョニング用 IAM ロール | AWS IoT がテンプレートに基づいてモノなどを作成・更新するために引き受けるロール。 | [登録テンプレート](aws/greengrass-v2/core-device/fleet-provisioning.md#フリートプロビジョニングテンプレートを作成する) | テンプレート、pp. 372–374 |
| カスタムリソースプロビジョニング／`DeviceIdentityInterface` | 独自処理で登録する方式。Nucleus では、この Java インターフェイスを実装したプラグインがインストーラーにプロビジョニング設定を返す。 | [カスタムプロビジョニング](aws/greengrass-v2/core-device/provisioning-options.md#カスタムプロビジョニング) | カスタムリソースプロビジョニング、pp. 388–389 |
| JVM（Java Virtual Machine） | Java プログラムを動かす実行環境。Java や必要な JVM を利用できるかはランタイム選定の判断材料になる。 | [Greengrass nucleus lite](aws/greengrass-v2/fundamentals/runtime-selection.md#greengrass-nucleus-lite) | ランタイムの選択、p. 16 |
| Greengrass ルートフォルダ | Core の実行ファイルや設定・状態の基準ディレクトリ。Linux の原典例は `/greengrass/v2`。 | [設定・証明書・コンポーネントデータの保存先](aws/greengrass-v2/core-device/service-and-persistence.md#設定証明書コンポーネントデータの保存先) | Core ソフトウェアを実行する、pp. 413–414 |
| Greengrass ローダー | Linux の Greengrass ルート配下にある `alts/current/distro/bin/loader`。サービスの起動コマンドや端末セッションから Java 版 Nucleus を起動する。 | [Linux の起動方式を比較する](aws/greengrass-v2/core-device/service-and-persistence.md#linux-の起動方式を比較する) | Core ソフトウェアを実行する、pp. 412–414、nucleus のサービス設定、p. 455 |
| `greengrass.service` | AWS の Linux 向け systemd サービス名。実行中の状態と、機器の起動時に実行する設定を管理する。 | [Linux の設定と操作](aws/greengrass-v2/core-device/service-and-persistence.md#nucleus-をシステムサービスとして設定する-linux) | nucleus のサービス設定、pp. 455–456 |
| `{work:path}` | コンポーネントの作業ディレクトリを参照するレシピ変数。Nucleus v2.0.4 以降で利用できる。 | [コンポーネントのデータの保存先](aws/greengrass-v2/core-device/service-and-persistence.md#設定証明書コンポーネントデータの保存先) | [コンポーネントレシピのリファレンス](https://docs.aws.amazon.com/greengrass/v2/developerguide/component-recipe-reference.html#recipe-variable-work-path) |
| systemd | Linux のシステムとサービスを管理する仕組み。原典は Nucleus Lite の選定条件として systemd 対応の Linux を挙げる。 | [Greengrass nucleus lite](aws/greengrass-v2/fundamentals/runtime-selection.md#greengrass-nucleus-lite) | ランタイムの選択、p. 16 |
| AArch64（Armv8） | Arm の 64 ビットアーキテクチャ。Nucleus の Linux 向け対応アーキテクチャの一つ。 | [Nucleus の種類別の対照表](aws/greengrass-v2/fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) | Greengrass nucleus／サポートされているプラットフォーム、p. 646 |
| JRE（Java Runtime Environment） | Java アプリケーションの実行環境。Nucleus の Linux 向け要件では、バージョン 8 以降を PATH から利用できる必要がある。 | [Nucleus の種類別の対照表](aws/greengrass-v2/fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) | Greengrass nucleus／デバイスの要件、p. 643 |
| glibc（GNU C Library） | GNU の C 標準ライブラリ。Nucleus の Linux 向け要件ではバージョン 2.25 以降が必要。 | [Nucleus の種類別の対照表](aws/greengrass-v2/fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) | Greengrass nucleus／デバイスの要件、p. 643 |
| OpenRC | Linux のサービス管理の仕組み。A9E 製品マニュアルでは ABOS ホストでのサービス登録・起動の管理に使われる。 | [Nucleus の種類別の対照表](aws/greengrass-v2/fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) | A9E 製品マニュアル §3.7.4.6、pp. 200–201 |
| コンポーネントのシステムリソース制限 | 対応するコンポーネントのプロセスに対する CPU 時間と RAM の上限。個別値を優先し、個別値がなければコアデバイスの既定値を使う。 | [コンポーネントのシステムリソース制限](aws/greengrass-v2/fundamentals/a9e-requirements.md#コンポーネントのシステムリソース制限を設定する) | システムリソースの制限を設定する、pp. 464–466 |
| cgroup（control group） | Linux カーネルがプロセスをグループ化して CPU・メモリなどの資源を管理する仕組み。 | [Nucleus の種類別の対照表](aws/greengrass-v2/fundamentals/a9e-requirements.md#nucleus-の種類別の対照表) | Lambda 関数の要件、p. 280 |
| X.509 デバイス証明書 | 公開鍵を証明書に記載された ID に対応付ける証明書。コアデバイスは登録済みで有効な証明書と対応する秘密鍵で TLS 認証を行う。 | [X.509 証明書](aws/greengrass-v2/security/device-identity.md#x509-証明書) | デバイス認証と認可／X.509 証明書、pp. 2145–2147 |
| 認証機関（CA）／ルート CA | CA はデバイス証明書の発行を担う。コアは信頼するルート CA 証明書で AWS 側を検証する。ローカル MQTT にはコア側の CA も使われる。 | [X.509 証明書](aws/greengrass-v2/security/device-identity.md#x509-証明書) | X.509 証明書／認証機関 (CA) 証明書、pp. 2146–2147 |
| プライベート CA | 組織などが独自に運用する証明書発行元。Nucleus で利用する際は Greengrass データプレーンに `iotdata` を指定する。 | [プライベート CA の設定](aws/greengrass-v2/security/certificate-management.md#プライベート-ca-によって署名されたデバイス証明書を使用する) | プライベート CA によって署名されたデバイス証明書を使用する、pp. 474–475 |
| 証明書の状態（`ACTIVE`）／プリンシパル | `ACTIVE` は AWS IoT で有効な証明書の状態。モノのプリンシパル一覧で同じ証明書の ARN を照合できる。 | [A9E 1 台の確認例](aws/greengrass-v2/security/device-identity.md#a9e-1-台を登録する架空例) | コアデバイスの AWS IoT ポリシーを更新する、pp. 2153–2155 |
| 無効化（`INACTIVE`）／失効（`REVOKED`） | AWS IoT Core の証明書状態。無効化は再有効化できる一時停止、失効は再有効化できない恒久停止。 | [証明書の交換、無効化、失効](aws/greengrass-v2/security/certificate-management.md#証明書の交換無効化失効) | [AWS IoT Core のクライアント証明書管理](https://docs.aws.amazon.com/iot/latest/developerguide/manage-device-cert.html) |
| AWS IoT ポリシー | デバイスができるデータプレーン操作と対象を定義する JSON。Greengrass のデータプレーン用の許可はコアの証明書に付ける。 | [AWS IoT ポリシー](aws/greengrass-v2/security/device-identity.md#aws-iot-ポリシー) | AWS IoT ポリシー、pp. 2148–2149 |
| MQTT トピック ARN／トピックフィルター ARN | 発行・受信は `topic/`、購読は `topicfilter/` を使う。 | [例のアクション・リソース・条件キー](aws/greengrass-v2/security/device-identity.md#例のアクションリソース条件キー) | 最低限の AWS IoT ポリシー、pp. 2159–2160 |
| AWS IoT ロールエイリアス | AWS IoT 認証情報プロバイダーが引き受ける IAM ロールを参照する AWS IoT リソース。コアの証明書に付くポリシーで、対象エイリアスに対する `iot:AssumeRoleWithCertificate` を許可する。 | [三つのポリシーを確認する](aws/greengrass-v2/security/iam-token-exchange.md#三つのポリシーを確認する) ｜ [コアデバイスの最小 AWS IoT ポリシー](aws/greengrass-v2/security/device-identity.md#コアデバイスの最小-aws-iot-ポリシー) | 最低限の AWS IoT ポリシー、pp. 2159–2161、コアデバイスの認可、pp. 2176–2177 |
| IAM トークン交換ロール | AWS IoT 認証情報プロバイダーが引き受ける IAM ロール。信頼ポリシーで引き受けを許可し、権限ポリシーで AWS の操作と対象を指定する。 | [コアデバイスの認可](aws/greengrass-v2/security/iam-token-exchange.md#コアデバイスの認可) | コアデバイスの認可、pp. 2176–2179 |
| AWS IoT 認証情報プロバイダー | デバイスの X.509 証明書を使って認証し、指定されたロールエイリアスに対応する IAM ロールの一時認証情報を発行する AWS IoT Core の機能。 | [証明書から AWS API 呼び出しまで](aws/greengrass-v2/security/iam-token-exchange.md#証明書から-aws-api-呼び出しまで) | トークン交換サービス、p. 1327、コアデバイスの認可、pp. 2176–2177 |
| トークン交換サービス（TES） | コア上でローカルサーバーとして動く `aws.greengrass.TokenExchangeService`。AWS IoT 認証情報プロバイダーから得た認証情報をコンポーネントの SDK に渡す。 | [トークン交換サービス](aws/greengrass-v2/security/iam-token-exchange.md#トークン交換サービス) | トークン交換サービス、pp. 1327–1328 |
| 一時 AWS 認証情報 | IAM ロールの一時セッションを表す有効期限付きのアクセスキー ID、シークレットアクセスキー、セッショントークン。AWS API リクエストの署名に使用する。 | [証明書から AWS API 呼び出しまで](aws/greengrass-v2/security/iam-token-exchange.md#証明書から-aws-api-呼び出しまで) | コアデバイスの認可、pp. 2176–2177 |
| GDK CLI（Greengrass Development Kit CLI） | テンプレートなどからコンポーネントを初期化し、レシピと成果物のビルド・公開を行う開発ツール。 | [GDK CLI で作成](aws/greengrass-v2/components/develop-and-publish.md#コンポーネントを作成するgdk-cli) | 作成、pp. 1453–1462 |
| NEXT_PATCH | 公開時に AWS 上の最新公開版の次のパッチ版を選ぶ GDK CLI の設定。初回は 1.0.0。ローカルデプロイには固定版を指定する。 | [GDK CLI のバージョン設定](aws/greengrass-v2/components/develop-and-publish.md#コンポーネントを作成するgdk-cli) | 作成、pp. 1456–1457 |
| Greengrass CLI／ローカルデプロイ | コア上でレシピ、成果物、コンポーネントの名前と版を指定してインストールし、デプロイ ID で進捗を確認する経路。 | [ローカルテスト](aws/greengrass-v2/components/develop-and-publish.md#ローカルデプロイで-aws-iot-greengrass-コンポーネントをテストする) | ローカルテスト、pp. 1466–1468 |
| プライベートコンポーネント | レシピから作成して自分の AWS アカウントに公開するコンポーネント。 | [AWS への公開](aws/greengrass-v2/components/develop-and-publish.md#コアデバイスにデプロイするコンポーネントをパブリッシュ) | 作成 p. 1453、公開 p. 1474 |
| コンポーネントバージョン ARN／DEPLOYABLE | AWS 上の版を特定する ARN と、その版をデバイスへデプロイできる状態。 | [AWS 側の状態確認](aws/greengrass-v2/components/develop-and-publish.md#コンポーネントをパブリッシュシェルコマンド) | 公開、pp. 1474–1475 |
| アーティファクト（`Artifacts`） | マニフェストに記載するコンポーネントの配布ファイル。Core はデプロイ時に必要な成果物を取得する。 | [レシピのアーティファクト定義](aws/greengrass-v2/components/artifacts.md#レシピのアーティファクト定義) | レシピリファレンス、pp. 1523–1526 |
| S3 URI／オブジェクトキー | URI は `s3://バケット名/オブジェクトキー`。キーはバケット内で個々の成果物を識別する。 | [S3 配置から公開まで](aws/greengrass-v2/components/artifacts.md#コンポーネントをパブリッシュシェルコマンド) | デプロイするコンポーネントをパブリッシュ、pp. 1471–1474 |
| `s3:GetObject` | S3 オブジェクト取得の IAM 許可。デプロイではコアデバイスのトークン交換ロールに対象オブジェクトの許可を設定する。 | [コアデバイスの取得権限](aws/greengrass-v2/components/artifacts.md#コアデバイスの取得権限) | コンポーネントのアーティファクトの S3 バケットへのアクセスを許可する、pp. 2179–2181 |
| `Unarchive`／`artifacts:decompressedPath` | `Unarchive: ZIP` は取得した ZIP を展開する指定。変数は展開先のルートを返す。 | [アーティファクトのパスを参照するレシピ変数](aws/greengrass-v2/components/artifacts.md#アーティファクトのパスを参照するレシピ変数) | レシピリファレンス、pp. 1523–1524、1529–1530 |
| `Permission` | コアに配置した成果物に適用するローカルの読み取り・実行権限。 `Read` は既定で `OWNER`、`Execute` は既定で `NONE`。 | [レシピのアーティファクト定義](aws/greengrass-v2/components/artifacts.md#レシピのアーティファクト定義) | レシピリファレンス、pp. 1524–1525 |
| `runWith`／`runWithDefault` | デプロイのコンポーネント単位の実行ユーザー指定と、Nucleus のコアデバイス単位の既定指定。個別指定が優先される。 | [実行ユーザー](aws/greengrass-v2/components/runtime-permissions.md#コンポーネントを実行するユーザーを設定する) | コンポーネントを実行するユーザーを設定する、pp. 460–464 冒頭 |
| `posixUser`／`windowsUser` | Linux と Windows の実行ユーザー設定。Linux では `user:group` を指定でき、グループを省略するとプライマリグループを使う。 | [既定ユーザー](aws/greengrass-v2/components/runtime-permissions.md#デフォルトのコンポーネントユーザーを設定する) | コンポーネントを実行するユーザーを設定する、pp. 461–464 冒頭 |
| Docker アプリケーションマネージャー | `aws.greengrass.DockerApplicationManager`。レジストリからイメージを取得し、プライベート ECR の取得に必要な認証情報を管理する。 | [Docker の要件](aws/greengrass-v2/components/runtime-permissions.md#要件) | Docker コンテナの実行、pp. 1479–1483、1487–1489 |
| Docker Engine／Docker Compose | Engine はデーモンと CLI でイメージとコンテナを管理する。Compose はサービス定義から複数のコンテナを作成・起動する。 | [パブリックイメージと Compose](aws/greengrass-v2/components/runtime-permissions.md#amazon-ecr-または-docker-hub-のパブリックイメージから-docker-コンテナを実行する) | Docker コンテナの実行、pp. 1480–1487 |
| `docker:` アーティファクト URI | レジストリ上のイメージをレシピに指定する形式。タグまたはダイジェストを指定できる。 | [Docker の要件](aws/greengrass-v2/components/runtime-permissions.md#要件) | Docker コンテナの実行、p. 1482 |
| `SVCUID` | Nucleus がコンポーネントに提供する IPC 接続の認証用環境変数。コンテナから IPC を使う場合はソケットとともに渡す。 | [Docker で IPC を使う](aws/greengrass-v2/components/runtime-permissions.md#docker-コンテナコンポーネントでプロセス間通信の使用) | Docker コンテナの実行、pp. 1493–1496 |
| `AWS_CONTAINER_CREDENTIALS_FULL_URI`／`AWS_CONTAINER_AUTHORIZATION_TOKEN` | Nucleus が提供する TES の接続先と認可トークンの環境変数。AWS SDK が一時認証情報を取得する際に使う。 | [コンテナ内の AWS 認証情報](aws/greengrass-v2/components/runtime-permissions.md#docker-コンテナコンポーネントで-aws-認証情報を使用する-linux) | Docker コンテナの実行、pp. 1496–1499 |
| ストリームマネージャー | `aws.greengrass.StreamManager`。コア上のデータストリームを処理し、設定された宛先へ転送できる。 | [データストリームの管理](aws/greengrass-v2/integration/stream-manager.md#greengrass-コアデバイスでのデータストリームの管理)、[Docker のストリームマネージャー](aws/greengrass-v2/components/runtime-permissions.md#docker-コンテナコンポーネント-linux-でストリームマネージャーの使用) | データストリームの管理、pp. 2014–2016。Docker コンテナの実行、pp. 1499–1502 |
| ストリーム永続性（Persistence） | `File` でコアの再起動をまたいで保持するか、`Memory` でメモリに保持するかを選ぶ。 | [メッセージストリームの作成](aws/greengrass-v2/integration/stream-manager.md#メッセージストリームの作成) | ストリームの作成、pp. 2039–2042 |
| 満杯時の戦略（StrategyOnFull） | 最大ストリームサイズ到達時の動作。最古のセグメントを上書きするか、新規追加を拒否する。 | [保持設定と転送先の選び方](aws/greengrass-v2/integration/stream-manager.md#保持設定と転送先の選び方) | ストリームの作成・更新、pp. 2039–2042、2055–2059 |
| ストリームの有効期限（TTL） | データを処理可能な期間。期限直後の削除時刻を指定する設定ではない。 | [メッセージストリームの作成](aws/greengrass-v2/integration/stream-manager.md#メッセージストリームの作成) | ストリームの作成、pp. 2039–2042 |
| エクスポート定義（ExportDefinition） | ストリームの送信先と送信方法を指定する設定。送信先は 0 件以上。 | [送信先のエクスポート設定](aws/greengrass-v2/integration/stream-manager.md#サポートされている-aws-クラウド送信先のエクスポート設定) | エクスポート設定、pp. 2061–2062 |
| S3 ステータスストリーム | S3 エクスポートタスクの状態を記録するローカルストリーム。複数のエクスポート元で共有できる。 | [エクスポートタスクの監視](aws/greengrass-v2/integration/stream-manager.md#エクスポートタスクの監視) | エクスポートタスクの監視、pp. 2071–2072 |
| ダイジェスト（`Digest`／`Algorithm`） | AWS が公開時に登録するハッシュと計算方法。Core が取得したファイルと照合して整合性を検証する。 | [レシピのアーティファクト定義](aws/greengrass-v2/components/artifacts.md#レシピのアーティファクト定義) | レシピリファレンス、pp. 1525–1526 |
| ALPN（Application-Layer Protocol Negotiation） | TLS 接続時にアプリケーションプロトコルを選ぶ拡張。Greengrass データプレーンの証明書認証付き HTTPS 443 で使用する。 | [接続方式の比較](aws/greengrass-v2/security/connectivity.md#接続方式の比較) | ポート 443 での接続またはネットワークプロキシを通じた接続、p. 467 |
| ネットワークプロキシ（`networkProxy`） | コアデバイスの外向き通信を仲介する HTTP または HTTPS の接続先。HTTPS プロキシにはプロキシ CA の信頼設定と Nucleus v2.5.0 以降が必要。 | [ネットワークプロキシを設定する](aws/greengrass-v2/security/connectivity.md#ネットワークプロキシを設定する) | ネットワークプロキシを設定する、pp. 470–474 冒頭 |
| `noProxyAddresses` ／ `NO_PROXY` | `noProxyAddresses` はプロキシの対象外にする IP アドレスまたはホスト名を列挙する設定。`NO_PROXY` はコンポーネントに渡す環境変数の一つ。 | [ネットワークプロキシを設定する](aws/greengrass-v2/security/connectivity.md#ネットワークプロキシを設定する) | ポート 443 での接続またはネットワークプロキシを通じた接続、pp. 468、473 |
| AWS IoT データエンドポイント（`iot:Data-ATS`） | MQTT やシャドウ同期などに使用するアカウントとリージョン固有の AWS IoT 宛先。 | [基本操作のためのエンドポイント](aws/greengrass-v2/security/connectivity.md#基本操作のためのエンドポイント) | 基本操作のためのエンドポイント、pp. 2204–2205 |
| Greengrass データプレーンエンドポイント | デプロイのインストールやクライアントデバイス関連の処理を担う HTTPS の宛先。 | [基本操作のためのエンドポイント](aws/greengrass-v2/security/connectivity.md#基本操作のためのエンドポイント) | 基本操作のためのエンドポイント、pp. 2204–2205 |
| `ComponentConfiguration`／`DefaultConfiguration` | レシピでコンポーネントの設定と既定値の構造を定義するオブジェクト。 | [レシピの既定設定](aws/greengrass-v2/components/configuration.md#レシピの既定設定) | レシピリファレンス、p. 1506 |
| `configurationUpdate` | コアの既存設定またはレシピの既定設定に適用するパッチ。リセットを先に、マージを後に適用する。 | [コンポーネント設定の更新](aws/greengrass-v2/components/configuration.md#コンポーネント設定の更新) | デプロイの作成、pp. 1552、1560 |
| 設定のリセット（`reset`） | JSON Pointer で指定した値を既定値に戻す処理。既定値がなければ削除する。空文字列 1 件で設定全体をリセットする。 | [更新のリセット](aws/greengrass-v2/components/configuration.md#更新のリセット) | デプロイの作成、pp. 1560–1561 |
| 設定のマージ（`merge`） | 設定に指定したキーと値を加える処理。配列は全体を置き換える。AWS CLI や AWS SDK には JSON を文字列として渡す。 | [マージの更新](aws/greengrass-v2/components/configuration.md#マージの更新) | デプロイの作成、p. 1561 |
| JSON Pointer | JSON 文書のルートから値を指す文字列。設定のリセットでは `/network/useHttps` のように階層を `/` で区切る。 | [更新のリセット](aws/greengrass-v2/components/configuration.md#更新のリセット) | デプロイの作成、pp. 1560–1561 |
| `interpolateComponentConfiguration` | Nucleus v2.6.0 以降でマージ更新内の対応するレシピ変数を展開する設定。 | [マージ更新で recipe 変数を使用する](aws/greengrass-v2/components/configuration.md#マージ更新で-recipe-変数を使用する) | デプロイの作成、pp. 1561–1562 |
| Greengrass ファイルログ | Core が端末に書くログ。Nucleus と同一 JVM のプラグインは `greengrass.log`、ジェネリック／Lambda コンポーネントの標準出力・標準エラーは `ComponentName.log` に出る。 | [ファイルシステムログ](aws/greengrass-v2/operations/logging-and-monitoring.md#ファイルシステムログにアクセスする) | Greengrass ログをモニタリング、pp. 1583–1585 |
| Greengrass システムサービスログ | OS のサービスとして Core を実行するときの起動やサービスエラーのログ。原典の取得先は systemd の journal、Windows の wrapper／err ファイルとイベントビューアー。 | [システムサービスログ](aws/greengrass-v2/operations/logging-and-monitoring.md#システムサービスログにアクセスする) | Greengrass ログをモニタリング、pp. 1588–1589 |
| Log Manager（`aws.greengrass.LogManager`） | コアデバイス上で対象のログファイルを処理し、構成に応じて CloudWatch Logs に送る Greengrass プラグイン。 | [CloudWatch Logs への送信設定](aws/greengrass-v2/operations/logging-and-monitoring.md#cloudwatch-logs-へのログ記録を有効化する) | Greengrass ログをモニタリング、pp. 1589–1591 |
| Amazon CloudWatch Logs のロググループ／ログストリーム | Greengrass のグループは種類・リージョン・名前で分かれ、ストリームは日付とモノ名で識別する。 | [ロググループとログストリーム](aws/greengrass-v2/operations/logging-and-monitoring.md#ロググループとログストリーム) | Greengrass ログをモニタリング、pp. 1585–1586 |
| Greengrass のログローテーション | ファイルの切替。Core は既定で 1 時間ごと、または 1,024 KB のサイズ上限で切り替え、合計容量の上限を超えると古いファイルを削除する。 | [ファイルシステムログ](aws/greengrass-v2/operations/logging-and-monitoring.md#ファイルシステムログにアクセスする) | Greengrass ログをモニタリング、pp. 1583–1584 |
| `rootCaPath` | Core が信頼するルート CA ファイルへのパス。設定なしでインストールすると `Failed to get trust manager` が出る場合がある。 | [TLSAuthException とルート CA](aws/greengrass-v2/operations/troubleshooting.md#tlsauthexception-とルート-ca) | トラブルシューティング、p. 2507 |
| `PackageDownloadException` | デプロイ時の成果物取得失敗。S3 403 の詳細からオブジェクトの存在・取得権限とバケット位置の権限を切り分ける。 | [S3 から成果物をダウンロードできない](aws/greengrass-v2/operations/troubleshooting.md#s3-から成果物をダウンロードできない) | トラブルシューティング、pp. 2518–2519 |
| `s3:GetBucketLocation` | S3 バケットのリージョンを取得する権限。成果物取得時にバケット位置を判定できない場合は、トークン交換ロールに対象バケットへの許可があるか確認する。 | [S3 の 403](aws/greengrass-v2/operations/troubleshooting.md#s3-から成果物をダウンロードできない) | トラブルシューティング、p. 2519 |
| `ArtifactChecksumMismatchException` | 取得ファイルのチェックサムがコンポーネントの公開時に計算した値と一致しない。 | [取得した成果物のチェックサム](aws/greengrass-v2/operations/troubleshooting.md#取得した成果物のチェックサムが一致しない) | トラブルシューティング、p. 2520 |
| `greengrass:GetDeploymentConfiguration` | 大きなデプロイ設定を取得するためのコアの AWS IoT ポリシーのアクション。許可不足でジョブが進行中のまま再試行される場合がある。 | [大きなデプロイドキュメント](aws/greengrass-v2/operations/troubleshooting.md#大きなデプロイドキュメントの取得が続く) | トラブルシューティング、pp. 2524、2528 |
| `GroupToRootComponents` | コアが保持する、各モノグループとグループからデプロイされたコンポーネントの対応。 | [記録消失の確認](aws/greengrass-v2/operations/troubleshooting.md#デプロイによってコアデバイスからコンポーネントが予期せず削除されます) | トラブルシューティング、pp. 2525–2528 |
