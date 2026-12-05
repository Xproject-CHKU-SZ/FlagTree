将同一 FP32 加一内核分别命名为 12、228、287 个 ASCII 字符。对编译成功的版本发射内核，与 CPU 对比 128 个结果。

## 预期结果

合法的长 Python 内核名应能编译、发射。不同原始名称仍须区分，短名应保持原样。

## P800 实际结果

12 字符名可发射，128 个结果全对。228 字符名通过汇编缓存写入，在 ELF 转换时由 llvm-objcopy 报 File name too long。287 字符名更早在写 .asm 缓存时触发 errno 36。

## 问题如何发生

```mermaid
flowchart LR
    A["仅改变内核入口名"] --> B["入口名作为文件名及工具临时名前缀"] --> C["228 字符在 ELF 失败，287 字符在缓存失败"]
```


后端将原始符号一直保留到 ELF 工具与汇编缓存，两处都会用它构造文件名。只截断缓存文件名仍会留下 ELF 转换失败。 [官方源码](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/backend/compiler.py#L843)

## 最小复现

将下方文件以所示文件名保存在同一目录，或解压本条复现附件。在安装 FlagTree XPU 的 P800 环境中运行。

```bash
export CUDA_VISIBLE_DEVICES=0 XPU_VISIBLE_DEVICES=0 TRITON_XPU_DEVICE=0
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

<details>
<summary>repro.py</summary>

```python
import json
import os
import tempfile
from pathlib import Path

os.environ.setdefault("TRITON_CACHE_DIR", tempfile.mkdtemp(prefix="flagtree-repro-"))

"""Compile identical kernels with two symbol lengths. Preserve the stage and exception."""
import importlib.util
import os
import traceback
from pathlib import Path

import triton
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource


def probe():
    rows = []
    for index, name in enumerate(("short_kernel", "kernel_" + "x" * 221, "kernel_" + "x" * 280)):
        path = Path(os.environ["TRITON_CACHE_DIR"]) / f"input_{index}.py"
        path.write_text(f"""import triton
import triton.language as tl

@triton.jit
def {name}(x, y):
    i = tl.arange(0, 128)
    tl.store(y + i, tl.load(x + i) + 1)
""")
        spec = importlib.util.spec_from_file_location(f"name_probe_{index}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        item = {"length": len(name), "name_max": os.pathconf(os.environ["TRITON_CACHE_DIR"], "PC_NAME_MAX")}
        try:
            kernel = triton.compile(ASTSource(getattr(module, name), {"x": "*fp32", "y": "*fp32"}),
                                    target=GPUTarget("cuda", 3, 1), options={"num_warps": 4})
            item["binary_bytes"] = len(kernel.asm["xpubin"])
            item["entry"] = kernel.metadata.name
            item["original_name"] = getattr(kernel.metadata, "original_name", None)
            x = torch.arange(128, dtype=torch.float32, device="cuda")
            y = torch.full_like(x, -1)
            kernel[(1, 1, 1)](x, y)
            item["mismatches"] = int((y.cpu() != torch.arange(128) + 1).sum())
        except Exception as exc:
            item.update(errno=getattr(exc, "errno", None), error=str(exc), trace=traceback.format_exc())
        rows.append(item)
    return rows



if __name__ == "__main__":
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(61)
    print(json.dumps(probe(), indent=2, default=str))
```

</details>

## 关键中间产物

```text
12 ASCII   xpubin → P800 launch → 128/128 correct
228 ASCII  llvm-objcopy: File name too long
287 ASCII  make_elf → cache.put(<entry>.asm) → OSError [Errno 36]
```

记录来自实际运行的 Release 脚本。 `evidence/before.json` · `evidence/before.stdout.txt`

## 测试环境

2026-11-29（北京时间），KL3 / P800 单卡，驱动目标 arch=3、warp_size=1。Python 3.10、XPU 版 Torch 2.9.0+cu129、公共 LLVM 22.1.8、设备端 XPU LLVM 19（SDK 20261012）。 [官方基线 92f8c7574](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11)
