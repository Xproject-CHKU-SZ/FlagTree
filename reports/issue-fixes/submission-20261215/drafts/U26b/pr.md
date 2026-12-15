A private local-memory load can change pointer layout without converting its mask and fallback. This can fail verification or select the wrong value. Propagate the layout to both operands and exclude predicated reads from unguarded vector and broadcast fusions.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. All 13 tests passed, including eight configurations of the original row reduction with zero wrong rows. The change targets private local-memory consumers. Predicate handling on global-to-local DMA is tracked separately in #1720.

Unpack `U26b-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```
