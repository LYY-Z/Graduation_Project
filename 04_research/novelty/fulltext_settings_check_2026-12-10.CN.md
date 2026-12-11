# 全文逐项核对：已发表方法的原文设置 vs 我们的复现（2026-12-10）

## 0. 这份文档怎么做的

- **读了什么**：`01_papers/motor_papers/` 里 7 篇 PDF，全部由我本人用 Read 工具逐页看页面图像读完（含附录、表格、图注、参考文献）。没有用子代理读，没有联网。
  - Kim 等（RJM）：本地 PDF 是 **arXiv 2403.00398v1（2024-03-01）**，共 7 页，不是 IEEE 正式版。正式出处 ICRA 2024 pp. 9751–9757 由 FT-CPG 参考文献 [8]、Liu 等 RA-L 2025 参考文献 [15]、Matsuura & Sato 参考文献 [13] 三处一致给出（第三方引用，我没有查 IEEE Xplore）。arXiv v1 与 ICRA 定稿之间有没有差别，**无法核对**。
  - Parkour in the Wild：本地 PDF 是 **IJRR 正式版**（2026, Vol. 0(0) 1–16，DOI 10.1177/02783649261455067），共 16 页，**没有附录**；p.15 写 "Supplemental material for this article is available online"，补充材料不在本地，未读。
  - Matsuura & Sato：Artificial Life and Robotics (2026) 31:405–417，13 页全读。
  - FT-CPG（RA-L 10(7) 2025）、FT-Net（RA-L 8(12) 2023）、Liu 等（RA-L 10(10) 2025）、Lee 等（RA-L 7(2) 2022）：各 8 页全读。
- **我们这边**：`05_experiments/capability_map/cause_analysis_2026-12-07.CN.md` 的 §7.37（RJM）、§7.33（C1 / C1b）、§7.45；`published_settings_vs_ours_2026-12-10.CN.md` §4、§7。我只读文档，没有上服务器看代码，所以"我们用的"一列以文档记载为准。
- **规则**：每条原文设置都附页码 / 节 / 表号和英文短引文。原文没写的一律写"原文未给出"，不猜。我的推断单独标"推断"。

---

## 1. 第一部分（最急）：RJM，Kim, Shin, Kim, "Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking"

### 1.1 先说结论

- 正在跑的 RJM（§7.37 (70)，键 RJM100 / RJM50）**不能算"照原文"的任何一列**。原因有两条，都是我们自己填的，不是原文写的：
  1. **它是"+Masking 列 + 原文课程"的混合体。** 原文表 II 的消融是逐项累加的：Baseline → +Masking → +Masking + 状态估计 → Ours（= 再加课程）。课程只属于 "Ours" 那一列。原文没有"有课程、没有估计器"这一列。所以结果不能写成 "Kim 等 +Masking"，也不能写成 "Kim 等完整方法"。
  2. **critic 看得到电机健康（非对称、特权 critic）。** 原文对 critic 的输入一字未提；+Masking 列是在 Rudin 等 [13] 的 legged_gym 基线上只加掩码。按 legged_gym 默认，critic 和 actor 用同一份观测——这一点是我对 [13] 的了解，**本次没有核对 [13] 原文或代码**。我们给 critic 加了真实健康信息，这是原文没有的额外信息。
- **掩码机制本身是照原文做的**：一次只坏 1 个腿关节、力矩置 0、动作也置 0、置 0 发生在 env.step 之前、最后阶段 13 种情况等概率。这几项都和原文一致。
- **怎么补救，二选一**：
  - (a) 改名照实报，例如"RJM（+Masking + 原文课程；critic 带特权信息）"，并写明原文没有这一列；
  - (b) 要真正"照原文"，就补跑一个：
    - 真 +Masking：无课程，13 种情况从头等概率（原文未给出 +Masking 列的抽样方式，这是推断），critic 输入 = actor 输入；
    - 或真 Ours：加老师 / 学生状态估计器，H = 30，策略输入加潜变量 z，再加课程。
- 其余不一致都属于机器人或任务差异（Go2-W 有轮、我们的奖励里没有步态项、指标不同），或者是原文没给的数值（阈值、网络、PPO、环境数、训练长度）。这些不影响"照原文"的判定，但要写明。

### 1.2 完整设置表

