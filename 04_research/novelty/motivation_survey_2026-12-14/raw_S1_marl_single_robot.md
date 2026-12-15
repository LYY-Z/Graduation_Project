# S1 原始材料：把单个机器人的腿/关节当作多个智能体的强化学习（2026-12-14）

检索员：S1。只记事实，不给方向建议，不判断新颖性。
引文全部从我本人打开的页面/PDF 中逐字摘出（英文原文）；凡是只读到摘要的标注「ABSTRACT ONLY」。
"全文"指我取得了 arXiv HTML / PDF / 出版社开放全文并用关键词定位后通读了相关章节（引言、方法、实验、结论），不保证逐字通读全文每一段。
arXiv HTML 转文本时数学公式和部分表格数字会丢失；凡涉及数字的，若来自 PDF 会注明。

对照对象（来自 00_main.CN.md §1）：
- P1：一个腿网络每步调用 4 次，每次输入"完整观测换到该腿视角（重排+左右取反）+ 前/后 1 位"，输出该腿 4 个执行器指令；四腿共享参数；单智能体 PPO。
- P2：轮腿四足 16 执行器，行驶途中任意 1–4 个执行器突然失去力矩（2516 种组合）。
- M1：组合爆炸，普通网络把每种组合当作互不相干，每种都练不够。
- M2：训练效率，同等训练量下效果更好（一条腿学到的其余腿直接可用）。

标签含义：方法重合 = 是（腿/肢体为智能体 + 参数共享 + 各智能体看全局/变换后的全局观测）/ 部分（只满足其中一部分）/ 否。

---

## 0. 结果总览（按与 P1 方法的接近程度排序）

| # | 论文 | 平台 | 智能体 / 共享 / 每个智能体看到什么 | 故障 | 方法重合 | M1 | M2 | 问题重合 | 阅读 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Yan et al., ICRA 2024 (MASA), arXiv 2306.16316 | Humanoid、A1、Ant、TriFinger（仿真+TriFinger 实机离线） | 按对称部位分智能体；**策略参数共享**；**每个智能体输入"整机观测经对称变换到本智能体坐标系"** | 无 | **是** | 无 | **是** | 否 | 全文 |
| 2 | MASQ, arXiv 2408.13759 | Go2 | 每条腿一个智能体；**4 腿共享一个 actor**；本腿电机 + 共享量（IMU、指令、步态相位）+ 腿 ID；全局 critic；MAPPO | 无 | **是/部分**（观测是否全局见卡片） | 无 | 是 | 否 | 全文 |
| 3 | Wu et al., PLoS ONE 2026 | 低成本舵机四足（实机） | 每条腿一个智能体；**4 腿共享一个 actor**；局部观测 + 共享协调信号；CTDE + PPO；CPG 残差 | 无 | 部分 | 无 | 无（动机是低成本部署） | 否 | 全文(PDF) |
| 4 | Sartoretti et al., IEEE T-RO 2019, arXiv 1901.08537 | 蛇形、六足（实机在线训练） | 每条腿一个 A3C worker，**共用同一策略**；每腿只看本腿 | 无实验（只在讨论中设想"腿失效"） | 部分 | 无 | **是** | 否 | 全文 |
| 5 | COMPOSER, ICRA 2024, arXiv 2310.00871 | 蛇形（仿真） | 每节关节一个智能体；**参数共享**；局部观测 + 自注意力通信；MAPPO | **有**：1–2 个模块动作置零（训练时无故障，测试注入） | 部分 | 无 | 是（假设 1） | 部分 | 全文 |
| 6 | MASH, arXiv 2508.10423 | 人形 BanXing | 每条肢体一个智能体；**两腿共享一个 actor、两臂共享一个 actor**；MAPPO | 无 | 部分 | 无 | 是 | 否 | 全文 |
| 7 | Whitman et al., IEEE T-RO 2021（据 S2 元数据）, arXiv 2105.10049 | 模块化机器人（腿/轮模块） | 同类模块共享网络（"all legs on a hexapod share the same network parameters"）；GNN 消息传递；基于模型的 RL | 无（但处理"未见过的构型"） | 部分 | **类似**（构型组合爆炸） | 弱 | 否 | 全文（关键词定位） |
| 8 | Schilling et al., IROS 2020, arXiv 2005.11164 | PhantomX 六足（仿真） | 每条腿一个**独立**网络（不共享）；本腿+相邻两腿+机体姿态 | 无 | 部分 | 无 | **是** | 否 | 全文 |
| 9 | Schilling et al., Neural Networks 2021 | 四足仿真（Ant 改） | 8 种分散程度；4 腿时为**4 个独立策略**（代码核实） | 无 | 部分 | 无 | 是 | 否 | ABSTRACT ONLY + 代码 |
| 10 | Findik et al., IEEE UR 2024, arXiv 2407.19128 | MaMuJoCo-Ant（4 腿×2 关节） | 每条腿一个智能体，各自 Q-functional；关系网络 | **有**：训练收敛后一条腿不能动，继续训练恢复 | 部分 | 无 | 无 | 部分 | 全文 |
| 11 | Findik et al., IEEE CDC 2024, arXiv 2407.19144 | 网格世界 + MaMuJoCo-Ant | 同上 | 同上 | 部分 | 无 | 无 | 部分 | 全文 |
| 12 | Zhao et al., arXiv 2309.14792 (v1 "Less Is More…", v4 2025 改名) | 移动机械臂（Husky+Panda，实机） | 底盘、机械臂两个智能体；局部观测 MARL vs 全局 MARL vs SARL | **有**：机械臂智能体整体失效（只测试） | 部分 | 无 | 无 | 部分 | 全文 |
| 13 | Tao et al., ICRA 2023, arXiv 2210.05767 | Shadow 手（仿真） | 每根手指+手腕一个智能体，各自 actor/critic；actor 看邻居动作 | **有**：禁用一个智能体（只测试） | 部分 | 无 | 无（只求"与单策略相当"） | 部分 | 全文(PDF) |
| 14 | DEMOS, IEEE RA-L 2023, arXiv 2306.17411 | 四足、人形、带臂四足 | 自动划分电机组；作者明确说**不能参数共享** | **有**：单电机噪声/卡死（只测试） | 部分 | 无 | 无 | 部分 | 全文 |
| 15 | Khan et al., Machines 2024 (MDPI) | Pegasus 轮腿四足（实机） | 每条腿一个智能体，**各自专用 actor/critic**；MATD3 | 无 | 部分 | 无 | 无 | 否（轮腿但无故障） | 全文 |
| 16 | Wang et al., Robotics (MDPI) 2024 | 四足仿真 | 每条腿一个智能体 + RMP | 无（三/二/单腿行走是任务，不是故障） | 部分 | 无 | 弱 | 否 | 全文（关键词定位） |
| 17 | Fu et al., CoRL 2024 (PMLR v270), Hybrid-MASAC | 六足（梅花桩，实机） | 每条腿一个智能体，各自策略参数 ϕ_i；规划层（步态/质心/落脚点） | 无 | 部分 | **类似**（落脚点组合随腿数指数增长） | 无 | 否 | 全文(PDF) |
| 18 | H2MARL, arXiv 2611.06523 | 人形 | 每个关节自由度一个异构智能体；**不共享参数**（HAPPO） | 无 | 部分 | 无 | 无 | 否 | 全文（关键词定位） |
| 19 | Lee et al., arXiv 2507.04140（RA-L 2025，据他文引用） | 人形 | 手臂、腿两个智能体，各自 actor-critic | 无 | 部分 | 无 | 弱 | 否 | 全文（关键词定位） |
| 20 | FACMAC / MaMuJoCo, NeurIPS 2021, arXiv 2003.06709 | MuJoCo 机器人拆成多智能体 | 基准环境定义；FACMAC 中智能体共享 actor | 无实验，但给出了"抗单点故障"的设计理由 | 部分 | 无 | 无 | 否 | 全文（§4） |
| 21 | Empirical robustness study, NeurIPS 2025, arXiv 2510.11824 | MPE/SMAC/MaMuJoCo 等 | 研究参数共享等超参对鲁棒性的影响 | 有（单智能体噪声/扰动等 13 类不确定性） | 否（非方法论文） | 无 | 相关陈述（见卡片） | 否 | 全文（关键词定位） |
| 22 | Leottau et al., Artificial Intelligence 2018 | SCARA、人形足球带球等 | 每个动作维度一个独立学习者 | 无 | 部分 | 类似措辞（动作空间组合爆炸） | 是 | 否 | 全文(作者稿 PDF，前部) |
| — | 其他只读到摘要 / 外围：BioRob 2020 六足、WRC SARA 2024 六足 QPLEX、LOD 2022 四足分层分散、Hakoda Frontiers 2026、FlyCNS、IJCAS 2025 等 | 见 §2 | | | | | | | |

