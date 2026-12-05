Correct the explanation in the reduction guide. CoreTiling assigns the cluster layout to the LM pointer and the load result while the mask and other keep their earlier layout.

## Validation

The masked form failed verification in four combinations of BF16/FP16 and 1063/2048 columns. Pre-clearing a fully allocated tile and using unmasked reads produced correct sums for all 64 rows in each combination. The workaround applies where invalid lanes contribute zero. A layout-only candidate still produced 64 wrong short-tail rows in each dtype. Masked-load support remains open.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
