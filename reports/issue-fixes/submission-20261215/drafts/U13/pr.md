A pitched BF16 copy fails during XPU-to-LLVM conversion when the kernel builds the descriptors. Lower `tt.make_tensor_descriptor` when its converted base pointer type matches the converted descriptor type. DMA already receives the extent, offsets and pitch separately.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. With source and destination pitches of 144 and 160, all 15 × 128 copied values matched, including the nonzero column offset. Guard regions were unchanged.

Unpack `U13-repro.zip` in a clean directory with the build under test installed.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```
