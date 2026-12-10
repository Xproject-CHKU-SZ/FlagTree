Fixes {{OFFICIAL_ISSUE_URL_M09}}

Automatically generated kernel names can make the backend’s temporary filenames exceed the filesystem limit. The same kernel then fails during assembly caching or object conversion depending on name length.

## Change

Before serializing LLVM IR, rename defined entry symbols longer than 128 UTF-8 bytes to a readable ASCII prefix and SHA-256 digest. Record the original name in metadata. The digest distinguishes names with a shared prefix. Both the assembly cache and ELF conversion use the shortened entry.

```mermaid
flowchart TD
    A["Long entry names reach the cache and ELF tools"]
    B["Rename the LLVM function using a prefix and SHA-256"]
    C["All three kernels returned 128 correct outputs each"]
    D["Keep the original name in metadata and distinguish long entries."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| 12-character entry | 128/128 correct | 128/128 correct |
| 228-character entry | ELF filename too long | 128/128 correct |
| 287-character entry | Assembly-cache errno 36 | 128/128 correct |

The same add-one kernel was compiled and launched under names of 12, 228 and 287 ASCII characters. All three patched launches produced 128 correct outputs. The two long symbols were bounded to 128 bytes and remained distinct.

![P800 results for the official and patched builds](M09-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](M09-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
