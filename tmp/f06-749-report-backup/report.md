# P800 749 模型完整任务评测

更新时间：2026-12-11T17:22:07.313078+08:00。固定 wheel：`c70b60b96ba1`。

```mermaid
flowchart LR
  A[749 个模型原配置] --> B[四机空闲卡队列，每机至多 3 卡]
  B --> C[同进程 eager / F06 计时]
  B --> D[完整 x-bench 任务]
  D --> E[A100 得分下降 ≤ 5% / ≤ 1%]
  C --> F[按模型和精度汇总]
  E --> F
```

采用单向得分下降门槛，得分提高不算失败。空基线或零基线不可比。张量数值差异单列，不冒充张量精度通过。

| 项目 | 当前数量 |
|---|---:|
| planned_models | 749 |
| planned_cases | 1493 |
| completed_cases | 23 |
| failed_cases | 19 |
| blocked_cases | 57 |
| pending_cases | 1394 |
| fully_completed_models | 2 |
| models_with_execution_failure | 16 |
| models_with_dependency_block | 34 |

| 门槛 | 得分通过用例 | 得分超差用例 | 全部配置通过模型 | 通过且加速用例 | 通过但退化用例 |
|---|---:|---:|---:|---:|---:|
| passed_5pct | 22 | 1 | 2 | 20 | 2 |
| passed_1pct | 22 | 1 | 2 | 20 | 2 |

## 未通过与待补齐

