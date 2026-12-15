Four fresh grid callbacks returning `(4,)` populated four additional cache entries after four tuple warmups of the same kernel. Resolve the grid once after argument binding and key compilation on the resolved dimensions. Bypass the launcher cache for callable grids to avoid retaining closures.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. Eight warmups now share one entry. All six regressions passed, including changed dimensions, tuple and list returns, reuse across cache modes, launch and closure release.

Unpack `D03-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
python -m pytest -q test_xpu_callable_grid_cache.py
```
