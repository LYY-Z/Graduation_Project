# 02 环境：Go2-W 的任务是怎么在 Isaac Lab 里配出来的

> 本章目标：读完能在配置里找到任何一个"旋钮"（质量、摩擦、电机强度、指令范围、奖励权重……），说出它在哪个文件哪几行、什么时候生效、改了会发生什么。
> 路径与行号取自服务器 `/data3/robotic_dog/lyy_ws/gram_innov/code/gram_w/source/`（下称 `S`）和 Isaac Lab 2.3.2（下称 `IL`，即 `/data3/robotic_dog/lyy_ws/gram_compatibility/work/IsaacLab/source/isaaclab_tasks/isaaclab_tasks/manager_based/locomotion/velocity/`）。行号核对日期：2026-12-06，服务器代码若被修改，行号会漂移，先用 `grep -n` 定位。
> 原版 Go2 的逐行精读已经写得很细：[`02_learning/gram/code/02_environment.CN.md`](../gram/code/02_environment.CN.md)。本章不重写它，只给出骨架、补上 Go2-W 的差异，并指出哪些旧说法已被我们核实或需要注意。

## 本章在总图里的位置

```mermaid
flowchart LR
  A[01 仿真器] --> B[02 环境 你在这里]
  B --> C[03 运行 评估 可视化]
  B --> D[04 策略输入输出]
  B --> F[08 我们的工作 故障注入]
  style B fill:#ffe9a8,stroke:#b58900
```

---

## 1 是什么

### 1.1 Isaac Lab 的 manager-based 环境