**事实性小结（仅限 S1 检索范围，不作判断）：**
- 在打开全文的论文里，没有一篇同时满足"腿/肢体为智能体 + 参数共享 + 执行器故障"。最接近的组合是 COMPOSER（蛇形、共享参数、测试时 1–2 个模块动作置零，训练时无故障）。
- 给出 M2 类动机（学得更快、数据效率更高、缩小搜索空间）的有：MASA(Yan 2024)、MASQ、MASH、Sartoretti 2019、Schilling 2020/2021、COMPOSER、Leottau 2018。
- 给出"组合爆炸"类措辞的有：Whitman 2021（模块化构型数量）、Fu 2024（落脚点组合随腿数指数增长）、Leottau 2018（多维动作空间）。**没有一篇把"故障组合数量"作为动机**。
- 把腿/关节当智能体并测故障的（Findik×2、Zhao、Tao、DEMOS、COMPOSER），故障都是 1 个（COMPOSER 最多 2 个）；Findik 是故障后继续训练恢复，其余是只在测试时注入；均不是轮腿。

---

## 1. 逐篇卡片（方法重合 = 是/部分）

### 1.1 Yan, Zhang, Zhang, Boedecker, Burgard — "Learning Continuous Control with Geometric Regularity from Robot Intrinsic Symmetry"
- 标识：arXiv 2306.16316（v2, 2024-03-18）；DOI 10.1109/ICRA57147.2024.10610949；https://arxiv.org/abs/2306.16316 ；ICRA 2024（arXiv 注释 "accepted by ICRA 2024"）。
- 平台：Isaac Gym：Humanoid Tightrope / Humanoid Dribbling（21 电机）、A1 Beam（12 电机）、TriFinger Lift、Ant Acrobatic；离线 RL 部分用 TriFinger 实机数据集与实机集群评测。
- 方法（III-B、III-C）：按机器人对称结构把整机分成若干对称部件，每个部件一个智能体（附录 Table III：A1 的 "limb joints" 为 2，即左右两个智能体；Ant 为 4）。
  - 每个智能体的输入是**整机观测经该智能体的对称变换得到的观测**："For each agent , there is a unique transformation function to obtain its own observation"；"The basic idea of the transformation of agent is to rotate the whole environment so that its local coordinate system overlaps with the global system. As a result of the rotation, coordinate-system-irrelevant quantities of the three fingers shift circularly, and other variant values are changed by the rotation transformation." 反射对称："The only difference is that the local coordinate systems are reflected to overlap with the global system instead of being rotated."
  - 共享："The policy network parameters are shared among agents." critic："The input first goes through the shared feature learning layers in the value network. Then the latent features are merged by a set operator mean."
  - 算法："we adopt the multi-agent version of Proximal Policy Optimization (PPO) [16] methods"；另做 BC、IQL 离线版本。
  - 中心部件（躯干）动作："The central joints are controlled by the mean action over all agents’ output".
- 作者动机（Introduction）：
  - "However, controlling robots with a large number of degrees of freedom becomes increasingly difficult as the observation and action space grows exponentially."
  - "To bridge the research gap, we propose to reformulate the control problems using a Multi-Agent Reinforcement Learning (MARL) framework to better leverage the symmetry structures."
  - "Additionally, we establish a connection between our proposed geometric prior and the important concept of “Parameter Sharing” in MARL, which drastically reduces the optimization space and speeds up the learning process."
  - III 节："Instead of learning a single-agent policy to control the whole robot, which will lead to a large observation-action space that is difficult to optimize, we introduce multiple agents that are responsible for each individual component of the robot inspired by MARL."
- 问题与挑战："Training neural networks on high-dimensional data is known to be challenging due to the curse of dimensionality [5]."；"in the realm of robot learning research, the potential benefits of exploiting symmetry structures present in environments, such as reflectional and rotational symmetry, remain largely unexplored."；关于 MaMuJoCo："its irregular partitioning makes it hard for multi-agent methods to compete with the single-agent methods."
- 参数共享的前提（III-C）："Successful parameter sharing relies on the presence of homogeneous agents as a vital requirement. In other words, agents should execute the same action if they are given the same observation. For our method, this is realized by the symmetry transformation."
- 故障：无。
- 样本效率 / 跨肢体迁移的说法：
  - "The experimental results demonstrate that our method significantly improves the performance and data efficiency of robot control learning tasks."
  - "Utilizing symmetry data structure alone (SASA) can gradually learn to solve a few tasks but with apparently lower data efficiency. Because the optimization space is not reduced and thus larger than that of MASA method."
  - "The multi-agent structure itself (MA) cannot guarantee meaningful results at all, which follows the criticism of naively sharing parameters among non-homogeneous agents [22]."（MA 基线 = 共享参数 + one-hot ID，但不做对称变换）
  - 离线实机："Assuming different robots are in the dataset, a MASA agent learns the experience from fingers due to the shared policy."
- 与整体网络同等预算对比：有。基线 SA（单智能体整机策略）"The state space is kept the same as MASA’s for a fair comparison."；附录 "The hyperparameters of all baselines are consistent for a fair comparison."；学习曲线横轴为环境步数，5 个种子。结果："The proposed method MASA significantly outperforms other baselines across all 5 tasks."（数值在图中，HTML 未提供）
- 代码：读到的正文中未见代码链接。
- 阅读：FULL TEXT（arXiv HTML v2）。
- 标签：
  - 方法重合：**是**。依据：整机观测经对称变换到各智能体坐标系 + 共享策略参数（见上引文）。差异（事实）：A1 是左右 2 个智能体而非 4 条腿；无"前/后标志"；用多智能体版 PPO；中心关节取均值。
  - M1：no statement found（只有"observation and action space grows exponentially"，指维度，不指故障组合）。
  - M2：**是**。"drastically reduces the optimization space and speeds up the learning process"；"significantly improves the performance and data efficiency"。
  - 问题重合：否（无故障）。

### 1.2 Liu, Guo, Lin, Ma, Zhu, Li — "MASQ: Multi-Agent Reinforcement Learning for Single Quadruped Robot Locomotion"
- 标识：arXiv 2408.13759（v2, 2024-10-17）；https://arxiv.org/abs/2408.13759 ；arXiv 页面无会议/期刊信息。
- 平台：Unitree Go2，Isaac Gym 仿真 + 实机。
- 方法（IV-B、IV-C）：
  - "In the context of a quadruped robot, we consider each leg as an individual agent. All four agents share a standard actor-network."
  - 共享理由："Using a shared-parameter network instead of four separate actor networks helps reduce computational load and better fits the nature of a quadruped robot. Unlike typical multi-agent environments, such as StarCraft [14], where each soldier is an independent agent, the quadruped robot is a single entity with four legs symmetrically positioned around the body’s center. Therefore, a shared-parameter actor-network is more suitable for this scenario."
  - 观测（原文两处写法不同，照录）："The shared actor network takes a concatenated observation from four agents, each with 35 dimensions, including motor positions , motor speeds , previous actions and , a gait sequencing director , projected gravity , command values , body speeds , and a one-hot encoding . The total input for the actor network is (35x4)."；另一处："Each motor’s position, velocity, and torque are observable, so we use these details as the independent observations for each agent. Additionally, to enhance the coordination among the agents, we augment each independent observation with shared observations, including speed and gravity projections calculated from inertial measurement unit (IMU) data, temporal director, and agent identifier (ID)."
  - critic："the critic network uses global observations and has a 73-dimensional input"；MAPPO，CTDE。
  - 没有左右镜像/坐标变换的描述（读到的部分中未见）。
- 作者动机（Abstract / Introduction）：
  - "Many existing methods use single-agent reinforcement learning for an individual robot or MARL for the cooperative task in multi-robot systems. Unlike existing methods, this paper proposes using MARL for the locomotion of a single quadruped robot."
  - "However, single-agent algorithms may have limitations in managing coordination in specific problems."
  - "this paper proposes using MARL for the locomotion of a single quadruped robot to enhance cooperation between its four legs, thereby enabling it to navigate complex terrains and perform intricate tasks. By proposing cooperative MARL, where each leg acts as an agent, the quadruped robot can better coordinate its movements. This collaborative learning structure … allows the robot to share experiences."
  - Related work II-A："yet challenges remain in using robot symmetry through single-agent methods, indicating that algorithmic research on this aspect is still underdeveloped."
