# 07 GRAM：稳健适应模块的完整拆解

> GRAM（Queeney、Ozcan、Benosman、How 等；IEEE RA-L 11(2): 2218–2225, 2026；MERL 与 MIT）。原文：[GRAM.pdf](../../01_papers/research/GRAM.pdf)。官方代码 merlresearch/gram（BSD-3-Clause），本仓库**没有源码副本**，只保存我们对它的补丁 [`03_code/gram_innov/patches/`](../../03_code/gram_innov/patches/)；我们工作基于官方 release 1.2.1（提交 `ea3f26c`）。
>
> 本章是算法半的核心。每个部件按"输入 / 输出 / 形状 / 损失 / 位置"讲清，并把论文式 (1)–(10) 对到代码位置。已有精读很细，本章**不重复推导**，在对应小节给出链接；本章的新增价值是：Go2-W 版本的具体维度、整体数据流、训练—部署模式的对照，以及论文公式到代码的映射表。

**代码位置说明**：下面的"文件:行号"已对照服务器核对。`$G` = `/data3/robotic_dog/lyy_ws/gram_innov/code/gram_go2w/source`（Go2-W 训练工作树）。【已核实】`algs/gram/` 下 5 个算法文件与上游副本 `/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/gram/source/algs/gram/` 逐行相同（行数 646/741/776/197/154），所以本章 `gram_ppo.py`、`gram_actor_critic.py`、`gram_on_policy_runner.py`、`gram_rollout_storage.py`、`gram_adversary.py` 的行号与官方版一致；环境文件（`context_env_wrapper.py`、`envs_utils.py`、`unitree_go2_custom_env.py`）含 Go2-W 改动，行号已按服务器现状更新。上游副本对应的提交为 `ea3f26ce898d7fdae4cc51497b22e8361a1c3f02`（`/data3/robotic_dog/lyy_ws/gram_compatibility/results/source_manifest.json`）；是否即"release 1.2.1"这一标签，服务器上没有记录【未核实：只有提交号，没有标签名】，不影响行号。Go2-W 的改动见 [go2w 补丁](../../03_code/gram_innov/patches/go2w/)。

---

## 本章在总图里的位置

```mermaid
flowchart LR
  C04["04 策略输入输出"] --> C07["07 GRAM 本章"]
  C05["05 RL与PPO"] --> C07
  C06["06 适应与鲁棒"] --> C07
  C07 --> C08["08 我们的工作"]
  style C07 fill:#ffe9a8,stroke:#b8860b
```

---

## 1. 是什么：一句话与一张总图

**一句话**：用教师—学生训练一个适应模块，从运动历史估计环境隐变量 z；用 epinet 估计这个估计的认知不确定性；不确定性越高，把 z 越往 0 拉；而策略在训练时就专门学过 z = 0 时（配合对抗推力）的鲁棒行为。

```mermaid
flowchart TB
  subgraph TRAIN["训练 仿真 特权信息可用"]
    CTX["上下文 c 30维 特权"] --> ENC["上下文编码器 f 30-64-64-8"]
    ENC -->|"自适应环境 z = f c"| POLI["策略 actor 和 critic"]
    ZERO["z = 0 鲁棒锚点"] -->|"鲁棒环境 配合对抗推力"| POLI
    POLI --> PPO["PPO 联合更新 式3 与 式10"]
  end
  subgraph ADAPT["适应阶段 监督学习"]
    HIST["历史 16步 x 53 = 848"] --> HENC["历史编码器 base 848-512-256-128-8"]
    HENC --> EPI["epinet 加 8 个随机样本"]
    EPI --> LOSS8["回归教师 z 并压低 epinet 项 式8"]
  end
  subgraph DEPLOY["部署 只有观测历史"]
    H2["历史"] --> H3["base 估计 z_hat 与 8个样本方差"]
    H3 --> ALPHA["alpha = exp 负 lambda 乘 方差和减beta 取正 式9"]
    ALPHA --> Z2["z_in = alpha 乘 z_hat"]
    Z2 --> ACT["同一个 actor 输出动作"]
  end
  TRAIN --> ADAPT --> DEPLOY
```

---

## 2. 零件一：特权上下文向量

### 2.1 是什么

**上下文（context）c**：仿真里设定、真机里不知道的环境参数，训练时作为**特权信息**交给教师。

Go2-W 的 30 维上下文（拼接顺序以代码为准；论文 Table II 的列表顺序不同，见 [02_environment §5.4](../gram/code/02_environment.CN.md)）：

