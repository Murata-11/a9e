# ATDE・VS Code・ABOSDE で開発環境を用意する

作業用 PC の VirtualBox で ATDE を起動し、その中の VS Code に ABOSDE を追加します。ABOSDE で A9E 向けのアプリケーションを開発し、動作確認後にリリース版の SWU イメージを作って A9E にインストールします。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典の表記に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §3.1.1 | [61](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=61) | [準備するもの](#準備するもの) |
| §3.1.2 | [62–68](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=62) | [ATDE をセットアップする](#atde-をセットアップする) |
| §3.1.3 | [68–69](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=68) | [VS Code に ABOSDE を追加する](#vs-code-に-abosde-を追加する) |
| §3.2 | [104–106](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=104) | [開発から A9E への組み込みまで](#開発から-a9e-への組み込みまで) |
| §3.14–§3.14.2 | [242–244](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=242) | [ABOSDE で開発手順を選ぶ](#abosde-で開発手順を選ぶ) |
| §6.32 | [583–584](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=583) | [ATDE をバックアップ・移行する](#atde-をバックアップ移行する) |

| ツール | 役割 |
| --- | --- |
| VirtualBox | 作業用 PC（ホスト OS）上で ATDE の仮想マシンを動かす。 |
| ATDE（Atmark Techno Development Environment） | アットマークテクノが配布するゲスト OS の仮想マシンイメージ。A9E 向けのクロス開発・動作確認ツールを収録している。 |
| VS Code（Visual Studio Code） | ATDE 内で使うエディター。ABOSDE を追加し、ソースやコンテナの設定を編集する。 |
| ABOSDE（Armadillo Base OS Development Environment） | VS Code の拡張機能。コンテナと自動起動用の設定ファイルを作り、コンテナへのパッケージ導入とアプリケーション開発を VS Code 内で行える。 |

## 準備するもの

- Linux または Windows が動く作業用 PC。ネットワークインターフェースと 1 つ以上の USB ポートが必要です。
- [A9E 開発セット](../hardware/specifications.md#製品ラインアップ)一式。A9E の初期化・ABOS の更新には 1 GB 以上の microSD カード、ケースの取り外しにはマイナスドライバーを用意します。
- VirtualBox や初期化インストールディスクイメージを取得するネットワーク環境。[A9E の初期設定のインストール](../os/abos.md#初期設定のインストール)以降は、作業用 PC と A9E がネットワークで通信できるようにします。

## ATDE をセットアップする

1. 作業用 PC に [VirtualBox](https://www.virtualbox.org/) をインストールします。Linux ホストで USB デバイスを使うには、ホスト側で `sudo usermod -a -G vboxusers "$USER"` を実行してホスト OS を再起動します。Windows ホストではこの操作は不要です。
2. A9E に対応する [ATDE13 v20260325 以降](https://armadillo.atmark-techno.com/resources/software/atde/atde-v13)の `.ova` を取得します。ATDE13 は Debian GNU/Linux 13（trixie）ベースです。作業用 PC のハードウェア、VirtualBox、ATDE の対応アーキテクチャを確認してください。
3. VirtualBox の「ファイル → 仮想アプライアンスのインポート」で `.ova` を選択します。「ハードドライブを VDI としてインポート」のチェックを外して完了します。インポート後、仮想マシンの「設定」を開いて「OK」で確定します。メモリやプロセッサ数はホストのリソースに合わせて調整できます。
4. ATDE を起動し、一般ユーザー `atmark` で GUI にログインします。初期パスワードは原典の表 3.1（p.63）を参照してください。特権ユーザー `root` は GUI にログインできません。
5. GNOME の「アプリケーション → ユーティリティ → 端末」を開き、ATDE のソフトウェアを更新します（図 3.1–3.3、pp.64–65）。

   ```sh
   sudo apt update && sudo apt upgrade && sudo apt autoremove
   ```

| 必要なときに行う設定 | 設定と注意点 |
| --- | --- |
| USB などの取り外し可能デバイスを使う | VirtualBox の「デバイス」メニューから対象を選び、ATDE 側に接続します。デバイスによってはホスト OS と同時に使えません（§3.1.2.7、図 3.4、p.65）。 |
| Guest Additions を入れ直す | 配布時にインストール済みです。VirtualBox との版差が原因と考えられる画面・共有フォルダー・クリップボードの不調がある場合は、事前に ATDE のスナップショットを作成します。「デバイス → Guest Additions CD イメージの挿入」で CD を挿入し、「ファイル」で `VBox_GAs_[VERSION]` をマウントします。ATDE 内で `sudo /opt/VBoxGuestAdditions-[VERSION]/uninstall.sh` を実行して既存版を削除し、`/media/cdrom0` で `sudo sh ./autorun.sh` を実行します（§3.1.2.8、pp.65–66）。 |
| ホストと ATDE でファイルを受け渡す | 「デバイス → 共有フォルダー → 共有フォルダー設定」でホスト側のフォルダーを追加します。「自動マウント」と「永続化する」を有効にします。共有名が `share` の場合は、ATDE の「ファイル」または `/media/sf_share` から開けます（§3.1.2.9、図 3.5–3.8、pp.66–68）。 |

## VS Code に ABOSDE を追加する

原典では ATDE v20230123 以降に VS Code がインストール済みです。A9E に対応する ATDE を使い、上記の更新を済ませてから次の操作を ATDE 内で行います。

1. `code` コマンド、または「アプリケーション」の「Visual Studio Code」から VS Code を起動します。日本語表示が必要なら、起動時の案内に従って日本語化拡張機能を入れます（図 3.9、p.68）。
2. 左サイドバーの「拡張機能」で `abos` を検索します。マーケットプレイスの「Armadillo Base OS Development Environment」で「Install」を押します（図 3.10、p.69）。

## 開発から A9E への組み込みまで

```mermaid
---
config:
  flowchart:
    nodeSpacing: 24
    rankSpacing: 24
    padding: 8
    curve: linear
---
flowchart TD
    Prepare["1. 開発の準備"] --> ChangeHardware{"ハードウェアを<br/>追加・変更する？"}
    ChangeHardware -->|Yes| DesignHardware["2. ハードウェアの設計<br/>CON10 のピンを使う場合は<br/>Device Tree を<br/>カスタマイズ"]
    ChangeHardware -->|No| UsePeripheral{"周辺デバイスを<br/>使用する？"}
    DesignHardware --> UsePeripheral
    UsePeripheral -->|Yes| ConnectPeripheral["3. インターフェースの<br/>使用方法とデバイスの<br/>接続方法を確認"]
    UsePeripheral -->|No| DesignSoftware["4. ソフトウェアの設計"]
    ConnectPeripheral --> DesignSoftware
    DesignSoftware --> Network["5. ネットワーク構成の決定<br/>ネットワーク設定"]
    Network --> UseTwin{"Armadillo Twin で<br/>デバイス運用管理する？"}
    UseTwin -->|Yes| TryTwin["6. Armadillo Twin を<br/>体験する"]
    UseTwin -->|No| Entry
    TryTwin --> Entry

    subgraph Development[" "]
        Entry["7. アプリケーション開発"]
        Entry --> CApp["C 言語による<br/>アプリケーションの開発"]
        Entry --> CuiApp["CUI アプリケーション<br/>の開発"]
        Entry --> GwApp["ゲートウェイコンテナ<br/>の開発"]
        CApp --> Verify["動作確認"]
        CuiApp --> Verify
        GwApp --> Verify
        Verify --> VerifyOK{"動作確認 OK？"}
        VerifyOK -->|No| Entry
        VerifyOK -->|Yes| Release["リリース版 SWU の作成<br/>製品への書き込み"]
    end

    Release --> SystemTest["8. システムのテストを行う"]
    SystemTest --> TestOK{"テスト OK？"}
    TestOK -->|No| Entry
    TestOK -->|Yes| Production["9. 量産編へ"]
```

出典は [v1.18.0 §3.2 図 3.50「アプリケーション開発の流れ」、p.105](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=105) です。

「7. アプリケーション開発」の枠は、原典の網掛け部分です。アプリケーションの種類に応じて §3.15、§3.16、§3.17 のいずれかの手順を使います。

1. **開発の準備**。PC 側をセットアップした後、A9E の [初期化と ABOS の更新](../os/abos.md#初期化と-abos-の更新)および[初期設定のインストール](../os/abos.md#初期設定のインストール)を行います。必要に応じてハードウェアや周辺機器の構成を確認し、ソフトウェアを設計して [A9E のネットワークを設定](../os/network.md)します。
2. **開発と動作確認**。ATDE の VS Code で ABOSDE のプロジェクトを作り、対象アプリケーションのソース、コンテナ、パッケージ、自動起動設定を用意します。選んだ開発手順に従って A9E へ反映し、動作を確認します。問題が見つかった場合はアプリケーション開発に戻ります。
3. **リリースと書き込み**。動作確認後に ABOSDE の「Generate release swu」で `release.swu` を作成し、[SWUpdate で A9E にインストール](../os/swupdate.md#インストール方法を選ぶ)します。各手順では先に [SWU の初期設定](../os/swupdate.md#swu-イメージを作る)を済ませます。リリース版の初回生成で SSH デーモンを無効化する設定を含めるか尋ねられるため、運用時の接続方法に合わせて選択します。インストール後は A9E の起動時にアプリケーションが自動起動します。
4. **システムテスト**。A9E に組み込んだ状態でシステムをテストします。問題があればアプリケーション開発に戻り、テストに合格したら量産編に進みます。

リリース操作の詳細は、原典 v1.18.0 の [§3.15.8–§3.15.9、pp.265–266](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=265)、[§3.16.8–§3.16.9、pp.281–282](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=281)、[§3.17.8–§3.17.9、pp.298–299](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=298) を参照してください。

## ABOSDE で開発手順を選ぶ

```mermaid
---
config:
  flowchart:
    nodeSpacing: 24
    rankSpacing: 24
    padding: 8
    curve: linear
---
flowchart TD
    Start["ABOSDE で開発する"] --> UseGw{"GW コンテナを使用する？"}
    UseGw -->|Yes| Gw["§3.15<br/>ゲートウェイコンテナ<br/>アプリケーションの開発へ"]
    UseGw -->|No| UseC{"C 言語を使用する？"}
    UseC -->|Yes| CApp["§3.17 C 言語による<br/>アプリケーションの開発へ"]
    UseC -->|No| Cui["§3.16 CUI<br/>アプリケーションの開発へ"]
```

出典は [v1.18.0 §3.14.2 図 3.206「参照する開発手順の章を選択する流れ」、p.243](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=243) です。

| アプリケーション | 対応言語（表 3.61、p.243） | 適用条件 | 原典の手順 |
| --- | --- | --- | --- |
| ゲートウェイコンテナ | Python | 既存のゲートウェイコンテナを拡張する。 | [§3.15、p.244〜](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=244) |
| CUI | シェルスクリプト、Python | ゲートウェイコンテナを使わず、画面のないアプリケーションを開発する。 | [§3.16、p.266〜](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=266) |
| C 言語 | C | C でのみ実現できる処理がある、既存の C アプリケーションを動かす、または開発環境の制約から C が必要な場合。 | [§3.17、p.282〜](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=282) |

## ATDE をバックアップ・移行する

| 移行方法 | 適用条件 |
| --- | --- |
| 仮想マシン全体を移す | VirtualBox の「仮想アプライアンスのエクスポート」で `.ova` に書き出し、移行先の VirtualBox にインポートします。 |
| 必要なデータだけ引き継ぐ | 新しいマイナーバージョンへの乗り換え、ATDE の故障からの復旧、移行データの最小化、長期保管時に OVA のインポート互換性に依存せず内容を参照したい場合は TAR アーカイブを使います。隠しファイルのコピー漏れや、個別コピーによる権限・所有者・所有グループの変更を避けられます。 |

TAR 方式では、元の ATDE のホームディレクトリで、実際に存在する対象を指定してアーカイブを作ります。

| 対象 | 保存する内容 |
| --- | --- |
| `mkswu/` | `swupdate.key` などの SWU 署名用の鍵。必ず保存します。 |
| `.ssh/` | SSH 鍵。 |
| `.abosde/` | ABOSDE が使う ABOS Web のトークン、お気に入りの名前と MAC アドレスの対応など。 |
| `secureboot_*/` | セキュアブートの鍵。該当するディレクトリがある場合に追加します。 |
| `my_project/` | ユーザーが作成したプロジェクトの例。実際のプロジェクト名や、他に必要なディレクトリを指定します。 |

元の ATDE での作成例（図 6.239、p.584）。

```sh
cd ~
tar czf atde_archive.tar.gz mkswu/ .ssh/ .abosde/ my_project/
```

アーカイブには秘密鍵やトークンが含まれるため、閲覧できる人を制限して保管・転送します。移行先の ATDE でアーカイブをホームディレクトリに置いて展開します（図 6.240、p.584）。同名のファイルがある場合は展開前に確認してください。

```sh
cd ~
tar xzf atde_archive.tar.gz
```
