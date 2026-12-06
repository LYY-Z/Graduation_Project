# 2018｜On Fault Detection and Diagnosis in Robotic Systems
- 作者与单位：Eliahu Khalastchi（College of Management Academic Studies，以色列 Rishon LeZion）、Meir Kalech（Ben-Gurion University of the Negev，以色列）。来自 PDF 第 1 页。
- 出处与状态：**正式发表**。ACM Computing Surveys 51(1), Article 9, 2018 年 1 月，24 页；doi:10.1145/3146389（PDF 第 1 页）。
- 链接：doi:10.1145/3146389（来自 PDF）。
- 全文获取：已读全文（出版社排版 PDF，共 24 页；正文到第 20 页，第 20–24 页为参考文献）
- 覆盖范围：机器人"故障检测与诊断（FDD）"的概念性综述，不是方法大全。两个视角：（1）机器人有哪些特性（依赖外部传感器、自主控制、规划/深思、动态运行情境、与环境交互）会让 FDD 变难；（2）三类 FDD 方法（数据驱动、模型基、知识基）各自的优缺点。**不涉及足式、轮足、轮-腿冗余、控制分配、RL 容错**（见 6b 的 0 命中）。示例平台是移动机器人、无人机、火星车、多机器人、机械臂（只一句）。注意：本文只涵盖 FDD（检测与诊断），不讲容错控制律本身。
- 本卡读法：全文精读 §1–§7（PDF 1–20 页）；参考文献只抽查了 [12]、[13]、[35]、[36]、[42]、[43]、[57]、[73]、[101]、[102]、[118]。

## 1. 这篇综述怎么给方法分类
- 论文自己的结构：§2 背景（图 1 故障分类、图 2 FDD 方法分类）；§3 从机器人特性出发（3.1 依赖外部感知传感器、3.2 自主控制、3.3 深思/规划、3.4 动态运行情境、3.5 与环境交互）；§4 从方法出发（4.1 相关综述、4.2 数据驱动、4.3 模型基：4.3.1 DX、4.3.2 FDI、4.4 知识基、4.5 小结）；§5 把两种视角合在一起的映射（图 4）；§6 研究机会；§7 结论。
- 故障分类（图 1，PDF 3 页）："Faults are subdivided into hardware, software, and interaction related faults."，另有横跨三层的"时序故障"。
- FDD 方法分类（图 2，PDF 3 页）："FDD approaches are typically divided into three categories: data-driven, model-based, and knowledge-based."
- 映射到领域族 id：数据驱动（§4.2）→ F4；模型基 FDI（观测器、参数估计、奇偶关系；§4.3.2）→ F3；DX 一致性诊断（§4.3.1）与知识基（§4.4：因果图、专家系统）→ N1-NEW-DX/知识基诊断（FTC 综述里通常不单列，见下）；"检测后用冗余/重规划"→ F2（只一句）；容错未融入控制架构 → F8（只有批评一句）；§4.2 末的"离线学习 vs 在线学习"→ F4；§3.4 情境识别（窗口、聚类）→ F4。F1、F5、F6、F7、F9、F10 基本未涉及（F10 预后仅一句，PDF 13 页）。R7 仅在 §4.2 一句提到神经网络用于机械臂（PDF 12 页）。
- 映射到主树 id：未知故障 / 区分"内部故障"与"外部事件" → L10a（原因误判）、L3（OOD）；动态情境 → L8；注入故障的真实性 → L1；计算负担 → L9 类相关。M12 / M12W / M16 / L12 / L15 **未涉及**。
- NEW id：**N1-NEW-DX** = DX（Diagnosis，AI 社区）一致性诊断：用逻辑模型，从"若所有部件都健康则观测不可满足"判故障，再选最小的"故障部件集合"解释（PDF 14 页）。**N1-NEW-KB** = 知识基诊断（因果分析、专家规则）。理由：它们是本综述的三大类之一，但与我们的 F 编号不完全对应。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述正文或参考文献表；链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F4 数据驱动 | "Data-driven approaches are model free."；用在线数据与历史正常行为做统计区分（如 PCA）；Kalman 滤波、粒子滤波、神经网络、聚类、在线滑窗（PDF 3、12–13 页） | [35] Khalastchi, Kalech, Kaminka, Lin, *Online data-driven anomaly detection in autonomous robots*, Knowl. Inf. Syst. 43(3), 2015（马氏距离 + 动态阈值）；[36] Khalastchi, Kalech, Rokach, *Sensor fault detection and diagnosis for autonomous systems*, AAMAS 2013；[43] Verma, Gordon, Simmons, Thrun, *Real-time fault diagnosis*, IEEE RAM 11, 2004（粒子滤波） | 作者认为适合机器人，因其不需要对复杂系统建模；但"诊断是巨大挑战"（PDF 13 页） | 需要数据质量；监督法要有已标注故障数据或注入故障；无监督法"generally less accurate"（PDF 12 页） |
| F3 模型基（FDI 路线） | 参数估计、观测器、奇偶关系；残差应在正常时趋零、故障时增大；"FDI approaches are very suitable for fault detection and isolation in internal components within the robot, e.g., a motor"（PDF 15 页） | [118] Trav-Massuyès, *Bridging control and artificial intelligence theories for diagnosis: A survey*, Eng. Appl. AI 27, 2014；[22] Isermann（见参考文献表） | 对内部部件（电机）较成熟；对整个机器人"less suitable"（PDF 16 页） | 需要解析模型；环境与控制软件难建模 |
| N1-NEW-DX（模型基，AI 路线） | 一致性诊断；"There are very few studies about fault detection and diagnosis for robots in the DX community"（PDF 14 页） | [73] Steinbauer & Wotawa, *On the way to automated belief repair for autonomous robots*, DX 2010；[48] Zaman et al.（ROS 自动诊断修复，见 PDF 15 页） | 作者认为经典 DX 难直接用于机器人（连续噪声数据难转成逻辑、动态性、时序、与环境交互、故障沿感知-思考-行动循环传播，PDF 14 页） | 需要逻辑模型 |
| N1-NEW-KB 知识基 | 因果分析（符号有向图）与专家系统（IF-THEN）；"The main disadvantage of causal analysis methods is their reliance on a priori fault isolation knowledge."（PDF 16 页） | 正文 [122]、[123]（题目未抄）；[124]（模糊逻辑） | 优点：快、低计算；缺点：难应对未知故障（表 2，PDF 17 页） | 需要专家规则、完整的故障知识 |
| F8（弱）FDD 与控制架构 | 一句批评：容错"typically not integrated within the control architecture"（PDF 8 页） | [57] Crestani & Godary-Dejean, *Fault tolerance in control architectures for mobile robots: Fantasy or reality?*, CAR 2012 | 作者引用 [57]：传统控制工程的容错方法"efficient but not sufficient"（PDF 11–12 页） | 无 |
| 相关综述（背景） | 执行监控综述 [12] Pettersson 2005；轮式移动机器人 FDD+FTC 综述 [13] Zhuo-hua et al. 2005；RoboCup 故障调查 [9]；UAV 模型基综述 [104] Marzat et al. | 见 §4.1（PDF 11–12 页） | — | — |