| 位置 | 内容 | 维度 | 训练采样范围 | 归一化 |
|---|---|---|---|---|
| 0 | 机身附加质量 | 1 | [−1, 3] kg | −1 + 2(x − (−1))/4 |
| 1 | 摩擦倍数 | 1 | [0.05, 4.5]，64 档（`envs_utils.py:244-246`；基准静摩擦 0.8、动摩擦 0.6 乘该倍数，作用于 `.*foot` 刚体，`unitree_go2_custom_env.py:221-232`） | −1 + 2(x − 0.05)/4.45，线性映射到 [−1, 1]（`unitree_go2_cfg.py:54-55`） |
| 2–13 | 12 个腿关节零偏 | 12 | ±0.1 rad | −1 + 2(x + 0.1)/0.2 |
| 14–29 | **16 个电机强度**（腿 12 个 + 轮 4 个） | **16** | [0.8, 1.2] | −1 + 2(x − 0.8)/0.4 |
| | 合计 | **30**（Go2 为 26） | | 训练范围映射到 [−1, 1] |

- 出处【已核实】：`$G/envs/context_env_wrapper.py:109-210`（`_set_context`）：质量 `:114-131`，摩擦 `:134-159`（Go2-W 用记下的采样倍数 `_gram_friction_mult`，`:148-150`；该倍数由 `envs_utils.py:276` 写入），关节零偏 `:176-187`（取动作项 `action_shift`，Go2-W 只含 12 个腿关节），电机强度 `:190-208`（腿 12 维后接轮 4 维，`:192-195`）；动作倍数项 `:162-173` 默认不放入。归一化均为 −1 + 2(x − min)/(max − min)，范围取 `context_scale_min/max`（`unitree_go2_cfg.py:46-47, 54-55, 62-63, 85-86`，与采样范围相同）。顺序：质量、摩擦、零偏、电机强度。Go2-W 改动另见 [go2w 补丁 0002](../../03_code/gram_innov/patches/go2w/0002-go2w-register-Go2W-task-name-based-hips-subset-joint.patch)；扩展故障族补丁里读写的 `context[..., -16:]` 也印证电机强度在最后 16 维。
- 以训练范围作标尺：范围外的值会超出 [−1, 1]。例如 9 kg → (9+1)/4×2−1 = 4；**故障电机强度 0 → (0−0.8)/0.4×2−1 = −5**。这是"没见过"的强信号，**也是故障信息进入上下文的方式**（08 章）。
- 默认配置里"关节冻结倍数"**不在**上下文里（`action_mult_context_include=False`），所以冻结关节对网络是真正的 OOD。
- **原版上下文只在环境创建时读一次**（`context_env_wrapper.py:18` 的 `_set_context()`），每个环境的参数训练全程固定。我们的扩展故障族改成了回合内可变，见 08。

### 2.2 为什么

教师要知道"这个世界是什么样"才能针对性地行动。选这些参数是因为它们是仿真到真机最常见的偏差来源：摩擦、负载、执行器强度与标定。

---

## 3. 零件二：上下文编码器 f（教师）

| | |
|---|---|
| 输入 | 归一化上下文，B × 30 |
| 结构 | Linear 30→64，ELU，Linear 64→64，ELU，Linear 64→8 |
| 输出 | 教师隐变量 z = f(c)，B × 8 |
| 参数 | 1,984 + 4,160 + 520 = 6,664（Go2-W）|
| 训练 | 与策略、critic **一起**用 PPO 的 RL 损失端到端训练（论文式 (3)）；优化器参数组含 `context_params`（`gram_ppo.py:59`；`actor_critic.py:369-375`）；注意 `context_params` 只在第一次小批量被梯度裁剪（见 05 章，`gram_ppo.py:220`）|
| 位置 | `gram_actor_critic.py:128-143`；`encode_context :556-565` |

要点：
- **8 维没有物理含义**。哪一维表示摩擦、哪一维表示电机，网络自己决定。这是后面做"分组"改造时必须先动编码器的原因（group 补丁）。
- 最后一层用 `xavier_normal`，gain = 1e-4（`:346-359`），所以训练开始时 z ≈ 0。论文 p.4 说"context encoding begins training near z_rob = 0"，即 **z = 0 是策略初始就熟悉的点**，RL 损失再把 z 推离 0 以获得适应性能。
- 为什么压缩到 8 维：30 维里许多维对动作的影响相似（16 个电机强度），压缩去冗余，也让学生要回归的目标更简单。

---

## 4. 零件三：策略与价值网络（带 z 输入）

- actor：Linear(53 + 8 = 61) → 512 → 256 → 128 → 16；critic：Linear(53 + 8) → 512 → 256 → 128 → 1。均 ELU，参数不共享。结构细节见 [04 章](04_policy_io.CN.md)。
- 训练时 z 来自**教师**：`act_from_context=True`（`gram_actor_critic.py:474-482`）。

### 4.1 一个网络、两种模式（`robust_as_zeros=True`，GRAM 默认）

```python
# gram_actor_critic.py:449-472，意思不变的简写
adapt_mean  = actor([obs, f(c)])        # 自适应模式
robust_mean = actor([obs, 0])           # 鲁棒模式：同一个 actor，z 换成 0
mean = mask * robust_mean + (1 - mask) * adapt_mean   # mask 是每环境 0/1，形状 B x 1
```

