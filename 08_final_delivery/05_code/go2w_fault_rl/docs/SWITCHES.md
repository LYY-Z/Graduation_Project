# 开关清单

代码的全部可选行为由环境变量控制，默认都关。本文件分四层：发布版训练开关（逐个对着代码查过位置和默认值）、各网络的组合、评测侧开关、全部开关的机器清单。

核对方式：第 1 节每个开关都在代码里找到了读取语句并核对了默认值（"位置"列）；"含义"一列，标 ★ 的两项逐行读了实现，其余的含义取自读取语句处的代码注释和整理方案。

路径缩写：**W** = `src/train_tree/source`，**E** = `src/eval_tree/source`，**A1** = `src/variants/a1_fair_control_train/source`。

## 1 发布版训练开关

| 开关 | 论文实验取值 | 代码默认 | 位置 | 含义 |
|---|---|---|---|---|
| `GRAM_FAULT_FAMILY` | 1 | 0 | W/envs/context_env_wrapper.py:23 | 启用每回合重新抽取失效组合的采样器 `FaultFamily`（仅训练；评测模式下不启用） |
| `GRAM_FF_MODE` | `kdead` | `types` | W/envs/fault_family.py:146 | 失效类型：若干电机力矩为零 |
| `GRAM_FF_KP` | 未设置（用默认）；消融 `lsckp` 用 `0.25,0.20,0.20,0.10,0.25` | `0.30,0.25,0.25,0.10,0.10` | W/envs/fault_family.py:147 | 失效电机数为 0–4 的概率 |
| `GRAM_FF_WHOLELEG` | 未设置（用默认） | `0.05` | W/envs/fault_family.py:149 | 以该概率改为整条腿失效 |
| `GRAM_HEAD_PEN` | 1 | 0 | W/envs/unitree_go2_custom_env.py:341 | 头部触地计入不期望接触惩罚（仅训练） |
| `GRAM_DEP_TRAIN` | 1 | 0 | W/algs/gram/gram_on_policy_runner.py:538–543 | 策略网络读部署条件向量（`d1_train.deploy_context`） |
| `GRAM_PASSIVE_RAND` | `0.2,0.5` | 空（关） | W/envs/fault_family.py:289–297 | 失效关节的被动阻力：每回合抽黏性系数 c~U[0, 0.2] N·m·s/rad、摩擦力矩 F~U[0, 0.5] N·m，从失效时刻起写入 PhysX 关节摩擦 |
| `GRAM_PASSIVE_CORNER` ★ | `0.30` | `0` | W/envs/fault_family.py:293；W/algs/gram/d1_train.py:51–69 | 见下 |
| `GRAM_NORM_RESUME_COUNT` ★ | 1 | 0 | W/algs/gram/gram_on_policy_runner.py:323–328 | 见下 |
| `GRAM_CLIP_FIX` | 1 | 0 | W/algs/gram/gram_ppo.py:565；W/algs/gram/clipfix.py | 修正梯度裁剪只在进程首个小批量生效的问题：每个小批量、每组参数都裁剪 |
| `GRAM_GRADNORM_LOG` | 1 | 0 | W/algs/gram/gram_ppo.py:567 | 只记录裁剪前的梯度范数，不改变训练 |
| `GRAM_SAVE_EVERY` | 500（早期 10000 次迭代的运行为 2500） | 配置里的 `save_interval` | W/algs/gram/gram_on_policy_runner.py:58 | 存档间隔 |
| `GRAM_MIRROR_AVG` | 1（对称网络、统一输入对称网络） | 0 | W/algs/gram/gram_actor_critic.py:115 | 动作均值取原输入与镜像输入两次前向的平均 |
| `GRAM_SIGMA_TIE` | 1（对称网络） | 0 | W/algs/gram/gram_actor_critic.py:159 | 左右镜像的电机共用探索噪声参数（8 个） |
| `GRAM_LEGSHARE` | 1（共享网络及其消融） | 0 | W/algs/gram/gram_actor_critic.py:106；W/algs/gram/legshare.py | 四条腿共用一个网络 |
| `GRAM_LS_FIXED` | 1（消融：无前后换位） | 0 | W/algs/gram/legshare.py:80 | 只取消后腿输入（观测与条件向量）的前后换位；左右镜像、前后腿标志位、输出映射和归一化统计不变 |
| `GRAM_LS_NOBIT` | 1（消融：无前后腿标志位） | 0 | W/algs/gram/legshare.py:90 | 前后腿标志位对四条腿都置 0 |
| `GRAM_ACT_RAW30` | 1（统一输入对称网络） | 0 | A1/algs/gram/gram_actor_critic.py；E/algs/gram/gram_actor_critic.py:97–101 | 策略网络直接读 [53 维观测, 30 维部署条件向量]；要求同时开 `GRAM_MIRROR_AVG`。**训练代码树 W 里没有这个开关** |
| `GRAM_SIGMA_TYPE` | 1（统一输入对称网络） | 0 | A1 同上；E/algs/gram/gram_actor_critic.py:170–173 | 探索噪声按关节类型取 4 个参数；与 `GRAM_SIGMA_TIE` 互斥（断言）。**W 里没有** |
| `GRAM_GO2W_URDF`、`GRAM_GO2W_USD_DIR` | 未设置（用默认路径） | 服务器上的资产路径（本包中为占位路径） | W、E 的 envs/go2w_assets.py:25–29 | 机器人 URDF 与 USD 目录 |

