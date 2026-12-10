Fixes {{OFFICIAL_ISSUE_URL_U26b}}

A masked read from private local memory must return the requested fallback at every inactive position. The original lowering can fail layout verification. Fixing just the layout also exposes a vector path that reads inactive positions.

## Change

Propagate private-LM pointer layout to both mask and fallback during core tiling. Keep masked reads out of unpredicated vector-load and broadcast fusions. Scalar KL3 lowering reads memory for active positions and returns the requested fallback for inactive positions.

```mermaid
flowchart LR
    A["Match mask, fallback and pointer layouts"] --> B["Keep the per-lane condition during lowering"]
    B --> C["True: read the tile; false: use other"]
    C --> D["12/12 elementwise cases and eight original controls pass"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Eight original reduction configurations | 4 compile failures | 8/8 with zero wrong rows |
| Elementwise masks and fallback values | — | 12/12 passed |
| Combined pytest run | — | 13 passed |

The 12 elementwise cases cover FP16/BF16, all-true/all-false masks, partial widths, alternating columns, combined row/column masks, nonzero fallback values and output guards. Every address is inside the allocated 64 × 128 private tile. Eight original reduction configurations also have zero incorrect rows. The combined pytest run counts these as 12 elementwise tests and one archived-reduction regression.

An additional ordinary global-pointer control retained the same 103 mismatches on the stock backend and the diagnostic candidate. It exercises a separate lowering path.

![P800 results for the official and patched builds](U26b-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](upstream/U26b-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```
