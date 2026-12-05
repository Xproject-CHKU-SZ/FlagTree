Document a writeback sequence for tile-shaped outputs. Store the converted BF16 result into local memory, then use a DMA copy to an output descriptor with the actual pitch and offsets.

## Validation

On the same backend the ordinary global store failed in dtype conversion. The descriptor path had zero out-of-tolerance elements and preserved the sentinels. An experimental dtype change allowed the ordinary kernel to compile, but it still failed at device synchronization. The compiler issue remains open.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
