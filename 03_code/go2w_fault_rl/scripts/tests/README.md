# 测试脚本

服务器上已有的测试，原样放置；本轮没有运行。

| 目录或文件 | 服务器原位置 | 内容 |
|---|---|---|
| `a1_fair_control/unit/` | `code/gram_a1_tests/` | 公平对照补丁的单元测试（CPU）：`run_all_ut.sh` 在两棵副本树里运行 `ut_a1.py`、`ut_ckpt.py` 等；各项检查的内容见脚本文件头与 `docs/as_run_notes/A1_HOWTO_LAUNCH.txt` |
| `a1_fair_control/*.sh`、`*.py` | `tmp/g35/a1/` | 补丁的安装（`apply_a1.py`、`deploy*.sh`、`reapply.sh`）、冒烟训练与评测、结果比较（`jcmp.py`、`jdiff.py`）、队列控制器改造（`mk_qctl.py`、`qctl_a1.sh`） |
| `b4_flag_error/` | `tmp/g35/b4_patch/` | 失效标志出错评测补丁：安装 `patch_b4flags.py`、单元测试 `ut_b4flags.py`、仿真层核对 `m1_check.py`、`m1d2_check.py`、`m2_check.py`、自动放行 `p2_auto.py` |
| `ut_mavgdep.py` | `scripts/cmap/` | 对称网络读部署条件向量的单元测试（`ut_b4flags.py` 沿用其方法） |

`scripts/evaluate/ut_p0_sets.py`、`scripts/readout/ut_validity_health.py`、`scripts/readout/final_readout/ro_test.py`、`scripts/sim2sim/test_analyze.py` 是各自目录内的测试。服务器上还有约 20 个 `scripts/cmap/ut_*.py`（探索阶段功能的测试），未取回。
