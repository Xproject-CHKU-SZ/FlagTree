# P800 精度验收 · 首批 16 个模型

镜像 `flagtree-p800:eager-20261208-batch4.3` 已安装在四台 P800 服务器上。四台均已核对相同镜像、启动器、共享权重可用性和原批次得分。任选一台有已分配健康空闲卡的服务器，在宿主机 Bash 中运行。容器离线启动，无需切换机器或另装依赖。

~~~text
同一镜像 + 只读模型目录 → 单卡自检 → 16 项完整评测 → 对照 A100 任务得分
~~~

## 直接跑一轮

使用有 Docker 和设备权限的账号。先看调度记录和 `xpu_smi`，排除占用、异常、预留冲突和状态未知的卡。检查失败请暂停使用该卡。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/accuracy16-batch4.3-20261221
bash run16.sh --plan
xpu_smi
read -r -p '输入已分配且健康空闲的物理卡号 ' CARD
bash run16.sh "$CARD"
~~~

每次都会创建新的 `accept16-…` 批次并重新计算。结束后应看到 `selected=16`、`scored=16`、`pass=16`、`pending=0` 和 `complete=true`。`all_prior_preserved` 是 637 项全量字段，不能用于判断这 16 项。只核对精度，不设耗时门槛。

## 查询与重复

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/accuracy16-batch4.3-20261221
bash run16.sh --proof
read -r -p '输入实测时打印的批次名 ' RUN
bash run16.sh --report "$RUN"
~~~

`--proof` 读首批已有回执，`--report` 查指定批次。两者都不运行模型。完整回执在 `/data_427/zhaoweiming/p800-eager-20261208/runs/<批次名>/cases/`。单独运行一个模型时，在核对分配及卡状态后执行以下命令。

~~~bash
cd /data_427/zhaoweiming/p800-eager-20261208/launch/eager-20261208-batch4.3
python3 p800.py "$CARD" check &&
python3 p800.py "$CARD" batch --run "one-$(date +%Y%m%d-%H%M%S)" --only 1
~~~

## 已验证范围

截至 2026-12-21 18:04（北京时间），该镜像在 749 项中已返回 121 项。104 项达标、1 项超限、6 项无有效 A100 基准、8 项执行失败、2 项缺快照，628 项尚未返回。样本在同版已通过模型中选取，覆盖 14 个文本检索、2 个图文检索模型，全部与 12 月 8 日历史得分一致。不能据此推算全量通过率。

原配置 P800 eager，FlagGems 与 F06 关闭。使用 20261119 同批 A100.json 中同模型的 `score_flag_gems_off`。主指标绝对相对偏差严格小于 5% 才达标。原始修订、数据集、主指标、完整回执路径见 [16 项明细](accuracy16.csv)。[同版已通过清单](passed.csv) 和 [四机回读](snapshot.json) 是交付时的快照。扩展到其他模型前请核对适用范围。

|编号|模型|P800|A100|绝对相对偏差|
|---:|---|---:|---:|---:|
|1|sentence-transformers/all-MiniLM-L6-v2|0.55398|0.55398|0.000%|
|2|BAAI/bge-m3|0.62086|0.62086|0.000%|
|6|sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2|0.42514|0.42514|0.000%|
|13|moka-ai/m3e-base|0.52612|0.52612|0.000%|
|14|nomic-ai/nomic-embed-text-v1.5|0.55671|0.5561|0.110%|
|17|shibing624/text2vec-base-chinese|0.24071|0.24071|0.000%|
|22|BAAI/bge-large-zh-v1.5|0.53088|0.53088|0.000%|
|33|BAAI/bge-base-en-v1.5|0.64979|0.64979|0.000%|
|41|intfloat/multilingual-e5-small|0.61872|0.61872|0.000%|
|45|maidalun1020/bce-embedding-base_v1|0.56664|0.56664|0.000%|
|46|intfloat/multilingual-e5-base|0.64935|0.64935|0.000%|
|50|sentence-transformers/LaBSE|0.31461|0.31461|0.000%|
|90|cointegrated/rubert-tiny2|0.13039|0.13039|0.000%|
|94|openai/clip-vit-base-patch16|0.9148|0.9148|0.000%|
|117|jinaai/jina-embeddings-v2-small-en|0.59786|0.59786|0.000%|
|129|OFA-Sys/chinese-clip-vit-base-patch16|0.7928|0.793|0.025%|

服务器上的完整离线镜像归档位于 `/data_427/zhaoweiming/p800-eager-20261208/images/flagtree-p800-eager-20261208-batch4.3.tar`。启动包依赖四机已有的镜像和共享权重。
