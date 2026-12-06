# 2013｜Control allocation—A survey
- 作者与单位：Tor A. Johansen、Thor I. Fossen，Department of Engineering Cybernetics, Center for Autonomous Marine Operations and Systems, Norwegian University of Science and Technology（挪威科技大学，特隆赫姆）。单位来自全文首页（p.1）。
- 出处与状态：正式发表（期刊版 PDF）。Automatica 49 (2013) 1087–1103；2011-11-23 收稿，2012-07-04 修改，2012-11-02 接收，2013-03-21 网上发表；DOI 10.1016/j.automatica.2013.01.035（页眉与首页脚注一致）。首页注明"The material in this paper was not presented at any conference"。
- 链接：正式版 https://doi.org/10.1016/j.automatica.2013.01.035 ；未见 arXiv 版。
- 全文获取：已读全文（期刊 PDF，共 17 页：正文 p.1–14，p.14–17 为参考文献与作者简介）。引用页码均为 PDF 页码（期刊页码 = PDF 页码 + 1086）。
- 覆盖范围："控制分配"（control allocation，把上层控制器要的总力/总力矩分给多个冗余执行器的一步）的经典大综述，覆盖线性与非线性效应器模型、约束优化求解，以及航空航天、船舶、汽车、其他机器人的应用。作者自称是"主观综述"，不求文献完整（p.1）。不讲故障诊断本身，不讲学习方法；足式机器人只在 §4.4 有一小段（共约 6 行）。
- 本卡读法：精读摘要、§1–§2（尤其 §2.2.6 动态与容错）、§3.3（Lyapunov 自适应分配）、§4.3.1/4.3.4/4.4（汽车、移动机器人、足式）、§5 结论；略读 §2.2.3–2.2.4 的 LP/QP 公式推导与 §4.2 船舶细节（只取与容错/优先级相关的句子）。

## 1. 这篇综述怎么给方法分类
- 总体结构（作者自己的章节号）：§1 引言（1.1 过驱动机械系统；1.2 控制分配简介；1.3 视角）→ §2 线性效应器模型（2.1 无约束；2.2 有约束：2.2.1 重分配伪逆与菊花链、2.2.2 直接分配、2.2.3 线性规划 LP、2.2.4 二次规划 QP、2.2.5 显式（多参数规划）解、2.2.6 动态与容错）→ §3 非线性效应器模型（3.1 非线性规划、3.2 混合整数规划、3.3 动态寻优（Lyapunov）、3.4 直接非线性分配）→ §4 应用（4.1 航空航天；4.2 船舶/水下/海工；4.3 汽车与地面车辆，含 4.3.4 移动机器人；4.4 其他领域，含足式行走机器人）→ §5 结论。摘要把全部方法分成"两大类：基于线性模型 / 基于非线性模型"（p.1）。
- 三层结构是本文的核心框架（p.1–2，Fig. 1）：高层运动控制给出"虚拟控制量"（virtual control effort，即想要的合力/合力矩）→ 控制分配把它拆给各个效应器（effector，如舵面、推进器、轮胎）→ 低层控制每个执行器（actuator）。
- 对应领域族 id：
  - A1 线性/伪逆分配：§2.1、§2.2.1（重分配伪逆）。
  - A7 降级与优先级：§1.2（不可行时"degrade ... objectives"、权重 Q 排优先级）；§2.2.1 菊花链（分组按优先级）；§2.2.2 直接分配（保持方向、"graceful degradation"，p.10）；§4.2.1（船舶偏航优先，p.11）。
  - A5 可达集/可行性：§2.2.2（attainable set A / AMS，直接分配把指令缩放到可达集边界，p.5）；§1.1 末尾"可行性缺失应交给高层运动控制处理"（p.2）。
  - A2 约束优化分配：§2.2.3（LP）、§2.2.4（QP）、§2.2.5（显式 PWL 解）。
  - A4 容错控制分配：§2.2.6（故障 → 改 B 矩阵/约束/权重）；§4.1.1、§4.1.2、§4.3.1 中的具体案例。
  - A6 自适应/在线估计执行器效率：§2.2.6 引 Casavola & Garone（参数估计 + 分配）；§3.3 Tjønnås & Johansen 自适应分配（p.9）。
  - A3 非线性/动态分配：§3.1–§3.4；§2.2.6 中的 MPC 动态分配。
  - A9 功能冗余（不同用途的执行器互相顶替）：§1.1（刹车执行器原本为制动设计，却被借来做偏航稳定，p.2）；§4.3.1（主动转向 + 主动制动组合以增加控制权限，p.12）；§4.3.2（轮毂电机兼驱动与回馈制动，p.13）。
  - A8 学习型分配：全文未涉及（见 6b）。
  - N6-NEW-001（本卡新增）：在飞机/航天器上"故障后只改分配层的约束或权重，不重设计高层控制器"这一做法（§2.2.6、§4.1.1、§4.1.2）。与 A4 重合，若主编者觉得多余可并入 A4。
