**编译与数值正确性缺陷。** 对私有本地内存调用 `tl.load(ptr, mask, other)`，无效位置应返回 `other`。官方版给指针和结果改了布局，却保留掩码与回填值的旧布局，原始八组行归约中四组报 `mask type matches ptr type` 检查失败。

把掩码和回填值的布局一起修正后，仍需处理忽略掩码的向量读取与广播融合。逐元素选择应一直保留到实际读内存的分支。交错掩码、全假掩码和非零回填可检出这个覆盖缺口。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/lib/Analysis/VectorizabilityAnalysis.cpp)

```mermaid
flowchart TD
    A["私有 LM 的指针、mask 和 other"] --> B["指针改布局，mask / other 仍用旧布局"]
    B --> C["类型检查失败"]
    A --> D["同步布局并保留逐元素条件读取"]
    D --> E["无效位置返回 other，12 项掩码检查通过"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U26b-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

12 个逐元素用例覆盖 FP16/BF16、全真、全假、部分列、交错列、行列组合掩码和非零回填。所有地址都在已分配的 64×128 tile 内，逐项检查输出和首尾保护行。八组原例保留预清零写法。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 原例八种行归约配置 | 4 种编译失败 | 8 种均零错行 |
| 逐元素掩码与回填 | — | 12/12 通过 |
| 合计 pytest 回归 | — | 13 项通过 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，掩码与指针类型不匹配，13 项全失败，原例 4/8 编译失败。应用候选改动后，13/13 通过，其中原例 8 种组合均为 0 错行。
