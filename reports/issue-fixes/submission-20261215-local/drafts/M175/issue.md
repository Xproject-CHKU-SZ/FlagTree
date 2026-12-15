**257 个有效样本被计为 258 个，归一化结果随之偏移。**

**定位**　`Mask.cpp` 在多结果归约前将尾部掩码改成整段分支。首元素无效时，空核跳过合并，计数没有保持为零。

**复现**　P800 KL3，257 列、512 列分块。原版 18 组切片均出现错误，639 个有效行计数全部为 258。另 24 组跨精度用例中 12 组失败。只修正窄块搬运和扫描前缀后，归约输出和计数逐位不变。

**预期**　空核贡献为零，每个有效行计数为 257，无效行的哨兵保持不变。

<details>
<summary>在 P800 KL3 上复现</summary>

使用 [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) 对应的 XPU 构建，解压 `M175-repro.zip`。在解压目录对每个构建分别执行以下命令，每轮使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sliced_reduction_dma.py test_mixed.py
python3 -m pytest -q test_d05_moments.py
```

首条命令含 18 组切片和一个汇总 24 个子例的测试。第二条核对同批输入的输出、计数和尾部，另存 `extra.json`。两条命令分别执行，保留每轮结果。对照时固定输入种子 463，使用 FP32、FP16 和 BF16 输入，按实际操作数复算设备 eager FP32 与 CPU FP64。

</details>
