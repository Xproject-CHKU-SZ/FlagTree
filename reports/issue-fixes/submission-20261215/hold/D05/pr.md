# [BACKEND] Guard XPU global DMA by logical tile ownership

Inactive cores can issue global transfers for columns outside a narrow logical tile. Check row and column ownership before issuing DMA and preserve a valid local view across the branch.

On P800 at `c85deb785` the narrow copy regression improved from 1/4 to 4/4. The two 8 × 8 examples from #1962 each stopped writing 192 extra positions under both initializations. The compile error in that issue was not reproduced.

`python3 -m pytest -q third_party/xpu/python/test/unit/language/test_logical_tile_dma.py`
