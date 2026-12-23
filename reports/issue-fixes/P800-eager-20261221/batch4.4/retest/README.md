# batch4.4 独立复测

2026-12-21T18:06:31+08:00 更新。原版已出分超限或原达标但运行失败的模型逐项列入补测。相同任务和模型修订，原始分数保持不变。设备故障和等待均不自动重试。

|编号|模型|历史|原镜像|补测|A100|判定|
|---:|---|---:|---:|---:|---:|---|
|74|Qwen/Qwen3-VL-Reranker-2B|0.02516|未出分|—|0.02511|待复测|
|101|jinaai/jina-embeddings-v5-omni-small|0.69267|未出分|0.00381|0.69447|超限|
|109|ibm-granite/granite-embedding-97m-multilingual-r2|0.55785|未出分|0.55785|0.55785|达标|
|146|tencent/WeMM-Embedding-2B|0.61628|未出分|—|0.61628|待复测|
|165|tencent/EVIE-Preview-4.5B|0.80976|0.00753|—|0.80901|待复测|
|213|MrLight/dse-qwen2-2b-mrl-v1|0.00547|未出分|—|0.00547|待复测|
|217|zeroentropy/zerank-1-small-reranker|0.63566|未出分|—|0.6352|待复测|
|233|perplexity-ai/pplx-embed-v2-context-9b-preview|0.61319|未出分|—|0.61319|待复测|
|321|perplexity-ai/pplx-embed-context-v1-4b|0.53267|未出分|—|0.52495|待复测|

[逐项对照](models.csv) · [回执与参考版本](details.json) · [原版结果](../../batch4.3/retest738/README.md)

仅计完整评测任务。缺分、基准不可比、精度超限和设备异常分别归类。
