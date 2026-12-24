# 入口一：训练

现有脚本原样放置，没有新写功能。脚本里的路径是占位符（`docs/SANITIZATION.md`）。

| 文件 | 服务器原位置 | 作用 |
|---|---|---|
| `run_wfam.sh` | `scripts/run_wfam.sh` | 训练启动脚本：`run_wfam.sh <显卡号> <运行名> <超时小时> [source.train 的参数...]`。设置缓存与线程环境变量，`cd code/gram_wfam`，后台启动 `python -m source.train`，把超时、主机、git 提交号、全部 `GRAM_*` 变量和完整命令写到 `runs/_console/<运行名>.log` 开头 |
| `run_wfam_c.sh` | `scripts/run_wfam_c.sh` | 与上面只差一行：`cd code/gram_wfam_c`（统一输入对称网络的副本树，建立方法见包根目录 `README.md` 第 4 节） |
| `drift_launch.sh`、`drift_cmp.py` | `tmp/g35/` | 代码偏移核对：用当前代码重跑一个旧种子的前 500 次迭代，比较检查点张量是否逐位相同 |
| `smoke_nobit.sh` | `tmp/g35/` | 消融开关的短冒烟 |

## 怎么用

```bash
cd <工作区>
( export $(grep '^GRAM_' <本包>/configs/networks/leg_shared.env | xargs)
  bash scripts/run_wfam.sh 0 go2w_r18lsc_s1 48 $(cat tmp/pp_args.txt) )      # tmp/pp_args.txt = configs/train_args.txt（种子 1、10000 次迭代）
```

上例的 10000 次迭代最后存为 `model_9999.pt`；要得到 `model_10000.pt`（如模型键 `R18LSC10000`）须把迭代数改为 10001，各网络用哪个值见包根目录 `README.md` 5.1 节。统一输入对称网络用 `mirror_fair.env` 和 `run_wfam_c.sh`。

换种子或迭代数时改参数里的 `--seed`、`--max_iterations`（服务器上由 `scripts/queue_control/qctl.sh` 的 `args()` 用 `sed` 完成）。六种网络的开关见 `configs/networks/`，逐个含义见 `docs/SWITCHES.md`。

注意：
- 开关通过环境变量传入，启动脚本不会检查你是否漏设；启动后看日志开头回显的 `GRAM_*` 行，与 `configs/run_samples/launch_headers/` 对照（其中 `msym_s1`、`msym_s2`、`phc_s1`、`phc_s2` 四份的 `GRAM_SAVE_EVERY` 为 2500，只影响存档间隔）。
- `run_wfam.sh` 会读 `tmp/RUN_WFAM_MIN_HOURS`（若存在）把超时时间抬高到至少该值。
- 训练输出在 `code/gram_wfam/logs/`（服务器上是指向 `runs/` 的符号链接）。
