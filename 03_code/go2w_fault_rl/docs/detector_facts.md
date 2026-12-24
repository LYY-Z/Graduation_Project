# 故障检测器：代码里看得到的三项事实

只陈述代码和任务行里能直接读到的内容，不含任何评测结果。读的文件（本包路径；行号与服务器文件相同，脱敏不改变行数）：

- **D** = `src/eval_tree/source/det_rule.py`（服务器 md5 见 `MANIFEST.md`，与服务器逐字节一致）
- **C** = `src/eval_tree/source/ca_eval.py`
- **P** = `src/eval_tree/source/p0_eval.py`
- **J** = `configs/eval/ca_jobs_g1_template.txt`、`configs/eval/evalq_jobs_snapshot.txt`、`scripts/evaluate/gen_jobs.py`

检测器只存在于评测代码树；训练代码树里没有检测器，训练时策略读到的失效标志是真实值（`src/train_tree/source/algs/gram/d1_train.py` 的 `deploy_context`）。

## 0 先说明：主评测不运行检测器

- 评测的每个"模式"决定策略读到什么上下文。论文各表的读点评测用模式 `dep`（J：读点任务行的最后一个字段是 `dep`；`scripts/evaluate/p1b_jobs.py` 的 `dev` 分支把模板行的模式改成 `dep`）。
- `dep` 模式下策略读到的是 `deploy_context(env, ctx, nact)` 的输出（C 第 1086–1087 行）：失效标志直接取自仿真器里执行器的真实强度系数，`dead = (sc == 0)`（P 第 139–165 行，其中 `dead` 在第 159 行附近）。失效电机一失效，标志在同一步就是真值，没有延迟、没有误差。
- 检测器对象只在模式为 `det`、`detv`、`deto`、`deto:D`、`fa` 时才创建（C 第 808 行 `dets = None`，第 1034–1057 行创建）。所以 `dep` 模式的任务行虽然也带着 `W_DET=1` 和一组 `W_DET_*` 参数，这些参数在该模式下不起作用。
- 检测器真正闭环参与控制的只有模式 `det`。任务行快照里使用 `det` 的是"延迟、误报、检测器闭环"这一组评测（J：`gen_jobs.py` 的 `B4_MODES = "deto:2,deto:5,deto:10,fa,det"`；`configs/eval/b4_phase2_jobs.txt` 中对称网络的 14 行）。

## 1 健康预测值怎么算

论文评测的任务行用 `W_DET_STAT=cusum`，对应 D 的 `Cusum` 类（第 271 行起）。每个控制步（策略步，0.02 s）在 `env.step` 之后调用一次 `update(t, computed, applied, alive)`（C 第 1368–1370 行），输入是刚仿真完这一步的两个量，按执行器顺序取 16 个电机：

- `computed` = Isaac Lab 的 `robot.data.computed_torque`：显式执行器模型由策略给出的目标和实测状态算出的 PD 需求力矩（D 文件头第 5–6 行的说明：Kp (q* − q) + Kd (dq* − dq)，轮 Kp = 0）。
- `applied` = `robot.data.applied_torque`：实际写入 PhysX 的力矩。

**健康预测值 m_t**（D 第 306–308 行）：

1. `mr = dc_clip(computed)`：把 PD 需求力矩按"强度系数为 1.0 的健康电机"做与执行器相同的两象限直流电机限幅（D 第 247–268 行 `dc_limits`、`dc_clip`；注释写明与 `envs_utils.py` 的 `ScaledDCMotor._clip_effort` 同一算式）。限幅用到执行器对象里上一仿真子步的关节速度 `_joint_vel`、饱和力矩 `_saturation_effort`、速度上限 `velocity_limit`、力矩上限 `effort_limit`：
   - 上界 = clip(sat·(1 − v/v_lim), 0, τ_lim)，下界 = clip(sat·(−1 − v/v_lim), −τ_lim, 0)，m 的原始值夹在两者之间。
   - Go2-W 配置里三者是 23.5 N·m、30 rad/s、23.5 N·m（`src/eval_tree/source/envs/go2w_assets.py` 第 106–108、121–123 行）。
2. 一阶滞后：`m_t = m_{t−1} + a_m·(mr − m_{t−1})`，`a_m = 1 − exp(−1/mlag)`；第一步直接取 `mr`；`mlag ≤ 0` 时不滞后（D 第 26–27 行 `_lag_alpha`，第 308 行）。任务行 `W_DET_MLAG=2`，即 a_m = 1 − e^(−0.5) ≈ 0.393。

