The [earlier clarification](https://github.com/flagos-ai/FlagTree/issues/1111#issuecomment-5565972724) distinguishes the main-tree implementation from the Ascend namespace. Here is a check of the XPU-specific namespace.

On KL3/P800 the XPU DSA namespace also lacks `local_ptr`. In an XPU build of FlagTree, the following check returned `False` on November 29. The exported names included `alloc`, `copy`, `fill`, `subview`, `to_buffer` and `to_tensor`. The XPU namespace on the December 4 main revision still has the same exports. [Test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11) · [Current XPU DSA exports](https://github.com/flagos-ai/FlagTree/blob/aebed78849f43eb428303472125a956dd118e404/third_party/xpu/python/triton/experimental/tle/language/dsa/__init__.py)

```python
from triton.experimental.tle.language import dsa
print(dsa.__all__)
print(hasattr(dsa, "local_ptr"))
```

Could the documentation specify which backends support constructing an indexed pointer view over a DSA allocation? The XPU probe covers the exported API. Equivalent indexing and read/write behavior on XPU DSA buffers still needs device validation.
