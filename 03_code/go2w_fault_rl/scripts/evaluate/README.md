# 入口二：评测

现有脚本原样放置。评测程序本体是 `src/eval_tree/source/ca_eval.py`（`python -m source.ca_eval`），这里是围绕它的任务行生成、启动和排队脚本。

| 文件 | 服务器原位置 | 作用 |
|---|---|---|
| `evq_one.sh` | `tmp/g35/evalq/` | **单个评测任务的启动方式**：`evq_one.sh <任务 id> <显卡号>`。从 `jobs.txt` 取一行，查模型表得到运行目录，`cd` 到评测代码树（任务行带 `EVQ_CODE=` 时改用副本树），导出任务行里的环境变量，运行 `ca_eval` |
| `evalq.sh`、`autoadd.py` | `tmp/g35/evalq/` | 积压评测排队器（一次只跑一个、给读点评测和训练让路）与自动追加任务 |
| `gen_jobs.py` | `tmp/g35/evalq/gen/` | 由历史开发集任务行生成镜像核对（B3）、延迟误报闭环（B4）、敏感性（B5）的任务行 |
| `d1_worker.sh`、`d1_worker2.sh`、`ca_worker.sh` | `scripts/cmap/` | 读点评测的工作进程（服务器上读 `scripts/cmap/ca_jobs_d1c.txt`，即本包的 `configs/eval/readpoint_jobs_R18_snapshot.txt`）。任务类型 `kind=rl` 分支用到的 `rl_env.sh`、`rl_models.txt`、`ca_rl_eval.py` 未提供，论文评测的任务行都是 `ca`，不用该分支 |
| `p1b_jobs.py` | `scripts/cmap/` | 由模板生成一个模型的开发集 9 行或专门组合配对评测 5 行 |
| `p0_sets.py`、`ut_p0_sets.py`、`p0_jobs.py`、`g1_dev.py` | `scripts/cmap/` | 评测集（开发、测试、附加）的确定性生成及其测试；早期任务行生成 |
| `b7_gen.py` | `tmp/g35/` | 生成一个模型在测试集或附加评测集上的任务行 |
| `b7_build_valid.sh` | `tmp/g35/` | **测试集任务行实际使用的生成脚本**（只含有效种子的模型），由 `d3a_auto.sh` 从 `b7_build.sh` 改写整机网络列表得到，文件头注释沿用旧文件 |
| `b7_build.sh` | `tmp/g35/` | 上一行的前身；整机网络列表含无效的种子 3，没有用于最终评测 |
| `d3a_auto.sh` | `tmp/g35/` | 测试集放行：主比较与统一输入对照（H1–H4）的判定全部写出并归档后，才生成并排入测试集任务。是"测试集只在判定之后使用"的依据 |
| `extract.py` | `tmp/g35/` | 把评测 `.npz` 抽成只含判读字段的精简文件并校验 |
| `cmp_npz.py` | `tmp/g35/evalq/` | 两个评测 `.npz` 的逐位比较，只输出相同与不同的数组个数和名字 |
| `dead_diag.py` | `scripts/cmap/` | `ca_eval.py` 在 `W_DIAG=1` 时导入的诊断模块；论文评测不用 |

配置：`configs/eval/ca_jobs_g1_template.txt`（开发集 9 块模板）、`cm_models.txt`（模型键表）、`*_snapshot.txt`（实际用过的任务行）。

## 任务行格式

```text
id|ca|模型键|机器人数|环境变量（空格分隔）|ca_eval 参数|模式（逗号分隔）[|优先级|标签]
```

开发集 9 块的机器人数：`fa0 fb0 k10` 各 4000，`w20` 4200，`main0`–`main3` 各 8000，`main4` 6900。

## 怎么用

见 `docs/REPRODUCE.md` 第 2 节的核心命令。各网络必须加的评测前缀在 `configs/networks/*.env` 的 `EVAL_PREFIX`。评测模式的含义见 `docs/detector_facts.md` 第 3 节的表。
