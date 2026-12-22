# go2w_fault_rl：Go2-W 轮足机器人电机失效下的强化学习控制（毕业设计代码提交包，第一版）

本目录是毕业设计"机器人自适应运动控制方法研究与实现"的代码提交包。内容是训练服务器上**实际运行的代码原样取回**后的整理件：只整理、不重构；核心代码与服务器逐字节一致，或只因脱敏替换了路径字符串（逐处记录在 `MANIFEST.md`）。

- 取回时间：2026-12-22 19:03–19:10（服务器时间）。此时训练与评测仍在运行，取回只读。
- 本版是第一版：入口脚本是"现有脚本 + 入口说明"，没有新写功能；"发布包代码与原代码树评测输出逐位一致"的验证尚未执行，方案见 `docs/VERIFY_PLAN.md`。

## 1 这是什么

课题：Unitree Go2-W（12 个腿电机 + 4 个轮电机）在若干电机力矩为零（电机失效）时的运动控制，仿真为 Isaac Lab，算法为 PPO。代码在开源项目 GRAM（release 1.2.1，BSD-3-Clause）上改造，Go2-W 的机器人描述与参考设置取自 robot_lab（Apache-2.0）。出处、版本、许可证见 `THIRD_PARTY.md`。

论文比较三种策略网络，另有一个公平对照和两个消融：

| 论文术语 | 内部代号 | 运行名前缀 | 配置 |
|---|---|---|---|
| 整机网络 | phc | `go2w_r18phc_s<种子>` | `configs/networks/whole_body.env` |
| 对称网络（左右对称整机网络） | msym | `go2w_r18msym_s<种子>` | `configs/networks/mirror.env` |
| 共享网络（四腿共用网络） | lsc、legshare | `go2w_r18lsc_s<种子>` | `configs/networks/leg_shared.env` |
| 公平对照网络 | a1 | `go2w_r18a1_s<种子>` | `configs/networks/mirror_fair.env` |
| 不做观测对齐的共享网络（消融） | lscfix、FIXED | `go2w_r18lscfix_s<种子>` | `configs/networks/unaligned.env` |
| 去掉前后腿标志位的共享网络（消融） | lscnobit、NOBIT | `go2w_r18lscnobit_s<种子>` | `configs/networks/no_indicator.env` |

更多代号见第 6 节。

## 2 依赖与环境

以下版本来自仓库已有的核对记录（`07_thesis/thesis_draft/v4_staging/FACT_CHECK_CODE.md` C19），**本轮没有重新在服务器导出环境清单**（训练环境目录在本轮允许读取的范围之外）：

- Isaac Sim 5.1.0，Isaac Lab 2.3.2，rsl_rl 2.0.0，PyTorch 2.7.0，Python 3.11；显卡 RTX PRO 5000 ×2。
- 上游 GRAM 自带的 `upstream/original_meta/environment.upstream.yaml` 写的是它原来的环境（Isaac Lab 1.0、Python 3.10），**不是**本课题用的环境；代码中 `source/compat/` 是为 Isaac Lab 2.3.2 做的适配。
- 换仿真器（MuJoCo）部分用独立的虚拟环境，本轮在服务器读到的包清单：Python 3.13.12，mujoco 4.2.0，numpy 2.5.5，glfw 2.11.1，PyOpenGL 4.0.0。
- 机器人资产不在本包内（见 `THIRD_PARTY.md` 第 3 节）。训练代码通过环境变量 `GRAM_GO2W_URDF`、`GRAM_GO2W_USD_DIR` 找资产。

## 3 目录导览

```text
go2w_fault_rl/
├── README.md  LICENSE  THIRD_PARTY.md  MANIFEST.md  .gitattributes
├── src/
│   ├── train_tree/source/      训练代码树（服务器 code/gram_wfam/source，全部 .py）
│   ├── eval_tree/source/       评测代码树（服务器 code/gram_w/source，全部 .py）
│   └── variants/               三处"副本树"相对上面两棵树的差异文件
│       ├── a1_fair_control_train/   公平对照训练用的 gram_actor_critic.py（服务器 code/gram_wfam_c）
│       ├── b4_flag_error_eval/      失效标志出错评测用的 ca_eval.py 与 flag_edit.py（服务器 code/gram_w_b4p）
│       └── video_eval/              录像用的 ca_eval.py 与 vid_hooks.py（服务器 tmp/g35/video/gram_w_vid）
├── upstream/                   上游出处、许可证原文、相对上游提交 ea3f26c 的补丁、三处副本树的补丁
├── scripts/                    六个入口（train、evaluate、readout、plot、sim2sim、video）+ 队列控制 + 测试
├── configs/                    网络开关、训练参数、评测任务行、运行时落盘的配置样例、检查点登记表
├── docs/                       开关说明、代码树关系、运行名与论文表格对应、复现步骤、检测器事实、验证方案、脱敏记录
└── tools/                      desanitize.py（还原脱敏以核对 md5）、check_package.py（自检）
```

代码树之间的关系、训练和评测各用哪一棵：`docs/CODE_TREES.md`。

## 4 最小流程

所有服务器脚本里的绝对路径已替换为占位符（`/path/to/ws/...`，见 `docs/SANITIZATION.md`），使用前要改回自己的路径；`src/` 里的三个默认路径可以用环境变量覆盖，不必改代码。以下命令是服务器上实际使用的形式，细节与逐步说明见 `docs/REPRODUCE.md` 和各入口目录的 `README.md`。

**训练**（一个运行占一块显卡的一部分；主对比每个运行 10000 或 23500 次迭代）：