- `robust_actor`、`robust_critic`、`robust_log_std` 与 `actor`、`critic`、`log_std` 是**同一对象**（`:273-279`）：没有额外参数。critic 同样按掩码选 `critic([obs, 0])` 或 `critic([obs, f(c)])`（`evaluate :522-546`）。
- **z = 0 之所以可以当"鲁棒点"**，是因为训练时 actor 真的被专门用 z = 0 训练过，并且配对的是对抗推力的数据。它不是"把 z 清零所以变鲁棒"的魔法。

---

## 5. 零件四：历史编码器 φ_base（学生）与 epinet

### 5.1 历史编码器

| | |
|---|---|
| 输入 | 最近 16 步**归一化观测**，B × 16 × 53，展平为 B × 848 |
| 结构 | Flatten，Linear 848→512，ELU，512→256，ELU，256→128，ELU，128→8 |
| 输出 | 对 z 的估计 ẑ（base 输出），B × 8 |
| 参数 | 434,688 + 131,328 + 32,896 + 1,032 = 599,944（Go2-W）|
| 位置 | `gram_actor_critic.py:169-181`；历史窗口在 runner `_update_observation_history`（`:192-196`）：窗口按时间旧→新排列，回合重置时清零，不足 16 步的前面补 0 |

说明：论文式 (4) 写历史包含状态和动作，实现里动作通过"上一步动作"这一观测项进入历史（精读 [06 §5.1](../gram/code/06_runner_train_eval.CN.md) 的【推断】）。RMA 用 1-D 卷积，GRAM 用展平的 MLP（"feedforward neural networks for all trainable components"）。

### 5.2 epinet：怎样得到 8 个不同的估计

论文式 (5)：φ(h, ε) = φ_base(h) + φ_epi(h̃, ε)，其中 ε ~ N(0, I_8) 是随机输入，h̃ 是历史与 base 倒数第二层特征的拼接且**停止梯度**。

代码实现（`history_epinet_type="mlp_dot"`，`input_type="concat"`，默认）：

```mermaid
flowchart LR
  H["历史 B x 848"] --> BASE["base 网络"]
  BASE -->|"倒数第二层 128 维 detach"| CAT["拼接 976 维"]
  H -->|"detach"| CAT
  CAT --> REP["复制 8 份 加 8 个 eps"]
  REP --> TR["epinet 可训练 984-16-16-64"]
  REP --> PR["epinet 先验 同结构 冻结"]
  TR --> DIFF["相减 reshape 成 8 x 8 矩阵 M"]
  PR --> DIFF
  DIFF -->|"M 乘 eps_i"| EPT["8 个修正项 e_i 各 8 维"]
  BASE -->|"base 输出 8维"| ADD["加"]
  EPT --> ADD
  ADD --> LALL["8 个样本 latent_all 8 x B x 8"]
```

| 量 | 形状（Go2-W，B 条数据） | 含义 |
|---|---|---|
| epinet 输入 | B × 8 份 × 984 | 976 维特征 + 8 维 ε（Go2 为 720+128+8 = 856） |
| trainable / prior 输出 | 8 × B × 64 | 每个样本一份 64 个数 |
| 变形 | 8 × B × 8 × 8 | 每个样本一个 8×8 矩阵 M_i |
| 修正项 e_i = M_i · ε_i | 8 × B × 8 | 点积 |
| latent_all | 8 × B × 8 | base + e_i（`:603`） |
| 参数（单个 epinet） | 15,760 + 272 + 1,088 = 17,120（可训练），先验另一份冻结 | |

- **为什么是"可训练 − 冻结先验"**：先验网络随机初始化且不变，对任何输入都产生不小的 M；可训练网络在训练中学会在**见过的历史**上抵消它（M_trainable ≈ M_prior），差为 0，8 个样本几乎相同；没见过的历史上没被抵消，M 不为 0，随 ε 变动，样本分散。如果先验也训练，两者一起变 0 是最省事的解，不确定性就失效了。这是 Osband 等 epinet 的标准设计。
- **mlp_dot 与 mlp 的区别**：mlp_dot 把输出显式地和 ε 做点积，只要 M 不为零，不同 ε 一定给出不同结果；mlp 只把 ε 当输入，网络可能学会忽略 ε。
- 两个 gain：trainable 最后一层 gain=1e-4（开始近 0），prior 最后一层 gain=1.0（开始就有明显不确定性），见精读 [03 §4.4](../gram/code/03_actor_critic.CN.md)。
- 同一批数据共用这 8 个 ε（`:581-584`）。

### 5.3 适应阶段的损失（论文式 (8)）

**论文式 (8)**：L_enc^GRAM = E_ε E_c E ‖f(c) − φ(h, ε)‖²，即 8 个样本各回归教师 z，再平均。

**代码默认**（`history_loss_epinet_separate=True`【已核实】：`cli_utils.py:741` 为 `not args_cli.history_loss_include_epinet`，而 `--history_loss_include_epinet` 未传，所以为真；Go2-W 训练保存的 `agent.yaml:112` 写着 `history_loss_epinet_separate: true`；适应阶段走 `gram_ppo.py:508-531`，`--train_and_finetune` 时 RL 阶段的 `update()` 走 `:241-257`）把它拆成两项：

