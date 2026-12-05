# 2024｜The Safety Filter: A Unified View of Safety-Critical Control in Autonomous Systems
- 作者与单位：Kai-Chieh Hsu、Haimin Hu、Jaime F. Fisac（Princeton University 电气与计算机工程系）。单位来自全文首页。
- 出处与状态：正式发表（arXiv abs 页的注释写明 "Accepted for publication in Annual Review of Control, Robotics, and Autonomous Systems"）。PDF 首页写有 "Annu. Rev. Control Robot. Auton. Syst. 2024. AA:1–26"，卷号是占位符；卷 7 是任务说明给出的，**未在 txt 或 arXiv 页面核实**，正式页码也未核。
- 链接：arXiv https://arxiv.org/abs/2309.05837 （只有 v1，2023-09-11）；正式版 DOI 未核。
- 全文获取：已读全文（arXiv PDF v1，共 26 页，含参考文献）。
- 覆盖范围：专讲"安全滤波器"（safety filter：运行时监控任意任务策略，必要时修改或覆盖它的动作，以防止灾难性失败），把 HJ 可达性、CBF、模型预测屏蔽、前向可达集、管道 MPC、数据驱动的安全评论家等统一成"监控器 + 干预方式 + 回退策略"三件套，并给出统一定理（Universal Safety Filter Theorem）。也讨论多智能体和不完美感知。**不展开**约束 RL 的训练算法。不专门讲足式，只有一张四足机器人示意图和一个四足应用示例（Fig. 4a）。
- 本卡读法：精读 §2.2–2.3、§3 全部、§4 定义 1–2 与定理 1、§4.2、§5；略读 §3.5–3.6（多智能体、遮挡感知）和 §4 中推论的证明。

