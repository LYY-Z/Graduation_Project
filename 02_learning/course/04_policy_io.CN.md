# 04 策略的输入与输出：一个控制步从头到尾

> 课程算法半的第一章。前面的章节（01 仿真器、02 环境）讲了"机器人和世界怎么搭"，这一章回答：**策略每 20 ms 看到什么、算什么、输出什么，输出怎样变成电机力矩。** 学完后你应该能不看代码，回答"一个控制步里每个张量的形状是多少"。

约定：
- 本章以我们实际训练的 **Go2-W（12 个腿关节 + 4 个轮子，共 16 个执行器）** 为准，括号里给出原版 Go2（12 执行器）的数字做对照。
- 代码出处：本仓库没有源码副本，本章已对照服务器上的实际代码核实：训练工作树 `$G/source/`（`$G` = `/data3/robotic_dog/lyy_ws/gram_innov/code/gram_go2w`）、Isaac Lab 2.3.2（`$IL` = `/data3/robotic_dog/lyy_ws/gram_compatibility/work/IsaacLab/source`）、rsl_rl 2.0.0（`$RL` = `/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/rsl_rl/rsl_rl`），以及训练日志与保存的 `params/env.yaml`。算法文件（`algs/gram/*.py`）与上游 GRAM 逐行相同；环境文件含我们的 Go2-W 改动，行号与旧精读不同时以本章为准。仍无法核对的写【未核实】并说明原因。
- 【代码事实】= 读代码得出；【推导】= 由代码事实算出；【未核实】= 没有验证。

---

## 本章在总图里的位置

```mermaid
flowchart LR
  C01["01 仿真器"] --> C02["02 环境"]
  C02 --> C04["04 策略输入输出 本章"]
  C04 --> C05["05 RL与PPO"]
  C05 --> C06["06 适应与鲁棒"]
  C06 --> C07["07 GRAM"]
  C07 --> C08["08 我们的工作"]
  C04 -. 观测 动作 力矩 .-> C02
  style C04 fill:#ffe9a8,stroke:#b8860b
```

本章只讲**一个时间步**。"策略的参数怎么来的"在 05；"策略为什么还要多看一个 8 维向量 z"在 07，本章先把 z 当作一个 8 维的额外输入。

---

## 1. 是什么：一个控制步的全貌

### 1.1 数据流图（含张量形状）

下图以 Go2-W 为例，B 表示并行环境数（训练时 4096）。

```mermaid
flowchart TB
  subgraph SIM["仿真器 物理世界 200 Hz"]
    ST["机器人真实状态 位姿 速度 关节 接触"]
  end
  CMD["速度指令 vx vy wz 3维"]
  ST -->|"传感器模型 加噪声"| OBS["原始观测 B x 53"]
  CMD --> OBS
  OBS -->|"经验归一化 减均值除标准差"| NOBS["归一化观测 B x 53"]
  NOBS -->|"滑动窗口 保留最近16步"| HIS["观测历史 B x 16 x 53 共848维 本章不用 给07"]
  Z["隐变量 z B x 8 来自07 教师或学生"]
  NOBS --> CAT["拼接 B x 61"]
  Z --> CAT
  CAT --> ACTOR["actor MLP 61-512-256-128-16 ELU"]
  ACTOR --> MEAN["动作均值 mu B x 16"]
  MEAN -->|"训练 采样 mu + sigma x eps"| ACT["原始动作 a B x 16"]
  MEAN -->|"评估 取均值"| ACT
  ACT --> SPLIT{"按关节类型分流"}
  SPLIT -->|"前12维 腿"| LEG["q目标 = 0.25 x a 髋再乘0.5 + q默认 + 零偏 再限幅"]
  SPLIT -->|"后4维 轮"| WH["v目标 = 5.0 x a"]
  LEG --> PD["腿 PD Kp25 Kd0.5"]
  WH --> PDW["轮 速度阻尼 Kp0 Kd0.5"]
  PD --> MOTOR["电机模型 乘强度倍数 再按转速限幅 上限23.5 Nm"]
  PDW --> MOTOR
  MOTOR -->|"力矩 B x 16 每个物理步重算 共4次"| SIM
```