$$L_{hist} = \underbrace{\| f(c) - \phi_{base}(h)\|^2}_{\text{base 回归教师}} + \underbrace{\frac1N\sum_{i=1}^{N}\|e_i\|^2}_{\text{epinet 修正项压向 0}}$$

- 两者展开后只差一个交叉项（修正项均值 ē 乘 (y − b)），`mlp_dot` 下 ε 均值为 0，近似等价；分开写的好处是 base 和 epinet 互不干扰。字面等于式 (8) 的写法对应开关 `--history_loss_include_epinet`（默认关）。
- 梯度：base 项更新历史编码器；epinet 项只更新 epinet 可训练部分（输入已 detach）。
- 学习率固定 1e-3（`history_lr`，`cli_utils.py:223`；`agent.yaml` 的 `history_lr: 0.001`；Adam，`gram_ppo.py:61`），每次适应迭代 5 epoch × 4 小批量（`num_learning_epochs_finetune` 缺省取 `num_learning_epochs`，`gram_ppo.py:40-43`）；历史编码器的梯度裁剪实际无效（05 章）。动作模仿项 `history_loss_actions` 默认关。

详细推导与逐行解读：[code/05 §3.10](../gram/code/05_ppo_and_storage.CN.md)。

---

## 6. 零件五：不确定性与门 α

### 6.1 公式

论文式 (6)(7)：8 个样本的均值 μ̂(h) 与逐维方差 σ̂²(h)。式 (9)：

$$\mathrm{GRAM}(h_t) = (1-\alpha_t)\, z_{rob} + \alpha_t\, \hat\mu(h_t),\quad \alpha_t = \exp\!\big(-\lambda(\|\hat\sigma^2(h_t)\|_1 - \beta)_+\big),\quad z_{rob} = 0$$

代码（`gram_actor_critic.py:603-614`）：

```python
latent_all = latent + coef * epinet_term_all                 # 8 个样本 8 x B x 8
latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)            # 8个样本逐维方差（无偏，除以 7）再对8维求和 得标量 B
uncertainty = (latent_std_l2 - shift).clamp(min=0)           # (sigma2 - beta)+
alpha = torch.exp(scale * uncertainty * -1)                  # exp(-lambda * ...)
latent = alpha.unsqueeze(-1) * latent                        # 默认 output_type="base"
```

### 6.2 输入、输出、含义

| | |
|---|---|
| 输入 | 16 步历史；epinet 的 8 个样本；两个标定量 β（shift）、λ（scale） |
| 输出 | α ∈ (0, 1]，每个环境每步一个标量；z_in = α · ẑ，送给 actor 的 8 维 |
| α = 1 | 不确定性不超过 β：完全相信估计，等于普通适应模块 |
| α → 0 | 不确定性很高：z_in → 0，等于策略的鲁棒点 |

### 6.3 β、λ 怎么定（训练结束后）

在训练用的环境（Go2-W 故障训练时含健康与单电机失效的混合，所以故障属于"ID"）上用学生策略、确定性动作、鲁棒/自适应掩码混合（`collect_data_mix=True`，每 24 步翻转）各跑两遍完整回合，只统计未摔倒的步，取不确定性 ‖σ̂²‖₁ 的 101 个分位数（0%…100%），写进 checkpoint（`collect_validation_data`，runner `:497-616`；`set_uncertainty_params`，`actor_critic.py:706-730`）：

- β = 0.90 分位数 → ID 里约 90% 的时刻 α = 1（论文：u_min = 0.90；`history_epinet_finetune_min_quantile` 默认 0.90，`cli_utils.py:184`）；
- λ 使 0.99 分位数处 α = 0.01：λ = −ln(0.01)/(q99 − q90) ≈ 4.605/(q99 − q90)（论文：u_max = 0.99）。

所以 β、λ 跟 checkpoint 一起保存，换机器评估无需重新校准。**注意：这是对"我们当前 ID 分布"的定标，不保证新 ID 数据里恰好 10% 的时刻 α < 1。**

数字感受（Go2 复现，1 个种子，[gram_reproduction §9.2](../../05_experiments/gram_reproduction.CN.md)）：平均 α：ID 0.944；6 kg 0.903；9 kg 0.847；后髋冻结 0.726；随机冻结 0.756。

### 6.4 论文与代码的差别（需要知道）

