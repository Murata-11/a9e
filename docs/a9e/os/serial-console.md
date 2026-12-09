# シリアルコンソールで A9E に接続する

作業用 PC から A9E の USB コンソールインターフェース（USB Type-C、基板上の CON5）に直接接続し、ABOS ホストで Linux コマンドを実行できます。IP 接続が不要なので、初回ログイン、起動ログの確認、ネットワーク設定前や通信障害時の保守・デバッグに使えます。ネットワーク経由で稼働中の A9E を保守する場合は [SSH](ssh.md) を参照してください。

原典は Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0 の [§3.1.7、pp.96–102](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=96) と [§6.34、pp.587–591](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=587) です。

## 配線と共通設定

作業用 PC と A9E の USB コンソールをシリアル通信用 USB ケーブル（USB Type-A–Type-C）で接続し、A9E には AC アダプタ（12 V / 2.0 A）から給電します。図はシリアルコンソールに必要な最小構成です。他のインターフェースも併用できます。

```mermaid
flowchart LR
    PC["③ 作業用 PC"]
    subgraph Device["① Armadillo-IoT ゲートウェイ A9E"]
        Console["USB コンソール<br/>Type-C（CON5）"]
        Power["DC 電源入力"]
    end
    Adapter["② AC アダプタ<br/>12 V / 2.0 A"]
    Mains["AC 100 V"]

    PC ---|"④ シリアル通信用<br/>USB ケーブル<br/>Type-A–Type-C"| Console
    Power --- Adapter --- Mains
```

出典は [v1.18.0 §3.1.7.1 図 3.47、p.96（機器の凡例は p.97）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=96) です。

| 項目 | 設定 |
| --- | --- |
| シリアルポート | Windows は A9E に割り当てられた COM ポート。Linux・ATDE は PC 側のデバイスファイル（例 `/dev/ttyUSB0`） |
| 転送レート | 115,200 bps |
| データ長 | 8 ビット |
| パリティ | なし |
| ストップビット | 1 ビット |
| フロー制御 | なし（ハードウェア・ソフトウェアとも無効） |

設定値は [図 3.49、p.98](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=98) と [表 6.43、p.588](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=588)、CON5 の仕様は [§3.6.10.1、p.168](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=168) を参照してください。

## Windows で Tera Term を使う

1. [Tera Term](https://github.com/TeraTermProject/teraterm/releases) をインストールして起動します。
2. **ファイル → 新しい接続**を開き、**シリアル**を選びます。A9E に割り当てられた COM ポートを選んで **OK** を押します。原典の `COM15` は画面例です。
3. **設定 → シリアルポート**で上記の通信条件を指定して **OK** を押します。

画面は [§3.1.7.2 図 3.48・3.49、pp.97–98](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=97) を参照してください。

## Linux・ATDE で minicom を使う

ATDE を使う場合は、VirtualBox の **デバイス → USB** で **Silicon Labs CP2102N USB to UART Bridge Controller** を ATDE に接続します。Linux または ATDE 上で USB 接続時の `dmesg` を確認し、`cp210x converter now attached to ttyUSB0` などの表示から割り当て先を特定します。以下の例の `/dev/ttyUSB0` は実際のデバイスファイルに置き換えてください。端末は横幅 80 文字以上で使います。

ATDE13 v20260325 以降の配布イメージには設定済みの既定プロファイルが入っています。それより前の ATDE や未設定の Linux 環境では、`sudo LANG=C minicom --setup` を実行して次のように設定します。

1. **Serial port setup** を選び、`A`（Serial Device）でデバイスファイルを指定します。
2. `F`（Hardware Flow Control）と `G`（Software Flow Control）を両方 **No** にします。
3. `E`（Bps/Par/Bits）で通信パラメーター画面を開き、`E` で `115200`、`Q` で `8-N-1` を選びます。現在値が `115200 8N1` であることを確認します。
4. Enter を 2 回押して設定メニューに戻り、**Save setup as dfl** で保存して **Exit from Minicom** を選びます。

作業用 PC の Linux または ATDE で次を実行して接続します。

```sh
sudo LANG=C minicom --wrap --device /dev/ttyUSB0
```

原典の Linux・ATDE 環境では、デバイスファイルを開けるのは root または `dialout` グループのユーザーです。作業用 PC のユーザーを `sudo usermod -aG dialout <ユーザー名>` で追加し、グループ変更が反映されたセッションでは `sudo` を省けます。ヘルプは Ctrl+A に続けて `z` を押します。minicom を終了するには Ctrl+A に続けて `q` を押し、**Leave without reset?** で **Yes** を選んで Enter を押します。

設定画面と操作例は [§6.34.1–§6.34.3、図 6.243–6.250、pp.588–591](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=588) を参照してください。

## 起動ログとログイン

1. シリアル端末を開いた状態で A9E に電源を接続すると、U-Boot と Linux カーネルの起動ログに続いて `armadillo login:` が表示されます。すでに起動済みの場合は Enter を 1 回押します。
2. 初期状態では一般ユーザー `atmark` がロックされているため、`root` でログインします。`initial_setup.swu` を未適用の場合、初回の root ログインでは現在のパスワードを入力せず、新しいパスワードの設定を求められます。初期設定の導入方法は [ABOS の初期設定](abos.md#初期設定のインストール) を参照してください。
3. `atmark` がロックされている場合は root で `passwd atmark` を実行し、パスワードを設定してロックを解除します。root または `atmark` のパスワードを変更したら `persist_file /etc/shadow` で eMMC に保存します。root のセッションを `exit` で抜けてから、設定したパスワードで `atmark` としてログインできます。

U-Boot プロンプト（`=>`）を開く手順について、原典は USB コンソール上で「`t` キー以外のキーを押したまま電源を接続する」と説明しています。通常の起動ではキーを押さずに電源を接続します。起動ログとログインの例は [§3.1.7.3–§3.1.7.4、pp.98–100](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=98) を参照してください。

## A9E を終了する

- eMMC や USB メモリへの書き込み中に電源を切るとデータが破損することがあります。A9E 側で `poweroff` を実行し、コンソールに `reboot: Power down` が出てから電源を切断します。`halt` では `reboot: System halted` の表示後、約 128 秒で自動再起動します。
- LTE モジュール搭載機では電源切断前に必ず `poweroff` が必要です。コンソールを確認できずスイッチなどで電源オフを操作した場合は、ワイヤレス WAN LED の消灯を確かめてから AC アダプタを抜きます。LTE 非搭載機では、Podman のコンテナ保存先が tmpfs で eMMC に書き込んでいない場合に限り、原典では `poweroff` を省略できます。
- 開発セット付属の AC アダプタを使って電源を入れ直すときは、切断後、DC プラグ側で約 2 分、AC プラグ側で約 3 分待ちます。表 3.3 に該当する製品リビジョン（AG9130 E 以降、AG9120 D 以降、AG9110・AG9100 B 以降）は DC 側で約 10 秒、AC 側で約 1 分です。

終了と再投入の条件は [§3.1.7.5、pp.100–102（表 3.3 は p.102）](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=100) を参照してください。