Isaac Lab 把一个强化学习环境拆成若干**管理器**，每个管理器读一份配置类里列出的"项（term）"。你写配置，框架在每一步自动调用。官方说明：[Task Design Workflows](https://isaac-sim.github.io/IsaacLab/v2.3.2/source/overview/core-concepts/task_workflows.html)、教程 [Creating a Manager-Based RL Environment](https://isaac-sim.github.io/IsaacLab/v2.3.2/source/tutorials/03_envs/create_manager_rl_env.html)（文档版本 v2.3.2，与我们一致）。

| 管理器 | 管什么 | Go2-W 里具体是什么（来自训练日志 `runs/_console/go2w_gram_fault_s1.log` 的启动打印） |
|---|---|---|
| Scene 场景 | 机器人、地面、传感器 | 16 执行器的 Go2-W、平地、接触传感器 |
| Command 指令 | 给机器人的目标 | `base_velocity`（`UniformVelocityCommand`，目标速度 vx vy 与朝向） |
| Action 动作 | 网络输出怎么变成关节目标 | `joint_pos` 12 维 + `joint_vel` 4 维，共 16 |
| Observation 观测 | 给策略看什么 | `policy` 组，53 维 |
| Reward 奖励 | 每步打分 | 训练 11 项；评估只保留 2 项跟踪奖励 |
| Termination 终止 | 何时结束回合 | `time_out`、`base_contact` |
| Event 事件 | 在特定时刻改环境（随机化） | startup：`physics_material`、`add_base_mass`；reset：`base_external_force_torque`、`reset_base`、`reset_robot_joints`；interval：`adversary_push` |
| Curriculum 课程 | 难度逐步提高 | 0 项（GRAM 关掉了地形课程，`unitree_go2_custom_env.py:103-105`） |

事件的三种模式：`startup` 在环境创建时执行一次；`reset` 每次某只狗重置时执行；`interval` 每隔一段时间执行。

### 1.2 配置怎么层层叠出来（继承链）

```mermaid
flowchart TB
  A[velocity_env_cfg.py 通用速度跟踪任务 IL] --> B[go2 rough_env_cfg.py Go2 的改动 IL]
  B --> C[unitree_go2_custom_env.py GRAM 的改动 S envs]
  C --> D[go2w_assets.py Go2-W 覆盖 S envs]
  E[unitree_go2_cfg.py 旋钮默认值 S envs] --> C
  F[命令行参数 cli_utils.py] --> E
  D --> G[最终环境配置 保存在 params env.yaml]
```

- 最底层 `IL/velocity_env_cfg.py`：场景 `:40-82`、指令 `:90-105`、动作 `:108-112`、观测 `:115-146`、事件 `:150-227`、奖励 `:230-263`、终止 `:266-274`、环境参数（`decimation=4`、`episode_length_s=20`、`sim.dt=0.005`）`:289-329`。
- `IL/config/go2/rough_env_cfg.py:17-61`：Go2 的改动（关掉随机推、质量范围、`reset_robot_joints.position_range=(1.0,1.0)` 等）。
- `S/envs/unitree_go2_custom_env.py:93-320`：GRAM 在 `__post_init__` 里覆盖上面的值；末尾 `:287-308` 若 `robot_variant == "go2w"` 调用 `apply_go2w_overrides` 再覆盖一遍。**后写的覆盖先写的**，所以读配置要从下往上找"最后谁改了它"。
- `S/envs/unitree_go2_cfg.py`：所有"环境旋钮"的默认值，分 `default`（`:30-117`）和 `wide`（`:125-133`，只把质量上限放宽到 9 kg）。
- 命令行参数（`S/utils/cli_utils.py:248-331` 声明，`:355-` 的 `parse_custom_inputs_cfg` 写入配置）会覆盖上面的默认值。例如 `--base_mass_min 9 --base_mass_max 9` 把质量范围改成固定 9 kg。
- 最终实际生效的配置在每次训练的 `runs/.../params/env.yaml`、`params/agent.yaml` 里（自动保存，`train.py:105-106`）。**怀疑某个值时，直接看这个文件，不用猜继承链。**

---

## 2 为什么这么搭：每一类内容

### 2.1 场景 Scene

```mermaid
flowchart LR
  subgraph 每个环境 env_i
    R[Robot Go2-W 关节 16]
    CS[contact_forces 接触传感器 挂在所有刚体上]
  end
  G[World ground 平面或地形 全局共享]
  R --- G
```

- **机器人**：`go2w_assets.py:36-76`。用 URDF 转 USD（`:39-45`，`fix_base=False` 浮动机身），初始高度 0.45 m（`:63`），默认关节角：髋 0，大腿 0.8，小腿 -1.5，轮 0（`:64-71`）。`soft_joint_pos_limit_factor=0.9`（`:74`）。
- **16 个执行器的顺序**（评估工具打印 `[W] actuators:`）：0–3 髋 FL FR RL RR，4–7 大腿，8–11 小腿，12–15 轮 FL FR RL RR。这个编号就是故障注入里的 `W_SET`（03 章）。顺序和 SDK 电机编号不同，对照见 [go2w.CN.md](../platform/go2w.CN.md) §1.2。
- **地面**：训练和默认评估用平面（`unitree_go2_custom_env.py:153-155`，`terrain_type="plane"`）。给了 `--terrain_roughness_cm` 或 `--terrain_slope_degrees`（`:107-152`）才生成地形。地面材质静/动摩擦 1.0，`friction_combine_mode="multiply"`（`IL velocity_env_cfg.py:50-55`）：有效摩擦 = 脚摩擦 × 地面摩擦。
- **传感器**：`contact_forces` 接触传感器（`IL :74`），评估里用它判断摔倒和算脚受力；官方说明 [Contact Sensor](https://isaac-sim.github.io/IsaacLab/v2.3.2/source/overview/core-concepts/sensors/contact_sensor.html)。`height_scanner`（高度扫描）被 GRAM 关掉（`:172-174`）。**我们的 Go2-W 没有用相机或雷达。**
- **碰撞**：开启自碰撞（`unitree_go2_cfg.py:39`）。

### 2.2 执行器模型：动作如何变成电机力矩

这是理解"故障"的关键。分两步：动作管理器把网络输出变成**目标**，执行器把目标变成**力矩**。

```mermaid
flowchart LR
  A[网络输出 a 16 维] --> L[腿 12 维 位置目标]
  A --> W[轮 4 维 速度目标]
  L --> L1[q目标 = 默认角 + 0.25 x 髋0.5 x a + 零偏 再限幅]
  W --> W1[v目标 = 5 x a rad/s]
  L1 --> PD[执行器 PD 算力矩]
  W1 --> PD
  PD --> S[乘电机强度 effort_scale]
  S --> C[DC 电机包络限幅]
  C --> T[力矩 作用到 PhysX 关节]
```

**腿：位置目标**。`ShiftScaleClampJointPositionAction.process_actions`（`envs_utils.py:170-181`，公式在 `:174`）：

q* = a × action_scale × scale + default + bias，再按关节限位 clamp。`scale=0.25`（`unitree_go2_custom_env.py:180`；Go2-W 的重写在 `go2w_assets.py:139`），髋关节再乘 `hip_scale_mult=0.5`（`unitree_go2_cfg.py:70`，Go2-W 按名字找髋：`hip_by_name=True`，`:142`）。零偏 `bias` 是每只狗启动时从 U[-0.1, 0.1] rad 采样一次（`unitree_go2_cfg.py:81-82`）——模拟编码器零位误差，且**不告诉策略**。

**轮：速度目标**。Isaac Lab 自带 `JointVelocityActionCfg`，`scale=5.0`（`go2w_assets.py:151-153`）：v* = 5 × a rad/s。轮接触半径约 0.086 m（`w_eval.py` 默认 `W_WHEEL_R`，来自 URDF），所以 a=1 约对应 0.43 m/s，指令 1 m/s 需 a≈2.3。动作没有被限幅（`agent.yaml: clip_actions: null`）。

**执行器 PD**。Isaac Lab 显式执行器按 τ = Kp(q* − q) + Kd(v* − v) 计算（官方 [Actuators](https://isaac-sim.github.io/IsaacLab/v2.3.2/source/overview/core-concepts/actuators.html) 页给出 IdealPD 的这个式子；DC 电机这页没讲）：

| 执行器组 | 配置位置 | Kp | Kd | 目标 | 力矩上限 |
|---|---|---|---|---|---|
| `base_legs`（12 腿关节） | `go2w_assets.py:104-117` | 25（`motor_Kp`，`unitree_go2_cfg.py:66`） | 0.5 | 位置，速度目标 0 | effort 23.5，饱和 23.5，速度上限 30 |
| `wheels`（4 轮） | `go2w_assets.py:119-132` | **0** | 0.5 | 速度 | 同上 23.5 / 23.5 / 30 |

数值例子（轮）：Kp=0，所以 τ = 0.5 × (v* − v)。要产生 2 N·m 的驱动力矩，轮速误差要有 4 rad/s。轮子的"出力"直接取决于目标速度和实际速度之差，这是后面"轮子能顶替坏掉的腿电机"这类现象的力学基础之一（解释见 08）。

**电机强度与故障：`ScaledDCMotor`**（`envs_utils.py:360-413`）。我们的执行器在 Isaac Lab 的 `DCMotor` 上加了一个每只狗每个电机各自的标量 `_effort_scale`：

- 构造时采样：`_effort_scale.uniform_(min, max)`（`envs_utils.py:373`），范围来自 `motor_strength_mult_min/max`，默认 0.8–1.2（`unitree_go2_cfg.py:58-59`）。**只在环境创建时采样一次，之后整个训练/评估期间不变**；它不是事件管理器里的项，所以在启动日志的 Event Manager 表里看不到它。
- 故障：`motor_fault_indices`（`:375-` 起）。每只狗按给定选项随机抽一个"哪个电机被置零"的掩码，掩码乘到 `_effort_scale` 上，该电机力矩恒为 0。Go2-W 的 16 个执行器共用一次抽签（`_GLOBAL_FAULT_CHOICE` 与 `fault_global_dim=16`，在 `envs_utils.py` 的 `_set_effort_scale` 内；腿和轮两个执行器组各取自己那一段，`fault_index_offset` 为 0 与 12，见 `go2w_assets.py:115-116,130-131`）。训练时的故障配置例子见 `scripts/innov/chain_1204w.sh`：16 个 `-1`（健康）+ 16 个单电机选项，即约一半健康、一半单电机失效。
- 力矩限幅：`_clip_effort`（`:404-414`）先 `scaled = effort_scale × τ`，**再**按 DC 电机包络限幅：最大 = 23.5 × (1 − 关节速度/30)，夹在 [0, 23.5]，负向对称。注意：电机强度乘的是 PD 计算出的力矩，**不改变**限幅上限。所以强度 0.8 的电机在小误差时出力小 20%，但大误差时仍可打满 23.5。这里是两象限包络，对应论文使用的 Isaac Lab v1.0 行为（`:406-407` 注释；2.x 默认是四象限，二者在 |速度| ≤ 速度上限 时相同）。
- 评估工具的运行中故障（`w_eval.py:459-496`）直接改 `legs._effort_scale` / `wheels._effort_scale`，所以是在环境外部"拔电机"，不是环境配置的一部分（03 章）。
- 仿真里所有腿和轮的力矩上限都是 23.5 N·m，而 URDF 里小腿是 35.55、实机最大电机约 45 N·m。这是继承 Go2 配置的仿真假设，不是 Go2-W 实测；四套限制的区别见 [go2w.CN.md](../platform/go2w.CN.md) §4.2。

### 2.3 观测、指令

- **观测**（`policy` 组，53 维）：`base_ang_vel` 3 + `projected_gravity` 3 + `velocity_commands` 3 + `joint_pos` 12（仅腿，`go2w_assets.py:156`）+ `joint_vel` 16 + `actions` 16。`base_lin_vel` 被 GRAM 删掉（`unitree_go2_custom_env.py:254`）——策略**读不到机身线速度**，与实机没有可靠机身速度一致。噪声（均匀，每步独立）：角速度 ±0.2、重力 ±0.05、关节角 ±0.01、关节速度 ±1.5（`IL velocity_env_cfg.py:124-132`）。逐项讲解在 [04](04_policy_io.CN.md)。
- **指令**：`UniformVelocityCommand`。vx、vy ∈ [-1, 1] m/s（`unitree_go2_cfg.py:94-98`），朝向 ∈ [-π, π]，偏航角速度由"朝向误差 × 0.5"生成（`heading_command=True`，`IL :99-100`），每 10 s 重采样（`unitree_go2_cfg.py:103-104`），2% 的狗被要求站着不动（`rel_standing_envs`，`:102`）。

### 2.4 奖励（训练）与评估指标的区别

训练奖励 11 项（权重来自启动日志）：

| 项 | 权重 | 含义 |
|---|---|---|
| `track_lin_vel_xy_exp` | +1.0 | 线速度跟踪，exp(-误差²/0.25) |
| `track_ang_vel_z_exp` | +0.5 | 偏航角速度跟踪 |
| `lin_vel_z_l2` | -2.0 | 惩罚竖直方向速度 |
| `ang_vel_xy_l2` | -0.05 | 惩罚俯仰/横滚角速度 |
| `dof_torques_l2` | -1e-5 | 力矩惩罚 |
| `dof_acc_l2` | -2.5e-7 | 关节加速度（Go2-W 仅腿，`go2w_assets.py:165-166`） |
| `action_rate_l2` | -0.01 | 动作变化率 |
| `undesired_contacts` | -1.0 | 髋/大腿/小腿触地（`unitree_go2_custom_env.py:276-283`） |
| `flat_orientation_l2` | -0.1 | 机身倾斜 |
| `dof_pos_limits` | -10 | 逼近关节限位（仅腿） |
| `base_height_l2` | -30 | 偏离目标高度；Go2 为 0.34，**Go2-W 改为 0.40**（`go2w_assets.py:169-170`） |

设置位置：`unitree_go2_custom_env.py:259-285`。`feet_air_time` 在 Go2-W 上被去掉（`go2w_assets.py:163-164`），因为轮子没有腾空步态。

**评估时**只保留两项以 `track` 开头的奖励（`unitree_go2_custom_env.py:310-315`）。评估的"归一化回报"= 20 s 内这两项奖励之和 ÷ 30（理由见 03 章）。**训练日志里的 `Mean reward`（含所有惩罚）和评估的归一化回报不是同一个量，不能直接比。** 例如 `go2w_gram_fault_s2` 训练到 4000 次迭代时 `Mean reward: 10.33`，而评估的归一化分数是 0.8–0.9（对应原始回报 24–27）。

### 2.5 终止与重置

- 终止：`time_out`（20 s）；`base_contact`（机身接触地面超过 1 N，`IL :271-274`）。评估模式把触地检查的刚体扩大为 `base|.*hip|.*thigh|Head_upper|Head_lower`（`unitree_go2_custom_env.py:317-320`），即**髋或大腿着地也算摔倒**；小腿和轮着地不算。
- 重置事件：`reset_base`（位置 ±0.5 m，偏航 U[-π, π]，速度 0，`unitree_go2_custom_env.py:234` 与 `IL go2/rough_env_cfg.py:38-48`）；训练时 `reset_robot_joints` 换成 `reset_joints_train_by_name`（从"趴"到"站"的随机初始姿态，`unitree_go2_custom_env.py:236-244`，`stand_range=(0,1)`，关节扰动 ±0.1），评估时用 Isaac Lab 自带的 `reset_joints_by_scale`，范围 (1.0, 1.0)，即从标准站姿出发（`IL go2/rough_env_cfg.py:37`）。
- 狗摔倒后环境自动重置（新的一只"新狗"，随机化量不变，因为这些量在启动时就定下了）。评估工具用 `alive` 标志屏蔽摔倒之后的数据，见 03 章。

### 2.6 随机化（域随机化）在哪里指定

| 量 | 默认范围 | 配置位置 | 生效时刻 | 实现 |
|---|---|---|---|---|
| 机身附加质量 | U[-1, 3] kg，加到 `base` | `unitree_go2_cfg.py:42-43`；事件 `unitree_go2_custom_env.py:215-217` | startup（每只狗一次） | Isaac Lab `randomize_rigid_body_mass`，`operation="add"`，`recompute_inertia=False`（论文所用 v1.0 的行为） |
| 摩擦倍数 | U[0.05, 4.5]，64 档离散 | `unitree_go2_cfg.py:50-51`；事件 `unitree_go2_custom_env.py:221-232`；函数 `envs_utils.py:205-` | startup | 自定义 `randomize_friction`，脚（轮）静/动摩擦 0.8/0.6 乘倍数 |
| 电机强度倍数 | U[0.8, 1.2]，每电机各一个 | `unitree_go2_cfg.py:58-59` | 执行器构造（≈startup） | `ScaledDCMotor._set_effort_scale`（`envs_utils.py:373`） |
| 腿关节零偏 | U[-0.1, 0.1] rad | `unitree_go2_cfg.py:81-82` | 动作项构造 | `envs_utils.py:156-` 的 `_set_action_shift` |
| 电机故障 | 无（默认）；训练时用 `--motor_fault_indices` | `unitree_go2_cfg.py:64` | 执行器构造 | 掩码乘到 `_effort_scale` |
| 对抗推力 | 幅度 `adversary_magnitude`，由算法决定 | `unitree_go2_custom_env.py:206-212`；`envs_utils.py:282-` | interval，间隔 (0,0) 即每步 | 直接改机身速度，不是力 |
| 观测噪声 | 见 §2.3 | `IL velocity_env_cfg.py:124-132` | 每步 | `Unoise` |
| 关节初始姿态 | 站/趴随机 | `unitree_go2_custom_env.py:236-244` | reset（仅训练） | `reset_joints_train_by_name` |

**要点**：大部分随机量**每只狗只采样一次**（启动时），之后固定。这意味着"一只狗的整个回合里它的质量、摩擦、电机强度不变"，策略可以从历史里推断它们——这正是 GRAM 的上下文向量要编码的东西（[07](07_gram.CN.md)）。"运行中途改变"的情形（故障 onset、中途推）不在默认环境里，由评估工具外挂（03 章）。

### 2.7 怎么读、怎么改一个配置

1. 先找旋钮名。命令行参数的完整列表：`grep -n 'add_argument("--' S/utils/cli_utils.py`；或直接读 `unitree_go2_cfg.py`。
2. 沿着名字追到使用点：`grep -rn motor_strength_mult S/`。
3. 确认最终值：看某次训练的 `params/env.yaml`。
4. 改动的安全层级：**命令行参数**（最安全，不动文件）> 评估工具的环境变量（03 章）> 改 `unitree_go2_cfg.py`（影响之后所有运行，且与已有模型的训练设定不再一致，必须记录）> 改 `go2w_assets.py` / `envs_utils.py`（影响物理，要先请示）。工作树是 git 管理的，改之前确认自己在哪个分支。
5. 改了范围，还要改**上下文归一化范围**：`unitree_go2_cfg.py` 里每个量都有 `*_context_scale_min/max`（如 `:62-63`），默认写死 0.8/1.2。只放宽采样范围而不放宽归一化范围，真实上下文会超出 [-1, 1]（`context_env_wrapper.py` 的归一化公式，见 [07](07_gram.CN.md)）。`wide` 配置（`:129-133`）就是同时改了两处。

---

## 3 怎么做：把一次"创建环境"串起来

```mermaid
flowchart TB
  A[命令行参数] --> B[parse_custom_inputs_cfg 写入旋钮配置]
  B --> C[create_custom_env 生成并注册任务]
  C --> D[parse_env_cfg 得到环境配置]
  D --> E[gym.make 创建 ManagerBasedRLEnv]
  E --> F[场景 机器人 执行器 动作 观测 事件 初始化]
  F --> G[startup 事件 质量 摩擦 随机化]
  G --> H[ContextRslRlVecEnvWrapper 读出 30 维上下文]
```

- Go2-W 的 30 维上下文 = 质量 1 + 摩擦 1 + 腿关节零偏 12 + 电机强度 16（`go2w_assets.py:9`；`context_env_wrapper.py:109-199`）。读到之后**不再更新**，除非评估工具改了故障后调 `env._set_context()`（`w_eval.py:457,495`）。
- 一步 `env.step` 内的顺序（Isaac Lab 管理器式环境）：处理动作 → 重复 4 次 {写目标、执行器算力矩、PhysX 步进} → 更新传感器 → 算终止与奖励 → 对终止的狗做重置与 reset 事件 → 指令重采样 → interval 事件 → 算观测。具体顺序以 Isaac Lab 源码为准【未逐行核实】。

---

## 和前后章节的关系

- 前接 [01 仿真器](01_simulator.CN.md)：时间步长、并行环境。
- 后接 [03 运行评估可视化](03_run_eval_visualize.CN.md)：评估工具如何在这个环境外面再加故障、推力、负载偏移。
- [04 策略输入输出](04_policy_io.CN.md) 从策略的角度讲同一批量（观测 53 维、动作 16 维）；[06](06_robust_adaptive.CN.md) 讲为什么要做域随机化；[07](07_gram.CN.md) 讲 30 维上下文如何被使用。

## 自测题

1. 一个策略步里，PD 算了几次力矩？策略网络算了几次？
2. 电机强度倍数在什么时候被采样？一只狗回合中途它会变吗？
3. 把电机强度乘到力矩上而不是乘到力矩上限上，会造成什么差别？
4. 在配置里找出：Go2-W 的小腿关节 Kp、轮子 Kp，各在哪一行？
5. 评估时哪几个刚体着地算摔倒？这对"腿坏了但轮子着地"的情形有什么影响？
6. 训练日志的 `Mean reward` 能直接和评估的 0.89 比较吗？
7. 想把训练的摩擦范围改成 [0.1, 2.0]，需要改哪几处？

<details><summary>参考答案</summary>

1. PD 4 次（每个物理子步一次），策略 1 次。
2. 环境（执行器）创建时一次；回合中途不变，摔倒重置后也不变。
3. 乘力矩：小信号出力按比例变小，大信号仍可打满上限（上限 23.5 不变）；这更像"电机变弱但包络不变"。若乘上限，则最大力矩变小而小信号不受影响。
4. 腿 Kp 来自 `motor_Kp`（默认 25，`unitree_go2_cfg.py:66`），在 `go2w_assets.py:109` 传入；轮 Kp 在 `go2w_assets.py:124`，值 0。
5. 机身、髋、大腿、头部；小腿和轮不算。所以"小腿/轮着地"的姿态不会被判摔倒。
6. 不能：训练奖励含 9 项惩罚且不除 30，评估只含两项跟踪奖励再除以 30。
7. `friction_mult_min/max`（`unitree_go2_cfg.py:50-51`，或命令行 `--friction_mult_min/max`）；同时 `friction_mult_context_scale_min/max`（`:54-55`）。

</details>
