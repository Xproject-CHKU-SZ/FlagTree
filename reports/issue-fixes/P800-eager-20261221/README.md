# P800 四机共用镜像

## 版本与执行状态

**四台机器的个人默认入口已切换到 [batch4.8](batch4.8/README.md)**。2026 年 12 月 30 日核验。原镜像和工作容器保留，F06 继续外置，#2087 单独验证。

~~~text
~/p800-work          → batch4.8    081ac1bf1e81
~/p800-work-batch4.7 → batch4.7    be0376e89e5b
~~~

[四机切换验收](../../../work/2026-12-27/batch4.8/promote/切换验收.md) · [749 项对照](../../../work/2026-12-27/batch4.8/promote/comparison.csv) · [回执来源与补测](../../../work/2026-12-27/batch4.8/promote/对照来源.md)

20261119 原配置下，两版的 666 项得分逐项相同，631 项达标。保留 9 项超限、26 项缺少非零基准、81 项执行失败和 2 项缺权重。此次未比较性能或 F06 加速比。

### 版本记录

[实卡进展与历史对照](回归核对/README.md) · [batch4.3 的 749 项结果](batch4.3/retest738/models.csv)

~~~text
batch4.3 原始复测
   └─ batch4.3-ca1 补齐 certifi 公共 CA
        └─ batch4.4 对齐 eager 设置和适配器，按原配生成召回
             └─ batch4.5 恢复 ZeRank 离线名称和四项历史前向顺序
                  └─ batch4.7 完整传递 OCR 文本、原图和查询
~~~

四台均已安装下表版本，模型和数据从同一份只读快照加载。每个版本分开留存实测结果。需要重跑修改过的模型时，用对应目录里的启动器和独立批次名。

|镜像版本|运行与校验|实卡结果|
|---|---|---|
|batch4.8（当前）|[入口](batch4.8/README.md) · [四机回读](batch4.8/release.json)|[两版对照](../../../work/2026-12-27/batch4.8/promote/verification.json)|
|batch4.7（保留）|[命令](batch4.7/README.md) · [四机回读](batch4.7/release.json)|[Jina 检索和重排](batch4.7/retest/README.md)|
|batch4.6（停用）|[历史命令](batch4.6/README.md) · [四机回读](batch4.6/release.json)|[Jina 检索和重排](batch4.6/retest/README.md)|
|batch4.5|[命令](batch4.5/README.md) · [四机回读](batch4.5/release.json)|[101、165、192、217 号](batch4.5/retest/README.md)|
|batch4.4|[命令](batch4.4/README.md) · [四机回读](batch4.4/release.json)|[触发补测的模型](batch4.4/retest/README.md)|
|batch4.3-ca1|[证书修复](batch4.3-ca1/README.md)|[证书相关模型](batch4.3-ca1/retest-ca/README.md)|
|batch4.3|[原版启动器](batch4.3/README.md)|[先前 11 项](batch4.3/retest11/README.md) · [剩余 738 项](batch4.3/retest738/README.md)|

## batch4.3 原始复现环境

原始复测在四台服务器使用 `flagtree-p800:eager-20261208-batch4.3`。本版给这 11 项和设备检查配套 12 月 8 日历史环境中的 FlagTree 0.6.1+xpu3.6、XTDK 3.6.0.1、XRE 5.13.0.0。其余 738 项保留原运行库。查看[启动与复测命令](batch4.3/README.md)、[全量批跑说明](batch4.3/P800-四机全量运行指南.md)和[发布清单](batch4.3/release.json)。

[本次实卡状态](batch4.3/retest11/README.md)和[逐模型对照](batch4.3/retest11/models.csv)记录本版的成绩、基准、模型修订、任务与原始证据路径。

~~~text
四机同版 → 共用历史权重 → 占用与自检筛查 → 独占空闲卡 → 完整任务
                                                      ├─ 5 项按 A100 判定
                                                      └─ 6 项仅对照 P800 历史分数
~~~

本批已完成 11/11 项，全部与历史同分。5 项有 A100 基准且全部达标，6 项无 A100 基准。另有 7 项可比的公开输出哈希全部一致。四机共用 `/data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.3/`，可直接阅读 `retest11/README.md`。[实卡核验清单](batch4.3/retest11/verification.json)保留版本、运行路径和文件校验值。

## 738 项分片复测

[四机分片状态与历史 637 项对照](batch4.3/retest738/README.md)和[749 项明细](batch4.3/retest738/models.csv)将上批同镜像的 11 项与新增 738 项分开标记。合并统计时，历史 637 个达标模型只计算 5 个已核验项目和本批的 632 项。

## 版本记录

- [batch3.1 的 9 项实测](batch3/retest11/README.md)和[单独调整 LayerNorm 的对照](batch3/retest11/control.json)保留过渡环境记录。
- batch4 启动检查发现缺少驱动注册文件。恢复后，[batch4.1](batch4.1/retest11/README.md)有 9 项完成评分，另有 1 项未能加载 LoRA。
- batch4.2 属于中间构建，非本批模型的导入作用域存在问题。请跳过该版本。batch4.3 修正了作用域、XMLIR 动态库路径和 LLM2Vec 的 DTensor 加载顺序，使用独立批次验证。

## 旧版 batch2 回退与历史记录

[749 项复现核对](batch/audit749/README.md)记录了 12 月 8 日的历史分数和当前装载情况。交付版中有 5 个原达标模型在分词器初始化时中断。

在任意一台 P800 宿主机上打开 [运行指南](batch/P800-四机全量运行指南.md)，或用下面的命令查看同一份指南。

```bash
sudo docker run --rm --pull=never --network none flagtree-p800:eager-20261208-batch2 guide
```

```text
每台服务器的同版镜像 ── 只读访问共用模型
           ├─ 第一次运行 ── 独立回执
           └─ 重测或并发 ── 另一份独立回执
```

四台共用 [启动脚本](batch/p800.py) 和 [镜像与文件校验记录](batch/release.json)。默认每次实测，`--repeat 3` 连跑三次，`--resume` 仅补跑未完成项，`report --history` 导出所有尝试。批跑所有模型使用 `--scope all`，复测 12 月 8 日原达标集合使用 `--scope pass637`。

[交付核验](batch/交付核验.md)记录实卡重复运行、跨机读回和当前未覆盖的部分。

历史的七模型示例见 [单机示例](P800-镜像运行指南.md)。四机批量评测请用上面的 `batch2` 版。
