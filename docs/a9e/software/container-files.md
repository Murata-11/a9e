# コンテナ内ファイルの配置と操作

出荷するコンテナに設定ファイルなどを組み込む場合は、ATDE 上の ABOSDE プロジェクトで `container/resources/` を使います。A9E 上で実行時に書き込むログやデータベースには、ホスト側のボリュームを使います。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §3.18.1 | [299–300](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=299) | [イメージに組み込むファイルを配置する](#イメージに組み込むファイルを配置する) |
| §3.18.2–§3.18.3 | [300–302](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=300) | [ABOSDE でコンテナ内の一覧を表示する](#abosde-でコンテナ内の一覧を表示する) |
| §3.18.4–§3.18.8 | [302–311](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=302) | [ファイルを操作して差分を確認する](#ファイルを操作して差分を確認する) |
| §6.9.2.1、§6.9.2.6、§6.9.2.16、§6.9.4.4 | [386–387](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=386)、[389–390](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=389)、[397–399](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=397)、[403–405](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=403) | [起動設定と実行時データの保存先](#起動設定と実行時データの保存先) |

## イメージに組み込むファイルを配置する

```mermaid
flowchart TD
    Project["MY_PROJECT"] --- App["app"]
    Project --- Config["config"]
    Project --- Container["container"]
    Container --- Resources["resources"]
    classDef highlighted fill:#fff2ef,stroke:#b52b24,stroke-width:2px,color:#222
    class Resources highlighted
```

出典は [v1.18.0 §3.18.1 図 3.275「resources ディレクトリ」、p.299](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=299) です。エクスプローラーの親子関係と赤枠の位置を示しています。

1. プロジェクトの `container/resources/` を起点に、コンテナ内の絶対パスから先頭の `/` を除いた位置にファイルやディレクトリを置きます。たとえば `/etc/adduser.conf` を上書きするには、編集済みのファイルを `container/resources/etc/adduser.conf` に置きます。
2. ABOSDE で `Generate development swu` または `Generate release swu` を実行すると、配置した内容が生成物のコンテナ内の同じパスへコピーされます。
3. 生成した SWU を A9E にインストールします。[開発から A9E への組み込みまで](development-environment.md#開発から-a9e-への組み込みまで) ｜ [SWU のインストール方法](../os/swupdate.md#インストール方法を選ぶ)

配置先の編集には、VS Code のエクスプローラーと ABOSDE のコンテナ内ファイル一覧のいずれも使えます。

## ABOSDE でコンテナ内の一覧を表示する

対象は ABOSDE プロジェクトで作成したイメージです。ゲートウェイコンテナアプリケーションのプロジェクトでは、この一覧機能を使用できません。

1. 一覧の取得元となるイメージを ATDE 上に作るため、`Generate development swu` または `Generate release swu` を先に実行します。
2. ABOSDE のプロジェクトで `container` の行を選びます。一覧には `development.swu` または `release.swu` に含まれるイメージの通常ファイルとディレクトリを表示します。シンボリックリンクや特殊デバイスファイルは一覧の対象外です。
3. 編集後は `container` の行の再表示ボタンを使います。A9E 上の稼働中のコンテナを調べる場合は、ホスト側から [Podman の基本操作](containers.md#基本操作) を使います。

一覧取得時、ABOSDE は ATDE 上に `<プロジェクト名>-abosde` という名前のコンテナを作成します。ユーザーが同名のコンテナを既に作成していると削除されるため、この名前との重複に注意してください。[§3.18.2–§3.18.3、図 3.276–3.278、pp.300–302](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=300)

## ファイルを操作して差分を確認する

| 操作 | ABOSDE での手順 | 原典 |
| --- | --- | --- |
| ファイル・フォルダーを追加 | 一覧のファイルまたはフォルダーの追加ボタンを押し、コマンドパレットで名前を入力します。`container/resources/` 下に作成されます。 | §3.18.4、図 3.279–3.282、pp.302–305 |
| ファイルを開く | 対象行の開くボタンで、プロジェクト側のファイルをエディターに表示します。 | §3.18.5、図 3.283、pp.305–306 |
| ファイル・フォルダーを削除 | 対象行の削除ボタンで、`container/resources/` 下の項目を削除します。 | §3.18.6、図 3.284、pp.306–307 |
| イメージ内のファイルを取り込む | 対象行の保存ボタンで、イメージ内のファイルを `container/resources/` 下の対応するパスにコピーします。編集後に再表示すると差分を確認できます。 | §3.18.7、図 3.285–3.287、pp.307–310 |

| マーク | 意味 | 原典 |
| --- | --- | --- |
| `A` | プロジェクト側に追加したファイルまたはフォルダーです。 | 図 3.281、p.304 |
| `U` | プロジェクト側とイメージ内のファイル内容が同じです。 | 図 3.286、p.309 |
| `M` | プロジェクト側とイメージ内のファイル内容が異なります。 | 図 3.287、p.310 |
| `E` | 同名の項目の種類が異なります。ファイルとディレクトリの衝突などが該当し、開発用・リリース用いずれの SWU の生成時にもコピーされません。対象パスを確認して衝突を解消します。 | §3.18.8、図 3.288、pp.310–311 |

## 起動設定と実行時データの保存先

| 置くもの | 場所 | 適用条件・注意点 |
| --- | --- | --- |
| 起動設定 | A9E ホストの `/etc/atmark/containers/<名前>.conf` | ABOS が使用します。A9E 上で直接編集したファイルを再起動後も使うには `persist_file` で保存します。運用機では SWUpdate で反映します。[起動設定](containers.md#起動設定) ｜ [設定の永続化](../os/persistence.md) |
| コンテナイメージ | A9E ホストの Podman ストレージ | 既定の書き込み先は tmpfs です。起動時に使うイメージは eMMC に保存します。[イメージの導入・更新](containers.md#イメージを導入更新する) |
| アプリケーションと一緒に更新するデータ | `/var/app/rollback/volumes/<名前>` または相対名 `<名前>` | SWUpdate で更新する設定や素材向けです。更新時のスナップショットで分かれるため、更新後も同じ書き込み先を共有する用途には、次の行のパスを使います。 |
| 更新をまたいで蓄積するデータ | `/var/app/volumes/<名前>` | app パーティションに書き込みます。更新時にコピーされないため、更新中の変更も更新後のコンテナで参照でき、ログやデータベースに適しています。 |
| 一時データ | `/tmp/<名前>`、`/run/<名前>`、`/var/tmp/<名前>` | メモリー上で共有する場合は `/tmp` または `/run`、ディスク上で一時保存する場合は ABOS 3.24-at1 以降で `/var/tmp` を使えます。`/var/tmp` のデータは再起動で削除されます。 |

ホストの保存領域をコンテナ内で使うには、起動設定に `add_volumes <ホストパス>:<コンテナパス>:<オプション>` を記載します。たとえば `add_volumes /var/app/volumes/database:/database` では、コンテナ内の `/database` への書き込みがホストの保存領域に反映されます。コンテナ側のパスを省略した場合はホストと同じパスを使い、読み取り専用で渡す場合は `ro` を指定します。起動後に行ったサブマウントをコンテナ間で共有する設定例は図 6.64 を参照してください。[§6.9.2.6、pp.389–390](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=389) ｜ [§6.9.4.4、pp.403–405](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=403)