| # | 论文 | 代码 | 影响 |
|---|---|---|---|
| 1 | 式 (9) 用样本均值 μ̂ | 默认 `output_type="base"`，乘的是 **base 输出**，不是 μ̂ | z_rob = 0 时 (1−α)·0 + α·x = α·x，形式等价；x 用 base 而不是 μ̂，ID 上两者很接近（epinet 项被压向 0）。加 `--history_epinet_output_type mean` 即严格按论文式 (9)【已核实，读代码：评估时 `history_epinet_apply_bias=True`，`output_type="mean"` 返回 `α × latent_mean`（8 个样本的均值），`gram_actor_critic.py:606-614`；未实测效果】；训练/适应阶段采样时 `apply_bias=False`，`mean` 则直接返回样本均值、不乘 α（`:616-618`），默认 `base` 则返回 base 输出不变 |
| 2 | 式 (7) "per-dimension" 方差，σ̂² 是向量 | 逐维方差再对 8 维**求和成标量** | α 是一个标量，对 z 的 8 维一视同仁；这是后续"分组"改造的对象 |
| 3 | 式 (8) 8 个样本各回归教师 z | 默认拆成"base 回归 + epinet 压零"两项 | 目标一致，写法不同；旧精读 [04 §4.3](../gram/04_code_walkthrough.CN.md) 把默认写成式 (8) 的形式，**该处有误**，code/05 §3.10.4 是对的（已用服务器代码核实，见 [99_errata_older_material](99_errata_older_material.CN.md)） |
| 4 | "10 s 时加 9 kg"（Fig. 4 右） | 无运行中改质量的代码，上下文读一次 | 复现此图要自己补事件 |
| 5 | 对抗者施加"外力" | 实际是瞬时**改机身水平速度**（≤ 1 m/s） | 物理含义不完全等同于力 |

---

## 7. 联合训练：哪些环境用真实 z，哪些用 z = 0 加对抗推力

### 7.1 流程

```mermaid
flowchart TB
  K["第 k 次迭代 共 10000 次"] --> MASK["给 4096 个环境分配 mask 一半 0 一半 1 每次迭代全部翻转"]
  MASK --> G0["mask=0 自适应环境"]
  MASK --> G1["mask=1 鲁棒环境"]
  G0 --> D0["z = f c 教师 标准数据 无推力"]
  G1 --> D1["z = 0 对抗者 5 percent 的步推一下"]
  D0 --> BUF["同一个缓冲区 24 步 x 4096"]
  D1 --> BUF
  BUF --> ADV["优势按 mask 分组标准化"]
  ADV --> PPO["一个 PPO 损失 同一个网络 式10"]
  BUF --> ADVU["每 10 次迭代 用负优势训练对抗者"]
```

### 7.2 每一步在做什么

| 内容 | 说明 | 位置 |
|---|---|---|
| mask 初值 | 前一半环境 0（自适应），后一半 1（鲁棒） | runner `:263-264` |
| 翻转 | 每次迭代开始 mask = (mask+1) mod 2，所有环境翻转（`robust_mask_update_every=1`）| `:198-207, :304-308`；`cli_utils.py:129` |
| 效果 | 同一环境的一条长轨迹里出现 24 步自适应、24 步鲁棒交替，"完整轨迹混合两种数据"，论文消融 `Separate Data`（只在回合重置时翻转）证明这有额外鲁棒好处 | `:209-219` |
| 对抗者 | 网络输出 1 维角度 θ；推力方向 (cos θ, sin θ)；幅度 U(0, M_k) × 1 m/s，M_k 随训练进度由 0 线性增到 1；每步以 5% 概率触发；**只在鲁棒环境生效**（`adversary_masks × robust_masks`）；施加方式是直接把机身 x、y 速度加上推力向量 | `gram_adversary.py:44-55, 135-154`；`gram_ppo.py:107`；`$G/envs/envs_utils.py:282-307` |
| 对抗者训练 | 目标 = 主策略优势的相反数（居中，只在被推的步），PPO 式裁剪；每 10 次迭代更新一次 | `gram_ppo.py:361-418` |
| 优势标准化 | 鲁棒与自适应数据**分别**减均值除标准差，避免鲁棒组被整体压成"负优势" | `gram_rollout_storage.py:100-115` |
| 损失 | 同一个 mini-batch 里两类数据混合，一个损失：这就是式 (10) L_RL^GRAM = L_RL^ID + L_RL^OOD 的实现 | `gram_ppo.py:193-226` |
| 梯度 | 鲁棒数据 z = 0（`zeros_like(latent.detach())`）不传给 f；自适应数据的梯度会传回 f | `actor_critic.py:449-472` |

### 7.3 为什么这样设计

- **鲁棒点嵌在同一个策略里**：不增加网络，部署时只要把 z 朝 0 收缩就进入鲁棒模式，天然可以连续混合。
- **对抗推力只给鲁棒环境**：自适应数据保证 ID 性能不被对抗拖累；鲁棒数据负责 OOD。
- **每次迭代翻转**：让策略在同一条轨迹内学会两种模式的切换，部署时 α 逐步变化也不会遇到"从没见过的混合"。

---

## 8. 训练阶段总览

```mermaid
flowchart LR
  P1["阶段 1 RL 策略阶段 10000 次迭代"] --> VAL0["切换"]
  VAL0 --> P2["阶段 2 适应阶段 5000 次迭代"]
  P2 --> P3["阶段 3 验证集定标 一个回合 101 个分位数"]
  P3 --> SAVE["保存 checkpoint 含 beta 与 lambda"]
```

