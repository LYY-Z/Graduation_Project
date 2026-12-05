# 2022｜Safe Learning in Robotics: From Learning-Based Control to Safe Reinforcement Learning
- 作者与单位：Lukas Brunke、Melissa Greeff、Adam W. Hall、Zhaocong Yuan、Siqi Zhou、Jacopo Panerati、Angela P. Schoellig（University of Toronto Institute for Aerospace Studies、University of Toronto Robotics Institute、Vector Institute；Dynamic Systems Lab）。单位来自全文首页。
- 出处与状态：正式发表。Annual Review of Control, Robotics, and Autonomous Systems 5:411–444, 2022（卷期页取自 Hsu et al. 2024 综述的参考文献 15；arXiv 首页只写"Published in the Annual Review of Control, Robotics, and Autonomous Systems"，arXiv abs 页没有列出 journal-ref）。
- 链接：arXiv https://arxiv.org/abs/2108.06266 （v2，2021-12-06）；正式版 DOI 链接未核。
- 全文获取：已读全文（arXiv PDF v2，共 36 页，含附录 A 文献总表和附录 B 修订记录）。
- 覆盖范围：把控制论和 RL 两边的"安全学习控制"放在同一套符号下比较，分三类：学习不确定动力学来安全提升性能（§3.1）、在 RL 中鼓励安全与鲁棒（§3.2）、给学习型控制器加安全认证（§3.3，含 CBF、HJ 可达性、预测安全滤波器、备份控制器）。还提出三级"安全等级"（Safety Level I/II/III：鼓励满足约束 / 以概率 p 满足 / 保证满足）和开源基准 safe-control-gym。**不覆盖**感知、状态估计、规划、多智能体。不讲足式机器人，实验平台是倒立摆和四旋翼。
- 本卡读法：精读 §1、§2.1–2.4、§3.3、§4、§5，以及附录 A 中 Table 1 的"Task"一栏；略读 §3.1 各小节的公式推导和 §3.2 中 CMDP 的算法细节。