> 61 = 53 + 8，是 actor 的输入维度。【已核实】观测管理器日志 `Active Observation Terms in Group: 'policy' (shape: (53,))`；网络日志 `Context Actor MLP: Linear(in_features=61, out_features=512)`、`Context Critic MLP: Linear(in_features=61 …)`、历史编码器 `Linear(in_features=848 …)`（848 = 16 × 53）、对抗者 `Linear(in_features=53 …)`（`/data3/robotic_dog/lyy_ws/gram_innov/logs_console/go2w_smoke_train.log:648-662, 700-745`）。所以冒烟记录里的"61"是 actor/critic 的输入维度（53 观测 + 8 维 z），观测本身是 53 维。观测项的顺序与维度和下表一致（同日志 `:653-659`）。

### 1.2 一步里发生的事（时序）

```mermaid
sequenceDiagram
  participant P as 策略 50 Hz
  participant A as 动作处理
  participant D as 执行器 200 Hz
  participant W as 物理引擎
  P->>A: 原始动作 a 共16维
  A->>D: 腿 目标角 q星 轮 目标角速度 v星 整个策略步内保持不变
  loop 4 个物理子步 每步 5 ms
    D->>W: 按当前 q 和 速度 重新算力矩 tau
    W-->>D: 推进 5 ms 新的 q 和 速度
  end
  W-->>P: 新观测 奖励 是否结束 20 ms 后
```

要点：**策略 50 Hz，物理与 PD 200 Hz，比例 4:1**。【代码事实】`decimation = 4`、`sim.dt = 0.005`（`$IL/isaaclab_tasks/isaaclab_tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:308-311`；训练保存的 `env.yaml:21, 84, 749` 印证 dt 0.005、decimation 4、episode_length_s 20.0）；论文 Sec. VII 也写"target joint angles processed at 50 Hz，PD controller operating at 200 Hz"。一个回合 20 s = 1000 个策略步。

---

## 2. 观测：策略能看到什么，看不到什么

### 2.1 观测项逐项表（Go2-W）

观测是把下列各项按顺序拼成的一个向量。【代码事实】项目与噪声取自 Isaac Lab `ObservationsCfg.PolicyCfg`；GRAM 删去 `base_lin_vel` 与 `height_scan`（原版精读 [02_environment §3.10](../gram/code/02_environment.CN.md)）；Go2-W 的 `joint_pos` 只取腿（[`go2w_assets.py`](../../03_code/gram_innov/patches/go2w/0001-go2w-Go2-W-articulation-and-override-helper-new-file.patch) 末尾 `joint_pos.params`）。

| # | 观测项 | 维度 Go2-W（Go2） | 含义与单位 | 加性均匀噪声（训练时） | 为什么这么设计 |
|---|---|---|---|---|---|
| 1 | `base_ang_vel` | 3（3） | 机身角速度，机身坐标系，rad/s。来源：IMU 陀螺仪 | ±0.2 | 实机有 IMU；感知机身转动 |
| 2 | `projected_gravity` | 3（3） | 重力方向在机身坐标系下的单位向量。水平时约 (0, 0, −1)，无量纲 | ±0.05 | 等价于"机身倾斜角"，IMU 可得 |
| 3 | `velocity_commands` | 3（3） | 指令 [vx, vy, wz]，m/s、m/s、rad/s | 无 | 任务目标必须告诉策略 |
| 4 | `joint_pos` | **12**（12） | 腿关节角减默认角，rad。**不含轮角** | ±0.01 | 轮角无限增大且无意义，所以去掉 |
| 5 | `joint_vel` | **16**（12） | 全部关节角速度减默认值（默认 0），rad/s。**含 4 个轮速** | ±1.5 | 轮速是重要信息（在滚多快） |
| 6 | `actions` | **16**（12） | 上一个控制步的原始动作 | 无 | 让策略知道自己刚才做了什么，便于平滑与估计延迟 |
| | **合计** | **53（45）** | 3+3+3+12+16+16 | | |

