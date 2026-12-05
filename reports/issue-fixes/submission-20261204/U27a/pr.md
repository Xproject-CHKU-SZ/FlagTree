Use the pointer type already computed for the active buffer when lowering the scalar GEP. With three stages the rotating slot is in shared address space 2.

## Validation

The 32-byte-per-core, three-stage case previously failed while packing LLVM pointers. The 32/64-byte tiles at one, two and three stages all compiled with the patch. Each of the six runs produced all 64 expected outputs.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
