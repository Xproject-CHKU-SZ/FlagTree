Fixes {{OFFICIAL_ISSUE_URL_U26c}}

A short copy at the end of a row leaves values from the preceding tile in local memory. Reducing the tile then counts those values again. The original FP16 and BF16 examples both produced 600 incorrect row sums.

## Change

Record the full segment length and valid count in the per-core DMA plan. Drain a short LM DMA before filling its uncovered suffix, including a transfer ending in the middle of a 16-bit pair. Full segments skip tail stores. An asynchronous copy requires the caller’s normal wait before consumption.

Preserve the host descriptor’s zero/NaN padding mode in the XPU specialization cache key and carry it into TLE copy lowering. Integer descriptors use zero padding. The launcher keeps the cluster base-pointer representation.

```mermaid
flowchart LR
    A["Preserve the descriptor padding mode before lowering it to a pointer"] --> B["Issue DMA for the valid prefix"]
    B --> C["On a short segment wait for LM DMA, then fill the uncovered slots"]
    C --> D["29 of 29 device regressions pass, including zero/NaN and an odd FP16 tail"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| FP16 incorrect rows / 600 | 600 | 0 |
| BF16 incorrect rows / 600 | 600 | 0 |
| First row sum, expected 122,994 | 125,949 | 122,994 |
| Full, partial and empty tile checks | 7/29 passed | 29/29 passed |
| Output guard mismatches | 0 | 0 |

On card 4, replay the original 600 × 40,999 shape with the official build and the single patch, using identical inputs for each dtype. FP16 and BF16 each went from 600 incorrect rows to zero. The 29 elementwise cases cover full, partial and empty tiles, FP16/BF16/FP32/INT32, zero/NaN padding, an outer-dimension tail and synchronous/explicitly waited asynchronous copies. All output guards survived.

The earlier 64 × 1,063 case had 64 incorrect rows per dtype, with a first sum of 6,140 instead of 3,185. The patched version returned 3,185 and zero wrong rows. Validation covers host-descriptor copies from global memory to private LM on KL3.

![P800 results for the official and patched builds](U26c-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](upstream/U26c-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python -m pytest -q test_xpu_descriptor_lm_padding.py
```