- 问题与挑战：同上（单智能体算法协调能力受限）；没有单独的挑战段。
- 故障：无。鲁棒性测试是外力（踩、侧踢）："we conduct external disturbance tests on the robot."
- 效率说法：贡献 "Experimental results show that the proposed method enhances performance in executing gaits, improves training efficiency and robustness, and achieves better final performance"；仿真 "Reward curves in Fig. 6 show that the proposed method achieves faster convergence and better final performance compared to the PPO baseline."
- 与整体网络对比：对比 "PPO student-teacher baseline"，"Experimental results are presented as the mean of rewards over five tests"；是否同等训练量原文未写明；只有曲线，无数值。
- 代码：未见。
- 阅读：FULL TEXT（arXiv HTML v2）。
- 标签：方法重合 **是/部分**（4 腿共享 actor + 腿 ID + 共享全局量；是否把其他腿状态也输入给每个智能体，原文两处表述不一致；无视角变换）；M1 no statement found；M2 **是**（"improves training efficiency"，"faster convergence"）；问题重合 否。

### 1.3 Wu, Zhang, Wang — "A unified CPG-based and multi-agent control framework for low-cost quadruped robots"
- 标识：DOI 10.1371/journal.pone.0356505；PLoS ONE 21(8): e0356505, 2026-08-25；全文 PDF https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0356505&type=printable 。
- 平台：低成本舵机四足（每腿髋、膝），Isaac Sim 训练（32 并行环境），实机测试。
- 方法：CPG 生成名义步态，每条腿一个智能体输出残差与步频/抬腿高度建议；"we use centralized training with decentralized execution and shared actor parameters across all agents. During training, each agent has access to a global state for value estimation, whereas at execution time each agent acts from its local observation augmented with a compact shared coordination signal."；"one 39,560-parameter actor shared by all legs"，23 维局部观测，4 维残差动作；"At each policy update, the same shared actor is evaluated once for each of the LF, RF, LH, and RH leg agents."
- 作者动机（Introduction）："Motivated by this perspective, we formulate the present controller as a leg-level multi-agent system: each leg is treated as an agent with its own local state, local residual action, and shared coordination objective, while a shared policy architecture and global state bus maintain coherence across the four agents. Such a formulation is particularly appealing for low-cost quadrupeds because it preserves modularity, improves tolerance to sensing or actuation variation across legs, and supports hardware abstraction without redesigning the full locomotion stack."；共享 actor 的理由（部署）："Second, all four legs reuse one shared actor, avoiding four independently stored policies."
- 问题与挑战（Abstract）："achieving robust locomotion on low-cost platforms remains challenging because of constraints in stability, adaptability, sensing quality, and onboard computation."
- 故障：无。
- 效率 / 迁移说法：no statement found（动机是部署成本）。
- 与整体网络对比：有 "RL-only: this baseline uses a single centralized PPO actor that maps the global state to an 8-dimensional joint command correction. It uses the same reward and training randomization, but removes the leg-level agent decomposition, the shared coordination message, and the CPG gait prior."；训练步数是否相同未见写明。作者自述："the present data do not fully isolate the coordination regulari[zation]…"（原文此处被截断于该句）。
- 代码：作者声明 https://github.com/likaiwu439-prog/plos-data （未打开）。
- 阅读：FULL TEXT（PDF，关键词定位通读方法与对比部分）。
- 标签：方法重合 部分（共享 actor，但局部观测）；M1 no statement found；M2 no statement found；问题重合 否。

### 1.4 Sartoretti, Paivine, Shi, Wu, Choset — "Distributed Learning of Decentralized Control Policies for Articulated Mobile Robots"
- 标识：arXiv 1901.08537（v2）；DOI 10.1109/TRO.2019.2922493（IEEE T-RO 2019）。
- 平台：蛇形机器人（离线训练）、六足（**直接在实机上在线训练**）。
- 方法：A3C 中每个 worker 对应机器人的一个部分，所有 worker 实现并更新同一个共享策略："a single articulated robot can be separated into independent portions, each controlled by a trained agent learning – and ultimately implementing – a common policy in a decentralized manner."；六足："we consider a hexapod robot whose legs are controlled by an agent each"。每条腿的状态只有本腿信息（IV-B1）："The state for each agent (i.e., leg) contains raw information from the sensors of each module of the associated leg, plus a higher-level kinematic information about the overall vertical position error of the same leg."
- 作者动机：
  - II-A："These approaches usually train an agent to select actions that will simultaneously affect all the degrees of freedom of the robot, most likely sampled from a large-dimensional action space. Therefore, these approaches usually require a large amount of experiences to converge to good/near-optimal policies."
  - II-A："Some works have focused on learning homogeneous decentralized controllers – i.e., a common policy is enacted in the different portions of the robot based on local feedback – for locomotion [17, 18, 19], but have only considered single-agent learning approaches … In either case, however, these approaches did not take advantage of running multiple learning agents to speed up training"
  - Abstract："the decentralized policy can be trained with high sample efficiency."
- 问题与挑战（Introduction）："first, since different agents share the same experiences on a single robot, the learning task can be destabilized by the resulting, highly-correlated learning gradients being pushed to the global neural network."；"Second, an agent’s actions may affect the other agents’ states during learning, and rewards need to be adapted to truly reflect each agent’s contribution to the robot’s state."
- 故障：无实验。讨论/结论中设想："Once trained, the distributed policy is not limited to a specific number of limbs, and can scale/generalize to a different robot morphology, such as a quadruped or a hexapod where a leg has failed."；"We envision that this natural scalability could benefit an autonomous legged robot experiencing joint/limb failures in the field, by allowing the other joints/limbs to keep the robot operational." 去掉中间两腿变四足只做了静态稳定："This results in static stabilization of the quadruped, but would not allow stable locomotion, for which a new CPG would likely need to be devised".
- 效率 / 与集中式对比（V 讨论）："However, due to the inherent difficulty of the task, primarily as a result of the immense action space (729 actions), standard approaches using a centralized controller simply cannot train the agent fast enough. This is shown in Figure 8, where even after 500 episodes–corresponding to more than three hours of real world training–the centralized policy had not shown any signs of improvement)."；"By breaking the state-action space into small regions in which each single agent of the shared environment can learn, we leverage the task homogeneity to distribute the learning, decreasing the total training time and increasing performance."
- 代码：未见。
- 阅读：FULL TEXT（arXiv HTML v2）。
- 标签：方法重合 部分（每腿一个智能体 + 共同策略；只看本腿，不是全局观测；动作是离散 CPG 参数调整）；M1 no statement found（只有动作空间大小 729）；M2 **是**（见上引文）；问题重合 否（失效只是设想）。

### 1.5 Ji, … — COMPOSER: "Scalable and Robust Modular Policies for Snake Robots"
- 标识：arXiv 2310.00871；DOI 10.1109/ICRA57147.2024.10611040（ICRA 2024，据 OpenAlex）。（作者名未在本卡中核对，标识以 arXiv 号为准。）
- 平台：蛇形机器人仿真，5 个任务（目标到达、推箱、爬墙、成形、穿管）。
- 方法："we consider the snake robot as a modular robot and formulate the control of the snake robot as a cooperative Multi-Agent Reinforcement Learning (MARL) problem. Each segment of the snake robot functions as an individual agent."；"each agent shares an identical observation space and action space. Local observation for agent … At each time step, agent executes action sampled from a distribution generated by policy , which is parameterized by and shared by all agents."；"is optimized with the experiences of all agents simultaneously."；自注意力做模块间通信；MAPPO 框架训练；高层"想象策略"给额外奖励。
- 作者动机（Introduction）："learning an optimal policy in the presence of a high-dimensional space in snake robots can be costly [10]. Training a centralized policy, which requires exploring a high-dimensional space that grows exponentially with the snake robot DOF, can be highly inefficient."；"Modularity also gives snake robots hardware redundancy compared with traditional robots, which adds to system-level robustness against hardware failures … However, the presence of hardware redundancy becomes futile without an effective control policy to achieve policy-level robustness in snake robots."；实验假设："First, compared to centralized policies, the modular policy employed by COMPOSER can improve learning efficiency. Second, the modular policy used by COMPOSER provides policy-level robustness against individual actuator malfunction. Third, by using modular policy, COMPOSER generalizes better to snake robots with different numbers of joints."
- 问题与挑战："Snake robots, as continuum robots, possess a high-dimensional Degree of Freedom (DOF) … This high-dimensional DOF complicates the system’s kinematics and dynamics, posing a significant challenge to robot control."
- 故障：Table II "0 fault / 1 fault action / 2 fault action / 1 fault observation"，8 智能体目标到达任务；"In the case of action corruption, faulty agents are assigned actions with a value of zero."；"At the beginning of each episode, faulty agents are randomly selected based on the specified faulty probability"；**策略在正常机器人上训练，测试时注入**："the performance of different policies trained on a normally functioning snake robot for Goal Reaching when tested in scenarios involving partial hardware failures."；对比 PPO（整体）与 MAPPO："COMPOSER demonstrates greater fault tolerance … when compared to PPO and MAPPO"。（表中数值 HTML 未提供。）
- 效率说法："Monolithic trained PPO shows clear defects indicating the difficulties inherent in exploring a high-dimensional action space for snake robots. This observation validates the effectiveness of modular policy to tackle this high-dimensional challenge with decentralized control."
- 与整体网络同等预算：学习曲线对比（3 种子）；是否同等步数未写明。
- 代码：未见；项目页 https://sites.google.com/view/composer-snake/ 。
- 阅读：FULL TEXT（arXiv HTML）。
- 标签：方法重合 部分（共享参数 + 局部观测 + 注意力通信；蛇形同质关节，无视角变换）；M1 no statement found；M2 是（"can improve learning efficiency"）；问题重合 部分（执行器动作置零 1–2 个，测试时注入；非腿式、非运动中途、训练时无故障）。

