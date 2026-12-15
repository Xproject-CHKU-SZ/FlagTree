**建议修改**　在 KL3 的 FP32 前向路径先减去行首值。每 64 列分别计算均值及中心平方和，用 Welford 合并各块。归一化保留相对均值，输出均值时加回行首值。批量写回统计量。

**精度**　独立原型通过 16 组固定输入、24 组边界输入。8 组未平移样本的输出超差由原生的 576,865 降为 0。参考为同输入 CPU FP64。

**耗时**　与原生三输出图回放相比，832、1024、1536 列分别减少 21.14%、17.65%、11.29%。768 列增加 7.28%，需单独优化。逐行写回的原型在四个宽度均慢于原生。

**范围**　包内 `welford.xpu` 是独立参考实现。已测连续、64 字节对齐、有仿射的 FP32 输入，列宽为 64 的倍数且在 64 至 1536 之间，ε 为 1e−5。其他形状、反向和厂商库集成都需另验。

<details>
<summary>P800 KL3 复现与原型对照</summary>

解压 `P800-LayerNorm.zip`，在包内源码目录运行。前两条分别验证 XDNN 与 XPyTorch。最后一条需要支持 KL3 TLE raw 的 FlagTree 环境，独立测量原型。

```bash
python3 repro.py --backend sdk --suite all --json sdk-before.json
python3 repro.py --backend torch --suite all --json torch-before.json
python3 check_welford.py --bench --json welford.json
```

输入与环境见包内 `README.md`。原库有失败时前两条返回 1。厂商修复后，SDK 与 PyTorch 均需在 16 组固定输入上全通过。

</details>
