# 2026｜Fault diagnosis and fault-tolerant control of in-wheel motors: a review
- 作者与单位：Zikang Liu, Deqiang He（通讯作者）, Yuan Xu, Zhenzhen Jin。广西大学机械工程学院（含广西制造系统与先进制造技术重点实验室等）；Jin 另属桂林电子科技大学广西精密导航技术与应用重点实验室。来自 PDF 第 2 页作者栏。
- 出处与状态：正式发表（期刊 Topical Review）。Meas. Sci. Technol. 37 (2026) 282002，DOI 10.1088/1361-6501/ae80f0。PDF 第 2 页：收稿 2026-03-25，修改 2026-06-18，录用 2026-06-23，发表 2026-07-14。
- 链接：https://doi.org/10.1088/1361-6501/ae80f0 ；arXiv：无。
- 全文获取：已读全文（期刊 PDF，共 47 页：封面 1 页 + 正文 39 页 + 参考文献约 7 页；按 PDF 页码引用，期刊页码 = PDF 页码 - 1）。
- 覆盖范围：电动车轮毂电机（IWM，永磁同步电机 PMSM）从"故障机理 → 故障诊断 → 容错控制（FTC）→ 诊断与控制一体化（IDC）"的全链条综述。重心在电机本体、逆变器、传感器这一层的故障与补偿；整车层面的"坏一个轮子，把转矩分给其余轮子"只占很小一段（§5.3.3 第 (2) 小点，约半页）。完全不涉及足式或轮足机器人。
- 本卡读法：精读摘要、§1、§3（故障分类）、§5 全部（FTC 建模、PFTC、AFTC、IDC/HFTC）、§6、§7；§4（诊断方法，信号/模型/数据驱动）读了开头、4.1、4.3 起始、4.4.3 与表 3 的总结；参考文献只用关键词检索。

## 1. 这篇综述怎么给方法分类
作者自己的章节结构（PDF 第 4 页给出路线图，第 5 页图 1）：
- §2 IWM 结构（PMSM）；§3 故障类型：3.1.1 机械故障（轴承、偏心、不对中）、3.1.2 电气故障（定子匝间短路 ITSC）、3.1.3 退磁故障。
- §4 诊断方法：4.2 信号分析（时域、频域、时频域）、4.3 模型基（解析：参数估计/状态观测器；数值）、4.4 数据驱动（4.4.1 浅层机器学习、4.4.2 常规深度学习、4.4.3 新兴 AI 架构：注意力/Transformer、图神经网络 GNN、物理信息神经网络 PINN）。
- §5 FTC：5.1 面向 FTC 的故障建模（传感器、执行器即逆变器、电机本体、统一模型）；5.2 被动容错 PFTC（滑模 SMC、自抗扰 ADRC、H∞）；5.3 主动容错 AFTC（5.3.1 传感器故障、5.3.2 逆变器开路的拓扑与控制重构、5.3.3 退磁与电气故障的转矩补偿，含"多电机协同转矩分配"、5.3.4 把诊断输出映射到 FTC 重构）；5.4 智能协同与混合 FTC：5.4.1 IDC 架构、5.4.2 混合切换。
- §6 挑战与展望（6.1 模型轻量化与边缘计算、6.2 仿真到实机迁移与数字孪生、6.3 诊断-控制协同与实时闭环、6.4 多物理场耦合与协同容错）；§7 结论。
- 作者把 FTC 分成"被动、主动、混合"三类（PDF 第 27 页）。

对应领域族 id：§5.2 → F1；§5.3 + 5.3.4 → F2、F5；§4.3 → F3；§4.4 → F4；§5.4.1 里的 DRL → F6；§5.3 与 §5.4.2 里的延迟/误判讨论 → F8；故障严重度估计 → F10；§5.3.3(2) 与 §5.3.4 的转矩再分配 → A4（只有一两个公式，且无约束）；§5.3.4 的"参数估计更新分配约束" → A6（只是一句话）；§5.3.3(2) 里 MPC 加 DRL 自适应权重 → A8（一个例子）。
对应主树 id：M12（车辆版的执行器容错）、M12W（"其余轮分担转矩"是它的车辆原型）、L5、L10/L10a、L15、M9（回退到保守策略）。
本综述特有、其他邻域卡没有的做法，写成 N6-NEW：
- N6-NEW-001 电机/逆变器内部层的故障建模与补偿（匝间短路、退磁、IGBT 开路；谐波电流注入、降额运行）。与足式的"关节力矩上限下降"在概念上同层，但机理特异，见第 6 节。
- N6-NEW-002 诊断输出的三元映射：故障类型决定 FTC 模式，严重度决定重构幅度，参数估计更新模型或分配约束（§5.3.4, p36）。
- N6-NEW-003 混合切换 "stability first, precision next"：先用被动鲁棒控制兜底，诊断可靠后再切到主动重构（§5.4.2, p38）。
- N6-NEW-004 置信度门控回退：诊断模型同时输出置信度，不够就自动切回保守的被动容错（§6.3, p39）。

