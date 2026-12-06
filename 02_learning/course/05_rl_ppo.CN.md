# 05 强化学习与 PPO：策略是怎么训练出来的

> 只讲看懂本项目训练所需的最小强化学习，不多不少。读完后你应当能：说出 MDP 各要素在 Go2-W 任务里对应什么；解释 PPO 的裁剪目标为什么能稳住训练；对照代码说出一次训练迭代的每一步；列出所有奖励项及其作用；看训练曲线判断训练是否健康。

约定同 04：本章已对照服务器上的实际代码核实（`$G` = `/data3/robotic_dog/lyy_ws/gram_innov/code/gram_go2w`，`$IL` = `/data3/robotic_dog/lyy_ws/gram_compatibility/work/IsaacLab/source`，`$RL` = `/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/rsl_rl/rsl_rl`）；超参数以训练保存的 `$G/logs/unitree_go2w_custom/2026-11-30_21-45-47_go2w_gram_fault_s1/params/agent.yaml` 为准；不能核实的标【未核实】。

通用 RL 参考（建议配合阅读，按需要查）：
- OpenAI Spinning Up：[RL 简介](https://spinningup.openai.com/en/latest/spinningup/rl_intro.html)、[策略优化简介](https://spinningup.openai.com/en/latest/spinningup/rl_intro3.html)、[PPO](https://spinningup.openai.com/en/latest/algorithms/ppo.html)
- PPO 论文：Schulman 等，[arXiv 1707.06347](https://arxiv.org/abs/1707.06347)；GAE 论文：Schulman 等，[arXiv 1506.02438](https://arxiv.org/abs/1506.02438)
- 大规模并行训练：Rudin 等，*Learning to Walk in Minutes*，[arXiv 2109.11978](https://arxiv.org/abs/2109.11978)
- rsl_rl 实现：[github.com/leggedrobotics/rsl_rl](https://github.com/leggedrobotics/rsl_rl)（GRAM 复现用 2.0.0 版）
- 教材：Sutton 和 Barto，*Reinforcement Learning: An Introduction*，[在线版](http://incompleteideas.net/book/the-book-2nd.html)

---

## 本章在总图里的位置

```mermaid
flowchart LR
  C04["04 策略输入输出"] --> C05["05 RL与PPO 本章"]
  C05 --> C06["06 适应与鲁棒"]
  C06 --> C07["07 GRAM"]
  C05 -. 奖励 终止 并行环境 .-> C02["02 环境"]
  C05 -. 评估只留跟踪项 .-> C03["03 评估"]
  style C05 fill:#ffe9a8,stroke:#b8860b
```

---

## 1. 是什么：最小 RL 概念

### 1.1 MDP：把"机器人控制"写成数学问题

```mermaid
flowchart LR
  S["状态 s 机器人与世界的真实状态"] -->|"部分可见 加噪声"| O["观测 o 53维"]
  O --> PI["策略 pi 给出动作的概率分布"]
  PI --> A["动作 a 16维"]
  A --> ENV["环境 物理仿真 转移 s' ~ p"]
  S --> ENV
  ENV --> S2["下一状态 s'"]
  ENV --> R["奖励 r 一个数"]
  S2 --> S
```

| MDP 要素 | 数学符号 | 本项目里对应 |
|---|---|---|
| 状态 | s | 仿真里机器人和世界的完整状态；策略只看到其中的一部分（观测，见 04） |
| 动作 | a | 16 维：12 腿目标角 + 4 轮目标速度 |
| 转移 | p(s'\|s, a) | PhysX 物理仿真一步（20 ms）。**黑箱，不可微** |
| 奖励 | r(s, a) | 速度跟踪好坏加若干惩罚，本章第 5 节 |
| 折扣 | γ | 0.99 |
| 回合 | — | 最长 1000 步 = 20 s；摔倒或超时结束 |
| 策略 | π(a\|o) | 04 讲的 actor 加上高斯噪声：均值由网络给出，标准差是可学习参数 |

严格说，观测不等于状态（部分可观测），这类问题叫 POMDP。工程上的做法是把"最近若干步观测"拼起来当作状态的替代，这就是 07 章的历史编码器。

**GRAM 论文用的是"上下文 MDP（CMDP）"**：同一个任务，转移函数 p_c 随环境参数 c（摩擦、负载、电机强度……）变化。06、07 章展开。

### 1.2 回报、价值、优势

- **回报**：从 t 时刻起的折扣奖励总和
  $G_t = r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + \cdots$
  γ = 0.99 意味着约 100 步（2 s）以外的奖励权重已经不到 0.37；它决定策略"看多远"。
- **目标**：找参数 θ 使期望回报 $J(\theta) = \mathbb{E}_{\tau\sim\pi_\theta}[G_0]$ 最大（GRAM 论文式 (1)）。
- **价值函数** $V^\pi(s) = \mathbb{E}[G_t \mid s_t = s]$：从状态 s 出发，按当前策略，平均能拿多少回报。由第二个网络（critic）估计。
- **优势函数** $A^\pi(s,a) = Q^\pi(s,a) - V^\pi(s)$：在 s 下做动作 a，比"平均水平"好多少。正则加强，负则削弱。

### 1.3 为什么用策略梯度

奖励来自物理引擎，**无法对动作求导**，所以不能像监督学习那样直接梯度下降。策略梯度定理给出一个只需要"采样 + 对策略求导"的估计：

$$\nabla_\theta J = \mathbb{E}\Big[\sum_t \nabla_\theta \log \pi_\theta(a_t\mid o_t)\; A_t\Big]$$

直观：**让好动作（A > 0）的概率变大，坏动作（A < 0）的概率变小**。用优势 A 而不是原始回报 G，是因为减去 V(s) 这个"基线"后方差小得多，估计更稳。

### 1.4 演员—评论家

```mermaid
flowchart LR
  ACTOR["actor 策略网络 pi 输出动作分布"] -->|"采样动作"| ENV["并行环境"]
  ENV -->|"观测 奖励 结束标志"| BUF["经验缓冲 24步 x 4096环境"]
  CRITIC["critic 价值网络 V 估计回报"] --> ADV["GAE 计算优势与回报目标"]
  BUF --> ADV
  ADV --> UPD["PPO 更新"]
  BUF --> UPD
  UPD -->|"更新"| ACTOR
  UPD -->|"回归回报目标"| CRITIC
```

- actor 决定怎么做，critic 评价做得好不好并提供基线。两个网络结构相同（输入 53+8，隐藏层 512-256-128，输出 16 和 1），**不共享参数**。
- GRAM 里 critic 的输入也包含 8 维 z（教师 z），所以 critic 在训练时间接看到了环境参数。这叫**非对称 actor–critic**，06 章展开。

### 1.5 GAE：怎样估计优势

一步 TD 误差：$\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$。GAE 把多步的 δ 加权累加：

$$A_t = \delta_t + \gamma\lambda\,\delta_{t+1} + (\gamma\lambda)^2\delta_{t+2} + \cdots,\qquad A_t = \delta_t + \gamma\lambda(1-\mathrm{done}_t)A_{t+1}$$

| λ | 效果 |
|---|---|
| 0 | 只看一步：方差小，但偏差大（依赖 critic 的准确度） |
| 1 | 看到回合结束：几乎无偏，方差大 |
| 0.95（本项目） | 折中 |

手算（γ = 0.99，λ = 0.95，γλ = 0.9405，连续 3 步 r = 1，V 恒为 10，末状态 V = 10，无结束）：
δ 每步 = 1 + 0.99×10 − 10 = 0.9；A₂ = 0.9；A₁ = 0.9 + 0.9405×0.9 = 1.7465；A₀ = 0.9 + 0.9405×1.7465 ≈ 2.5425。回报目标 $\text{Return}_t = A_t + V(s_t)$ 用来训练 critic。

代码 `compute_returns`（`gram_rollout_storage.py:88-98`）从后往前递推，完全对应这个公式，所有环境一次张量计算。之后优势被**标准化**（减均值除标准差），且 **GRAM 对"鲁棒环境"和"自适应环境"分开标准化**，原因见原版精读 [05 §2.5](../gram/code/05_ppo_and_storage.CN.md)。回合超时**做了 bootstrap**【已核实】：GRAMPPO 没有重写 `process_env_step`，沿用 rsl_rl 2.0.0 的版本，`infos["time_outs"]` 存在时把 γ·V(s_t) 加进该步奖励（`$RL/algorithms/ppo.py:83-90`）；环境包装器在 `is_finite_horizon=False` 时填 `extras["time_outs"]`（`$G/source/compat/rsl_rl_vecenv_v1.py:185-186`），`env.yaml:749` 前一行 `is_finite_horizon: false`。GAE 里 done（含超时）仍切断递推（`gram_rollout_storage.py:95-97`），所以超时步的价值补偿只靠这个 γV 项；注意加的是**该步动作前**的价值 V(s_t) 而非 V(s_{t+1})，是 rsl_rl 的近似。另：小批量的排列 `randperm` 每次更新只生成一次，5 个 epoch 重复使用同一种划分（`gram_rollout_storage.py:117-120, 149-153`）；优势标准化在整批上按鲁棒/自适应分组做，不是按小批量（`:100-115`）。

### 1.6 PPO：为什么要"裁剪"

普通策略梯度的问题：用一批旧数据做一大步更新，策略可能变得和采样时差很多，之前估计的优势就失效了，训练可能突然崩溃。PPO 的做法：同一批数据多次更新，但**限制新策略相对旧策略的变化**。

比值 $\rho_t = \dfrac{\pi_{new}(a_t\mid o_t)}{\pi_{old}(a_t\mid o_t)}$，目标（要最大化）：

$$L^{CLIP} = \mathbb{E}\Big[\min\big(\rho_t A_t,\ \mathrm{clip}(\rho_t,\,1-\epsilon,\,1+\epsilon)\,A_t\big)\Big],\quad \epsilon = 0.2$$

| 情形 | min 起什么作用 |
|---|---|
| A > 0（好动作） | 鼓励 ρ 增大，但 ρ 超过 1.2 后梯度为 0：不再继续加大这个动作的概率 |
| A < 0（坏动作） | 鼓励 ρ 减小，但 ρ 低于 0.8 后梯度为 0：不再继续压低 |
| 其余（"走错方向"的一侧） | 不裁剪，照常纠正 |

代码里取负号当损失最小化（`gram_ppo.py:193-199`）：`surrogate_loss = max(-A·ρ, -A·clip(ρ)).mean()`。

**为什么足式机器人训练偏爱 PPO**：
1. **稳定**：裁剪给出近似的信赖域，不需要二阶优化；超参数少且在各机器人间通用。
2. **适合大规模并行**：GPU 仿真一次给出 4096 环境 × 24 步 = 98,304 条数据，新鲜、同策略；PPO 是 on-policy，正好"用一批、更新几轮、丢弃"。离线方法（如 SAC）样本效率高，但要维护经验回放、对并行吞吐利用不充分，且在大规模并行下训练更敏感，所以主流足式工作（Rudin 2022，RMA，GRAM）都用 PPO。
3. **实现简单**，rsl_rl 提供了成熟版本。

代价：on-policy 样本只用几轮就丢掉，**样本效率低**——靠仿真速度补偿，这也是为什么训练需要 GPU 服务器（Go2 完整训练约 10 小时）。

### 1.7 总损失与自适应学习率

$$L = L^{surr} + c_1\, L^{V} - c_2\, \mathcal{H}[\pi]$$

- $L^{V}$：价值损失，critic 对回报目标的平方误差（带裁剪，`use_clipped_value_loss=true`，裁剪幅度同 ε = 0.2，`gram_ppo.py:201-210`）；$c_1 = 1.0$【已核实】（`agent.yaml` 的 `value_loss_coef: 1.0`；损失 `loss = surrogate + c1·value − c2·entropy` 在 `gram_ppo.py:212`）。
- $\mathcal{H}$：策略熵，$c_2 = 0.01$ 鼓励保持探索，防止策略过早变成确定性。
- **按 KL 自适应学习率**：每个 mini-batch 计算新旧策略的 KL 散度；KL > 2×desired_kl（0.01）则学习率 ÷ 1.5（下限 1e-5）；KL < desired_kl/2 则 × 1.5（上限 1e-2）。这样策略每次迭代的变化量大致恒定。冒烟日志里 `Loss/learning_rate` 从 0.00225 变为 0.003375，正是 ×1.5。

---

## 2. 怎么做：rsl_rl 里的一次训练迭代（对应我们的代码）

### 2.1 流程图

```mermaid
flowchart TB
  START["开始第 k 次迭代"] --> FLIP["翻转鲁棒掩码 一半环境自适应 一半鲁棒 见07"]
  FLIP --> ROLL["采样 24 个控制步 4096 个环境并行"]
  subgraph ROLL_IN["每个控制步"]
    OBSN["归一化观测 与 历史"] --> ACT["actor 采样动作 critic 估值"]
    ACT --> STEP["env.step 仿真 4 个物理子步"]
    STEP --> STORE["存 观测 动作 对数概率 奖励 done 价值"]
  end
  ROLL --> ROLL_IN
  ROLL_IN --> LASTV["用 critic 估计最后状态价值"]
  LASTV --> GAE["GAE 反向递推 得优势与回报目标 再按组标准化"]
  GAE --> EP{"5 个 epoch"}
  EP --> MB["打乱 切 4 个 mini-batch 每个 24576 条"]
  MB --> LOSS["算 ratio 裁剪损失 价值损失 熵"]
  LOSS --> KL["按 KL 调学习率"]
  KL --> STEPOPT["反向传播 梯度裁剪 Adam 更新"]
  STEPOPT --> EP
  EP -->|"20 次更新完成"| ADV["每 10 次迭代更新对抗者 见07"]
  ADV --> LOG["写日志 存 checkpoint"]
  LOG --> END["下一次迭代"]
```

### 2.2 一次迭代的数字

| 量 | 值 | 说明 |
|---|---|---|
| 并行环境数 | 4096 | 训练时 |
| 每次采样步数 | 24 | `num_steps_per_env` |
| 一次迭代样本数 | 4096 × 24 = **98,304** | 对应机器人时间 98,304 × 0.02 s ≈ 33 min |
| epoch × mini-batch | 5 × 4 = 20 次梯度更新 | 每个 mini-batch 24,576 条 |
| 迭代次数 | 10,000（RL 阶段）+ 5,000（适应阶段，见 07） | 论文 Sec. VI；代码 `cli_utils.py:28, 66-67`（`--max_iterations 10000`、`--finetune_iterations 5000`），`gram_on_policy_runner.py:276-277`；训练目录里有 `model_10000.pt`（适应阶段开始前存）与 `model_14999.pt`（最终） |
| 单次迭代耗时 | 约 2.3 s（Go2，4096 环境，共享 GPU） | [gram_reproduction §4](../../05_experiments/gram_reproduction.CN.md) |
| 全程 | 15,000 次，约 9–12 小时 | 同上 |

仅 RL 阶段的总经验量约 9.8 亿个控制步，约合机器人 227 天的运动时间（10,000 × 33 min）。这就是"大规模并行仿真"的意义。

### 2.3 超参数及作用

下表所有数值已逐项对照服务器上 Go2-W 训练保存的 `agent.yaml`（`algorithm:` 段，行 98-110 附近；与 Isaac Lab `go2/agents/rsl_rl_ppo_cfg.py:11-38` 的默认值一致）：`num_learning_epochs 5`、`num_mini_batches 4`、`learning_rate 0.001`、`schedule adaptive`、`gamma 0.99`、`lam 0.95`、`entropy_coef 0.01`、`desired_kl 0.01`、`max_grad_norm 1.0`、`value_loss_coef 1.0`、`use_clipped_value_loss true`、`clip_param 0.2`、`num_steps_per_env 24`、`init_noise_std 1.0`、`empirical_normalization true`。

| 超参数 | 值 | 作用 | 调大 / 调小的效果 |
|---|---|---|---|
| γ 折扣 | 0.99 | 看多远 | 大：长期；小：短视，步态不稳 |
| λ GAE | 0.95 | 偏差—方差折中 | 见 1.5 |
| 裁剪 ε | 0.2 | 单次更新允许的策略变化 | 大：学得快但易不稳；小：保守 |
| 熵系数 | 0.01 | 探索 | 大：策略噪声难收敛；小：过早确定 |
| 初始学习率 | 1e-3，按 KL 自适应 | 步长 | 由 KL 调节，一般不手调 |
| desired_kl | 0.01 | 每次迭代允许的策略变化目标 | 同上 |
| epoch / mini-batch | 5 / 4 | 每批数据重复利用几次 | 多：利用充分但更易过拟合到旧数据 |
| 每次采样步数 | 24 | 每次迭代每个环境走几步 | 短：更新频繁但优势估计依赖 critic |
| 初始动作噪声 σ | 1.0 | 初期探索强度，随训练下降 | |
| 价值损失系数 | 1.0 【已核实】 | critic 与 actor 的相对权重 | |
| 梯度裁剪范数 | 1.0 【已核实】 | 防止单步过大 | **已知代码问题**【已核实】：`ac_adapt_params`、`context_params`、`history_params` 是一次性迭代器（`itertools.chain` / `.parameters()` 生成器，`gram_actor_critic.py:369-414`）；`history_params` 在建优化器时就被 Adam 耗尽（`gram_ppo.py:61`），之后 `clip_grad_norm_` 拿到空迭代器，历史编码器**从未被裁剪**（`:333, :593`）；`ac_adapt_params`（actor、log_std、critic）和 `context_params` 只在第一次小批量被裁剪（`:217-220`），之后都是空操作。即实际上梯度裁剪几乎不起作用，复现时保持原样 |
| 观测归一化 | 开启 | 见 04 | |

---

## 3. 任务设置：奖励、终止与课程

### 3.1 奖励设计的原则

奖励 = **任务项**（想要什么）+ **正则项**（不想要什么：抖、倾斜、费力、碰撞）。任务项让策略学会"走"，正则项让它走得像样、可部署。权重靠经验调：太大的惩罚会让策略宁可不动。

Go2-W 任务继承 Isaac Lab 的速度跟踪任务，GRAM 覆盖权重（"按 Margolis 2024 的系数"，`$G/source/envs/unitree_go2_custom_env.py:259-285`），再由我们的移植改了几项（`envs/go2w_assets.py:162-170`）。训练时实际启用 11 项，权重与下表一致，日志 `Active Reward Terms`（`/data3/robotic_dog/lyy_ws/gram_innov/logs_console/go2w_smoke_train.log:672-687`）与 `env.yaml` 均已核对；`feet_air_time` 在 `env.yaml` 中为 `null`。跟踪项 `std = 0.5`（即分母 0.25）。

### 3.2 奖励项总表

每个奖励项 = 权重 × 函数值，再乘控制步长 dt = 0.02 s（Isaac Lab 奖励管理器；[gram_reproduction §9.1](../../05_experiments/gram_reproduction.CN.md) 已确认）。函数名与默认参数核对自 Isaac Lab v2.3.2；"评估保留"一列见 3.4。

| 奖励项 | 权重 | 公式（单环境，单步） | 目的 | 评估保留 |
|---|---|---|---|---|
| `track_lin_vel_xy_exp` | **+1.0** | exp(−‖v_cmd,xy − v_xy‖² / 0.25)，速度在偏航对齐的机身系 | 水平速度跟上指令；误差 0 得 1，误差 0.5 m/s 得 e⁻¹≈0.37 | 是 |
| `track_ang_vel_z_exp` | **+0.5** | exp(−(ω_cmd − ω_z)² / 0.25) | 偏航角速度跟上指令 | 是 |
| `lin_vel_z_l2` | −2.0 | v_z² | 惩罚机身上下颠簸 | 否 |
| `ang_vel_xy_l2` | −0.05 | ω_x² + ω_y² | 惩罚机身横滚俯仰晃动 | 否 |
| `flat_orientation_l2` | −0.1 | g_x² + g_y²（投影重力水平分量） | 惩罚机身倾斜 | 否 |
| `dof_torques_l2` | −1e-5 | Σ τ²，**含 4 个轮**（我们没有改） | 省力、不过载 | 否 |
| `dof_acc_l2` | −2.5e-7 | Σ q̈²，**只算 12 个腿关节**（移植时改） | 动作平滑 | 否 |
| `action_rate_l2` | −0.01 | Σ (a_t − a_{t−1})²，16 维 | 惩罚动作突变，避免抖动 | 否 |
| `dof_pos_limits` | −10.0 | 腿关节超出软限位的量，**只算腿**（移植时改，轮子连续关节无限位） | 避免撞限位 | 否 |
| `base_height_l2` | −30.0 | (h_base − 0.40)²，**目标 0.40 m**（Go2 为 0.34，移植时改） | 机身保持名义高度 | 否 |
| `undesired_contacts` | −1.0 | 计数：thigh、calf、hip 刚体接触力 > 1 N 的个数 | 惩罚除轮子外的部位着地 | 否 |
| `feet_air_time` | 原版 +1.0 | **Go2-W 里已删除** | 原版鼓励抬脚迈步，与轮式滚动矛盾 | — |

> 对照 Isaac Lab 默认：`flat_orientation_l2`、`dof_pos_limits` 默认权重为 0，GRAM 打开；`undesired_contacts` 在 Go2 配置里默认为空，GRAM 自己加；`dof_torques_l2` 默认 −2e-4，GRAM 改为 −1e-5；跟踪权重默认 1.5 / 0.75，GRAM 改为 1.0 / 0.5。出处：Isaac Lab v2.3.2 `go2/rough_env_cfg.py` 与 GRAM 精读 [02 §3.11](../gram/code/02_environment.CN.md)。
> `dof_torques_l2` 在 Go2-W 上包含轮子【已核实】：Go2-W 的覆盖只改了 `dof_acc_l2`、`dof_pos_limits`（只算腿）和 `base_height_l2`（`$G/source/envs/go2w_assets.py:162-170`），`dof_torques_l2` 的 `params` 为 `{}`（`env.yaml` rewards 段），对全部 16 个关节求和。这是否合适没有单独做过实验【未核实：没有消融记录，仅此无法判断】。

### 3.3 一个奖励表怎么读、怎么预测

- **最大每步任务奖励** = (1.0 + 0.5) × 0.02 = 0.03，一个回合 1000 步 ≤ 30，所以评估把总回报除以 30 得"归一化回报"（[gram_reproduction §9.1](../../05_experiments/gram_reproduction.CN.md)）。
- 惩罚项量级：比如摔倒前机身倾斜 g_xy² ≈ 0.25，乘 0.1 再乘 0.02 约 5e-4，远小于跟踪奖励，但它每步都在；`undesired_contacts` 和 `dof_pos_limits` 权重大，一旦发生惩罚明显。
- 增大某个惩罚权重，策略会更倾向减少这个量，**代价是别的量**。例子：把 `action_rate_l2` 从 −0.01 调到 −0.1，动作更平滑，但换向反应变慢，跟踪误差上升；把 `track_ang_vel_z_exp` 权重调大，转向跟得更准，可能牺牲线速度跟踪。11 章有习题。
- 种子 3 退化时（[wheel_leg_redundancy §8.5](../../05_experiments/wheel_leg_redundancy.CN.md)），掉得最多的奖励项是 `action_rate_l2`（−0.225 → −0.496），跟踪项掉得少：说明读奖励分项能定位"是哪类行为变差"。

### 3.4 评估时保留哪些奖励

评估模式把所有名字不以 `track` 开头的奖励设为 None（`$G/source/envs/unitree_go2_custom_env.py:310-320`；评估日志 `Active Reward Terms` 只有 `track_lin_vel_xy_exp` 1.0 与 `track_ang_vel_z_exp` 0.5，如 `logs_console/w_wmain_wnofault_s1_lock_on300.log:8410-8416`），**只剩两项速度跟踪**；摔倒判定加严（机身、髋、大腿、头任一触地即终止）。因此论文 Table III 和我们的所有分数只衡量"速度跟踪得好不好 + 摔倒后不再得分"，**不衡量步态美观或能耗**。

### 3.5 终止与重置

| 项 | 内容 |
|---|---|
| 超时 | 20 s = 1000 步，不算失败 |
| 机身触地（训练） | 机身（`base`）接触力超阈值即终止（Isaac Lab 默认）。训练时的终止配置 GRAM 未改【已核实】：`env.yaml` 的 `terminations` 只有 `time_out` 与 `base_contact`（`body_names: base`，阈值 1.0 N），日志 `Active Termination Terms` 同（`go2w_smoke_train.log:661-668`）。评估时 `base_contact` 的刚体改为 `base|.*hip|.*thigh|Head_upper|Head_lower`（`unitree_go2_custom_env.py:317-320`，`terminate_contacts` 默认 True） |
| 评估摔倒 | `base`、髋、大腿、头任一接触即终止 |
| 重置 | 初始姿态在"趴下"和"站立"之间随机插值（腿关节用名称构造的版本，轮子保持默认），再加 ±0.1 rad 扰动；出生朝向随机（`reset_joints_train_by_name`，Go2-W 补丁） |

### 3.6 课程学习

- Isaac Lab 默认的**地形难度课程**在 GRAM 中被关闭，训练全程在平地（精读 [02 §3.4](../gram/code/02_environment.CN.md)）。
- GRAM 里有一个隐含的"课程"：**对抗推力的强度从 0 线性增加到 1 m/s**（`gram_adversary.py:151-154`，调用在 `gram_on_policy_runner.py:360`，进度 = 已完成迭代 / 10000），让鲁棒环境一开始容易、逐步变难（07 章）。
- 没有奖励权重课程或指令范围课程。

---

## 4. 训练日志与曲线怎么读

### 4.1 常见曲线

| 曲线（TensorBoard 标签） | 含义 | 健康时的样子 |
|---|---|---|
| `Train/mean_reward` | 最近 100 个结束回合的**训练奖励**总和（含全部惩罚与探索噪声） | 先快后慢上升，Go2-W 短训练约 −0.4 → 8.5（500 次）→ 15（1000 次）→ 约 17（[go2w_port](../../05_experiments/go2w_port.CN.md)） |
| `Train/mean_episode_length` | 回合长度，最大 1000 | 迅速上升到接近 1000（不摔倒）：13.6 → 961（500 次） |
| `Metrics/base_velocity/error_vel_xy` | 线速度跟踪误差 m/s | 下降：0.90 → 0.48 → 0.33–0.46 |
| `Loss/value_function` | critic 误差 | 稳定在较小值（种子 1、2 约 0.009–0.015）；突然升高到 10 倍说明回报分布变了 |
| `Loss/surrogate` | 裁剪策略损失 | 在 0 附近小幅波动（约 −0.01）；没有趋势是正常的 |
| `Loss/learning_rate` | 自适应学习率 | 在 1e-4 量级波动；**长期贴在下限 1e-5** 说明 KL 一直过大 |
| `Policy/mean_noise_std` | 动作噪声 σ 均值 | 从 1.0 缓慢降到约 0.75；**回升**是警告 |
| `Episode_Reward/<项>` | 各奖励项分项 | 跟踪项升，惩罚项绝对值降 |
| `Loss/history`、`Update/mean_latent_error_l2`、`Update/uncertainty_metric_ave` | 适应阶段（07 章） | 适应阶段才有，应下降 |

### 4.2 训练奖励 ≠ 评估分数

训练奖励包含惩罚项和探索噪声；评估只留跟踪项并用确定性动作。我们的一个例子：种子 3 的训练日志里平均奖励到最后只有 2.6–2.9（种子 2 为 13.5），但评估的"正常"分数是 0.828 对 0.894，没有那么悬殊（[wheel_leg_redundancy §8.5](../../05_experiments/wheel_leg_redundancy.CN.md)）。**不要只看训练奖励下结论**。

### 4.3 一个真实的"坏曲线"案例

同一配置的种子 3 在 6000–6500 次迭代之间奖励从 12.8 跌到 −0.8，同时：动作噪声 σ 0.75 → 1.21、价值损失约升 10 倍、学习率被压低、代理损失接近 0，下降主要来自平顺性惩罚（动作变化率）；摔倒比例没有升（数据见 [wheel_leg_redundancy §8.5](../../05_experiments/wheel_leg_redundancy.CN.md)）。**触发原因没有查明**，这里只用来说明"哪些曲线一起变化提示训练退化"。

### 4.4 读曲线检查清单

1. 回合长度是否上升到接近 1000？不上升 → 策略在摔，先查奖励与终止。
2. 跟踪误差是否下降？奖励升而误差不降 → 策略在刷惩罚项而不是做任务。
3. σ 是否缓慢下降？回升或居高不下 → 探索失控或训练退化。
4. 价值损失是否平稳？跳变 → 回报尺度变化（环境或奖励改变）。
5. 学习率是否贴下限？ → KL 过大，数据与策略不匹配。
6. 是否有 NaN？ → 立即停。

---

## 5. 和 GRAM 特有部分的衔接

本章讲的是通用 PPO。GRAM 在其上多了三件事，都在 07 章：
1. **两类环境**：每次迭代一半环境用真实 z（自适应），一半环境用 z = 0 并受推力对抗者干扰（鲁棒）；同一个 actor 网络同时训练（论文式 (10) = 两项相加）。
2. **优势按组标准化**（见 1.5）。
3. **适应阶段**：RL 之后 5000 次迭代，只训练历史编码器去拟合教师的 z，策略冻结。

---

## 和前后章节的关系

- **前**：04 给出策略的输入输出；本章解释怎样用奖励训练它；02 环境章讲奖励、终止、事件怎么在配置里设置。
- **后**：06 回答"训练环境和真实世界不同怎么办"；07 讲 GRAM 如何在 PPO 之上加上适应和鲁棒。

## 自测题

1. 为什么不能直接对奖励求导训练策略？策略梯度用什么代替？
2. 优势函数与回报有什么区别？用优势有什么好处？
3. 在 γ = 0.99、λ = 0.95、V 恒为 10、每步 r = 1 的 3 步轨迹里，算 A₀。
4. PPO 的 ratio 超出 [0.8, 1.2] 时，A > 0 的样本梯度会怎样？
5. 一次迭代用了多少条样本？做了多少次梯度更新？
6. 评估时只保留哪两个奖励项？为什么 Table III 的分数不能说明步态美观？
7. 看到训练曲线：奖励下降、σ 上升、价值损失跳高，最可能是什么？下一步看哪里？
8. 为什么 Go2-W 删除了 `feet_air_time`，并把 `base_height_l2` 的目标改成 0.40？

<details><summary>答案</summary>

1. 奖励来自不可微的物理仿真。用 ∇logπ × A 的采样估计：好动作概率上升，坏动作下降。
2. 优势 = 回报相对于状态平均水平的好坏；减去基线 V(s) 大幅降低方差，信号更稳。
3. A₀ ≈ 2.5425（δ = 0.9，A₂ = 0.9，A₁ = 1.7465）。
4. 梯度为 0：裁剪项不再增加这个动作的概率，防止一次更新过大。
5. 4096 × 24 = 98,304 条；5 epoch × 4 mini-batch = 20 次。
6. `track_lin_vel_xy_exp`（1.0）和 `track_ang_vel_z_exp`（0.5）；其余惩罚项都在评估时关闭，只衡量速度跟踪与是否摔倒。
7. 训练退化（种子 3 的模式）。下一步看奖励分项（动作变化率等），评估确定性动作看分数是否也掉，再看 σ 与学习率是否异常。
8. 轮子不该抬起；轮足站得更高，名义机身高度 0.40 m（Go2 为 0.34）。

</details>
