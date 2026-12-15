A three-stage reduction with 32 bytes per core produces a scalar GEP in the wrong address space. Carry the active rotating buffer’s LLVM pointer type into the GEP so it retains address space 2.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. All six FP32 cases passed for 32 or 64 bytes per core and one to three pipeline stages. All 64 row sums matched in each case.

Unpack `U27a-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
