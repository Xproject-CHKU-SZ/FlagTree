# [XDNN] 用移位分块 Welford 稳定 FP32 LayerNorm 的均值和方差

供 XDNN 维护者评审的原型方案，尚未修改厂商实现。

**修改**　先减行首值，再用分块 Welford 合并均值和中心平方和，批量写回统计量。

**原因与影响**　`XDNN · layer_norm_fwd<float,float>`　高偏置、小方差时，平方均值减去均值平方会丢失有效位。原生路径 8 组原输入共 576,865 个输出超差，部分行方差非正。

**验证**　同一组输入，Torch 和 SDK 各通过 8/16，两条路径各有 576,865 个 y 值超差。原型通过 16/16 组固定输入和 24/24 组边界输入。137 行、每轮 32 次调用，取 21 轮中位数。

| 列数 | 原生三输出 µs | 分块 Welford µs | 耗时变化 |
|---:|---:|---:|---:|
| 768 | 4.912 | 5.198 | +5.83% |
| 832 | 7.276 | 5.889 | -19.07% |
| 1024 | 7.301 | 5.930 | -18.79% |
| 1536 | 8.197 | 7.260 | -11.43% |

连续 FP32、列数为 64 的倍数且在 64 至 1536 之间，ε = 1e−5。原型尚未接入厂商库。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · XPyTorch、XDNN SDK 和独立原型

<details>
<summary>验证步骤</summary>

在 P800 上解压 `P800-LayerNorm.zip`，进入 `P800-LayerNorm-FP32`。前两条分别核对 SDK 和 Torch，原版实测均返回 1。第三条单测原型。

```bash
python3 repro.py --backend sdk --suite all --json sdk.json
python3 repro.py --backend torch --suite all --json torch.json
python3 check_welford.py --bench --json welford.json
```

**验证依据**　[F28](../evidence/F28.json)　·　[分项记录](../results.csv)　·　[厂商原型及计时](../LayerNorm.md)　未提供 XDNN 源码补丁。

</details>