```bash
# 在工作区根目录（服务器上是 gram_innov/），代码树放在 code/gram_wfam
( set -a; . configs/networks/leg_shared.env; set +a
  bash scripts/train/run_wfam.sh <显卡号> go2w_r18lsc_s1 48 $(cat configs/train_args.txt) )     # train_args.txt: 种子 1、10000 次迭代
```

**评测**（一个任务行 = 开发集的一个分块；9 个分块覆盖开发集）：

```bash
# 任务行格式  id|ca|模型键|机器人数|环境变量|参数|模式   模板: configs/eval/ca_jobs_g1_template.txt
# 单个任务的启动方式: scripts/evaluate/evq_one.sh（cd 到评测代码树后 python -m source.ca_eval ...）
```

**读数**：`scripts/readout/final_readout/run_readout.sh`（全部表格）；单个模型的开发集读数 `scripts/readout/g29_read.py show <模型键>`。

**作图**：`python scripts/plot/make_ch345_figs.py`（数据文件 `fig_data.json` 不在本包内）。

**换仿真器**：`python scripts/sim2sim/run_formal.py --weights <目录> --logs <目录> --stage all`，然后 `python scripts/sim2sim/analyze.py <结果目录>`。

**录像**：`bash scripts/video/run_all.sh <标签> <种子>`。

复现主表的三个层级（从数据到表、从检查点到表、从头训练）见 `docs/REPRODUCE.md`。本包**不含**检查点和评测数据，层级 A、B 所需的数据要在实验结束后另行发布。

## 5 开关

行为由环境变量控制，所有开关默认关闭。发布版用到的开关、各网络的开关组合、评测侧开关、探索阶段遗留开关的完整清单：`docs/SWITCHES.md`。

两个要点：

1. 评测时必须带上与训练一致的网络开关（各 `configs/networks/*.env` 末尾的 `EVAL_PREFIX`）。对称网络漏掉 `GRAM_MIRROR_AVG=1` 时检查点仍能加载、不报错，但会按整机网络前向，读数是错的。
2. 公平对照（a1）的两个开关 `GRAM_ACT_RAW30`、`GRAM_SIGMA_TYPE` 只存在于评测代码树和公平对照的训练副本里，训练代码树 `src/train_tree` 里没有。

## 6 内部代号与论文术语

| 内部代号 | 论文术语 |
|---|---|
| PHC、`r18phc` | 整机网络 |
| MSYM、`r18msym` | 对称网络 |
| LSC、`r18lsc`、`legshare` | 共享网络 |
| PHCL、MSYML、`phc23`、`msym23` | 同一网络训练到 23500 次迭代的运行 |
| A1、`r18a1` | 公平对照网络 |
| FIXED、`ls_fixed`、`lscfix` | 不做观测对齐的共享网络 |
| NOBIT、`lscnobit` | 去掉前后腿标志位的共享网络 |
| `lsckp` | 改变训练失效个数分布（`GRAM_FF_KP`）的共享网络 |
| `k0`–`k4`、`kdead` | 失效电机数 0–4、电机失效（力矩为零） |
| dead set、失驱组合、`W_DMASK=grp:4+8` | 失效组合（电机编号 = 4×类型 + 腿；类型 0 髋、1 大腿、2 小腿、3 轮；腿 0 左前、1 右前、2 左后、3 右后） |
| `dep` 模式 | 用部署条件向量评测（健康电机取标称强度，失效电机取真实失效标志） |
| `det`、`deto:D`、`fa` 模式 | 检测器闭环、真实标志延迟 D 步、误报；见 `docs/detector_facts.md` |
| 模型键，如 `R18LSCS210000` | 共享网络、种子 2、第 10000 次迭代的检查点（`configs/eval/cm_models.txt`） |
| 分块 `fa0 fb0 k10 w20 main0–main4` | 开发集的 9 个评测分块 |
| B3、B4、B5 | 镜像组合核对、失效标志出错评测、敏感性评测 |
| g35、T1–T5 | 收尾实验的服务器目录名、收尾训练编号 |

检查点文件名和数据文件名不改，只在文档里对照。

## 7 已知限制

- **未做运行验证。** 本机只做了 Python 语法检查，没有启动仿真；发布包与原代码树输出逐位一致的验证留到实验结束后（`docs/VERIFY_PLAN.md`）。
- **入口不是一键可运行的。** 脚本保持服务器上的原样（含占位路径、对服务器目录布局和排队器的依赖），第一版只配了入口说明。
- **评测代码树含探索阶段的文件和分支。** `ca_eval_moe.py`、`ca_eval_orig1211.py`、`w_eval.py`、`w_play.py`、`collect_*.py`、`screen_eval*.py` 等不在论文评测入口 `ca_eval.py` 的导入范围内，为保持代码树完整而保留；`MANIFEST.md` 的"类别"列标了哪些文件在入口的导入范围内。
- **训练代码树是"提交 686fa7a + 未提交改动"**，评测代码树是"提交 01eba67 + 未提交改动"；本包保存的是工作区的实际文件，不是某个提交。
- **取回是运行中的快照。** `configs/eval/` 下的任务行与登记表在取回后仍在增长；消融训练（lscfix、lscnobit、lsckp）取回时尚未启动，没有启动日志样例。
- **未取回**：检查点、评测结果、日志、训练环境的包清单、机器人资产、读数程序引用的参照文件（`readout/ref/`，含结果数字）、被 `.bak` 后缀标记的历史备份文件、`scripts/cmap/` 中与论文评测无关的约 700 个一次性脚本。
- **许可证未定**：本人新写部分的许可证待确认（`THIRD_PARTY.md` 第 4 节）。

## 8 自检

```bash
python tools/check_package.py        # MANIFEST 对应、md5、敏感字样、大文件、语法
```