| | 阶段 1：策略阶段 | 阶段 2：适应阶段（微调） | 阶段 3：定标 |
|---|---|---|---|
| 迭代数 | 10000 | 5000（同一循环的后半段）| 1 个回合 |
| 谁和环境交互 | 教师（z = f(c)；一半环境 z = 0）| 学生（z = 历史编码器估计；`act_from_context=False`，`runner:287`）；掩码仍每次迭代翻转，所以一半数据仍以 z = 0 采集 | 学生，关对抗者 |
| 对抗者 | 开（5%，鲁棒环境；强度随进度 0→1）| **关**（`runner:289-294`）| 关（`runner:504-510`）|
| 训练哪些参数 | actor、critic、log_std、f（PPO）；对抗者（每 10 次）| **只**历史编码器 + epinet 可训练部分（lr 1e-3）；策略、f 冻结；观测归一化冻结 | 不训练 |
| 损失 | 式 (10)；`value_loss_coef` 1.0、ε 0.2、熵 0.01、5 epoch × 4 小批量、自适应学习率（05 章）| 式 (8)（默认拆成两项）| — |
| 历史编码器 | **默认不训练**（`--train_and_finetune` 默认关；冒烟日志里前两次 `History loss: 0`）| 训练 | — |
| 数据 | 4096 × 24 | 同量，学生自己的轨迹（DAgger 式 on-policy）| 4096 环境 × 1000 步 |

关键点：论文的"RL 10000 次 + 监督 5000 次"在代码里是**同一个循环的前后两段**（`runner:276-277, 279-302`）。适应阶段在学生自己的轨迹上学习，避免"在教师轨迹上训练、在学生轨迹上部署"的分布偏移。

我们的"接着训"（08 章）要点：策略阶段会改变教师的 z，所以接着训必须再跑一遍适应阶段，否则学生对不上新的教师。

---

## 9. 部署模式：gram、zero、full（以及其它）

部署（评估）时没有真实上下文。但在**研究**里我们用同一个 checkpoint 做三种推理，用来诊断（脚本见 [`screen_eval.py` 补丁](../../03_code/gram_innov/patches/innov/0001-screen-zero-training-selective-fallback-evaluation-n.patch)，评估工具 `w_eval.py` 的 `W_MODES=gram,zero,full`）：

```mermaid
flowchart TB
  CKPT["同一个 checkpoint"] --> M1["gram 学生 加 epinet 加 alpha 的正常部署"]
  CKPT --> M2["zero 强制 z = 0 保守点 鲁棒模式"]
  CKPT --> M3["full 教师 用真实上下文 z = f c"]
  M1 --> R1["真实可部署的成绩"]
  M2 --> R2["不依赖任何估计的下限参照"]
  M3 --> R3["上限参照 假设估计完美"]
```

| 模式 | z 的来源 | 能否真机使用 | 用途 |
|---|---|---|---|
| **gram**（"deployed"） | α · 历史编码器估计 | 能 | 真实成绩；代码路径 `act_inference`，`act_inference_adapt=True` 使掩码全 0，α 是**唯一**的退回机制 |
| **zero**（保守点） | 恒为 0 | 能 | 只靠鲁棒点：不依赖估计的参照。若 zero ≥ gram，说明在该场景里"适应"没帮上忙甚至有害 |
| **full**（教师） | f(真实上下文) | 不能（要特权信息）| 假设识别完美的参照。但**不是数学上限**：OOD 下教师也没见过那种上下文 |

另外 `screen_eval` 还有 `selective`（教师，故障组上下文置 0）与 `nominal`（上下文全置 0）。**注意**：上下文 c = 0 是各训练范围的中点（"名义值"），**不等于**"不知道"，f(c = 0) 也不等于鲁棒锚点 z = 0（[innovation_validation 阅读说明](../../99_archive/05_experiments/innovation_validation.CN.md)）。

---

## 10. 论文公式 ↔ 代码对照