### `GRAM_PASSIVE_CORNER`（★ 已核实）

- 只在 `GRAM_PASSIVE_RAND` 打开时被读取，作为 `PassiveRes` 的 `p_corner` 参数（W/envs/fault_family.py:293，默认 `"0"`）。
- `PassiveRes.new_episode`（W/algs/gram/d1_train.py:61–69）在每个环境复位时：先抽 c = U[0,1]×cmax、F = U[0,1]×Fmax；再对**本回合含失效**的环境以概率 `p_corner` 把 (c, F) 改为恰好 (cmax, Fmax)。无失效的回合不受影响。
- 取 0.30、`GRAM_PASSIVE_RAND=0.2,0.5` 时：含失效的回合有 30% 取阻力上界 (0.2, 0.5)，其余 70% 在 [0, 0.2]×[0, 0.5] 内均匀抽取。评测固定用上界（任务行 `W_P0_PASSIVE=0.2,0.5`）。
- 启动时日志打印 `[PASSIVE] ... in faulted episodes with prob 0.3 exactly (0.2, 0.5)`。

### `GRAM_NORM_RESUME_COUNT`（★ 已核实）

- 只在 `GRAMOnPolicyRunner.load()` 里被读取（W/algs/gram/gram_on_policy_runner.py:323–328），也就是**只有加载检查点时才起作用**。
- 作用：加载观测归一化器的状态后，把策略网络与价值网络两个归一化器的样本计数 `count` 设为 `检查点迭代数 × 每环境每迭代步数 × 环境数`。代码注释写的原因：检查点里没有保存计数，续训时归一化统计会被前几次采样重新估计；设置计数后续训等同于未中断。
- 训练入口只在 `agent_cfg.resume` 为真时调用 `load()`（W/train.py:93–99）。论文的训练都是从头训练（启动命令里没有续训参数，见 `configs/run_samples/launch_headers/`），所以这个开关虽然被设为 1，对这些训练**不起作用**；仅当训练崩溃后续训时才有影响。
- 评测代码树 E 的 `gram_on_policy_runner.py` 里没有这个开关（评测时归一化器处于 `eval()` 状态，不更新统计）。

## 2 各网络的开关组合

公共 10 项（全部训练相同）：`GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1 GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1 GRAM_SAVE_EVERY=500`。

| 网络 | 训练时增加 | 评测任务行前缀 | 训练代码树 | 配置文件 |
|---|---|---|---|---|
| 整机网络 | 无 | 无 | train_tree | `configs/networks/whole_body.env` |
| 对称网络 | `GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1` | `GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1` | train_tree | `mirror.env` |
| 共享网络 | `GRAM_LEGSHARE=1` | `GRAM_LEGSHARE=1` | train_tree | `leg_shared.env` |
| 统一输入对称网络 | `GRAM_MIRROR_AVG=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1` | `GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1` | train_tree + a1 副本 | `mirror_fair.env` |
| 无前后换位 | `GRAM_LEGSHARE=1 GRAM_LS_FIXED=1` | `GRAM_LS_FIXED=1 GRAM_LEGSHARE=1` | train_tree | `unaligned.env` |
| 无前后腿标志位 | `GRAM_LEGSHARE=1 GRAM_LS_NOBIT=1` | `GRAM_LS_NOBIT=1 GRAM_LEGSHARE=1` | train_tree | `no_indicator.env` |

依据：前四行与 18 个训练的启动日志开头逐项相同（`configs/run_samples/launch_headers/*.head.txt`，其中 8 个与 `configs/networks/*.env` 做了程序比对）；评测前缀取自 `scripts/queue_control/qctl.sh` 的 `setnet()`。后两行（两种消融）与 5 个训练的启动日志开头逐项相同，评测前缀与读点任务行相同。

**评测必须带上与训练一致的网络开关。** 统一输入对称网络漏掉两个新开关时检查点形状不符、加载报错；对称网络漏掉 `GRAM_MIRROR_AVG` 时参数形状与整机网络相同，**不报错**，但按整机网络前向。

## 3 评测侧开关（论文评测任务行中出现的）

来源：`configs/eval/` 下三个任务行快照中出现过的全部变量。位置均在 E/ca_eval.py。

