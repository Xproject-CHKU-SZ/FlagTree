Narrow the guarantee in the reduction guide to the lanes left unwritten by a short copy into a reused LM tile. Clearing that tile before the copy initializes those lanes to zero.

## Validation

On the 64 × 1063 short-tail input, both BF16 and FP16 produced 64 wrong row sums, with 6140 in the first row. With pre-clear, all rows matched and the first was 3185. Full-block controls passed in both cases. A separate 600 × 40999 run hit device error 719 before a numerical comparison. The descriptor-padding issue remains open.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