| 设置项 | 原文（页 / 节 / 表 + 引文） | 我们用的（§7.37 (70)） | 一致? | 备注 |
|---|---|---|---|---|
| 版本 | 本地为 arXiv 2403.00398v1（p.1 页边 "1 Mar 2024"） | — | — | ICRA 定稿未核对 |
| 机器人 / 仿真 | Go1，Isaac Gym：p.5 表 II 标题 "Tracking error comparison in Issac Gym simulation"；p.1 "Unitree's Go1 robot" | Go2-W（12 腿关节 + 4 轮），Isaac Lab | 否 | 机器人差异 |
| 哪些关节能坏 | 12 个腿关节：p.2 脚注 1 "1 to 12 indicates each impaired joint condition"；p.4 §III-D 顺序 "knee-pitch, hip-pitch, and hip-roll" | 12 个腿关节（不含轮） | 是 | Go2-W 的 calf / thigh / hip 对应 KP / HP / HR |
| 同时坏几个 | 1 个：脚注 1，掩码是一个标量 "joint mask value for all joint status (i.e., 0 is normal, 1 to 12 …)"，$m_t \in \mathbb{R}^1$ | 1 个 | 是 | |
| 失效的物理含义 | 力矩置 0 且动作置 0：p.3 §III-B-2 "the torque τ_des and action value a_t of the assigned position are set to zero"，式 (2)(3)；p.3 "randomly sets joint torque as zero … and also sets the predicted action value of masked joint position as zero" | 力矩 0（`GRAM_FF_RJM=1`）+ 动作置 0（`GRAM_FF_MASK_ACTION=1`） | 是 | |
| 置 0 在哪一步 | 算法 1（p.4）："a_t ← Masking(a_t, s_i); o_{t+1}, e_{t+1}, r_t ← envs[i].step(a_t)"，即先掩码再 step；附录观测里含 "current action a_t" | 在 env.step 之前改 `self.actions`，所以观测里该关节的上一步动作是 0 | **是** | §7.37 担心的"隐含线索"在原文算法里同样存在：原文观测里的动作也是掩码后的。这一点不是我们多给的 |
| 锁死 | 贡献 1（p.2）说掩码能模拟 "zero torque or locking up"；但式 (2)(3) 只定义了置 0。锁死只出现在评估：p.5 §IV-B "forcing the joint at a fixed state (i.e., locked up)" | 训练只有零力矩；评估没有锁死 | 训练：是；评估：否 | 原文训练里有没有锁死，原文未给出 |
| 每回合坏的概率 / 场景分布 | p.4 §III-D："If the curriculum level reaches the final stage, all joint conditions (i.e., normal and abnormal joints) are equally assigned to the scenarios"；中间阶段 C = [s_nm, s_kp] 等，算法 1 "s_i ← AssignSenario(C)" | 最后阶段 13 种（正常 + 12 关节）等概率；中间阶段按"正常 + 已加入的关节"逐关节等概率 | 最后阶段：基本一致；中间阶段：原文未给出 | **歧义**：C 的元素 s_kp 是"一类"（4 个膝）还是 4 个场景，原文没说。若按类等分，最后阶段"正常"占 1/4；若按关节等分，占 1/13。我们取 1/13 |
| 坏的时刻 | 原文未直接给出。算法 1（p.4）：每次迭代里 "for 0 ≤ i ≤ N_env do s_i ← AssignSenario(C); for 0 ≤ t ≤ T do …"，式 (1) 下 "T is the scenario length" | 回合开始（`GRAM_FF_ONSET0=1`） | 推断 | **歧义**：字面上是"每次迭代给每个环境重新分一个场景"，原文没说迭代开始时是否复位环境。如果像 legged_gym 那样 24 步一次迭代、不复位，场景会在回合中途每 24 步换一次。我们按"回合开始"理解，是推断 |
| 课程阶段 | 算法 1 + p.4 §III-D：s_nm → +s_kp → +s_hp → +s_hr；"in the order of knee-pitch, hip-pitch, and hip-roll" | 0 正常 → 1 加膝 → 2 加髋俯仰 → 3 加髋外展 | 是 | 课程只属于 "Ours" 列（见 §1.1） |
| 升阶判据 | 算法 1："R_avg ← Σ_{i=0}^{N_env} J(π)/N_env; if R_avg > th_level1 …"，即每次迭代、对所有环境平均；三个阈值 th_level1/2/3 | 最近 100 个结束回合的回报平均 ≥ 16.47（一个阈值用三次），升阶后清空重计 | 形式相近；数值原文未给出 | 原文三个阈值可以不同，数值都没给。R_avg 的统计窗口不同（每次迭代全体 vs 最近 100 个回合），我们自定 |
| 课程推进节奏（多久检查一次） | 算法 1：每次迭代检查 | 每次迭代（按 rewbuffer） | 是 | |
| 策略观测 | 附录（p.6）："o_t ∈ R^62 consists of joint angles q_t ∈ R^12, joint angular velocities q̇_t ∈ R^12, gravity vector g_t ∈ R^3, foot touchdown location f_t ∈ R^4, x and y velocity, yaw angular velocity, body height, foot swing frequency, body pitch and body roll c_t ∈ R^7, current action a_t ∈ R^12, and previous action a_{t−1} ∈ R^12" | 53 维：机身角速度、重力、指令、12 关节角、16 关节速度、16 上一步动作 | 否 | 原文有触地 f_t、步态指令 c_t（含摆动频率、机身高度 / 俯仰 / 横滚指令，来自 Walk-These-Ways [28]）、两帧动作，**没有机身角速度**；我们有角速度、只有一帧动作、没有步态指令。原文没说 +Masking 列用的是这 62 维还是 [13] 的观测 |
| 观测历史 | 只有学生估计器用：p.4 §III-C-2 "[o_{t−H}, …, o_{t−1}], where H is set to 30" | actor 无历史 | +Masking 列：是（该列没有估计器） | |
| 估计器 / 辅助网络 | p.4 §III-C：老师估计器 θ^T 输入 e_t（摩擦、恢复系数、掩码）输出 z_t；学生 θ^S 用 H = 30 历史输出 ẑ_t；式 (4) "L_KD(ẑ_t, z_t) = ‖ẑ_t − z_t‖²"；算法 1 "Update π^T and θ^T using PPO; Update θ^S with L_KD" | 无 | +Masking 列：是；Ours：否 | 只有"Ours"和"+Masking + Status Est"两列有 |
| 策略是否看到故障信息 | +Masking 列没有；p.5 §IV-A "the agent didn't know about the current joint conditions" | actor 看不到 | 是 | |
| critic 输入 | 原文未给出 | 观测 + 上下文隐变量（含电机健康），非对称 | **原文未给出；我们自填** | 见 §1.1 第 2 条；按 [13] 默认应为对称（未核对 [13]） |
| 网络大小 | 原文未给出 | 我们的 `domain_rand` 配置 | 原文未给出 | |
| 动作 | 附录（p.6）："a_t ∈ R^12 … torques … calculated using PD control" | 16 维（12 腿 + 4 轮） | 否 | 机器人差异。注意图 2 画的是 a_0 … a_12（13 个），与附录 R^12 不一致；以附录为准 |
| PPO 超参 | 原文未给出（只说 "Proximal Policy Optimization (PPO) [27]"，p.2 §III-A） | 我们的底子配方 | 原文未给出 | |
| 奖励 | p.2 §III-A："We utilized the same reward function used in the previous studies [13], [16], [28]"；"we exclude the three reward terms (i.e., Table I) for impaired joint scenarios. However, we still include the three terms for normal joint scenarios" | 我们的 11 项；没有步态项，所以不改 | 否（任务差异） | 表 I（p.3）三项：Swing phase tracking 4.0、Stance phase tracking 4.0、Foot swing tracking −10.0，都依赖 [28] 的步态指令。我们没有步态指令，正常回合的奖励也和原文不同。+Masking 列是否用这套奖励，原文未给出 |
| 环境数 | 原文未给出 | 4096 | 原文未给出 | |
| 训练长度 | 原文未给出 | 10000 次 | 原文未给出 | |
| 域随机化 | 特权观测含 "ground friction, ground restitution"（p.2 脚注 1），说明随机化了这两项；范围原文未给出 | `domain_rand`（电机强度 0.8–1.2 等） | 无法逐项比较 | |
| 评估指令 | p.5 §IV-A："we gave the forward body velocity command of 1.0m/s and measured the tracking accuracy … using the Root-Mean-Square-Error (RMSE)" | B2：1–4 个坏、第 5 秒坏、直立率 | 否 | 指标与故障集都不同（§7.37 已写明） |
| 评估的关节 / 故障 | 表 II（p.5）：Front Left、Rear Right × HR/HP/KP，Zero Torque 和 Locked Up | 我们的 B2 组 | 否 | |
| 评估时坏的时刻、回合数、时长 | 图 3 图注 "when a joint has malfunctioned (i.e., zero-torque) at a randomly joint"；时刻、回合数、时长原文未给出 | 第 5 秒，4096 只 | 原文未给出 | 图 3 横轴 0–5 s |
| 实机 | p.5 §IV-B："without any fine-tuning stage"，OptiTrack，5 m / 10 s 平均 | 无 | — | |
| 种子数 | 原文未给出 | 1 | — | |

