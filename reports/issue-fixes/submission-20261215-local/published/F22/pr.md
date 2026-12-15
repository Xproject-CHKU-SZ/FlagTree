Fixes #1640

During shared-memory allocation, `BroadcastOp::fold` tries to resize an `f32` splat to a tensor with `vector<16xf32>` elements. The type mismatch triggers an MLIR assertion in `resizeSplat`.

**Fix** · [Compare the element types](https://github.com/f-zhaoweiming/FlagTree/blob/61e442f44ffb1acba334c0753497f14286d2454e/third_party/xpu/lib/Dialect/TritonXPU/IR/Ops.cpp#L315-L322) before resizing. Leave the broadcast in the IR when they differ. Matching types still fold.

**Host checks** · Main hit the assertion on the original online Softmax IR and the [11-line case](https://github.com/f-zhaoweiming/FlagTree/blob/61e442f44ffb1acba334c0753497f14286d2454e/third_party/xpu/python/test/unit/backends/broadcast_splat_fold.mlir). With this PR, both inputs passed verification before and after allocation. The standalone regression passed.

<details>
<summary>Reproduce · XPU host build</summary>

Tested [main 6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) → [PR 61e442f44](https://github.com/flagos-ai/FlagTree/pull/1641/commits/61e442f44ffb1acba334c0753497f14286d2454e). Use the XPU build on the host. No accelerator is required.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q third_party/xpu/python/test/unit/backends/test_broadcast_splat_fold.py
```
</details>
