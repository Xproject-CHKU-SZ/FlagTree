Limit entry symbols longer than 128 UTF-8 bytes to a readable ASCII prefix and a SHA-256 digest. Rename the defined LLVM function before serializing the module and keep the original name in metadata. The digest distinguishes entries with the same prefix.

## Validation

A 12-character entry ran on the baseline. A 228-character entry failed during ELF conversion and a 287-character entry failed while writing the assembly cache. After rebuilding the Python and native backend, all three kernels returned 128 correct outputs each. Both long symbols were 128 bytes and distinct.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
