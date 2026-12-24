# 队列控制（服务器运维脚本，非复现所必需）

| 文件 | 服务器原位置 | 作用 |
|---|---|---|
| `qctl.sh` | `tmp/g35/qctl.sh` | 训练队列控制器：读 `queue.txt`（本包 `configs/train_queue.txt`），按网络设置开关（`setnet()`）、启动训练、健康检查、到读点时追加评测任务行。取回的是装入统一输入对称网络支持后的版本（与 `scripts/tests/a1_fair_control/qctl_a1.sh` 逐字节相同；相对装入前的差异见 `upstream/patches/variants/a1_qctl.diff`） |
| `watchdog.py`、`watchdog_test.sh` | `tmp/g35/` | 看守进程：磁盘、进程存活、训练崩溃后同种子重跑一次 |
| `subst.py`、`subst_test.sh` | `tmp/g35/` | 表现性无效的运行按固定表自动追加替补 |
| `swcheck.py`、`swcheck_test.sh` | `tmp/g35/` | 训练启动时核对日志开头的开关与期望一致 |
| `STATUS_ONEPAGE.sh` | `tmp/g35/` | 一页状态 |
| `bk35.sh`、`bk30.sh` | `tmp/g35/`、`tmp/g35/bk30/` | 备份 |

这些脚本依赖服务器的目录布局、账号和排队约定，放在这里是为了说明"各网络的开关是由程序统一设置并核对的"，以及保留有效性判定、替补规则的实现依据。
