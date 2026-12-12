# FlagTree 日志归档

项目内用同一条逻辑路径引用运行中和已归档的日志。所有示例从仓库根执行。压缩使用 Zstandard 级别 3，按原始字节保留换行、编码、空日志和错误输出。

```text
任务写入   results/<label>/status.json
                       │  退出回执已落盘，写入方已关闭
                       ▼
同目录临时文件 → 解压校验长度和 SHA-256 → status.json.zst
                                              │
原路径读取        LogPath("…/status.json") ◀──┘
```

| 工作 | 逻辑路径 | 物理路径 |
|---|---|---|
| F06 整模 | `review-local/f06-all-models-20261119/results/<label>/status.json` | 同目录的 `status.json.zst` |
| 监控与执行 | 同目录的 `monitor.jsonl`、`run.log` | `monitor.jsonl.zst`、`run.log.zst` |
| 其他实验 | `work/YYYY-MM-DD/<任务>/<运行名>.log` 或该任务既有路径 | 原名加 `.zst` |

## 自动归档

F06 本地 `monitor_case.py` 在结束回执和采样文件关闭后调用 `pack_run`。对于自己启动的前台命令，使用一个全新的日志名，标准输出和错误输出会合并写入。子进程正常或非零退出都会触发归档。

```bash
python3 scripts/log_archive.py run --log "$run_dir/build.log" -- make
```

其他生成器将下面这步放在收尾流程中，等所有写入者退出后执行。只传入自己已关闭的日志文件。续写中的文件、模型数据、业务 JSONL、通用 JSON、退出回执和索引保留原状。

```bash
python3 scripts/log_archive.py pack "$run_dir/worker.log" "$run_dir/events.jsonl"
```

同名存档如已存在，工具会比对内容。内容冲突、源文件变化或解压校验失败时保留明文，避免覆盖。建议为新执行分配独立的运行名。未完成的中断任务应在确认所有写入结束后重试归档。

## 读取与复核

```python
from scripts.log_archive import LogPath as Path
import hashlib
import json

root = Path("review-local/f06-all-models-20261119/results")
for path in root.glob("*/status.json"):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    print(path, digest)
```

`LogPath` 的 `read_bytes()`、`read_text()`、`open()`、`exists()`、`is_file()` 和按上述文件名的 `glob()` 支持明文与压缩文件混用，明文优先。`stat()` 对应实际磁盘文件。内容长度与哈希要从解压流计算。使用 `path.open()`，普通内置 `open(path)`、外部程序和浏览器不会自动解压。

```bash
python3 scripts/log_archive.py cat "$run_dir/run.log"
python3 scripts/log_archive.py verify "$run_dir/run.log"
python3 scripts/log_archive.py with-raw --log "$run_dir/status.json" -- wc -c "$run_dir/status.json"
```

`with-raw` 可重复指定 `--log`，只在只读旧命令执行期间临时提供明文。已有的明文和运行期间被改写的文件都会保留。使用 Python 3.14 内置的 `compression.zstd`，旧版 Python 可使用系统 `zstd`。回归测试运行 `python3 -m unittest scripts.test_log_archive`。

## 2026-12-12 迁移

原始哈希、原名、修改时间和压缩前后字节数见 [迁移清单](../work/2026-12-12/log-archive/manifest.jsonl.zst)。该清单仅覆盖本次 F06 历史日志。之后新增的日志由各任务保留自己的回执。
