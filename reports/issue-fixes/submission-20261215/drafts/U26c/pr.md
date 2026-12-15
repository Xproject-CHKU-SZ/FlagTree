A short descriptor copy leaves stale data in the tail of local memory. Record the full segment length and valid prefix, drain the short transfer, then fill the remaining positions according to the descriptor’s zero or NaN padding mode. Full segments skip the extra stores.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. The 600 × 40,999 row-sum case went from 600 incorrect rows to zero in both FP16 and BF16. The separate padding suite improved from 7/29 to 29/29. This covers host descriptors and cluster transfers to private local memory.

Unpack `U26c-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python -m pytest -q test_xpu_descriptor_lm_padding.py
```
