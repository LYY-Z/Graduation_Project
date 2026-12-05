# 2017｜Resilient Robots: Concept, Review, and Future Directions
- 作者与单位：Tan Zhang（University of Saskatchewan 生物医学工程系，加拿大萨斯卡通）、Wenjun Zhang（通讯作者；上海大学机电工程与自动化学院；University of Saskatchewan 机械工程系）、Madan M. Gupta（University of Saskatchewan 机械工程系）。单位来自全文首页。
- 出处与状态：正式发表。Robotics (MDPI) 6(4):22, 2017，类型 Review；2017-08-12 收稿，09-18 接收，09-25 发表；开放获取 CC BY。DOI 10.3390/robotics6040022。Semantic Scholar 被引约 118 次（任务说明给出）。基金：NSF of China (No. 51375166) 与 NSERC Discovery Grant。
- 链接：正式版 https://doi.org/10.3390/robotics6040022 ；无 arXiv 版（未见）。
- 全文获取：已读全文（MDPI 开放获取 PDF，pdftotext 提取，共 14 页，正文到 p.11，之后为参考文献）
- 覆盖范围：讨论"韧性机器人"（受部分物理损伤后用自身资源恢复原有功能的机器人）的概念界定、三种恢复策略、已有韧性机器人与自重构/软体机器人、两条设计原则和未来方向。重点在硬件结构、模块连接和重构；明确排除软件故障（p.2）。学习方法只占 §3.1 的两段；没有控制理论意义上的 FDI/FTC 内容；没有轮足内容。篇幅短（正文约 10 页），参考文献 69 篇。
- 本卡读法：精读 §1、§2（概念与三种恢复策略）、§3.1（已有韧性机器人）、§3.2.3 末段（锁死/松脱关节）、§4、§5；略读 §3.2.1–3.2.2（模块化硬件、连接机构）与 §3.3（软体）。p.4 的图文在文本提取中严重错乱，本卡只引用 p.5 对 Figure 2 的完整重述。

## 1. 这篇综述怎么给方法分类
- §2 概念：把 resilience（韧性）与 self-healing、fault tolerance、robustness、reliability、survivability、dependability 等概念区分；用 FCBPSS 模型（功能-情境-行为-原理-状态-结构）推出三种恢复策略：
  - Strategy I：训练剩余系统做出新行为（换控制器、换步态）；
  - Strategy II：重新排列组件之间的连接（自重构）；
  - Strategy III：改变某个组件自身的状态（例如伸长一根杆）。
  - 以腿式机器人为例（§2.2–2.3，p.5）：断了一条腿后可以改爬行（I）、把剩余部件挪到断腿位置（II）、或伸长一个部件（III）。
- §3.1 已有韧性机器人（以 Strategy I 为主：自建模 + 进化算法、T-resilience、CPG、强化学习）；§3.2 自重构机器人（结构、连接系统、重构问题）；§3.3 软体机器人；§4 两条设计原则（功能冗余、模块化结构）；§5 未来方向。
- 对应领域族：§2 → R8（韧性定义与度量）；§3.1 → R3、R4、R5、R2（主树 M12）；§3.2、§3.3、§4 → R6（硬件冗余、模块化、可重构、软体）；§3.2.3 末段的"锁死 vs 松脱关节" → R1（这里是从模块重用角度，不是运动学工作空间分析）。R7（机械臂 FDI/FTC）没有涉及。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述正文或参考文献表；标题照参考文献表抄写。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| R4 自建模 + 进化搜索（Strategy I） | 第一个被称为韧性机器人的"黑色海星"四足：先通过几个基本动作建立内部仿真（自模型），再在仿真里用进化算法找新控制器；断一条下肢后换一种行为移动 | Bongard, Zykov, Lipson, *Resilient machines through continuous self-modeling*, Science 314:1118–1121, 2006（链接未核） | 实机演示；但综述说进化算法要在真机上做大量试验（见 §3 引文） | 需要能从少量动作数据推断出的候选自模型族；恢复后的功能可能降级（爬行代替行走） |
| R3/R4 T-resilience（Strategy I） | 用自模型把学习搬到仿真，并对"仿真与现实的差异"建模以避开不可靠的模型，大大加快计算；六足实机 | Koos, Cully, Mouret, *Fast damage recovery in robotics with the T-resilience algorithm*, IJRR 32:1700–1723, 2013（链接未核） | §4 把它当作"强韧性"例子：受损后仍是行走，功能未降级 | 需要自模型/仿真；需要若干真机试验 |
| R2 故障下重规划（容错步态） | 预先为可能的故障定义不同步态序列；CPG 策略在若干执行器失效后找高效步态；把 RL 用于自由步态生成，在失去一条腿后选更稳定的状态 | Mostafa, Tsai, Her, *Alternative gaits for multiped robots with leg failures to retain maneuverability*, Int. J. Adv. Robot. Syst. 7:33–40, 2010；Christensen, Larsen, Stoy, *Fault-tolerant gait learning and morphology optimization of a polymorphic walking robot*, Evol. Syst. 5:21–32, 2014；Erden, Leblebicioğlu, *Free gait generation with reinforcement learning for a six-legged robot*, Robot. Auton. Syst. 56:199–212, 2008（均链接未核） | 只列举，无比较 | 预定义步态需要事先知道故障类型；RL 例子为六足、单腿缺失 |
| R5 学习方法 | 多数机器人靠调控制器学行为；策略梯度运行快但易陷入局部最优 | Peters, Schaal, *Reinforcement learning of motor skills with policy gradients*, Neural Netw. 21:682–697, 2008（链接未核） | 只一句评价 | 未讨论 |
| R6 自重构 / 模块化 / 软体（Strategy II、III） | 同构与异构模块化自重构机器人、机械锁扣/磁力/被动对接等连接方式；重构包括目标构型确定、重构规划、重构调度；软体机器人可通过变形实现 Strategy III | Yim et al., *Modular self-reconfigurable robot systems--Challenges and opportunities for the future*, IEEE Robot. Autom. Mag. 14:43–52, 2007；Murata et al., *M-TRAN: Self-reconfigurable modular robotic system*, IEEE/ASME Trans. Mechatron. 7:431–441, 2002（均链接未核） | 综述认为现有自重构机器人韧性较低（见 §3 引文），软体是新兴领域 | 需要专门的硬件（模块、对接机构）；重构规划是 NP 完全问题 |
| R1 / R6 锁死与松脱关节（欠驱动韧性机器人） | 作者自己的欠驱动韧性机器人：对接系统的"钥匙"可当被动关节，也可锁在不同位置当可调连杆；于是"关节锁死"等价于可调连杆，"关节松脱"等价于被动关节，坏模块可换角色继续用 | Zhang, Zhang, Gupta, Zhang, *Design of a General Resilient Robotic System Based on Axiomatic Design Theory*, IEEE AIM 2015, pp. 71–78（链接未核） | 作者团队自己的工作；综述承认其计算/对接速度慢 | 需要专门设计的对接机构；对接需要高精度 |
| R8 韧性定义与度量 | 区分强韧性（受损前后功能相同）与弱韧性（功能降级）；韧性程度取决于恢复策略类型与数量、恢复后的功能表现、所需资源、所需时间 | Zhang, van Luttervelt, *Toward a resilient manufacturing system*, Ann. CIRP 60:469–472, 2011（链接未核） | 概念层面，没有量化指标 | 需要先定义"原有功能"是什么 |