## 3. 局限与开放问题（原文引用）
作者没有设专门的"局限"一节；下面是正文各处明确写出的困难。

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F4、主树 L10a、L3 | "Robotic systems operate in dynamic physical environments and are certain to encounter unknown faults. Hence, the use of fault models alone is incomplete in the domain of robotics." | §4.3, p.14 | 机器人在动态环境中一定会遇到没见过的故障，只靠已知故障模型不够。 |
| 主树 L10a（区分故障与环境） | "An FDD mechanism is challenged to detect unknown faults and to distinguish between failed interactions that resulted from internal faults and failed interactions that resulted from exogenous events." | §3.5, p.10 | 检测机制要能分清：动作失败是机器人自己的故障，还是外部事件造成的。这与"原因误判"同类。 |
| F4、主树 L8 | "An FDD mechanism must consider that observations which are legitimate under one context might not be legitimate under another; these are contextual faults." | §3.4, p.9 | 同一个读数在这种情境下正常、在另一种情境下就是故障（例：飞行中空速为零）。 |
| F4 | "The context in which the robot operates might not be given as an input for an FDD mechanism." | §3.4, p.9 | 情境并不会被直接告诉检测机制，要自己分辨。 |
| F3、主树 L1 | "FDI approaches are less suitable for a robot as a whole, as an entire set of complex behaviors under a larger variety of contexts, some of which are unknown, would have to be analytically modeled." | §4.3.2, p.16 | 对整个机器人写出解析模型太难（情境多、有未知情境）。 |
| F4、主树 L1、L9 | "simulated faults might differ (subtly or significantly) from real faults." | §4.2, p.13 | 仿真里注入的故障和真故障可能有差别。 |
| F4、主树 L9 | "injecting a real fault to a physical robot might be preferable, this is accompanied by the risk of damaging the robot." | §4.2, p.13 | 真机注入故障更真实，但可能弄坏机器人。 |
| F4（检测延迟） | "Processing the entire data quickly and online for fault detection purposes may be impractical, and consequently, faults might be detected too late." | §4.2, p.13 | 数据太多，在线处理不过来，会检测得太晚。 |
| F4、F8 | "A computationally demanding FDD process might interfere with other processes and ironically be the cause for faults." | §3.2, p.7 | FDD 自己算得太重，反而可能引发故障。 |
| F8 | "Fault tolerance is generally considered in a very limited way, and it is typically not integrated within the control architecture of robotic systems" | §3.3, p.8 | 容错通常没有融入机器人控制架构，只是边缘处理。 |
| F2 | "recovery mechanisms are not flexible enough to manage the situations arising during complex missions" | §4.1, p.12（转述 [57]） | 恢复机制不够灵活，应付不了复杂任务里出现的情形。这是作者转述他人综述的结论，不是自己的实验。 |

