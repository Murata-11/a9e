# データのバッファリングと Stream Manager

原典は AWS『AWS IoT Greengrass デベロッパーガイド、バージョン 2』同梱日本語版です。「Greengrass コアデバイスでのデータストリームの管理」は印刷 p. 2014 から始まります。以下の PDF 通し番号はファイルの先頭を 1 として数えた値です（印刷ページ + 24）。

| 収録した原典節 | 印刷ページ | PDF 通し番号 |
| --- | --- | --- |
| 章の導入、ストリーム管理ワークフロー、要件、データセキュリティ、関連情報 | 2014–2018 前半 | [2038–2042](../../../../greengrass-v2-developer-guide.pdf#page=2038) |
| AWS IoT Greengrass ストリームマネージャーを設定する | 2018 後半–2022 冒頭の関連情報まで | [2042–2046](../../../../greengrass-v2-developer-guide.pdf#page=2042) |
| ストリームを操作するために StreamManagerClient を使用する › 導入・メッセージストリームの作成 | 2037 後半の節見出しから–2042 | [2061–2066](../../../../greengrass-v2-developer-guide.pdf#page=2061) |
| 同 › メッセージストリームの更新（ストリーム更新の制約を含む） | 2055 後半の節見出しから–2059 | [2079–2083](../../../../greengrass-v2-developer-guide.pdf#page=2079) |
| サポートされている AWS クラウド送信先のエクスポート設定 | 2061 末尾の節見出しから–2077 の Node.js SDK 参照まで | [2085–2101](../../../../greengrass-v2-developer-guide.pdf#page=2085) |

カスタムコンポーネント作成（p. 2022 の同名見出しから p. 2037 の操作節の直前まで）、個別 SDK 操作のうち追加・読み取り・一覧・説明（pp. 2043–2055 の更新見出し直前）、削除と SDK 操作節の関連情報（pp. 2060–2061 のエクスポート設定見出し直前）は、原典参照先として示します。p. 2078（PDF 2102）からは機械学習推論の別章です。

原典 © 2026 Amazon Web Services, Inc. and/or its affiliates. [AWS Site Terms](https://aws.amazon.com/terms/) に従い、AWS 文書由来の本文・図の改編は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)、原典由来のコマンド・設定・コードは [MIT-0](https://spdx.org/licenses/MIT-0.html) です。紙面の折り返し・改ページ・語順を整え、表・注記・参照を Markdown 化し、オブジェクトモデル図を Mermaid 化しました。コードの差分は[原典例の編集記録](#原典例の編集記録)に示します。

[A9E向け設計補足](#a9e向け設計補足) ｜ [分類別目次](../README.md) ｜ [原典索引](../guide-index.md) ｜ [共通用語辞書](../../../glossary.md#aws-iot-greengrass-v2)

## Greengrass コアデバイスでのデータストリームの管理

印刷 [pp. 2014–2015（PDF 2038–2039）](../../../../greengrass-v2-developer-guide.pdf#page=2038) ｜ [AWS 公開版][manage]

AWS IoT Greengrass のストリームマネージャーは、大量の IoT データを AWS クラウドへ転送する効率と信頼性を向上させます。機械学習（ML）推論などのエッジシナリオと統合でき、コアでストリームを処理・分析した後、AWS クラウドやローカルストレージの送信先にデータを渡せます。

カスタムコンポーネントは共通のインターフェースを使って大量のストリームとローカルデータ保持ポリシーを扱えます。独自のストリーム管理機能を構築する必要はありません。ストレージの種類、サイズ、データ保持のポリシーをストリームごとに定義し、処理やエクスポートの方法を制御します。

接続が断続的な環境や、接続に制約のある環境で動作します。帯域幅、タイムアウト時の動作、接続時と切断時のデータの取り扱いを定義できます。優先度を付けると、コアは重要なストリームを先に AWS クラウドへエクスポートします。

ストレージや、その後の処理・分析のため、以下の AWS クラウドの送信先にデータを自動エクスポートできます。

- [Amazon Kinesis Data Streams のストリーム][kinesis]。大量のデータを集約し、データウェアハウスや MapReduce クラスターにロードします。
- [AWS IoT SiteWise のアセットプロパティ][sitewise]。大規模な産業機器のデータを収集、整理、分析します。
- [Amazon Simple Storage Service（Amazon S3）のオブジェクト][s3]。大量のデータを保存・取得します。

> **AWS IoT Analytics 廃止（p. 2015）**
>
> 2025 年 12 月 15 日に AWS IoT Analytics は廃止されました。チャネルへのエクスポートは機能しません。継続的に試行が失敗するのを防ぐため、`IoTAnalyticsConfig` を設定済みのストリームを削除します。設定だけを除去する手順は [AWS IoT Analytics チャネル（中止）](#aws-iot-analytics-チャネル中止)を参照してください。

### ストリーム管理ワークフロー

印刷 [p. 2015（PDF 2039）](../../../../greengrass-v2-developer-guide.pdf#page=2039)

IoT アプリケーションはストリームマネージャー SDK を使ってストリームマネージャーと通信します。たとえばコア上のコンポーネントが時系列の温度や圧力のデータを受け取り、フィルタリングや圧縮を行い、SDK でストリームに書き込みます。ストリームマネージャーはストリームのポリシーに従って AWS クラウドへ自動エクスポートできます。コンポーネントがローカルデータベースやストレージリポジトリへ直接送る方法もあります。

複数のカスタムコンポーネントがストリームを読み書きし、コアでフィルタリング、集約、分析を行えます。AWS クラウドやローカル宛先への転送前に、ローカルイベントへすばやく応答したり、有用な情報を抽出したりできます。

まずコアにストリームマネージャーコンポーネントをデプロイします。コンポーネントパラメータを指定し、業務上の要件と環境制約に合わせて、コア上の全ストリームの保存・処理・エクスポート方法を定めます。次に IoT アプリケーションを作成・デプロイします。通常は、SDK の `StreamManagerClient` でストリームを作成・操作するカスタムコンポーネントです。ストリーム作成時に、送信先、優先度、永続性などのポリシーを個別に指定できます。

### 要件

印刷 [p. 2016（PDF 2040）](../../../../greengrass-v2-developer-guide.pdf#page=2040)

- AWS IoT Greengrass Core ソフトウェアに加え、70 MB 以上の RAM が必要です。合計メモリ要件はワークロードで変わります。
- コンポーネントはストリームマネージャー SDK を使います。[Java][sdk-java]、[Node.js][sdk-js]、[Python][sdk-py] のいずれも v1.1.0 以降です。
- コンポーネントのレシピの依存関係に `aws.greengrass.StreamManager` を指定します。

  > **注記**
  > クラウドへデータをエクスポートする構成では、ストリームマネージャー v2.0.7 から v2.0.8～v2.0.11 へのアップグレードはできません。初めてデプロイする場合は最新版のデプロイが強く推奨されます。

- クラウド送信先を定義する場合は、対象リソースを作成して [Greengrass デバイスのトークン交換ロール](../security/iam-token-exchange.md)にアクセス許可を付与します。送信先ごとの要件は [Analytics（中止）](#aws-iot-analytics-チャネル中止)、[Kinesis](#amazon-kinesis-data-streams)、[SiteWise](#aws-iot-sitewise-アセットプロパティ)、[S3](#amazon-s3-オブジェクト)に記載します。AWS クラウドリソースの維持は利用者の責任です。

### データセキュリティ

印刷 [pp. 2017–2018 前半（PDF 2041–2042）](../../../../greengrass-v2-developer-guide.pdf#page=2041)

#### ローカルデータセキュリティ

AWS IoT Greengrass は、コアのローカルコンポーネント間で保管中および転送中のストリームデータを暗号化しません。

- **保管時**。ストリームデータはローカルのストレージディレクトリに保存されます。保護はファイルアクセス権限とフルディスク暗号化（有効な場合）に依存します。省略可能な `STREAM_MANAGER_STORE_ROOT_DIR` でディレクトリを指定できます。ディレクトリを変更しても、Greengrass は以前のディレクトリとその中身を削除しません。
- **ローカル転送時**。データソース、Greengrass コンポーネント、SDK、ストリームマネージャーの間で転送されるデータは暗号化されません。
- **AWS クラウドへの転送時**。エクスポートに標準の AWS サービスクライアント暗号化（TLS）が使われます。

#### クライアント承認

クライアントはストリームマネージャー SDK を使います。認証の要否はデプロイ時の `STREAM_MANAGER_AUTHENTICATE_CLIENT` で設定できます。業務要件がある場合に限り認証を無効にします。

| | 有効 | 無効 |
| --- | --- | --- |
| パラメータ値 | `true`（デフォルトおよび推奨） | `false` |
| 許可されるクライアント | コアデバイスの Greengrass コンポーネント | コアデバイスの Greengrass コンポーネント<br>Greengrass コアデバイスで実行されているその他のプロセス |

p. 2018 の関連情報は [設定](#aws-iot-greengrass-ストリームマネージャーを設定する)、[StreamManagerClient](#ストリームを操作するために-streammanagerclient-を使用する)、[エクスポート設定](#サポートされている-aws-クラウド送信先のエクスポート設定)です。

## AWS IoT Greengrass ストリームマネージャーを設定する

印刷 [pp. 2018 後半–2022 冒頭（PDF 2042–2046）](../../../../greengrass-v2-developer-guide.pdf#page=2042) ｜ [AWS 公開版][configure]

ストリームマネージャーはコアで IoT データを保存、処理、エクスポートします。ランタイム設定はコア上の全ストリームに適用されます。Greengrass コンソールまたは API でコンポーネントをデプロイする際に設定でき、デプロイ完了後に変更が有効になります。

### ストリームマネージャーのパラメータ

すべて省略可能です。パラメータの順序と名称は原典に対応します。

1. **Storage directory（ストレージディレクトリ）**（pp. 2018–2019）。`STREAM_MANAGER_STORE_ROOT_DIR`。ストリームの保存先となるローカルフォルダの絶対パスです。先頭が `/` の既存フォルダ（例 `/data`）を指定し、コンポーネントの実行ユーザーに読み取り・書き込みを許可します。既定のシステムユーザー `ggc_user` 用の設定例は以下のとおりです。[ローカルデータセキュリティ](#ローカルデータセキュリティ)も参照してください。既定のパスは `/greengrass/v2/work/aws.greengrass.StreamManager` です。

   ```sh
   sudo mkdir /var/greengrass/streams
   sudo chown ggc_user /var/greengrass/streams
   sudo chmod 700 /var/greengrass/streams
   ```

2. **Server port**（p. 2019）。`STREAM_MANAGER_SERVER_PORT`。ストリームマネージャーと通信するローカルポートです。既定は `8088` で、`0` なら利用可能なポートをランダムに選びます。
3. **クライアントを認証する**（pp. 2019–2020）。`STREAM_MANAGER_AUTHENTICATE_CLIENT`。SDK がすべてのやり取りを制御し、この設定で SDK を呼び出してストリームを操作できるクライアントを決めます。[クライアント承認](#クライアント承認)を参照してください。
   - `true`（既定・推奨）。Greengrass コンポーネントのみ許可します。SDK は Greengrass Core の内部プロトコルでコンポーネントを認証します。
   - `false`。コアで動くすべてのプロセスを許可します。業務上必要なときだけ使います。たとえば非コンポーネントプロセスからストリームマネージャーへ直接接続する必要がある場合です。
4. **最大帯域幅**（p. 2020）。`STREAM_MANAGER_EXPORTER_MAX_BANDWIDTH`。エクスポートに使える平均最大帯域幅をキロビット/秒で指定します。既定では利用可能な帯域幅を無制限に使います。
5. **スレッドプールサイズ**（p. 2020）。`STREAM_MANAGER_EXPORTER_THREAD_POOL_SIZE`。エクスポートに使えるアクティブなスレッドの最大数で、既定は `5` です。ハードウェア、ストリームの量、エクスポート予定のストリーム数で適値が変わります。遅い場合はハードウェアと業務要件に合わせて調整します。CPU とメモリが制約となるため、まずプロセッサのコア数と同じ値を試します。機器が支えられるサイズを超えないようにし、リソースに制約のある機器ではエクスポートストリーム数を抑えます。
6. **Kinesis 呼び出し間の遅延**（p. 2020）。`STREAM_MANAGER_EXPORTER_KINESIS_INTER_CALL_DELAY_MS`。Kinesis Data Streams への連続リクエストの待ち時間をミリ秒で指定します。既定は `1000`（1 秒）。トークン交換ロールに `kinesis:ListShards` がないなど、シャード構成を判別できない場合だけ適用されます。判別できる場合はシャードに合わせたペース調整が働きます。フォールバックの遅延を無効にするには `0` を指定します。
7. **JVM の引数**（pp. 2020–2021）。`JVM_ARGS`。起動時に渡す JVM 引数で、複数の引数は空白で区切ります。JVM の既定設定を上書きする必要がある場合だけ使います。多数のストリームをエクスポートする際にヒープを大きくする例が挙げられています。
8. **ログ記録レベル**（p. 2021）。`LOG_LEVEL`。レベル順に `TRACE`、`DEBUG`、`INFO`、`WARN`、`ERROR`。既定は `INFO`。
9. **マルチパートアップロードの最小サイズ**（p. 2021）。`STREAM_MANAGER_EXPORTER_S3_DESTINATION_MULTIPART_UPLOAD_MIN_PART_SIZE_BYTES`。S3 マルチパートアップロードのパート最小サイズ（バイト）です。この設定と入力ファイルサイズから、マルチパート PUT リクエストのデータの分け方を決めます。既定は 5,242,880 バイト（原典の表記は 5 MB、換算すると 5 MiB）です。

   > **注記**
   > シングルかマルチパートかはストリームの `sizeThresholdForMultipartUploadBytes` に従って決まります。カスタムコンポーネントが S3 向けのストリーム作成時にしきい値を指定できます。既定は原典表記で 5 MB です。

p. 2022 冒頭の関連情報は [章の導入](#greengrass-コアデバイスでのデータストリームの管理)、[StreamManagerClient](#ストリームを操作するために-streammanagerclient-を使用する)、[エクスポート設定](#サポートされている-aws-クラウド送信先のエクスポート設定)です。

## ストリームを操作するために StreamManagerClient を使用する

印刷 [pp. 2037 後半–2038（PDF 2061–2062）](../../../../greengrass-v2-developer-guide.pdf#page=2061) ｜ [AWS 公開版][work]

コア上のカスタムコンポーネントは SDK の `StreamManagerClient` でストリームを作成・操作します。作成時に AWS クラウド送信先、優先度などのエクスポートポリシーと保持ポリシーを定めます。コンポーネントがデータを追加し、送信先が定義されていればストリームマネージャーが自動でエクスポートします。

> **注記**
>
> 通常はカスタム Greengrass コンポーネントがクライアントです。業務上必要な場合は、コア上の非コンポーネントプロセス（例 Docker コンテナ）も接続できます。[クライアント承認](#クライアント承認)を参照してください。

原典の各例は操作方法を示します。引数と実装の詳細は SDK リファレンスを参照してください。Lambda 関数では `StreamManagerClient` をハンドラの外で生成します。ハンドラ内で生成すると、呼び出しのたびにクライアントと接続が作られます。

> **注記**
>
> ハンドラ内で生成する場合は、処理が終わった後で `close()` を明示的に呼びます。呼ばなければクライアントは接続を維持し、スクリプトの終了まで別スレッドを実行します。

操作は原典順に [作成](#メッセージストリームの作成)、[追加（p. 2043）](../../../../greengrass-v2-developer-guide.pdf#page=2067)、[読み取り（p. 2049）](../../../../greengrass-v2-developer-guide.pdf#page=2073)、[一覧（p. 2052）](../../../../greengrass-v2-developer-guide.pdf#page=2076)、[説明（p. 2053）](../../../../greengrass-v2-developer-guide.pdf#page=2077)、[更新](#メッセージストリームの更新)、[削除（p. 2060）](../../../../greengrass-v2-developer-guide.pdf#page=2084)です。

### メッセージストリームの作成

印刷 [pp. 2039–2042（PDF 2063–2066）](../../../../greengrass-v2-developer-guide.pdf#page=2063)

ストリームの作成操作に `MessageStreamDefinition` を渡します。このオブジェクトには一意の名前と、最大ストリームサイズ到達時の新しいデータの扱いを指定します。ほかのプロパティには `ExportDefinition`、`StrategyOnFull`、`Persistence` などのデータ型を使います。

- 自動エクスポート先は Kinesis Data Streams、AWS IoT SiteWise、Amazon S3 です。[エクスポート設定](#サポートされている-aws-クラウド送信先のエクスポート設定)を参照してください。

  > **AWS IoT Analytics 廃止（p. 2039）**
  > 2025 年 12 月 15 日に廃止され、サポート対象から外れました。`IoTAnalyticsConfig` を設定済みのストリームは、継続的なエクスポート失敗を防ぐために削除します。[既存のエクスポート設定の除去](#aws-iot-analytics-チャネル中止)も参照してください。

- エクスポートの優先度が高いストリームが、低いストリームより先にエクスポートされます。
- Kinesis Data Streams と AWS IoT SiteWise では、最大バッチサイズかバッチ間隔のどちらかを満たすとエクスポートします。
- 有効期限（TTL）はストリームデータを処理できることを保証する時間です。その期間内にデータを消費できることを確認します。TTL は削除時刻を指定する設定ではなく、期限直後に削除されない場合があります。
- ストリームの永続性は、コア再起動後も保持するファイルシステムか、メモリかを選択します。
- 開始シーケンス番号は、エクスポートを開始するメッセージを指定します。

`MessageStreamDefinition` の SDK リファレンスは [Java][definition-java]、[Node.js][definition-js]、[Python][definition-py] を参照してください。

> **注記（p. 2040）**
>
> `StreamManagerClient` には HTTP サーバーを宛先にする設定もあります。テスト専用で、本番環境での使用は安定しておらずサポート対象外です。

ストリーム作成後は、コンポーネントがメッセージを追加してエクスポートへ渡し、ローカル処理用に読み取れます。ストリーム数はハードウェアの能力と業務要件によります。たとえば、Kinesis データストリームや S3 送信先ごとに作成できます。1 ストリームには複数の宛先も定義できます。ストリームはそのライフタイムにわたって耐久性を持ちます。

**要件**。最小 SDK バージョンは Python、Java、Node.js ともに 1.1.0 です。

**例（pp. 2040–2042）**。`StreamName` を作成し、ストリームプロパティと下位のデータ型を定義する原典例です。宛先設定は[エクスポート設定](#サポートされている-aws-クラウド送信先のエクスポート設定)を参照してください。

**Python**

```python
client = StreamManagerClient()

try:
    client.create_message_stream(MessageStreamDefinition(
        name="StreamName",    # Required.
        max_size=268435456,    # Default is 256 MB.
        stream_segment_size=16777216,    # Default is 16 MB.
        time_to_live_millis=None,    # By default, no TTL is enabled.
        strategy_on_full=StrategyOnFull.OverwriteOldestData,    # Required.
        persistence=Persistence.File,    # Default is File.
        flush_on_write=False,    # Default is false.
        export_definition=ExportDefinition(    # Optional. Choose where/how the stream is exported to the AWS ####.
            kinesis=None,
            iot_analytics=None,
            iot_sitewise=None,
            s3_task_executor=None
        )
    ))
except StreamManagerException:
    pass
    # Properly handle errors.
except ConnectionError or asyncio.TimeoutError:
    pass
    # Properly handle errors.
```

[create_message_stream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.streammanagerclient.html#stream_manager.streammanagerclient.StreamManagerClient.create_message_stream) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.MessageStreamDefinition)

**Java**

```java
try (final StreamManagerClient client = StreamManagerClientFactory.standard().build()) {
    client.createMessageStream(
            new MessageStreamDefinition()
                    .withName("StreamName") // Required.
                    .withMaxSize(268435456L)    // Default is 256 MB.
                    .withStreamSegmentSize(16777216L)    // Default is 16 MB.
                    .withTimeToLiveMillis(null)    // By default, no TTL is enabled.
                    .withStrategyOnFull(StrategyOnFull.OverwriteOldestData)    // Required.
                    .withPersistence(Persistence.File)    // Default is File.
                    .withFlushOnWrite(false)    // Default is false.
                    .withExportDefinition(    // Optional. Choose where/how the stream is exported to the AWS ####.
                            new ExportDefinition()
                                    .withKinesis(null)
                                    .withIotAnalytics(null)
                                    .withIotSitewise(null)
                                    .withS3(null)
                    )

    );
} catch (StreamManagerException e) {
    // Properly handle exception.
}
```

[createMessageStream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/client/StreamManagerClient.html#createMessageStream-com.amazonaws.greengrass.streammanager.model.MessageStreamDefinition-) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/MessageStreamDefinition.html)

**Node.js**

```javascript
const client = new StreamManagerClient();
client.onConnected(async () => {
  try {
    await client.createMessageStream(
      new MessageStreamDefinition()
        .withName("StreamName") // Required.
        .withMaxSize(268435456)  // Default is 256 MB.
        .withStreamSegmentSize(16777216)  // Default is 16 MB.
        .withTimeToLiveMillis(null)  // By default, no TTL is enabled.
        .withStrategyOnFull(StrategyOnFull.OverwriteOldestData)  // Required.
        .withPersistence(Persistence.File)  // Default is File.
        .withFlushOnWrite(false)  // Default is false.
        .withExportDefinition(  // Optional. Choose where/how the stream is exported to the AWS ####.
          new ExportDefinition()
            .withKinesis(null)
            .withIotAnalytics(null)
            .withIotSiteWise(null)
            .withS3(null)
        )
    );
  } catch (e) {
    // Properly handle errors.
  }
});
client.onError((err) => {
  // Properly handle connection errors.
  // This is called only when the connection to the StreamManager server fails.
});
```

[createMessageStream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.StreamManagerClient.html#createMessageStream) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.MessageStreamDefinition.html)

### メッセージストリームの更新

印刷 [pp. 2055 後半–2059（PDF 2079–2083）](../../../../greengrass-v2-developer-guide.pdf#page=2079)

既存ストリームのプロパティを更新できます。原典の例は、クラウド送信先の追加、最大サイズの増加によるエクスポートや保持方法の変更、エクスポートの一時停止と再開です。サイズと満杯時の設定の組み合わせにより処理前のデータが破棄または拒否される場合があります。長時間のエクスポート中にアップロード量を抑えるのは、一時停止と再開の用途の一例です。

1. [ストリームの概要を取得します（p. 2053）](../../../../greengrass-v2-developer-guide.pdf#page=2077)。
2. `MessageStreamDefinition` と下位オブジェクトで対象のプロパティを更新します。
3. 更新済みの完全な `MessageStreamDefinition` を渡します。定義しなかったプロパティは既定値に戻ります。エクスポートを始めるメッセージのシーケンス番号を指定できます。

**要件**。最小 SDK バージョンは Python、Java、Node.js ともに 1.1.0 です。

**例（pp. 2056–2058）**。Kinesis Data Streams 宛ての `StreamName` の設定を更新する原典例です。例にある `Persistence.Memory` への指定は、既存値を変更できることを示すものではありません。適用条件は直後の制約を参照してください。

**Python**

```python
client = StreamManagerClient()

try:
    message_stream_info = client.describe_message_stream(STREAM_NAME)
    message_stream_info.definition.max_size=536870912
    message_stream_info.definition.stream_segment_size=33554432
    message_stream_info.definition.time_to_live_millis=3600000
    message_stream_info.definition.strategy_on_full=StrategyOnFull.RejectNewData
    message_stream_info.definition.persistence=Persistence.Memory
    message_stream_info.definition.flush_on_write=False
    message_stream_info.definition.export_definition.kinesis = [
        KinesisConfig(
            # Updating Export definition to add a Kinesis Stream configuration.
            identifier=str(uuid.uuid4()), kinesis_stream_name=str(uuid.uuid4()))
    ]
    client.update_message_stream(message_stream_info.definition)
except StreamManagerException:
    pass
    # Properly handle errors.
except ConnectionError or asyncio.TimeoutError:
    pass
    # Properly handle errors.
```

[update_message_stream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.streammanagerclient.html#stream_manager.streammanagerclient.StreamManagerClient.update_message_stream) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.MessageStreamDefinition)

**Java**

```java
try (final StreamManagerClient client = GreengrassClientBuilder.streamManagerClient().build()) {
    MessageStreamInfo messageStreamInfo = client.describeMessageStream(STREAM_NAME);
    // Update the message stream with new values.
    client.updateMessageStream(
        messageStreamInfo.getDefinition()
            .withStrategyOnFull(StrategyOnFull.RejectNewData) // Required. Updating Strategy on full to reject new data.
            // Max Size update should be greater than initial Max Size defined in Create Message Stream request
            .withMaxSize(536870912L) // Update Max Size to 512 MB.
            .withStreamSegmentSize(33554432L) // Update Segment Size to 32 MB.
            .withFlushOnWrite(true) // Update flush on write to true.
            .withPersistence(Persistence.Memory) // Update the persistence to Memory.
            .withTimeToLiveMillis(3600000L)    // Update TTL to 1 hour.
            .withExportDefinition(
                // Optional. Choose where/how the stream is exported to the AWS ####.
                messageStreamInfo.getDefinition().getExportDefinition()
                    // Updating Export definition to add a Kinesis Stream configuration.
                    .withKinesis(new ArrayList<KinesisConfig>() {{
                        add(new KinesisConfig()
                            .withIdentifier(EXPORT_IDENTIFIER)
                            .withKinesisStreamName("test"));
                    }})
            )
    );
} catch (StreamManagerException e) {
    // Properly handle exception.
}
```

[updateMessageStream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/client/StreamManagerClient.html#updateMessageStream-com.amazonaws.greengrass.streammanager.model.MessageStreamDefinition-) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/MessageStreamDefinition.html)

**Node.js**

```javascript
const client = new StreamManagerClient();
client.onConnected(async () => {
    try {
        const messageStreamInfo = await client.describeMessageStream(STREAM_NAME);
        await client.updateMessageStream(
            messageStreamInfo.definition
                // Max Size update should be greater than initial Max Size defined in Create Message Stream request
                .withMaxSize(536870912)    // Default is 256 MB. Updating Max Size to 512 MB.
                .withStreamSegmentSize(33554432)    // Default is 16 MB. Updating Segment Size to 32 MB.
                .withTimeToLiveMillis(3600000)    // By default, no TTL is enabled. Update TTL to 1 hour.
                .withStrategyOnFull(StrategyOnFull.RejectNewData)    // Required. Updating Strategy on full to reject new data.
                .withPersistence(Persistence.Memory)    // Default is File. Update the persistence to Memory
                .withFlushOnWrite(true)    // Default is false. Updating to true.
                .withExportDefinition(
                    // Optional. Choose where/how the stream is exported to the AWS ####.
                    messageStreamInfo.definition.exportDefinition
                        // Updating Export definition to add a Kinesis Stream configuration.
                        .withKinesis([new KinesisConfig().withIdentifier(uuidv4()).withKinesisStreamName(uuidv4())])
                )
        );
    } catch (e) {
        // Properly handle errors.
    }
});
client.onError((err) => {
    // Properly handle connection errors.
    // This is called only when the connection to the StreamManager server fails.
});
```

[updateMessageStream](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.StreamManagerClient.html#updateMessageStream) ｜ [MessageStreamDefinition](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.MessageStreamDefinition.html)

#### ストリーム更新の制約

印刷 [p. 2059（PDF 2083）](../../../../greengrass-v2-developer-guide.pdf#page=2083)

以下で適用時点を記したものを除き、更新は直ちに有効になります。

- 永続性の変更にはストリームを削除し、新しいポリシーで再作成する必要があります。原典の「メッセージストリームの削除」[p. 2060（PDF 2084）](../../../../greengrass-v2-developer-guide.pdf#page=2084)では、削除するとストリーム内のデータがすべてディスクから削除されると説明しています。
- 最大サイズを変更するには、新しい値が現在のストリームサイズ以上かつセグメントサイズ以上である必要があります。現在のサイズは describe が返す `MessageStreamInfo` のストレージ状態で確認します。
- セグメントサイズは最大ストリームサイズ未満の値に更新でき、新しいセグメントに適用されます。
- TTL の変更は新しい追加操作に適用されます。TTL を短縮すると、期限を超えた既存セグメントが削除されることがあります。
- 満杯時の戦略の変更は新しい追加操作に適用されます。最古のデータを上書きする設定にすると、既存セグメントも上書きされることがあります。
- 書き込み時のフラッシュの変更は新しいメッセージに適用されます。
- エクスポート設定の更新は新しいエクスポートに適用されます。保持するサポート対象の設定をすべて更新リクエストに含めます。含めなかった設定は削除されます。
  - 更新する設定には対象の識別子を指定します。
  - 追加する設定には新しい一意の識別子を指定します。
  - 削除する設定は省略します。
- 開始シーケンス番号の更新では、最後のシーケンス番号より小さい値を指定します。最後のシーケンス番号は describe が返す `MessageStreamInfo` のストレージ状態で確認します。

## サポートされている AWS クラウド送信先のエクスポート設定

印刷 [pp. 2061 末尾–2077（PDF 2085–2101）](../../../../greengrass-v2-developer-guide.pdf#page=2085) ｜ [AWS 公開版][export]

コンポーネントは SDK の `StreamManagerClient` でストリームを作成または更新するときに `MessageStreamDefinition` を渡します。その `ExportDefinition` オブジェクトは、ストリームのエクスポート先と方法を定義します。

```mermaid
flowchart LR
    Stream["<b>MessageStreamDefinition</b><br/>name<br/>maximum stream size<br/>stream segment size<br/>time to live (TTL)<br/>flush on write<br/>persistence<br/>strategy on full<br/>export definition"]
    Definition["<b>ExportDefinition</b><br/>IoT Analytics configs<br/>Kinesis configs<br/>IoT SiteWise configs<br/>S3 configs"]
    Stream -->|persistence| Persistence["Persistence"]
    Stream -->|strategy on full| StrategyOnFull["StrategyOnFull"]
    Stream -->|export definition| Definition
    Definition -->|"IoT Analytics configs · list of"| AnalyticsConfig["IoTAnalyticsConfig"]
    Definition -->|"Kinesis configs · list of"| KinesisConfig["KinesisConfig"]
    Definition -->|"IoT SiteWise configs · list of"| SiteWiseConfig["IoTSiteWiseConfig"]
    Definition -->|"S3 configs · list of"| S3Config["S3ExportTaskExecutorConfig"]
```

原典図「ExportDefinition プロパティタイプのオブジェクトモデル図」（公開版の代替テキスト。PDF 紙面に図番号・図題なし）、印刷 [p. 2062（PDF 2086）](../../../../greengrass-v2-developer-guide.pdf#page=2086)。各フィールドと参照先、4 本の `list of` 矢印を再現しました。図中の `IoTAnalyticsConfig` の現行の扱いは直後の廃止節を参照してください。収録範囲の紙面で確認できた原典図はこの 1 点です。

1 ストリームに 0 件、1 件または複数のエクスポートを定義できます。同種の宛先も複数指定でき、原典例は 2 つの Kinesis データストリームと 1 つの S3 送信先です。エクスポートが失敗すると、最大 5 分間隔で AWS クラウドへのエクスポートを継続的に再試行します。再試行回数に上限はありません。

> **注記（p. 2062）**
>
> `StreamManagerClient` の HTTP サーバー宛てエクスポートはテスト専用です。本番環境での使用は安定しておらずサポート対象外です。

以下が原典の送信先一覧です。AWS クラウドリソースの維持は利用者の責任です。

### AWS IoT Analytics チャネル（中止）

印刷 [p. 2063（PDF 2087）](../../../../greengrass-v2-developer-guide.pdf#page=2087)

> **警告**
>
> AWS IoT Analytics は 2025 年 12 月 15 日に廃止され、チャネルへのエクスポートは機能しません。`IoTAnalyticsConfig` を設定済みの場合は、継続的なエクスポート失敗を防ぐためストリームを削除します。

既存ストリームから Analytics 向けエクスポート設定を除くには、コンポーネントを更新して `ExportDefinition` から `IoTAnalyticsConfig` エントリを外し、`updateMessageStream` を呼び出す方法もあります。あるいは Analytics 向けの設定を外してストリームを再作成します。データ取り込み・分析は Kinesis Data Streams や S3 などのサポート対象へ移行できます。

### Amazon Kinesis Data Streams

印刷 [pp. 2063–2065 前半（PDF 2087–2089）](../../../../greengrass-v2-developer-guide.pdf#page=2087)

Kinesis Data Streams へ自動でエクスポートし、大量データを集約してデータウェアハウスや MapReduce クラスターへロードできます。設定型は `KinesisConfig` です。[Kinesis の概要][kinesis] ｜ [Python][kinesis-py] ｜ [Java][kinesis-java] ｜ [Node.js][kinesis-js]

**要件**

- 送信先の Kinesis データストリームはコアと同じ AWS アカウント・リージョンに置きます。
- v2.2.1 以降はエクスポート性能が改善され、v2.3.1 ではシャード対応の適応型ペース調整が追加されています。原典はストリームマネージャーの最新版へのアップグレードと、ターゲットへの `kinesis:ListShards` のトークン交換ロールへの付与を推奨します。シャードごとの制限に合わせて、データをシャード間へ分散し、リクエストのペースを調整できます。
- トークン交換ロールに対象への `kinesis:PutRecords` を許可します。以下の原典例は 2 ストリームへの書き込み許可です。原典が別途挙げる `kinesis:ListShards` は前項の条件に従います。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["kinesis:PutRecords"],
      "Resource": [
        "arn:aws:kinesis:us-east-1:123456789012:stream/stream_1_name",
        "arn:aws:kinesis:us-east-1:123456789012:stream/stream_2_name"
      ]
    }
  ]
}
```

リソースに細かい許可や条件付きの許可（名前にワイルドカード `*` を使うなど）を付与できます。[IAM ID のアクセス許可の追加および削除][iam]

**Kinesis Data Streams へのエクスポート**。コンポーネントは 1 個以上の `KinesisConfig` を含むエクスポート定義でストリームを作ります。対象データストリーム、バッチサイズ、バッチ間隔、優先度を設定し、センサー等から受信したデータを BLOB のメッセージとしてローカルストリームに追加します。ストリームマネージャーはバッチ設定と優先度に従ってエクスポートします。シャード構成を特定できるときはシャードに分散し、各シャードの制限に合わせてペースを調整します。特定できないときはレコードごとに一意のランダム UUID をパーティションキーとして割り当てます。

### AWS IoT SiteWise アセットプロパティ

印刷 [pp. 2065 後半–2067（PDF 2089–2091）](../../../../greengrass-v2-developer-guide.pdf#page=2089)

AWS IoT SiteWise へ自動でエクスポートし、産業機器のデータを大規模に収集、整理、分析できます。設定型は `IoTSiteWiseConfig` です。[SiteWise の概要][sitewise] ｜ [Python][sitewise-py] ｜ [Java][sitewise-java] ｜ [Node.js][sitewise-js]

> **注記（p. 2065）**
>
> AWS は OPC-UA ソースからのストリーミングに使う構築済みのコンポーネントも提供しています。[IoT SiteWise OPC UA コレクター](../../../../greengrass-v2-developer-guide.pdf#page=1355)を参照してください。

**要件**

- 対象アセットプロパティはコアと同じ AWS アカウント・リージョンに置きます。

  > **注記（p. 2066）**
  > サポートされるリージョンは [AWS IoT SiteWise のエンドポイントとクォータ][sitewise-regions]を参照してください。

- トークン交換ロールに対象への `iotsitewise:BatchPutAssetPropertyValue` を許可します。原典例は `iotsitewise:assetHierarchyPath` 条件キーを使い、ルートアセットと子を許可しています。`Condition` を外すと全アセットを許可でき、個々のアセット ARN で指定する方法もあります。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iotsitewise:BatchPutAssetPropertyValue",
      "Resource": "*",
      "Condition": {
        "StringLike": {
          "iotsitewise:assetHierarchyPath": [
            "/root node asset ID",
            "/root node asset ID/*"
          ]
        }
      }
    }
  ]
}
```

ワイルドカードを用いた名前の範囲指定など、きめ細かな許可や条件付き許可を設定できます。[IAM ID のアクセス許可の追加および削除][iam] ｜ [BatchPutAssetPropertyValue 認可][sitewise-auth]

**AWS IoT SiteWise へのエクスポート**。コンポーネントは 1 個以上の `IoTSiteWiseConfig` を含むエクスポート定義でストリームを作り、バッチサイズ、バッチ間隔、優先度を設定します。アセットプロパティのデータを受け取ると、プロパティ値を 1 個以上含む `PutAssetPropertyValueEntry` を JSON にシリアル化してローカルストリームへ追加します。[メッセージの追加、SiteWise の例（pp. 2044–2047）](../../../../greengrass-v2-developer-guide.pdf#page=2068)

> **注記（p. 2067）**
>
> 送信するデータは [`BatchPutAssetPropertyValue` API][sitewise-api] の要件を満たす必要があります。

ストリームマネージャーはバッチ設定と優先度に従ってエクスポートします。原典は次の設計例を挙げています。

- ほぼリアルタイムにする場合は、小さいバッチサイズと短いバッチ間隔を設定し、受信したデータをストリームへ追加します。
- バッチ処理の最適化、帯域幅制約の軽減、コストの最小化には、追加前にアセットプロパティごとの timestamp-quality-value（TQV）をまとめられます。同一プロパティのエントリを複数送る代わりに、最大 10 個の異なるプロパティとアセットの組み合わせ、またはプロパティエイリアスのエントリを 1 メッセージにバッチ化し、[AWS IoT SiteWise のクォータ][sitewise-quotas]に収めます。

### Amazon S3 オブジェクト

印刷 [pp. 2068–2077（PDF 2092–2101）](../../../../greengrass-v2-developer-guide.pdf#page=2092)

Amazon S3 へ自動でエクスポートし、大量のデータを保存・取得できます。設定型は `S3ExportTaskExecutorConfig` です。[S3 の概要][s3] ｜ [Python][s3-py] ｜ [Java][s3-java] ｜ [Node.js][s3-js]

**要件**

- 対象バケットはコアと同じ AWS アカウントに置きます。
- Greengrass コンテナモードで動作する Lambda 関数が入力ファイルを書く場合、その入力ディレクトリをコンテナに書き込み可能なボリュームとしてマウントします。これにより、ルートファイルシステムに書き込まれたファイルをコンテナ外のストリームマネージャーから参照できます。
- Docker コンテナコンポーネントが入力ファイルを書く場合も、同様に入力ディレクトリを書き込み可能なボリュームとしてマウントします。
- 対象バケット内のオブジェクトについて、トークン交換ロールに以下のアクセス許可を付与します。原典例では 2 バケットを対象にしています。

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:AbortMultipartUpload",
        "s3:ListMultipartUploadParts"
      ],
      "Resource": [
        "arn:aws:s3:::bucket-1-name/*",
        "arn:aws:s3:::bucket-2-name/*"
      ]
    }
  ]
}
```

ワイルドカードを用いた範囲指定など、きめ細かな許可や条件付き許可を設定できます。[IAM ID のアクセス許可の追加および削除][iam]

#### Amazon S3 へのエクスポート

印刷 [pp. 2069–2070（PDF 2093–2094）](../../../../greengrass-v2-developer-guide.pdf#page=2093)

コンポーネントは `S3ExportTaskExecutorConfig` でマルチパートアップロードのしきい値と優先度などを設定します。ストリームマネージャーがコア上のローカル入力ファイルを読み、アップロードします。コンポーネントは、そのファイルと対象 S3 オブジェクトを指定したエクスポートタスクをストリームに追加します。タスクはストリームへの追加順で実行されます。

> **注記（p. 2069）**
>
> 転送先バケットは AWS アカウント内にあらかじめ存在する必要があります。指定したキーにオブジェクトがなければストリームマネージャーが作成します。

しきい値・最小パートサイズ・入力ファイルサイズからアップロード方法が決まります。しきい値はパートの最小サイズ以上とします。複数のストリームで並行アップロードできます。

対象の S3 オブジェクトキーには、有効な [Java DateTimeFormatter][date-time] の書式を `!{timestamp:value}` に入れられます。アップロード時刻に基づいて S3 のデータを分けることができます。原典のキー例は `my-key/2020/12/31/data.txt` のように展開されます。

```text
my-key/!{timestamp:YYYY}/!{timestamp:MM}/!{timestamp:dd}/data.txt
```

> **注記（p. 2070）**
>
> ステータスを監視する場合は、ステータスストリームを先に作成し、エクスポートストリームがそれを使うように設定します。[エクスポートタスクの監視](#エクスポートタスクの監視)

#### 入力データの管理

印刷 [pp. 2070–2071 冒頭（PDF 2094–2095）](../../../../greengrass-v2-developer-guide.pdf#page=2094)

アプリケーションが入力データのライフサイクルを管理します。原典のワークフローは次の順序です。

1. ローカルプロセスがデバイスや周辺機器から受信したデータをコアのディレクトリ内にファイルとして書き出します。これが入力ファイルになります。
2. コンポーネントがディレクトリを走査し、新しいファイルについてエクスポートタスクをストリームへ追加します。タスクは JSON にシリアル化した `S3ExportTaskDefinition` で、入力ファイル URL、対象のバケットとキー、任意のユーザーメタデータを指定します。
3. ストリームマネージャーがファイルを読み、追加順に S3 へ送ります。バケットはあらかじめ存在する必要があり、指定したキーのオブジェクトがなければ作られます。
4. コンポーネントがステータスストリームを読み、エクスポートタスクが完了したら対応する入力ファイルを削除します。[エクスポートタスクの監視](#エクスポートタスクの監視)

#### エクスポートタスクの監視

印刷 [pp. 2071–2077（PDF 2095–2101）](../../../../greengrass-v2-developer-guide.pdf#page=2095)

S3 エクスポートの状態を監視するには、コンポーネントでステータスストリームを作り、エクスポートストリームがそこへ状態の更新を書き込むように設定します。単一のステータスストリームで複数の S3 エクスポートストリームから状態を受け取れます。

まずステータスストリームを作成し、サイズと保持ポリシーでメッセージの保持を制御します。保存が不要なら `Persistence.Memory`、新しいメッセージを優先するなら `StrategyOnFull.OverwriteOldestData` を指定するのが原典例です。

次に、作成・更新するエクスポートストリームの `S3ExportTaskExecutorConfig` にステータス設定を入れます。`StatusConfig` でステータスストリーム名と詳細度を指定します。選択肢は詳細度が低い順から `ERROR`、`WARN`、`INFO`、`DEBUG`、`TRACE` で、既定は `INFO` です。

1. ステータス書き込みを設定したストリームにエクスポートタスクを追加します。追加時に返るシーケンス番号がタスク ID です。
2. ステータスストリームのメッセージを順に読み、ストリーム名とタスク ID、またはメッセージコンテキストの `S3ExportTaskDefinition` にあるタスクプロパティ（例として入力ファイル URL）で絞り込みます。原典の完了状態は以下のとおりです。

   - `Success`。アップロードが正常に完了しました。
   - `Failure`。指定したバケットが存在しないなどのエラー。問題を解決した後にタスクを再追加できます。
   - `Canceled`。ストリームまたはエクスポート定義の削除、もしくはタスクの TTL 満了で停止しました。

   > **注記（p. 2072）**
   > `InProgress` と `Warning` もあります。タスクの実行に影響しないエラー、たとえば部分アップロードのクリーンアップ失敗では警告が返ります。

3. タスク完了時にコンポーネントが対応する入力ファイルを削除します。A9E で再実行の余地を残す場合は、削除の条件を `Success` に絞り、`Failure`・`Canceled` の入力の扱いを別に定義します。

**ステータスメッセージ読み取り例（pp. 2072–2077）**。状態イベントの読み取りと処理を示す原典スニペットです。実装時はタスクの照合と入力ファイルの削除条件を含めてください。

**Python**

```python
import time
from stream_manager import (
    ReadMessagesOptions,
    Status,
    StatusConfig,
    StatusLevel,
    StatusMessage,
    StreamManagerClient,
)
from stream_manager.util import Util

client = StreamManagerClient()

try:
    # Read the statuses from the export status stream
    is_file_uploaded_to_s3 = False
    while not is_file_uploaded_to_s3:
        try:
            messages_list = client.read_messages(
                "StatusStreamName", ReadMessagesOptions(min_message_count=1, read_timeout_millis=1000)
            )
            for message in messages_list:
                # Deserialize the status message first.
                status_message = Util.deserialize_json_bytes_to_obj(message.payload, StatusMessage)

                # Check the status of the status message. If the status is "Success",
                # the file was successfully uploaded to S3.
                # If the status was either "Failure" or "Cancelled", the server was unable to upload the file to S3.
                # We will print the message for why the upload to S3 failed from the status message.
                # If the status was "InProgress", the status indicates that the server has started uploading
                # the S3 task.
                if status_message.status == Status.Success:
                    logger.info("Successfully uploaded file at path " + file_url + " to S3.")
                    is_file_uploaded_to_s3 = True
                elif status_message.status == Status.Failure or status_message.status == Status.Canceled:
                    logger.info(
                        "Unable to upload file at path " + file_url + " to S3. Message: " + status_message.message
                    )
                    is_file_uploaded_to_s3 = True
            time.sleep(5)
        except StreamManagerException:
            logger.exception("Exception while running")
except StreamManagerException:
    pass
    # Properly handle errors.
except ConnectionError or asyncio.TimeoutError:
    pass
    # Properly handle errors.
```

[read_messages](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.streammanagerclient.html#stream_manager.streammanagerclient.StreamManagerClient.read_messages) ｜ [StatusMessage](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.StatusMessage)

**Java**

```java
import com.amazonaws.greengrass.streammanager.client.StreamManagerClient;
import com.amazonaws.greengrass.streammanager.client.StreamManagerClientFactory;
import com.amazonaws.greengrass.streammanager.client.utils.ValidateAndSerialize;
import com.amazonaws.greengrass.streammanager.model.ReadMessagesOptions;
import com.amazonaws.greengrass.streammanager.model.Status;
import com.amazonaws.greengrass.streammanager.model.StatusConfig;
import com.amazonaws.greengrass.streammanager.model.StatusLevel;
import com.amazonaws.greengrass.streammanager.model.StatusMessage;

try (final StreamManagerClient client = StreamManagerClientFactory.standard().build()) {
    try {
        boolean isS3UploadComplete = false;
        while (!isS3UploadComplete) {
            try {
                // Read the statuses from the export status stream
                List<Message> messages = client.readMessages("StatusStreamName",
                    new ReadMessagesOptions().withMinMessageCount(1L).withReadTimeoutMillis(1000L));
                for (Message message : messages) {
                    // Deserialize the status message first.
                    StatusMessage statusMessage = ValidateAndSerialize.deserializeJsonBytesToObj(message.getPayload(), StatusMessage.class);
                    // Check the status of the status message. If the status is "Success", the file was successfully uploaded to S3.
                    // If the status was either "Failure" or "Canceled", the server was unable to upload the file to S3.
                    // We will print the message for why the upload to S3 failed from the status message.
                    // If the status was "InProgress", the status indicates that the server has started uploading the S3 task.
                    if (Status.Success.equals(statusMessage.getStatus())) {
                        System.out.println("Successfully uploaded file at path " + FILE_URL + " to S3.");
                        isS3UploadComplete = true;
                    } else if (Status.Failure.equals(statusMessage.getStatus()) || Status.Canceled.equals(statusMessage.getStatus())) {
                        System.out.println(String.format("Unable to upload file at path %s to S3. Message %s",
                            statusMessage.getStatusContext().getS3ExportTaskDefinition().getInputUrl(),
                            statusMessage.getMessage()));
                        isS3UploadComplete = true;
                    }
                }
            } catch (StreamManagerException ignored) {
            } finally {
                // Sleep for sometime for the S3 upload task to complete before trying to read the status message.
                Thread.sleep(5000);
            }
        }
    } catch (Exception e) {
        // Properly handle errors.
    }
} catch (StreamManagerException e) {
    // Properly handle exception.
}
```

[readMessages](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/client/StreamManagerClient.html#readMessages-java.lang.String-com.amazonaws.greengrass.streammanager.model.ReadMessagesOptions-) ｜ [StatusMessage](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/StatusMessage.html)

**Node.js**

```javascript
const {
    StreamManagerClient, ReadMessagesOptions,
    Status, StatusConfig, StatusLevel, StatusMessage,
    util,
} = require('aws-greengrass-stream-manager-sdk');

const client = new StreamManagerClient();
client.onConnected(async () => {
    try {
        let isS3UploadComplete = false;
        while (!isS3UploadComplete) {
            try {
                // Read the statuses from the export status stream
                const messages = await client.readMessages("StatusStreamName",
                    new ReadMessagesOptions()
                        .withMinMessageCount(1)
                        .withReadTimeoutMillis(1000));

                messages.forEach((message) => {
                    // Deserialize the status message first.
                    const statusMessage = util.deserializeJsonBytesToObj(message.payload, StatusMessage);
                    // Check the status of the status message. If the status is 'Success', the file was successfully uploaded to S3.
                    // If the status was either 'Failure' or 'Cancelled', the server was unable to upload the file to S3.
                    // We will print the message for why the upload to S3 failed from the status message.
                    // If the status was "InProgress", the status indicates that the server has started uploading the S3 task.
                    if (statusMessage.status === Status.Success) {
                        console.log(`Successfully uploaded file at path ${FILE_URL} to S3.`);
                        isS3UploadComplete = true;
                    } else if (statusMessage.status === Status.Failure || statusMessage.status === Status.Canceled) {
                        console.log(`Unable to upload file at path ${FILE_URL} to S3. Message: ${statusMessage.message}`);
                        isS3UploadComplete = true;
                    }
                });
                // Sleep for sometime for the S3 upload task to complete before trying to read the status message.
                await new Promise((r) => setTimeout(r, 5000));
            } catch (e) {
                // Ignored
            }
        }
    } catch (e) {
        // Properly handle errors.
    }
});
client.onError((err) => {
    // Properly handle connection errors.
    // This is called only when the connection to the StreamManager server fails.
});
```

[readMessages](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.StreamManagerClient.html#readMessages) ｜ [StatusMessage](https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.StatusMessage.html)

## A9E向け設計補足

### 保持設定と転送先の選び方

| 判断項目 | 選択肢と条件 | 根拠 |
| --- | --- | --- |
| 保持方式 | `Persistence.File`（原典例の既定）ならファイルシステムでコア再起動をまたぐ保持、`Persistence.Memory` ならメモリのみ。永続性を変更するには削除・再作成が必要です。 | [作成 pp. 2039–2042](#メッセージストリームの作成)、[更新の制約 p. 2059](#ストリーム更新の制約) |
| 上限とセグメント | `max_size` はストリーム全体、`stream_segment_size` はセグメントの単位。原典例の既定はそれぞれ 268,435,456 B（256 MiB）と 16,777,216 B（16 MiB）。 | [作成 pp. 2039–2042](#メッセージストリームの作成)、[Python SDK の定義][definition-py] |
| 満杯時 | `StrategyOnFull` は必須。先に受け付けたデータを優先する場合は `RejectNewData` で新規追加を例外で拒否。最新データを優先する場合は `OverwriteOldestData` で新規メッセージが入るまで最古のセグメントを削除します。どちらも未送信データや新規データの欠損につながり得ます。 | [作成 pp. 2039–2042](#メッセージストリームの作成)、[更新 pp. 2055–2059](#メッセージストリームの更新)、[Python SDK の満杯時の戦略][strategy-py] |
| 保存期間 | `time_to_live_millis` の既定は TTL なし。設定時は容量上限も満たし、処理可能期間内に消費できるよう設計します。満杯時の上書きにより未送信データが失われる場合があり、TTL 到達直後の削除時刻も確約されません。 | [作成 pp. 2039–2042](#メッセージストリームの作成)、[更新の制約 p. 2059](#ストリーム更新の制約) |
| ファイルへの書き込み | 原典例の `flush_on_write` は既定 `false`。ファイル方式で `true` にするとメッセージごとにファイルシステムの書き込み完了を待ちます。実効性能と電源断耐性は機器側で確認します。 | [作成 pp. 2040–2042](#メッセージストリームの作成)、[Python SDK の定義][definition-py] |

| 宛先 | 選ぶ条件と設定 | AWS 側の許可・配置 |
| --- | --- | --- |
| [Kinesis Data Streams](#amazon-kinesis-data-streams) | BLOB の連続データを集約する場合。`KinesisConfig` でストリーム名、バッチ、優先度などを指定。 | コアと同一アカウント・リージョン。`kinesis:PutRecords`、シャード対応ペース調整には `kinesis:ListShards`（pp. 2063–2065）。 |
| [AWS IoT SiteWise](#aws-iot-sitewise-アセットプロパティ) | 産業機器のプロパティ値を送る場合。`IoTSiteWiseConfig` のバッチ、優先度と JSON の `PutAssetPropertyValueEntry` を使用。 | コアと同一アカウント・リージョン。`iotsitewise:BatchPutAssetPropertyValue` と対象アセットの認可（pp. 2065–2067）。 |
| [Amazon S3](#amazon-s3-オブジェクト) | ローカルファイルをオブジェクトとして保存する場合。タスクのストリーム、入力ファイル、必要に応じてステータスストリームの容量・保持を個別に見積もる。 | コアと同一アカウントの作成済みバケット。 `s3:PutObject`、`s3:AbortMultipartUpload`、`s3:ListMultipartUploadParts`（pp. 2068–2077）。 |
| ローカル処理 | エクスポート 0 件でコア内から読み取るか、アプリケーションからローカル DB 等へ直接保存する。HTTP 宛先はテスト専用。 | AWS エクスポート先の作成・許可は不要（pp. 2015、2040、2062）。 |

### 回線断から復旧まで

- **回線断中の保持条件**。原典は断続的な接続環境での動作を示し、データ追加とローカル保持の方式・上限・有効期限を設定できます。アプリケーションがデータを取得して追加でき、ストリームマネージャーと保存先が稼働し、データが設定範囲に残っていることが前提です。S3 の場合はタスクに加えて入力ファイルがアクセス可能な状態で残っている必要があります（pp. 2014–2015、2039–2042、2069–2072）。
- **再接続後の再試行**。送信先に失敗したときは、最大 5 分間隔で回数上限なしに再試行します。実際にデータを転送するには、送信先リソース、経路、認可が回復し、対象データが残っている必要があります。バッチ・優先度・帯域幅・スレッド設定も送信に影響します。p. 2062 の 5 分は再試行間隔の上限であり、再接続から配信完了までの上限ではありません（pp. 2020、2039、2061–2067）。
- **原典で確約されない事項**。長期停止でも欠損しないこと、満杯・TTL 超過・削除済みのデータの復元、全宛先に対する厳密な一度限りの配信や宛先全体での順序、復旧後の所要時間は、収録節からは確定できません。S3 の追加順は単一ストリーム内のタスクの実行順です。`Failure` では原因解消後にタスクを再追加でき、`Canceled` は定義削除や TTL 満了で発生します（pp. 2059、2062、2069、2072）。

### 架空例 1 台で 6 時間の回線断を吸収する

A9E が 1,024 B のシリアル化済みメッセージを毎秒 20 件作り、クラウドでは Kinesis Data Streams に集約すると仮定します。回線断の開始時にストリーム内のデータは 0 B、想定回線断は 6 時間、ローカルのストリーム上限は 640 MiB、セグメントは 16 MiB、TTL は 8 時間とします。1 KiB = 1,024 B、1 MiB = 1,048,576 B です。

| 算定 | 式と結果 |
| --- | --- |
| 受信量 | `1,024 B/件 × 20 件/s = 20,480 B/s = 20 KiB/s` |
| 回線断中のデータ | `20,480 B/s × (6 × 3,600 s) = 442,368,000 B = 421.875 MiB` |
| ストリーム上限と余裕 | `640 MiB = 671,088,640 B`。回線断終了時の理論上の余裕は `640 − 421.875 = 218.125 MiB`。送信の成否を問わず 8 時間分を保持する場合、`20 KiB/s × 28,800 s ÷ 1,024 KiB/MiB = 562.5 MiB`。この場合の理論上の余裕は `640 − 562.5 = 77.5 MiB`。 |
| 送信が戻らない場合の容量到達 | 追加後にデータが一切削除されないと仮定すると、`671,088,640 B ÷ 20,480 B/s = 32,768 s`（9 時間 6 分 8 秒）。実際にはこれより先に最古のデータが TTL に達し、削除される可能性があります。`RejectNewData` を選ぶと満杯時は新規の追加が拒否されます。アプリケーションは例外を記録し、この例では受け付けられなかったサンプルを欠測として数えます。 |
| 復旧後の解消時間 | 復旧後に実効 100 KiB/s で送信でき、取り込みは 20 KiB/s で続くと仮定します。回線復旧から次の試行まで 300 s と置くと、送信開始時の滞留は `20 KiB/s × (21,600 s + 300 s) = 438,000 KiB`。差し引き `100 − 20 = 80 KiB/s` なので、滞留解消は送信開始から `438,000 ÷ 80 = 5,475 s`（1 時間 31 分 15 秒）。断の発生から全滞留が解消するまで `21,600 + 300 + 5,475 = 27,375 s`（7 時間 36 分 15 秒）で、この見積もりでは TTL の `8 × 3,600 × 1,000 = 28,800,000 ms` 内です。 |

これはメッセージ量と一定速度による設計値です。エクスポート済みのデータが直ちにローカルから削除されるという前提は置きません。容量の見積もりはセグメント境界、管理情報、他のストリーム、既存データ、ファイルシステム側の余裕を別に見込みます。エクスポート済み範囲の進捗は [説明操作（p. 2053）](../../../../greengrass-v2-developer-guide.pdf#page=2077)で得るストレージ側の最新シーケンス番号と宛先ごとの最終エクスポート済み番号を照合します。送信可能な実効速度が新着レート以下なら、このモデルではベースの滞留を解消できません。

架空の Python SDK 設定です。コアと同じアカウント・リージョンの既存ストリームを想定します。構成値は [ローカルストリーム定義][definition-py] と [Kinesis の設定型][kinesis-py] に対応します。

```python
from stream_manager import ExportDefinition, KinesisConfig, MessageStreamDefinition, Persistence, StrategyOnFull

definition = MessageStreamDefinition(
    name="a9e-telemetry-demo",
    max_size=671_088_640,
    stream_segment_size=16_777_216,
    time_to_live_millis=28_800_000,
    strategy_on_full=StrategyOnFull.RejectNewData,
    persistence=Persistence.File,
    flush_on_write=False,
    export_definition=ExportDefinition(
        kinesis=[
            KinesisConfig(
                identifier="a9e-demo-kinesis-export",
                kinesis_stream_name="a9e-demo-telemetry",
                batch_size=100,
                batch_interval_millis=60_000,
            )
        ]
    ),
)
```

### A9Eで追加確認する条件

- **ABOS の永続化**。ファイル方式の設定に加え、`STREAM_MANAGER_STORE_ROOT_DIR` の実際のマウント先、コンポーネント実行ユーザーの読み書き権限、再起動・電源断・ABOS 更新後もデータを保持できる条件を確認します。S3 入力を利用する場合は、そのディレクトリも含めます。[サービス起動と設定の永続化](../core-device/service-and-persistence.md)
- **実効容量・性能**。採用機の搭載容量と利用可能領域、他用途とログの増加、セグメントの管理分、書き込み負荷と媒体の寿命、RAM の余裕、回線復旧後の実効転送速度は導入構成に依存します。採用する Nucleus、コンポーネント、SDK の版も確認します。[A9E・ABOS での実行要件](../fundamentals/a9e-requirements.md) ｜ [Nucleus と Nucleus Lite の選定](../fundamentals/runtime-selection.md)
- **欠測と重複の運用**。入力 ID による照合、欠測アラート、再送時の重複処理、Kinesis 側のスロットリングや認可不備時の手順はアプリケーションと運用で定義します。この設計例の容量・再送の数値は架空の仮定に基づきます。

## 原典例の編集記録

| 原典 | 該当箇所 | 改編内容 |
| --- | --- | --- |
| p. 2019 ストレージディレクトリ | Linux の 3 コマンド | 順序、パス、ユーザー、アクセスモードを保持。Markdown のコードフェンスに変更。 |
| pp. 2040–2042 メッセージストリームの作成 | Python・Java・Node.js | 紙面の折り返し、改ページ、行末空白を整形。既定値、列挙値とエクスポートの各フィールド、例の例外処理は保持。 |
| pp. 2056–2058 メッセージストリームの更新 | Python・Java・Node.js | 折り返しと改ページを整形。Python の `kinesis` 代入を角括弧の開始まで同行に結合。Java のドットの重複と閉じ括弧、Node.js の未定義の `c` を修正。値・方式は保持し、永続性の変更を禁止する原典の制約を例の直前に明示。 |
| p. 2064 Kinesis の IAM ポリシー | 2 件の `Statement[0].Resource` の ARN | 同梱 PDF と AWS 公開版で一致するアカウント ID `123456789012` を保持。公開例の架空識別子であり、認証情報に該当せず、実リソースへの設定には使用しません。 |
| p. 2066 SiteWise の IAM ポリシー | 2 件の `Statement[0].Condition.StringLike["iotsitewise:assetHierarchyPath"]` | 同梱 PDF と AWS 公開版で一致する `root node asset ID` を保持。先頭の `/` と子を表す `/*` を含む説明用プレースホルダーであり、認証情報に該当せず、実リソースへの設定には使用しません。 |
| pp. 2068–2069 S3 の IAM ポリシー、p. 2070 オブジェクトキー | `Action`、`Resource`、日時テンプレート | ページを結合し、例示用バケット名、権限 3 件、日時書式と展開例を保持。 |
| pp. 2072–2077 エクスポートタスクの監視 | Python・Java・Node.js | 折り返しと改ページを整形。Java は内側の `while` の閉じ括弧、例外型、成功・失敗の終了フラグ表記を補正。Node.js は `require` の装飾記号、未定義の `c`、`while` の閉じ括弧を補正。状態、入力名の変数、読み取り件数、タイムアウトと待機時間を保持。 |

収録例に秘密鍵、アクセスキー、シークレットアクセスキー、セッショントークン、トンネルのアクセストークンの入力欄はありません。外部システムを呼び出す設定の適用や SDK スニペットの実行は行っていません。

[manage]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/manage-data-streams.html
[configure]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/configure-stream-manager.html
[work]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/work-with-streams.html
[export]: https://docs.aws.amazon.com/ja_jp/greengrass/v2/developerguide/stream-export-configurations.html
[kinesis]: https://docs.aws.amazon.com/streams/latest/dev/what-is-this-service.html
[sitewise]: https://docs.aws.amazon.com/iot-sitewise/latest/userguide/what-is-sitewise.html
[s3]: https://docs.aws.amazon.com/AmazonS3/latest/dev/Welcome.html
[sdk-java]: https://github.com/aws-greengrass/aws-greengrass-stream-manager-sdk-java/
[sdk-js]: https://github.com/aws-greengrass/aws-greengrass-stream-manager-sdk-js/
[sdk-py]: https://github.com/aws-greengrass/aws-greengrass-stream-manager-sdk-python/
[iam]: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_manage-attach-detach.html
[sitewise-regions]: https://docs.aws.amazon.com/general/latest/gr/iot-sitewise.html#iot-sitewise_region
[sitewise-auth]: https://docs.aws.amazon.com/iot-sitewise/latest/userguide/security_iam_service-with-iam.html#security_iam_service-with-iam-id-based-policies-batchputassetpropertyvalue-action
[sitewise-api]: https://docs.aws.amazon.com/iot-sitewise/latest/APIReference/API_BatchPutAssetPropertyValue.html
[sitewise-quotas]: https://docs.aws.amazon.com/iot-sitewise/latest/userguide/quotas.html
[date-time]: https://docs.oracle.com/javase/8/docs/api/java/time/format/DateTimeFormatter.html
[strategy-py]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.StrategyOnFull

[definition-py]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.MessageStreamDefinition
[definition-java]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/MessageStreamDefinition.html
[definition-js]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.MessageStreamDefinition.html
[kinesis-py]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.KinesisConfig
[kinesis-java]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/export/KinesisConfig.html
[kinesis-js]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.KinesisConfig.html
[sitewise-py]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.IoTSiteWiseConfig
[sitewise-java]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/export/IoTSiteWiseConfig.html
[sitewise-js]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.IoTSiteWiseConfig.html
[s3-py]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-python/_apidoc/stream_manager.data.html#stream_manager.data.S3ExportTaskExecutorConfig
[s3-java]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-java/com/amazonaws/greengrass/streammanager/model/export/S3ExportTaskExecutorConfig.html
[s3-js]: https://aws-greengrass.github.io/aws-greengrass-stream-manager-sdk-js/aws-greengrass-core-sdk.StreamManager.S3ExportTaskExecutorConfig.html
