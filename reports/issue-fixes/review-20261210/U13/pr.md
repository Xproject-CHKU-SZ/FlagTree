Fixes {{OFFICIAL_ISSUE_URL_U13}}

A kernel that builds its own tensor descriptors cannot compile a rectangular BF16 copy between rows with different strides. The compiler stops at descriptor construction before the transfer starts.

## Change

Add a conversion for `tt.make_tensor_descriptor` when the converted base pointer matches the converted descriptor type. The DMA consumer carries its extent, pitch and offsets separately. Register the conversion with the current XPU-to-LLVM patterns.

```mermaid
flowchart TD
    A["In-kernel descriptor construction fails to lower"]
    B["Replace it with the type-matched GM base for DMA"]
    C["Copy and all sentinels match bit for bit"]
    D["Pitched BF16 DMA copy passes on P800."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Pitched 15 × 128 BF16 copy | Descriptor conversion failed | Bitwise match |
| Sentinels outside destination | Kernel not launched | All intact |

The source and destination pitches were 144 and 160 BF16 elements, with nonzero column offsets. The 15 × 128 destination rectangle matched the source bit for bit and all surrounding −17 sentinels survived. Validation covers this pitched DMA consumer.

![P800 results for the official and patched builds](U13-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U13-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