## 1. 这篇综述怎么给方法分类
- §2.1 定义问题，并给出三级安全等级（Safety Level III 硬约束、II 概率约束、I 软约束/鼓励满足）；§2.2 控制论视角（自适应控制、鲁棒控制、鲁棒 MPC/管道 MPC）；§2.3 RL 视角（MDP、CMDP、鲁棒 MDP）。
- §3.1 **学习不确定动力学来安全提升性能**：3.1.1 机器学习 + 自适应控制（L1 自适应 + NN/GP、GP 加权的谨慎自适应、DNN 记忆特征）；3.1.2 基于学习的鲁棒控制；3.1.3 用学习和自适应降低鲁棒 MPC 的保守性（GP-MPC 等）；3.1.4 有先验模型的安全模型基 RL（基于 Lyapunov 的吸引域扩张）。→ **S5**（主树 M8、M6、M14）。
- §3.2 **在 RL 中鼓励安全与鲁棒**：3.2.1 安全探索与优化（遍历性、安全层投影、SafeOpt、安全评论家 safety critic、Recovery RL）→ **S2 + S3 的弱化版**；3.2.2 风险规避/不确定性感知 RL（集成、CVaR）→ **S2**（主树 M10）；3.2.3 CMDP 与 RL（拉格朗日、Lyapunov 约束、反向价值函数）→ **S1**（M9）；3.2.4 鲁棒 MDP（对抗 RL、域随机化）→ 主树 **M3、M1**。
- §3.3 **认证学习型控制**：3.3.1 稳定性认证（Lipschitz 约束、学习吸引域 ROA）→ **S6/S5**；3.3.2 约束集认证：CBF、HJ 可达性、预测安全滤波器（MPSC）、备份控制器安全探索 → **S3、S4**（M9）。
- §4 基准（safe-control-gym）→ **S6**（主树 L6）。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| S5 学习不确定动力学 + 鲁棒/自适应控制 | 先验模型 + 学残差；用 GP 方差给出不确定集合，再用管道 MPC 或鲁棒控制保证约束（§3.1） | Hewing, Kabzan, Zeilinger, "Cautious model predictive control using Gaussian process regression", IEEE TCST 28, 2020；Berkenkamp et al., "Safe model-based reinforcement learning with stability guarantees", NeurIPS 2017 | 理论最完备（Safety Level II/III）；但 Fig. 5 显示 §3.1 以抽象数值例子为主；已有四旋翼真机实验 | 需要先验模型；"often rely on a known model structure (e.g., control-affine or linear system with bounded uncertainty)"（§3.1, p.11）；GP 的不确定性在非线性模型中传播需要近似，近似后概率约束可能被违反（§3.1.3） |
| S1 约束 MDP / 拉格朗日 | 原始-对偶更新（拉格朗日）、CPO（信赖域 + 约束）、Lyapunov 约束、反向价值函数（§3.2.3） | Achiam et al., "Constrained policy optimization", ICML 2017；综述参考文献 97、98（Lyapunov 约束法，题目链接未核） | Safety Level I（只"鼓励"满足约束，近似满足）；作者说多数只在简单仿真任务上验证（见 §3） | 不需要模型；Lyapunov 法需要一个已经满足约束的初始策略 |
| S2 安全探索 / 风险感知 | 安全层（把 NN 动作投影到最近的安全动作）、SafeOpt（GP 贝叶斯优化）、安全评论家 Q_safe、Recovery RL、CARL、CVaR（§3.2.1–3.2.2） | Dalal et al., "Safe exploration in continuous action spaces", arXiv:1801.08757, 2018；Thananjeyan et al., "Recovery RL: Safe reinforcement learning with learned recovery zones", IEEE RA-L 6, 2021；Srinivasan et al., "Learning to be safe: Deep RL with a safety critic", arXiv:2010.14603, 2020；Zhang et al., "Cautious adaptation for reinforcement learning in safety-critical settings", ICML 2020 | 安全评论家类方法只有 Safety Level I：过滤依据是无模型学到的价值函数，没有保证 | Dalal 法：单步线性约束；安全评论家：需要失败标签、超参依赖具体任务 |
| M3/M1 鲁棒 MDP（对抗 RL、域随机化） | RARL 两人零和博弈；域随机化随机化质量、摩擦等参数（§3.2.4） | Pinto et al., "Robust adversarial reinforcement learning", ICML 2017；Rajeswaran et al., "EPOpt: Learning robust neural network policies using model ensembles", arXiv:1610.01283；Sadeghi & Levine, "CAD2RL", RSS 2017 | 经验上的鲁棒性，"at the expense of theoretical guarantees"（§3.2.4） | 参数范围需人工指定 |
| S3 安全滤波器：CBF | 用 CBF 定义安全集合，求解最接近学习动作的安全输入；学习 CBF 时间导数中的未知部分（§3.3.2） | Choi, Castañeda, Tomlin, Sreenath, "Reinforcement Learning for Safety-Critical Control under Model Uncertainty, using Control Lyapunov Functions and Control Barrier Functions", RSS 2020（Table 1 中唯一标为 Locomotion 的 §3.3 文献） | Safety Level II/III；§3.3 是三类中真机实验比例最高的一类（§4） | 控制仿射系统；需要已知名义模型 f̄x、f̄u 和一个有效的 CBF；学习误差可能导致"假认证"（见 §3） |
| S3 安全滤波器：HJ 可达性 | 两人零和微分博弈求安全集合和最优安全策略；在安全集内部自由学习，到边界时切换到安全策略（§3.3.2） | Fisac et al., "Bridging Hamilton-Jacobi safety analysis and reinforcement learning", ICRA 2019；Herbert et al., "Scalable learning of safety guarantees for autonomous systems using Hamilton-Jacobi reachability", arXiv:2101.05916（十维四旋翼） | Safety Level II/III；扩展性是主要瓶颈 | 不确定集合 D(x) "assumed to be known but possibly conservative"（§3.3.2, p.21）；低维 |
| S3 预测安全滤波器（MPSC） | 用（管道）MPC 找最接近学习输入、且将来能回到终端安全集的输入（§3.3.2） | Wabersich & Zeilinger, "Linear Model Predictive Safety Certification for Learning-Based Control", CDC 2018 | §4 在倒立摆上演示 MPSC + PPO 可防止违反约束 | 名义模型 + 有界扰动；终端安全集 |
| S4 备份控制器 | 每一步先检查：下一状态满足约束，且之后存在已认证的备份动作；否则沿用上一步的备份输入（§3.3.2） | Mannucci et al., "Safe exploration algorithms for reinforcement learning controllers", IEEE TNNLS 29, 2018 | Safety Level III（硬约束） | 需要动力学的已知界和到约束的距离度量 |
| S6 认证 / 基准 | Lipschitz 约束 NN 策略保证稳定性；学习吸引域；safe-control-gym 基准（§3.3.1、§4） | Zhou et al., "A general framework to increase safety of learning algorithms for dynamical systems based on region of attraction estimation", IEEE T-RO 36, 2020（Table 1 标为 Locomotion）；safe-control-gym | 仍在研究；Lipschitz 法依赖特殊的系统结构 | 控制仿射或"线性 + 加性非线性"结构 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S5, L3 | "Adaptive control is typically limited to parametric uncertainties and relies on a specific model structure." | §2.2, p.7 | 传统自适应控制只能处理"参数不准"，并且依赖特定的模型形式。 |
| S5 | "Robust control is largely limited to linear, time-invariant (LTI) systems" | §2.2, p.7 | 经典鲁棒控制基本只适用于线性时不变系统。 |
| S1, L6 | "much of the work in this section remains confined to rather naive simulated tasks, motivating further investigation into the applicability of constrained RL in real-world control." | §3.2.3, p.17 | 约束 RL 大多只在简单仿真里验证，真机上是否适用还不清楚。 |
| S3, L10 | "any learning error in the CBF's or CLF's time derivative of the unknown dynamics can still lead to applying falsely certified control inputs." | §3.3.2, p.20 | 学到的模型一旦有误差，安全滤波器可能"以为安全"而放行危险动作（即"自信地估错"）。 |
| S6 | "It remains to be explored how this idea can be extended to more generic robot systems." | §3.3.1, p.19 | 用 Lipschitz 约束认证 NN 策略的方法，还不能推广到一般的机器人系统。 |
| L14, S3 | "robots can also exhibit hybrid dynamics (e.g., legged robots or other contact dynamics with the environment (150)), time-varying dynamics (e.g., operation in changing environments (151, 152)), time delays" | §5 开放挑战 1, p.25 | 现有安全学习方法没有覆盖足式机器人的混合（接触切换）动力学、时变动力学和延迟，这是全文唯一一处点名足式机器人。 |
| L4, S3 | "Many of the approaches presented here have only been demonstrated on small toy problems and applying them to high-dimensional robotics problems is not trivial." | §5 开放挑战 3, p.25 | 多数方法只在小玩具问题上演示过，推广到高维机器人并不容易。 |
| L10, S6 | "It is difficult to verify these assumptions prior to a robot's operation." | §5 开放挑战 4, p.26 | 安全保证依赖的假设（Lipschitz 常数、有界扰动集等）在上机前难以核实。 |
| L6 | "even many RL environments, including physics-based ones, are not representative of existing robotic platforms" | §4, p.22 | 很多 RL 环境（包括物理仿真环境）不能代表真实机器人平台。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L14, L8 | "Expanding safe learning control approaches to these scenarios is essential for their broader applicability in robotics" | §5 开放挑战 1, p.25 | 把安全学习推广到混合/时变/有延迟的系统（含足式）是必需的。 |
| L10 | "Systematic approaches to verify or quantify the impact of the assumptions and the approximations with minimal (online) data are crucial" | §5 开放挑战 4, p.26 | 需要用少量（在线）数据来核实或量化"假设是否成立"，这正对应"何时可以信任适应后的策略"。 |
| L13 | "One open challenge is to account for state estimation errors and learned process and observation models in safe learning control" | §5 开放挑战 2, p.25 | 要把状态估计误差纳入安全学习（足式机器人的速度、接触状态都靠估计）。 |
| L6, S6 | "What are the appropriate benchmarks, evaluation metrics, and practices to provide practical insights and perform fair comparisons of algorithms that rely on different assumptions?" | §5, p.26 | 怎样设计基准和指标，才能公平比较依赖不同假设的算法。 |
| S6 | "What should be the role of simulation in the offline design and evaluation phases? Can simulation be used to find safe hyperparameters?" | §5, p.26 | 仿真在离线设计和评估中应当扮演什么角色，能否用仿真找到安全的超参数。 |