**力矩"测量值" y_t**（模拟的传感器，D 第 314–319 行）：`applied` 加高斯噪声（标准差 = `noise` × 力矩上限），再过一阶滞后（系数 1 − exp(−1/lag)）。任务行 `W_DET_NOISE=0.05`、`W_DET_LAG=2`。噪声用检测器自己的随机数发生器（种子 `W_DET_SEED` + 1000×传感器序号，D 第 289–290 行），不占用全局随机数流。

**统计量**（D 第 303–304、320 行）：

- 单步对数似然比 `l_t = (m_t² − 2·m_t·y_t) / (2σ²)`，σ = `sigma` × 力矩上限。
- 累积和 `S_t = max(0, S_{t−1} + l_t)`，每个电机一个。
- 判定（D 第 326–329 行）：`S_t > h` 且机器人存活时置标志；标志一旦置位就**锁存**，之后不清除。

D 文件头第 236–242 行的注释给出同样的定义："m_t = healthy-model prediction of the applied torque ... l_t = (m_t^2 − 2 m_t tau_est_t) / (2 sigma^2), S_t = max(0, S_{t−1} + l_t), flag (latched) when S_t > h ... No window, no floor"。

同一文件里还有另外两个类：`DetRule`（滑动窗口上的力矩比值规则，`W_DET_STAT=proj` 或 `abs`）和 `DetGrid`（一次记录多组参数、不参与控制，模式 `detv`）。论文评测的任务行不用它们。

## 2 参数与阈值

任务行里的取值（开发集模板 `ca_jobs_g1_template.txt` 的 9 行都带这一组，由模板生成的开发集读点行 `G1W_*` 和积压评测行随之带上；另一类读点行 `P1TW_*`（专门组合的配对评测）不带 `W_DET_*`，只用 `dep` 模式）：

`W_DET=1 W_DET_STAT=cusum W_DET_H=20 W_DET_NOISE=0.05 W_DET_LAG=2 W_DET_MLAG=2 W_DET_SIGMA=0.05 W_DET_SEED=1 W_P0_DEPDET=1`

| 参数 | 环境变量 | 任务行取值 | 代码默认值 | 读取位置 | 含义 |
|---|---|---|---|---|---|
| 总开关 | `W_DET` | 1 | 0（关） | C 第 159 行 | 允许使用 `det`、`deto`、`fa` 等模式 |
| 统计量类型 | `W_DET_STAT` | `cusum` | `proj` | C 第 164、177 行 | `cusum` 用 `Cusum` 类 |
| 判定阈值 h | `W_DET_H` | 20 | −1（闭环模式下必须给正值，否则断言失败，C 第 1043 行） | C 第 175 行 | `S_t > h` 置标志 |
| 检测器假设的噪声 σ | `W_DET_SIGMA` | 0.05 | 0.05 | C 第 175 行 | 乘力矩上限，23.5 N·m 时为 1.175 N·m |
| 检测器假设的滞后 | `W_DET_MLAG` | 2 步 | 等于 `W_DET_LAG` 的第一个值 | C 第 175 行 | 健康预测值的一阶滞后 |
| 模拟传感器噪声 | `W_DET_NOISE` | 0.05 | 0 | C 第 170 行 | 乘力矩上限 |
| 模拟传感器滞后 | `W_DET_LAG` | 2 步 | 0 | C 第 170 行 | 一阶滞后，单位为控制步 |
| 随机种子 | `W_DET_SEED` | 1 | 0 | C 第 163 行 | 传感器噪声与误报注入的种子 |
| 误报注入的时间范围 | `W_DET_FA` | `250,251`（仅"延迟、误报、闭环"这组评测） | `100,700` | C 第 168 行 | `fa` 模式：每台机器人随机一个健康电机，从该范围内的某一步起被报为失效 |
| 以部署条件向量为起点 | `W_P0_DEPDET` | 1 | 0 | C 第 156 行 | 见第 3 节 |

力矩上限取自执行器对象的 `effort_limit`（C 第 1036–1037 行），腿和轮分别读取；Go2-W 配置中两者都是 23.5 N·m。创建检测器时日志会打印 `[DET] ... effort limit legs ... wheels ...`（C 第 1057 行）。

其余只对 `DetRule` / `DetGrid` 有效、论文评测不用的参数（代码默认值）：`W_DET_WIN=3`、`W_DET_FLOOR=1.0`、`W_DET_FLOOR_W`（同 `W_DET_FLOOR`）、`W_DET_RATIO=0.2`、`W_DET_ALIGN=0`、`W_DET_CAL`、`W_DET_GRID`、`W_DET_GRID_F=0.02,0.05,0.10`、`W_DET_GRID_S=proj,abs`、`W_DET_HS`（`detv` 模式一次记录的阈值序列，默认 2.5×2^(k/2)，k=0…24）。