- 对应主树 id：M8（学习+模型基控制中"上层求力、下层分配"的分层）；M12W（轮足执行器故障容错——本文 §4.3 的车辆/移动机器人案例是最接近的原领域对应）；M16（轮足混合）仅间接相关；M11F 间接相关（"故障后继续工作"的统一处理）。

## 2. 方法族与代表论文
（[综述引用] = 取自该综述正文或参考文献表；除 DOI 已在文中印出者外，一律"链接未核"。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| A1 线性/伪逆 | §2.1：B 不是方阵时用广义逆，有显式解 $u=(I-CB)u_p+C\tau_c$；B 秩不足（奇异、执行器失效）时可用阻尼最小二乘或 SVD 截断；饱和后简单"截断"不能保证精确分配，"no single generalized inverse ... can yield exact allocation whenever possible using simple saturation"（§2.2, p.4，转述自 Durham 1993）。重分配伪逆"simple, and often effective"但会得到明显次优解（§2.2.1, p.4） | Durham, "Constrained control allocation", J. Guidance Control Dyn. 16:717–725, 1993；Bodson, "Evaluation of optimization methods for control allocation", JGCD 25:703–711, 2002（均链接未核） | 航空工业常用；有显式解、易于验证（用伪逆作偏好向量时可做解析鲁棒性分析，§4.1.1, p.9） | 线性效应器模型 $\tau=Bu$；B 已知（可随状态调度）；满行秩（失效时才不满足） |
| A7 优先级/降级 | §1.2：指令不可达时"degrade its performance objectives"，用权重 Q 表示优先级（p.2）；菊花链分组、前一组饱和则冻结再用下一组（§2.2.1, p.5）；直接分配保持指令方向以"graceful degradation"（p.10）；船舶偏航优先（p.11） | Adams, Buffington, Sparks, Banda, "Robust multivariable flight control", Springer 1994；Buffington & Enns 1996（均链接未核） | 菊花链"often less effective"；优先级加权在航空/船舶是日常做法 | 需要人工预先给出优先级顺序或权重 |
| A5 可达集 | §2.2.2：可达集 A（航空称 AMS）= 约束优化有可行解的全部虚拟控制量；U 为多面体时 A 也是多面体，但维度高时"not trivial"（p.5） | Durham 1993（直接分配）；Durham 1994a "Attainable moments for the constrained control allocation problem", JGCD 17:1371–1373（链接未核） | 概念成熟；本文没讲在故障后如何更新 A | 线性 B + 多面体约束 |
| A2 约束优化（LP/QP） | §2.2.3–2.2.4：加松弛变量 s，保证"a feasible solution always exists"（QP，p.6）；LP 偏好用少数执行器（顶点解），QP 用全部执行器（p.6）；∞-范数使用更均衡"which also has advantages for robustness to failure"（§4.1.1, p.9）；可用上一采样的解热启动，"exceptions due to failures or abrupt command changes"（p.6） | Härkegård, "Efficient active set algorithms for solving constrained least squares problems in aircraft control allocation", CDC 2002；Petersen & Bodson 2005/2006；Bodson & Frost, "Control allocation with load balancing", JGCD 34:380–387, 2011（链接未核） | "fairly well understood and established for linear models"（§5, p.13）；"computational complexity is clearly within the capabilities of current embedded computer hardware"（§2.2.3, p.5，作者对 Bodson 2002 结论的转述） | 线性 B；多面体约束；需要估计器给出 B 与上下限 |
| A2 显式解 | §2.2.5：用多参数 QP 离线算出分段线性函数，在线查表；但内存受限，适合"B-matrix and constraint sets U and C are time invariant"、容错需求简单的情况（p.7） | Johansen, Fossen, Tøndel, "Efficient optimal constrained control allocation via multi-parametric programming", JGCD 28:506–515, 2005；Spjøtvold & Johansen, "Fault tolerant control allocation for a thruster-controlled floating platform using parametric programming", CDC 2009（链接未核） | 仅适合小问题、参数固定 | B 与约束随时间不变 |
| A4 容错分配 | §2.2.6：把已识别的故障"modeled as changes in the B-matrix of the constraints, or other parameters"；锁死执行器 = 把上下限设为锁死值，或把偏好向量设为锁死值；改伪逆权重让故障"well distributed among the fault-free effectors without reconfiguring the high level controller"（p.7） | Schierman et al., "Integrated adaptive guidance and control for re-entry vehicles with flight test results", JGCD 27:975–988, 2004（X-40A 飞行试验）；Alwi & Edwards, "Fault tolerant control using sliding modes with on-line control allocation", Automatica 44:1859–1866, 2008；Zhang, Suresh, Jiang, Theilliol, "Reconfigurable control allocation against aircraft control effector failures", CCA 2007（链接未核） | 有飞行试验（X-40A，§4.1.2, p.10）；其余多为仿真/案例；整体是"工业与研究并存" | **故障必须先被外部识别**（"When effector or actuator faults are identified"）；需要已知故障后的 B 或约束 |
| A6 自适应/参数估计 | §2.2.6：把参数估计与优化分配结合，可适应"an unknown time-varying B-matrix due to losses and faults"（p.7）；§3.3：在 Lyapunov 框架中加自适应律，稳定地估计效应器模型里的不确定参数（p.9） | Casavola & Garone, "Fault-tolerant adaptive control allocation schemes for overactuated systems", IJRNC 20:1958–1980, 2010；Tjønnås & Johansen, "Adaptive control allocation", Automatica 44:2754–2766, 2008（链接未核） | 研究阶段，汽车偏航稳定有应用（§4.3.1, p.13：估计轮胎-路面最大摩擦系数） | 效应器模型结构已知、参数未知；需要持续激励 |
| A3 非线性/动态 | §3.1：SQP 式"每个采样周期只线性化一次"；"little hope to find a general-purpose ... algorithm"（p.8）；§3.2 分段线性 → MILP；§3.3 Lyapunov 动态分配，渐近跟踪最优解、保证不破坏闭环稳定（p.8–9）；§2.2.6 MPC 分配可处理执行器动力学，但计算量"a factor of 10-20 larger"（p.7） | Johansen, Fossen, Berge, "Constrained nonlinear control allocation with singularity avoidance using sequential quadratic programming", IEEE TCST 12:211–216, 2004；Bolender & Doman 2004（链接未核）；Luo et al. 2004/2005 的 MPC 分配（链接未核） | "currently an active area of research"（§5, p.14） | 效应器模型可微/分段线性；局部极小与计算量是难点 |
| A9 功能冗余 | §1.1：同一执行器可被多个控制系统共享，如四个车轮刹车本为制动设计，被借来给横摆稳定器产生偏航力矩（p.2）；§4.3.1：主动转向 + 主动制动的组合"additional redundancy ... additional control authority"（p.12） | Hac, Doman, Oppenheimer, "Unified control of brake- and steer-by-wire systems using optimal control allocation methods", SAE 2006（链接未核）；Guvenc, Acarman, Guvenc 2003（链接未核） | 商用车辆的 ESC 已普遍使用刹车做偏航，主动转向+制动组合属较新方案 | 需要知道每个执行器对目标量的效应（刹车力单向、轮胎饱和） |
| A8 学习型分配 | 未涉及 | — | — | — |

