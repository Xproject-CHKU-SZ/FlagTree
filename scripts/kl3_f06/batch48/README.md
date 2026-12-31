# P800 batch4.8 与 F06 融合源码

```mermaid
flowchart LR
    A[本地 PyTorch 计算图] --> B[graph_fusion]
    B --> C[Inductor 和 Triton]
    D[可选的 F06 搜索与回放] -. 显式接入 .-> C
    C --> E[batch4.8 XPU 后端]
```

本分支的 [XPU 后端](../../../third_party/xpu) 采用 P800 镜像 `flagtree-p800:eager-20261208-batch4.8` 对应的源码。镜像基于上游 `4cb78fda4`，XPU 目录的 Git 树为 `38337710d8cad2ebe336192e2a18419c2eefb23b`。旧版 XPU 代码见提交 `8ce8a0371a`。本仓库提供源码，镜像、SDK 和模型需由运行环境提供。

## 选择入口

- 日常使用从 [fusion.compile](../../../python/triton/experimental/fusion.py) 或 [graph_fusion](../../../python/triton/experimental/graph_fusion) 进入。XPU 的打包配置包含这两个入口，以及运行时需要的 C 与 XPU 源文件。保留独立的 [F06 包](../../../packaging/f06)。
- [joint_search](../joint_search) 包含本地开发中的搜索、代码生成、回放和测试。上层目录的说明和构建脚本还记录了早期版本，部分脚本需要对应版本的输入文件。
- 本目录是 batch4.8 外置融合运行代码的独立快照，包含 [图选路](f06_total_route.py)、[分块](f06_full_tile.py)、[回放](f06_edge_replay.py)、[资源估计](ft_physical.py) 和 [DMA 调度](ft_dma_local.py)。各模块按同目录导入。它与开发目录的行网格和回放参数不同，分别在独立进程中使用。整模评测还需要外部模型适配器、数据和运行器。

## 在仓库根目录做主机检查

使用安装了项目依赖的 Python 环境。以下检查不需要发射 XPU 内核。

```bash
python3 scripts/kl3_f06/joint_search/check_edge_search.py
python3 scripts/kl3_f06/joint_search/check_full_cover.py
python3 scripts/kl3_f06/joint_search/check_edge_replay.py
python3 scripts/kl3_f06/joint_search/check_replay_buffers.py
python3 scripts/kl3_f06/joint_search/check_entry_policy.py scripts/kl3_f06/batch48
```

接入整模前请核对以下条件。

- 外置优化需要显式启用。`ft_dma_local.py` 校验实际的原生库和后端摘要。自行重编译后摘要可能不同，保留原校验。启用 LLVM 优化还需要与镜像匹配的 XTDK LLVM 19 和同目录的 `lm-opt`。本地 [构建脚本](build.sh) 记录了编译参数，其中工具链目录按本机环境设置。
- 此版本保留原版 batch4.8 行为。它早于上游 #2087 和 #2042 的单元素扫描修正。单元素扫描的核索引可能被折叠，多核写回前需要额外验证。合入含 #2087 的主线时还要核对循环切分后的 Softmax 行号。
