# A9E 向けソフトウェアのビルドと組み込み

出典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | 内容 |
| --- | --- | --- |
| §3.15 | [244–266](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=244) | ゲートウェイコンテナ開発 |
| §3.16 | [266–282](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=266) | CUI 開発 |
| §3.17 | [282–299](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=282) | C 言語開発 |
| §5.3 | [346–347](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=346) | 運用中のアプリケーション更新 |
| §6.10.2–§6.10.4 | [423–424](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=423) | 配布済みゲートウェイコンテナの導入 |
| §6.29 | [572–581](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=572) | ブートローダー、Linux カーネル、Alpine Linux ルートファイルシステム |

## 開発から書き込みまで

```mermaid
flowchart TD
    subgraph Setup["開発開始時に 1 度だけ実施する"]
        ATDE["ATDE 上でのセットアップ"] --> Device["Armadillo 上でのセットアップ"]
    end
    Device --> Develop["アプリケーション開発"]
    Develop --> Test["動作確認"]
    Test --> Develop
    Test --> Release
    subgraph Product["開発完了時に実施する"]
        Release["リリース版のビルド"] --> Install["製品へ書き込み"]
    end
```

出典は v1.18.0 の [§3.15.1 図 3.207、p.245](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=245)、[§3.16.1 図 3.229、p.267](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=267)、[§3.17.1 図 3.252、p.283](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=283) です。3 図で共通するフローを掲載しています。