| 论文 | 内容 | 代码位置（原版，行号取自已有精读） | 备注 |
|---|---|---|---|
| 式 (1) | J(π, c) 折扣回报 | 环境与 PPO 回报；`unitree_go2_cfg.py:29-117` 为 C_ID | 概念式 |
| 式 (2) | max J 对所有 c ∈ C_ID ∪ C_OOD | 评估协议：`eval.py`、runner `evaluate :618-776` | 概念式 |
| 式 (3) | L_RL：PPO 的策略损失 + 价值损失，f、π、V 一起训练 | `gram_ppo.py:193-226`；`actor_critic.py:474-482, 369-375` | 梯度经 z 回传到 f（以上行号已对照服务器核对，与上游相同） |
| 式 (4) | 历史编码器回归 f(c) | 无 epinet 的算法（情境 RL）走 `gram_ppo.py:571-588` | GRAM 默认用式 (8) 的变体 |
| 式 (5) | φ = φ_base + φ_epi(h̃, ε) | `actor_critic.py:567-603` | h̃ 的两个 detach 在 `:573-575` |
| 式 (6) | 样本均值 μ̂ | `:604` `latent_all.mean(dim=0)` | 默认不用它输出 |
| 式 (7) | 逐维方差 σ̂² | `:607` `latent_all.var(dim=0)` 再 `.sum(-1)` | 论文逐维，代码求和成标量 |
| 式 (8) | L_enc^GRAM | `gram_ppo.py:508-531` | 默认拆成两项，见 5.3 |
| 式 (9) | α、GRAM(h)，β、λ | `:607-614`；定标 `:706-730`；验证集 runner `:497-616` | 默认乘 base 而非 μ̂ |
| 式 (10) | L^GRAM = L^ID + L^OOD | `actor_critic.py:449-472, 522-546`；mask runner `:198-207, 263-264, 304-308`；对抗者 `gram_adversary.py`、`gram_ppo.py:107` | 同一 mini-batch 混合 |
| Alg. 1 | 联合 RL 训练 | runner `learn :221-380` | 迭代间交替 |

---

## 11. 论文的实验与结论（事实）

### 11.1 仿真设置

- 机器人 Go2，Isaac Lab，只在**平坦硬地面**训练（`unitree_go2_custom_env.py:153-155`，无粗糙度/坡度参数时用 plane）；策略 50 Hz，PD 200 Hz（Kp 25，Kd 0.5；`unitree_go2_cfg.py:66-67`）；回合 20 s；奖励沿用 Margolis 等 2024（即 05 章的那套）。
- ID 上下文集：Table II。近 OOD：6 kg、5° 坡、5 cm 粗糙地面、后髋冻结。远 OOD：9 kg、10° 坡、10 cm 粗糙、随机冻结关节。
- 基线：鲁棒 RL（对抗训练）、情境 RL（教师—学生）、域随机化。消融：No φ_GRAM（联合训练但无稳健适应模块）、Separate Data（回合级分配）、Modular（鲁棒与适应两个网络，按不确定性阈值硬切换）。

### 11.2 Table III（平均归一化任务回报，论文值）与我们的复现

| 方法 | ID | 近 OOD | 远 OOD | 复现（1 个种子，ID / 近 / 远）|
|---|---|---|---|---|
| **GRAM** | 0.92 ± 0.01 | 0.79 ± 0.02 | 0.58 ± 0.01 | 0.93 / 0.80 / 0.59 |
| 鲁棒 RL | 0.87 ± 0.01 | 0.74 ± 0.02 | 0.59 ± 0.01 | 0.88 / 0.77 / 0.60 |
| 情境 RL | 0.94 ± 0.00 | 0.75 ± 0.02 | 0.42 ± 0.03 | 0.94 / 0.77 / 0.44 |
| 域随机化 | 0.93 ± 0.01 | 0.74 ± 0.03 | 0.43 ± 0.03 | 0.93 / 0.74 / 0.44 |
| No φ_GRAM | 0.93 ± 0.00 | 0.80 ± 0.01 | 0.55 ± 0.02 | 未跑（仓库无单独开关）|
| Separate Data | 0.92 ± 0.00 | 0.74 ± 0.02 | 0.46 ± 0.03 | 0.93 / 0.76 / 0.49 |
| Modular | 0.94 ± 0.00 | 0.74 ± 0.02 | 0.41 ± 0.02 | 0.94 / 0.74 / 0.42 |

- "±"的统计口径（种子数、是否跨种子）论文**没有说明**【未核实：属论文文字，非代码问题，服务器上无法核对；需重读 GRAM.pdf Table III 脚注】。复现表只有 1 个种子，4 个主方法与论文相差 ≤ 0.03。
- 读法：GRAM 的 ID 接近情境 RL，远 OOD 接近鲁棒 RL，近 OOD 最高；**No φ_GRAM 消融说明鲁棒性大部分来自联合训练本身**，稳健适应模块主要贡献在 ID 与远 OOD 之间的平衡与可解释的不确定性；Modular 和 Separate Data 的远 OOD 低说明"统一网络 + 混合数据"重要。

### 11.3 其它实验

- **Fig. 4**：α 的平均值与 25% CVaR：宽范围质量训练时，各质量下 α 高；默认训练时，大质量下 α 降低。"10 秒时加 9 kg"的曲线显示 α 在加载后下降。
- **Fig. 5**：训练范围含 9 kg（宽）时，9 kg 变成 ID，情境 RL 最好、鲁棒 RL 过于保守；GRAM 随训练分布自动调整。
- **实机**（Go2，零样本仿真到实机）：7 个场景 × 3 种方法 × 5 次 = 105 次控制试验；4 个中等场景三种方法都全部成功，GRAM 平均到达目标时间 8.17 s，鲁棒 RL 8.71 s，情境 RL 9.38 s；3 个困难场景（9 kg 负重、湿滑、斜坡到泡沫）GRAM 15/15，鲁棒 RL 12/15（失败多因保守宽步态卡住），情境 RL 2/15（失败多在环境中途变化时）。分场景成功数的表格文字抽取错位，分场景数字【未核实：同上，属论文表格，PDF 文字抽取错位，需看原图】。