## 5. 与上一篇综述相比
由主编者补。（本综述自述："A previous taxonomy of safe RL (4)--covering research published up until 2015" 指的就是 García & Fernández 2015，§3.2, p.15。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **预测安全滤波器（MPSC）包住任意 RL 策略**：原领域做法：每一步解一个 MPC，找最接近 RL 输出、且能保证之后回到终端安全集的输入（§3.3.2，§4 中倒立摆 MPSC+PPO 演示）。→ 解决：深度策略没有约束保证（L5）。→ 搬到足式需要：一个可实时求解的名义模型（例如质心模型）、可写成状态约束的"失败集合"、有界扰动假设，以及终端安全集（如静止站立）。综述没有讨论接触切换下的做法，这一点要靠后续文献补。→ L5、L9。
- **备份控制器式安全探索**：每步检查"下一状态之后是否还存在已认证的备份动作"，没有就执行上一步的备份输入。→ 解决：真机试错风险（L9）。→ 前提：动力学的已知界；足式的备份动作可以是"站稳/趴下"，但它是否"已认证"需要模型。→ L9、M11F。
- **GP / 不确定性加权的谨慎自适应**：学到的修正项只在置信度高时生效（§3.1.1 中的系数 β∈[0,1]）。→ 解决：不知道适应结果是否可信（L10）。→ 前提：能给适应模块输出不确定性（GP 或集成），以及一个名义控制器作为底座。→ L10、L10a。
- **Recovery RL / 安全评论家**：学一个预测"未来失败概率"的 Q_safe，并配一个恢复策略接管。→ 不需要模型，适合高维；但综述明确说它只有 Safety Level I，没有保证。→ L9、M11F。
- **三级安全等级作为评测口径**：把每个方法标为 I/II/III 级，并区分"学习中"与"学习后"满足约束（附录 Table 1）。→ 可用于给足式安全方法打标签。→ L6。
- **足式提及统计**：legged 2 次（§5 开放挑战 1, p.25；参考文献 150 "Modeling and control of legged robots", p.33）；附录 Table 1 中"Locomotion"一栏定义为 "the movement of legged robots like humanoids or quadrupeds"（p.34），并列出若干标为 Locomotion 的文献（如 36、37、38、85、87、91、93、98、99、107、114、122，p.35；这些大多是 MuJoCo 类仿真运动任务，综述没有逐篇说明）；quadruped 1 次（即上述定义）；walking、hexapod 0 次。正文没有任何足式或轮足的安全学习案例。

## 7. 可信度标注
- 引文来自 arXiv v2 PDF 的 pdftotext 输出，页码按换页符计算（与 PDF 页一致）。
- 卷期页 5:411–444 来自 Hsu et al. 2024 的参考文献表，未在出版社页面核实；arXiv abs 页没有 journal-ref。
- 附录 Table 1 在提取时排版错乱，"Locomotion"一栏的文献编号能读出来，但每篇具体是什么运动任务（仿真还是真机）没有逐篇核对。
- 代表论文均来自本综述的参考文献表；只给出编号的文献没有补写题目。