### 1.3 其他论文对 RJM 的复现（只作参照）

- FT-CPG（RA-L 2025）把 "Random joint masking [8]" 当基线，在 Go1 / Isaac Gym 上同一条腿坏 1–3 个关节（锁死或失去力矩）时，存活率（p.6940 表 I）：
  - 前左腿：100 / 98.92 / 97.63；
  - 后右腿：100 / 99.75 / 96.75。
  - 但 FT-CPG 也没写它的 RJM 怎么设置的。它对 [8] 的描述是 "a random joint masking method is introduced, with gait rewards and curriculum learning to maintain locomotion and turning capabilities after a single joint experiences locking or weakening failures"（p.6937 §II-A-2）。
- 这说明：在"单腿多关节"上，第三方复现的 RJM 并不差。我们评估用的是跨腿的 1–4 个坏法，和它不同，不能直接对比。

---

## 2. 第二部分：Parkour in the Wild（IJRR 正式版）vs C1 / C1b

### 2.1 先说结论

- **IJRR 正文仍然没有给出**任何阶段长度、N_Epochs、动作噪声 σ、critic 预训练长度、微调 PPO 超参的数值，也没有附录。补充材料只在线提供（p.15），本地没有。
- **只有图的横轴给了间接信息**（不是对主策略设置的陈述）：
  - 图 8（p.12）：蒸馏重建损失画到第 1000 次（"Average and standard deviation over 8 runs"），深度 CNN-LSTM 的曲线在第 1000 次还在缓慢下降。
  - 图 7（p.11）：微调对比画到第 5000 次，"using 1000 robots on 100 randomized terrains"。
  - 图 6（p.10）：在新地形上重复微调，画到第 10000 次。
  - 我们 C1 是蒸馏 500 次 + 微调 1000 次（其中 critic 预热 100 次），比这些图上的长度都短得多。
- **arXiv 版 vs IJRR 版**：本地没有 arXiv 版 PDF，没法逐页对比。我们文档里记的 arXiv 原文句子（§2.2 DAgger、"zero-mean Gaussian noise"、"no supervision from experts"、critic 冻结策略预训练、"reducing the initial standard deviation"、表 3、表 4、"10.4 %"、"3.1 %"）在 IJRR 版里都能找到同样的话。
  - IJRR 版里有、但我们文档没记下的内容：表 2 微调奖励、表 3 的 critic 输入、图 3 的网络结构、§3.2 "3 % of the collected samples"，以及上面三张图的横轴。这些在 arXiv 版里是否也有，**未核对**。
  - 所以不能说 IJRR 版"新增了"设置。能说的是：IJRR 版也没有给出我们缺的那几个数值。
- **与 C1 结果直接相关的一句原文**（p.7 §2.3）："Done naively, the performance of the policy steadily degrades once the RL loss is applied"。原文给的三条对策是：动作噪声下的稳健性、"conservative tuning of the RL hyper-parameters"、critic 预训练。
  - C1 / C1b 观察到"RL 微调后 B2 和后腿直立下降"，和原文说的"naive"情形一致。
  - 我们微调用的是底子的标准超参（lr 1e-3 自适应），**不是保守的**；critic 预热期间也没调超参，而原文说的是 "hyper-parameters are tuned to maximize the training efficiency of the critic"。原文没给数值，但这两处偏离的方向原文写清楚了，不能写成"照原文"。

### 2.2 完整设置表