| 模型 | 精度 | 原因 | 原始回执 |
|---|---|---|---|
| BAAI/bge-m3 | float16 | setup_or_device_unavailable | [回执](cases/d790e737453c38959ca1-float16/outcome.json) |
| google/embeddinggemma-300m | float16 | setup_or_device_unavailable | [回执](cases/ee101833d2afa4be82e2-float16/outcome.json) |
| openai/clip-vit-base-patch32 | float16 | setup_or_device_unavailable | [回执](cases/b5607675dc8472796408-float16/outcome.json) |
| openai/clip-vit-base-patch32 | float32 | execution_or_evaluation_error | [回执](cases/b5607675dc8472796408-float32/receipt.json) |
| sentence-transformers/all-mpnet-base-v2 | float16 | timeout | [回执](cases/35c62fcf7f6cd88efe44-float16/receipt.json) |
| Qwen/Qwen3-Embedding-0.6B | float16 | layout_or_stride | [回执](cases/caa978c0b35471f184e0-float16/receipt.json) |
| Qwen/Qwen3-Embedding-0.6B | float32 | execution_or_evaluation_error | [回执](cases/caa978c0b35471f184e0-float32/receipt.json) |
| intfloat/multilingual-e5-large | float16 | setup_or_device_unavailable | [回执](cases/3707534326810d479f44-float16/outcome.json) |
| google/embeddinggemma-2 | float16 | execution_or_evaluation_error | [回执](cases/39b44716f6fa2e5010de-float16/receipt.json) |
| BAAI/bge-reranker-v2-m3 | float16 | execution_or_evaluation_error | [回执](cases/9282fcd704c5828f19d9-float16/receipt.json) |
| jinaai/jina-embeddings-v3 | float16 | timeout | [回执](cases/bbe0439414a8c1297949-float16/receipt.json) |
| jinaai/jina-embeddings-v3 | float32 | timeout | [回执](cases/bbe0439414a8c1297949-float32/receipt.json) |
| nomic-ai/nomic-embed-text-v1.5 | float16 | timeout | [回执](cases/24993ba4f3b757e8b56c-float16/receipt.json) |
| mixedbread-ai/mxbai-embed-large-v1 | float16 | setup_or_device_unavailable | [回执](cases/ab98510c65a56a82c652-float16/outcome.json) |
| GanymedeNil/text2vec-large-chinese | float32 | timeout | [回执](cases/c47baa43956a98323a2e-float32/receipt.json) |
| BAAI/bge-large-en-v1.5 | float16 | timeout | [回执](cases/271a77b26d66ff80321e-float16/receipt.json) |
| jinaai/jina-embeddings-v2-base-en | float16 | setup_or_device_unavailable | [回执](cases/c32d22c39000407a97a6-float16/outcome.json) |
| google/siglip-so400m-patch14-384 | float16 | no_compiled_candidate | [回执](cases/f7230689f85a8ab25815-float16/receipt.json) |
| BAAI/bge-large-zh-v1.5 | float16 | setup_or_device_unavailable | [回执](cases/13de830c7c0d2ac145eb-float16/outcome.json) |
| intfloat/multilingual-e5-large-instruct | float16 | timeout | [回执](cases/3df3bb83644cbde86594-float16/receipt.json) |
| hkunlp/instructor-xl | float16 | setup_or_device_unavailable | [回执](cases/1c8ba0182726e25cc6e2-float16/outcome.json) |
| hkunlp/instructor-xl | float32 | setup_or_device_unavailable | [回执](cases/1c8ba0182726e25cc6e2-float32/outcome.json) |
| nomic-ai/nomic-embed-text-v1 | float16 | 得分下降超过 5% | [回执](cases/e4633cfb6a60d8d66b4f-float16/receipt.json) |
| nomic-ai/nomic-embed-text-v1 | float32 | execution_or_evaluation_error | [回执](cases/e4633cfb6a60d8d66b4f-float32/receipt.json) |
| jinaai/jina-embeddings-v4 | float16 | setup_or_device_unavailable | [回执](cases/736b129f4f11172c958e-float16/outcome.json) |
| jinaai/jina-embeddings-v4 | float32 | setup_or_device_unavailable | [回执](cases/736b129f4f11172c958e-float32/outcome.json) |
| hkunlp/instructor-large | float32 | execution_or_evaluation_error | [回执](cases/9007699313e93c3d31b2-float32/receipt.json) |
| nvidia/NV-Embed-v2 | float16 | setup_or_device_unavailable | [回执](cases/cbef59d2303c7961be52-float16/outcome.json) |
| nvidia/NV-Embed-v2 | float32 | setup_or_device_unavailable | [回执](cases/cbef59d2303c7961be52-float32/outcome.json) |
| Qwen/Qwen3-VL-Embedding-8B | float16 | setup_or_device_unavailable | [回执](cases/8b3a05e6d06089063936-float16/outcome.json) |
| Qwen/Qwen3-VL-Embedding-8B | float32 | setup_or_device_unavailable | [回执](cases/8b3a05e6d06089063936-float32/outcome.json) |
| vidore/colpali | float32 | execution_or_evaluation_error | [回执](cases/1da549d9538e0dc2e853-float32/receipt.json) |
| Alibaba-NLP/gte-Qwen2-7B-instruct | float16 | setup_or_device_unavailable | [回执](cases/50ef5cf7489f5e9fbd33-float16/outcome.json) |
| Alibaba-NLP/gte-Qwen2-7B-instruct | float32 | setup_or_device_unavailable | [回执](cases/50ef5cf7489f5e9fbd33-float32/outcome.json) |
| nvidia/NV-Embed-v1 | float16 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/83c5d5306d5ddfeea7a0-float16/outcome.json) |
| nvidia/NV-Embed-v1 | float32 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/83c5d5306d5ddfeea7a0-float32/outcome.json) |
| Qwen/Qwen3-Reranker-0.6B | float32 | execution_or_evaluation_error | [回执](cases/b848663c50f907ef5df3-float32/receipt.json) |
| Salesforce/SFR-Embedding-Mistral | float16 | setup_or_device_unavailable | [回执](cases/a17f31746f7afc1240dc-float16/outcome.json) |
| Salesforce/SFR-Embedding-Mistral | float32 | setup_or_device_unavailable | [回执](cases/a17f31746f7afc1240dc-float32/outcome.json) |
| Qwen/Qwen3-Reranker-8B | float16 | setup_or_device_unavailable | [回执](cases/324f2926a5961b7095e3-float16/outcome.json) |
| Qwen/Qwen3-Reranker-8B | float32 | setup_or_device_unavailable | [回执](cases/324f2926a5961b7095e3-float32/outcome.json) |
| openbmb/MiniCPM-Embedding | float16 | setup_or_device_unavailable | [回执](cases/1de14c6a782beba3d0cd-float16/outcome.json) |
| openbmb/MiniCPM-Embedding | float32 | setup_or_device_unavailable | [回执](cases/1de14c6a782beba3d0cd-float32/outcome.json) |
| Alibaba-NLP/gte-Qwen2-1.5B-instruct | float16 | setup_or_device_unavailable | [回执](cases/42619499af1e875d5c33-float16/outcome.json) |
| Alibaba-NLP/gte-Qwen2-1.5B-instruct | float32 | setup_or_device_unavailable | [回执](cases/42619499af1e875d5c33-float32/outcome.json) |
| Qwen/Qwen3-VL-Reranker-2B | float16 | setup_or_device_unavailable | [回执](cases/f8cbb76e2b74c2796d75-float16/outcome.json) |
| Qwen/Qwen3-VL-Reranker-2B | float32 | setup_or_device_unavailable | [回执](cases/f8cbb76e2b74c2796d75-float32/outcome.json) |
| BAAI/bge-multilingual-gemma2 | float16 | setup_or_device_unavailable | [回执](cases/6ee9f539fb4de219a918-float16/outcome.json) |
| BAAI/bge-multilingual-gemma2 | float32 | setup_or_device_unavailable | [回执](cases/6ee9f539fb4de219a918-float32/outcome.json) |
| Octen/Octen-Embedding-8B | float16 | setup_or_device_unavailable | [回执](cases/8216d31e804af44270ff-float16/outcome.json) |
| Octen/Octen-Embedding-8B | float32 | setup_or_device_unavailable | [回执](cases/8216d31e804af44270ff-float32/outcome.json) |
| nvidia/llama-embed-nemotron-8b | float16 | setup_or_device_unavailable | [回执](cases/ccdd37ff7dae02d776fa-float16/outcome.json) |
| nvidia/llama-embed-nemotron-8b | float32 | setup_or_device_unavailable | [回执](cases/ccdd37ff7dae02d776fa-float32/outcome.json) |
| microsoft/harrier-oss-v1-27b | float32 | setup_or_device_unavailable | [回执](cases/61327b6d9a9090a3920a-float32/outcome.json) |
| zeroentropy/zerank-2-reranker | float16 | setup_or_device_unavailable | [回执](cases/3d53a5427bb0e2281211-float16/outcome.json) |
| zeroentropy/zerank-2-reranker | float32 | setup_or_device_unavailable | [回执](cases/3d53a5427bb0e2281211-float32/outcome.json) |
| Linq-AI-Research/Linq-Embed-Mistral | float16 | setup_or_device_unavailable | [回执](cases/0a9989de3d8768d99778-float16/outcome.json) |
| Linq-AI-Research/Linq-Embed-Mistral | float32 | setup_or_device_unavailable | [回执](cases/0a9989de3d8768d99778-float32/outcome.json) |
| tencent/WeMM-Embedding-9B | float16 | setup_or_device_unavailable | [回执](cases/0c4197dbc5e7073fb1bd-float16/outcome.json) |
| tencent/WeMM-Embedding-9B | float32 | setup_or_device_unavailable | [回执](cases/0c4197dbc5e7073fb1bd-float32/outcome.json) |
| naver/splade-v3 | float16 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/71243b800d6de3f6c4b2-float16/outcome.json) |
| naver/splade-v3 | float32 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/71243b800d6de3f6c4b2-float32/outcome.json) |
| Alibaba-NLP/gte-Qwen1.5-7B-instruct | float16 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/6542fec87d87a80d0131-float16/outcome.json) |
| Alibaba-NLP/gte-Qwen1.5-7B-instruct | float32 | original_config_runtime_or_checkpoint_unavailable | [回执](cases/6542fec87d87a80d0131-float32/outcome.json) |
| google/siglip2-so400m-patch14-384 | float16 | setup_or_device_unavailable | [回执](cases/45ff87533741c1101ba8-float16/outcome.json) |
| google/siglip2-so400m-patch14-384 | float32 | setup_or_device_unavailable | [回执](cases/45ff87533741c1101ba8-float32/outcome.json) |
| google/siglip-base-patch16-224 | float32 | setup_or_device_unavailable | [回执](cases/e39b8d95e53e7f61b6f1-float32/outcome.json) |
| nvidia/llama-nemoretriever-colembed-3b-v1 | float16 | setup_or_device_unavailable | [回执](cases/db1a53779d8670fe5efc-float16/outcome.json) |
| nvidia/llama-nemoretriever-colembed-3b-v1 | float32 | setup_or_device_unavailable | [回执](cases/db1a53779d8670fe5efc-float32/outcome.json) |
| perplexity-ai/pplx-embed-v1-4b | float16 | setup_or_device_unavailable | [回执](cases/1cc167f3dead39a55bc4-float16/outcome.json) |
| perplexity-ai/pplx-embed-v1-4b | float32 | setup_or_device_unavailable | [回执](cases/1cc167f3dead39a55bc4-float32/outcome.json) |
| Qodo/Qodo-Embed-1-1.5B | float16 | setup_or_device_unavailable | [回执](cases/66cbcee25050e2fca3a4-float16/outcome.json) |
| Qodo/Qodo-Embed-1-1.5B | float32 | setup_or_device_unavailable | [回执](cases/66cbcee25050e2fca3a4-float32/outcome.json) |
| DatologyAI/luxical-one | float16 | execution_or_evaluation_error | [回执](cases/0b730ce6b7dfbdd51f06-float16/receipt.json) |
| DatologyAI/luxical-one | float32 | execution_or_evaluation_error | [回执](cases/0b730ce6b7dfbdd51f06-float32/receipt.json) |
| mixedbread-ai/deepset-mxbai-embed-de-large-v1 | float32 | setup_or_device_unavailable | [回执](cases/33a04f704af52c206f54-float32/outcome.json) |
| allenai/specter2_base | float32 | setup_or_device_unavailable | [回执](cases/e53fb4e33a21bbbab53b-float32/outcome.json) |
