# batch4.3-ca1 证书修订版实卡补测

2026-12-21T18:06:34+08:00 更新。原版证书相关错误 4 项，收到补测回执 2 项。主批次未结束前，后续命中同一错误的模型也会纳入。

只恢复 certifi 2025.7.14 的公共 CA 文件。校验使用原 Python 包 RECORD 中的 SHA-256，未关闭证书验证。模型文件、任务和公开输出检查未改动。使用同一批次的 A100 关闭 FlagGems 得分，绝对相对偏差严格小于 5% 时达标。缺基准单列。

| 编号 | 模型 | 历史 P800 | A100 | 镜像补测 | 结论 |
|---:|---|---:|---:|---:|---|
| 101 | jinaai/jina-embeddings-v5-omni-small | 0.69267 | 0.69447 | 0.00607 | 超限 |
| 213 | MrLight/dse-qwen2-2b-mrl-v1 | 0.00547 | 0.00547 | 0.00547 | 达标 |
| 233 | perplexity-ai/pplx-embed-v2-context-9b-preview | 0.61319 | 0.61319 | — | 待补测 |
| 321 | perplexity-ai/pplx-embed-context-v1-4b | 0.53267 | 0.52495 | — | 待补测 |

原批次与修订版各自保存独立回执。只比较证书相关项，其他错误不在此列。

补测镜像 `flagtree-p800:eager-20261208-batch4.3-ca1`，摘要 `sha256:b2dd7b63207dd9ba51506c1ab352db96275c9a064c7fcfad962602af2150a51e`。结果批次 `20261119`，结果库版本 `6162495c772db070c00f40d007dfbae754c1e898`。

[逐模型结果](models.csv) · [镜像及使用方式](../README.md) · [原版分片复测](../../batch4.3/retest738/README.md)
