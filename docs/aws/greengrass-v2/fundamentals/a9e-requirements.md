# A9E・ABOS での Greengrass V2 実行要件

A9E の資料からは、Linux と AArch64 の組み合わせ、および筐体の搭載容量を確認できます。採用判断には、Greengrass を実行するホストまたはコンテナのユーザーランド、起動方式、実際に使えるメモリとストレージの確認が必要です。機能・コンポーネント・IPC の選択は [Nucleus と Nucleus Lite の選定](runtime-selection.md) を参照してください。

[分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

## 出典と再掲条件

原典は『AWS IoT Greengrass デベロッパーガイド、バージョン 2』です。[AWS 公式ガイド](https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/what-is-iot-greengrass.html) ｜ [リポジトリ内の原典 PDF](../../../../greengrass-v2-developer-guide.pdf)

| 原典の章 | 対象の節 | 本文ページ | PDF ページ |
| --- | --- | ---: | ---: |
| AWS IoT Greengrass コアデバイスのセットアップ | [サポートされているプラットフォーム](#サポートされているプラットフォーム) | 279 | [303](../../../../greengrass-v2-developer-guide.pdf#page=303) |
| AWS IoT Greengrass コアデバイスのセットアップ | [デバイスの要件](#デバイスの要件) | 279–280 | [303](../../../../greengrass-v2-developer-guide.pdf#page=303)–[304](../../../../greengrass-v2-developer-guide.pdf#page=304) |
| AWS IoT Greengrass コアデバイスのセットアップ › AWS IoT Greengrass Core ソフトウェアを設定する | [コンポーネントのシステムリソース制限を設定する](#コンポーネントのシステムリソース制限を設定する)（目次表記「システムリソースの制限を設定する」） | 464–466 | [488](../../../../greengrass-v2-developer-guide.pdf#page=488)–[490](../../../../greengrass-v2-developer-guide.pdf#page=490) |

Copyright © 2026 Amazon Web Services, Inc. and/or its affiliates. All rights reserved. [AWS Site Terms](https://aws.amazon.com/terms/) に従い、以下の原典収録部の文書は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、コード例は [MIT-0](https://spdx.org/licenses/MIT-0.html) で掲載します。日本語版から転記しました。行折り返し・組版上の空白・見出し・箇条書き・表を Markdown 用に整え、ページヘッダーとフッターをページ参照に、注記アイコンを Markdown の注記に、可否アイコンを表の「はい／いいえ」に置き換えました。PDF 内部リンクは該当する PDF ページまたは収録先の見出しへ付け替えました。

A9E の出典は『Armadillo-IoT ゲートウェイ A9E 製品マニュアル v1.18.0』（© 2025–2026 Atmark Techno, Inc.）です。[アットマークテクノの Web サイト利用規約](https://www.atmark-techno.com/company/policy/terms) は文章・資料・画像等の二次利用に事前許諾を求めています。以下の設計補足では、仕様と確認事項を独自の表現で記述し、該当する節・ページを示します。[リポジトリ内の製品マニュアル](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf)

## サポートされているプラットフォーム

[本文 p. 279](../../../../greengrass-v2-developer-guide.pdf#page=303)

- [Greengrass nucleus がサポートするプラットフォーム](https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html)
- [Greengrass nucleus lite がサポートするプラットフォーム](https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-lite-component.html)

## デバイスの要件

[本文 pp. 279–280](../../../../greengrass-v2-developer-guide.pdf#page=303)

- [Greengrass nucleus のデバイス要件](https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html)
- [Greengrass nucleus lite のデバイス要件](https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-lite-component.html)

## コンポーネントのシステムリソース制限を設定する

[本文 pp. 464–466](../../../../greengrass-v2-developer-guide.pdf#page=488)

> [!NOTE]
> この機能は、[Greengrass nucleus コンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=664)の v2.4.0 以降で使用できます。現在、この機能は Windows AWS IoT Greengrass コアデバイスでサポートされていません。

各コンポーネントのプロセスがコアデバイスで使用できる CPU および RAM の最大使用数を設定できます。

下表は、システムリソースの制限をサポートするコンポーネントの種類を示したものです。詳細については、「[コンポーネントタイプ](../../../../greengrass-v2-developer-guide.pdf#page=1476)」を参照してください。

| コンポーネントタイプ | システムリソースの制限を設定する |
| --- | --- |
| nucleus | いいえ |
| プラグイン | いいえ |
| ジェネリック | はい |
| Lambda (非コンテナ化) | はい |
| Lambda (コンテナ化) | いいえ |

> [!IMPORTANT]
> [Docker コンテナで AWS IoT Greengrass Core ソフトウェアを実行する場合](../../../../greengrass-v2-developer-guide.pdf#page=438)、システムリソースの制限はサポートされていません。

各コンポーネントと各コアデバイスごとに、システムリソースの制限を設定することができます。

- コンポーネントの設定

  各コンポーネントは、そのコンポーネントに固有のシステムリソース制限を設定することができます。デプロイを作成するときに、デプロイ内の各コンポーネントに対して、システムリソースの制限を指定することができます。コンポーネントがシステムリソース制限をサポートしている場合、 AWS IoT Greengrass Core ソフトウェアは、コンポーネントのプロセスにその制限を適用します。コンポーネントのシステムリソース制限を指定しない場合、 AWS IoT Greengrass Core ソフトウェアはコアデバイスに設定したデフォルトを使用します。詳細については、「[デプロイの作成](../../../../greengrass-v2-developer-guide.pdf#page=1573)」を参照してください。

- コアデバイスのデフォルトを設定する

  AWS IoT Greengrass Core ソフトウェアがこれらの制限をサポートするコンポーネントに適用するデフォルトのシステムリソース制限を設定できます。 AWS IoT Greengrass Core ソフトウェアがコンポーネントを実行すると、そのコンポーネントに指定したシステムリソース制限が適用されます。そのコンポーネントがシステムリソース制限を指定しない場合、 AWS IoT Greengrass Core ソフトウェアはコアデバイス用に設定したデフォルトのシステムリソース制限を適用します。デフォルトのシステムリソース制限を指定しない場合、 AWS IoT Greengrass Core ソフトウェアはデフォルトでシステムリソース制限を適用しません。詳細については、「[デフォルトのシステムリソース制限を設定する](#デフォルトのシステムリソース制限を設定する)」を参照してください。

### デフォルトのシステムリソース制限を設定する

[本文 p. 466](../../../../greengrass-v2-developer-guide.pdf#page=490)

[Greengrass nucleus コンポーネント](../../../../greengrass-v2-developer-guide.pdf#page=664)をデプロイして、コアデバイスのデフォルトのシステムリソース制限を設定することができます。デフォルトのシステムリソース制限を設定するには、aws.greengrass.Nucleus コンポーネントに対して次の設定更新を指定する[デプロイを作成します](../../../../greengrass-v2-developer-guide.pdf#page=1573)。

~~~text
{
    "runWithDefault": {
      "systemResourceLimits": {
        "cpu": cpuTimeLimit,
        "memory": memoryLimitInKb
      }
    }
}
~~~

次の例では、CPU 時間制限を 2 (4 つの CPU コアを持つデバイスでの使用量 50％ に相当) に設定するデプロイを定義しています。また、この例ではメモリ使用量を 100 MB に設定しています。

~~~json
{
  "components": {
    "aws.greengrass.Nucleus": {
      "version": "2.18.4",
      "configurationUpdate": {
        "merge": "{\"runWithDefault\":{\"systemResourceLimits\":\"cpus\":2,\"memory\":102400}}}"
      }
    }
  }
}
~~~

## A9E向け設計補足

### Nucleus の種類別の対照表

AWS の詳細要件は、「Greengrass nucleus」の [デバイスの要件（本文 pp. 642–645）](../../../../greengrass-v2-developer-guide.pdf#page=666)・[サポートされているプラットフォーム（p. 646）](../../../../greengrass-v2-developer-guide.pdf#page=670)、「Greengrass nucleus lite」の [オペレーティングシステム・要件・互換性（pp. 690–691）](../../../../greengrass-v2-developer-guide.pdf#page=714)、および[システムリソース制限（pp. 464–466）](#コンポーネントのシステムリソース制限を設定する)を参照しています。A9E 欄の仕様は製品マニュアル v1.18.0 と既存の ABOS 文書に基づきます。

| 項目 | Nucleus（Java 版） | Nucleus Lite（C 版） | A9E・ABOS の根拠と判定 |
| --- | --- | --- | --- |
| OS・サービス管理 | Linux または Windows。Linux での `systemctl` はシステムサービスとして設定する場合のオプション。Linux のユーザーランド要件は次のランタイム欄を参照。 | AWS のコンポーネント資料では systemd を使用する Linux。非 root の場合は同資料にルートレスコンテナ方式への参照がある。 | ABOS は Linux で、Podman によるコンテナ管理を備える。製品マニュアルにはホストのサービスを OpenRC で管理する手順がある。Nucleus の Linux 条件は仕様と整合。標準 ABOS ホストでの Lite は、文書化された systemd 条件を満たす根拠が得られず、ホストへの直接導入は保留。コンテナ方式の起動・監督・再起動も採用構成ごとに確認する。[製品マニュアル §2.1.3、pp. 42–44](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=42)・[§3.7.4.6、pp. 200–201](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=201)・[ABOS の構成](../../../a9e/os/abos.md#abos-の構成) |
| CPU アーキテクチャ | Linux は Armv7l、Armv8（AArch64）、x86_64。Windows は x86_64。 | AWS の Lite コンポーネント節は CPU の一覧を示していない。上流実装の資料に aarch64 の測定例があり、配布物や依存ライブラリの対象 ABI は採用バージョンで確認する。 | A9E の i.MX 8ULP は Cortex-A35 × 2（800 MHz）と Cortex-M33 × 1 を搭載。ABOS の起動例は `aarch64` で、Nucleus の Linux/Armv8 条件と整合。Lite の AArch64 向け配布物と ABOS 上の実行可否は未確定。M33 は Linux 側の CPU 割り当てに含めず、実行環境から見えるコア数を使う。[製品マニュアル §2.3 表 2.4、p. 50](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50)・[§3.1.7.3、pp. 98–99](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=98)・[採用バージョンの参照先（Lite 上流）](https://github.com/aws-greengrass/aws-greengrass-lite) |
| ランタイム・依存関係 | Linux は JRE 8 以降を `PATH` から利用でき、glibc 2.25 以降が必要。Java でのコンポーネント開発には JDK。sudo 権限、必須シェルコマンド（`ps -ax -o pid,ppid` など）、`/tmp` の実行権限、対象リージョンへの外向き通信も確認する。 | Lite 本体は特定の言語ランタイムや VM を要求しない。システム依存関係、配布方式、コンポーネント固有の Java・Python 等は別途確認する。VPC では IoT データ・認証情報・S3 への接続が必要。 | 製品マニュアルの起動例は Alpine と musl 系ツールチェーンを示す。ホストに対応 glibc・JRE があるかは未確定。ABOS はアプリと依存パッケージをコンテナに置く構成を説明しており、その場合はイメージ内の glibc・JRE または Lite の依存ライブラリと起動方式を個別に確認する。[製品マニュアル §3.1.7.3、pp. 98–99](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=98)・[§3.3.1、p. 107](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=107)・[ホスト OS とコンテナの役割](../../../a9e/os/abos.md#ホスト-os-とコンテナの役割)・[Lite Setup Guide](https://github.com/aws-greengrass/aws-greengrass-lite/blob/main/docs/SETUP.md) |
| メモリ | Linux は Core に最小 96 MB、Windows は最小 160 MB。実行するコンポーネントは別枠。 | ランタイム用に 15 MB。依存サービスとコンポーネントを含む運用時の使用量は別途見積もる。 | 搭載 RAM は 1 GB。搭載量は両ランタイムの基準を上回る。ABOS と他のプロセスが動作した状態での割当可能量、コンテナの上限、ピーク時の余裕は未確定。[製品マニュアル §2.3 表 2.4、p. 50](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50)・[製品ラインアップと主要仕様](../../../a9e/hardware/specifications.md) |
| ストレージ | Core 用に空き 256 MB 以上。デプロイするコンポーネントは別枠。 | 5 MB のディスク／フラッシュ。配布物やログ等を含む実使用量は別途見積もる。 | eMMC は出荷時 pSLC で 3.8 GB（3.6 GiB）、`app` 領域は 2.8 GiB。保存先の空き容量と永続化は未確定。コンテナイメージ、コンポーネント、ログ、更新時の一時領域も見積もる。[製品マニュアル §2.3 表 2.4、pp. 50–51](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=50)・[§2.7 表 2.10、p. 59](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=59)・[eMMC のパーティション](../../../a9e/os/storage.md#emmc-のパーティション) |
| システムリソース制限 | Nucleus v2.4.0 以降の Linux（デバイス要件ではカーネル 2.6.24 以降）。対象はジェネリックと非コンテナ化 Lambda。Windows と Docker コンテナ内の Core は非対応。個別指定、コアデバイス既定値の順で適用し、両方が未指定なら制限なし。 | 機能互換性表ではコンポーネントプロセスへの Greengrass の制限設定に非対応。 | 製品マニュアル本文の Linux 6.12 はカーネルの版条件を満たす。対象イメージの CPU・メモリ用 cgroup、マウントと権限、実行方式の対応は未確定。Podman 上の Core にこの機能を適用できる根拠は資料から得られない。Podman 自体のコンテナ上限とは別の機能。[製品マニュアル §2.1.3、p. 42](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=42)・[ABOS の構成](../../../a9e/os/abos.md#abos-の構成)・[Greengrass 機能の互換性、本文 p. 13](../../../../greengrass-v2-developer-guide.pdf#page=37) |

セットアップ章冒頭の注記では、高度なインストール・設定手順は Lite に適用されません。[本文 p. 279](../../../../greengrass-v2-developer-guide.pdf#page=303)

本文 pp. 15–16 の RAM とクロックの例は [ランタイム選定の目安](runtime-selection.md#nucleus-aws-iot-greengrass-ランタイムの選択) です。A9E の Cortex-A35 の 800 MHz という値からは、必須要件への適合や処理性能を確定できません。

### システムリソース制限の設定例を読む

本文 p. 466 の最初の例はプレースホルダーを含み、CPU キーを `cpu` と表記しています。次の例では `cpus` としていますが、`merge` の中で `systemResourceLimits` の値を囲むオブジェクトの開始波括弧が欠けています。転記した例は原典の表記を保持しています。実際の設定では [Nucleus の設定仕様](https://docs.aws.amazon.com/greengrass/v2/developerguide/greengrass-nucleus-component.html) の `runWithDefault.systemResourceLimits` を参照し、`cpus`（論理 CPU コア数基準の CPU 時間）と `memory`（キロバイト）をオブジェクト内に置きます。原典の 4 コアの 50% に相当する `cpus: 2` は、Linux 側に 2 コアが見える構成では全 CPU 時間相当です。

### 代表構成で導入時に確認する項目

**A9E LAN 開発セット `AG9100-C00D0` と標準 ABOS、有線 LAN、センサー値を AWS IoT Core に送るジェネリックコンポーネント 1 個**を想定します。Lambda、クライアントデバイス、Greengrass のコンポーネント単位の CPU／RAM 制限を求めない場合は、Lite の Podman 方式を候補にできます。AWS の [Lite の要件（本文 p. 690）](../../../../greengrass-v2-developer-guide.pdf#page=714) が案内するルートレスコンテナ方式と、[ABOS のホスト／コンテナ分離](../../../a9e/software/containers.md#ホストとコンテナの境界)が判断の根拠です。標準 ABOS ホストの直接起動は systemd 条件を裏付けられず、Podman 方式での採用も以下を確認するまで保留です。将来 Greengrass によるプロセス単位の上限が必須になれば、Nucleus v2.4.0 以降を対応する Linux 環境で実行できるかを再評価します。

1. 対象の ABOS/カーネル版、ホストとイメージの AArch64 ABI、Lite の配布物・共有ライブラリ、コンポーネントの依存関係と IPC を照合する。イメージ内のサービス起動方式と、ABOS によるコンテナ自動起動・障害後の再起動を確認する。
2. 同時負荷時に Lite 用の RAM 15 MB とコンポーネント・OS の余裕を確保できるか、ストレージ 5 MB に加え成果物・ログ・更新領域を確保できるか確認する。CPU 負荷と送信遅延は 800 MHz の実行環境で判断する。
3. Greengrass の状態、設定、鍵・証明書、ログの保存先と権限を決め、再起動・ABOS 更新・ロールバック時の挙動を確認する。ABOS の rootfs は overlayfs で、`/var/app/volumes` と `/var/app/rollback/volumes` はロールバック時の扱いが異なる。[製品マニュアル §3.3.5–§3.3.5.1、pp. 114–115](../../../../armadillo-iotg-a9e_product_manual_ja-1.18.0.pdf#page=114)・[ユーザーデータの保存先](../../../a9e/os/persistence.md#ユーザーデータの保存先)
4. 採用する AWS リージョンとエンドポイント、有線 LAN 側の名前解決・時刻・TLS・外向き通信、コンポーネントの取得・再起動後の再接続を確認する。Nucleus の制限付き構成を再評価する場合は、CPU／メモリの cgroup、マウント、権限、対応コンポーネント種別と、個別値・既定値の適用も確認する。

上記は導入時の確認項目です。このページの判定は資料の照合に基づきます。
