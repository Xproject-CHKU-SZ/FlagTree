The scalar FP32 `erf` reciprocal uses double literals and incurs software FP64 division on KL3. Keep the arithmetic in FP32 and return zero inputs unchanged to preserve the sign bit.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. For 65,536 inputs the median fell from 317.49 to 271.00 µs across 20 paired trials. The maximum absolute error against CPU FP64 increased from 3.03e-7 to 4.49e-7, within the 6e-7 bound used by this test. Signed zero is preserved.

Unpack `M139-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_scalar_erf.py
```

To repeat paired timing, run `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json` with the two rebuilt libraries.
