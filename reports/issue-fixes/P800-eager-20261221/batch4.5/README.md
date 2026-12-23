# P800 eager 复测镜像 batch4.5

`flagtree-p800:eager-20261208-batch4.5`。四机均已核对版本和基础检查。使用各机本地镜像和同一份只读模型快照，继承 batch4.4 的证书、原生 eager 参数、适配器校验和 ViDoRe 两阶段评测。四台机器可用同一条命令更换模型。

~~~text
确认版本和权重 → 核对调度与卡状态 → 原生检查 → 整模前向 → 原任务打分
                                            ├─ 192、217 核对临时缓存映射
                                            └─ 101、165、192、217 对照历史前向
~~~

## 任意一台宿主机独立运行

使用有 Docker 和设备操作权限的账户。先看调度记录和 `xpu_smi`，只选择已分配、空闲、健康的物理卡。排除异常、占用、未分配或状态未知的卡。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.5
sudo docker image inspect --format '{{.Id}}' flagtree-p800:eager-20261208-batch4.5
python3 p800.py plan --only 101,165,192,217
xpu_smi
read -r -p '已分配的健康空闲物理卡号 ' CARD
RUN="repeat-b45-$(date +%Y%m%d-%H%M%S)"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$RUN" --only 101,165,192,217
python3 p800.py report --run "$RUN" --only 101,165,192,217
~~~

[四机分片与全量命令](P800-四机全量运行指南.md)。同一批次的四个分片共用一个新运行标签。请勿覆盖原来的分片记录。补测标签为 `eager1208-recheck-20261221-b45`，回执在 `/data_427/zhaoweiming/p800-eager-20261208/runs/<批次名>/cases/`。

## 修改依据

- 217 号发布者在首次打分中请求 `zeroentropy/zerank-1-small`，192 号请求 `zeroentropy/zerank-1`。历史离线审计与 `recover_matching_snapshot.py` 确认了对应修订。先核验每个仓库的模型修订、发布者脚本和配置摘要，再在本次容器的临时目录使用同一份快照。缺文件、摘要变化或名称冲突都会终止评测。
- 101、165、192、217 号的历史 `all-local-fixes/evidence/.../local-off/state.json` 记录了适配器、依赖版本、3 次预热、10 次测量和 FP16 转换结果。恢复 `adapter.py` 的种子 17 和相同前向次序，记录末轮公开特征的 SHA-256 后执行完整任务。这些历史前向记录与 12 月 8 日汇总得分来源分开核对，无法证明差异的唯一原因。
- 本次为原配置 P800 eager，FlagGems 和 F06 关闭。按同批 `A100.json` 的 `score_flag_gems_off` 验收，绝对相对误差严格小于 5% 才算达标。缺分保持待评测，缺基准或基准为零保持不可比。预检、可启动、前向成功和整模达标分开记录。

[四机校验记录](release.json)