定义原文（§2.3, p.5）："a resilient machine which can perform the same function at both a failed state and a new state is called strong resilient machine; otherwise, it is called weak resilient machine [21]."

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| R4、R3；主树 L9、L4 | "EA is costly as it requires a high number of tests on real robots even if some of the tests are useless." | §3.1, p.5 | 进化算法要在真机上做很多次试验，很多是白试，真机试错代价高。 |
| R5 | "Although the policy gradient algorithm runs fast, it could easily fall into local optima." | §3.1, p.5 | 策略梯度快但容易卡在局部最优。 |
| R3、R2；主树 L15、L3 | "If these robots are limited to recovering functions by changing behaviors--that is, they can only deal with a certain type of damage in specified ... resilience of these robots is still relatively low." | §3.1, p.6 | 只靠"换行为"的机器人只能应对特定任务里的特定损伤，韧性仍低，需要组合多种恢复策略。 |
| R6 | "the existing reconfiguration techniques cannot guarantee to provide a solution within a short time as the reconfiguration is an NP-complete problem [55]." | §3.2.3, p.9 | 自重构规划是 NP 完全问题，无法保证短时间内给出方案。 |
| R6、R1 | "most of the existing self-reconfigurable robots consist of all active joints, if one active joint does not work and becomes passive joints, the system needs to make great effort to evolve a controller for damage recovery." | §3.2.3, p.9 | 全主动关节的系统里一个关节失效变成被动关节，就要花很大代价重新进化控制器，坏模块整个作废。 |
| R1；主树 M12、L15 | "this robot can deal with two types of common failures, i.e., joints are locked and unlocked, as these two types of failures can be viewed as the adjustable link (for a failure of a locked active joint) and the passive joint (for the failure of the unlocked active joint)." | §3.2.3, p.9 | 把关节故障分成两类：锁死（变成一根定长或可调的杆）和松脱（变成不出力的被动关节），两类要用不同方式利用。 |
| R6；主树 L14 | "the accurate modeling and controlling of a soft robot is still difficult" | §3.3, p.9 | 软体机器人难建模、难控制，三种恢复策略都难用上。 |
| R6 | "most robots' resilience is restricted due to slow technological developments in the areas of hardware prototypes, actuators, and communications" | §1, p.1 | 硬件、执行器、通信的进展慢，限制了大多数机器人的韧性。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| R8；主树 L6 | "Determining resilience measurement for different robots affected by different failures. A resilience measure approach would include failure identification and function recovery in terms of time and cost." | §5, p.11 | 要有韧性的度量：既要算"认出故障"，也要算"恢复功能"花的时间和代价。 |
| R2、R3；主树 L11 | "Investigating the relationships between recovery strategies and failures, as there may be several strategies available at a point of time when a failure occurs, and one needs to find the best one." | §5, p.11 | 故障发生时可能有多种恢复办法，要研究怎样挑最好的一种。 |
| 主树 L15、L10 | "Identifying the classification of robot failures, and developing methods to predict and prevent the failures." | §5, p.11 | 先把机器人故障分类，再研究预测和预防。 |
| R4；主树 L9、L10a | "learning to predict what behavior should be avoided [68], diagnosing failures, and finding the roots of the failures is a good way to increase the resilience of a robot" | §5, p.10 | 学会预测哪些行为该避免、诊断故障、找出根因，都能提高韧性。注意 [68] 是一份网络安全报告，不是机器人论文。 |
| R5；主树 M7 | "Developing novel algorithmic approaches, such as learning-based approaches to get reliable autonomous control for resilient robots with consideration of hardware compatibility." | §5, p.11 | 用学习方法得到可靠的自主控制，并兼顾硬件。 |
| R6 | "Developing rapid design tools and fabrication recipes for low-cost but strong resilient robots; modules could switch their role when they fail." | §5, p.11 | 低成本快速设计制造，模块失效时能换角色。 |
| R8 | "Developing a relationship between resilience and other system properties such as reliability and cost." | §5, p.11 | 研究韧性与可靠性、成本之间的关系。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **把"恢复到什么程度"写成评测指标（强韧性 vs 弱韧性）**：原领域做法 → 受损后若还能完成同样的功能（例如同样速度行走）算强韧性，只能降级完成（例如改爬行）算弱韧性；韧性程度还看恢复所需的资源和时间。解决什么 → 故障恢复论文只报"没摔倒/成功率"，看不出恢复了多少原有能力。前提 → 要先定义"原有功能"（例如指令速度跟踪、转向能力）和恢复时间的起止点。可能对应 → L6 评测、L12a 轮足鲁棒评测、M11F。
- **按"认出故障 + 恢复功能"两段分别计时计成本**：原领域做法 → §5 提出韧性度量要包含故障识别和功能恢复两部分的时间与代价。解决什么 → 把"没认出来"和"认出来但没恢复好"分开，便于定位问题。前提 → 能拿到故障发生时刻与策略开始适应的时刻（仿真里容易，真机要记录）。可能对应 → L6、L10a。
- **关节故障按"锁死"与"松脱"两类分别处理**：原领域做法 → 锁死关节当作一根杆（可调连杆），松脱关节当作被动关节，两类失效的可用性不同。解决什么 → 同一个关节的两种坏法对运动的影响相反，混在一起训练或评测会掩盖问题。前提 → 仿真里能分别模拟锁死（位置固定）和松脱（零力矩）；部署时最好知道是哪一类，否则要能从行为上区分；对轮足机器人，轮电机也有"抱死"与"空转"的对应情形（这是我们的类比，综述未提轮子）。可能对应 → L15 复合故障、M12W 轮足故障容错。
- **在多种恢复策略之间挑最好的**：原领域做法 → 故障时可能同时有换行为、重排部件、改部件状态等多种办法，§5 把"选哪种"列为开放问题；§3.1 也说单靠换行为的韧性低，需要组合。解决什么 → 单一恢复策略只覆盖特定损伤。前提 → 需要事先具备多种恢复技能和一个选择准则。可能对应 → L11 多技能整合、M11F。
- **减少真机上的无用试验**：原领域做法 → 自建模把学习搬进仿真，T-resilience 再对仿真与现实的差异建模。解决什么 → 进化算法在真机上大量白试（§3 引文）。前提 → 需要能从少量真机数据建立的自模型；仍需少量真机试验。可能对应 → L9。
- 对足式机器人的提及情况（统计 S_ 文本）：legged 4 次（p.5、6、12；均为 four-legged / six-legged 字样）、walking 7 次（p.4、5、10、12）、hexapod 4 次（p.5、6、10）、locomotion 2 次（p.5、8）、quadruped 0、wheel 0。足式例子都是早期小型实验平台（Bongard 四足、Koos 六足、六足自由步态），用来说明 Strategy I；完全没有轮足。

## 7. 可信度标注
- 引文来自 MDPI PDF 的 pdftotext 输出（S_ 版式与 R_ 原始顺序对照），页码为 PDF 页（与页眉 "x of 14" 一致）。
- p.4 与 p.6–7 的图注和部分正文在提取时字符交错（两个版本叠印），本卡避开了这些位置；p.6 那条"只靠换行为"的引文中间用 "..." 跳过了乱码部分。
- 本综述篇幅短，对学习方法的评价都是一两句；"欠驱动韧性机器人 [41]、[45]、[59]"都是作者团队自己的工作，§3.2.3 与 §4 对它的正面评价带有自家倾向。
- §2.3 用 Figure 2 比较两种状态的韧性时，原文写 "the resilience of the robot in (B) is higher than the robot in (A)"，与前后文的图示标号对不上，疑为笔误；本卡未依赖这句。
- 参考文献 [68]（"learning to predict what behavior should be avoided" 的出处）是 EY 的网络安全报告，与机器人行为学习关系不大。
- 代表论文均取自参考文献表，链接均未核。
