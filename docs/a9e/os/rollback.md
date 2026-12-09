# ABOS の更新とロールバックを確認する

A9E の A/B 更新は、ストレージ上の稼働面と待機面を交互に使います。通常の SWUpdate は待機面に書き込み、書き込みが正常に終わると次回起動時にそちらへ切り替えます。書き込み中に電源断などで更新が中断しても稼働面が残ります。二面分のフラッシュ領域が必要です。更新の作成・適用は [SWUpdate](swupdate.md)、物理的な領域構成は [ストレージ構成](storage.md#emmc-のパーティション) を参照してください。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | ---: | --- |
| §3.3.4.3–§3.3.4.4 | 110–111 | A/B 更新、[自動ロールバックの条件](#自動ロールバックの条件) |
| §6.23 | 555 | [更新前のファイルを取り出す](#更新前のファイルを取り出す) |
| §6.24 | 555–556 | [ロールバック状態を確認する](#ロールバック状態を確認する)、[手動でロールバックする](#手動でロールバックする)、[ログで切り替えを追う](#ログで切り替えを追う) |

## 自動ロールバックの条件

更新直後の再起動時、または `abos-ctrl rollback-clone` の実行後に、以下のいずれかを検出すると以前の面から自動で再起動します。

- rootfs に起動に必要な `/boot/Image` または `/boot/armadillo.dtb` がない。
- 3 回の起動試行で Linux ユーザーランドの `reset_bootcount` サービスの起動まで到達しない。

更新先で正常に起動すると自動ロールバックが無効になります。起動後にアプリケーションの問題が判明した場合は、必要に応じて手動で戻します。対象データが更新前に戻るかどうかは、[ユーザーデータの保存先](persistence.md#ユーザーデータの保存先) によります。

ABOS 3.19.1-at.4 以前には更新直後の判定がなく、正常起動後も古いバージョンに戻る可能性があります。原典 §3.3.4.4（p.111）は ABOS の更新を推奨しています。旧版でダウングレードを防ぐ必要がある場合は、同節の `/etc/init.d/reset_bootcount` で `upgrade_available` も消去して `persist_file` で永続化する回避手順を参照してください。

## ロールバック状態を確認する

A9E 上で `abos-ctrl status` を実行します。 `Currently booted on` は起動中のパーティション、`Last update on` 以下は最新更新の日時とコンポーネントごとの変更、`rollback-status` はロールバックの有無と追加情報を示します。

```text
Currently booted on /dev/mmcblk0p1
Last update on Fri Jun 7 16:03:37 JST 2024, updated:
  boot: 2020.4-at23-00001-g01508f65b8 -> 2020.4-at23
  base_os: 3.19.1-at.3.20240523.pc.gtr -> 3.19.1-at.4
rollback-status: OK: available, no auto-rollback
```

出典は [v1.18.0 §6.24 図 6.212、p.555](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=555) です。

| `rollback-status` | 意味 |
| --- | --- |
| `OK` | ロールバックは発生していない |
| `rolled back` | ロールバックが発生した |

| 追加情報（原典 表 6.38、p.556） | 意味 |
| --- | --- |
| `no fallback (fresh install)` | 初期化直後 |
| `no fallback` | 更新失敗などにより待機面から起動できない |
| `auto-rollback enabled (post-update)` | 更新を適用したがまだ再起動していない。次の起動に失敗すると自動で戻る |
| `auto-rollback enabled (cloned)` | `abos-ctrl rollback-clone` の実行後で、自動ロールバックが可能 |
| `available, no auto-rollback` | 更新後の正常起動を確認済み。自動では戻らないが、`abos-ctrl rollback --allow-downgrade` で手動で戻せる |

ABOS 3.19.1-at.4 以前の表示は `no fallback`（待機面なし）、`optimal`（ロールバック可能）、`rolled back`（ロールバック済み）の 3 種類です。

## 手動でロールバックする

更新直後にアプリケーションに不具合が見つかった場合などは、`abos-ctrl rollback` を実行します。古いバージョンに戻す場合は `--allow-downgrade` を指定します。コマンドがエラーなく終了したら再起動して切り替えを完了し、`abos-ctrl status` とログで確認します。

## ログで切り替えを追う

自動・手動のどちらでも、切り替え時は `/var/at-log/atlog` に記録されます。原典の例（図 6.213、p.556）では、ABOS の更新を `mmcblk0p2` に適用した後、カーネルの更新を `mmcblk0p1` に適用しています。その後、ウォッチドッグによるリセットと `Counted 3 consecutive unfinished boots` に続いて `Rolling back to mmcblk0p2` が出力されます。SWU のインストール自体に失敗したときは [SWUpdate のエラーログ](swupdate.md#インストールに失敗したとき) を確認します。

## 更新前のファイルを取り出す

ABOS の一括更新では、更新先に [保持ルールと SWU の内容で新しい rootfs](swupdate.md#abos-の一括更新) を構成します。引き継がれなかったファイルが必要な場合は、`abos-ctrl mount-old` で前のシステムを読み取り専用でマウントし、必要なファイルをコピーします。