| 开关 | 任务行取值 | 默认 | 位置（行） | 含义 |
|---|---|---|---|---|
| `W_ONSET` | 250；敏感性评测 1、500 | 0 | 99 | 失效开始的控制步 |
| `W_DMASK` | `grp:4+8;…` | 空 | 112 | 失效组合；分号分隔多个组合，机器人分组轮流使用 |
| `W_MASK_SEED` | 11 | 11 | 398 | 机器人分配到组合的随机种子 |
| `W_TERMBASE` | 1 | 0 | 226 | 环境只在机身触地时终止；髋、大腿、头部触地另行记录并判该回合失败 |
| `W_P0` | 1 | 0 | 151 | 启用 `dep` 模式与分窗统计 |
| `W_P0_PASSIVE` | `0.2,0.5`；敏感性评测 `0,0`、`0.4,1.0` | 空 | 155 | 失效关节被动阻力 (c, F)，失效时刻起固定 |
| `W_P0_DEPDET` | 1 | 0 | 156 | 检测器类模式以部署条件向量为起点 |
| `W_P0_MAVG_DEP` | 1（对称网络、统一输入对称网络） | 0 | 1140 | 镜像平均网络在 `dep` 模式读部署条件向量 |
| `W_P0_MIRPAIR` | 1（`P1TW_*` 配对评测行） | 0 | 154 | 组合与其镜像配对评测 |
| `W_DET`、`W_DET_STAT`、`W_DET_H`、`W_DET_NOISE`、`W_DET_LAG`、`W_DET_MLAG`、`W_DET_SIGMA`、`W_DET_SEED`、`W_DET_FA` | 见 `detector_facts.md` | | 159–176 | 检测器 |
| `W_TLIM` | 敏感性评测 0.75、1.5 | 1 | 117 | 力矩上限倍率 |
| `W_CMDGRID`、`W_GRID_VX`、`W_GRID_VY` | 敏感性评测 | 0 | 文件头第 27 行的说明 | 速度指令取固定网格 |
| `W_MODES`、`W_OUT` | 由启动脚本设置 | `gram,zero,full` | 100 | 评测模式列表、输出前缀 |
| `W_FLAG_DROP`、`W_FLAG_SWAP` | 失效标志出错评测 | 关 | 仅副本树 `src/variants/b4_flag_error_eval` | 漏报、错位 |
| `W_VIDREPLAY`、`W_VIDTRAJ`、`W_VIDGRP`、`W_VID_NPZ`、`W_VID_GROUND` | 录像 | 关 | 仅副本树 `src/variants/video_eval` | 录像钩子 |
| `EVQ_CODE` | 副本树路径 | — | `scripts/evaluate/evq_one.sh` | 不是代码开关：让单任务启动脚本改用另一棵代码树 |

任务行快照里还出现 `GRAM_FF_MASK_ACTION`、`GRAM_PAN_OFFICIAL`、`W_TSERIES`，属于文献方法对照臂和早期诊断的评测行，不属于三种网络的主对比。

## 4 探索阶段开关（论文未用）

保留在代码中，发布版的启动命令不设置它们。按前缀归类（逐个列表见第 5 节）：

| 类别 | 开关前缀 |
|---|---|
| 失效采样变体 | `GRAM_FF_{BAL*,MULTI*,H2E*,HOLDOUT,SETS,ONSET*,WEAK*,LOCK*,SEG*,HEALTHY,W,QUIET_PHYSX}` |
| 文献方法对照 | `GRAM_FF_RJM`、`GRAM_RJM_*`、`GRAM_RJF_*`、`GRAM_FF_MASK_ACTION`、`GRAM_FF_PLR*`、`GRAM_PLR_*`、`GRAM_SYM_AUG*`、`GRAM_MIRROR_LOSS*`、`GRAM_YU_ASSIST`、`GRAM_PAN*`、`GRAM_GSL*`、`GRAM_CAT*` |
| 教师与蒸馏 | `GRAM_TEACH*`、`GRAM_DISTILL_*` |
| 其他结构与训练设置 | `GRAM_LEGSHARE_FR`、`GRAM_CRITIC_PRIV`、`GRAM_FLAG_DELAY_MAX`、`GRAM_LR_*`、`GRAM_RESUME_LR`、`GRAM_NOISE_RESET*`、`GRAM_SAVE_AT`、`GRAM_CLIP_MAXNORM`、`GRAM_HIDE_MOTOR_CONTEXT`、`GRAM_TERM_EVAL`、`GRAM_XC_*` |
| 诊断 | `GRAM_GRADMEAS*`、`GRAM_GRADNORM_EVERY`、`GRAM_SYM_RATIO_PROBE`、`GRAM_M736*`、`GRAM_FF_DEBUG*` |
| 评测侧 | 第 5 节评测树清单中未标"发布"的 `W_*`、`WRENCH*` |

