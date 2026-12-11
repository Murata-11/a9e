---
name: a9e-greengrass-lookup
description: ナレッジ文書から、Armadillo A9E・Armadillo Base OS（ABOS）・AWS IoT Greengrass V2の仕様、設定、運用方法の根拠を検索し、Markdownの出典とともに返す。
---

# A9E・Greengrass V2の文書検索

検索にはPython 3の標準ライブラリを使う。配布版はスキル内の `knowledge/docs/` を検索し、元のリポジトリではルート直下の `docs/` を検索する。

1. A9E本体は `--scope a9e`、AWS側は `--scope greengrass`、本体とAWSの両方を調べる場合は `--scope all` を選ぶ。質問を短い検索語にし、設定名や識別子はそのまま使う。略称は [共通用語辞書](../../../docs/glossary.md) の該当行を確認する。
2. リポジトリのルートから次のコマンドで候補を得る。パス、見出し、行範囲、抜粋を見て1〜2節を選ぶ。根拠が足りなければ、用語を言い換えるか検索範囲を変えて追加で探す。

   ```sh
   python3 .agents/skills/a9e-greengrass-lookup/scripts/search_docs.py search '検索語' --scope all --limit 5
   python3 .agents/skills/a9e-greengrass-lookup/scripts/search_docs.py read '<path>' --start-line <start_line> --end-line <end_line>
   ```

3. 節が長い場合は `hit_line` の周辺に行範囲を絞る。表、注記、設定例の続きが判断に必要なら、`truncated` を確認し、`next_line` と `next_column` を `--start-line`、`--start-column` に指定して読む。元の `--end-line` を引き継ぐ。
4. [A9E原典索引](../../../docs/a9e/manual-index.md) または [Greengrass V2原典索引](../../../docs/aws/greengrass-v2/guide-index.md) から対応するMarkdownを引き、根拠となるパス・見出し・行範囲を添える。検索と回答の根拠は収録Markdownに限る。文書で確認できない事項は、その旨を伝える。

たとえばA9Eのネットワーク設定とGreengrassの接続要件を確認するときは、A9E側を `--scope a9e` で、Greengrass側のエンドポイントとポートを `--scope greengrass` で検索し、各資料に記載されている条件を出典とともに返す。
