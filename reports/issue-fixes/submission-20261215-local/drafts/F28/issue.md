**P800 原生 FP32 LayerNorm 在高偏置、小方差输入上产生非正方差和错误输出。**

**定位**　XDNN 的 `layer_norm_fwd<float,float>` 统计路径存在方差相消。直接调用 SDK 和通过 XPyTorch 调用，输出一致。

**后果**　137 × 832 样本有 107,742 / 113,984 个输出超差。每行减去首元素后，按平移后的实际输入重算参考，超差降至 0。两条原生入口各通过 8/16 组固定输入。

**预期**　用实际 FP32 输入计算总体方差，保留小的正方差，并核对均值、倒标准差和仿射输出。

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
