Fixes {{OFFICIAL_ISSUE_URL_U12}}

Programs that pass the SM86 compatibility target on P800 can fail before launch because the compiler looks for a nonexistent xpu86 target.

## Change

Resolve `cuda/86/32` to the active driver target when Torch reports a visible device and that driver is XPU KL3 with warp size 1. Querying the driver only after the visibility check preserves offline target construction.

```mermaid
flowchart TD
    A["Explicit compatibility target selects xpu86"]
    B["Resolve only with a visible active KL3 driver"]
    C["Both target paths sum to 561"]
    D["Offline target construction and explicit arch 90 stay available."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Explicit SM86 compatibility target | Unsupported xpu86 target | Sum = 561 |
| Native KL3 target | Sum = 561 | Sum = 561 |

The same sum of the first 33 positive integers ran under both requested targets. With this patch both resolved to the active KL3 target and returned 561. The earlier offline controls for architectures 3, 86 and 90 and the visible arch-90 control are recorded in the attachment.

![P800 results for the official and patched builds](U12-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U12-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