| 设置项 | 原文（IJRR 页 / 节 / 表 + 引文） | 我们用的（C1；C1b 只换学生结构） | 一致? | 备注 |
|---|---|---|---|---|
| 专家数 | p.3 §2："we design 9 basic terrains … and train expert policies for each one" | 2 个（bFL、aFL）+ 镜像 M；其余样本用通才 pphpshare 当专家 | 否 | 任务差异；"其余样本用通才"是我们的适配（原文里 Walk 是 9 个专家之一，只管 Walk 地形） |
| 专家怎么训 | p.3 §2.1："We closely follow the training procedure used for the locomotion module of Hoeller et al. (2023)"；"position-based task description … with symmetry data-augmentation of Mittal et al. (2024)"；p.4 "Each of the expert skills requires a specialized curriculum, reward-tuning, and training procedure. For example, the low-wall policy was initialized with the weights of the climbing policy" | 从通才 model_9999 接着练 1500 次，单一坏法，第 0 步坏 | 否 | 原文专家训练**带对称增广**；我们的专家是共用腿 actor（结构上共享），不是增广 |
| 专家输入 | p.6："Expert policies use exteroceptive information in the form of an elevation map"；表 3 | 和学生一样（本体 + 上下文） | 否 | 原文专家相对学生有特权；我们没有这一差别 |
| 专家指派 | p.5："assign a subset of robots to each terrain. Each robot is then assigned an expert based on its terrain type" | 按真实坏法：8+12 / 9+13 → bFL，4+8 / 5+9 → aFL，其他 → 通才 | 是（按任务类型指派） | |
| 学生 rollout | p.5："We collect trajectories by deploying π_student … The student's actions are sent to the simulation while the student's observations and the expert actions are collected" | 学生 100 % 自己走 | 是 | |
| 动作噪声 | p.5："During the trajectory collection, zero-mean Gaussian noise is added to the actions"；算法 1 "a_student ← π_student(o_student) + N(0, σ²)"；σ 原文未给出 | σ 取通才练出的 σ（髋 0.71、大腿 0.75、小腿 0.90、轮 1.39），固定 | σ：原文未给出 | 我们自定 |
| 蒸馏损失 | p.5："minimizing the loss Σ_{t=1}^{N} (π_student(o_student,t) − a_expert,t)²" | 16 维平方和、对样本平均，只比学生均值 | 是（差一个常数倍） | |
| 数据集管理 | 算法 1（p.5）："for k in ≤ N_Epochs do D ← ∅ … for t ← 0 to T … π_student ← TRAIN(π_student, D)" | 每次迭代清空，收 24 步 × 4096 后训练 | 是 | T、N_Epochs 原文未给出 |
| 蒸馏长度 | 原文未给出。图 8（p.12）横轴到 1000 次 | 500 次 | 原文未给出 | 图 8 是结构对比实验，不是主策略的设置；只能作参考：我们比图上短一半 |
| 蒸馏优化器 / 学习率 / 批 | 原文未给出 | 5 epoch × 4 小批量，Adam，配置里的初始 lr 固定 | 原文未给出 | 我们自定 |
| 蒸馏时 critic | 原文未给出（算法 1 只训学生） | 不训 | — | |
| 学生结构 | p.6 §2.2："CNN processes each depth image … combined … used as input to a recurrent network (LSTM) … MLP"；图 3 图注："CNN with 3 convolutional and max-pool layers, followed by two fully connected layers with an output dimension of 64 … 2 LSTM layers … MLP composed of 3 fully connected layers with ELU activation"；隐层宽度原文未给出 | C1：共用腿 MLP；C1b：镜像平均的普通 MLP | 否 | 任务差异（我们没有图像输入）；原文学生**有记忆（LSTM）**，我们没有。原文 §3.4 说深度输入时 "a memory component is needed" |
| 学生动作空间 | p.6："The action space of the student policy is identical to the experts" | 同专家（16 维） | 是 | |
| 学生观测 | p.6："base linear and angular velocity, joint positions and velocities, the previous action, and the gravity vector … Commands are given as target positions and orientations and a time to reach the target"；表 3 学生另有 4 × 深度图 | 53 维本体 + 上下文 | 否 | 任务差异 |
| 蒸馏起点（学生初始化） | 原文未明写 | 从头 | 推断一致 | 原文学生结构和专家不同，只能从新初始化 |
| 微调起点 | 图 6 图注 "From distilled"；§2.3 | 蒸馏后的学生 | 是 | |
| 微调时有无专家 | 图 2 图注："During this phase, there is no supervision from experts" | 没有老师项 | 是 | |
| 微调时的初始 σ | p.7："reducing the initial standard deviation of the RL policy distribution"；数值原文未给出 | 第 500 次把 σ 设成蒸馏用的那组值 | 方向：原文只说"减小"；数值原文未给出 | 我们设的值等于蒸馏噪声，是否算"减小"取决于原来的 σ（学生蒸馏期间 σ 固定不训，所以是"设定"而不是"减小"） |
| critic 预训练 | p.7："having an initial phase of the RL training where the policy weights are frozen, and hyper-parameters are tuned to maximize the training efficiency of the critic"；长度原文未给出 | 100 次，actor 和 σ 冻结，**价值超参不变** | 冻结：是；"调超参"：否；长度：原文未给出 | 原文明说预热期间超参要专门调，我们没调 |
| critic 输入 | 表 3（p.6）：Critic 有 v_b、ω_b、g_b、q、q̇、指令、Em 2m×1m、Em 6m×3m、Ls（激光），没有深度图，即特权 critic | 观测 + 上下文（含电机健康）经编码器 | 是（都是特权 critic） | |
| 微调 PPO 超参 | p.7："conservative tuning of the RL hyper-parameters"；数值原文未给出 | 底子标准配方（lr 1e-3、KL 自适应等） | **否（方向）**；数值原文未给出 | 原文要求"保守"，我们用的是标准值 |
| 微调长度 | 原文未给出。图 7 横轴 5000 次；图 6 横轴 10000 次 | 900 次 PPO（第 600–1499 次） | 原文未给出 | 我们短得多（§7.33 已写为"已知限度"） |
| 微调环境 | 图 2 图注："fine-tuned on a combination of the 9 terrains of the previous phase as well as 15 new terrains"；§3.2 "the new terrain represents only 3 % of the collected samples"（是重复微调实验里的比例） | 与蒸馏同一分布（kdead + 头惩罚 + UPW） | 部分 | 原文微调时加了新任务；我们没有"新任务" |
| 微调奖励 | 表 2（p.6）：Track position 10、Track heading 5 … Termination −2e3 | 我们的奖励 | 否 | 任务差异 |
| 对称增广 | 只对专家训练写了（p.3 §2.1）；蒸馏和微调是否用，原文未给出 | C1：没有增广（共用腿结构）；C1b：镜像平均 | 原文未给出 | |
| 并行环境数 | 原文未给出主训练值；图 7 评估 "1000 robots on 100 randomized terrains" | 4096 | 原文未给出 | |
| 评估 | p.9 §3.1："collecting 1000 roll-outs in simulation on randomized terrains at 90% of the maximum training difficulty"；成功 = 表 1 的 S_L（到达目标） | B2、情形 a / b，第 5 秒坏 | 否 | 任务差异 |
| 原文结果 | p.9："After distillation … there is 10.4 % drop in success rate"；"On average, it has a success rate 3.1 % higher than the corresponding expert"；表 4 | C1 结束 TCHp15 情形 b 0.767（g 0.935）；C1b TCHq15 0.742 | — | |