## 2. 方法族与代表论文
（[综述引用]；参考文献编号取自综述；DOI/链接综述中只给了期刊卷页，未核链接则写"链接未核"。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| F1 被动容错 | SMC / ADRC / H∞：把故障当不确定性或扰动，不需要实时故障信息 | Hu et al. [187]（分数阶积分滑模）；Wang et al. [188]（固定时间滑模 + 自适应补偿）；Shen et al. [196]（半马尔可夫跳变 + H∞）。均仅有综述中的作者和序号，链接未核 | 综述称是"safety redundancy"，但有性能上限：滑模抖振；H∞ 保守 | 需要较完整的（线性化）模型；只能处理预设的有限故障集（p32） |
| F2/F5 主动容错与重构 | 传感器虚拟化、逆变器拓扑切换、降额运行、谐波电流注入补偿转矩脉动 | Chen et al. [100]（CKF 虚拟传感器）；Zhang et al. [201]（五桥臂拓扑电流重构）；Guo et al. [206]（谐波注入，铜损最小）。链接未核 | 综述称是应对中重度故障的"important approach"，同时"Strongly depends on diagnosis accuracy and reconfiguration reliability"（表 4, p28） | 需要诊断给出故障类型/位置/严重度（p32）；部分方法需要改硬件（冗余桥臂） |
| A4 多电机转矩再分配 | 总需求转矩等于四电机之和；一台电机受限时，其余健康电机加一个增量 ΔT（式 24-25） | Wang et al. [208]（模糊逻辑补偿不平衡转矩，隔离故障电机）；Zhou et al. [209]（MRAC 在线辨识前后轴轮胎侧偏刚度后再分配）；Deng et al. [210]（MPC + DRL 自适应调目标函数权重）。链接未核 | 综述只写成"unique advantage"，没有评价成熟度；结论处称这一块"still requires deeper investigation"（p40） | 只给了总转矩守恒式，没有写约束、饱和、轮胎极限，也没有显式的效率矩阵（见 6b） |
| F6 / A8 学习型容错 | 把 DRL 作为"自适应调节器"调参，或端到端从误差映射到逆变器电压矢量 | Dong et al. [219]（DRL 自适应调反馈/前馈带宽因子）；Bhattacharjee et al. [220]（DDPG 端到端电压矢量）；Deng et al. [210]。链接未核 | 综述称 "Frontier research"；同一句又称"has already been widely applied"（p37），无具体统计 | 作用对象是电机电流/电压环或分配权重，不是整车运动策略 |
| F3 模型基 FDI | 观测器残差，参数估计（短路改变电阻电感，退磁降低磁链） | Kang & Yao [96]（匝间短路隔离与估计）；Zezula et al. [95]。链接未核 | 物理意义清楚，依赖模型精度与参数校准（表 3, p26） | 需要精确电机模型；受温度和参数漂移影响 |
| F4 数据驱动 FDI | 浅层 ML、CNN/RNN、Transformer、GNN、PINN | Yu et al. [157]（首个 Transformer 用于 PMSM 匝间故障）；Bacha et al. [172]（Transformer + PINN）。链接未核 | 综述自评："usually require large amounts of representative data"（p26） | 需要大量带标签的故障数据；极端故障数据稀缺（p38） |
| F8 IDC 一体化 | 把诊断结果（类型、严重度、参数）直接送进控制律，绕开"先诊断后切换" | Velarde-Gomez & Giraldo [215]（PINN + 精确反馈线性化）；Wang et al. [217]（SMO 诊断 + LSTM 信号重构的分层 FTC）。链接未核 | 综述定位为趋势和研究热点，称实验验证与功能安全协同仍需研究（p38） | 要求诊断延迟与控制周期同量级（§6.1, p38） |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F8, L10a | "In practical applications, diagnostic delay, uncertainty, and even misjudgment remain difficult to eliminate completely." | §5.4.2, p38 | 作者承认诊断总会有延迟、不确定和误判，主动容错只能建立在"不完美的诊断"之上。 |
| F8, L10a, L5 | "Once a misjudgment occurs, it may trigger unpredictable system behavior." | §6.3, p39 | 误判一旦发生，诊断结果会直接改控制策略，后果难以预料（这一句是对"误诊代价"最直接的陈述，但没有量化）。 |
| F8 | "delayed diagnostic information may lead to late control reconfiguration, inaccurate torque redistribution, increased torque ripple, and degraded vehicle stability." | §5.3.3(2), p35 | 诊断晚了，转矩再分配就不准、车辆稳定性变差（定性描述，没有给延迟数值）。 |
| F1 | "PFTC trades nominal dynamic performance for robustness and can only handle a limited set of predefined faults." | §5.2.3, p32 | 被动容错用平时的性能换鲁棒性，只能对付事先设定的少数故障。 |
| F6, L13, L10 | "There is an inherent tension between the black-box nature of DL models and automotive functional safety standards." | §6.3, p39 | 深度学习是黑箱，与车规功能安全要求的确定性、可验证、可追溯有矛盾。 |
| A4, M12W | "fault-tolerant coordination under distributed multi-motor drive conditions still requires deeper investigation from the perspective of integrated vehicle dynamics and low-level control coordination." | §7(4), p40 | 多电机之间怎么协同容错，作者明说还没做深，是"未解决"而不是"已解决"。 |
| L15 | "internal faults in IWMs often occur together." | §3.1.3, p9 | 电机内部故障常常一起出现（如匝间短路引起局部高温再引起退磁）。 |
| L1, L3 | "Data scarcity and distribution shift are the core issues limiting the wider application of intelligent diagnosis methods in IWM systems." | §6.2, p38 | 诊断模型的核心瓶颈是故障数据少、台架数据与真实路面数据分布不同。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L10, U5, M9 | "uncertainty quantification methods should be introduced to enable the diagnostic model to provide confidence levels alongside fault judgments. When the confidence level is insufficient, the system can automatically switch to a conservative passive fault-tolerant strategy" | §6.3, p39 | 诊断模型要同时给出置信度；置信度不够就自动切回保守的被动容错。 |
| L10a, F7 | "At the diagnosis level, constructing a multimodal perception and joint diagnosis framework by fusing multiple sources of information, such as current, vibration, and temperature, will help distinguish environmental disturbances from actual faults." | §6.4, p39 | 用电流、振动、温度多路信号一起判断，才能把"环境扰动"和"真故障"分开（这是综述里唯一一处明确谈区分扰动与故障，只是方向，没有方法）。 |
| A9, M12W | "the redundancy inherent in distributed-drive architectures should be fully exploited to coordinate the drive, braking, steering, and suspension systems, thereby achieving cross-system coordinated fault tolerance" | §6.4, p39 | 要把驱动、制动、转向、悬架一起协调来容错（异类执行器互相顶替，属功能冗余，仍是未来方向）。 |
| F8 | "Possible solutions include fast observer-based fault estimation, lightweight diagnostic models for edge deployment, delay compensation methods, Smith predictors, and MPC frameworks that explicitly consider computation or actuation delays." | §5.3.3, p36 | 对付诊断到控制的延迟，可以用快速观测器、轻量模型、延迟补偿、Smith 预估器、显式考虑延迟的 MPC。 |
| L1, F4 | "the development of digital twin systems for IWMs is considered an important future direction." | §6.2, p39 | 用数字孪生生成极端故障数据，再做迁移学习/域适应，缩小仿真与实车差距。 |
| F6 | "using reinforcement learning to realize implicit fault-tolerant regulation, thereby enabling near-real-time self-healing control." | §7(3), p40 | 用强化学习做"隐式容错调节"，实现近实时的自愈控制（作为 IDC 的一条路线提出，没有给结果）。 |