### 11.4 论文自述的局限

- OOD 泛化取决于对抗训练是否覆盖最坏的 OOD 动力学；极端 OOD 可能失败。
- 对抗者只用了"标准选择"（外力）；建议结合其它鲁棒 RL 技术、更多非结构化环境。
- 未来方向：其它机器人与任务；领域知识可通过 ID 上下文集与对抗者的选择注入。

### 11.5 我们读出的、论文没有回答的问题

- 不确定性只有一个标量（见 6.4 第 2 条）；一旦不确定就**整体**退回。
- 鲁棒训练只有"机身水平推力"，没有电机变弱或失效；论文的"冻结关节"是动作倍数置 0（关节被 PD 拉回默认角，不是物理锁死，也不同于电机无力）。
- α 低**不等于**故障概率，也不是某种 OOD 的标签；它只说明"这段历史与训练不像"。
- 论文没有给出稳定性或可行域保证；不同训练种子差异的统计也没有给。

详见 [05 批判性阅读](../gram/05_critical_reading.CN.md)。

---

## 12. 一个时刻的完整部署数据流（把所有零件串起来）

```mermaid
flowchart TB
  O["当前观测 53维 加噪声"] --> NORM["经验归一化"]
  NORM --> HW["历史窗口 滑动更新 16 x 53"]
  HW --> BASEN["base 估计 z_hat 8维"]
  HW --> EPIN["epinet 8个样本"]
  BASEN --> LA["latent_all 8 x 8"]
  EPIN --> LA
  LA --> VAR["逐维方差 求和 得标量 s"]
  VAR --> UNC["u = max 0 s 减 beta"]
  UNC --> AL["alpha = exp 负 lambda u"]
  AL --> MUL["z_in = alpha 乘 z_hat"]
  BASEN --> MUL
  NORM --> CAT["拼接 61维"]
  MUL --> CAT
  CAT --> POL["actor 均值 16维"]
  POL --> OUTA["动作 16维 评估取均值"]
```

---

## 和前后章节的关系

- **前**：04 的 actor 输入多出的 8 维就是本章的 z_in；05 的 PPO 是式 (3)(10) 的基础；06 解释了为什么要把适应与鲁棒放在一个架构里。
- **后**：08 讲我们怎样在这条流水线上加故障训练、改成 Go2-W，以及我们的评估工具如何用 gram/zero/full 三种模式诊断。

## 自测题

1. 写出 Go2-W 上下文的 30 维组成，并说明故障电机的上下文数值为什么是 −5。
2. 画出训练时一个自适应环境和一个鲁棒环境，各自 actor 的输入和有没有对抗推力。
3. epinet 里的"先验网络"为什么必须冻结？
4. α 的公式里 β、λ 如何确定？β = 0.9 分位数意味着什么？
5. 训练的哪个阶段训练历史编码器？此时对抗者开着吗？为什么这样安排？
6. 部署时模式 gram、zero、full 分别输入什么 z？full 是上限吗？
7. 论文式 (9) 与代码默认输出有什么不同？为什么 ID 上差别很小？
8. 论文式 (7) 与代码的 ‖σ̂²‖ 有什么区别？这对"分组"有何启示？

<details><summary>答案</summary>

1. 质量 1 + 摩擦 1 + 腿关节零偏 12 + 电机强度 16（腿 12 + 轮 4）= 30。电机强度训练范围 [0.8, 1.2] 映射到 [−1, 1]，强度 0 → −1 + 2(0 − 0.8)/0.4 = −5。
2. 自适应：actor([obs, f(c)])，无推力；鲁棒：actor([obs, 0])，5% 的步被推，推力方向由对抗者给出。
3. 如果先验也能训练，两个网络可以一起退化为 0，所有输入的方差都为 0，失去不确定性；冻结先验使每个输入都预先带有不确定性，只有见过的数据才能把它消除。
4. 训练结束后在 ID 环境统计不确定性的分位数：β = q90，λ 使 q99 处 α = 0.01。含义：ID 里约 90% 的时刻 α = 1。
5. 适应阶段（最后 5000 次）；对抗者关闭。学生在自己的轨迹上学习教师 z，不加对抗扰动是因为目标只是在 ID 里让方差小。
6. gram：α × 历史估计；zero：0；full：教师 f(真实上下文)。full 不是数学上限，因为 OOD 下教师也没见过。
7. 论文输出 (1−α)·0 + α·μ̂（样本均值），代码默认 α·base 输出。ID 上 epinet 项被训练压向 0，μ̂ ≈ base。
8. 论文逐维方差；代码对 8 个维度求和成一个标量。标量导致"整体退回"，分组改造就是把它按组拆开。

</details>