### 2.3 IJRR 版有没有多出 arXiv 版缺的设置

- 我们缺的数值（阶段长度、N_Epochs、σ、预热长度、微调超参、环境数），**IJRR 正文都没有给**，本地 PDF 也没有附录。
- 能补充的只有图的横轴（图 6 / 7 / 8）。这些是实验曲线，不是方法设置；不能写成"原文规定蒸馏 1000 次"。
- 补充材料（p.15 "available online"）没有读到。如果要再找数值，只剩补充材料或作者代码可查。

---

## 3. 第三部分：Matsuura & Sato 2026，"Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures"

### 3.1 他们做了什么

| 项目 | 原文（页 / 节 / 表 + 引文） |
|---|---|
| 出处 | Artificial Life and Robotics (2026) 31:405–417，DOI 10.1007/s10015-025-01110-5；2025-12-17 录用，2026-01-08 在线（p.405）；同行评审期刊（ISAROB 年会期刊轨） |
| 机器人 | Unitree Go2，12 自由度（p.406 §2.1 "The target robot was the Unitree Go2 … 12 degrees of freedom"） |
| 仿真 | Isaac Sim / PhysX + Isaac Lab + rsl_rl（p.406 §2.1；p.407 §2.3 "implementation was based on Isaac Lab [19] … rsl_rl library [20]"）；平地（p.406 "flat terrain (Fig. 2)"）；静 / 动摩擦都是 1.0（表 1） |
| 故障模型 | 自由摆动（FSJF）：p.407 "fixing the torque command to the failed joint at zero and relaxed its joint angle limits"；"motor friction and rotor inertia were not considered … a passive joint without any damping"；"τ was forcibly set to zero"；关节限位放宽见表 2（大腿 ±3666.93°；小腿 [−156, +180]°；髋不变） |
| 故障关节数 | 1 个：p.410 §3.1 "simultaneous failures of multiple joints were not considered"；p.416 "assuming only one joint fails at a time" |
| 什么时候坏 | 训练 Stage 2 / 5：p.409 §2.5 "subjected to a free-swinging joint failure (FSJF) at random timings during walking"；评估：p.410 §3.1 "one joint was randomly selected and subjected to a FSJF within 5–10 s after the start"（表 7：1–5 s 坏前，5–10 s 发生，10–15 s 坏后） |
| 观测 | 64 维（表 4，p.408）：指令 3、上一步动作 12、机身线速度 3、角速度 3、重力 3、关节角 12、关节速度 12、足接触 4、**故障掩码 12**（"Binary mask indicating failed joints"）；p.408 "both the position and the timing of the joint failure are precisely known"；坏关节的角度、速度仍在观测里（p.407 "the position and velocity information of the failed joint remained available"）；加了观测噪声（p.408） |
| 指令 | p.408 "The velocity command was fixed at (1, 0, 0)" |
| 动作 / 控制 | 12 维相对目标角（表 4）；PD：Kp 25.0、Kd 0.5，200 Hz（p.407 式 (1)） |
| 方法 | 单个 MLP 策略 + PPO，输入里带故障掩码；五阶段课程（p.409 §2.5，表 6）："Stage 1 No joint failures / Stage 2 Random joint failures / Stage 3 Failures in specific joints / Stage 4 Failures in specific joints / Stage 5 (final model) Random joint failures"。Stage 3、4 只练 FL_calf 和 FR_calf（"training specifically focused on failures in the FL_calf_joint and FR_calf_joint"），Stage 4 是 Stage 3 的延长 |
| 训练量 | p.410 "Each stage was trained for 200 million steps, resulting in a total of 1 billion training steps"；环境数原文未给出 |
| 网络 / PPO | 表 3：actor / critic [512, 256, 128]，ELU，lr 1.0e−3，γ 0.99，λ 0.95，clip 0.2，熵 0.01；其余（轮数、小批量、步数）原文未给出 |
| 奖励 | 11 项（p.408–409 式 (4)–(14)，表 5）：线速度 2.0、角速度 0.75、v_z −2.0、ω_xy −0.05、力矩 −0.0002、关节加速度 −2.5e−7、动作变化 −0.01、腾空时间 0.1、重力水平分量 −0.5、高度 (h = 0.35 m) −30、髋偏离 −0.5。**没有支撑多边形项，也没有任何专门作用于故障前的项** |
| 基线 | 只和自己的 Stage 1、Stage 2 模型比（表 8）；没有外部基线 |
| 评估 | p.410 §3.2：每个关节 1000 次；失败 = "body came into contact with the ground / fell over and its posture was severely disrupted / stopped moving and ceased walking"；成功 = "walking for the full 15 s without failure"（p.411） |
| 结果 | 表 8（p.411）：Stage 1 全 0；Stage 2 除 FL_calf、FR_calf 为 0 外都是 1000；Stage 5 全部 1000 / 1000 |

