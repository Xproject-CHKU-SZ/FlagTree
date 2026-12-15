Following the backend distinction in [the earlier clarification](https://github.com/flagos-ai/FlagTree/issues/1111#issuecomment-5565972724), the XPU-specific DSA namespace also lacked `local_ptr` on the November 29 P800 build. The December 10 XPU source exports additional math functions, but still provides no `local_ptr` attribute. [Historical revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11) · [XPU exports on main](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/python/triton/experimental/tle/language/dsa/__init__.py#L13)

```mermaid
flowchart TD
    A["Inspect the XPU-specific DSA namespace"]
    B["Historical P800 check returned False"]
    C["The December 10 build omits local_ptr"]
    D["Document backend support and clarify indexing and read/write semantics."]
    A --> B --> C
    C -.-> D
```

```python
from triton.experimental.tle.language import dsa
print(dsa.__all__)
print(hasattr(dsa, "local_ptr"))
```

Could the documentation specify which backends support indexed pointer views into a DSA allocation? Indexing and read/write semantics on XPU DSA buffers would need separate device validation.

## December 10 verification on official main

On this P800 build the XPU-specific DSA namespace imports and still has no local_ptr attribute. [FlagTree 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)