## 3. 局限与开放问题（原文引用）
作者没有设专门的"局限"小节；下列是分散在正文与结论中的作者自陈。

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| A1/A2、F8 | "the design on the control allocation algorithm and the high-level motion control algorithm cannot always be independent." | §1.1, p.2 | "高层控制与分配可以分开设计"的模块化前提并不总成立，例如会影响闭环零动态。 |
| A5、A7 | "lack of feasibility of the control allocation should be observed and handled by the high-level motion control algorithm in order to avoid unacceptable degradation of performance in such cases." | §1.1, p.2 | 分配做不到时要让上层知道并处理，否则性能会明显变差——分配与上层之间需要"可行性"这条反馈。 |
| A4、F8 | "When effector or actuator faults are identified, they can be modeled as changes in the B-matrix of the constraints, or other parameters in the optimization problem." | §2.2.6, p.7 | 容错分配的前提是故障已经被识别出来；本文把"如何识别"当作外部问题，没有讨论识别出错或延迟。 |
| A2、A4 | "the online computer memory requirements may limit the applicability of this approach to problems where the B-matrix and constraint sets U and C are time invariant, and the requirements for fault tolerance and reconfigurability are simple" | §2.2.5, p.7 | 显式（查表）解只适合参数固定、容错要求简单的情形。 |
| A2、A3 | "it is hard to give guarantees on the maximum number of iterations and computation time needed to find the optimal solution." | §2.2.4, p.7（原文 "Like in LP, it is hard to give guarantees ..."） | 实时求解的最坏计算时间难以保证，只能接受一定次优。对应主树 L5（缺乏保证）。 |
| A3、L14 类 | "Unlike the linear control allocation case, there is little hope to find a general-purpose non-linear programming algorithm and numerical software implementation for general nonlinear allocation problems." | §3.1, p.8 | 非线性分配没有通用可靠的求解器，容易陷入局部极小。 |
| A3、L5 | "much more challenging than with linear models due to the possibility of local minimums in addition to the even stronger challenges of computational complexity, numerical sensitivity, verification and validation." | §5, p.13–14 | 非线性模型下除局部极小外，计算、数值敏感性、验证与确认都更难。 |
| A9、A3（接触/摩擦） | "This saturation level depends strongly on the ground surface and tires, both being uncertain time-varying properties to the control system." | §4.3.1, p.12 | 轮胎能产生的力随路面和轮胎变化且不可直接测，"已知 B 矩阵"的假设在地面接触系统里变弱。 |
| A3、迁移障碍 | "Nonlinearities, uncertainty and additional complexity in these approaches is to a large extent handled in the low-level controllers at each actuator/effector." | §4.3.4, p.13 | 移动机器人的分配方法把非线性与不确定性推给底层控制器，自身只做简单分配。 |