- 【推导】Go2：3+3+3+12+12+12 = 45。已有文档里"45"一直标【推断】，Go2-W 的 53 也是推导值，见 1.1 的提示。
- 噪声是**每个控制步独立采样**的均匀噪声，范围是项的绝对大小而不是百分比；`joint_vel` 的 ±1.5 rad/s 相对关节真实速度（常见数 rad/s 量级）已经很大，这是为了模拟真机编码器差分测速的噪声。评估时是否关噪声由命令行开关 `--disable_obs_noise` 决定，**默认不关**（`$G/source/utils/cli_utils.py:341`，`store_true`；`envs/unitree_go2_cfg.py:108` 默认 `False`；`envs/unitree_go2_custom_env.py:256-257` 为真才置 `enable_corruption=False`），评估脚本 `w_eval.py` 也没有传这个开关，只提供 `W_OBSNOISE` 倍率（`gram_w/source/w_eval.py:38, 92, 109-113`）。因此**评估默认带观测噪声**。训练保存的 `env.yaml` 里 `enable_corruption: true`，噪声范围与上表一致（`$G/logs/unitree_go2w_custom/2026-11-30_21-45-47_go2w_gram_fault_s1/params/env.yaml:438-525`）。【已核实】
- 没有手工缩放系数（Isaac Lab 这个任务没有 `obs_scales`），尺度统一交给下面的经验归一化。

### 2.2 经验归一化（在观测进网络之前）

runner 里 `obs_normalizer = EmpiricalNormalization`（`empirical_normalization=True`，原版精读 [06 §2.2](../gram/code/06_runner_train_eval.CN.md)）：

$$\hat{x}_i = \frac{x_i - \mu_i}{\sigma_i + \epsilon}$$

μ、σ 是训练过程中对**每一维**的滑动均值和标准差，随采样不断更新；训练结束后冻结并存进 checkpoint。作用：让各维量级接近（关节速度可以到几十 rad/s，投影重力只在 ±1），否则网络第一层的学习会被大尺度维度主导。部署时必须用**同一组 μ、σ**，否则策略看到的输入和训练时不是同一尺度。ε = 0.01（rsl_rl `EmpiricalNormalization(shape, eps=1e-2, until=None)`，`$RL/modules/normalizer.py:14, 51`；runner 用 `until=None`，即训练全程持续更新，`$G/source/algs/gram/gram_on_policy_runner.py:61-62`；σ = sqrt(滑动方差)，按批增量更新，`normalizer.py:57-69`）。【已核实】

### 2.3 什么是"没有观测到"的

这是理解后面所有章节的关键。策略**只有本体感觉（proprioception）和指令**，没有：

| 没有的量 | 为什么重要 | 策略怎么办 |
|---|---|---|
| 机身线速度 | 速度跟踪任务的"被跟踪量"本身不可测 | 靠关节、IMU 隐式估计（GRAM 特意删了 `base_lin_vel`，因为实机没有可靠测量） |
| 地形高度 | 平地训练，不看地形 | 无 |
| 环境参数：摩擦、附加质量 | 决定同样动作会产生什么结果 | **没有直接观测**，这正是 07 里"上下文（context）"要解决的 |
| 电机强度、关节零偏、故障 | 同上 | 同上 |
| 足端或轮子的接触力 | 实机无传感器 | 无 |
| 轮子的绝对转角 | 无意义 | 只给轮速 |

由此得到一个重要判断：**这是一个部分可观测问题（POMDP）。** 同样的观测，在不同的摩擦、负载、电机状态下，对应的最佳动作不同。解决办法有两条：把"最近 16 步观测"当作隐含的状态估计依据（历史编码器，07），或者训练时偷看环境参数（特权信息，06）。

