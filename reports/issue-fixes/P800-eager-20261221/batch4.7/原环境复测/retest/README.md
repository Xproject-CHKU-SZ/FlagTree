# P800 batch4.7 原编号环境复测进度

更新于 2026-12-21T21:08:24+08:00。当前暂停派发。先跑 5 项，再接续未测的 628 项。

本版已返回 3/633 项，达标 1 项。此前版本保留 116 份回执或资源检查记录，单列统计。

12 月 8 日达标的 637 项中，各版合计达标 109 项，尚待返回 526 项。

| 优先项 | 模型 | 历史 P800 | A100 | 本次得分 | 状态 |
|---:|---|---:|---:|---:|---|
| 146 | tencent/WeMM-Embedding-2B | 0.61628 | 0.61628 | 0.61628 | [达标](../../../../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-runtime/retest/receipts/146.json) |
| 74 | Qwen/Qwen3-VL-Reranker-2B | 0.02516 | 0.02511 | — | [运行失败](../../../../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-runtime/retest/receipts/074.json) |
| 233 | perplexity-ai/pplx-embed-v2-context-9b-preview | 0.61319 | 0.61319 | 0.0 | [超限](../../../../../../work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-runtime/retest/receipts/233.json) |
| 321 | perplexity-ai/pplx-embed-context-v1-4b | 0.53267 | 0.52495 | — | 待运行 |
| 101 | jinaai/jina-embeddings-v5-omni-small | 0.69267 | 0.69447 | — | 待运行 |

按模型编号去重，保留原配置整模、同批 A100 关闭 FlagGems 的任务主指标与严格 5% 阈值。缺基准、未出分、占用等待分别记录。

[分版本数据和模型明细](models.csv) · [队列状态](summary.json) · [镜像说明](../README.md)

[上一次同名修订的复测记录](../../修复复测/retest/README.md)
