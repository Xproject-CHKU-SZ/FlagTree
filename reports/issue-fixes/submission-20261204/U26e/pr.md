Request 64-byte alignment for the local allocation used by the TLE lowering. The generated vector load requires 64-byte alignment while the baseline alloca guarantees four.

## Validation

On an 8 × 128 FP32 tile, the patch restored all eight last-axis sums. Axis 0 still produced 128 incorrect column sums, including 56 where 3584 was expected. That axis still needs a separate correction to its cross-row mapping. Please keep the reduction issue open.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
