Long XPU kernel names can exceed a filename limit while caching assembly or converting to ELF. Rename defined entries longer than 128 UTF-8 bytes before serialization. Keep a readable prefix and SHA-256 digest, and record the original name in metadata.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. Entry names of 12, 228 and 287 ASCII characters all compiled and launched. Only the shortest succeeded on the baseline. All 128 outputs per kernel matched.

Unpack `M09-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