### 1.6 Liu, Guo, et al. — "MASH: Cooperative-Heterogeneous Multi-Agent Reinforcement Learning for Single Humanoid Robot Locomotion"
- 标识：arXiv 2508.10423（2025-08-14），无会议信息。与 MASQ 同一通讯作者。
- 平台：BanXing 人形，Isaac Gym → MuJoCo → 实机。
- 方法："We model each leg and arm as an independent agent for the humanoid robot system while employing a shared-parameter actor-network across two limbs and two arms, respectively (that is, two arms share one shared-parameter actor-network, while two legs share another)."；每腿 32 维观测含 "a one-hot encoding for each agent"，"resulting in a total input dimension of (32 × 2) for the actor network"；全局 critic 含特权信息；MAPPO。
- 共享理由："(1) it significantly reduces computational overhead compared to maintaining separate networks for each limb, and (2) it properly captures the inherent symmetry and coordinated nature between the left and right limbs of a humanoid robot during locomotion."
- 作者动机（Introduction）："When applying deep RL to single-humanoid robot locomotion, the predominant method employs single-agent deep RL algorithms [19, 20]. However, these methods may exhibit limitations in addressing coordination challenges inherent in complex robotic systems."；"MASH enables more efficient coordination learning than conventional single-agent RL by treating each limb (arms and legs) as an independent agent with distinct action spaces."
- 问题与挑战："Phased training may lead to insufficient coordination between upper-body and lower-body policies, limiting whole-body synergy."；"obtaining high-quality humanoid motion data faces significant challenges, including high collection costs, low efficiency, and complex post-processing requirements."
- 故障：无。
- 效率说法：贡献 "improves training efficiency and sample complexity"；"MASH achieves a noticeably faster increase in reward during the early training phase, indicating accelerated learning efficiency."
- 与整体网络同等预算：有，"we compare it with the conventional single-agent PPO algorithm, training both for 3000 episodes"。PDF Table II 收敛迭代数：MASH 双足 ~1306、摆臂 ~1017；单智能体 PPO ~1661、~1238（图 4 中单智能体双足标注为 ~1611，与表不一致，照录）。
- 代码：未见。
- 阅读：FULL TEXT（HTML + PDF 表格）。
- 标签：方法重合 部分（同类肢体共享 actor + ID；观测含共享躯干量；无视角变换）；M1 no statement found；M2 是；问题重合 否。

### 1.7 Whitman, Travers, Choset — "Learning Modular Robot Control Policies"
- 标识：arXiv 2105.10049（v2, 2021-11）；Semantic Scholar 元数据列为 IEEE Transactions on Robotics（未在出版社页核对）。
- 平台：腿模块、转向轮模块组成的模块化机器人（仿真 + 实机）。
- 方法：设计图 → 同构的策略图（GNN）；"modules of the same type share knowledge via shared parameters (e.g., all legs on a hexapod share the same network parameters)"；"a hexapod uses one network six times for its six legs, whereas a leg-wheel hybrid uses that same leg module network for all of its legs"；基于模型的 RL（模型学习 + 轨迹优化）。
- 作者动机（Introduction）："Even with a small set of modules, there is a combinatorial exponential explosion in the number of specialized robot designs that can be generated from that set … Each of these many designs needs a control policy to coordinate motion among its constituent modules."；Abstract："One could craft a policy from scratch for each new design, but such an approach is not scalable, especially given the large number of designs that can be generated from even a small set of modules."；"even within any one robot, the location of the module impacts its desired behavior, e.g. a leg should function differently when used as a front or rear limb."
- 故障：无。组合泛化实验："The policy and model GNNs were trained on a set of 12 designs … if we allow the designs to be asymmetric, there are an additional 132 possible designs, not seen during training. The policy can automatically be applied to each of the 132 asymmetric designs."
- 与其他共享方式对比：§5.8 对比 "hardware-conditioned MLP" 与 "shared trunk MLP"；"We find that this graph-based approach to parameter sharing results in more effective behaviors than non-graph counterparts."
- 阅读：FULL TEXT（HTML，关键词定位读了引言、§3、§5.7–5.8）。
- 标签：方法重合 部分（同类腿共享网络；GNN 消息传递而非"全局观测换视角"；基于模型的 RL）；M1 **类似**——组合爆炸动机，但对象是"构型/设计"，不是故障组合（"combinatorial exponential explosion in the number of specialized robot designs"）；M2 弱（"with an eye towards mitigating computational complexity"）；问题重合 否。

### 1.8 Schilling, Konen, Ohl, Korthals — "Decentralized Deep Reinforcement Learning for a Distributed and Adaptive Locomotion Controller of a Hexapod Robot"
- 标识：arXiv 2005.11164；DOI 10.1109/IROS45743.2020.9341754（IROS 2020，据 OpenAlex）。
- 平台：PhantomX MK-II 六足，ROS2 + Gazebo 仿真。
- 方法："There is one local control module for each leg. Each controller consists of a single policy neural network"；"six such networks are used which each produce joint activations for a single leg and only receives partial sensory inputs"（PDF 图 3 说明）；输入为本腿 + 两相邻腿（含其上一步动作）+ 机体姿态；PPO。**没有参数共享**（每腿一个独立网络）。
- 作者动机（Abstract / Introduction）："Deep Reinforcement Learning approaches still appear to struggle when applied to real world robots in continuous control tasks and in particular do not appear as robust solutions that can handle uncertainties well. Therefore, there is a new interest in incorporating biological principles into such learning architectures."；"we want to introduce such a decentralized control principle into a control architecture for six-legged walking and want to analyze how learning in general and DRL … benefits from this structure"；III-C："As the centralized approach has access to all information, the input space and space of possible decisions is high dimensional. It appears more difficult to explore and find an optimal policy. In contrast, for the decentralized approach the input and output space of each of the six local control modules is lower dimensional."
- 问题与挑战："DRL tends to find narrow solutions that can be optimal only for a small and quite specific niche, instead of providing adaptive behavior"。
- 故障：无。（Related work 提到别人做过失腿："hierarchical DRL showed well suited for adjusting to severe interventions as the loss of a leg"；以及对 Cully 等的评论："this approach … was tested when loosing a single leg. While this poses a difficult problem and is a severe intervention, it is still a singular event…"）
- 与整体网络同等预算：有。两种架构各 15 种子、各 5000 epoch（PDF）："For the centralized baseline approach the mean performance was 546.70 (standard deviation 131.23). The proposed decentralized architecture consisting of six local control modules reached a performance of 657.11 (std.dev. 68.07)."；"Compared to the mean reward of the centralized approach at the end of training, the decentralized approaches reached such a level already after 2187 epochs."
- 代码：https://github.com/malteschilling/ddrl_hexapod （文中给出，未打开）。
- 阅读：FULL TEXT（HTML + PDF 数字）。
- 标签：方法重合 部分（每腿一个控制器，但不共享参数、局部观测）；M1 no statement found；M2 **是**（学得更快，见上）；问题重合 否。