### 2.4 速度指令是什么

- 指令 = [vx, vy, wz]，vx、vy ∈ [−1, 1] m/s，每 10 s 重采样，2% 的环境收到"站着别动"（原版精读 02_environment §2.2(8)；`heading_command=True` 与 `resampling_time_range=(10,10)` 也可在 Isaac Lab `CommandsCfg` 里核对）。
- **航向模式**：不直接采样 wz，而是采样目标朝向，wz 由"朝向误差 × 刚度"得到（`heading_control_stiffness = 0.5`，限幅 ±1 rad/s）。所以评估时即使"指令不重采样"，wz 仍会随朝向变化。【已核实】公式（`$IL/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py:126-163`）：重采样时 vx、vy、wz 各自在范围内均匀采样，并采样目标朝向 θ* ~ U(−π, π)；`rel_heading_envs=1.0`，所以所有环境都走航向模式；每个控制步 wz = clip(0.5 × wrap_to_pi(θ* − θ机身), −1, 1)；`rel_standing_envs=0.02`：2% 的环境指令被强制为全 0。训练配置（`env.yaml:911-930`）：重采样间隔 (10, 10) s，vx、vy ∈ [−1, 1]，wz 范围 [−1, 1]，航向 [−π, π]。评估模式下命令行解析把航向范围设为 (0, 0)、站立比例设 0、重采样间隔设 1e6 s，即目标朝向固定为 0 且指令不重采样（`$G/source/utils/cli_utils.py:480-506`）。
- 指令在观测里是 3 个数。训练时的跟踪奖励见 05。

---

## 3. 策略网络：一次前向计算

### 3.1 结构

| 部件 | 输入 | 隐藏层 | 输出 | 激活 | 代码出处（`$G/source/algs/gram/gram_actor_critic.py`，行号已对照服务器核对） |
|---|---|---|---|---|---|
| **actor** | 观测 53 + z 8 = **61** | 512 → 256 → 128 | **16**（动作均值） | ELU，最后一层无激活 | `gram_actor_critic.py:91-104` |
| critic（05 讲） | 观测 53 + z 8 | 512 → 256 → 128 | 1 | ELU | `:106-116` |
| 动作噪声 `log_std` | — | 16 个独立参数，与状态无关 | σ 共 16 个 | — | `:121-126` |

出处均来自原版精读 [03 §3](../gram/code/03_actor_critic.CN.md)。

【推导】actor 参数量（Go2-W）：
- 61×512+512 = 31,744
- 512×256+256 = 131,328
- 256×128+128 = 32,896
- 128×16+16 = 2,064
- 合计 **198,032**（Go2 约 19 万；两者几乎一样，因为大头在中间层）。

**为什么是 MLP + ELU**：
- 输入只有几十维的向量，没有图像或序列结构，MLP 足够；Margolis 等人的 Walk-these-ways 与 RMA 都用类似规模的 MLP，GRAM 沿用。
- ELU 在负半轴平滑，梯度不会像 ReLU 那样大面积变零，对 RL 这种梯度噪声大的训练更稳；这是工程经验，论文没有消融，不要把它当成"必须"。

### 3.2 前向计算逐步算什么

设一个环境、一个控制步：

1. 取归一化观测 x（53 维）和 z（8 维），拼成 u = [x, z]，61 维。
2. 第一层：h1 = ELU(W1 u + b1)，W1 是 512×61。含义：把 61 个数混合成 512 个"特征"。
3. 第二层：h2 = ELU(W2 h1 + b2)，256 维；第三层：h3 = ELU(W3 h2 + b3)，128 维。逐层提炼。
4. 输出层：μ = W4 h3 + b4，16 维，**没有激活**，因为动作可以取任意实数。代码再把 μ 夹在 [−20, 20]，防数值爆炸（`update_distribution`，`:449-472`，夹值在 `:464`）；σ 另被限制在 [0.01, 10]（`enforce_minimum_std`，`:664-672`）。
5. 这 16 个数是**高斯分布的均值**，每一维配一个独立的标准差 σ_j = exp(log_std_j)。