## 3 检测器输出如何替换真实失效标志

**代码位置**：C 第 1034–1079 行（构造策略读到的上下文 `ctx_hat`）与第 1131–1146 行（把 `ctx_hat` 交给各种网络）。

**步骤**（模式 `det`）：

1. 起点：`ctx_hat = ctx.clone()`（真实上下文）；若 `W_P0_DEPDET=1`，改为 `ctx_hat = deploy_context(env, ctx, nact)`，即质量、摩擦、关节零偏三类取标称值（C 第 1059–1061 行）。`W_P0_DEPDET` 默认 0，任务行为 1。
2. 把最后 16 维（电机强度项）整体替换为检测器的输出：`ctx_hat[:, -nact:] = dets[0].context_entries()`（C 第 1066–1067 行）。
3. `context_entries()`（D 第 334–336 行）：被置标志的电机取 **−5.0**，其余取 **0.0**。按训练配置的强度范围 [0.8, 1.2] 做归一化（−1 + 2·(x − 0.8)/0.4）时，0.0 对应标称强度 1.0，−5.0 对应强度 0；这与 `dep` 模式下 `deploy_context` 给健康电机和失效电机的值相同（P 第 160–162 行的算式代入同一范围所得；范围取自 `FACT_CHECK_CODE.md` B13，未另行核对落盘配置中的归一化参数）。
4. 交给网络：
   - 整机网络：`z = ac.encode_context(ctx_hat)`，经上下文编码器后进入策略（C 第 1074 行）。
   - 共享网络：`ac._ls_ctx = ctx_hat`，直接读 30 维向量（C 第 1133–1135 行；条件 `_xcls` 包含 `det` 族模式和 `dep`）。
   - 对称网络：评测代码树里只有 `dep` 模式允许读部署条件向量（`_madep`，C 第 1140–1141 行），在 `det` 族模式下会触发断言。对称网络的这组评测在副本树里运行，那里的条件扩到了 `det`、`deto`、`deto:D`、`fa`（`src/variants/b4_flag_error_eval/source/ca_eval.py` 第 1152 行），并且仍要求 `W_P0_MAVG_DEP=1`。

**时序**：检测器在第 t 步 `env.step` 之后用这一步的力矩更新（C 第 1368–1370 行，行内注释 "detector reads the torques of the step just simulated; its flags act from the next step"），所以第 t 步置位的标志从第 t+1 步起进入策略输入。标志锁存；机器人已终止时不再置新标志。

**默认值**：`W_DET` 默认 0，`W_MODES` 默认 `gram,zero,full`（C 第 159 行；模式默认值在 C 的环境变量读取处），即不加任何开关时评测既不运行检测器，也不替换标志。使用检测器输出需要同时满足：`W_DET=1`、模式列表里有 `det`、`W_DET_STAT=cusum` 时给出正的 `W_DET_H` 且只给一组噪声与滞后（C 第 1043 行断言）。

**相关的对照模式**（同一段代码，C 第 1066–1073 行）：

| 模式 | 电机强度项的来源 |
|---|---|
| `dep` | 真实失效标志，无延迟（不经过检测器） |
| `deto` | 真实失效掩码，从失效时刻起（`context_entries(oracle_t=t)`） |
| `deto:D` | 真实失效掩码，晚 D 个控制步（`oracle_t = t − D`）；D 第 334–335 行：`dead & (oracle_t >= onset)` |
| `det` | 检测器标志（上文） |
| `fa` | 不运行检测器；`FalseAlarm` 类让每台机器人一个随机的健康电机从给定步起被报为失效（D 第 206–226 行），其余项保持 `ctx_hat` 原值 |

副本树另有两个开关只作用于 `deto`、`deto:D` 的输出（`src/variants/b4_flag_error_eval/source/ca_eval.py` 第 157–163、1082 行；规则在同目录 `flag_edit.py` 文件头）：`W_FLAG_DROP=1` 去掉编号最小的那个标志（漏报），`W_FLAG_SWAP=leg|mirror` 把它移到同腿或镜像腿的电机上（错位）。默认都关。任务行快照 `configs/eval/b4_phase2_jobs.txt` 中这三种各 42 行，模式均为 `deto:0`。

## 4 本文件的依据

- 以上全部由读源码和任务行得出。
- 归一化范围 [0.8, 1.2] 取自 `src/train_tree/source/envs/unitree_go2_cfg.py` 的 `motor_strength_mult_context_scale_min`、`motor_strength_mult_context_scale_max`。
- "论文各表用哪种模式"由任务行文件推出；每张表具体对应哪些任务行见 `docs/RESULTS_MAP.md`。