## 4. 作者点名的未来方向（原文引用）
本文无"Future work"小节；结论很短（§5，p.13–14）。以下是作者在正文和结论中明确指出的方向。

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| A3 | "it is of great interest to study control allocation for specific classes of nonlinearities and constraints." | §3.1, p.8 | 通用非线性求解器没有希望时，应研究特定类别的非线性与约束，利用结构获得收敛保证。 |
| A3、L5 | "the area of nonlinear control allocation is currently an active area of research." | §5, p.14 | 非线性分配仍是活跃研究区。 |
| A1/A2 | "Control allocation is fairly well understood and established for linear models." | §5, p.13 | 线性分配已较成熟，主要挑战在数值实现（计算量、验证与确认）。 |
| M12W 方向、A8 外的足式/仿生 | "Over-actuated mechanical design are increasing in popularity in automotive, aerospace and maritime industries, and not only humanoid walking robots, but emerging concepts like robotic snakes ... and robotic fish ... with highly redundant and over-actuated bio-inspired locomotion mechanisms will for sure benefit from further research on control allocation." | §4.4, p.13 | 作者明确预测：过驱动的仿生运动机构（人形、蛇、鱼）将受益于控制分配研究。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）

### 6a. 候选想法
- 想法 1（A4 容错分配 → 故障后只改"下层"）：原领域做法：故障识别后，把锁死执行器的上下限设为锁死值（或把偏好向量设为锁死值），或改权重让故障分摊到健康执行器，"without reconfiguring the high level controller"（§2.2.6, p.7）。解决：上层策略不重训，只在分配层处理执行器变化。搬到学习型足式需要：策略与执行器之间存在一个"虚拟控制量（力/力矩/期望加速度）→ 各关节/轮指令"的显式分配层；端到端 RL 直接输出关节目标时没有这一层。对应主树 M12W、M11F、M8。
- 想法 2（A9 功能冗余 → 异类执行器顶替）：原领域做法：本为制动的车轮刹车被借来给横摆稳定器；刹车故障时 LP 分配把任务重新分给"functioning actuators"，使车辆性能"as close as possible to the desired performance"（§1.1, p.2；§4.3.1, p.13，Hac et al.）。解决：一类执行器失效时由另一类执行器承担同一虚拟控制量。搬到轮足需要：知道轮、腿关节各自对机体力/力矩的贡献（效应矩阵），并能处理接触约束与摩擦限制。对应 M12W、M16。
- 想法 3（A5/A7 可行性与降级）：原领域做法：可达集 A 判断指令是否可行；不可行时按权重降级，直接分配保持"方向"以实现 graceful degradation（§2.2.2, p.5；p.10），并把"不可行"信号交给上层（§1.1, p.2）。解决：故障后"哪些命令还做得到、做不到时先放弃什么"。搬到学习型足式需要：把线性盒约束换成摩擦锥/接触切换约束（本文未讨论）。对应 M11F、L5、L15。
- 想法 4（A6 自适应估计效率）：原领域做法：在 Lyapunov 框架里在线估计效应器参数，同时保证闭环稳定（§3.3, p.9），汽车偏航稳定里估计最大轮胎-路面摩擦系数（p.13）。解决：执行器效率逐步变化（退化）而非突然故障。搬到学习型足式需要：效应器模型结构已知、参数未知，并有持续激励。对应 L8、L10。
- 迁移障碍（本文自述）：足式机器人"B 矩阵随接触周期时变"（§4.4, p.13）；轮胎等接触效应器饱和且不确定（p.12）；非线性分配没有通用求解器（p.8）。

