Passing `GPUTarget("cuda", 86, 32)` on a P800 selects the nonexistent `xpu86` backend. Resolve this compatibility target to the active driver only when a device is visible and the driver reports XPU KL3 with warp size 1. Preserve offline target construction.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. The explicit and native targets both selected KL3 and returned 561. NVIDIA hardware was outside the test matrix.

Unpack `U12-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