## 4. 作者点名的未来方向（原文引用）
作者在 §6 "RESEARCH OPPORTUNITIES"（PDF 18–20 页）列出 5 条，都不是足式或控制层面的问题。

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| 主树 L10a（人机） | "FDD approaches concerning interaction-related faults between humans and robots should be researched." | §6, p.18 | 人机交互相关故障的检测要研究；难点之一是人类会补偿机器人的故障，使故障被"掩盖"。 |
| F4（多机器人） | "FDD for an ad hoc team of robots" | §6, p.19 | 临时组队机器人如何互相检测故障。 |
| F3、主树 L10a | "The main challenge, in our view, is the fact that there is no other plan to compare with the one the robot has." | §6, p.19 | 规划/深思层面的故障难诊断：没有第二份计划可对照，难以分清是内部故障还是计划本身有错。 |
| F2 | "FDD for improved performance" | §6, p.19 | 用 FDD 发现使团队性能下降的信念或行为，例如"教练机器人"。 |
| 开发流程 | "FDD during development-time of robotic systems" | §6, p.19 | 把 FDD 用在开发和测试阶段，降低调试时间。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **"情境（context）"要作为 FDD 的显式前提**：原领域做法 → 用滑动窗口或聚类隐式识别当前情境，并按情境换不同的 FDD 模型（决策树对情境 A，神经网络对情境 B，PDF 9–10 页）。解决什么 → 同一读数在不同情境下含义不同，混合训练会出错。搬到学习型足式需要什么前提 → 机器人数据里的情境（地形、负载、步态）真的在数据分布上可区分；不同情境下有足够的正常数据。可能对应 → L10a（把"情境变化"误判为故障或相反）、L12a。
- **"故障 vs 外部事件"区分是原领域公认的核心难点**：原领域做法 → 作者明确列为 FDD 的挑战（§3.5, p.10），但给出的解法有限（模型基 + 物理知识逻辑化，见 [113]，PDF 15 页）。前提 → 需要足够的物理先验知识。可能对应 → L10a、L15。
- **模型基用于内部部件、数据驱动用于整机**：原领域做法 → "FDI approaches are very suitable for ... internal components ... e.g., a motor"，但对整机不适合（PDF 15–16 页）；数据驱动不用建模但诊断难。混合法优点互补（表 2，PDF 17 页）。前提 → 电机/关节层有可建模的输入-输出；整机层用数据驱动。可能对应 → M12、F8、M6（显式估计）。
- **无监督在线异常检测检测"未知故障"**：原领域做法 → 作者自己的马氏距离 + 动态阈值检测（[35]）。前提 → 有一批无故障的历史数据；故障表现为相关性变化。可能对应 → M10、L10。
- **对足式的提及情况**：本综述中 "legged"、"quadruped"、"hexapod"、"walking"、"locomotion" 共 **0 次**。"wheel/rover" 共 9 次（PDF 1、2、7、11、16、20、21、24 页），只涉及"火星车"（p.1、7）、"轮式移动机器人"综述 [13]（p.11）和一个电机例子（p.16）。**没有任何足式、轮足、锁死/自由摆动关节、冗余分配内容。**

## 6b. 专项检索
（计数基于 R_P20.txt，含参考文献；"p." 为 PDF 页）

