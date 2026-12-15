BF16 Bias + GELU fails before launch when either boundary uses ordinary global pointers. Stage eligible unmasked, dense 2D tiles through private memory and descriptor DMA before register promotion. Check row origin, pitch, alignment and the private layout.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. This depends on the in-kernel tensor descriptor conversion. With that conversion in place, all eight boundary cases passed across two shapes, up from two. Eleven compiler checks also passed. The operator test covered 327,680 outputs at `atol=0.03` and `rtol=0.003`. Mixed-output TTIR beyond this reproducer requires separate validation.

Unpack `U14-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```
