Subtract the first element of each row before summing. Compute variance and normalized output in the same centered coordinates, and add the origin back when storing the mean. This reduces cancellation for rows with a large common offset.

## Validation

On a 512 × 1024 FP32 input with unit scale and zero bias, 191 outputs exceeded atol = rtol = 3e-4 against CPU FP64. The centered kernel had zero such outputs. The random-affine case passed before and after. The maximum absolute error in the saved mean fell from 3.55482e-4 to 3.07560e-5. Additional 64 × 1024 tests covered offsets of 1000, 4096 and 65536. Measurements cover the tutorial forward pass.

To compare revisions, extract the forward kernel from each checkout before running the same attached probe.

```bash
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