### 3.2 有没有分析故障前状态 / 姿态 / 坏时的步态相位

- **分析了故障前的步态**。这推翻了 `novelty_check_anticipatory_posture_2026-12-10.CN.md` §8.3 的判断（"更可能没有分析故障前姿态"）。原文 §4.1 "Pre-failure phase"（p.411–413）：
  - p.411："In the Pre-failure phase, the locomotion was characterized by a shuffling gait (i.e., shorter step length with frequent foot contact). This behavior can be interpreted as an optimized strategy to prepare for sudden failures."
  - p.411 §4.1.1：Stage 5 "tended to keep the rear legs in contact with the ground for stability, while moving the front legs with a higher stride frequency"（图 6 / 7 / 8 足迹图，比较 Stage 1、2、5）。
  - p.413 §4.1.3："the front legs primarily support weight and generate propulsion, while the rear legs maintain only light ground contact in preparation for potential joint failures"（图 10 / 11 足端力，Stage 1 vs Stage 5）。
  - p.413："the value in the Stage 5 trained model worsened by approximately 8% compared with the Stage 1 trained model"（力矩惩罚项，图 12），即给出了防备的代价。
  - 表 9（p.412）：坏前（2–5 s）线速度 1.0041 m/s，Stage 1 为 0.9985。
- **没有**系统分析"坏的那一刻的姿态 / 步态相位 → 结果"。只有一句（p.413 §4.2）："regardless of the timing of the failure, the locomotion pattern tended to converge to nearly identical trajectories within a few seconds"，"the waveforms of the transient responses shortly after failure differed depending on the failure timing"。没有按相位扫描，也没有类似我们 SWAP 的因果检验。
- **"防备"是训练中自然出现的**，不是专门设计的：奖励里没有故障前的项。是否真起作用，原文没有检验，只是解释（"can be interpreted as"、"likely contributed"）。

### 3.3 多关节、轮子、"继续行驶"判据

- 多关节：没有（p.410 §3.1，p.416 只列为未来工作 "simultaneous failures of multiple joints or complete failure of a single leg"）。
- 轮子：没有（Go2 纯腿）。
- "继续走"判据：**有**。失败条件里有 "stopped moving and ceased walking"，成功要求走满 15 s。但没有给速度阈值，"severely disrupted" 也没有给数值定义。

### 3.4 和我们问题的"相同 / 不同"

| 方面 | Matsuura & Sato 2026 | 我们 | 相同 / 不同 |
|---|---|---|---|
| 故障物理 | 力矩 0、自由摆动、放宽限位 | 力矩 0（失去力矩） | 相同（限位处理是否相同，要看我们代码，本次未查） |
| 坏的时刻 | 行走中随机时刻；评估 5–10 s | 行驶中途（B2 第 5 秒）；训练 50 % 第 0 步、50 % 随机 | 相同（都在中途坏） |
| 哪些执行器 | 12 个腿关节中任一个 | 16 个（含 4 轮）中任意 1–4 个 | 不同 |
| 同时坏几个 | 1 | 1–4 | 不同 |
| 故障信息 | 掩码 12 维直接进观测，时刻、位置都已知 | 通用模型的 actor 看上下文（真实健康状态） | 相同（都给真值） |
| 一个策略还是多个 | 一个 MLP | 一个通才（+ 专家老师只在训练中用） | 相同（部署时一个） |
| 补弱的办法 | 课程：Stage 3–4 只练最弱的两个关节（FL_calf、FR_calf），再回到全随机 | 早期微调时，专家老师只指导弱坏法集合 | **思路相近**："先找出弱的故障集，再针对性加练"。不同在于他们只改**采样**（只练弱的），我们是**老师指导**（加模仿项），并且保留全分布。他们的做法相当于我们的 TCHj（只加采样）这一类 |
| 故障前分析 | 有：坏前拖步、后腿轻接触、前腿承重、力矩代价约 8 % | 有：§7.39 坏前大腿角、承重；§7.41 SWAP 因果分解 | 现象都观察到；**我们多了因果检验**（SWAP：坏后段贡献 0.20–0.24，坏前段 0.03–0.06）。注意方向：他们是前腿承重多、后腿轻接触；我们有老师的模型是后腿承重**增加**（0.21–0.24 对 0.185）。机器人、故障分布都不同，不能直接对比 |
| 判据 | 15 s 不倒且在走 | 直立率、直立且在走 | 相近 |
| 外部基线 | 无 | 多个已发表基线 | 不同 |

---

## 4. 第四部分：其他四篇

### 4.1 FT-CPG（Zhang, Hua, Qiu, Ding，IEEE RA-L 10(7):6936–6943, 2025）