| 关键词组 | 命中数与位置 | 原文说了什么 |
|---|---|---|
| redundan* / over-actuat* / functional redundancy | redundan 5 次（p2、3、10、12、24）；over-actuat 0；functional redundancy 0 | p.2 逐字："This diagnostic information can be used for recovery or for decision-making purposes such as using undamaged redundant systems or re-planning [11]."（这是全文唯一把冗余当作恢复手段的一句，没有展开）；p.3 "analytical redundancy"（模型基 FDI 的概念，不是执行器冗余）；p.10 "Early research considered swarm robotics to be fault tolerant due to the inherit redundancy in such a system [101]. Recent research [102] shows that faulty robots can and will significantly affect healthy robots and lead to task failure."（群机器人冗余并不自动保证容错）；p.12 "analytical redundancy" 指 UAV 模型基综述。 |
| control allocation / reallocation / effectiveness matrix | "allocation" 1 次（p23，是参考文献 "multirobot task allocation"） | **未提及** 控制分配、效能矩阵。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator 11 次（p3、4、11、12×2、15、16×2、17、20、21）；stuck / lock 0 | 都是泛指："hardware components (such as sensors and actuators)"（p.4）；p.16 "actuators of robots [120]" 只作为"FDI 在机器人领域有大量工作"的例子；p.20 参考文献 [11] 标题为"robot manipulators with actuator failures"。**没有讨论具体的执行器故障类型（锁死、失效、效能下降）**。 |
| wheel* / wheeled-legged / in-wheel / rover | wheel/rover 共 9 次，见 §6 末条；wheeled-legged 0；in-wheel 0 | §4.1（p.11）转述 [13]："a survey of the state-of-the-art in fault detection and diagnosis for fault tolerant control of wheeled mobile robots (WMRs) under unknown environments"，列出 "multiple model-based, particle filter-based, and sensor fusion-based approaches, as well as layered fault tolerant architecture"；p.16 例子："a wheeled mobile robot with an electrical motor. The motor is relatively easy to model"（用来说明电机好建模、机器人整体决策难建模）。 |
| legged / quadruped / hexapod / walking / locomotion | **0** | **未提及**。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0（"fault isolation" 作为过程有出现） | 没有形式化的可诊断性/可隔离性/可检测性分析。"Fault isolation is the process of selecting (minimal) sets of components which, if regarded as faulty, may explain these inconsistencies"（p.7、14，定义）。 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI error | false alarm 0；misdiagnos 0；false positive 0；"missed" 2 次（p3、11，指 "missed deadlines"，即软件时序故障，不是漏检）；"delay" 仅出现在参考文献 | 没有讨论误报、误诊、漏检带来的代价。唯一相关的是对"检测太晚"的描述（p.13，见 §3 引文）与"快速、在线检测"的要求（p.7："faults have to be quickly detected (and handled) as they occur, rather than retrospectively after the operation has ended"）。 |
| learning-based / reinforcement learning FTC | "reinforcement" 1 次（p20，参考文献 [17] Kober et al., *Reinforcement learning in robotics: A survey*）；"learning" 23 次，几乎都指监督/无监督/在线学习做 FDD | **没有强化学习做容错的内容**。机器学习被讨论为 FDD 模型的来源（PDF 7–8、12–13 页）：离线学习"produces a static model, which may not fit new behaviors"；在线学习"increases the computational load but produces a dynamic model"（p.8）。 |

## 7. 可信度标注
- 读的版本：ACM Computing Surveys 正式版（出版社排版 PDF，24 页）。引文来自 R_P20.txt；页码为 PDF 页，与 ACM 页眉（"9:N"）的末位大致一致（PDF 1 = 9:1）。
- 精读：PDF 1–20 全部；略读：第 20–24 页参考文献（只抽查所列 11 条）。
- 该综述发表于 2018 年，不包含此后的学习型 FDD、深度学习或 RL 容错工作；其"数据驱动"一节主要是统计/传统机器学习。
- 原文内部的小问题（不影响本卡）：§3.4 的 "Unmanned Ariel Vehicle"（"Aerial" 拼写错）；第 18 页引用 "Section 3.4" 指 HRI 的研究机会，但 HRI 实际在 §3.5（p.10）。
- §4.1（p.11–12）中 Crestani 等的三点结论是作者**转述**他人综述的结论，卡里已标注为"转述 [57]"。
- 引文的"区分故障与环境变化"：作者在 §3.1.1、§3.4、§3.5 三处各从不同侧面提到（传感器预期、情境、外部事件），我们只摘了 §3.4 和 §3.5 两处。