### 1.9 Schilling, Melnik, Ohl, Ritter, Hammer — "Decentralized control and local information for robust and adaptive decentralized Deep Reinforcement Learning"
- 标识：DOI 10.1016/j.neunet.2021.09.017；Neural Networks 144:699–725 (2021)；开放获取（CC BY-NC-ND），但出版社 PDF 对脚本返回 403，比勒费尔德大学库页面有人机验证。**ABSTRACT ONLY**（摘要来自 OpenAlex 与 GitHub README）+ 代码。
- 平台：改装的 MuJoCo Ant 四足（"Quantruped"）。
- 方法（摘要 + 代码）：8 种架构，从完全集中到完全分散。代码 `simulation_envs/quantruped_fourDecentralizedController_environments.py` 中 `policy_names = ["policy_FL","policy_HL","policy_HR","policy_FR"]`，`return_policies` 为 4 个名字分别建策略 → **4 条腿各自独立策略，不共享参数**（我核对了代码）。
- 作者动机（摘要原文）："In contrast, the current trend of Deep Reinforcement Learning (DRL) based approaches to motor control follows a centralized paradigm using a single, holistic controller that has to untangle the whole input information space. This motivates to ask whether decentralization as seen in biological control architectures might also be beneficial for embodied sensori-motor control systems when using DRL."
- 效率说法（摘要）："Our comparison shows that learning speed is significantly enhanced in distributed architectures—while still reaching the same high performance level of centralized architectures—due to smaller search spaces and local costs providing more focused information for learning. Second, we find an increased robustness of the learning process in the decentralized cases—it is less demanding to hyperparameter selection and less prone to becoming trapped in poor local minima."
- 故障：摘要中无。
- 代码：https://github.com/malteschilling/ddrl （打开并核对了 README 与环境文件）。
- 标签：方法重合 部分（逐腿控制器，不共享）；M1 no statement found；M2 是（摘要）；问题重合 否（摘要范围内）。

### 1.10 Findik, Robinette, Jerath, Azadeh — "Relational Q-Functionals: Multi-Agent Learning to Recover from Unforeseen Robot Malfunctions in Continuous Action Domains"
- 标识：arXiv 2407.19128；arXiv 注释 "Accepted to International Conference on Ubiquitous Robots (IEEE UR 2024)"。
- 平台：MaMuJoCo-Ant（4 腿 × 2 关节，每腿一个智能体）。
- 方法：每个智能体一个 Q-functional MLP（输入为"corresponding agent’s state"）；在 Independent Q-Functionals 上加入智能体间关系网络（边权表示重要程度）。没有参数共享的描述。
- 作者动机（Abstract / Introduction）："In robotics, these methods extend beyond multi-robot scenarios to single-robot systems, where they enable coordination among different robot modules (e.g., robot legs or joints). However, current methods often struggle to quickly adapt to unforeseen failures, such as a malfunctioning robot leg, especially after the algorithm has converged to a strategy."；"The main goal of our algorithm is to expedite behavior adaptation in unexpected robot failure scenarios."
- 问题与挑战："Yet, adapting slowly to unexpected robot failures and malfunctions is a challenging problem [9]. The limitations in the adaptation capabilities of the CTDE-based methods can be attributed primarily to two factors: (i) they are not specifically built to handle such robot failures, (ii) the inherent design of these methods lacks components that enhance cooperation among agents towards a certain strategy."
- 故障：一条腿不能动，在第 30000 个训练回合后注入，此后继续训练（恢复靠再学习）："at the thirty thousandth episode of each run, we simulate a malfunction that prevents the movement of one of the ant’s legs. This malfunction is not pre-programmed into the agents’ learning process but is introduced as an unanticipated challenge."；假设已知坏的是哪条腿："our approach presupposes the existence of a detection mechanism capable of identifying both the timing of the malfunction … and the specific malfunctioning agent."；同时 1 个；不涉及未见组合泛化。结果 Table I（3 次运行）：故障后团队奖励 IQF 380.76±217.52，RQF 732.63±51.19。
- 效率说法：结论 "the proposed framework is more sample efficient (compared to its policy-based counterparts)"（指值函数方法相对策略梯度，不是指跨腿共享）。
- 与整体网络对比：无（对比的是 IQF）。
- 代码：未见。阅读：FULL TEXT。
- 标签：方法重合 部分（腿为智能体，但不共享、局部观测、值函数法）；M1 no statement found；M2 no statement found；问题重合 部分（单腿失效；故障后继续训练，不是零样本；非轮腿）。

### 1.11 Findik, Hasenfus, Azadeh — "Collaborative Adaptation for Recovery from Unforeseen Malfunctions in Discrete and Continuous MARL Domains"
- 标识：arXiv 2407.19144；arXiv 注释 "Accepted to International Conference on Decision and Control (IEEE CDC 2024)"。
- 平台：多智能体网格世界（多机器人）+ MaMuJoCo-Ant（每腿一个智能体）。
- 动机（Introduction）："In single-robot applications, multi-agent learning facilitates coordination among different system modules, exemplified by treating each joint of a robot manipulator as an individual agent within a collaborative team. In both multi-robot and single-robot systems, the collaborative behavior of the agents is particularly crucial for quickly and autonomously recovering from unexpected malfunctions, such as joint failures or battery failure that prevents the robot(s) from moving."；"Consequently, these algorithms face delays in adapting, as they need to independently discover and converge on new effective collaboration strategies without any guidance."
- 选环境的理由（IV-B）："The integration of multiple agents within a single robotic ant showcases the effectiveness of learning algorithms in enhancing robustness against single-point failures, making it well-suited for our experimental framework. In particular, for our experiments, one leg is immobilized to represent a malfunction."
- 故障：一条腿固定不动，收敛后注入并继续训练；"our study assumes that a detection mechanism is in place"。对比 IQF、MADDPG（连续域）。
- 阅读：FULL TEXT。同组 2310.12909（IROS 2023 MADGames 工作坊）是多机器人场景，不属于单机器人，不再单列。
- 标签：方法重合 部分；M1 no statement found；M2 no statement found；问题重合 部分（同 1.10）。

### 1.12 Zhao, Rantala, (Salimpour, Li,) Pajarinen, Peña-Queralta — v1 "Less Is More: Robust Robot Learning via Partially Observable Multi-Agent Reinforcement Learning" / v4 "Exploiting Local Observations for Robust Robot Learning"
- 标识：arXiv 2309.14792（v1 2023-09；v4 2025-07-31）；arXiv 页面无会议信息。v1 读 HTML，v4 读 PDF 摘要与引言。
- 平台：MPE、Pursuit（仿真）；移动机械臂 Husky 底盘 + Franka Panda（实机，Isaac Sim 训练）。
- 方法：两个智能体（底盘、机械臂）；对比 SARL（全状态）、全局观测 MARL、局部观测 MARL。"For SARL and global MARL we use a single multi-layer perceptron (MLP) with separate output heads for policies and value functions. For partial MARL, we use two separate MLPs instead."
- 理论陈述（与 P1"每个智能体看全局观测"相关的事实）：v1 IV-A："we can conclude that the policy gradient between A2C and MAA2C are mathematically equivalent under the two common assumptions"（假设：都取全状态；A2C 为对角高斯策略）；"except that in MAA2C we could use different function approximators for each action dimension while in A2C we use a shared function to output all the action dimensions."；v4 摘要："By analytically demonstrating the equivalence of single-agent reinforcement learning (SARL) and MARL under full observability, we identify observability as the critical factor distinguishing the two paradigms."
- 作者动机（v1 Introduction）："However, it is unclear which approach we should take when facing a new robot task. Although many works and algorithms exist in both the SARL and MARL realms [6], the trade-offs when both are available are still underexplored."；"Finally, the increased robustness allows the separate agents to optimize their actions when their cooperating counterparts act suboptimally, e.g., in the case of a hardware or software fault."
- 故障：机械臂智能体整体禁用（及额外初始状态扰动），只在测试时："In the second set of experiments, we disable the manipulation agent entirely. The MARL approach with global observations diverges in all experiments, which may be the result of the policy being unable to disassociate between the set of observations and the set of actions."；同时 1 个。
- 与整体网络同等预算："All three policies are trained with the same simulation setup."；"all three policies achieve satisfactory results and equivalent returns during training."
- 代码：https://github.com/TIERS/partially-observable-marl ，https://github.com/TIERS/isaac-marl-mobile-manipulation （文中给出，未打开）。
- 标签：方法重合 部分（不是腿；两个异构智能体，不共享）；M1 no statement found；M2 no statement found（结论是"性能相当"）；问题重合 部分（一个智能体整体失效，测试时注入）。