- **故障模型**：只在**一条腿内**，每个关节三选一：健康 / 锁死 / 失去力矩。p.6939 §III-C-2："health (label 0), locking fault (label 1), and power loss fault (label 2)"；p.6940："27 possible state combinations"。部分力矩：没有。
- **什么时候坏**：训练时 p.6939 "We sample the state labels for each joint with a probability of 1:1:1 at the beginning of each episode"。是否从第 0 步生效，原文没明说（推断是从回合开始）。评估 §IV-B 有"运动中突然坏"："with multiple joint failures deliberately triggered during operation"（p.6941）。
- **方法**：
  - 第一阶段训练健康策略，驱动 CPG 的幅值和频率；
  - 第二阶段冻结健康策略，训练故障策略：修正 CPG 参数，并输出残差关节角 Δq ∈ [−0.5, 0.5] rad；
  - 一个 Transformer 判别器用 10 帧历史预测腿状态，预测为健康时屏蔽故障策略的输出（"a^f ← (1 − mask) · a^f"）。
- **支撑多边形 / 故障前姿态**：没有。奖励沿用 [12]，p.6940 "there is no need to design specialized fault-tolerant rewards or curriculum learning mechanisms"。
- **最多同时坏几个**：一条腿的 3 个关节（表 I、II，"Number of Faulty joints 1 / 2 / 3"）。不同腿要分别训练故障策略（p.6940 "requires training separate fault policies for different fault-affected legs"）。
- **其他设置**：Go1，Isaac Gym，4096 环境，地形起伏 ±4 cm，MLP [512, 256, 128]，Kp 30 / Kd 0.6，策略 50 Hz，回合 20 s；第一阶段约 20 分钟，第二阶段约 1.5 小时（RTX 3090）。
- **和我们的不同（一行）**：故障只在一条腿内且每条腿一个专用策略，不含轮，也不跨腿；我们是一个策略覆盖 16 个执行器里跨腿的 1–4 个故障，并且在行驶中途坏。

### 4.2 FT-Net（Luo, Xiao, Lu，IEEE RA-L 8(12):8414–8421, 2023）

- **故障模型**：单关节，J_f ~ U{1, 12}（p.8417）。故障系数 α ∈ [0, 1] 同时缩放 Kp、Kd：p.8417 式 (7) "τ' = ατ = αK_p(q_d − q) + αK_d(q̇_d − q̇)"。
  - α = 0 是完全失效（失去力矩）；
  - 严重故障 F_s: U(0, 0.1)，中度故障 F_m: U(0.1, 1)，按 p ~ B(1, p_s) 混合，严重故障放大 3 倍（"we set this factor to be 3"）；
  - 其他电机的强度在 [0.9, 1.1] 内随机。
  - 没有锁死（引言把锁死列为别人做的）。
- **什么时候坏**：引言（p.8414）"the failure is assumed to happen at any joint position and any period of the gait schedule"。训练中 α 是"in each environment"初始化的（p.8417），回合内什么时刻生效，原文未给出。评估时 "the leg failure is intentionally triggered during the midpoint of the trajectory"（p.8419）。
- **方法**：
  - 策略以特权参数编码 e_t^θ = E_θ(μ) 为条件，μ 含 12 维电机强度、刚体参数、地形高度；
  - 适配器 E_φ 用 30 步历史回归这个编码，和策略同时训练；
  - 小腿关节在故障时限位到 2.1（式 (9)）。
- **支撑多边形 / 故障前**：**有支撑多边形项**。表 I（p.8416）："VHIP angle −0.015、VHIP acceleration −0.01、distance to support polygon max{‖d_i‖} −0.01"，式 (2)–(6)：COM 投影到支撑多边形各边的距离。这一项**全程**生效（含健康期），不专门针对故障前；文中也没有分析故障前姿态。
- **最多同时坏几个**：1。
- **其他设置**：Go1，Isaac Gym，4096 环境，约 2000 个回合 × 24 s，约 1.2 小时；策略和编码器 MLP [512, 256, 128, 12] / [256, 128, 8]；适配器 3 层一维卷积；对比在 Gazebo（表 II）。
- **和我们的不同（一行）**：单关节、带部分力矩、靠潜变量估计器；我们是多执行器（含轮）全失效，故障信息给真值，问题在弱故障集上的训练分配。

### 4.3 Liu 等（Liu, Wang, Li, Zhu, Ding，IEEE RA-L 10(10):10234–10241, 2025）"Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures"

- **故障模型**：部分力矩，p.10235 式 (2) "τ_real = ητ_cmd … η_j ∈ [0, 1]"。没有锁死，也没有完全失效的实验（例子 η = 0.4–0.5）。p.10235 "we assume that the joint sensors still send the feedback of position and velocity precisely"。
- **什么时候坏**：运行中突然坏，t = 15 s（图 3–5 图注 "Joint faults happened at t = 15s"；p.10239 "after a specific time t = 15s"）。
- **方法**：
  - 不是强化学习，是 MPC + WBC 模型控制；
  - GRU 检测器（GRUFD，离线数据监督训练，MSE）估计 12 个关节的力矩保持率，低通滤波后低于 0.7 判为故障；
  - 再用基于关节跟踪误差的自适应律（式 (3c)）在线修正 η，送进 WBC 的动力学约束做补偿。
- **支撑多边形 / 故障前**：没有（非 RL，没有奖励）。
- **最多同时坏几个**：2（"single-joint and double-joint failures"，Case 3、4）。
- **其他设置**：Unitree A1 + 一个人形；Gazebo、legged_control；GRU 隐层 256，100 epoch，批 32，lr 1e−4（表 I）。
- **和我们的不同（一行）**：模型控制、部分力矩、最多 2 个关节、重点在检测和补偿；我们是学习策略、完全失去力矩、1–4 个含轮。

### 4.4 Lee 等（Lee, Tsagarakis, Ott, Lee，IEEE RA-L 7(2):1486–1493, 2022）"A Generalized Index for Fault-Tolerant Control in Operational Space Under Free-Swinging Actuation Failure"

