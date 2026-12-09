# 共通用語辞書

Armadillo A9E と AWS の運用に関する用語・略称をまとめます。各項目には短い定義、関連するMarkdownページ、原典の版と節番号または公式資料へのリンクを記載します。

## Armadillo A9E

出典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。

| 用語・略称 | 定義 | 詳細 | 原典 |
| --- | --- | --- | --- |
| ABOS（Armadillo Base OS） | コンテナ管理、ネットワーク管理、ソフトウェア更新を備えるアットマークテクノの Linux ディストリビューション。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) | §2.1.3、pp.42–44 |
| ABOS Web | A9E のネットワーク設定や SWU イメージのインストールをブラウザから行う Web UI。 | [ABOS Web から導入する](a9e/os/abos.md#abos-web-から導入する) | §3.1.5.2–§3.1.5.4、pp.79–86、§3.3.2、p.108 |
| ABOSDE（Armadillo Base OS Development Environment） | コンテナや起動設定を作成し、アプリケーションを開発するための VS Code 拡張機能。 | [作業用 PC での開発](a9e/os/abos.md#作業用-pc-での開発) | §3.3.2、p.108 |
| ATDE（Atmark Techno Development Environment） | アットマークテクノが提供する開発用の仮想マシンイメージ。 | [作業用 PC での開発](a9e/os/abos.md#作業用-pc-での開発) | §3.3.2、p.108 |
| 初期化インストールディスク | A9E 用イメージを書き込んだ microSD カード。A9E を起動して eMMC のソフトウェアを初期化し、ABOS を更新する。 | [初期化と ABOS の更新](a9e/os/abos.md#初期化と-abos-の更新) | §3.1.4、pp.70–76 |
| eMMC | A9E が通常起動に使う内蔵ストレージ。ブートローダー、ABOS、アプリケーション領域などを収める。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) | §2.1.3、p.42、§3.1.4.2、pp.73–76 |
| SWU イメージ | A9E へのソフトウェアや設定のインストール・更新に使う `.swu` ファイル。 | [初期設定のインストール](a9e/os/abos.md#初期設定のインストール) | §3.1.5、pp.76–86 |
| `initial_setup.swu` | 初期化後の A9E にユーザー固有の証明書やログインパスワードなどを導入する SWU イメージ。 | [初期設定のインストール](a9e/os/abos.md#初期設定のインストール) | §3.1.5、pp.76–86 |
| Podman | ABOS が利用するコンテナエンジン。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) | §2.1.3、p.42、§2.1.4.1、p.44 |
| ホスト OS | A9E 上でコンテナの実行基盤を提供し、ネットワークや機器側の更新を管理する OS。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §3.3.1、p.107 |
| コンテナ | アプリケーションとライブラリをホスト OS や他のコンテナから分離して実行・管理する単位。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §2.1.3、pp.42–43、§3.3.1、p.107 |
| overlayfs | 複数のファイルシステム層を重ねて見せる Linux の仕組み。ABOS ではルートファイルシステムの構成に使う。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §3.3.1、p.107 |
| セキュアエレメント | 対応する認証鍵や証明書を安全に保存・利用するためのハードウェア。 | [ホスト OS とコンテナの役割](a9e/os/abos.md#ホスト-os-とコンテナの役割) | §2.1.3、pp.42–44、§3.3.1、p.107 |
| ロールバック | アップデートに失敗した機器を、二面化して保持した更新前の状態に戻すこと。 | [ABOS の構成](a9e/os/abos.md#abos-の構成) | §2.1.3、p.43 |
| NetworkManager / `nmcli` | ネットワーク設定を接続プロファイルとして管理するサービスと、その CLI。 | [接続詳細設定と nmcli](a9e/os/network.md#接続詳細設定と-nmcli) | §6.16.2–§6.16.3、pp.523–527 |
| WWAN（Wireless Wide Area Network） | LTE などのモバイル回線による広域無線ネットワーク。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §3.8.7、pp.209–213 |
| APN（Access Point Name） | LTE データ通信で接続先のネットワークを指定する事業者提供の設定値。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §6.16.5.1・§6.16.5.3、pp.528–530 |
| MCC/MNC（Mobile Country Code / Mobile Network Code） | モバイル網の国と事業者を識別するコード。 | [WWAN（LTE）](a9e/os/network.md#wwanlte) | §3.8.7、p.211、§6.16.5.5、p.531 |
| WLAN（Wireless Local Area Network） | Wi-Fi などの無線 LAN。A9E は対応モデルで子機または AP として動作する。 | [WLAN](a9e/os/network.md#wlan) | §3.8.8、pp.213–217 |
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
