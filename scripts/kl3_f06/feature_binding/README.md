# F06 的动态输入识别

SentenceTransformer 的真实 `encode()` 会把输入封装为 `BatchFeature`。
在使用的 Torch 2.9 环境里，默认 pytree 遍历将它当作一个叶节点，动态标记找不到任何张量。不同长度因此各自编译。

```mermaid
flowchart LR
  A[encode] --> B[BatchFeature]
  B --> C[遍历映射中的张量]
  C --> D[标记批次和词序维度]
  D --> E[复用符号图]
  E --> F[F06 选整图]
  F --> G[FlagTree 调优适用内核]
```

`build_features.build(parent, delegate=True)` 为协同运行器生成文件，传入 `False` 则生成 F06 对照。
两组都沿用实际输入、弱动态标记和原重编译预算。遍历只读，不改变对象类型、别名或张量布局。
此前的固定版本运行器及其验证清单继续按原哈希保留。

在生成目录加入 Python 导入路径后运行 `check_features.py`，可检查 17 种长度、同一张量多次出现、循环引用、非连续布局及异常后的标记还原。
主机验证与实卡回执分开记录。