### 3.3 采样动作与确定性动作

| 场合 | 动作怎么取 | 为什么 |
|---|---|---|
| 训练收集数据 | a = μ + σ ⊙ ε，ε ~ N(0, I)（`distribution.sample()`） | 需要探索：只有尝试不同动作，才能发现更好的；而且 PPO 需要知道"旧策略给这个动作的概率"（05） |
| 评估与部署 | a = μ（`deterministic=True`） | 去掉随机性，成绩可重复，也更平稳 |

σ 的初值是 1.0（冒烟日志 `Mean action noise std: 1.00`），训练中逐步下降；我们的 Go2-W 训练曲线里正常运行约 0.75–0.8（[wheel_leg_redundancy §8.5](../../05_experiments/wheel_leg_redundancy.CN.md) 种子 1、2 的表）。**σ 回升是训练变坏的信号**（种子 3 升到 1.2，见 05 章读曲线一节）。

> 初学者常见误解：策略输出的"动作"不是力矩，也不是最终的关节角，而是**一个无量纲的修正量**，由下一节的缩放和偏移变成目标。

---

## 4. 动作：16 维，每一维是什么

### 4.1 动作向量的构成【代码事实】

由 [`go2w_assets.py`](../../03_code/gram_innov/patches/go2w/0001-go2w-Go2-W-articulation-and-override-helper-new-file.patch) 的 `apply_go2w_overrides` 配置了两个动作项：

| 动作项 | 作用对象 | 维数 | 含义 | 缩放 |
|---|---|---|---|---|
| `joint_pos`（GRAM 自定义 `ShiftScaleClampJointPositionAction`） | `.*_(hip\|thigh\|calf)_joint` 12 个腿关节 | 12 | **目标关节角** | `scale=0.25`，髋再乘 `hip_scale_mult=0.5`（即 0.125），按关节名识别 |
| `joint_vel`（Isaac Lab `JointVelocityAction`） | `.*_foot_joint` 4 个轮关节 | 4 | **目标关节角速度** | `scale=5.0`，`use_default_offset=True`（默认速度 0） |

共 **16 维 = 12 个腿位置目标 + 4 个轮速度目标**，与任务要求一致。缩放系数已核实：腿 `scale=0.25`、轮 `scale=5.0`（`go2w_assets.py:136-153`，保存的 `env.yaml:546, 550, 566`）；髋按关节名（含 `hip`）识别再乘 `hip_scale_mult=0.5`（`envs_utils.py:41-49`；`cli_utils.py:299` 默认 0.5）；零偏 U[−0.1, 0.1]（`envs_utils.py:156-164`，`unitree_go2_cfg.py:81-82`）；动作处理公式 `(a × 动作倍数 × scale) × 髋系数 + 默认角 + 零偏` 再限幅（`envs_utils.py:170-177`）。拼接顺序为先腿后轮【已核实】：动作管理器日志 `Active Action Terms (shape: 16)`：Index 0 `joint_pos` 维度 12，Index 1 `joint_vel` 维度 4（`go2w_smoke_train.log:638-646`）。腿内部顺序【已核实】：`FL/FR/RL/RR_hip`（0–3）、`FL/FR/RL/RR_thigh`（4–7）、`FL/FR/RL/RR_calf`（8–11），之后轮 `FL/FR/RL/RR_foot`（12–15）；来自评估日志打印的执行器编号表 `[W] actuators: [(0,'FL_hip_joint') … (15,'RR_foot_joint')]`（`logs_console/w_wmech_wfam_s2_nom_fric01.log` 的 `[W] actuators` 行；打印代码 `gram_w/source/w_eval.py:165-173`；动作项与执行器都按 articulation 关节顺序匹配，故动作顺序同此）。该顺序与故障编号 0–15 一致（`envs/go2w_assets.py:103-132` 的 `fault_index_offset` 0 / 12）。观测里 `joint_vel` 的 16 维按 articulation 全部关节顺序排列，没有日志直接打印这 16 个名字，【未核实】（按同一树序推断为 hip×4、thigh×4、calf×4、foot×4；确认须在仿真里打印 `robot.joint_names`，本次只读、不能运行仿真）。

