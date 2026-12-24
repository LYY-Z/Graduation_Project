# 测试脚本

服务器上已有的测试，原样放置。

## 运行条件与结果

2026-12-24 在普通电脑（Windows，CPU，无仿真器）上的结果：

| 测试 | 条件 | 结果 |
|---|---|---|
| `scripts/evaluate/ut_p0_sets.py <p0_sets.py 的输出>` | 只需 NumPy，直接运行 | `ALL PASS`（30 项） |
| `scripts/readout/g29_read.py selftest` | 同上 | `selftest PASS` |
| `scripts/readout/final_readout/ro_test.py` | 同上 | `ALL PASS`（69 项） |
| `scripts/sim2sim/test_analyze.py` | 不需要数据，需安装 `mujoco`；本次以只含常量的替身模块代替 | 17 项通过 |
| `a1_fair_control/unit/ut_a1.py` | 需 PyTorch 和 `rsl_rl`，先替换占位路径；本次以替身模块代替 `rsl_rl` | `ALL PASS` |
| `b4_flag_error/ut_b4flags.py plain`、`msym`、`lsc` | 同上 | 三次均 `ALL PASS` |
| `scripts/readout/ut_validity_health.py` | 需 Linux（用到 `fcntl`），先替换占位路径；本次以替身模块代替 `fcntl` | `ALL PASS` |

其余测试需要另外的条件：`ut_mavgdep.py` 要读服务器上的备份文件 `ca_eval.py.bak_20261213mavgdep`，该文件不在包内，不能直接运行；`ut_ckpt.py`、`ut_ckpt2.py` 和 `scripts/sim2sim/check_policy.py` 需要检查点或权重；各 `*_test.sh` 会启停进程，面向训练服务器。

## 文件

| 目录或文件 | 服务器原位置 | 内容 |
|---|---|---|
| `a1_fair_control/unit/` | `code/gram_a1_tests/` | 统一输入对照补丁的单元测试（CPU）：`run_all_ut.sh` 在两棵副本树里运行 `ut_a1.py`、`ut_ckpt.py` 等；各项检查的内容见脚本文件头与 `docs/as_run_notes/A1_HOWTO_LAUNCH.txt` |
| `a1_fair_control/*.sh`、`*.py` | `tmp/g35/a1/` | 补丁的安装（`apply_a1.py`、`deploy*.sh`、`reapply.sh`）、冒烟训练与评测、结果比较（`jcmp.py`、`jdiff.py`）、队列控制器改造（`mk_qctl.py`、`qctl_a1.sh`） |
| `b4_flag_error/` | `tmp/g35/b4_patch/` | 失效标志出错评测补丁：安装 `patch_b4flags.py`、单元测试 `ut_b4flags.py`、仿真层核对 `m1_check.py`、`m1d2_check.py`、`m2_check.py`、自动放行 `p2_auto.py` |
| `ut_mavgdep.py` | `scripts/cmap/` | 对称网络读部署条件向量的单元测试（`ut_b4flags.py` 沿用其方法） |

`scripts/evaluate/ut_p0_sets.py`、`scripts/readout/ut_validity_health.py`、`scripts/readout/final_readout/ro_test.py`、`scripts/sim2sim/test_analyze.py` 是各自目录内的测试。服务器上还有约 20 个 `scripts/cmap/ut_*.py`（探索阶段功能的测试），未取回。
