Document the natural-exponential expression for FP32 SiLU on KL3. The public libdevice.exp2 expression for the same computation generates double-precision intermediates and a table lookup.

## Validation

With 4,194,304 FP32 elements on one P800, two timings of the public exp2 expression were 15.577 and 15.576 ms. The built-in tl.exp expression measured 0.150 and 0.147 ms. The maximum absolute differences from Torch were 4.77e-7 and zero, respectively. Both expressions ran on the same runtime. The device-library implementation remains open for investigation.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
