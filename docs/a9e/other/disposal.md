# A9E のユーザーデータを削除し、廃棄する

運用中の設定・データの整理には ABOS の一括削除を使えます。機器の運用を終えて廃棄する場合は、ネットワークからの切り離し、インストールディスクでの初期化と、必要に応じた記憶媒体の処理まで行います。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §1.2.5、§5.9 | [35–36](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=35)、[351](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=351) | [運用終了時の回収と廃棄](#運用終了時の回収と廃棄) |
| §3.22.1 | [317–319](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=317) | [削除される設定とデータ](#削除される設定とデータ)、[一括削除を実行する](#一括削除を実行する) |
| §3.22.2–§3.22.2.1 | [319–320](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=319) | [削除時の処理を追加する](#削除時の処理を追加する) |

## 削除される設定とデータ

| 対象 | `abos-ctrl reset-default` の標準動作 |
| --- | --- |
| ABOS Web のネットワーク設定 | LAN、WLAN のクライアント・AP、WWAN、DHCP、NAT、VPN、NTP の設定を削除します。 |
| ユーザーデータ | `/var/app/volumes` と `/var/log` の配下を削除します。 |
| REST API トークン、UI のカスタマイズ、ホスト名 | 保持します。 |
| 指定ディレクトリ外のデータ | `/var/at-log` の動作ログや、別の保存先に置いたアプリケーションデータは標準の削除対象に含まれません。 |

保存場所の確認には [設定とデータの永続化](../os/persistence.md#ユーザーデータの保存先) と [ログの参照先](../software/logging.md#ログの参照先) を使います。

## 一括削除を実行する

1. ABOS 上で `abos-ctrl reset-default` を実行します。オプションなしではドライランになり、実行予定のコマンドを確認できます。
2. 必要なデータを退避し、表示内容を確認したうえで `abos-ctrl reset-default -f`（または `--force`）を実行します。コンテナが停止し、削除処理が完了すると本体は自動で再起動します。
3. 継続利用する場合は再起動後に必要な設定を入れ直します。Armadillo Twin を利用している場合はネットワークの再設定が必要です。

ABOS Web では「設定管理」→「ユーザー設定とユーザーデータの削除」の「削除」を使います。REST API では `ResetDefault` 権限で `POST /api/reset_default` を実行します。[§6.12.9、p.513](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=513) ｜ [§6.12.6.16、pp.510–511](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=510)

## 削除時の処理を追加する

`/etc/atmark/reset_default_custom.sh.example` を `reset_default_custom.sh` にリネームして編集し、`persist_file -P /etc/atmark/reset_default_custom.sh` で永続化します。

| 関数 | 実行タイミング |
| --- | --- |
| `custom_early_commands` | 本実行時、標準の削除処理の前 |
| `custom_commands` | 本実行時、標準の削除処理の後 |
| `dryrun_custom_early_commands` / `dryrun_custom_commands` | ドライラン時、それぞれ標準処理の表示の前／後 |

ホスト名も再設定する場合は、原典の例のように `custom_commands` で `/etc/hostname` を上書きして `persist_file /etc/hostname` で保存します。ホスト名は英数字とハイフンで 63 文字以内、先頭と末尾のハイフンは不可です。[図 3.301–3.302、pp.319–320](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=319)

## 運用終了時の回収と廃棄

- 設置先から本体を回収し、ネットワークから切り離します。SIM がある場合は取り外して回線契約を終了し、無線 LAN 設定を削除します。接続先クラウドのデバイス証明書は削除または無効化して、機器が再接続できない状態にします。
- [初期化と ABOS の更新](../os/abos.md#初期化と-abos-の更新) に従ってインストールディスクで初期化します。原典ではディスクが `blkdiscard` を用いて eMMC の GPP を含む全パーティション内のデータを消去すると説明しています。廃棄前にログや個人情報など、機器内に保存された情報がすべて適切に処理されていることを確認します。
- 機器を物理的に起動できないようにします。SD ブートを無効化してインストールディスクを適用できない場合や、情報の読み出しリスクをさらに下げる必要がある場合は、eMMC やセキュアエレメントなどを物理的に破壊します。破壊箇所や方法、データ削除手順が不明な場合はメーカーに確認してください。[§1.2.5、pp.35–36](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=35) ｜ [§5.9、p.351](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=351)
- Armadillo Twin を使用している場合はサービス上でデバイスの廃棄手続きを行うか、サービス解約時に廃棄する旨を申告します。[Armadillo Twin お問い合わせフォーム](https://apps.armadillo-twin.com/ja/inquiry)