### 1.13 Tao, Zhang, Bowman, Zhang — "A Multi-Agent Approach for Adaptive Finger Cooperation in Learning-based In-Hand Manipulation"
- 标识：arXiv 2210.05767；DOI 10.1109/ICRA48891.2023.10160909（ICRA 2023）。
- 平台：Shadow 灵巧手（仿真，Gym 手内操作任务）。
- 方法：5 根手指 + 手腕各一个智能体；MAGCLA："the critic can observe all agents’ actions globally, and the actor only locally observes its neighbors’ actions"；"each agent in MAGCLA has its own actor and critic"（不共享）；SHER 同步经验回放。
- 作者动机（Abstract / Introduction）："existing deep reinforcement learning based approaches mainly focus on training a single robot-structure-specific policy through the centralized learning mechanism, lacking adaptability to changes like robot malfunction."；"As a result, the policy becomes robot-structure-specific and object-specific, lacking adaptability to changes [8], such as robot malfunction. Because the changes will affect the whole policy, leading to performance reduction or task failure."；"Multi-Agent DRL has shown high adaptability in multiple robot control tasks [9-11] because of the decentralized learning approach, which improves the system flexibility and resilience [12-14] by limiting the influence of the changes on local agents instead of the whole system."
- 故障：测试时禁用一个智能体（手指设为完全张开）："In each robot malfunction test, one agent for the multi-agent setups was manually disabled, or the corresponding finger/wrist for the one-policy setup was disabled. The malfunctioning agent was not removed; rather, it was manually set to a fully open state."
- 效率说法："The results show that SHER helps MAGCLA achieve comparable learning efficiency to a single policy"。
- 阅读：FULL TEXT（PDF）。属 S4 范围（灵巧手），因是"单个机器人的肢体当智能体 + 故障"而收录。
- 标签：方法重合 部分；M1 no statement found；M2 no statement found；问题重合 部分。

### 1.14 Guo, Jiang, Wang, et al. — DEMOS: "Decentralized Motor Skill Learning for Complex Robotic Systems"
- 标识：arXiv 2306.17411；DOI 10.1109/LRA.2023.3301274（IEEE RA-L 2023，据 OpenAlex）。
- 平台：12 电机四足、16 电机人形、带臂四足（仿真）。
- 方法：先把电机分组，加"去中心化目标"鼓励组间影响最小，再剪掉弱连接得到分散策略。
- 关于参数共享（II-B 原文）："Moreover, since different modules are not homogeneous agents (i.e. agents have different observation spaces), some important technical designs such as policy parameter sharing [22, 23] can not be adopted."
- 作者动机（Abstract / Introduction）："Since all motors are controlled in a centralized way, out-of-distribution local observations can impact global motors through the single coupled neural network policy."；"De et al. manually partitioned the robot motors into multiple groups and treated each group as a single agent [9]. … However, this manual partitioning could potentially disrupt the coordination between motor groups and sacrifice overall performance."
- 故障：单个电机噪声或卡死，测试时（四足左前腿一个电机；人形左臂一个电机）："we assume that one motor is stuck at a certain degree and cannot move."
- 阅读：FULL TEXT。
- 标签：方法重合 部分（分组智能体，不共享）；M1 no statement found；M2 no statement found；问题重合 部分（单电机故障、测试注入）。

### 1.15 Khan, Zhang, Deng, Zhang, Pan, Zhao, Shang, Li — "Multi-Agent Reinforcement Learning Tracking Control of a Bionic Wheel-Legged Quadruped"
- 标识：DOI 10.3390/machines12120902；Machines 2024, 12(12), 902；https://www.mdpi.com/2075-1702/12/12/902 。
- 平台：Pegasus 轮腿四足（每腿 4 关节 + 驱动轮，带转向踝），PyBullet 仿真 + 实机。**唯一检索到的"轮腿 + 腿为智能体"工作。**
- 方法："Each leg functions as an agent in this setup with its dedicated actor and critic network."（**不共享**）；MATD3，CTDE；"In the CTDE MATD3 critic network, each leg receives all the agent (legs) actions and observations"；actor 输入本腿观测 + 运动引导优化器输出。
- 作者动机（Introduction）："The motivation for a multi-agent-based setup is in three folds: first is to determine the possibility of such MA-RL control, second is to learn the dynamics of the torso, second is to learn the low-level dynamics of the actuators along with the links, and last, to enable a higher proportion of training done in hardware. As Pegasus is designed with identical actuators for different joints with similar link configurations for each leg, we model our RL controller with four cooperative agents, with the torso as its environment."
- 问题与挑战："The adversarial multi-agent environment can be challenging to design as quadruped is an under-actuated system where torso dynamics are the resultant actions of all the legs."；"The framework addresses the issue of designing reward functions for MA-RL agents when no straightforward agent-specific feedback is available."
- 故障：无。
- 与整体网络对比：有 SA-RL 基线；没有运动引导时，"the average reward for SA-RL and MA-RL without motion guidance was in the region of 100 with slower convergence. MA-RL convergence is significantly worse among these two"（即无引导的 MA-RL 比 SA-RL 收敛更差）。
- 阅读：FULL TEXT（MDPI HTML）。
- 标签：方法重合 部分（腿为智能体，不共享）；M1 no statement found；M2 no statement found；问题重合 否（轮腿，无故障）。

### 1.16 Wang, Sagawa, Yoshiyasu — "Learning Advanced Locomotion for Quadrupedal Robots: A Distributed Multi-Agent Reinforcement Learning Framework with Riemannian Motion Policies"
- 标识：DOI 10.3390/robotics13060086；Robotics 2024, 13(6), 86。
- 方法：每条腿一个智能体，RMP（黎曼运动策略）作为底层，RL 头选择/调节 RMP；CTDE。读到的正文中未见"参数共享"的明确表述（只有"two heads share an environment feature extractor"，指同一智能体的两个输出头）。
- 作者动机（Abstract）："While reinforcement learning has demonstrated excellent performance in this domain, it often relies on complex reward function tuning and prolonged training times, and the interpretability is not satisfactory."；"we propose a novel framework that treats each leg of a quadrupedal robot as an intelligent agent and employs multi-agent reinforcement learning to coordinate the motion of all four legs. This decomposition satisfies the conditions for utilizing Riemannian motion policies and eliminates the need for complex reward functions"
- 效率（摘要）："offering advantages in training speed, success rate, and stability compared to traditional approaches"。
- 故障：无；三/二/单腿行走是为了腾出腿做操作："Enabling quadrupedal robots to walk on three or two legs has significant application value, as it allows the free legs of quadrupedal robots to perform manipulation tasks"。
- 阅读：FULL TEXT（MDPI HTML，关键词定位）。
- 标签：方法重合 部分；M1 no statement found；M2 弱（训练速度是相对"traditional approaches"，主动机是奖励设计与可解释性）；问题重合 否。

### 1.17 Fu, Tang, Li, Deng, Chen — "Multi-agent Reinforcement Learning with Hybrid Action Space for Free Gait Motion Planning of Hexapod Robots"
- 标识：PMLR v270（PDF 页脚 "8th Conference on Robot Learning (CoRL 2024), Munich"；OpenAlex 记为 2025）；https://raw.githubusercontent.com/mlresearch/v270/main/assets/fu25c/fu25c.pdf 。
- 平台：六足，梅花桩环境（仿真 + 实机）；规划层（步态相位、质心、落脚点序列），不是关节控制。
- 方法：每条腿一个智能体，Hybrid-MASAC；Eq.(4) 中策略参数记为 ϕ_i（逐智能体），读到的部分未见参数共享；注意力机制汇总各智能体观测-动作。
- 作者动机（Introduction）："Secondly, the numerous combinations of foothold points in the environment lead to an exponential growth of the action space with the number of robot legs."；"To simplify the complex action space, each leg is treated as an independent agent, resulting in an action space independent of the number of legs."
- 故障：无。
- 阅读：FULL TEXT（PDF）。
- 标签：方法重合 部分；M1 **类似**（组合指数增长，但对象是落脚点动作组合，不是故障组合）；M2 no statement found；问题重合 否。