### 6b. 专项检索
（统计范围：正文 p.1–14，不含参考文献；PDF 文本为 pdftotext 原序提取。）
- redundan*：12 处；over-actuat*：14 处。"functional redundancy"：0（未使用该术语）。实质内容：§1.1 列出过驱动的三条理由，首条即"Need for effector redundancy in order to meet fault tolerance and control reconfiguration requirements."（p.2）；第三条说共享执行器（四个车轮刹车）对横摆控制是冗余的（p.2）；船舶"require a high degree of redundancy to achieve the necessary fault tolerance"（§4.2.1, p.11）；船舶典型要求是单推进器失效后仍能继续作业，"Often, the worst case single point failure is loss of half of thrust capacity"（p.11）。
- control allocation / reallocation / effectiveness matrix：control allocation 约 166 处（全文题目）；"reallocation"不单独出现；"control effectiveness matrix"见 §2（p.3，"B ... sometimes called the control effectiveness matrix"），B 随状态调度、每个采样周期更新（p.3："the scheduled control effectiveness matrix B is updated at the next sampling instant"）。
- actuator fault / failure / loss of effectiveness / lock / stuck：fault/failure 相关约 12 处（见上 §2.2.6 与 §4）。"loss of effectiveness"字样 0 次，但 §2.2.6 提到"unknown time-varying B-matrix due to losses and faults"（p.7）。lock/stuck：locked 出现 3 次，均指"锁死在某位置的执行器"（§2.2.6, p.7；§4.1.2, p.10：X-40A 试验里把偏好向量设为锁死位置）；"stuck"仅指优化陷入局部极小（p.8），不指执行器。自由摆动/失电（执行器失效为零力矩、可自由摆）：未单独讨论。
- wheel*：正文 10 处；in-wheel：1 处。实质内容：§4.3.2 轮毂电机"combine drive and regenerative brake functions ... the trend is towards highly over-actuated vehicles"（p.13）；§4.3.4 移动机器人"several simple ... control allocation strategies for wheeled and legged mobile robots with active suspension"（p.13，Waldron & Abdallah 2007）。wheeled-legged（轮足）作为术语：0 次；rover：0 次。
- legged / quadruped / hexapod / walking / locomotion：legged 2 次（p.13 两处，均为"wheeled and legged mobile robots"与"Legged walking robots"）、walking 2、locomotion 1（"bio-inspired locomotion mechanisms"，p.13）；quadruped 0、hexapod 0（但参考文献里有 "six-legged walking robot"，Jung & Baek 2000，p.15）。实质内容（§4.4, p.13）："Legged walking robots require coordination of the dynamic or periodic motion of each leg. The force distributing control allocation algorithm should take into account energy-efficiency and contact friction between the leg and ground which is non-zero only for a fraction of a cycle"；"The control effectiveness matrix B is time-varying due to the cyclic contact patter of the walk."（原文拼写如此）
- diagnosab* / isolab* / detectab* / identifiab*：0。FDI 本身：只有"When effector or actuator faults are identified"（§2.2.6, p.7）和参考文献里一篇推进器分配与故障检测的论文（Indiveri & Parlangeli 2006，参考文献，p.15）。
- false alarm / misdiagnos* / missed detection / detection delay / FDI error：0 次。即本文没有讨论"故障识别错误或延迟会使分配/上层怎样"（误诊代价）。
- learning-based / reinforcement learning FTC：learning 0、reinforcement learning 0、neural 0。完全未涉及学习方法。

