# P800 batch4.3-ca1 证书修订版

四台服务器均已安装 `flagtree-p800:eager-20261208-batch4.3-ca1`，镜像 ID 为 `sha256:b2dd7b63207dd9ba51506c1ab352db96275c9a064c7fcfad962602af2150a51e`。原镜像 `flagtree-p800:eager-20261208-batch4.3` 保留。

~~~text
原镜像 → 还原 certifi 公共 CA 文件 → 四机离线客户端检查 → 单独复测证书相关模型
~~~

修复了 certifi 2025.7.14 包中的 `cacert.pem` 缺失。文件来自原 P800 环境，大小为 290,057 字节，按同版本包发行记录校验 SHA-256。四台使用无外部挂载的离线容器验证了 146 个公共根证书，均可创建 HTTPX 和 Hugging Face Hub 客户端。无需修改 SSL 设置，模型和评分逻辑沿用原镜像。客户端检查与实卡得分分别验收。

## 使用

在四台任一宿主机，先只读核对本机版本、模型和已返回的结果。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.3-ca1
sudo docker image inspect --format '{{.Id}}' flagtree-p800:eager-20261208-batch4.3-ca1
python3 p800.py plan --only 101
python3 p800.py report --run eager1208-rest738-certifi-20261221-b43ca1 --only 101
~~~

独立复测时先用 xpu_smi 和调度记录确认卡已分配给本任务，无异常、无占用、无预留冲突。检查失败时不要运行模型。原始回执保留在 `/data_427/zhaoweiming/p800-eager-20261208/runs/eager1208-rest738-certifi-20261221-b43ca1/cases/`。

~~~bash
read -r -p '已分配的健康空闲物理卡号 ' CARD
RUN="repeat-ca1-$(date +%Y%m%d-%H%M%S)"
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "$RUN" --only 101
~~~

[四机批跑与恢复指南](P800-四机全量运行指南.md) · [四机发布校验](release.json)

请用本目录的启动器。独立补测只纳入原批次中因缺少证书文件而失败的模型。其他模型继续按 batch4.3 运行。报告按版本分开汇总。
