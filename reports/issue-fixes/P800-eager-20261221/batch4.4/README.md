# P800 eager 复测镜像 batch4.4

`flagtree-p800:eager-20261208-batch4.4`。四机均已核对版本和基础检查。模型与数据从四机共用的只读目录加载。保留原版和证书修订版，三个版本的得分分别记录。

~~~text
12 月 8 日汇总 → 对照模型修订、适配器和任务配置 → 新容器重新评测 → 同批 A100 对照
                  ├─ 74、92、143 先在同一张卡上重新召回，再重排
                  ├─ 101 恢复 certifi 的公共 CA 文件，另验任务精度
                  ├─ 109 恢复 eager 模式，避免进入 TorchDynamo 编译
                  └─ 165 对照多向量模型适配器，核验实际执行路径
~~~

## 在任意一台服务器上运行

先在宿主机检查镜像、模型和独立补测的进展。`plan` 只核对资源。`report` 仅汇总已经生成的回执。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.4
sudo docker image inspect --format '{{.Id}}' flagtree-p800:eager-20261208-batch4.4
python3 p800.py plan --only 74,101,109,165
python3 p800.py report --run eager1208-recheck-20261221-b44 --only 74,101,109,165
~~~

独立运行时，先用 `xpu_smi` 和调度记录核实分配、空闲情况及异常卡清单，跳过异常、占用、预留和状态不明的卡。检查失败就停用该卡。每次复测使用新批次名。

~~~bash
read -r -p '已分配的健康空闲物理卡号 ' CARD
RUN="repeat-b44-$(date +%Y%m%d-%H%M%S)"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$RUN" --only 74,101,109,165
~~~

[四机分片、全量批跑和恢复命令](P800-四机全量运行指南.md)。结果保存在 `/data_427/zhaoweiming/p800-eager-20261208/runs/<批次名>/cases/`。

## 修订依据和验收

- 沿用 12 月 8 日汇总对应的 P800 eager 路径，FlagGems 与 F06 关闭。按当时的 `benchmark.py` 和 `run_adapter.py` 设置 `TORCH_COMPILE_DISABLE=1`、`XMLIR_ENABLE_MOCK_TORCH_COMPILE=false`。沿用 `/opt/dec08` 中历史运行库和证书修订版的 certifi 文件。
- 按 `20261119/昆仑芯P800.json` 中的模型修订和适配器记录校验 28 项。该文件提供的是已发布结果，无法据此还原每次运行的内部路径。165 号原镜像测得 0.00753，历史值为 0.80976。适配器对齐后仍需用实卡得分验证。
- 按 `x-benchmark/assets/eval_config.json` 指定的依赖，为 74、92、143 分别重新运行 40、35、101 号召回模型。每次使用独立预测目录，校验任务、数据集版本和设备，记录产物摘要。重排只读本次生成的候选。
- 以同批 `A100.json` 的 `score_flag_gems_off` 为准，严格要求相对误差绝对值小于 5%。缺基准或基准为零记为不可比，缺任务得分记为未完成。原批次与补测分别统计，历史得分只用于比较。镜像可用性、设备自检和整模得分分别验收。

[四机校验记录](release.json)
