# A9E の SBOM を生成し、脆弱性とライセンスを確認する

開発したソフトウェアは、ABOSDE で SWU イメージを作るときに生成した SBOM（ソフトウェア部品表）を使って確認できます。A9E にインストール済みの ABOS パッケージを調べる場合は、実機上のライセンス情報を参照します。

原典は [Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf) です。ページ番号は原典に従います。

| 原典の節 | ページ | このページの内容 |
| --- | --- | --- |
| §2.8 | [60](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=60) | [ABOS のライセンスを確認する](#abos-のライセンスを確認する) |
| §3.19–§3.19.1 | [311–312](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=311) | [SWU と同時に SBOM を生成する](#swu-と同時に-sbom-を生成する) |
| §3.20–§3.20.2 | [312–314](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=312) | [OSV-Scanner で既知の脆弱性を確認する](#osv-scanner-で既知の脆弱性を確認する) |
| §3.20.3–§3.20.3.2 | [314–316](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=314) | [SBOM 内の GPLv3 と AGPLv3 を確認する](#sbom-内の-gplv3-と-agplv3-を確認する) |
| §5.6 | [350](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=350) | [Armadillo Twin で運用中も確認する](#armadillo-twin-で運用中も確認する) |

## ABOS のライセンスを確認する

A9E の ABOS にログインして、インストール済みパッケージのライセンスをコマンドで確認します。確認手順は原典 §2.8 が案内する [Armadillo サイトの Howto「インストール済みのパッケージのライセンスを確認する」](https://armadillo.atmark-techno.com/howto_software-license-confirmation) にあります。

## SWU と同時に SBOM を生成する

[ABOSDE の開発環境](development-environment.md)を用意し、ATDE で `mkswu --version` が 6.4 以上、`make_sbom.sh -h` でヘルプが表示されることを確認します。生成には `python3-make-sbom` 1.1.0 以上が必要です。条件を満たさなければ ATDE のパッケージを更新します。

| 入力 | 内容と確認事項 |
| --- | --- |
| `config/sbom_config.yaml.tmpl` | ライセンス情報などを記載するテンプレート。SWU 作成時にバージョン番号を更新した `swu/sbom_config.yaml` が生成されます。リリース前にテンプレートと生成後の内容が対象リリースと合うことを確認します。 |
| SWU の `desc` ファイル | SBOM に含めるコンテナイメージなどの情報を指定します。設定項目と記載例は [原典 §6.36.2.4、pp.595–596](../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=595) を参照してください。 |

ABOSDE で [SWU イメージを作成](../os/swupdate.md#swu-イメージを作る)すると、同時に `<SWU イメージ名>.spdx.json` が生成されます。例えば `development.swu` の SBOM は `development.swu.spdx.json` です。形式は ISO/IEC 5962 の [SPDX 2.3](https://spdx.github.io/spdx-spec/v2.3/) に準拠した JSON です。

## OSV-Scanner で既知の脆弱性を確認する

ATDE 上で [OSV-Scanner のリリース](https://github.com/google/osv-scanner/releases)から環境に合う実行ファイルを取得します。原典の amd64 向け例では、ダウンロードした `osv-scanner_linux_amd64` を `sudo install ~/ダウンロード/osv-scanner_linux_amd64 /usr/local/bin/osv-scanner` で配置します。`osv-scanner --help` が表示されることを確認します。

原典のコマンド例は OSV-Scanner 1.9.1 の構文です。導入した版のヘルプで引数を確認してください。

```sh
osv-scanner scan --sbom ~/my_project/development.swu.spdx.json --format markdown
```

結果表のパッケージ名、バージョン、CVSS、OSV URL を確認し、OSV URL から検出項目の詳細を開きます。原典のオンライン検査ではパッケージ名、エコシステム（npm、crates.io など）、バージョンを `api.osv.dev` に送信します。

## SBOM 内の GPLv3 と AGPLv3 を確認する

ATDE に `python3-make-sbom` 1.2.0 以上が必要です。`check_sbom.sh -h` でヘルプを確認してから、対象の SBOM を指定します。

```sh
check_sbom.sh -g development.swu.spdx.json
```

- GPLv3 または AGPLv3 が 1 件以上検出された場合に結果ファイルが生成されます。既定名は `development.swu.check_gplv3.spdx.json` で、`-o <出力ファイル名>` で変更できます。
- 結果 JSON の `packages` と `files` で対象の SPDXID を確認します。`matches` に一致したライセンス、`raw` に元の SPDX 情報が入ります。
- 正常に実行して結果ファイルが作られなければ、入力 SBOM 中の GPLv3 / AGPLv3 は検出されていません。LGPLv3 は検出対象外です。

## Armadillo Twin で運用中も確認する

開発後に公開された脆弱性を運用中も確認するには、Armadillo Twin の脆弱性チェックに SBOM を登録します。登録済み SBOM が定期的にスキャンされ、新たに見つかった脆弱性が管理画面に表示されます。登録方法と確認手順は [Armadillo Twin ユーザーマニュアル「脆弱性チェック機能を利用する」](https://manual.armadillo-twin.com/vulnerability-check/) にあります。