## 5. 与上一篇综述相比
由主编者补。（本文 §1 p3 自述的对比对象：Nandi 2005、Vashishtha 2025、Bhuiyan 2020、Çelik & Kara 2025 等电机诊断/容错综述；它们多不针对 IWM，且诊断与 FTC 分开讲。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（全文 txt，含参考文献）："legged" 0、"quadruped" 0、"hexapod" 0、"walking" 0、"locomotion" 0、"humanoid" 0、"wheeled" 0；"robot" 4 次，全在参考文献标题（[36] 机器人关节伺服诊断综述；[144] 工业机器人电机预测性维护；[178] 协作机器人混合 FTC；[213] 工业机器人 FTC）；正文 0 次。结论：综述本身与足式、轮足完全无关，只有车辆。
- 想法 1（A4 + F10：诊断输出三元映射）。原领域做法：诊断给出故障类型、严重度和参数估计，分别决定 FTC 模式、重构幅度、更新分配约束（§5.3.4, p36）。→ 解决：避免"一刀切"的应对，也避免"补偿不足或过度重构"。→ 搬到学习型轮足需要：有能输出严重度（连续量）的估计器，且策略或分配层能接收它；本综述没给估计器是否可靠的分析。→ 主树 M12W、L10a。
- 想法 2（F8 + N6-NEW-003：被动兜底、主动后切）。原领域做法：混合 FTC 先让被动鲁棒控制保安全，诊断可靠后再逐步切到主动重构，对付诊断延迟与误判（§5.4.2, p38）。→ 解决：诊断未就绪或可疑时不至于失稳。→ 搬到学习型需要：一个训练时就覆盖各类故障的"保守默认策略"，以及判断"诊断何时可靠"的信号。→ 主树 L10a、M9、M11F。
- 想法 3（N6-NEW-004：置信度门控回退）。原领域做法：诊断模型附带不确定性，低于阈值自动回到保守被动策略（§6.3, p39，仅为方向）。→ 解决：深度诊断是黑箱，错判代价高。→ 前提：能可靠估计诊断的不确定性；综述自己没有实现。→ 主树 L10、L10a、M10。
- 想法 4（A4：多电机转矩守恒再分配）。原领域做法：总需求转矩 = 各轮转矩之和，一台受限时其余台各加增量（式 24-25, p35）。→ 解决：保持总牵引力与横摆稳定。→ 搬到轮足需要：把"各轮转矩之和"换成"各腿关节与轮对机体力/力矩的贡献"，并加入饱和、接触和摩擦约束；这些综述都没写。→ 主树 M12W。
- 想法 5（F6：RL 只调分配权重或带宽）。原领域做法：MPC 算横摆力矩与纵向力，DRL 只在下层调"转矩分配目标函数的权重"（Deng [210], p35）。→ 解决：保留可解释的上层，把学习限制在小范围。→ 前提：已有显式的上下层分层；在端到端学习的足式策略中需另设接口。→ 主树 M12W、M8。
- 本综述未提及：可达力集/功能极限（A5）；诊断性（可诊断、可隔离，F7）的形式化分析；对误诊/延迟做注入式实验；轮足、腿式；故障后降级与优先级（A7）。

