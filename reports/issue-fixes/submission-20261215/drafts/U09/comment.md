We reran all three original Add + LayerNorm TTIR cases and their branch-swapped equivalents on [the December 10 baseline containing #1797](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1). All six compiled through IR verification to ELF and XPUBIN. Each full 2048×2048 output was checked on P800 against same-input P800 eager FP32 and CPU FP32 LayerNorm. All 25,165,824 values passed both elementwise comparisons (`atol=rtol=0.0003`). Maximum absolute differences were 2.38e-06 and 2.86e-06, respectively. All trailing guards remained intact.

```mermaid
flowchart LR
    A["Three original TTIR inputs"] --> B["Add three branch-swapped controls"]
    B --> C["Compile six modules on official main"]
    C --> D["Check all 4,194,304 outputs and the guard in every run"]
```

In a KL3 environment, unpack `U09-repro.zip` and run `python -m pytest -q test_branches_full_grid.py`. The archive includes the frozen TTIR, the compilation replay and the device test.
