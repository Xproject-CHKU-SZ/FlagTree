Add a lowering for tt.make_tensor_descriptor when the converted base pointer matches the converted descriptor type. The tested DMA consumer carries its extent, pitch and offsets separately. The regression copies a BF16 region between buffers with different pitches and checks the untouched elements as well.

## Validation

The baseline failed before launch in ConvertTritonXPUToLLVM. The patched kernel copied the 15 × 128 region and preserved the surrounding sentinels. Coverage is specific to this pitched DMA consumer.

```bash
python -m pytest -q third_party/xpu/python/test/unit/language/test_tle_in_kernel_descriptor.py
```

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