### 4.2 从原始动作到目标

**腿（12 维）**：

$$q^{*}_j = \mathrm{clamp}\big(a_j \cdot m_j \cdot s_j + q^{\mathrm{default}}_j + b_j,\ q_j^{\min},\ q_j^{\max}\big)$$

| 符号 | 含义 | 值 |
|---|---|---|
| a_j | 网络输出（采样或均值） | 无量纲，训练后常见 ±1 量级 |
| m_j | 关节倍数，1 为正常，0 为"冻结" | 训练时恒为 1；评估"冻结关节"场景时设 0 |
| s_j | 缩放系数 | 0.25；髋 0.125 |
| q_j^default | 默认站姿角 | Go2-W：髋 0；大腿 0.8；小腿 −1.5 rad；轮 0（`$G/source/envs/go2w_assets.py:62-72` 的 `init_state`，已核实） |
| b_j | **关节零偏**，每个环境每个关节一个固定值 | U[−0.1, 0.1] rad，模拟编码器零位误差；**不对网络可见** |
| q_min, q_max | 关节限位 | 目标超出就截断（`joint_pos_clamp=True`，用 `default_joint_limits`，`envs_utils.py:148-154, 170-177`；训练默认开，`cli_utils.py:320, 752-756`） |

数值例子（Go2-W 小腿，默认 −1.5 rad，该环境零偏 b = +0.07）：

| 步骤 | 计算 | 结果 |
|---|---|---|
| 网络输出 | a = 0.8 | 0.8 |
| 缩放 | 0.8 × 0.25 | 0.20 rad |
| 加默认角 | 0.20 + (−1.5) | −1.30 rad |
| 加零偏 | −1.30 + 0.07 | −1.23 rad |

同样 a = 0.8 用在**髋**上只偏移 0.8 × 0.125 = 0.10 rad，髋左右摆动的幅度被刻意压小，避免劈叉。

**轮（4 维）**：v*_k = 5.0 · a_k（rad/s）。没有位置目标、没有零偏、没有限幅。

【推导】Go2-W 轮的接触半径约 0.086 m（[w_eval.py 注释](../../03_code/gram_innov/scripts/innov/w/w_eval.py) 中 `W_WHEEL_R` 默认值），在不打滑时 a = 1 对应目标线速度 5 × 0.086 ≈ 0.43 m/s。所以速度指令 1 m/s 大约需要 a ≈ 2.3。

### 4.3 为什么这样设计

| 设计 | 理由 |
|---|---|
| 输出**目标位置**而不是力矩 | 位置目标 + 底层 PD 自带"弹簧阻尼"稳定性，策略只需要做高层决策；直接输出力矩要求策略自己学会稳定关节，更难训、对仿真—实机差距更敏感（这是足式 RL 的普遍做法，例如 RMA、Walk-these-ways） |
| 目标 = 默认站姿 + 小缩放 × a | 训练初期 a ≈ 0，机器人就停在站姿，不会一开始就乱抽搐 |
| 轮用速度目标 | 轮是连续旋转关节，位置目标没有意义；速度控制天然适合滚动 |
| 零偏、冻结倍数放在动作处理里 | 它们模拟的是"执行器与指令不一致"，策略不可见，由 07 的上下文去感知 |

---

## 5. 执行器：目标如何变成电机力矩

### 5.1 公式