### 1.18 H2MARL — "Hierarchical Heterogeneous Multi-agent Reinforcement Learning for Humanoid Robot Control"
- 标识：arXiv 2611.06523（2026-11-04），无会议信息。
- 方法：每个力矩驱动的关节自由度一个异构智能体，带物理描述子；"Following HAPPO, each agent maintains an independent actor without parameter sharing, while a centralized critic enables cooperative optimization"。
- 作者动机（反对同质共享，原文）："some researchers introduce multi-agent reinforcement (MARL), where joints or limbs are treated as multiple homogeneous agents [8, 9] … Existing homogeneous MARL-based methods overlook heterogeneous attributes in joint and limbs and fail to learn effective actions for different agents with the same objectives but different decisions, generating incongruous motions."；"The WBC methods based on homogeneous parameter sharing impose strong inductive bias on these heterogeneous control units, making it difficult to jointly achieve stability and agility and resulting in incongruous motions."
- 故障：无。阅读：FULL TEXT（关键词定位读引言与方法）。
- 标签：方法重合 部分（关节为智能体，明确不共享）；M1 no；M2 no；问题重合 否。

### 1.19 Lee, Jeon, Kim — "Learning Humanoid Arm Motion via Centroidal Momentum Regularized Multi-Agent Reinforcement Learning"
- 标识：arXiv 2507.04140；H2MARL 参考文献 [8] 记为 IEEE RA-L vol.10 no.11, 2025（我未在出版社页核对）。
- 方法："Our approach employs separate actor-critic structures for the arms and legs, trained with centralized critics but decentralized actors that share only base states and centroidal angular momentum (CAM) observations"。
- 动机："With reinforcement learning (RL) methods, potentially conflicting rewards make it challenging to plan arm and leg motions simultaneously"；"This architecture enables faster convergence during training to a higher asymptotic task reward"。消融："This includes limb-specific information from the other agent, which is largely irrelevant and can introduce noise during policy learning. As a result, learning becomes less sample-efficient and convergence is hindered."
- 故障：无。阅读：FULL TEXT（关键词定位）。
- 标签：方法重合 部分（不共享）；M1 no；M2 弱（更快收敛，但理由是奖励冲突与局部观测）；问题重合 否。

### 1.20 Peng, Rashid, Schroeder de Witt, Kamienny, Torr, Böhmer, Whiteson — FACMAC（含 Multi-Agent MuJoCo 基准）
- 标识：arXiv 2003.06709（v5, 2021-05）；NeurIPS 2021（据 2306.16316 的参考文献 [6]）。v1 标题即用户提到的 "Deep multi-agent reinforcement learning for decentralized continuous cooperative control"（据 2309.14792 参考文献 [4]）。
- MaMuJoCo 的设计理由（§4 原文）："Multiple agents are introduced within a single robot as partial observability arises through latency, bandwidth, and noisy sensors in a single robot. Even if communication is free and instant when it works, we want policies that keep working even when communication channels within the robot malfunction. Without access to the exact full state, local decision rules become more important and introducing autonomous agents at individual decision points (e.g., each physical component of the robot) is reasonable and beneficial. This also makes it more robust to single-point failures (e.g., broken sensors) and more adaptive and flexible as new independent decision points (thus agents) may be added easily."；"it allows for the study of novel MARL algorithms for decentralised coordination in isolation (scenarios with multiple robots may add confounding factors such as spatial exploration)"。
- FACMAC 中的共享："all agents share the same actor network parameterised by . However, it is not a requirement of our method for all agents to share parameters in this manner."
- 故障：论文中无故障实验（"single-point failures" 仅作为设计理由）。
- 阅读：FULL TEXT（§4 与相关段落）。
- 标签：方法重合 部分（基准把关节/腿当智能体，FACMAC 共享 actor，但局部观测）；M1 no；M2 no（动机是部分可观测、可扩展性、单点故障）；问题重合 否。

### 1.21 "Empirical Study on Robustness and Resilience in Cooperative Multi-Agent Reinforcement Learning"
- 标识：arXiv 2510.11824（v2）；arXiv 注释 "NeurIPS 2025"。代码 https://github.com/BUAA-TrustworthyMARL/adv_marl_benchmark （未打开）。
- 性质：82,620 组实验的经验研究，不是方法论文；收录原因是它直接测了"参数共享"对鲁棒性的影响，并包含 MaMuJoCo。
- 相关原文（§5 发现 5）："Although parameter sharing is highlighted by MAPPO as a key technique for its success [3], our findings show that it often reduces cooperation, robustness, and resilience"；"Further evaluation on MPE, SMAC and Multi-Agent Mujoco reveals that improvements from parameter sharing are limited to SMAC tasks"；"While parameter sharing improves sample efficiency, it hinders the learning of agent-specific features, particularly in environments like Voltage and Traffic, where heterogeneous nodes require distinct strategies. Additionally, parameter sharing assumes that all agents follow the same policy, making the shared policy more vulnerable to attacks when other agents are impacted by uncertainties."；回归分析："Results show it is beneficial to use parameter sharing for homogeneous agents"。
- 阅读：FULL TEXT（关键词定位，未读附录 B.5 数值）。
- 标签：方法重合 否；M1 no；M2 相关陈述（"parameter sharing improves sample efficiency"，同时报告其损害鲁棒性）；问题重合 否。

### 1.22 Leottau, Ruiz-del-Solar, Babuška — "Decentralized Reinforcement Learning of Robot Behaviors"
- 标识：DOI 10.1016/j.artint.2017.12.001；Artificial Intelligence 256:130–159 (2018)；作者稿 https://pure.tudelft.nl/ws/portalfiles/portal/36209674/MAS_DRL.pdf 。
- 方法：多维动作空间中每个动作维度由一个独立学习者负责（DRL-Independent / Cooperative-Adaptive / Lenient）。任务：3D Mountain Car、SCARA、人形足球带球、差速机器人推球。
- 作者动机（Introduction）："In such applications, RL suffers from the combinatorial explosion of complexity, which occurs when a Centralized RL (CRL) scheme is used [31]. This leads to problems in terms of memory requirements or learning time and the use of Decentralized Reinforcement Learning (DRL) helps to alleviate these problems."
- 结果（摘要）："DRL implementations show better performances and faster learning times than their centralized counterparts, while using less computational resources."
- 阅读：FULL TEXT 前部（作者稿 PDF：摘要与引言）。
- 标签：方法重合 部分（按动作维度分智能体，非腿、不共享）；M1 类似措辞（"combinatorial explosion"，指集中式动作空间）；M2 是；问题重合 否。

---

## 2. 只读到摘要或外围的条目（简记）

| 论文 | 标识 | 读到的事实 | 阅读 |
|---|---|---|---|
| Schilling et al., "Modular Deep Reinforcement Learning for Emergent Locomotion on a Six-Legged Robot" | BioRob 2020, DOI 10.1109/BioRob49111.2020.9224332 | 摘要："six individual local control modules that each control the action of a single leg. These local controllers only share limited information with neighboring legs"；"This architecture shows faster training times compared to a standard centralized approach"。动机："control of robots in real world settings … still … requires unreasonable long training times" | ABSTRACT ONLY（OpenAlex） |
| "Enhancing the Adaptability of Hexapod Robots via MARL and Value Function Decomposition" | WRC SARA 2024, DOI 10.1109/WRCSARA64167.2024.10685805 | 摘要："each leg is treated as a separate agent"；QPLEX；"outperforms a fully-decentralized baseline architecture in achieving walking behavior with rapid learning convergence"；未提共享与故障 | ABSTRACT ONLY |
| Azarbeik/Zai El Amri 等, "Hierarchical Decentralized DRL Architecture for a Simulated Four-Legged Agent" | arXiv 2210.08003, LOD 2022 | "decentralizing the different levels of the hierarchical architectures facilitates learning of the agent"；结论把腿失效列为未来工作："Another point worth investigating is the robustness of these methods against specific leg failures after training"；是否共享参数未核对 | 全文（关键词定位） |
| Hakoda et al., "Morphological symmetry-aware generalized policy network for DRL" | Frontiers Robot. AI 2026, DOI 10.3389/frobt.2026.1816301 | 单侧基策略经对称算子拼成全身策略（左右共享）；"in line with MARL-based formulations (Abdolhosseini et al., 2019; Yan et al., 2024)"；动机是训练不稳定："DRL training is inherently unstable"；把自己的目标函数定位为 "a principled alternative to MAPPO-style multi-agent formulations"；批评 MARL 写法 "share parameters across sides but perform per-side clipping, which can lead to partially inconsistent updates when the collected experience is asymmetric"；无故障。S2 已收录，此处只补 MARL 相关句 | PDF 关键词定位 |
| FlyCNS | arXiv 2609.28816 | Go1 仿真，每肢体局部计算 + 受限通信；动机是通信受限下的信息组织，非故障、非共享效率 | 摘要+关键词 |
| Joventino et al., "Multi-agent Approach for Low-cost Quadruped Robots Navigating on Uneven Terrains" | IJCAS 2025, DOI 10.1007/s12555-024-0279-4 | 只拿到标题与作者；摘要被出版社屏蔽，Springer 页面需登录 | 未打开 |
| "Role-Based Reward Decomposition for Legged Locomotion RL" | IROS 2026, DOI 10.1109/IROS61738.2026.11776619 | 摘要：智能体按支撑/摆动"角色"划分（不是按腿），比较单 critic、多 critic、角色多智能体 | ABSTRACT ONLY，判为方法否 |
| MBC: Multi-Brain Collaborative Control | arXiv 2409.16460 | 智能体是盲策略与感知策略，不是肢体 | 摘要+引言，方法否 |
| Biomimetics 2023 双足 MARL | DOI 10.3390/biomimetics8080616 | 智能体对应不同初始状态分布，不是肢体 | ABSTRACT ONLY，方法否 |
| Modular reconfigurable lunar robots Dec-RL | arXiv 2510.20347 | 每个模块（轮/7 自由度肢体）各自学策略；动机："the combinatorial growth of morphologies hinders unified control" | 摘要 |
| SSRN 2026 "Adaptive MARL-Based DDPG-FOPID Control of Wheeled-Legged Robots…" | DOI 10.2139/ssrn.7129446 | OpenAlex 无摘要，未打开 | 未打开 |
| SMP、NerveNet、Amorpheus、MetaMorph、BoT、URMA、Abdolhosseini 2019 等形态/对称共享 | — | 属 S2 范围，本组未重复 | — |

