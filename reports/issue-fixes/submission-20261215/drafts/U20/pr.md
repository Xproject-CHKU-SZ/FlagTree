The LayerNorm forward tutorial loses precision when each row has a large common offset. Subtract the first value of the row before computing its mean and variance. Normalize in centered coordinates and restore the origin when saving the mean.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. In the 512 × 1024 FP32 case with identity affine parameters, 191 of 524,288 values exceeded tolerance against CPU FP64 on the baseline and zero did after centering. The random affine control passed on both. Validation covered the tutorial forward pass only.

Unpack `U20-repro.zip` in a clean directory with the build under test installed.

Set `FLAGTREE_SRC` to the source checkout under test.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```
