# Greengrass V2 のログと CloudWatch Logs

起動失敗の調査には実行環境のサービスログと Nucleus ログを使い、稼働後の遠隔調査には Log Manager で選択した Core ソフトウェアとコンポーネントのファイルログを CloudWatch Logs に送れます。

## 原典と収録範囲

原典は同梱の [AWS IoT Greengrass デベロッパーガイド、バージョン 2][pdf] の章「AWS IoT Greengrass でのログ記録とモニタリング」です。以下のページ番号は原典に印刷されたものです。

| 原典の「Greengrass ログをモニタリング」配下の範囲 | 本文ページ | PDF ページ | 収録先 |
| --- | ---: | ---: | --- |
| 親節の導入・トピック | 1582–1583 | [1606–1607][p1582] | [AWS IoT Greengrass ログのモニタリング](#aws-iot-greengrass-ログのモニタリング) |
| ファイル システム ログをアクセス | 1583–1585 | [1607–1609][p1583] | [ファイルシステムログにアクセスする](#ファイルシステムログにアクセスする) |
| CloudWatch Logs をアクセス | 1585–1588 | [1609–1612][p1585] | [CloudWatch Logs にアクセスする](#cloudwatch-logs-にアクセスする) |
| システム サービス ログにアクセス | 1588–1589 | [1612–1613][p1588] | [システムサービスログにアクセスする](#システムサービスログにアクセスする) |
| CloudWatch Logs へのログ記録を有効化 | 1589–1591 | [1613–1615][p1589] | [CloudWatch Logs へのログ記録を有効化する](#cloudwatch-logs-へのログ記録を有効化する) |
| AWS IoT Greengrass のログ記録の設定 | 1591–1592 | [1615–1616][p1591] | [AWS IoT Greengrass のログ記録を設定する](#aws-iot-greengrass-のログ記録を設定する) |

p. 1581 から p. 1582 前半までは前節の「モニタリングツール」です。p. 1582 の「AWS IoT Greengrass ログのモニタリング」見出しから収録し、p. 1592 末尾のログフォルダ設定で終えます。p. 1593 から始まる「AWS CloudTrail ログ」は、トピック一覧から参照できます。対象節の本文に構成図・フロー図・状態遷移図、原典の表・脚注はありません。p. 1583 のフォルダ構造は原典のテキスト例として収録し、青い注記欄は注記として示します。

出典は Amazon Web Services, Inc. and/or its affiliates（同梱版 Copyright © 2026）です。[AWS Site Terms][terms] の *License and Site Access* に従い、AWS 公開文書に由来する改編は [CC BY-SA 4.0][cc]、原典のコード例は [MIT-0][mit] です。同梱版と [公開日本語版][monitor-ja]・[公開英語版][monitor-en] を照合しました。見出し、語順、改行、インデントを Markdown 用に整え、ページをまたぐ注記・例を結合しました。CMD の例、版番号とローテーション条件の表記については該当箇所に照合結果を記載しています。[A9E 向け設計補足](#a9e-向け設計補足)の表・図・シナリオを追加しました。

## AWS IoT Greengrass ログのモニタリング

印刷 [pp. 1582–1583][p1582]。AWS IoT Greengrass はクラウドサービスと AWS IoT Greengrass Core ソフトウェアで構成されます。Core ソフトウェアとコアデバイス上の Greengrass コンポーネントは、ローカルファイルシステムと Amazon CloudWatch Logs にログを書き込めます。ログでイベントを監視して問題を調べます。各 Greengrass ログエントリにはタイムスタンプ、ログレベル、イベント情報が含まれます。

Core ソフトウェアは既定でローカルファイルシステムにだけログを書き込みます。開発時や配布時にコンポーネントをデバッグするには、リアルタイムで確認できるファイルログを使います。ローカルファイルシステムにアクセスせずにコアデバイスを調べるには、[CloudWatch Logs へのログ記録を有効化](#cloudwatch-logs-へのログ記録を有効化する)します。

原典のトピック順は次のとおりです。

- [ファイルシステムログにアクセスする](#ファイルシステムログにアクセスする)
- [CloudWatch Logs にアクセスする](#cloudwatch-logs-にアクセスする)
- [システムサービスログにアクセスする](#システムサービスログにアクセスする)
- [CloudWatch Logs へのログ記録を有効化する](#cloudwatch-logs-へのログ記録を有効化する)
- [AWS IoT Greengrass のログ記録を設定する](#aws-iot-greengrass-のログ記録を設定する)
- [AWS CloudTrail ログ][cloudtrail]（印刷 [p. 1593][p1593]）

## ファイルシステムログにアクセスする

印刷 [pp. 1583–1585][p1583]。Core ソフトウェアはログを `/greengrass/v2/logs` に保存します。`/greengrass/v2` は Greengrass ルートフォルダのパスです。原典のフォルダ構造は次のとおりです。

```text
/greengrass/v2
└── logs
    ├── greengrass.log
    ├── greengrass_2021_09_14_15_0.log
    ├── ComponentName.log
    ├── ComponentName_2021_09_14_15_0.log
    └── main.log
```

> **原典の表記（p. 1583）** 同梱 PDF は紙面表示・テキスト抽出ともに枝を `###` と表記しています。ここでは[公開日本語版][monitor-ja]・[公開英語版][monitor-en]のツリー罫線を使い、同梱版の階層とファイル名を保っています。

- `greengrass.log` は Core ソフトウェアのログです。コンポーネントやデプロイの情報をリアルタイムで確認できます。Core ソフトウェアの中核である Nucleus と、Log Manager や Secret Manager などのプラグインコンポーネントのログがここに含まれます。
- `ComponentName.log` はコアデバイス上で実行する個々のコンポーネントのログです。ジェネリックコンポーネントと Lambda コンポーネントの標準出力（stdout）と標準エラー（stderr）をリアルタイムで確認できます。
- `main.log` はコンポーネントのライフサイクルを処理する main サービス用のファイルで、原典では常に空です。

各種コンポーネントの違いは [コンポーネントタイプ][component-types]を参照してください。ファイルログには次の条件があります。

1. **権限**。ファイルシステムの Greengrass ログを読むには root 権限が必要です。
2. **ローテーション**。Core ソフトウェアは 1 時間ごと、またはファイルサイズが上限を超えたときにログをローテーションします。切り替えたファイルの名前には時刻が入り、Core ソフトウェアの例は `greengrass_2021_09_14_15_0.log` です。1 ファイルの上限は既定で 1,024 KB（1 MB）で、Nucleus で設定できます。
3. **古いファイルの削除**。Core ソフトウェアまたは各コンポーネントのログが、ローテーション済みファイルを含む合計のディスク容量上限を超えると、Core ソフトウェアは以前のログを削除します。Core ソフトウェアと各コンポーネントの上限はそれぞれ既定で 10,240 KB（10 MB）です。Core ソフトウェア分は [Nucleus の設定][nucleus-logging]または Log Manager、各コンポーネント分は [Log Manager の設定][log-manager-config]で指定できます。

### Core ソフトウェアのログファイルを確認する

印刷 [pp. 1584–1585][p1584]。以下のコマンドでログを確認します。`/greengrass/v2` は実際の Greengrass ルートパスに置き換えます。

Linux または Unix。

```bash
sudo tail -f /greengrass/v2/logs/greengrass.log
```

Windows コマンドプロンプト（CMD）。

```bat
type C:\greengrass\v2\logs\com.example.HelloWorld.log
```

`type` はファイルの内容を端末に表示します。変更を見るには複数回実行します。

PowerShell。

```powershell
gc C:\greengrass\v2\logs\greengrass.log -Tail 10 -Wait
```

> **原典の例の表記（p. 1585）** 同梱版・公開日英版の CMD 例は Core の手順内に `com.example.HelloWorld.log` を示します。このコマンドは例示コンポーネントのファイルを読みます。Core の取得先は同節の Linux・PowerShell 例にある `greengrass.log` です。

### コンポーネントのログファイルを確認する

印刷 [p. 1585][p1585]。実行中のログを見るには、`/greengrass/v2` または `C:\greengrass\v2` を実際の Greengrass ルートパスに、`com.example.HelloWorld` を対象のコンポーネント名に置き換えます。

Linux または Unix。

```bash
sudo tail -f /greengrass/v2/logs/com.example.HelloWorld.log
```

PowerShell。

```powershell
gc C:\greengrass\v2\logs\com.example.HelloWorld.log -Tail 10 -Wait
```

端末上のログは Greengrass CLI の `logs` コマンドでも分析できます。その場合は Nucleus がログを JSON 形式でファイルに出力する設定が必要です。[Greengrass CLI][gg-cli]、[logs コマンド][gg-logs]

## CloudWatch Logs にアクセスする

印刷 [pp. 1585–1588][p1585]。[Log Manager をデプロイし、送信を有効にした](#cloudwatch-logs-へのログ記録を有効化する)コアデバイスのログは、Amazon CloudWatch コンソールの **Logs（ログ）** ページまたは CloudWatch Logs API で確認できます。

### ロググループとログストリーム

印刷 [p. 1586][p1586]。ロググループ名の形式は次のとおりです。

```text
/aws/greengrass/componentType/region/componentName
```

- `componentType` の `GreengrassSystemComponent` には Nucleus と同じ JVM で動くプラグインコンポーネント、および Nucleus 自身のログが入ります。`UserComponent` には Nucleus の一部ではないジェネリックコンポーネント、Lambda コンポーネント、デバイス上のその他のアプリケーションのログが入ります。[コンポーネントタイプ][component-types]
- `region` はコアデバイスが使用する AWS リージョンです。
- `componentName` はコンポーネント名です。システムログでは `System` です。

ログストリーム名の形式は次のとおりです。

```text
/date/thing/thingName
```

- `date` はログの日付です。Log Manager は `yyyy/MM/dd` 形式を使います。原典の例は `2020/12/15` です。
- `thingName` はコアデバイスのモノの名前です。

> **注記（p. 1586）** モノの名前にコロン（`:`）が含まれる場合、Log Manager はそれをプラス（`+`）に置き換えます。

### 送信条件と遅延

印刷 [pp. 1586–1588][p1586]。Log Manager で CloudWatch Logs に書き込む場合は、ログ遅延と端末の時刻ずれを考慮します。

> **注記（p. 1587）** 原典では送信遅延を短縮するために Log Manager 2.3.0 への更新を勧め、その際に Greengrass Nucleus も 2.9.1 へ更新することを勧めています。

- **Log Manager 2.2.8 以前**は、ローテーション済みファイルだけを処理して送ります。原典は Core ソフトウェアが既定で 1 時間ごと、または 1,024 KB に達した後にローテーションすると説明し、その直後に「1,024 KB を超えるログを書き込んだ後にのみ」送ると記載しています。後者はサイズによる切替の説明です。収集対象を決める条件はファイルのローテーションであり、時間による切替条件も p. 1584 と p. 1587 に記載されています。サイズ上限を下げると切替頻度を上げて、ログをより頻繁に送れます。
- **Log Manager 2.3.0 以降**は、ローテーションを待たずに現在書き込み中のファイルも処理・送信します。原典では新しいログを 5 分以内に表示できると説明しています。既定では 5 分ごとに送信し、`periodicUploadIntervalSec` を短くするとより頻繁に送れます。[Log Manager の設定][log-manager-config]
- Greengrass と同じファイルシステムからはほぼリアルタイムで送信できます。リアルタイムの観測が必要な場合は、[ファイルシステムログ](#ファイルシステムログにアクセスする)を使います。

> **注記（pp. 1587–1588）** ログの書き込み先が別のファイルシステムの場合、Log Manager は 2.2.8 以前の、ローテーション済みファイルを処理する動作に戻ります。

- **クロックスキュー（p. 1588）**。Log Manager は CloudWatch Logs の API リクエストを標準の Signature Version 4（SigV4）で署名します。原典ではコアデバイスのシステム時刻のずれが 15 分を超えると CloudWatch Logs がリクエストを拒否するとしています。[Signature Version 4][sigv4]

## システムサービスログにアクセスする

印刷 [pp. 1588–1589][p1588]。Core ソフトウェアを[システムサービスとして構成][system-service]した場合は、起動失敗などの調査にサービスログを使用できます。

### CLI でサービスログを確認する

1. サービスログを確認します。

   Linux または Unix（systemd）。

   ```bash
   sudo journalctl -u greengrass.service
   ```

   Windows コマンドプロンプト（CMD）。

   ```bat
   type C:\greengrass\v2\logs\greengrass.wrapper.log
   ```

   PowerShell。

   ```powershell
   gc C:\greengrass\v2\logs\greengrass.wrapper.log
   ```

2. Windows の場合、Core ソフトウェアがサービスエラー用に作る別のファイルも確認します。

   Windows コマンドプロンプト（CMD）。

   ```bat
   type C:\greengrass\v2\logs\greengrass.err.log
   ```

   PowerShell。

   ```powershell
   gc C:\greengrass\v2\logs\greengrass.err.log
   ```

### Windows のイベントビューアーで確認する

1. **Event Viewer（イベントビューアー）**を開きます。
2. **Windows Logs（Windows ログ）**を選択して展開します。
3. **Application（アプリケーション）**を選択し、アプリケーションサービスのログを確認します。
4. **Source（ソース）**が `greengrass` のイベントを探して開きます。

## CloudWatch Logs へのログ記録を有効化する

印刷 [pp. 1589–1591][p1589]。Log Manager（`aws.greengrass.LogManager`）をコアデバイスへデプロイし、Core ソフトウェアログと、選択した Greengrass コンポーネントのログの送信をそれぞれ設定します。

> **注記（pp. 1589–1590）** コアデバイスの [IAM トークン交換ロール](../security/iam-token-exchange.md#コアデバイスの認可)に CloudWatch Logs への書き込み権限が必要です。原典は、自動リソースプロビジョニングで Core ソフトウェアをインストールした場合はこの権限が付与されると説明しています。下記のワイルドカードは原典の IAM ポリシー例です。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogStreams"
      ],
      "Effect": "Allow",
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

Core ソフトウェア（Nucleus とプラグイン）のログを送るには、Log Manager の `logsUploaderConfiguration.systemLogsConfiguration.uploadToCloudWatch` を有効にする設定更新を指定して[デプロイ][create-deploy]を作成します。印刷 [p. 1590][p1590] の例の値は文字列の `"true"` です。

```json
{
  "logsUploaderConfiguration": {
    "systemLogsConfiguration": {
      "uploadToCloudWatch": "true"
    }
  }
}
```

特定のジェネリックコンポーネントまたは Lambda コンポーネントのログを送るには、コンポーネントをログ設定に追加する設定更新を指定してデプロイを作成します。Log Manager が登録したコンポーネントのログを送ります。印刷 [p. 1590][p1590] の例では名前を `componentLogsConfigurationMap` のキーにし、個別の上書きは空のオブジェクトにしています。原典の日本語版にある「独自のログ」は、公開英語版では登録したコンポーネントのログを指します。

```json
{
  "logsUploaderConfiguration": {
    "componentLogsConfigurationMap": {
      "com.example.HelloWorld": {}
    }
  }
}
```

デプロイ時にはディスク容量上限と、送信したログファイルを端末から削除するかも指定できます。[AWS IoT Greengrass のログ記録を設定する](#aws-iot-greengrass-のログ記録を設定する)

## AWS IoT Greengrass のログ記録を設定する

印刷 [pp. 1591–1592][p1591]。Nucleus または Log Manager の設定更新を指定するデプロイで、次の順に挙げる項目を設定できます。

1. **CloudWatch Logs への書き込み**。遠隔のトラブルシューティング用に Core ソフトウェアとコンポーネントのログを送るには、[Log Manager をデプロイして構成](#cloudwatch-logs-へのログ記録を有効化する)します。
2. **アップロード後の削除**。端末のディスク使用量を減らすため、CloudWatch Logs へ書き込んだファイルを削除するかどうかを Log Manager の `deleteLogFileAfterCloudUpload` で指定します。Core ソフトウェアとコンポーネントの両方に指定できます。
3. **ディスク容量上限**。ログごとにローテーション済みファイルも含めた合計サイズを制限します。例えば、`greengrass.log` とそのローテーション済みファイルの合計に上限を設けます。Nucleus の `logging.totalLogsSizeKB` と Log Manager の `diskSpaceLimit` を参照してください。Log Manager 側の上限は Core ソフトウェアとコンポーネントの両方に指定できます。
4. **ファイルサイズ上限**。Nucleus の `logging.fileSizeKB` で 1 ファイルのサイズ上限を設定します。上限を超えると Core ソフトウェアが新しいファイルを作ります。ローテーション済みファイルだけを送る版では、上限を下げると送信頻度が上がります。Log Manager 2.3.0 以降はローテーションを待たずに処理して送ります。
5. **最小ログレベル**。Nucleus の `logging.level` はファイルに書き込むレベルの下限です。調査時に `DEBUG` を指定したり、端末のログ量を減らすため `ERROR` を指定したりできます。Log Manager の `minimumLogLevel` は CloudWatch Logs に送るログのレベルの下限です。ログ費用を抑えるために高いレベルを選べます。Core ソフトウェアとコンポーネントの両方に指定できます。
6. **アップロード対象を確認する間隔**。Log Manager の `periodicUploadIntervalSec` は新しいログを調べる間隔です。既定の 5 分より短くするとログを早く確認でき、長くするとログのバッチ処理でリクエスト数を減らし費用を抑えられます。
7. **ログ形式**。Nucleus の `logging.format` で、Core ソフトウェアが書き込む形式をテキストまたは JSON に設定します。人が読む場合はテキスト、アプリケーションで読み取り・解析する場合は JSON を選べます。
8. **ログフォルダ**。Nucleus の `logging.outputDirectory` で、`/greengrass/v2/logs` からコアデバイス上の別のフォルダへ変更できます。

> **原典の版表記（p. 1591）** ファイルサイズ上限の項目では、同梱版・公開日英版ともにローテーション済みファイルだけを送る版を `2.28` と記載しています。[送信条件と遅延](#送信条件と遅延)の原典 pp. 1587–1588 は `2.2.8` 以前と明記しています。版を判断するときは後者と [Log Manager の変更ログ][log-manager-changes]を参照します。

## A9E 向け設計補足

### ログの取得先と用途を比較する

| ログ | 取得先 | 設定箇所・適用条件 | 用途と原典 |
| --- | --- | --- | --- |
| Nucleus とプラグインのファイルログ | Greengrass ルート配下の `logs/greengrass.log`（既定配置。Linux の例は `/greengrass/v2/logs/greengrass.log`） | Nucleus の `logging` で出力先・形式・レベル・ファイルサイズ・合計容量を設定。原典のファイル参照には root 権限が必要 | デプロイやコンポーネントの異常、Nucleus とプラグインの動作を端末で確認（[pp. 1583–1585][p1583]、[1591–1592][p1591]） |
| ジェネリック／Lambda コンポーネントのファイルログ | 既定では同じディレクトリの `ComponentName.log` | コンポーネントの stdout／stderr が入力。Core がファイルをローテーションし、Log Manager でコンポーネントごとのディスク容量上限を設定できる | 特定コンポーネントの起動やアプリケーションエラーを端末で確認（[pp. 1583–1585][p1583]、[1591–1592][p1591]） |
| OS のシステムサービスログ | systemd の journal。Windows は wrapper／err ファイルとイベントビューアー | Core を OS のサービスとして起動している場合。端末のサービス登録と実際のログ出力先を確認 | Nucleus が十分に立ち上がる前の障害を調査（[pp. 1588–1589][p1588]） |
| CloudWatch Logs | コンソールまたは API。Nucleus とプラグインは `GreengrassSystemComponent` の `System`、対象コンポーネントは `UserComponent` のグループ | Log Manager のデプロイと送信対象の設定、トークン交換ロールの書き込み権限、AWS への疎通、端末の時刻同期。版とファイルシステムで送信対象・タイミングが異なる | 複数端末や遠隔の調査。端末上のサービスログは別途、その実行環境で確認（[pp. 1585–1592][p1585]） |

**関連する公開リファレンスの補足。** Log Manager は Nucleus と同一 JVM で動く Linux／Windows 対応のプラグインで、Log Manager 自身のログも Nucleus と同じファイルに出ます。CloudWatch Logs への接続先は `logs.region.amazonaws.com` の TCP 443 です。[Log Manager のタイプ・要件][log-manager]、[通信先とポート](../security/connectivity.md#基本操作のためのエンドポイント)

[p. 1590][p1590] のマップ形式は Log Manager 2.2.x 以降のリファレンスに対応します。2.0.x／2.1.x の例では配列の `componentLogsConfiguration` を使います。公開リファレンスでは `uploadToCloudWatch` と `deleteLogFileAfterCloudUpload` は既定で `false` です。`minimumLogLevel` の既定は `INFO` です。Core のシステムログでは Nucleus の `logging.format` を `JSON` にした場合に有効です。アプリケーションが独自に書くログファイルでは、そのログ自体が Log Manager のリファレンスで指定された JSON 形式に従う場合に有効です。Log Manager の `diskSpaceLimit` は `diskSpaceLimitUnit`（`KB`、`MB`、`GB`、既定は `KB`）で単位を指定します。Nucleus と Log Manager の両方で同じログの容量上限を設定した場合は小さい値を使います。独自ログファイルの Log Manager 側の容量上限はアップロード後に適用されるため、オフラインや送信失敗が続く間は容量を超える場合があります。送信側のチェック間隔と CloudWatch に表示されるまでの時間は、疎通・時刻・対象ファイルの条件も合わせて判断します。[Log Manager の設定][log-manager-config]

### 起動に失敗した A9E の初動（架空例）

1. 起動直後に Greengrass が利用できなくなったと仮定します。ABOS ホストに到達しない場合は、[シリアルコンソール](../../../a9e/os/serial-console.md)で起動ログを確認します。ホストが稼働していれば、まず実際の起動方式と、その方式が保持する起動時の標準出力・標準エラーを確認します。ABOS ホストの [`/var/log/messages`](../../../a9e/software/logging.md#ログの参照先) は、同時刻のホスト側の異常を確認する手掛かりです。Greengrass の起動メッセージがそこに記録されるかは出力経路の設定で決まります。
2. systemd サービスとして導入した環境ならサービスの journal を先に確認します（[pp. 1588–1589][p1588]）。ABOS ホストの製品マニュアル上のサービス管理は OpenRC です。コンテナ運用の場合はコンテナを起動する側のログと、そのコンテナで設定したログ出力を調べます。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md#nucleus-の種類別の対照表)、[ABOS のコンテナログ](../../../a9e/software/logging.md#コンテナのログを保存する)
3. Nucleus がファイルを出力していれば、その実行環境の `greengrass.log` を同じ時刻で照合します。Nucleus の起動後に特定のコンポーネントだけ失敗していれば、その `ComponentName.log` の stdout／stderr も確認します（[pp. 1583–1585][p1583]）。Log Manager が同じ JVM で動く構成では、Core 自体が起動できなかったときの初動を CloudWatch の着信に依存させません。

ABOS での Greengrass 採用ランタイム・版、ホスト／コンテナの配置と実行方式、実際のサービス名、出力先、Greengrass ルートとログディレクトリ、マウント、参照権限は未確認です。`journalctl` は systemd 向けの原典例です。[サービス起動と設定の永続化](../core-device/service-and-persistence.md)

### 稼働後に継続収集する A9E（架空例）

Java 版 Nucleus と互換性のある Log Manager を導入し、同じファイルシステムでログを書ける構成を仮定します。遠隔で定期的に確認するため、Nucleus とプラグインを含む `System` と、選定したアプリケーションコンポーネントのログを CloudWatch Logs へ送る組み合わせです（[pp. 1585–1591][p1585]）。モノ名と日付でストリームを選び、調べる端末のイベント時刻を照合します。

現地では初動用のホスト／起動環境ログと、Greengrass の Nucleus・コンポーネントのローカルログも確認できるようにします。例ではアップロード後削除を無効にして容量によるローテーションと古いログの削除を使います。CloudWatch にログが見つからなければ、同じ時刻のローカルログと照合し、送信対象、Log Manager の版、保存先ファイルシステム、アップロード間隔、トークン交換ロール、接続先と時刻同期を確認します。古い版や別ファイルシステムではローテーション前のログが見えないことがあります（[pp. 1584–1588][p1584]、[1591–1592][p1591]）。

この例で必要な ABOS 側の保存先・実際のファイルシステムとマウント、オフライン時の保持期間、利用可能容量、再起動・OS 更新をまたぐ永続化、CloudWatch 側の保持期間と運用権限は未確認です。端末上のローテーション・削除とクラウド側の保持は個別に決めます。[A9E のログと保持先](../../../a9e/software/logging.md)、[ABOS の永続化](../../../a9e/os/persistence.md)、[A9E の時刻同期](../../../a9e/os/time-sync.md)

```mermaid
flowchart TD
    Start["A9E のログを確認"] --> Running{"Nucleus は稼働中か"}
    Running -->|いいえ| Boot["起動方式に対応するサービス・起動環境ログ"]
    Boot --> Existing["出力済みの greengrass.log があれば照合"]
    Running -->|はい| Local["greengrass.log と対象コンポーネントのファイルログ"]
    Local --> Remote{"遠隔の継続収集が必要か"}
    Remote -->|いいえ| Inspect["端末上で確認"]
    Remote -->|はい| Upload["Log Manager と送信対象を設定"]
    Upload --> Conditions["版、保存先、権限、疎通、時刻を確認"]
    Conditions --> Cloud["CloudWatch Logs のグループ／ストリームを確認"]
```

*A9E 向け補足図　起動時と稼働後のログ確認。判断の根拠は原典の印刷 pp. 1583–1592。*

[分類別目次](../README.md#運用保守) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

[pdf]: ../../../../greengrass-v2-developer-guide.pdf#page=1606
[p1582]: ../../../../greengrass-v2-developer-guide.pdf#page=1606
[p1583]: ../../../../greengrass-v2-developer-guide.pdf#page=1607
[p1584]: ../../../../greengrass-v2-developer-guide.pdf#page=1608
[p1585]: ../../../../greengrass-v2-developer-guide.pdf#page=1609
[p1586]: ../../../../greengrass-v2-developer-guide.pdf#page=1610
[p1588]: ../../../../greengrass-v2-developer-guide.pdf#page=1612
[p1589]: ../../../../greengrass-v2-developer-guide.pdf#page=1613
[p1590]: ../../../../greengrass-v2-developer-guide.pdf#page=1614
[p1591]: ../../../../greengrass-v2-developer-guide.pdf#page=1615
[p1593]: ../../../../greengrass-v2-developer-guide.pdf#page=1617
[monitor-ja]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/monitor-logs.html
[monitor-en]: https://docs.aws.amazon.com/greengrass/v2/developerguide/monitor-logs.html
[terms]: https://aws.amazon.com/terms/
[cc]: https://creativecommons.org/licenses/by-sa/4.0/
[mit]: https://spdx.org/licenses/MIT-0.html
[cloudtrail]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/monitor-logs.html#cloudtrail-integration
[component-types]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/develop-greengrass-components.html#component-types
[gg-cli]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/gg-cli.html
[gg-logs]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/gg-cli-logs.html
[nucleus-logging]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/greengrass-nucleus-component.html#greengrass-nucleus-component-configuration-logging
[log-manager]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/log-manager-component.html
[log-manager-config]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/log-manager-component.html#log-manager-component-configuration
[log-manager-changes]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/log-manager-component.html#log-manager-component-changelog
[sigv4]: https://docs.aws.amazon.com/general/latest/gr/signature-version-4.html
[system-service]: ../core-device/service-and-persistence.md#greengrass-nucleus-をシステムサービスとして設定する
[create-deploy]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/create-deployments.html
