**Review disposition: withdraw this PR candidate.** The two-line change adds the staged linker to the narrow package-data collector. With the upstream source manifest and backend package enumeration in effect, both the unmodified and patched component wheels contain the linker.

```mermaid
flowchart TD
    A["LLVM 19 linker is staged by upstream"]
    B["The narrow collector omits its name"]
    C["Upstream MANIFEST.in grafts third_party"]
    D["Baseline and candidate wheels both contain the linker"]
    A --> B --> C --> D
```

Staging before or after package enumeration gave the same result in the four controls. The isolated collector shows a difference in an artificial package without the upstream manifest. There is no observed improvement in wheel membership in the upstream-layout comparison. The full distribution install remains a separate test. [Package enumeration](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/python/setup_tools/setup_helper.py#L93) · [Source manifest](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/MANIFEST.in)

## December 10 verification on official main

Both upstream-layout component wheels and both patched controls contained the staged linker. On the source-staged official runtime all eight raw vector-add tests passed. Withdraw this pair. [FlagTree 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)
