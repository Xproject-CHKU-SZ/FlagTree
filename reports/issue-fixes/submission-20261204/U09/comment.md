The new `reshapeConstYieldOperandsToMatchResults` helper overlaps a P800 Add + LayerNorm failure we measured. Our three verified TTIR inputs capture FP32 splats outside a loop-nested `scf.if`. After slicing, their yielded shapes were 16×1024, 32×512 and 4096×32, while the corresponding result types required 8×1024, 16×512 and 64×32. [Implementation in this PR](https://github.com/flagos-ai/FlagTree/blob/eb0f20c6d442870f791ab066d59765445084bc32/third_party/xpu/lib/Dialect/TritonXPU/Transforms/Legalize.cpp#L1672)

The attached `U09-repro.zip` contains the three inputs and a driver that tests each input again with the condition inverted and the branches exchanged. From the unpacked directory on KL3, run the first command on the historical baseline and the second in a build of this PR.

```bash
TRITON_CACHE_DIR="$(mktemp -d)" python replay_u09.py --expect official --output before
TRITON_CACHE_DIR="$(mktemp -d)" python replay_u09.py --expect patched --output after
```

All six inputs failed legalization on the [historical baseline](https://github.com/flagos-ai/FlagTree/commit/e6a8799cc14819def1bdb8fe68b018fd774fe4c9). An independent local correction produced ELF and XPUBIN for all six. A one-tile readback matched the reference for 65,536 FP32 outputs. Full-grid numerical validation timed out. The six cases have yet to be replayed on the head of this PR. Would these inputs be useful as regression coverage?