### 6c. 对迁移核查表（`_neighbor_transfer_check.CN.md`）相关格子的回应
只写本综述全文能支持的内容，不判断足式领域是否已做（那一栏由核查表负责）。
- T3（分层：上层出虚拟控制、下层按效率矩阵分配、故障只改分配层）：本综述正是这套框架的原出处。"This modularity allows the high-level motion control algorithm to be designed without detailed knowledge about the effector and actuator system."（§1.1, p.2）；故障改 B 矩阵/约束（§2.2.6, p.7）。同一综述也写明分层不总是成立（p.2）。
- T5（可达集/事先分析）：§2.2.2（p.5）给出可达集 A 的定义和直接分配；未讲故障后如何更新 A，未涉及足式。
- T6（降级与优先级）：§1.2（p.2）"degrade its performance objectives"；§4.2.1（p.11）偏航优先；§2.2.2（p.5, p.10）保持方向的 graceful degradation。
- T7（功能冗余）：§1.1（p.2）与 §4.3.1（p.12）有刹车、转向互相补充的汽车实例；不涉及轮-腿。
- T8（多模型/切换）：本综述未讨论。
- T17（对 FDI 延迟/误诊鲁棒）：本综述未讨论；§2.2.6 把故障当作"已识别"，只在 p.6 提到热启动会遇到"failures or abrupt command changes"。
- T18（评测指标）：本综述未提出容错评测指标。

## 7. 可信度标注
- 版本：Elsevier/ScienceDirect 期刊 PDF（Automatica 49:1087–1103），共 17 页，已读全文正文。
- 精读页：p.1–4（摘要、§1–§2.1）、p.7（§2.2.6，容错核心）、p.8–9（§3）、p.9–10（§4.1）、p.12–14（§4.3–§5）；略读 p.5–6（LP/QP 公式）、p.10–12（航天、船舶应用细节）。p.14–17 为参考文献与简介，只用来核对题名。
- 引文逐条对照提取文本核对，但：PDF 中的希腊字母、数学符号提取后丢失或乱码（如 τ、ℓ、∈），含这类符号的句子未整句引用；上表中少数句子中的 $\tau$、$u$ 公式是我按 §2.1 重写的，不是引文。
- 表中"在原领域的成熟度"一栏混合作者原话（已加引号）与我根据综述描述作出的概括；未加引号的部分是转述，不是引文。
- 综述在 2013 年前后，不含任何近十年的学习型分配或学习型容错工作；"成熟度"判断反映当时状态。
- 作者没有设专门的局限/未来工作小节，第 3、4 节所引多为分散的陈述，不是作者归纳的清单。
