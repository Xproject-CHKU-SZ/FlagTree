Fixes {{OFFICIAL_ISSUE_URL_U14}}

A BF16 Bias + GELU kernel failed to compile on the original shape whenever a load or store used an ordinary global pointer. The compiler rejected the type of that value after register promotion. The all-DMA combination ran successfully.

## Change

Before TLE layout and BF16 register promotion, recognize an unmasked, dense two-dimensional BF16 global tile with a proven row origin, matching row stride and 16-byte base/outer-stride alignment. Require a mutable, unswizzled row-major private allocation of the same shape. Stage the tile through a fresh private allocation and descriptor DMA.

This PR builds on the companion in-kernel descriptor conversion. Apply its incremental diff after that conversion. [Incremental patch](after-U13.patch)

```mermaid
flowchart LR
    A["Dense BF16 global pointer"] --> B["Prove the 2D tile and its row origin"]
    B --> C["Stage through descriptor DMA and private local memory"]
    C --> D["Compare all four ordinary/DMA input and output combinations"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Original 64 × 1,024 shape | 1/4 combinations passed | 4/4 passed |
| Two shapes combined | — | 8/8 passed |
| Outputs outside the stated BF16 tolerance | — | 0 / 327,680 |
| Input and output guards | — | All intact |

The official original-shape run used card 5. The patched matrix ran on card 6 and covered 64 × 1,024 and 32 × 512, two row-block sizes, distinct seeds, a nonzero base offset and four pointer/DMA input-output combinations per shape. The reference evaluates GELU with the same operands on CPU and converts to BF16. Every output satisfied `abs(actual-ref) <= 0.03 + 0.003*abs(ref)`, with a maximum absolute difference of 0.03125.

Eleven compiler controls exercise admission. Ten negative controls preserve their original operation sequence, covering permuted columns, pitched rows, alignment, masks, cache/eviction settings, immutable or column-major allocations and cluster-shared storage.

![P800 results for the official and patched builds](U14-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U14-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```