- **对象**：不是腿足，是 COMAN+ 人形的 7 自由度左臂（固定在台架上，p.1489 §IV-A）。
- **故障模型**：自由摆动（失去力矩）。p.1490 "the torque-controlled actuator at the corresponding joint is commanded by a zero reference torque"。实验里是单个关节（肩横滚 q_2）；公式允许多个"预期故障关节"（选择矩阵 S̆）。
- **什么时候坏**：突然坏，然后恢复。实验一：t = 0.5 s 坏、3.5 s 恢复（p.1490）；对比实验：t = 6 s 坏、20 s 后恢复（p.1491）。
- **方法**：
  - 提出广义故障敏感度 GFS（p.1488 式 (13)），表示"预期故障关节失去力矩后，在操作空间里引起的加速度扰动"，包含重力、科氏力和参考加速度项；
  - **在故障之前**就用冗余自运动、在零空间里做梯度下降最小化 GFS（式 (16)(18)）。
- **故障前姿态**：**这是方法的核心**。p.1488 "to protect vulnerable joints even prior to the failure"；p.1489 "Anticipating failure at joints, the robot optimally reconfigures the arm posture by self-motion minimizing the GFS measure"；表 I：优化后预期故障关节的力矩从 4.98 → 0.61 Nm、−1.91 → −0.23 Nm。没有支撑多边形（机械臂）。
- **最多同时坏几个**：实验 1 个。
- **和我们的不同（一行）**：固定基座机械臂、解析指标加梯度、预期故障关节由设计者指定；我们是浮动基座、有接触和摔倒、学习得到、任意执行器。

---

## 5. 对我们现有结论或在跑实验有影响的发现（按紧急程度）

1. **【在跑，最急】RJM（§7.37 (70)）不是"照原文"的任何一列。**
   - 它 = +Masking + 原文课程（原文只有"Ours"列有课程，而 Ours 还有估计器）+ 特权 critic（原文未给出，我们自填）。
   - 结果出来后不能写成"Kim 等 RJM 照原文"。要么照实改名报告；要么补跑真 +Masking（无课程，critic = actor 观测）或真 Ours（H = 30 的老师 / 学生估计器 + 课程）。
   - 掩码本身（单个腿关节、力矩 0 + 动作 0、先掩码后 step）与原文一致。§7.37 担心的"动作置 0 是隐含线索"在原文算法 1 里同样存在，不是我们多给的。
2. **【在跑】RJM 的其他歧义要写进结果**：
   - 最后阶段"正常"占 1/13 还是 1/4，取决于 s_kp 是一类还是 4 个场景，原文没说；
   - 场景是每次迭代重新分配（算法 1 字面），还是每回合开始；
   - R_avg 原文是每次迭代对全体环境平均，三个阈值可以不同；
   - 原文观测含步态指令 c_t、触地 f_t，没有角速度；正常回合的奖励有三个步态项。
   - 另外：预冒烟 3 阶时"不坏"比例 0.098，按逐关节等分应为 1/13 ≈ 0.077。差 0.02，按 1024 只的抽样误差（约 0.008）偏大，建议看一眼抽样代码（可能是升阶前已分配的回合还没换完，未核实）。
3. **【影响 novelty 判断】Matsuura & Sato 2026 分析了故障前步态。**
   - `novelty_check_anticipatory_posture_2026-12-10.CN.md` §8.3"更可能没有分析故障前姿态"的判断要改。
   - 他们（学习型、Go2、行走中途单关节自由摆动、12 个关节任一）报告了：带故障训练后，坏前变成拖步、后腿轻接触、前腿承重，并解释为 "an optimized strategy to prepare for sudden failures"；还和不带故障训练的 Stage 1 比了健康期的足迹、足端力，以及约 8 % 的力矩代价。
   - 所以该文档 §6.2 第 3 条"没有找到对比带故障 / 不带故障训练策略在健康期姿态差别的工作"**不再成立**。§6.4 的安全写法要加引 Matsuura & Sato 2026。
   - 仍然站得住的差别：
     - 他们没有因果检验（我们有 SWAP）；
     - 没有按坏时相位或姿态扫描存活；
     - 没有"有意"塑造健康期姿态；
     - 单关节、无轮。
4. **【影响 novelty 判断】Matsuura 的 Stage 3–4 是"只针对弱关节加练"的课程。**
   - 这和我们"只在弱坏法集合上早期指导"的思路相近：都是先找出弱的故障集再加练。
   - 区别：他们只改采样（相当于我们的 TCHj），我们是加老师模仿项。这要写进 `novelty_check_group_teachers_2026-12-10.CN.md` 的已有工作里。
5. **【C1 / C1b 的解读】Parkour IJRR 原文明说 "Done naively, the performance of the policy steadily degrades once the RL loss is applied"。**
   - C1 / C1b 微调后下降，正是这种情形。
   - 我们微调用的是标准 PPO 超参（不保守），预热时也没调 critic 超参，长度也远短于原文图 6 / 7 的 5000–10000 次。所以 C1 / C1b 只能写成"按原文结构、数值自定的版本"，不能写成"Parkour 方法在我们任务上不行"。
   - IJRR 版没有补上任何缺的数值。
6. **【写作】FT-Net 已有"支撑多边形距离"奖励（全程生效），Lee 2022 已有"故障前姿态优化"（机械臂）。** 两者都已在 novelty 文档或引用里，本次只是用原文核实了：
   - FT-Net 的支撑多边形项不专门针对故障前；
   - Lee 2022 的故障关节由设计者指定。
7. **【参照】FT-CPG 里第三方复现的 RJM**，在单腿 1–3 个关节坏时存活率 96.75–100 %。将来解读我们 RJM 在 B2 多故障上的结果时可作参照；但设置不同（单腿内、Go1、平地起伏 ±4 cm），不能直接比。
