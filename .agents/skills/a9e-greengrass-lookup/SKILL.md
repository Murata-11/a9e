---
name: a9e-greengrass-lookup
description: ナレッジ文書から、Armadillo A9E・Armadillo Base OS（ABOS）・AWS IoT Greengrass V2の仕様、設定、設計判断、運用方法を検索し、出典付きで回答する。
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
4. 回答には根拠となるMarkdownパスと見出しまたは行範囲を添える。原典の文言や例外の確認が必要な場合は、[A9E原典索引](../../../docs/a9e/manual-index.md) または [Greengrass V2原典索引](../../../docs/aws/greengrass-v2/guide-index.md) で該当ページを特定して読む。記載のない事項や適用可否が確定できない条件は、その旨を回答に明記する。

たとえば「ABOS更新後もGreengrassの設定は残るか」なら、`ABOS更新後のGreengrass設定の永続化` を `--scope all` で検索する。A9E側の [設定とデータの永続化](../../../docs/a9e/os/persistence.md) とGreengrass側の [サービス起動と設定の永続化](../../../docs/aws/greengrass-v2/core-device/service-and-persistence.md) から該当箇所を読み、保存方法と保持条件それぞれの根拠を示す。
