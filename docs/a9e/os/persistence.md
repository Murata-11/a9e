# 設定とデータの永続化

Armadillo Base OS（ABOS）では、ホストの rootfs を通常のファイル操作で変更すると、差分は RAM に置かれます。再起動・電源断をまたいで残す方法と、OS 更新をまたいで残す方法を用途に応じて選びます。内蔵 eMMC の領域構成は [ストレージ構成](storage.md) を参照してください。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | ---: | --- |
| §3.3.5 ファイルの取り扱いについて | 114–116 | [保持したい内容に応じた選択](#保持したい内容に応じた選択)、[ユーザーデータの保存先](#ユーザーデータの保存先) |
| §6.2 persist_file について | 360–365 | [OverlayFS の読み書き](#overlayfs-の読み書き)、[persist_file で開発時の変更を保存する](#persist_file-で開発時の変更を保存する) |
| §6.5 swupdate_preserve_files について | 382–383 | [SWUpdate の OS 更新をまたいで保持する](#swupdate_preserve_files-で-os-更新をまたいで保持する) |

## 保持したい内容に応じた選択

| 用途 | 方法 | 再起動・電源断後 | OS 更新後 |
| --- | --- | --- | --- |
| 開発中に手作業で変更したホスト設定を残す | `persist_file` | eMMC に反映した内容を保持 | 新しい rootfs への引き継ぎは保持設定による |
| 運用機に設定やファイルを配布する | SWUpdate で配置 | 配置したファイルを保持 | 次回の OS 更新でも必要なファイルは保持設定を確認 |
| 既存のホスト設定を OS 更新先に引き継ぐ | `/etc/swupdate_preserve_files` にパスと必要に応じて `POST` を指定 | 手作業で変更したファイルは先に永続化 | 指定したタイミングで更新先にコピー |
| アプリケーションが生成するデータやバージョン依存の設定を残す | 用途に合うユーザーデータディレクトリに置く | 保持 | 保持。ロールバック時の扱いは保存先による |

## OverlayFS の読み書き

ユーザーランドからは、eMMC の下位層と RAM の上位層を統合した OverlayFS が rootfs として見えます。各層のファイル名の箱は、原図の凡例の `file` に相当します。

```mermaid
block-beta
    columns 1
    block:M
        columns 3
        MT["OverlayFS（merged／統合層）"] MA["app.conf"] ME["example.txt"]
    end
    space
    block:U
        columns 3
        UT["RAM（upper／上位層）"] space UE["example.txt"]
    end
    space
    block:L
        columns 3
        LT["eMMC（lower／下位層）"] LA["app.conf"] space
    end
    LA -- "読み込み" --> MA
    ME -- "読み書き" --> UE
    UE --> ME
    style M fill:#e9def5,stroke:#746785
    style U fill:#f7dddd,stroke:#946964
    style L fill:#dbe7fb,stroke:#607595
```

出典は [v1.18.0 §6.2 図 6.12、p.361](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=361) です。

新規ファイルは RAM に作られます。`persist_file` を実行すると、例の `example.txt` が RAM から eMMC に反映されます。

```mermaid
block-beta
    columns 1
    block:M
        columns 3
        MT["OverlayFS（merged／統合層）"] MA["app.conf"] ME["example.txt"]
    end
    space
    block:U
        columns 3
        UT["RAM（upper／上位層）"] space UE["example.txt"]
    end
    space
    block:L
        columns 3
        LT["eMMC（lower／下位層）"] LA["app.conf"] LE["example.txt"]
    end
    UE -- "persist_file" --> LE
    style M fill:#e9def5,stroke:#746785
    style U fill:#f7dddd,stroke:#946964
    style L fill:#dbe7fb,stroke:#607595
```

出典は [v1.18.0 §6.2 図 6.13、p.361](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=361) です。

編集対象の `app.conf` が eMMC にだけある場合、まず eMMC から読み込み、次に編集結果を RAM に書き込みます。

```mermaid
block-beta
    columns 1
    block:M
        columns 4
        MT["OverlayFS（merged／統合層）"] MA["app.conf"] space ME["example.txt"]
    end
    space
    block:U
        columns 4
        UT["RAM（upper／上位層）"] space UA["app.conf（編集後）"] UE["example.txt"]
    end
    space
    block:L
        columns 4
        LT["eMMC（lower／下位層）"] LA["app.conf"] space LE["example.txt"]
    end
    LA -- "1. 読み込み" --> MA
    MA -- "2. 書き込み" --> UA
    style M fill:#e9def5,stroke:#746785
    style U fill:#f7dddd,stroke:#946964
    style L fill:#dbe7fb,stroke:#607595
```

出典は [v1.18.0 §6.2 図 6.14、p.362](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=362) です。

編集後に `persist_file` を実行すると、RAM 上の編集済み `app.conf` が eMMC に反映されます。

```mermaid
block-beta
    columns 1
    block:M
        columns 3
        MT["OverlayFS（merged／統合層）"] MA["app.conf"] ME["example.txt"]
    end
    space
    block:U
        columns 3
        UT["RAM（upper／上位層）"] UA["app.conf（編集後）"] UE["example.txt"]
    end
    space
    block:L
        columns 3
        LT["eMMC（lower／下位層）"] LA["app.conf（編集後）"] LE["example.txt"]
    end
    UA -- "persist_file" --> LA
    style M fill:#e9def5,stroke:#746785
    style U fill:#f7dddd,stroke:#946964
    style L fill:#dbe7fb,stroke:#607595
```

出典は [v1.18.0 §6.2 図 6.15、p.362](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=362) です。

## persist_file で開発時の変更を保存する

A9E のホスト上で、変更したファイルに対して `persist_file -v /path/to/file` を実行します。`-v` は詳細表示です。下位層を直接変更するため、反映に再起動が必要な場合があります。

| オプション | 用途・注意点 |
| --- | --- |
| オプションなし | 指定したファイルを下位層に反映する |
| `-r` / `--recurse` | ディレクトリを再帰的に反映する。上位層で削除したファイルは下位層からも削除される |
| `-d` / `--delete` | 永続側からも削除する。再帰削除は `-r` を併用する |
| `-R` / `--revert` | 上位層から変更を取り除き、下位層の状態を見えるようにする |
| `-l` / `--list` | 上位層の内容を一覧表示する。削除したファイルは `whiteout`、下位層の同名ディレクトリの中身を隠すディレクトリは `opaque directory` と表示される |
| `-p` / `--preserve`、`-P` / `--preserve-post` | 永続化に加え、次回の OS 更新でコピーするルールを登録する |
| `-a` / `--apk` | 開発・解析用に rootfs 上で `apk` を実行する。追加パッケージは ABOS 更新で失われ、使用前に再起動が必要な場合がある |

運用機への更新には SWUpdate を使います。運用に必要なソフトウェアは原則としてコンテナに含め、ホストへのパッケージ追加が必要な場合はパッケージを含む rootfs イメージをビルドします（原典 §6.29.3）。

## swupdate_preserve_files で OS 更新をまたいで保持する

`extra_os` の更新で rootfs に配置したファイルも、次の OS 更新で消えることがあります。既定では `/etc/atmark` や SWUpdate、`sshd`、ネットワークの設定が保存されます。既定の対象外で引き継ぐファイルは `/etc/swupdate_preserve_files` に設定します。

| 設定行の例 | コピーのタイミング | 適用条件と注意点 |
| --- | --- | --- |
| `/root/.profile` | 更新前 | Base OS イメージに含まれないファイル向け。同じ SWU に新しいファイルを含めて更新できる |
| `POST /etc/conf.d/podman-atmark` | 更新の最後 | Base OS イメージに含まれ、先にコピーすると上書きされるファイル向け。旧ファイルが最後にコピーされるため、同じ更新でそのファイルを変更する場合は OS 更新とファイル更新を分ける |

開発機でファイルを手作業で変更した場合、`persist_file -p` は永続化と更新前コピーの登録を行い、`persist_file -P` は永続化と更新後コピー（`POST`）の登録を行います。例えば `persist_file -P /etc/conf.d/podman-atmark` の実行後は、`/etc/swupdate_preserve_files` に `POST /etc/conf.d/podman-atmark` があることを確認します。

## ユーザーデータの保存先

| ディレクトリ | SWUpdate とロールバック時の挙動 | 用途 |
| --- | --- | --- |
| `/var/app/volumes` | 更新中と更新後に保持。ロールバックしてもデータは更新前に戻らない | 稼働中に蓄積するログやデータベース |
| `/var/app/rollback/volumes` | 更新中と更新後に保持。コンテナをロールバックするとデータも更新前に戻る | アプリのバージョンに追従する設定など |

`mkswu` の `swdesc_files`（`--extra-os` なし）と `podman_start` の `add_volumes` では、相対パスの基準は `/var/app/rollback/volumes` です。

どちらのディレクトリも Btrfs 上にあり、通常は Copy-on-Write（CoW）が有効です。数百 MB のファイルに小さな変更を頻繁に行う場合に限り、`chattr +C` を保存先ディレクトリに設定することを検討します。設定後に新規作成したファイルに適用され、既存ファイルはそのままです。`lsattr` の `C` で確認できます。CoW を無効にするとそのファイルのデータチェックサムが付かなくなります。
