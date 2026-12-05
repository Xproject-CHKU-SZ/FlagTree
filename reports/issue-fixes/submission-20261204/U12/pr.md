When the requested target is cuda/86/32, check whether the active driver is XPU and reports KL3 with warp size 1. Use that target for compilation. Perform the driver query only when Torch reports a visible device, preserving offline target construction.

## Validation

On P800 the explicit compatibility target originally selected xpu86, which LLVM 19 rejected. The native and compatibility targets both produced 561 after the change. With no device visible, explicit architectures 3, 86 and 90 could still be constructed. With the card visible, the arch-90 control retained its explicit architecture.

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
