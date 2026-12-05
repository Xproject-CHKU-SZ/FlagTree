Stage bin/llvm-link when the selected LLVM 19 SDK contains the executable. Include the staged file in XPU wheel package data so that the raw-payload merger can invoke the matching linker.

## Validation

With the SDK dated 20261012, all eight raw vector-add cases failed at payload merge with the baseline layout. A component wheel built with these rules contained the SDK executable with a matching SHA-256. Using that executable, the same eight cases passed. The wheel test covered the linker component. A full distribution wheel remains to be tested. On the PR base, a host-side staging test also checked all four combinations of linker availability, staging and package-data registration used by the reproducer.

```bash
TRITON_XPU_ARCH=3 python -m pytest -q third_party/xpu/test/tle_raw/vector_add/test_tle_raw_vector_add.py
```

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).

The earlier XPU sync documented the reduced tool set in the 20260916 package. The optional staging rule also handles SDKs that omit the linker. Archive identity for the later toolchain is tracked separately. [Earlier package scope](https://github.com/flagos-ai/FlagTree/pull/1330) · [Archive tracking issue](https://github.com/flagos-ai/FlagTree/issues/1703)