## 6b. 专项检索
（检索范围：全文 txt；"正文"指不含参考文献表，"全部"含参考文献。正文页以 PDF 页码标注。）

| 关键词组 | 命中数（正文 / 全部） | 文本说了什么 |
|---|---|---|
| redundan* | 23 / 24 | 多数是传感器的"硬件冗余/解析冗余（虚拟传感器）"（p33-34）与逆变器冗余桥臂（p34）。涉及车辆层的只有两处："exploiting the inherent hardware redundancy of multi-motor systems"（p35，Wang et al. [208]）与 §6.4 要求把驱动/制动/转向/悬架冗余协同（p39）。 |
| over-actuat*、functional redundancy | 0 / 0 | 未提及。 |
| control allocation / reallocation / redistribution | 11 / 11 | 仅在 §5.3.3(2) p35、§5.3.4 p36 与 §1 p3 出现。p36："torque allocation or direct yaw moment control can redistribute driving or braking torque among healthy wheels."（一句话带过）。p3 的缺口陈述见第 3 节。 |
| effectiveness matrix | 3 / 3 | 只出现在 p28（传感器效能矩阵 Fs，fi 取 0 到 1）与 p30 的统一模型：式 13 中 "BFa u(t)"，"Fa denotes the actuator effectiveness matrix"。作者把它作为故障统一建模的符号，没有用于转矩再分配（式 24-25 中没有 Fa）。 |
| actuator fault / failure / lock / stuck / loss of effectiveness | 3 / 4；lock/stuck 1 / 1；loss of effectiveness 0 / 0 | "actuator" 在本文基本指逆变器（§5.1.2, p28：IGBT 开路，当相电流出现半波整流）；"锁死/卡死"几乎不出现（唯一一处 "locked" 是"诊断中锁定故障"，p33）。没有"失去有效性/效率下降"这个说法。 |
| wheel*、in-wheel、rover | 48 / 70；IWM/in-wheel 153 / 171；rover 0 / 0 | 全是车辆轮毂电机语境。 |
| legged、quadruped、hexapod、walking、locomotion、wheeled-legged、humanoid | 各 0 / 0 | 完全未提及。 |
| diagnosab* / isolab* / detectab* / identifiab* | 各 0 / 0 | 未提及，没有可诊断性、可隔离性的形式化讨论。（"isolation"（隔离）作为动作词出现：p3、p34、p36；"fault isolation"在 p3 的定义里：确定故障位置和类型。） |
| false alarm / misdiagnos* / missed detection | 各 0 / 0 | 未提及这些词。 |
| misjudg* | 3 / 3 | p38："even misjudgment remain difficult to eliminate completely"；p39："Once a misjudgment occurs, it may trigger unpredictable system behavior."；p39："diagnosis methods based on a single signal dimension prone to misjudgment"。 |
| detection / diagnostic delay、latency | 2 / 2；latency 6 / 6 | p27："providing a certain degree of safety redundancy during diagnostic delays or at the early stage of faults"（PFTC 的价值）；p35-36："can introduce an additional phase lag into the motor drive system, which may reduce the phase margin and gain margin"（定性，无数值）；p38 要求诊断推理延迟与控制周期（"several tens of microseconds"）同数量级。 |
| FDI / FDD | 3 / 3；FDD 10 / 10 | 当作模块名使用；p36："Conventional FTC systems typically treat FDD and FTC as independent modules, with FDD only outputting discrete fault flags." |
| 电机故障 vs 路面/轮胎打滑 | friction/adhesion 3 / 3；slip 0 / 0；tire/tyre 5 / 5 | 没有"打滑/附着"词。路面只以"振动、冲击"形式作为干扰诊断信号的噪声（p3、p11："road excitation and tire ... wheel vibration may contaminate vibration and acoustic signals"）。区分环境与故障的唯一明确表述是 §6.4 p39 的未来方向（见第 4 节）。另外 p32："ADRC does not need to distinguish the source of the disturbance. This characteristic of rejecting disturbances without explicitly identifying them..."，即把区分问题绕过去。 |
| 误诊/延迟的代价 | — | 全是定性：p3："Once a fault occurs, it can seriously degrade vehicle dynamic performance and driving safety."；p35 与 p39 见第 3 节。没有任何数字、实验或仿真曲线。 |
| learning-based / RL / DRL | learning-based/data-driven 23 / 25；reinforcement 或 DRL 9 / 11 | §5.4.1 p37 与 §6、§7(3) p40 见前文。DRL 被列入 §4.4.3 标题所在段的"emerging AI architectures"（p22）但该节正文只展开了 Transformer、GNN、PINN，没有 DRL 小节。 |
| robot | 0 / 4 | 正文不出现；见上。 |

## 7. 可信度标注
- 版本：期刊正式版 PDF（Meas. Sci. Technol. 37:282002，Topical Review），不是预印本。PDF 第 1 页注明从 IP 163.125.205.80 于 2026-12-06 下载。
- 全文读到：第 1-8、10-11 页部分、27-40 页全部精读；第 9、15、22-26 页读主体；第 12-14、16-21 页（信号/模型/浅层与深度学习诊断）仅用关键词与小结检索，未逐页精读。参考文献页（41-47）只做检索。
- 提取质量：用 R_ 顺序版；公式中的希腊字母、delta、tau 等符号丢失，所以式 25 的"ΔT"、延迟"τ"在引文里被省略或改写，未作为引文使用。参考文献 [36][144][178][213] 中的 "robot" 来自提取文本。
- 一处自相矛盾：§1 p4 路线图写"section 6 concludes"，而正文实际是 §6 挑战与展望、§7 结论；本卡按正文标题。
- 未能验证：综述中引用的各论文 DOI/链接（本卡没有逐一打开）；综述对"widely applied"的 DRL 容错没有给出具体数字，本卡未另行核实。
