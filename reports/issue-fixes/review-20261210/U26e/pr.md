Fixes {{OFFICIAL_ISSUE_URL_U26e}}

An ordinary FP32 reduction of an 8 × 1,024 tile along axis zero must return 1,024 independent column sums. The compiler folded those columns into 128 slots and failed verification. This change preserves each output column and also corrects the tested TLE column-reduction paths.

## Change

- In `UnrollControl`, fold successive last-dimension slices only when that dimension is the reduction axis. Preserve the row loop and all output columns for an axis-zero reduction.
- Size and index the single-result per-core loop cache using the slots actually packed on that core. An allocation-only check for 1,024 FP32 columns changes from 262,144 to 4,096 bytes.
- Align vector scratch to 64 bytes and restrict horizontal vector reductions to a contiguous last axis. Match two-dimensional DMA and compute layouts, assign narrow-column writes to the owning core, and rebuild side-effect-free integer indices in the consuming layout.

```mermaid
flowchart TD
    A["Ordinary XPU reduction"] --> B{"Is the sliced dimension reduced?"}
    B -->|"Yes"| C["Use the existing within-core fold"]
    B -->|"No"| D["Keep separate output columns and the original row loop"]
    D --> E["8 × 1024 input yields 1024 columns per program"]
    F["TLE tiles: aligned scratch and matching DMA/index ownership"] --> G["90 TLE regressions"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Ordinary FP32 8 × 1,024 column reduction | Compile failure | 131,072 / 131,072 exact |
| Ordinary numerical cases | 6/48 passed | 48/48 passed |
| TLE numerical cases | 21/90 passed | 90/90 passed |
| Cold-cache full suite on card 6 | — | 144 passed in 50.48 s |

The original ordinary case launches 128 programs over 1,048,576 FP32 inputs. Cards 4 and 6 loaded the same saved binary and identical inputs. On each card all 131,072 column sums matched CPU FP64 and same-card eager FP32 exactly, with input and output guards intact. The same valid pass input changes from an invalid 128-to-1,024 layout conversion to a 1,024-to-1,024 conversion.

The 48 ordinary numerical cases cover sum/max, FP32/FP16/BF16 inputs with FP32 arithmetic, positive and negative values, and contiguous/pitched rows. The 90 TLE cases include 72 shape/axis/dtype/operation combinations, nine pitched-DMA cases and nine computed-index cases. Together with six host checks, the original test order passed 144/144 from an empty cache on card 6. A separate ordinary FP32 8 × 2,048 run also matched all column sums.

On card 7 a later three-element eager-add probe timed out during synchronization before a reduction launched. The card-specific runtime cause remains unresolved. Fixed-binary replays and stage traces are included under `ordinary-axis0/card-comparison/` in the attachment.

![P800 results for the official and patched builds](U26e-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](upstream/U26e-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```