1. [ATDE と ABOSDE](development-environment.md) を準備し、VS Code の A9E ビューから `GW New Project`、`Shell New Project`、`Python New Project`、`C New Project` のいずれかを実行します。[方式の比較](application-design.md#アプリケーション方式を選ぶ)を参照してください。
2. `Setup environment` で開発用の SSH 鍵を用意します。初回の SWU 生成前に [mkswu と署名の初期設定](../os/swupdate.md#swu-イメージを作る)を行います。
3. プロジェクトを編集し、`Generate development swu` でプロジェクト直下に `development.swu` を生成します。CUI と C ではコンテナをビルドします。キャッシュを使うビルドではベースイメージや依存パッケージの更新を取り込まない場合があるため、取り込みが必要ならキャッシュなしでビルドします。
4. [SWU を A9E にインストール](../os/swupdate.md#インストール方法を選ぶ)します。再起動後、ABOSDE のスキャンで接続先を選ぶか、プロジェクト内の `config/ssh_config` を編集します。ATDE が NAT の場合、スキャン一覧に A9E が表示されません。
5. `App run on Armadillo` でファイルを SSH 転送して実行し、`App stop on Armadillo` で止めます。CUI と C では ABOSDE で [コンテナ内のファイルを参照・操作](container-files.md#abosde-でコンテナ内の一覧を表示する)できます。コンテナイメージや導入時の設定を変更した場合は、開発用 SWU を作り直して適用します。

ゲートウェイコンテナの標準機能を使う場合は、配布ページから [A9E 用 SWU](https://armadillo.atmark-techno.com/resources/software/armadillo-iot-a9e/container) を取得して ABOS Web で導入します。自動再起動後に `podman ps` で `a9e-gw-container` の起動状態とアプリケーション LED の点滅を確認し、[入出力とクラウドの設定](application-design.md#ゲートウェイコンテナの設定と運用)へ進みます。Azure 用のデバイス証明書は ABOSDE の `Get device certificate file from Armadillo` で取得でき、プロジェクトの `app/device/cert/` に保存されます（§3.15.6.1、p.260）。

## コンテナと SWU の設定

- **Dockerfile** はコンテナイメージの作り方を定義します。CUI および C のテンプレートでは、コンテナ OS の選択に対応する Dockerfile とパッケージ一覧を編集します。Debian ベースの例は `container/Dockerfile` と `container/packages.txt`、Alpine ベースは `Dockerfile_alpine` と `packages_alpine.txt`（シェルでは `packages.txt`）です。Python の pip 依存は `container/requirements.txt` に指定します。
- **desc** は SWU の内容を指定します。生成される `development.desc` への追加は `config/app.desc` に記述します。
- **conf** は A9E の [コンテナ起動設定](containers.md#起動設定)です。`config/app.conf` が `/etc/atmark/containers/<プロジェクト名>.conf` として配置されます。`add_volumes` でホストのディレクトリをマウントし、`set_command` でセットアップ後に実行するコマンドを指定します。
- **C のビルド**では、SWU の生成および `App run on Armadillo` がビルド用コンテナで `app/src/build.sh` を実行します。既定は `make -C /vol_app/src all` です。実行ファイルは `app/build/`、共有ライブラリは `app/lib/` に配置します。`packages.txt` では単独行の `[build]` より後にビルド専用パッケージを書きます（§3.17.3.6–§3.17.3.8、pp.290–292）。

### CUI プロジェクトの構成

```mermaid
flowchart LR
    subgraph ATDE["ATDE"]
        Docker["container/Dockerfile"] -->|作成| Image["container"]
        Docker -->|参照| Resources["container/resources*"]
        Docker -->|参照| Apt["container/packages.txt"]
        Resources -. コピー .-> Image
        Apt -. apt パッケージインストール .-> Image
        Docker -->|参照| Pip["container/requirements.txt"]
        Pip -. pip パッケージインストール .-> Image
    end
```

出典は [v1.18.0 図 3.233「Dockerfile の役割」、p.270](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=270) です。

```mermaid
flowchart LR
    subgraph ATDE["ATDE"]
        Template["swu/app.desc.tmpl"] --> Merge(("マージ"))
        Custom["config/app.desc"] --> Merge
        Ssh["swu/enable_sshd.desc"] --> Merge
        Merge --> Desc["development.desc"]
        Desc -->|作成| Swu
        subgraph Swu["development.swu"]
            Conf["config/app.conf"]
            Image["container"]
            App["app"]
        end
    end
```

出典は [v1.18.0 図 3.234「desc ファイルの役割」、p.270](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=270) です。
CUI の起動設定図は Python プロジェクトの例です。

### C 言語プロジェクトの構成

```mermaid
flowchart LR
    subgraph ATDE["ATDE"]
        Docker["container/Dockerfile"] -->|作成| Image["container"]
        Docker -->|参照| Resources["container/resources*"]
        Docker -->|参照| Apt["container/packages.txt"]
        Resources -. コピー .-> Image
        Apt -. apt パッケージインストール .-> Image
    end
```

出典は [v1.18.0 図 3.256「Dockerfile の役割」、p.286](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=286) です。

```mermaid
flowchart LR
    subgraph ATDE["ATDE"]
        Template["swu/app.desc.tmpl"] --> Merge(("マージ"))
        Custom["config/app.desc"] --> Merge
        Ssh["swu/enable_sshd.desc"] --> Merge
        Merge --> Desc["development.desc"]
        Desc -->|作成| Swu
        subgraph Swu["development.swu"]
            Conf["config/app.conf"]
            Image["container"]
            Start["app/startup.sh"]
            Lib["app/lib"]
            Build["app/build"]
        end
    end
```

出典は [v1.18.0 図 3.257「desc ファイルの役割」、p.286](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=286) です。
### A9E 上の起動とマウント

```mermaid
flowchart LR
    subgraph ABOS["ABOS"]
        Conf["/etc/atmark/containers/my_project.conf"] -->|起動| Container
        Conf -. 実行 .-> Script
        AppData["/var/app/rollback/volumes/my_project"] -. マウント .-> App
        UserData["/var/app/volumes/my_project"] -. マウント .-> Data
        subgraph Container["container"]
            subgraph App["/vol_app"]
                Script["startup.sh"]
            end
            Data["/vol_data"]
        end
    end
```

出典は [v1.18.0 図 3.235「conf ファイルの役割」、p.271](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=271)、[v1.18.0 図 3.258「conf ファイルの役割」、p.287](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=287) です。
CUI と C で共通する配置です。原典の例ではコンテナのセットアップ後に `/vol_app/startup.sh` を実行します。

## リリースと運用中の更新

1. 動作を確認したら `Generate release swu` を実行します。初回は SSH デーモンを無効にする設定を追加するか選択します。開発用 SWU で有効になった SSH を運用で使わない構成では無効化を選びます。引き続き SSH で保守する構成では有効のままにします。
2. プロジェクト直下の `release.swu` を [SWUpdate で A9E にインストール](../os/swupdate.md#インストール方法を選ぶ)します。組み込まれたアプリケーションは A9E の起動時に自動起動します（§3.15.8–§3.15.9、§3.16.8–§3.16.9、§3.17.8–§3.17.9）。
3. 運用中に更新する場合は、既存プロジェクトを VS Code で開き、更新前のソースとリリース成果物を管理してから編集・テストします。ABOSDE 自体にプロジェクトのバージョン管理機能はありません。更新用の `release.swu` を再生成し、運用中の A9E にインストールします（§5.3.1、pp.346–347）。

CUI と C では SWU 生成時に SBOM を生成できます。設定は §3.16.7（p.281）・§3.17.7（p.298）と §3.19 を参照してください。

## ABOS の構成要素をビルドする

§6.29 の作業は ATDE 上で行います。ドライバーやホストのパッケージなど ABOS の構成に変更がある場合に、該当する構成要素をビルドします。

### ブートローダーをビルドする

§6.29.1（pp.572–575）で指定する依存パッケージと `imx-boot-[VERSION].tar.zst` を用意し、展開したソースで `make imx-boot_armadillo-900` を実行します。初回は i.MX 8ULP 用ファームウェアの EULA を確認します。M33 を変更しない場合は同梱ファームウェアを利用できます。独自にビルドする場合は `gcc-arm-none-eabi` を用意します。成果物 `imx-boot_armadillo-900` を `swdesc_boot` で指定し、`mkswu boot.desc` で作った `boot.swu` を SWUpdate で適用します。ブートディスクに組み込む場合は §6.27.1 の手順で同じビルド成果物を使います。

### Linux カーネルをビルドする

§6.29.2（pp.575–577）の A9E 用ソースを展開し、`ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-` と製品用の `armadillo_a9_defconfig`を用いてビルドします。設定変更が必要な場合は `menuconfig` を使います。カーネル本体、DTB、モジュールを組み込む方法は次の 2 通りです。

- **カーネルのみ更新する**。mkswu 初期設定後、`/usr/share/mkswu/examples/kernel_update_plain.install.sh ~/mkswu/kernel.desc` と `mkswu ~/mkswu/kernel.desc` で `kernel.swu` を作成し、SWUpdate で適用します。OS 更新後にもカスタムカーネルを維持する設定は `/etc/swupdate_preserve_files` の `/boot` と `/lib/modules` です。標準カーネルやルートファイルシステム側のカーネルを使う場合は、更新前にこの 2 行を削除します（図 6.236、p.577）。
- **ルートファイルシステムに同梱する**。ビルド前に `a900/packages` の `linux-at-*` を除き、`Image` と DTB・DTBO を `a900/resources/boot/` に配置します。既存のモジュールを削除し、`INSTALL_MOD_PATH` に `a900/resources` を指定して `modules_install` します（図 6.237、p.580）。

### Alpine Linux ルートファイルシステムをビルドする

§6.29.3（pp.577–581）の `build-rootfs` を展開し、`a900/resources/` に追加ファイル、`a900/packages` にパッケージ名、`a900/fixup` にインストール後の処理を指定します。直下の同名設定ファイルは `common` と `a900` の内容を連結し、サブディレクトリ内の同名ファイルは `a900` を優先します。ディスク用の追加ファイルは対象に応じて `image_firstboot/`、`image_installer/`、`image_common/` に置きます。

`./build_rootfs.sh -b a900` で `baseos-900-[VERSION].tar.zst` を生成します。build-rootfs 3.18-at.7 以降では `[output].spdx.json` も生成され、設定を変えるには `--sbom-config`、生成を省くには `--nosbom` を指定します。SWU で組み込む場合は `swdesc_tar --version base_os [VERSION] --preserve-attributes` でアーカイブを指定して `OS_update.swu` を生成します。ブートディスクを作る場合は §6.27.1 の作成手順でビルド済みアーカイブが使われます。独自の版名には公式配布版の `-at.[数字]` と重ならないサフィックスを使います。
