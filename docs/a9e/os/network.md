# ネットワーク設定

A9E をネットワークにつなぐ、配下の機器に IP アドレスを配る、通信を中継・制限する、VPN に接続するための設定をまとめます。[Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) に基づきます。時刻は [時刻同期](time-sync.md)、初期セットアップは [ABOS の基本と初期設定](abos.md) を参照してください。

## 用途から設定箇所を選ぶ

| 用途 | ABOS Web の設定箇所 | CLI と原典の参照先 |
| --- | --- | --- |
| 有線 LAN の自動取得・固定 IP・DNS | [接続詳細設定](#接続詳細設定と-nmcli)（§3.8.9、pp.217–219） | `nmcli`（§6.16.1–§6.16.4、pp.523–527） |
| モバイル回線への接続 | [WWAN 設定](#wwanlte)（§3.8.7、pp.209–213） | `nmcli`、`mmcli`、`connection-recover`（§6.16.5、pp.527–537） |
| Wi-Fi に接続する・Wi-Fi を提供する | [WLAN 設定](#wlan)（§3.8.8、pp.213–217） | 子機は `nmcli`、AP は `nmcli`、`hostapd`、`dnsmasq`（§6.16.6–§6.16.7、pp.537–541） |
| 配下の機器へ IP アドレスを配る | [DHCP サーバー設定](#dhcp-サーバー)（§3.8.10、pp.219–221） | WLAN AP の `dnsmasq` 設定例（§6.16.7.3、p.541） |
| 上流回線に中継する・着信を内側の機器へ転送する | [NAT 設定](#nat-とポートフォワーディング)（§3.8.11、pp.221–223） | ABOS Web の REST API を `curl` から操作（§6.12.6.11、pp.505–506） |
| 受信・転送するパケットを制限する | [IP フィルタリング設定](#ip-フィルタリング)（§3.8.12、pp.223–228） | `iptables`（§6.16.8、pp.541–543） |
| VPN に接続する | [VPN 設定](#vpn)（§3.8.13、pp.228–230） | ABOS Web の REST API を `curl` から操作（§6.12.6.12、pp.506–508） |
| 時刻を合わせる | [時刻設定](time-sync.md#abos-web-で設定する)（§6.12.5、pp.488–490） | [`chronyd` と `chronyc`](time-sync.md#cli-で設定する)（§3.12、pp.241–242） |

## ABOS Web にアクセスする

- A9E と作業用 PC を有線 LAN で接続し、ブラウザで `https://armadillo.local:58080` を開きます。初期状態のアクセス範囲は同一サブネットです。複数台が同じ LAN で稼働すると `armadillo-2.local` などになるため、固定 IP で識別するか、ABOSDE のデバイス一覧から選択します。ATDE のネットワーク設定が NAT の場合、ABOSDE の一覧に表示されません。
- 初期設定 SWU でパスワードを設定していなければ、初回接続時に登録します。以降の変更・リセットは「設定管理」、終了はサイドメニューの「ログアウト」です。
- サイドメニューまたはトップページの「詳細」が付いたカードから設定へ進みます。「状態一覧」で現在の設定を確認できます。WWAN・WLAN の接続状態は該当モジュール搭載時に表示されます。
- 設定画面への接続元を変える場合は `/etc/atmark/abos_web/init.conf` の `--allowed-subnets` を設定し、ファイルを永続化して `rc-service abos-web restart` で反映します。運用時のアクセス制限とサービスの停止・起動は §6.12.10–§6.12.12 を参照してください。

パスワードは 8 文字以上です。設定用 UI と REST API は同じサービスで提供されます。OpenRC での操作は次のとおりです。

| 用途 | 現在の状態への操作 | 次回起動への反映 |
| --- | --- | --- |
| 起動状態を確認する | `rc-service abos-web status` | `rc-update show default` で自動起動への登録を確認 |
| サービスを停止する | `rc-service abos-web stop` | `rc-update del abos-web` の後、`persist_file -d /etc/runlevels/default/abos-web` |
| サービスを起動する | `rc-service abos-web start` | `rc-update add abos-web` で登録し、`persist_file /etc/runlevels/default/abos-web` |

原典では、コンテナだけにアクセスを許可する場合の指定例として `--listen-addr 10.88.0.1:58080 --free-bind` も示しています。この例では `init.conf` を永続化して A9E を再起動します。`--free-bind` の利用には ABOS 3.21.3-at.14 以降が必要です。

原典は [§3.8.1–§3.8.6、pp.201–208](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=201)、[§3.8.14、p.230](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=230)、[§6.12.1–§6.12.2、p.484](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=484)、[§6.12.10–§6.12.12、pp.513–515](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=513) です。

## 接続詳細設定と nmcli

ABOS Web の「接続詳細設定」で「詳細を表示」を選ぶと、プロファイルの接続・切断・編集・削除ができます。IPv4 と IPv6 はそれぞれ自動割り当てか固定 IP を選びます。有線 LAN は全モデルで利用でき、`eth0` は出荷時に DHCP でアドレスを取得します。A9E を DHCP サーバーとして使うインターフェースや、LAN と WWAN の間で IPv4 ルーターとして使う場合の LAN 側には、固定 IP を設定します。

CLI では NetworkManager の接続プロファイルを `nmcli connection show`、デバイスと接続状態を `nmcli device status` で確認します。1 台のデバイスに複数のプロファイルを保存でき、同時に有効にできるのは 1 つです。

| 用途 | CLI で指定・確認する項目 |
| --- | --- |
| 固定 IPv4 | `nmcli connection modify` で `ipv4.method manual` とアドレス・プレフィックスを指定し、構成に応じてゲートウェイを指定 |
| DHCP クライアント | `ipv4.method auto` を設定。固定 IP 設定から切り替えるときは不要な手動設定をクリア |
| DNS を手動指定 | `ipv4.dns` にサーバーを指定。DHCP から取得する DNS を使わない場合は `ipv4.ignore-auto-dns yes` |
| 変更を反映 | ファイルを直接編集した場合は `nmcli connection reload`。有効なプロファイルの変更後は `nmcli connection down <接続名>` と `nmcli connection up <接続名>` で再有効化 |
| 再起動後にも残す | `/etc/NetworkManager/system-connections/` 内の対象ファイルを `persist_file` で永続化。別の A9E からコピーしたファイルはパーミッションを `600` にしてから読み込み |

次は有線 LAN を固定 IPv4 にする例です。接続名は `nmcli connection show` で確認し、アドレス・ゲートウェイ・DNS は接続先の値に置き換えます。操作している接続を再有効化すると一時的に切断されるため、その接続を管理に使っている場合はシリアルコンソールで実行します。

```sh
connection='Wired connection 1'
nmcli connection modify "$connection" \
  ipv4.method manual ipv4.addresses 192.0.2.10/24 ipv4.gateway 192.0.2.1
nmcli connection modify "$connection" ipv4.dns 192.0.2.1
nmcli connection down "$connection"
nmcli connection up "$connection"
nmcli device show eth0
```

DHCP へ戻す場合は対象コネクションで `ipv4.method auto` を指定します。手動のアドレス・ゲートウェイ・DNS も不要なら、対象プロパティに空文字列を指定して削除してから再有効化します。指定した DNS も DHCP で取得した値に戻す場合は、`ipv4.ignore-auto-dns no` に戻します。コネクション自体を削除する場合は `nmcli connection delete` を使い、以前に永続化したファイルの削除も `persist_file -d` で反映します。

LAN ポートが2つあるモデルでは、2つ目の既定プロファイルは `Wired connection 2` です。`eth1` を配下機器用に使う場合は、対象インターフェースを確認してから [DHCP サーバー](#dhcp-サーバー)を設定します。

通信確認時は、有線 LAN や WLAN など検証対象以外の接続が優先される場合があります。経路を切り分ける際は、管理接続への影響を確認したうえでほかの接続を無効にします。

原典は [§3.8.9、pp.217–219](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=217)、[§6.16.1–§6.16.4、pp.523–527](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=523)、[§6.16.6.2、p.538](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=538) です。

## WWAN（LTE）

- LTE モジュール搭載モデルで利用できます。回線契約、nanoSIM、事業者指定の APN 情報を用意し、A9E の電源を切ってから nanoSIM を挿入します。
- 「WWAN 設定」で APN、事業者指定のユーザー名・パスワードや認証方式を入力します。MCC/MNC は通常空欄にし、マルチキャリア SIM などで必要な場合に事業者指定値を使います。「接続して保存」は接続も試行し、「保存」は設定のみ登録するため、SIM 未挿入や設定値の誤りは接続試行時に確認します。ABOS Web 1.3.3 以降では、SIM 契約が IPv6 有効時に接続できない場合に「IPv6 設定」を「使用しない」にできます。接続後は「現在の WWAN 接続情報」で割り当てを確認します。
- CLI では `nmcli connection add` の `type gsm` と `ifname ttyCommModem` を指定してプロファイルを作成し、APN と、契約に応じてユーザー名・パスワード、MCC/MNC、PAP または IPv6 の設定を変更します。接続は `nmcli connection up <接続名>`、モデムや SIM の確認は `mmcli`、LTE の疎通確認は `ppp0` を使います。
- Cat.1 bis モデルで初期状態から有効な LTE 再接続サービスは、切断時に接続を再試行します。Web の「WWAN 再接続設定」または `/etc/atmark/connection-recover.conf` で監視周期（初期値 120 秒）、疎通確認先（初期値 `8.8.8.8`）、モジュールや本体の再起動条件を設定します。閉域網では到達可能な宛先を指定してください。Web で切断した状態を続ける場合は登録した WWAN 設定を削除します。CLI で一時的に切断を続ける場合は、先に `rc-service connection-recover stop` でサービスを停止します。

### SIM 契約に応じた LTE 設定

```sh
nmcli connection add type gsm ifname ttyCommModem apn '<APN>' \
  user '<ユーザー名>' password '<パスワード>'
nmcli connection up '<作成した接続名>'
ping -c 3 -I ppp0 '<到達確認先>'
```

| SIM・回線の条件 | CLI の指定 |
| --- | --- |
| ユーザー名・パスワードが不要 | `user` と `password` を省略 |
| 接続先の事業者コードの指定が必要 | `gsm.network-id` に指定された MCC/MNC を入力 |
| PAP が必要 | `ppp.refuse-pap false` とし、`ppp.refuse-eap`、`ppp.refuse-chap`、`ppp.refuse-mschap`、`ppp.refuse-mschapv2` をすべて `true` にする。既存の LTE コネクションがある場合は、原典の手順に従って作り直す |
| 契約条件により IPv6 が有効だと接続できない | `ipv6.method disabled` を指定 |

CLI で作ったプロファイルは、`/etc/NetworkManager/system-connections/` に実際に生成されたファイル名を確認して `persist_file` で永続化します。同じインターフェースの設定が複数ある場合、ファイル名に数値が付くことがあります。モデムが見つからない場合は `mmcli -L` でモデム一覧を確認し、`mmcli -m <モデム番号>`、`mmcli -i <SIM番号>` の順にモデムと SIM を確認します。

### LTE 再接続サービス

設定ファイルは `/etc/atmark/connection-recover.conf.example` をもとに作成し、`persist_file /etc/atmark/connection-recover.conf` で永続化します。稼働状態は `rc-service connection-recover status` で確認します。

| 設定項目 | 初期値・適用条件 |
| --- | --- |
| `CHECK_INTERVAL_SEC` | 監視周期。初期値は 120 秒 |
| `PING_DEST_IP` | 疎通確認先。初期値は `8.8.8.8`。閉域網では到達可能な宛先を明示 |
| `PING_MODE` | 初期値は `icmp`。ABOS 3.24-at.3 以降は `tcp` も利用でき、確認先を `IP:ポート` で指定 |
| `WWAN_FORCE_RESTART_COUNT` | 初期値は 10。再接続後も疎通失敗が続く場合、1〜9回目は電波をオン・オフし、10回目ごとに LTE モジュールの電源をオン・オフ |
| `FORCE_REBOOT` | 初期値は `FALSE`。`TRUE` にすると疎通確認が4回連続で失敗したときに本体を再起動 |
| `REBOOT_IF_SIM_NOT_FOUND` | 初期値は `FALSE`。`TRUE` にすると SIM の未検出が2回連続したときに本体を再起動 |
| `ACTIVITY_MONITOR_SEC` / `ACTIVITY_MONITOR_THRESHOLD` | ABOS 3.23.3-at.3 以降。初期値は 10 秒と 10240 バイトで、観測中にしきい値以上の受信があれば PING を省略。監視秒数を `0` にするとこの判定を無効化 |

監視時にコネクションが無効なら有効化し、有効で疎通確認に失敗した場合は無効化・有効化して再接続します。LTE モジュールの未検出が2回連続する場合と、接続処理中の状態が3回連続する場合はモジュールを再起動します。本体を再起動する条件は上表の設定で制御します。

原典の詳細は [§6.16.5.11 表 6.35、pp.532–535](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=532) です。

原典は [§3.8.7、pp.209–213](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=209)、[§6.16.5、pp.527–537](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=527) です。

## WLAN

無線 LAN モジュール搭載モデルで利用できます。ABOS Web の「WLAN 設定」→「動作モード選択」でクライアントまたはアクセスポイント（AP）を選びます。モードを切り替える前に旧モードの設定を削除します。AP とクライアントの同時利用はできません。

- **クライアント**は SSID（非表示 SSID の場合は専用チェック欄）、セキュリティ方式、パスワード、IP アドレスの取得方法（DHCP または固定）を設定します。「接続して保存」で接続を試行し、「保存」で接続せずに登録します。CLI の WPA2-PSK（AES）の例は `nmcli device wifi connect <SSID> password <パスフレーズ>` です。
- **AP** はブリッジの IP アドレスとサブネットマスク、周波数（2.4 GHz または 5 GHz）、チャンネル、SSID、パスワードを設定します。ABOS Web の AP は WPA2 を使用します。5 GHz の AP は W52 の 36・40・44・48 チャンネルを使います。W53・W56 は工事設計認証未取得です。CLI の `hostapd.conf` で自動チャンネル選択（`channel=0` または `channel=acs_survey`）を使う場合は、5 GHz では `acs_exclude_dfs=1` を併記します。2.4 GHz のみで運用する場合も、将来の切り替えに備えて原典は併記を推奨しています。

「設定」で AP 動作を開始したら「現在のアクセスポイント情報」で設定を確認します。WLAN クライアントの接続先変更・編集・削除は登録済み設定の一覧から行えます。

原典の CLI 手順は WLAN+BT+TH コンボモジュール搭載モデル向けです。CLI の AP 構成では、`br0` が AP の IP アドレスを持ち、`hostapd` が無線側の `uap0` を `br0` につなぎ、`dnsmasq` が `br0` で子機に DHCP を提供します。

```mermaid
flowchart TD
    bridge["br0 を作成して固定 IPv4 を設定<br/>有効化して永続化"]
    scan["mlan0 のスキャンを避けるため<br/>NetworkManager の管理対象から外す<br/>永続化して nmcli で即時反映"]
    ap["hostapd に uap0 と br0 を指定<br/>周波数・チャンネル・SSID・<br/>パスフレーズを設定"]
    start["hostapd 設定を永続化して起動<br/>自動起動を登録して永続化"]
    dhcp["dnsmasq に br0 を指定<br/>配布範囲・リース期間を設定"]
    restart["dnsmasq 設定を永続化して再起動"]
    client["両サービスの起動完了後<br/>子機が SSID とパスフレーズで接続"]
    bridge --> scan --> ap --> start --> dhcp --> restart --> client
```

出典は [§6.16.7.1 図 6.180・図 6.181、p.539](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=539)、[§6.16.7.2 図 6.182、pp.539–540](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=540)、[§6.16.7.3 図 6.183、p.541](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=541) の設定例です。

| CLI で設定する箇所 | 原典の例で指定する項目 |
| --- | --- |
| NetworkManager の `bridge-br0` | `ifname br0`、`ipv4.method manual`、AP の IPv4 アドレスとプレフィックス、`bridge.stp off`。有効化してプロファイルを永続化 |
| `/etc/NetworkManager/conf.d/90_disable_mlan0.conf` | `[device_mlan0]` に `match-device=interface-name:mlan0` と `managed=0`。永続化後に `nmcli device set mlan0 managed no` で反映 |
| `/etc/hostapd/hostapd.conf` | 雛形は同じディレクトリの `hostapd.conf.example`。原典の WPA2-PSK の例では `wpa=2`、`wpa_key_mgmt=WPA-PSK`、`rsn_pairwise=CCMP` を使用。`interface=uap0`、`bridge=br0`、`country_code=JP`、`hw_mode=g`（2.4 GHz）または `a`（5 GHz）、`channel`、`ssid`、`wpa_passphrase` を指定 |
| `hostapd` の反映 | 設定ファイルを永続化し `rc-service hostapd start`、`rc-update add hostapd` を実行。`/etc/runlevels/default/hostapd` を永続化 |
| `/etc/dnsmasq.d/dhcp.conf` | `br0`、配布範囲、リース期間を指定。[DHCP サーバー](#dhcp-サーバー)を参照 |

原典は [§3.8.8、pp.213–217](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=213)、[§6.16.6–§6.16.7、pp.537–541](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=537) です。

## DHCP サーバー

配下の機器へアドレスを配布する場合は、先に配布先ネットワークに接続する A9E 側のインターフェースを固定 IP にします。ABOS Web の「DHCP サーバー設定」→「DHCP 情報入力」でインターフェース、リース範囲、リース時間（例 `24h`、`30m`）を指定し、「有効」を押します。解除は「現在の DHCP 情報」で対象を選び「無効」を押します。

CLI で WLAN AP の DHCP サーバーを作る場合は、`/etc/dnsmasq.d/` に拡張子 `.conf` の設定ファイルを作り、`interface=br0`、`bind-dynamic`、`dhcp-range` を指定します。配布範囲は `br0` と同じサブネットから選び、ファイルを永続化して `rc-service dnsmasq restart` で反映します。

図 3.178 の有線 LAN の入力例は、インターフェース `eth1`（`192.168.100.1/24`）、配布範囲 `192.168.100.100`〜`192.168.100.254`、リース時間 `24h` です。CLI の `br0` 向け設定では、たとえば AP のアドレスが `192.0.2.1/24` なら以下のように同じサブネットから範囲を選びます。

```ini
interface=br0
bind-dynamic
dhcp-range=192.0.2.10,192.0.2.20,24h
```

この例の配布範囲の終端は、原典の図 6.183 にある `192.0.1.2` から `br0` と同じサブネット内の例示アドレスに置き換えています。

原典は [§3.8.9–§3.8.10、pp.217–221](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=217)、[§6.16.7.3、p.541](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=541) です。

## NAT とポートフォワーディング

- **配下の LAN/WLAN から外へ通信する**場合は、「NAT 設定」で上流側の宛先インターフェースを指定します。LTE を上流にする原典の例は `ppp0` です。LAN と WWAN の間の IPv4 ルーターでは、LAN 側に固定 IPv4 を設定します。
- **上流から配下の機器への着信を中継する**場合は、「ポートフォワーディング情報入力」で受信インターフェース、プロトコル、変換前ポート、宛先アドレス、変換後ポートを指定します。`*` はすべての受信インターフェースを対象にします。上流から A9E の対象ポートに到達できる構成か確認してください。

```mermaid
flowchart LR
    incoming["受信パケット"] --> match{"全受信インターフェースが対象<br/>TCP 宛先ポート 8080？"}
    match -->|はい| target["192.168.100.5 の<br/>TCP ポート 80 に転送"]
    match -->|いいえ| other["この転送設定の対象外"]
```

出典は [§3.8.11 図 3.181・図 3.182、p.223](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=223) の設定画面と登録例です。

原典は [§3.8.11、pp.221–223](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=221)、[§6.12.6.11、pp.505–506](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=505) です。

## IP フィルタリング

ABOS Web の「IP フィルタリング設定」で WAN/LAN インターフェースを割り当て、受信・転送ごとのデフォルトポリシー（`ACCEPT` または `DROP`）と個別ルールを設定します。個別ルールには通信方向、IP バージョン、プロトコル、送信元・宛先の IP/ポート、アクション（`ACCEPT`、`DROP`、`REJECT`）を指定します。上のルールが優先されます。受信のデフォルトを `DROP` にすると ABOS Web、avahi（mDNS）、SSH、ICMP の許可ルールが自動で追加されます。また、ループバック受信、ICMP の echo-request 以外の受信・転送、確立済み接続や折り返しの受信・転送は、画面に表示されるルールより優先して許可されます。

CLI の例は `iptables` の `INPUT` で、指定送信元からの対象ポートへの受信を `ACCEPT` し、同じプロトコル・ポートへのほかの受信を `REJECT` します。初期状態では `iptables` サービスが無効です。`rc-update add iptables` で自動起動に登録し、`/etc/runlevels/default/iptables` を永続化します。ルールを `iptables -L` で確認した後に `/etc/init.d/iptables save` で保存して `/etc/iptables/rules-save` を永続化します。

IP フィルタリングの設定経路は Web と CLI のどちらかに統一します。CLI で変更したルールと Web の表示に齟齬が生じた場合、原典の Web 設定への復旧手順では NAT 設定も削除されるため、NAT も再設定します。

Web で個別ルールを追加するときは通信方向を選び、その方向の先頭または末尾を指定します。ルールの並べ替えは同じ方向の中で行います。IP バージョンの `auto` は指定アドレスから判定し、`all` ではアドレスを指定できません。アドレスは CIDR 形式で指定でき、`tcp`・`udp` のポート範囲には `:` を使います。`icmp` またはプロトコル `all` ではポート欄は使えません。

CLI で追加した例を取り消すときは、`iptables -L INPUT --line-numbers` で現行の番号を確認し、該当するルールを番号の大きい方から `iptables -D INPUT <番号>` で削除します。削除後はルールを再保存し、永続化します。Web に戻す場合に確認すべきファイルは `/etc/atmark/abos_web/ipfilter.json`、`/etc/iptables/rules-save`、`/etc/iptables/rules6-save` です。削除・再設定の前に、現在のフィルターと NAT の設定内容を控えてください。

原典は [§3.8.12、pp.223–228](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=223)、[§6.16.8、pp.541–543](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=541) です。

## VPN

「VPN 設定」で OpenVPN の設定名、クライアント設定ファイル、認証方式を指定します。「ユーザー名とパスワード」方式では認証情報を、「証明書」方式では証明書と鍵を指定します。設定ファイルに証明書・鍵を埋め込んでいる場合は該当ファイルの指定を省略でき、鍵がパスワード保護されている場合は鍵ファイルのパスワードを入力します。

「設定」を押すと ABOS Web が `abos_web_openvpn` コンテナを作成し、そこで VPN クライアントを実行します。進捗は設定時のログ、状態は「現在の接続状態」で確認します。同じ画面から接続・切断・設定削除を行えます。CLI からは ABOS 3.20.3-at.4 以降で §6.12.6.12 の REST API を利用できます。

REST API の VPN 操作には `VpnAdmin` が必要です。`POST /api/vpn/openvpn` で設定名・設定ファイルと認証方式（`userpass` または `cert`）をフォームで送り、`POST /api/vpn/up` と `POST /api/vpn/down` で接続・切断します。設定の削除は `DELETE /api/vpn/openvpn` です。

コンテナ内から VPN の設定 API を利用するには、A9E 側に `alpine_openvpn` イメージが必要です。イメージがなければ先に ABOS Web またはコンテナ外から設定します。VPN 設定を削除した後の SWUpdate でイメージが消えた場合は、この初回設定を再度行います。

原典は [§3.8.13、pp.228–230](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=228)、[§6.12.6.12、pp.506–508](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=506) です。

## REST API で設定する

ABOS Web の HTTPS 接続先に `curl` などでリクエストを送ります。パスワードによる Basic 認証、または「設定管理」で発行する Bearer トークンで認証します。トークンには用途に応じた権限を割り当てます。個別 API の HTTP メソッド、権限、パラメーターは該当節で確認してください。

| 対象 | API の入口 | 原典 |
| --- | --- | --- |
| 接続プロファイル | `/api/connections` | [§6.12.6.7、pp.497–500](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=497) |
| WLAN | `/api/wlan/scan`、`/api/wlan/connect`、`/api/wlan/ap` | [§6.12.6.8、pp.500–501](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=500) |
| WWAN | `/api/wwan` | [§6.12.6.9、pp.501–504](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=501) |
| DHCP | `/api/dhcp`、`/api/dhcp/{interface}` | [§6.12.6.10、pp.504–505](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=504) |
| NAT・ポートフォワーディング | `/api/nat`、`/api/nat/{interface}`、`/api/port_forwarding` | [§6.12.6.11、pp.505–506](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=505) |
| OpenVPN | `/api/vpn/openvpn`、`/api/vpn/up`、`/api/vpn/down` | [§6.12.6.12、pp.506–508](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=506) |

DHCP・NAT・ポートフォワーディングの参照には `NetworkView`、設定・削除には `NetworkAdmin` が必要です。

| 操作 | メソッド・パス | 入力 |
| --- | --- | --- |
| DHCP サーバーを設定 | `POST /api/dhcp/{interface}` | `start_addr`、`end_addr`、`lease_time`（省略時は 3600 秒） |
| NAT の上流インターフェースを設定 | `POST /api/nat/{interface}` | パスの `{interface}` |
| ポートフォワーディングを設定 | `POST /api/port_forwarding` | `interface`、`protocol`（省略時は `tcp`）、`dport`、`destination`、`destination_port` |

認証と権限の原典は [§6.12.6.1–§6.12.6.4、pp.490–494](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=490) です。

[製品ナレッジの目次](../README.md) ｜ [製品マニュアルの索引](../manual-index.md) ｜ [共通用語辞書](../../glossary.md)
