The XPU JIT used callable identity in the specialization key before evaluating the launch grid. Resolve the grid once after binding the kernel arguments and use that tuple for compilation and launch. Callable grids bypass the launcher cache so that a cached launcher cannot retain the closure.

## Validation

Four tuple warmups followed by four fresh callbacks returning the same grid grew the cache from one entry to five. With the patch all eight calls reused one entry and produced identical XPUBIN bytes. The regression also launches the kernel, checks its output and metadata, changes the dimensions and checks that the callback can be collected.

```bash
python -m pytest -q third_party/xpu/python/test/unit/runtime/test_jit.py::test_callable_grid_reuses_resolved_dimensions
```

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
