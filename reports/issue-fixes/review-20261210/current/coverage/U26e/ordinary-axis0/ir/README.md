# Ordinary XPU axis-zero reduction in UnrollControl

Replay the saved pass input using a Python interpreter compatible with the native module (Python 3.10 for this build). The script writes a snapshot even when verification fails. Run each replay in a separate process.

```sh
python replay.py /path/to/official/libtriton.so before.mlir base-after.mlir
python replay.py /path/to/patched/libtriton.so before.mlir candidate-after.mlir
```

The first command exits 1 at the same-shape verifier. The second exits 0. Build digests, exact pass options, source links and the two actual conversion signatures are in [one-pass.json](one-pass.json).

| Point in the pipeline | Operand reaching the axis-zero reduction | Input and result lengths of the output layout conversion |
|---|---|---|
| Before UnrollControl | The outer loop visits eight rows, each with shape 1×1024 | 1024 → 1024 |
| After the official pass | An added inner loop folds eight independent 1×128 column slices with the sum combine operation | 128 → 1024 |
| After the revised pass | The original row loop and 1×1024 operand survive | 1024 → 1024 |

The combine on independent column slices is the first semantic error. The verifier reports the following layout conversion because its shape contract requires equal input and output shapes. Source references point to the exact official commit. The patch tested by this replay contains only the UnrollControl change. Device results for the complete U26e patch are recorded separately.

The [26-line standalone fixture](minimal.mlir) keeps an initialized private input allocation, a private output allocation, the row loop, a load, the reduce, the layout conversion and a store. It removes kernel arguments, global addressing and both DMA operations. Use it in place of `before.mlir` in the same two commands. Its official [failed snapshot](min-base-after.mlir) and [patched snapshot](min-candidate-after.mlir) reproduce the same 128-versus-1,024 difference.