物理子步里，执行器按**当前**关节角 q、角速度 q̇ 重新计算力矩。【代码事实】`ScaledDCMotor`（`envs_utils.py:345-389`，精读 [02 §4.6](../gram/code/02_environment.CN.md)），参数见 [`go2w_assets.py`](../../03_code/gram_innov/patches/go2w/0001-go2w-Go2-W-articulation-and-override-helper-new-file.patch)：

$$\tau_j = \mathrm{clip}_{\mathrm{DC}}\Big(k_j\,\big[K_p (q^*_j - q_j) + K_d (\dot q^*_j - \dot q_j)\big]\Big)$$

| 执行器组 | 关节 | Kp | Kd | 目标 | 力矩上限 | 速度上限 |
|---|---|---|---|---|---|---|
| `base_legs` | 12 个腿关节 | 25 N·m/rad | 0.5 N·m·s/rad | q*，目标速度 0 | 23.5 N·m | 30 rad/s |
| `wheels` | 4 个轮关节 | **0** | 0.5 | q̇*（动作给的 v*） | 23.5 N·m | 30 rad/s |

- 腿：展开为 τ = 25 (q* − q) − 0.5 q̇，即带阻尼的弹簧。
- 轮：Kp = 0，所以 τ = 0.5 (v* − v)，一个**速度比例控制器**：目标速度与实际速度差 1 rad/s 产生 0.5 N·m。
- k_j 是第 j 个电机的**强度倍数**，训练时每环境每电机在 [0.8, 1.2] 随机，**故障时为 0**（08 章）。它在 clip 之前乘。
- clip_DC 是直流电机的"力矩—转速"限幅：转得越快可用力矩越小（Isaac Lab `DCMotor`，形式 τ_max = τ_sat(1 − q̇/q̇_max)，再与 ±effort_limit 取交集；形式【已核实】：我们的 `ScaledDCMotor._clip_effort`，`$G/source/envs/envs_utils.py:404-412`：先乘强度 k，再夹到 [τ_min, τ_max]，τ_max = τ_sat(1 − q̇/q̇_max) 下限 0、上限 effort_limit，τ_min = τ_sat(−1 − q̇/q̇_max) 上限 0、下限 −effort_limit；τ_sat 与 effort_limit 均为 23.5 N·m，q̇_max = 30 rad/s，`envs/go2w_assets.py:104-132`）。

### 5.2 数值例子

| 情形 | 计算 | 力矩 |
|---|---|---|
| 腿，q = 0.80, q* = 0.90, q̇ = 2.0，k = 1 | 25×0.1 − 0.5×2 | 1.5 N·m |
| 同上，k = 0.8 | 0.8 × 1.5 | 1.2 N·m |
| 同上，故障 k = 0 | 0 | 0（关节完全无力） |
| 轮，a = 1，静止 | v* = 5，0.5 × (5 − 0) | 2.5 N·m |
| 轮，a = 1，已转到 4 rad/s | 0.5 × (5 − 4) | 0.5 N·m（越接近目标力矩越小） |
| 腿，目标差 1 rad | 25 | 超过 23.5，被限幅 |

两个值得记住的量级：
- 腿的刚度很低（Kp = 25），1 个单位动作 = 0.25 rad 目标差 = 约 6 N·m 的力矩。**腿很"软"**，位置跟踪靠策略每 20 ms 修正，而不是靠高增益。
- 轮的最大力矩只有 2.5 N·m/单位动作；wheel_leg_redundancy 里测到的轮力矩 2.3–3.4 N·m（[§2.2](../../05_experiments/wheel_leg_redundancy.CN.md)）与这个量级吻合。

### 5.3 为什么 PD 在 200 Hz 而策略在 50 Hz

- 底层伺服需要快：关节动力学很快，20 ms 才更新一次目标会导致振荡。
- 策略网络计算和训练数据都昂贵：50 Hz 够做步态决策，同时让采样量不过大（真机上也跑得动）。
- 这是一种**分层控制**：上层（学习）给设定值，下层（PD）做伺服。上层的目标在 4 个物理子步里保持不变（零阶保持）。