---

## 3. 检索记录（全部只用主题词）

**arXiv API（export.arxiv.org，按相关度，max 40–80）**——下列查询在 429 限流前完成：
1. `abs:"multi-agent" AND (abs:quadruped OR abs:legged OR abs:hexapod OR abs:"wheel-legged") AND abs:locomotion`
2. `abs:"multi-agent" AND (abs:quadruped OR abs:hexapod OR abs:humanoid OR abs:legged) AND (abs:"single robot" OR abs:"each leg" OR abs:"each joint" OR abs:limb)`
3. `abs:decentralized AND (abs:quadruped OR abs:hexapod OR abs:legged) AND abs:"reinforcement learning" AND (abs:leg OR abs:locomotion)`
4. `abs:"parameter sharing" AND (abs:legged OR abs:quadruped OR abs:hexapod OR abs:locomotion OR abs:morphology)`
5. `abs:"multi-agent" AND abs:"wheel-legged"`
6. `abs:"multi-agent" AND (abs:"joint failure" OR abs:"leg failure" OR abs:malfunction OR abs:"fault") AND (abs:robot OR abs:locomotion)`
7. `abs:"multi-agent mujoco" OR abs:"MaMuJoCo"`
8. `abs:"decentralized control" AND abs:"deep reinforcement learning" AND (abs:leg OR abs:limb OR abs:modular)`（0 条）
9. `abs:"modular robot" AND abs:"multi-agent reinforcement learning"`
10. `abs:hexapod AND abs:"reinforcement learning" AND (abs:decentralized OR abs:distributed OR abs:"each leg" OR abs:local)`
11. `(abs:"each leg" OR abs:"per-leg" OR abs:"leg-level") AND abs:policy AND abs:"reinforcement learning"`
12. `(abs:"each joint" OR abs:"joint-level" OR abs:"per-joint") AND abs:agent AND (abs:locomotion OR abs:robot) AND abs:"reinforcement learning"`
13. `abs:"multi-agent" AND (abs:"robotic hand" OR abs:manipulator OR abs:"robot arm") AND abs:"single" AND abs:"reinforcement learning"`
14. `abs:"multi-agent" AND abs:"humanoid" AND abs:"reinforcement learning" AND abs:"locomotion"`
15. `abs:"agent malfunction" OR abs:"malfunctioning agent" OR abs:"agent failure" AND abs:"multi-agent reinforcement learning"`
16. `abs:"centralized training" AND abs:"decentralized execution" AND (abs:legged OR abs:quadruped OR abs:hexapod OR abs:limb OR abs:joint)`
17. `abs:"multi-agent" AND abs:"snake robot"`
18. `abs:"decentralized" AND abs:"wheel-legged"`
- 之后 5 条查询（含 `abs:"multi-agent" AND (abs:"motor failure" OR abs:"joint failure" OR abs:"actuator failure" OR abs:"limb loss" OR abs:"leg loss")`、`abs:"shared policy" AND (abs:legs OR abs:limbs OR abs:joints) …`、`abs:"modular" AND abs:"decentralized" …`）**被 arXiv API 429 限流，未执行**，改用 OpenAlex。

**OpenAlex 全文检索（search=，前 12 条）**："multi-agent reinforcement learning quadruped leg agent"；"multi-agent reinforcement learning hexapod robot leg"；"decentralized reinforcement learning legged robot leg failure"；"multi-agent reinforcement learning humanoid joint agents"；"multi-agent reinforcement learning single robot joint failure robustness"；"wheel-legged multi-agent reinforcement learning"；"parameter sharing leg policy quadruped reinforcement learning"；"decentralized locomotion policy per-leg neural network fault tolerance"；以及若干标题核对。

**Semantic Scholar Graph API 前向引用**（`/paper/{id}/citations`）：MASQ 2408.13759（10 条）、MASH 2508.10423（5）、Schilling 2005.11164（~35）、Findik 2407.19128（2）、Findik 2407.19144（2）、Zhao 2309.14792（2）、Yan 2306.16316（10）、COMPOSER 2310.00871（7）、Sartoretti 1901.08537（~60）、DEMOS 2306.17411（14）、Tao 2210.05767（10）。只看了标题，按标题挑出可能相关者再打开。

**后向追踪**：MASQ、MASH、H2MARL、Zhao、Hakoda、DEMOS 的相关工作段落与参考文献。

**Web 搜索**：
- "multi-agent reinforcement learning single legged robot each leg as an agent locomotion"（extended）
- "decentralized multi-agent reinforcement learning quadruped leg agents fault tolerance leg failure"（extended）
- "wheel-legged robot multi-agent reinforcement learning each leg agent locomotion"（extended）
- "multi-agent MuJoCo robustness agent failure malfunction \"MaMuJoCo\" faulty agent random failure policy"（extended）
- "arXiv 2026 multi-agent reinforcement learning legged robot per-leg agents shared policy motor failure robustness"（extended）
- "\"Decentralized control and local information for robust and adaptive decentralized Deep Reinforcement Learning\" arXiv"
- "\"Decentralized Reinforcement Learning of Robot Behaviors\" Leottau Artificial Intelligence 2018 abstract arXiv"
- 中文："多智能体强化学习 四足机器人 每条腿 作为智能体 运动控制"（只返回 MASQ 与 MDPI 论文，无中文专门文献）

## 4. 没打开 / 没覆盖的部分

- **没拿到全文**：Schilling et al. Neural Networks 2021（出版社 403、大学库人机验证；只读摘要 + 核对代码）；BioRob 2020 六足（IEEE）；WRC SARA 2024 六足 QPLEX（IEEE）；IJCAS 2025 低成本四足多智能体（Springer，连摘要都没有）；IROS 2026 Role-Based Reward Decomposition（只读摘要）；SSRN 2026 轮腿 MARL-FOPID（无摘要）。
- **arXiv API 在检索后半段被限流**，§3 列出的 5 条查询未在 arXiv 执行，以 OpenAlex 与 Web 搜索替代；2026 年 11–12 月的新论文可能因此漏检。
- **Semantic Scholar 引用**只看标题；FACMAC/MaMuJoCo 的数千条引用没有逐条筛（只靠关键词检索补）。
- **没覆盖**：Google Scholar、IEEE Xplore 站内检索、CNKI/万方（中文只做了一次 Web 搜索）；OpenReview 全文检索未在本组执行。
- **数值**：多篇 arXiv HTML 转换丢失了公式与表格数字（MASA 曲线、COMPOSER Table II、MASQ 曲线），本文件没有给出这些数值；凡给出的数字均来自 PDF 或 HTML 正文文字。
- **未逐项核对的元数据**：COMPOSER、DEMOS、Schilling 2020 的会议/期刊来自 OpenAlex；Whitman 2021 来自 Semantic Scholar；Lee 2025 的 RA-L 来自 H2MARL 参考文献；均未在出版社页面核对。
- MASQ 中"每个智能体是否看到其他腿的观测"，原文两处表述不一致（"concatenated observation from four agents … (35x4)" vs "independent observations for each agent" + 共享量），没有代码可核对。
