An 8 × 1024 axis-zero reduction shrinks 1,024 independent output columns to 128 slots and fails verification. Fold slices only on the reduction axis. Size the per-core scratch space to the packed values and keep index and DMA ownership consistent for TLE reductions.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. All 131,072 column sums matched with guards intact. The ordinary cases improved from 6/48 to 48/48. All 90 TLE cases and six scratch checks passed, for 144 total. Nested Welford control flow remains outside the tested scope.

Unpack `U26e-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```