服务器上的队列控制器在启动训练前会拒绝带 `GRAM_FF_HOLDOUT` 的队列行（`scripts/queue_control/qctl.sh` 的 `setnet()`），并由 `scripts/queue_control/swcheck.py` 核对启动日志里的开关。

## 5 全部开关的机器清单

由脚本扫描两棵代码树中读取环境变量的语句得到（评测树只扫描 `ca_eval.py` 导入范围内的文件）。“默认值”是代码里 `os.environ.get(名字, 默认)` 的第二个参数的原文，空白表示代码里没有给默认值或需读上下文。“用途”一列：**发布** = 论文实验的启动命令或任务行里出现；其余为探索阶段遗留，论文未用。

### 训练代码树 `src/train_tree`（141 个）

| 开关 | 读取它的文件 | 默认值 | 用途 |
|---|---|---|---|
| `GRAM_CAT` | context_env_wrapper.py, gram_rollout_storage.py | `"0"` | 论文未用 |
| `GRAM_CAT_BODIES` | context_env_wrapper.py | `".*hip\|.*thigh\|Head_upper\|Head_lower"` | 论文未用 |
| `GRAM_CAT_P` | context_env_wrapper.py | `"1.0"` | 论文未用 |
| `GRAM_CAT_THR` | context_env_wrapper.py | `"1.0"` | 论文未用 |
| `GRAM_CLIP_FIX` | clipfix.py, gram_ppo.py | `"0" ; '0'` | **发布** |
| `GRAM_CLIP_MAXNORM` | clipfix.py | `"" ; ''` | 论文未用 |
| `GRAM_CRITIC_PRIV` | unitree_go2_custom_env.py | `"0"` | 论文未用 |
| `GRAM_DEP_TRAIN` | gram_on_policy_runner.py | `"0"` | **发布** |
| `GRAM_DISTILL_CONV` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_DISTILL_CONV_WIN` | gram_on_policy_runner.py | `"100"` | 论文未用 |
| `GRAM_DISTILL_ITS` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_DISTILL_MIN` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_DISTILL_RL_CLIP` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_DISTILL_RL_ITS` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_DISTILL_RL_LR` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_DISTILL_STD_FROM` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_DISTILL_WARM_ITS` | gram_on_policy_runner.py | `"" ; "0"` | 论文未用 |
| `GRAM_FAULT_FAMILY` | context_env_wrapper.py | `"0"` | **发布** |
| `GRAM_FF_BAL` | fault_family.py | | 论文未用 |
| `GRAM_FF_BAL_HI` | fault_family.py | | 论文未用 |
| `GRAM_FF_BAL_LO` | fault_family.py | | 论文未用 |
| `GRAM_FF_BAL_LOG` | fault_family.py | | 论文未用 |
| `GRAM_FF_BAL_RATE` | fault_family.py | | 论文未用 |
| `GRAM_FF_DEBUG` | fault_family.py | | 论文未用 |
| `GRAM_FF_DEBUG_EVERY` | fault_family.py | | 论文未用 |
| `GRAM_FF_H2E` | fault_family.py | | 论文未用 |
| `GRAM_FF_H2E_END` | fault_family.py | | 论文未用 |
| `GRAM_FF_H2E_ITS` | fault_family.py | | 论文未用 |
| `GRAM_FF_HEALTHY` | fault_family.py | | 论文未用 |
| `GRAM_FF_HOLDOUT` | fault_family.py | | 论文未用 |
| `GRAM_FF_KP` | fault_family.py | | **发布** |
| `GRAM_FF_LOCK_D` | fault_family.py | | 论文未用 |
| `GRAM_FF_LOCK_EPS` | fault_family.py | | 论文未用 |
| `GRAM_FF_LOCK_K` | fault_family.py | | 论文未用 |
| `GRAM_FF_MASK_ACTION` | fault_family.py | | 论文未用 |
| `GRAM_FF_MODE` | fault_family.py | | **发布** |
| `GRAM_FF_MULTI` | fault_family.py | | 论文未用 |
| `GRAM_FF_MULTI_LOG` | fault_family.py | | 论文未用 |
| `GRAM_FF_MULTI_TRACE` | fault_family.py | | 论文未用 |
| `GRAM_FF_ONSET0` | fault_family.py | | 论文未用 |
| `GRAM_FF_ONSET_MAX` | fault_family.py | | 论文未用 |
| `GRAM_FF_PLR` | fault_family.py | | 论文未用 |
| `GRAM_FF_PLR_STRAT` | fault_family.py | | 论文未用 |
| `GRAM_FF_QUIET_PHYSX` | fault_family.py | `"1"` | 论文未用 |
| `GRAM_FF_RJM` | fault_family.py | | 论文未用 |
| `GRAM_FF_SEG_MAX` | fault_family.py | | 论文未用 |
| `GRAM_FF_SEG_MIN` | fault_family.py | | 论文未用 |
| `GRAM_FF_SETS` | fault_family.py | `""` | 论文未用 |
| `GRAM_FF_W` | fault_family.py | | 论文未用 |
| `GRAM_FF_WEAK_MAX` | fault_family.py | | 论文未用 |
| `GRAM_FF_WEAK_MIN` | fault_family.py | | 论文未用 |
| `GRAM_FF_WHOLELEG` | fault_family.py | | **发布** |
| `GRAM_FLAG_DELAY_MAX` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_GO2W_URDF` | go2w_assets.py | `（占位路径，见 SANITIZATION.md）` | **发布** |
| `GRAM_GO2W_USD_DIR` | go2w_assets.py | `（占位路径，见 SANITIZATION.md）` | **发布** |
| `GRAM_GRADMEAS` | grad_meas.py, gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GRADMEAS_CLIPCHECK` | grad_meas.py | `"0"` | 论文未用 |
| `GRAM_GRADMEAS_WARM` | grad_meas.py | `"50"` | 论文未用 |
| `GRAM_GRADNORM_EVERY` | clipfix.py | `"100"` | 论文未用 |
| `GRAM_GRADNORM_LOG` | gram_ppo.py | `"0"` | **发布** |
| `GRAM_GSL` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GSL_BS` | gram_on_policy_runner.py | `"" ; "64"` | 论文未用 |
| `GRAM_GSL_COEF` | gram_on_policy_runner.py | `"" ; "0.5"` | 论文未用 |
| `GRAM_GSL_COLLECT` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GSL_COLLECT_STEPS` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GSL_EXCLUDE` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GSL_FORM` | gram_ppo.py | `"density"` | 论文未用 |
| `GRAM_GSL_FREQ` | gram_on_policy_runner.py | `"" ; "4"` | 论文未用 |
| `GRAM_GSL_GRADCHK` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_GSL_MAXSTD` | gram_ppo.py | `""` | 论文未用 |
| `GRAM_GSL_MINSTD` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_GSL_RAWADV` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_HEAD_PEN` | unitree_go2_custom_env.py | `"0"` | **发布** |
| `GRAM_HIDE_MOTOR_CONTEXT` | context_env_wrapper.py, fault_family.py, gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_LEGSHARE` | gram_actor_critic.py, gram_on_policy_runner.py | `"0"` | **发布** |
| `GRAM_LEGSHARE_FR` | gram_on_policy_runner.py, legshare.py | `"0"` | 论文未用 |
| `GRAM_LR_FIXED` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_LR_REPLAY` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_LS_FIXED` | legshare.py | `"0"` | **发布** |
| `GRAM_LS_NOBIT` | gram_on_policy_runner.py, legshare.py | `"0"` | **发布** |
| `GRAM_M736` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_M736_BURN` | m736.py | | 论文未用 |
| `GRAM_M736_CHUNK` | m736.py | | 论文未用 |
| `GRAM_M736_GRAD` | m736.py | | 论文未用 |
| `GRAM_M736_ITS` | m736.py | | 论文未用 |
| `GRAM_M736_SETS` | m736.py | | 论文未用 |
| `GRAM_MIRROR_AVG` | gram_actor_critic.py, gram_on_policy_runner.py | `"0"` | **发布** |
| `GRAM_MIRROR_LOSS` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_MIRROR_LOSS_GROUP` | gram_on_policy_runner.py | `"2"` | 论文未用 |
| `GRAM_MIRROR_LOSS_NODETACH` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_NOISE_RESET` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_NOISE_RESET_ADAM` | gram_on_policy_runner.py | `"keep"` | 论文未用 |
| `GRAM_NOISE_RESET_FRAC` | gram_on_policy_runner.py | `"1.0"` | 论文未用 |
| `GRAM_NORM_RESUME_COUNT` | gram_on_policy_runner.py | `"0"` | **发布** |
| `GRAM_PAN` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_PAN_LN` | pan.py | `"1"` | 论文未用 |
| `GRAM_PAN_OFFICIAL` | gram_actor_critic.py, gram_ppo.py, gram_rollout_storage.py | `"0"` | 论文未用 |
| `GRAM_PASSIVE_CORNER` | fault_family.py | `"0"` | **发布** |
| `GRAM_PASSIVE_RAND` | fault_family.py | `""` | **发布** |
| `GRAM_PLR_BETA` | fault_family.py | | 论文未用 |
| `GRAM_PLR_LOGDIST` | fault_family.py | `"0"` | 论文未用 |
| `GRAM_PLR_REPLAY_RHO` | plr_sampler.py | `"1.0"` | 论文未用 |
| `GRAM_PLR_RHO` | fault_family.py | | 论文未用 |
| `GRAM_RESUME_LR` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_RJF_CTX` | gram_actor_critic.py | `"0"` | 论文未用 |
| `GRAM_RJF_CURR` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_RJF_HPREV` | gram_actor_critic.py | `"0"` | 论文未用 |
| `GRAM_RJF_TH` | gram_on_policy_runner.py | | 论文未用 |
| `GRAM_RJM_STAGE0` | fault_family.py | | 论文未用 |
| `GRAM_RJM_THR` | gram_on_policy_runner.py | `"16.47"` | 论文未用 |
| `GRAM_SAVE_AT` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_SAVE_EVERY` | gram_on_policy_runner.py | `self.cfg["save_interval"` | **发布** |
| `GRAM_SIGMA_TIE` | gram_actor_critic.py | `"0"` | **发布** |
| `GRAM_SYM_AUG` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_SYM_AUG_GROUP` | gram_on_policy_runner.py | `"2"` | 论文未用 |
| `GRAM_SYM_AUG_ISFIX` | gram_on_policy_runner.py, gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_SYM_AUG_MLOSS` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_SYM_RATIO_PROBE` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_TEACH` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_TEACH_ANCHOR` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_TEACH_ANCHOR_BETA` | gram_on_policy_runner.py | `"" ; "1.0"` | 论文未用 |
| `GRAM_TEACH_BETA` | gram_on_policy_runner.py | `"1.0"` | 论文未用 |
| `GRAM_TEACH_CHECKCTX` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_TEACH_DECAY_ITS` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_TEACH_FAST` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_TEACH_HEALTHY` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_TEACH_LIST` | gram_ppo.py | `""` | 论文未用 |
| `GRAM_TEACH_PERT` | gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_TEACH_RHO` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_TEACH_SELFMIR` | fault_family.py, gram_ppo.py | `"0"` | 论文未用 |
| `GRAM_TEACH_SETS` | fault_family.py, gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_TEACH_UPW` | fault_family.py | | 论文未用 |
| `GRAM_TEACH_UPW2` | fault_family.py | | 论文未用 |
| `GRAM_TEACH_UPW_LIST` | fault_family.py | | 论文未用 |
| `GRAM_TERM_EVAL` | context_env_wrapper.py, unitree_go2_custom_env.py | `"0"` | 论文未用 |
| `GRAM_XC_CRITIC_TRUE` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `GRAM_XC_TRAIN_CLF` | gram_on_policy_runner.py | `""` | 论文未用 |
| `GRAM_YU_ASSIST` | gram_on_policy_runner.py | `"0"` | 论文未用 |
| `SCREEN_FAULT_GROUP` | screen_eval.py | `"none"` | 论文未用 |
| `SCREEN_MODES` | screen_eval.py | `"full,selective,nominal,zero,gram"` | 论文未用 |
| `SCREEN_OUT` | screen_eval.py | | 论文未用 |

### 评测代码树 `src/eval_tree`（129 个）

| 开关 | 读取它的文件 | 默认值 | 用途 |
|---|---|---|---|
| `GRAM_ACT_RAW30` | gram_actor_critic.py | `"0"` | **发布** |
| `GRAM_CRITIC_PRIV` | unitree_go2_custom_env.py | `"0"` | 论文未用 |
| `GRAM_GO2W_URDF` | go2w_assets.py | `（占位路径，见 SANITIZATION.md）` | **发布** |
| `GRAM_GO2W_USD_DIR` | go2w_assets.py | `（占位路径，见 SANITIZATION.md）` | **发布** |
| `GRAM_HIDE_MOTOR_CONTEXT` | context_env_wrapper.py | `"0"` | 论文未用 |
| `GRAM_LEGSHARE` | gram_actor_critic.py | `"0"` | **发布** |
| `GRAM_LEGSHARE_FR` | legshare.py | `"0"` | 论文未用 |
| `GRAM_LS_FIXED` | legshare.py | `"0"` | **发布** |
| `GRAM_LS_NOBIT` | legshare.py | `"0"` | **发布** |
| `GRAM_MIRROR_AVG` | gram_actor_critic.py | `"0"` | **发布** |
| `GRAM_PAN_OFFICIAL` | gram_actor_critic.py | `"0"` | 论文未用 |
| `GRAM_RJF_CTX` | gram_actor_critic.py | `"0"` | 论文未用 |
| `GRAM_RJF_HPREV` | gram_actor_critic.py | `"0"` | 论文未用 |
| `GRAM_SIGMA_TIE` | gram_actor_critic.py | `"0"` | **发布** |
| `GRAM_SIGMA_TYPE` | gram_actor_critic.py | `"0"` | **发布** |
| `WRENCH` | ca_eval.py, wrench_util.py | `""` | 论文未用 |
| `WRENCH_SEED` | wrench_util.py | `"7"` | 论文未用 |
| `W_ADELAY` | ca_eval.py | `"0"` | 论文未用 |
| `W_ANOISE` | ca_eval.py | `"0"` | 论文未用 |
| `W_ANOISE_ON` | ca_eval.py | `"0"` | 论文未用 |
| `W_BEHAV` | ca_eval.py | `"0"` | 论文未用 |
| `W_BWRENCH` | ca_eval.py | `""` | 论文未用 |
| `W_BWR_ON` | ca_eval.py | `"0"` | 论文未用 |
| `W_CA_CHECK` | ca_eval.py | `"0"` | 论文未用 |
| `W_CA_TS` | ca_eval.py | `"0"` | 论文未用 |
| `W_CA_TSK` | ca_eval.py | `"5"` | 论文未用 |
| `W_CA_TSMODES` | ca_eval.py | `"gram"` | 论文未用 |
| `W_CA_WIN` | ca_eval.py | `"-1"` | 论文未用 |
| `W_CMAP_DIR` | ca_eval.py | `（占位路径，见 SANITIZATION.md）` | 论文未用 |
| `W_CMDCELLS` | ca_eval.py | `""` | 论文未用 |
| `W_CMDCLIP` | ca_eval.py | `""` | 论文未用 |
| `W_CMDGRID` | ca_eval.py | `"0"` | **发布** |
| `W_CMDRAND` | ca_eval.py | `"0"` | 论文未用 |
| `W_CMDREV` | ca_eval.py | `"-1"` | 论文未用 |
| `W_CMDSEQ` | ca_eval.py | `""` | 论文未用 |
| `W_CMDSET` | ca_eval.py | `""` | 论文未用 |
| `W_CMDSTOP` | ca_eval.py | `"-1"` | 论文未用 |
| `W_DET` | ca_eval.py | `"0"` | **发布** |
| `W_DET_ALIGN` | ca_eval.py | `"0"` | 论文未用 |
| `W_DET_CAL` | ca_eval.py | `""` | 论文未用 |
| `W_DET_FA` | ca_eval.py | `"100,700"` | **发布** |
| `W_DET_FLOOR` | ca_eval.py | `"1.0"` | 论文未用 |
| `W_DET_FLOOR_W` | ca_eval.py | `E("W_DET_FLOOR", "1.0"` | 论文未用 |
| `W_DET_GRID` | ca_eval.py | `""` | 论文未用 |
| `W_DET_GRID_F` | ca_eval.py | `"0.02,0.05,0.10"` | 论文未用 |
| `W_DET_GRID_S` | ca_eval.py | `"proj,abs"` | 论文未用 |
| `W_DET_H` | ca_eval.py | `"-1"` | **发布** |
| `W_DET_HS` | ca_eval.py | `",".join(str(h_` | 论文未用 |
| `W_DET_LAG` | ca_eval.py | `"0"` | **发布** |
| `W_DET_MLAG` | ca_eval.py | `str(DETNL[0` | **发布** |
| `W_DET_NOISE` | ca_eval.py | `"0"` | **发布** |
| `W_DET_RATIO` | ca_eval.py | `"0.2"` | 论文未用 |
| `W_DET_SEED` | ca_eval.py | `"0"` | **发布** |
| `W_DET_SIGMA` | ca_eval.py | `"0.05"` | **发布** |
| `W_DET_STAT` | ca_eval.py | `"proj"` | **发布** |
| `W_DET_WIN` | ca_eval.py | `"3"` | 论文未用 |
| `W_DIAG` | ca_eval.py | `"0"` | 论文未用 |
| `W_DMASK` | ca_eval.py | `""` | **发布** |
| `W_DOFF` | ca_eval.py | `"-1"` | 论文未用 |
| `W_DUMP` | ca_eval.py | `""` | 论文未用 |
| `W_DUMP_POST` | ca_eval.py | `"60"` | 论文未用 |
| `W_DUMP_PRE` | ca_eval.py | `"100"` | 论文未用 |
| `W_ENCOFF` | ca_eval.py | `"0"` | 论文未用 |
| `W_EPLEN` | ca_eval.py | `"0"` | 论文未用 |
| `W_EXTRA` | ca_eval.py | `""` | 论文未用 |
| `W_FAULT` | ca_eval.py | `"none"` | 论文未用 |
| `W_FB_B` | ca_eval.py | `"0.25"` | 论文未用 |
| `W_FB_CROUCH` | ca_eval.py | `"0,0.6,-1.2"` | 论文未用 |
| `W_FB_HOLD` | ca_eval.py | `"default"` | 论文未用 |
| `W_FB_K` | ca_eval.py | `"1.0"` | 论文未用 |
| `W_FB_KD` | ca_eval.py | `"1.5"` | 论文未用 |
| `W_FB_KP` | ca_eval.py | `"60"` | 论文未用 |
| `W_FB_SIGN` | ca_eval.py | `"1"` | 论文未用 |
| `W_FRAMES` | ca_eval.py | `""` | 论文未用 |
| `W_FRAME_DIR` | ca_eval.py | `out + "_frames"` | 论文未用 |
| `W_FRAME_ENV` | ca_eval.py | `"0" ; '0'` | 论文未用 |
| `W_FRAME_MODE` | ca_eval.py | `mode` | 论文未用 |
| `W_FRICSIDE` | ca_eval.py | `""` | 论文未用 |
| `W_FZ_MIN` | ca_eval.py | `"10"` | 论文未用 |
| `W_GBIAS` | ca_eval.py | `""` | 论文未用 |
| `W_GBIAS_ON` | ca_eval.py | `"0"` | 论文未用 |
| `W_GRID_VX` | ca_eval.py | `"-1,-0.5,0,0.5,1"` | **发布** |
| `W_GRID_VY` | ca_eval.py | `"-1,-0.6,-0.2,0.2,0.6,1"` | **发布** |
| `W_GROUND` | ca_eval.py | `"/World/ground/terrain/GroundPlane/Colli` | 论文未用 |
| `W_GYROBIAS` | ca_eval.py | `""` | 论文未用 |
| `W_HLOCK_D` | ca_eval.py | `"1e3"` | 论文未用 |
| `W_HLOCK_K` | ca_eval.py | `"1e5"` | 论文未用 |
| `W_HLOCK_MODE` | ca_eval.py | `"both"` | 论文未用 |
| `W_HY_CHECK` | ca_eval.py | | 论文未用 |
| `W_INIT` | ca_eval.py | `""` | 论文未用 |
| `W_LOCK_DAMPING` | ca_eval.py | `"5000"` | 论文未用 |
| `W_LOCK_EPS` | ca_eval.py | `"0.005"` | 论文未用 |
| `W_LOCK_VT0` | ca_eval.py | `"0"` | 论文未用 |
| `W_MASK_ACTION` | ca_eval.py | `"0"` | 论文未用 |
| `W_MASK_SEED` | ca_eval.py | `"11"` | **发布** |
| `W_MAXC` | ca_eval.py | `"8"` | 论文未用 |
| `W_MECH` | ca_eval.py | `"0"` | 论文未用 |
| `W_MFAULT` | ca_eval.py | `"dead"` | 论文未用 |
| `W_MIRCHK` | ca_eval.py | `"0"` | 论文未用 |
| `W_MIRVARS` | ca_eval.py | `""` | 论文未用 |
| `W_MODES` | ca_eval.py | `"gram,zero,full"` | **发布** |
| `W_NOTERM` | ca_eval.py | `"0"` | 论文未用 |
| `W_OBSNOISE` | ca_eval.py | `"1"` | 论文未用 |
| `W_ONSET` | ca_eval.py | `"0"` | **发布** |
| `W_OUT` | ca_eval.py | | **发布** |
| `W_P0` | ca_eval.py | `"0"` | **发布** |
| `W_P0_B2` | ca_eval.py | `"550"` | 论文未用 |
| `W_P0_DEPDET` | ca_eval.py | `"0"` | **发布** |
| `W_P0_ENVSEED` | ca_eval.py | `"1"` | 论文未用 |
| `W_P0_MAVG_DEP` | ca_eval.py | `"0"` | **发布** |
| `W_P0_MIRPAIR` | ca_eval.py | `"0"` | **发布** |
| `W_P0_PASSIVE` | ca_eval.py | `""` | **发布** |
| `W_PAYLOAD_OFF` | ca_eval.py | `""` | 论文未用 |
| `W_PUSH` | ca_eval.py | `""` | 论文未用 |
| `W_RANDSCEN` | ca_eval.py | `""` | 论文未用 |
| `W_SAMPLE` | ca_eval.py | `"0"` | 论文未用 |
| `W_SET` | ca_eval.py | `"all"` | 论文未用 |
| `W_SWAP_CK` | ca_eval.py | `""` | 论文未用 |
| `W_SWITCH_CK` | ca_eval.py | | 论文未用 |
| `W_SW_CHECK` | ca_eval.py | `"0"` | 论文未用 |
| `W_TERMBASE` | ca_eval.py | `"0"` | **发布** |
| `W_TERRAIN` | ca_eval.py | `""` | 论文未用 |
| `W_TLIM` | ca_eval.py | `"1"` | **发布** |
| `W_TRACE` | ca_eval.py | `""` | 论文未用 |
| `W_TSERIES` | ca_eval.py | `"0"` | 论文未用 |
| `W_WHEEL_R` | ca_eval.py | `"0.086" if wheels is not None else "0.0"` | 论文未用 |
| `W_XC_CLF` | ca_eval.py | `""` | 论文未用 |
| `W_XC_LS` | ca_eval.py | `"0"` | 论文未用 |
| `W_ZEROACT` | ca_eval.py | `"0"` | 论文未用 |