## 1. 这篇综述怎么给方法分类
- 统一结构（§3 开头, Fig. 2）：任何安全滤波器 = **安全监控器**（判断候选动作是否安全）+ **干预方式**（切换到回退策略，或优化出一个最接近的安全动作）+ **回退策略**（fallback，以安全为目标的策略）。作者认为"every safety filter can be viewed as relying on a fallback policy"（§3 脚注 6, p.8）。按四个维度分类：监控方法（基于价值函数 / 基于前向推演 rollout）、干预方式、回退策略怎么得到、给出什么保证（Fig. 3）。
- §3.1 动态规划求"最不保守"的滤波器：HJ 可达性 → **S3**
- §3.2 基于价值函数的滤波器：CBF（CBF-QP）→ **S3**
- §3.3 基于前向推演的滤波器：3.3.1 模型预测屏蔽 MPS（推演回退策略能否进入终端安全集，不行就切换）→ **S4**；3.3.2 前向可达集 FRS / RTD → **S3/S4**；3.3.3 管道 MPC 安全滤波器 → **S3/S5**
- §3.4 数据驱动的安全滤波器：深度 RL 安全评论家、自监督求解 Isaacs 方程（DeepReach）、从示范学 CBF、学吸引域 → **S3 + S2**（主树 M9，与 M10 相邻）
- §3.5 多智能体（自适应 / 概率安全滤波器、感知滤波器的任务策略）、§3.6 不完美感知 → 与主树关系较远，只记录
- §4 统一理论 → **S6**（认证）；§4.1 把 HJ 价值函数当 CBF；§4.2 离线神经网络合成 + 运行时认证 → **S4 + S3**
- 主树：整体 → M9；"回退策略 + 监控器"→ M11（恢复技能作为回退）；安全评论家 → M10 附近。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| S3 HJ 可达性 | 把安全分析写成控制器与对抗扰动的追逃博弈，用动态规划求安全价值函数 V，得到最大安全集合和最优安全策略；在边界附近切换到安全策略（§3.1） | Bansal, Chen, Herbert, Tomlin, "Hamilton-Jacobi reachability: A brief overview and recent advances", CDC 2017；Bansal & Tomlin, "DeepReach: A Deep Learning Approach to High-Dimensional Reachability", ICRA 2021；Fisac et al., "Bridging Hamilton-Jacobi Safety Analysis and Reinforcement Learning", ICRA 2019 | 理论完备（最不保守）；但数值求解的计算量随维度指数增长（见 §3） | 需要动力学模型 f 与有界扰动集 D；网格法只适用于约 6 维以下 |
| S3 CBF | 一个可微函数 h 定义安全集合；对控制仿射系统，每步解一个凸 QP，找最接近任务动作、又满足下降率条件的动作（§3.2） | Ames, Grizzle, Tabuada, "Control Barrier Function Based Quadratic Programs with Application to Adaptive Cruise Control", CDC 2014；Ames et al., "Control barrier function based quadratic programs for safety critical systems", IEEE TAC 62(8), 2017；Agrawal & Sreenath, "Discrete Control Barrier Functions ... Bipedal Robot Navigation", RSS 2017 | 运行时计算高效、干预平滑；但"如何找到有效的 CBF"仍是开放问题（见 §3） | 控制仿射动力学（QP 才是凸的）；需要一个有效的 CBF；连续时间假设（§4 脚注 8） |
| S4 模型预测屏蔽 / 备份策略 | 每步检查：执行任务动作后，回退策略能否在预测时域内把系统带进终端安全集（如静止状态）；不能就切换到回退策略，得到递归安全保证（§3.3.1） | Bastani, "Safe Reinforcement Learning with Nonlinear Dynamics via Model Predictive Shielding", ACC 2021；Li & Bastani, "Robust Model Predictive Shielding for Safe Reinforcement Learning with Stochastic Dynamics", ICRA 2020；Chen, Jankovic, Santillo, Ames, "Backup Control Barrier Functions: Formulation and Comparative Study", CDC 2021 | 结构简单，对回退策略的选择不敏感（"agnostic"）；保守程度取决于回退策略和终端集合 | 基本版 MPS 假设模型完全准确、没有扰动；需要回退策略和在其下不变的终端安全集 |
| S3/S4 前向可达集 + 管道 MPC 滤波器 | 有界不确定下，用前向可达集 FRS 推演；管道 MPC 在线优化名义轨迹并收紧约束（§3.3.2–3.3.3） | Wabersich & Zeilinger, "Linear model predictive safety certification for learning-based control", CDC 2018；Wabersich & Zeilinger, "A predictive safety filter for learning-based control of constrained nonlinear dynamical systems", Automatica 129, 2021；Chen et al., "Fastrack: a modular framework for real-time motion planning and guaranteed safe tracking", IEEE TAC 66(12), 2021 | 有鲁棒保证；预先算好的回退策略不考虑 FRS，会导致保守；管道 MPC 计算量大 | 名义模型 + 有界扰动 D；高维时计算昂贵 |
| S2/S3 数据驱动安全滤波器（安全评论家、学习型可达性/CBF） | 用深度 RL 或自监督学习近似安全价值函数；从示范学 CBF；学吸引域（§3.4） | Srinivasan et al., "Learning to be safe: Deep rl with a safety critic", 2020；Thananjeyan et al., "Recovery RL", IEEE RA-L 6(3), 2021；Hsu, Ren, Nguyen, Majumdar, Fisac, "Sim-to-lab-to-real: Safe reinforcement learning with shielding and generalization guarantees", Artificial Intelligence 314:103811, 2023；Berkenkamp et al., "Safe model-based reinforcement learning with stability guarantees", NeurIPS 2017 | 扩展性好，但单靠神经网络评论家"come with no guarantees"；统计泛化理论能给出概率保证，前提是训练与部署同分布 | 深度 RL 版只需要黑箱仿真器；自监督版需要显式（不确定）模型；二值失败代价学得慢 |
| S4 + S6 离线神经合成 + 运行时认证 | 用 RL 训练回退策略（或对抗 RL 共同训练安全控制器与最坏扰动），运行时再用 rollout/FRS 推演验证（§4.2） | Bastani & Li, "Safe Reinforcement Learning via Statistical Model Predictive Shielding", RSS 2021；Hsu, Nguyen, Fisac, "ISAACS: Iterative Soft Adversarial Actor-Critic for Safety", L4DC 2023（PMLR 211；Fig. 4a 的四足示例） | 作者推荐的方向：把学到的控制器当作"不可信的提示者"，再由运行时验证给出保证 | 运行时推演需要模型（或带界的模型）；FRS 计算带来额外保守 |
| S6 统一理论 | 定义安全监控器与安全滤波器，定理 1：只要初始时回退策略被判定安全，滤波后的系统对任何任务策略都满足安全（§4） | 本文的定理 1 与推论 1.1–1.4 | 理论框架 | 同各类方法自身的假设；保证只在"运行设计域 ODD"内成立（§2.2.4） |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S3, L4 | "The computation complexity and memory requirement of numerically solving Equation 9 for general nonlinear dynamics is exponential in the state dimension, which limits its applicability to systems with no more than six continuous state variables." | §3.1, p.10 | HJ 可达性的精确解法只能用于大约 6 维以内的系统，而四足机器人状态有几十维。 |
| S3, L5 | "existing CBF synthesis approaches tend to only work for restricted dynamical system classes and suffer from scalability issues, especially faced with complex high-dimensional robotic systems in multi-agent environments." | §3.2, p.12 | 现有找 CBF 的方法只适用于特定系统，面对高维机器人时难以扩展。 |
| S4 | "The basic model predictive shielding (MPS) algorithm (60) works under the assumption that the dynamical model is fully accurate (no disturbance) and the filter has knowledge of a fallback policy" | §3.3.1, p.12 | 最基础的"推演回退策略"方法假设模型完全准确，并且手里已有一个回退策略。 |
| S4, L2 | "If poorly constructed, the fallback policy will need to be used often" | §3.3.1, p.12 | 回退策略设计得差，就会频繁接管，系统变得很保守。 |
| S3 | "control chatter and erratic motion can result near the safe set boundary due to intermittent overrides" | §3.1, p.10 | 切换式滤波器在安全边界附近来回切换，会造成抖动（对足式步态尤其有害）。 |
| S5, L4 | "In general, the optimization problem of tube MPC can be computationally intensive, especially for high-dimensional systems and complex constraints." | §3.3.3, p.14 | 管道 MPC 在高维系统上计算量很大。 |
| S2, L10 | "Although neural network critics have shown practical utility in value-based monitoring, it must be kept in mind that the corresponding safety filters come with no guarantees." | §3.4, p.14 | 用神经网络学出来的"安全评论家"当监控器，在实际中有用，但没有保证。 |
| L3, L10 | "probabilistic guarantees can be provided under the assumption that training environments and the deployment conditions are drawn from the same (unknown) distribution" | §3.4, p.14 | 学习型滤波器的概率保证只在"部署环境和训练环境同分布"时成立；分布外时保证失效。 |
| S6, L5 | "can best be viewed as establishing conditions under which a particular system will not experience a specified class of catastrophic failures." | §2.2.4, p.6 | 安全保证不是"绝对安全"，而是"在某些假设（运行设计域）下，不发生某类失败"。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S3/S4, L8 | "Pushing the limit of safe autonomy in the information space calls for safety filters that tractably account for the system's runtime learning capabilities." | §5 Future Issues 1, p.20 | 安全滤波器应当考虑系统在运行中会学到新信息（例如在线辨识出新的动力学），而不是假设信息不变。 |
| S3, L13 | "Reconciling these with the need for rigorous safety guarantees grounded in dynamical models is an open and important research challenge." | §5 Future Issues 3, p.20 | 高维传感输入和学习到的隐表示，如何与基于动力学模型的严格保证结合，是开放问题（对应"隐式适应"类策略的潜变量）。 |
| S3 | "a promising research direction is to combine CBF-type intervention with other safety approaches that enjoy principled constructive mechanisms." | §4.1, p.19 | 用 HJ 等有构造方法的工具来得到 CBF，再用 CBF 的平滑干预方式。 |
| S4, S6 | "effectively treating the learned controller as an untrusted oracle to guide the fallback strategy, which can then be verified at runtime through FRS rollouts to obtain robust safety guarantees." | §3.4, p.14 | 把 RL 学到的回退策略当作"不可信的提示"，运行时再用可达集推演验证；这样既有 RL 的扩展性，又有保证。 |

