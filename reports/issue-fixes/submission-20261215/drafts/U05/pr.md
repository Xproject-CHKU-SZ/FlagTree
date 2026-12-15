Scalar FP32 `tanh` can produce NaN at saturation. Near zero, both scalar and vector paths can lose precision or the sign of zero. Return the input for magnitudes up to 2⁻¹², return signed one for saturated scalar inputs and use a fifth-degree odd polynomial for small vector lanes up to 1/16.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. All four ordinary and TLE configurations passed with 91,136 inputs each. The test checks signed zeros and tiny inputs bitwise, saturated results exactly and NaNs by class.

Unpack `U05-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_kl3_tanh_saturation.py
```