### 5.4 执行器是 sim-to-real 的关键差异点

仿真里的 PD + DC 电机模型是对真机电机、减速器、延迟的**近似**。GRAM 把"电机强度倍数 k、关节零偏 b"当作可变上下文，就是承认这个近似不准，需要策略学会适应。这是 06、07 章的出发点。

---

## 6. 控制频率小结

| 量 | 值 | 来源 |
|---|---|---|
| 物理步长 | 0.005 s = 200 Hz | `sim.dt`，Isaac Lab 配置；论文 PD 频率 |
| decimation | 4 | 同上 |
| 策略频率 | 50 Hz（20 ms） | 同上；论文 |
| 回合长度 | 20 s = 1000 个策略步 | 论文；评估归一化用 1000 步（[gram_reproduction §9.1](../../05_experiments/gram_reproduction.CN.md)） |
| 观测历史 | 最近 16 个策略步 = 0.32 s | 论文 Table I；训练时历史里存的是**归一化后的观测**，回合开头不足部分补 0 |
| 动作延迟 | 观测在 t，动作在 t 到 t+20 ms 生效 | 一个周期的固有延迟，仿真与实机都有 |

---

## 7. 怎么做：自己核对一遍（不连服务器，纯读文档）

1. 在 [`go2w_assets.py` 补丁](../../03_code/gram_innov/patches/go2w/0001-go2w-Go2-W-articulation-and-override-helper-new-file.patch)里找到 `cfg.actions.joint_vel`，确认 scale 是 5.0。
2. 在同一文件找 `cfg.observations.policy.joint_pos.params`，确认只取腿。
3. 用 2.1 的表自己加一遍得 53；再算 16 步历史的展平维数 16 × 53 = 848，这个数会在 07 章的 epinet 输入（848 + 128 + 8 = 984）里出现。

---

## 和前后章节的关系

- **前**：02 环境章讲了观测项、动作项、执行器怎么在配置里搭出来，本章是"从策略视角把它们串成一次计算"。
- **后**：05 讲 actor 的参数怎么从"随机初始化"训练到会走；06、07 讲 z 是什么、为什么需要它。本章把 z 当成 61 维输入中的最后 8 维。

## 自测题

1. Go2-W 策略的观测是多少维？分别是哪几项？为什么 `joint_pos` 是 12 维而 `joint_vel` 是 16 维？
2. actor 输出的 16 维动作，哪 12 维是位置目标、哪 4 维是速度目标？一个 a = 1 的轮动作对应多少 rad/s？
3. 小腿默认角 −1.5 rad，零偏 −0.05 rad，网络输出 a = −0.4，目标角是多少？同样输出用在髋关节（默认 0）上，偏移是多少？
4. 训练和评估时动作取法有何不同？为什么训练需要随机性？
5. 轮子实际速度 3 rad/s，目标 5 rad/s，轮电机强度倍数 k = 0.8，求力矩。
6. 为什么说本任务是部分可观测的？哪些影响动力学的量策略看不到？

<details><summary>答案</summary>

1. 53 维：角速度 3 + 投影重力 3 + 指令 3 + 腿关节角 12 + 全部关节速度 16 + 上一步动作 16。轮的转角无限增大、无意义所以不给；轮速有用所以给。
2. 前 12 维腿位置目标，后 4 维轮速度目标（顺序已核实：先腿后轮）。a = 1 对应 5 rad/s。
3. −0.4×0.25 = −0.10，−1.5 − 0.10 − 0.05 = −1.65 rad。髋：−0.4×0.125 = −0.05 rad。
4. 训练：a = μ + σε 采样，用于探索并给出 PPO 所需的概率；评估：a = μ。
5. 0.8 × 0.5 × (5 − 3) = 0.8 N·m。
6. 策略没有机身线速度、环境摩擦、附加质量、电机强度、零偏、故障信息；同样观测在不同环境下应对应不同动作。

</details>