## 5. 与上一篇综述相比
由主编者补。（本综述 §1 自述 Brunke et al. 2022 "provides a comprehensive review of safe robot control in the context of reinforcement learning"，本文则专注于安全滤波器的统一理论。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **"监控器 + 干预 + 回退策略"三件套作为运行时保证的通用骨架**：原领域做法：任务策略随便学，安全由与任务无关的滤波器负责（安全-性能分离，§2.3 Proposition 1）。→ 解决：深度运动策略没有安全保证（L5），以及执行器故障时需要回退（M12W/M11F）。→ 搬到足式需要：明确的失败集合 F（例如摔倒、关节超限）、一个回退策略（如站立/趴下/恢复技能），以及能判断"回退策略在执行该动作后是否仍能救回来"的监控器。→ L5、L9、M11F。
- **模型预测屏蔽 / 备份策略（§3.3.1、§4.2）**：每步推演"执行候选动作后再切到回退策略，能否进入终端安全集"，不行就立即切换。→ 前提：可用于前向推演的模型（基本版要求无扰动、模型准确；鲁棒版需要有界扰动和前向可达集）。对足式来说，可能需要用仿真器或降阶模型来推演，综述没有讨论接触丰富系统中推演的可信度。→ L5、L9、L10。
- **对抗 RL 学回退策略 + 运行时推演认证（ISAACS，Fig. 4a 四足被踢时防摔）**：→ 用 RL 解决 HJ 在高维下算不动的问题，再用运行时 rollout 补回保证。→ 前提：训练时能建模"最坏扰动"（推力、执行器退化都可以当作扰动），运行时有可推演的模型。→ L5、L15（复合扰动）、M11F。
- **把保证写成"运行设计域 ODD 内成立"**（§2.2.4）：→ 足式可借鉴为：明确写出适应后的策略在哪些条件（摩擦、负载、故障类型的范围）下可以信任，超出 ODD 就交给回退。→ 前提：能检测是否越出 ODD，这正是 L10 的问题。→ L10、L10a、L6。
- **自适应 / 在线更新的滤波器（§3.5.1 调整扰动集，§5 Future Issue 1）**：根据观测收紧或放宽扰动集 D，以减少保守。→ 前提：对扰动集的在线估计本身要可靠，否则作者指出"all-time safety guarantees are usually lost absent additional assumptions"（§3.5.1, p.15）。→ L8、L10。
- **足式提及统计**：quadruped/quadrupedal 2 次（Fig. 1 "A quadrupedal robot walking in an indoor environment", p.3；Fig. 4a "A quadruped robot uses the adversarial RL policy (5) as the safety filter to prevent falling when kicked by a human.", p.16）；walking 1 次（同 Fig. 1）；Bipedal 1 次（参考文献 51 的题目, p.23）；legged、hexapod、locomotion 均为 0 次。正文没有讨论接触/混合动力学下的安全滤波器设计，只在 §3.3.2 提到 FRS 已扩展到"hybrid systems"（p.13）。轮足完全没有提及。

## 7. 可信度标注
- 引文来自 arXiv v1 PDF 的 pdftotext 输出；页码以 -layout 版本（S_）的换页符计数为准（R_ 版本在少数段落的分页处会差一页，已按 S_ 版修正）。
- 正式卷号（7）与页码未核实；arXiv 页面只写"Accepted for publication"。
- 公式中的希腊字母和集合符号在提取时丢失，所以引文都避开了公式；第 2 节中对公式的描述是概括，不是引文。
- Fig. 4a 四足应用的具体实验细节（真机还是仿真）综述正文没有展开，本卡不做判断。
