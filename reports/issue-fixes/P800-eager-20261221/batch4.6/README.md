# P800 eager 复测镜像 batch4.6

`flagtree-p800:eager-20261208-batch4.6`。四机均已核对版本和基础检查。继承 batch4.5 的离线证书、eager 环境、两阶段检索和私有缓存修复。新版本关注 101 和 309 号 Jina Omni 的图片输入，以及用 101 号召回的 143 号重排。

~~~text
固定修订的 Jina 模型 → 原公开前向 → MTEB 自带 JinaV5OmniWrapper
                                    ├─ Document ← 原始图片
                                    └─ Query    ← 检索文本
                                  → 同一数据集与主指标
~~~

## 在四台机器中的任意一台运行

宿主机执行。结合调度记录和 `xpu_smi`，只选已经分配、健康、无占用的卡。异常、占用、预留冲突和状态未知的卡均跳过。原生检查失败即停止。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.6
sudo docker image inspect --format '{{.Id}}' flagtree-p800:eager-20261208-batch4.6
python3 p800.py plan --only 101,143,309
xpu_smi
read -r -p '已分配的健康空闲物理卡号 ' CARD
RUN="repeat-b46-$(date +%Y%m%d-%H%M%S)"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$RUN" --only 101,143,309
python3 p800.py report --run "$RUN" --only 101,143,309
~~~

[批量运行所有模型、分片和恢复](P800-四机全量运行指南.md)。独立补测批次为 `eager1208-recheck-20261221-b46`，回执在 `/data_427/zhaoweiming/p800-eager-20261208/runs/<批次名>/cases/`。

## 改动与验证依据

- 101 号在 4.3-ca1 上补齐证书后仍超限。4.5 对齐前向设置后，公开样例的特征接近历史记录，整模 ViDoRe 得分仍只有 0.00370。
- MTEB 注册表里的 Jina 模型修订与固定快照不一致，离线加载失败后通用回退把图片封装成字典。对 101、309 号的同图对照显示，发布者把该输入识别为文本。改为向 MTEB 2.23.0 的原生封装器传入已核验的原模型实例，保留原图和查询角色。没有另取权重或改动数据集和评分算法。
- 启动器核对实际传入图片、文本以及各自角色并计数，使用原配置 P800 eager，关闭 FlagGems 和 F06。整模回执按 20261119 同批 A100 关闭 FlagGems 的得分判定，绝对相对误差严格小于 5%。缺分与不可比分开记录。离线输入对照验证不代表实卡达标。

[四机校验记录](release.json)
