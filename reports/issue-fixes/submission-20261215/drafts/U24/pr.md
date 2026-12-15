The public FP32 `libdevice.exp2` implementation on KL3 returns zero on positive overflow and routes common inputs through software double precision. Reduce the input to an integer exponent and a small residual, use an FP32 polynomial with fused multiply-add, and keep the table near the range boundaries. Return positive infinity for inputs at or above 128.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. Classification mismatches fell from 9,218 to zero across 589,848 inputs. The maximum finite error was 1 ULP. For a 4,194,304-element SiLU kernel, the device median fell from 15.576 to 0.796 ms across 20 interleaved pairs with the same stream and inputs. This covers the public device function. Cluster `tl.exp2` lowering in #1248 uses another path.

Unpack `U24-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_public_exp2.py
```

For paired timing, set `FLAG_FILL_BASE_BC` and `FLAG_FILL_CANDIDATE_BC` to the two independently built cluster bitcodes. Set `FLAG_FILL_RESULT` to a new result JSON path.

```bash
python -m pytest -q test_silu_same_process.py
```
