Fixes {{OFFICIAL_ISSUE_URL_U27a}}

A three-stage reduction fails to compile when each core processes a 32-byte tile. The compiler assigned a shared buffer pointer to the default address space during address calculation.

## Change

Use the active buffer’s LLVM pointer type for scalar GEP lowering. In the three-stage case the rotating buffer belongs to address space 2.

```mermaid
flowchart TD
    A["Three-stage scalar GEP requests the wrong address space"]
    B["Use the LLVM pointer type of the active buffer"]
    C["All six configurations return correct sums"]
    D["Covered 32- and 64-byte tiles at one to three stages."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| 32 bytes/core, three stages | Pointer address-space error | 64/64 row sums correct |
| Other five configurations | All correct | All correct |

Each configuration reduced the same FP32 64 × 256 input. All six configurations compiled and returned all 64 expected row sums with the patch.

![P800 results for the official and patched builds](U27a-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U27a-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
