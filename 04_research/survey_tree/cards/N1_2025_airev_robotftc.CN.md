# 2025｜Fault-tolerant control strategies for industrial robots: state of the art and future perspective on AI-based fault management
- 作者与单位：Zeashan Khan（通讯）、Ali Nasir、Samir Mekid（均 King Fahd University of Petroleum & Minerals, KFUPM, Dhahran, 沙特：Interdisciplinary Research Center for Intelligent Manufacturing & Robotics；Nasir 另属控制与仪表工程系，Mekid 另属机械工程系）。单位来自全文首页。
- 出处与状态：正式发表。Artificial Intelligence Review 58:362（2025），2025-07-07 接收，2025-08-30 在线发表，开放获取 CC BY-NC-ND 4.0。DOI 10.1007/s10462-025-11327-2。Semantic Scholar 引用数 42（据主编者提供）。
- 链接：正式版 https://doi.org/10.1007/s10462-025-11327-2 ；无 arXiv 版（未见）。
- 全文获取：已读全文（Springer PDF，pdftotext 提取，共 33 页，正文 1-28 页，参考文献 29-33 页；页码 = PDF 页 = 期刊 "Page x of 33"）。
- 覆盖范围：工业机器人（主要是机械臂，也含并联机构、多机器人协作）的容错控制：故障分类（含通信、软件、网络攻击故障）、被动/主动/混合 FTC、非线性控制方法、AI 方法（故障分类、故障后增益整定、学习故障后模型、MDP/POMDP 随机方法）、研究空白。作者明确说不讲故障诊断细节（§2.2）。Scopus 检索 284 篇（1981-2023），选 86 篇。没有足式或轮足内容。
- 本卡读法：精读 §2.2-2.4、§4.3、§5.2-5.3、§7（全部）、§8、§9；略读 §1 文献计量、§4.1-4.2 工业 4.0、§6 各非线性控制方法的一段式介绍。
- 注：§1 末尾的章节说明写的是 "Section II … Section V"，与实际编号（2-9）不一致；本卡按实际编号引用。

## 1. 这篇综述怎么给方法分类
- §3 故障分类：按时间（突发/早期/间歇）；按作用方式（加性 additive：叠加偏置，如传感器偏差；乘性 multiplicative：参数变化，如惯量、阻尼、增益）；按子系统（传感器、执行器：locked-in-place 卡死、hard-over 冲到极限、loss of effectiveness 效率下降、floating 自由浮动；通信：延迟/抖动/丢包；软件）。
- §4.3.1 总体分类：被动 FTCS → F1；主动 FTCS → F2/F5；混合 FTCS → F1+F2（F8）。§4.3.2 按子系统分（传感器、执行器、控制器、通信、网络攻击、软件容错）。§4.3.3 多机器人容错（任务重分配）→ R2 类（N3 任务层重规划），本卡记为 F5。
- §5 设计与实现：运动学冗余与"容错工作空间"（锁死关节后的可达区域）→ R1（N3）；§5.2 检测-隔离-重构流程 → F2、F3；Table 4（关节自由摆动/锁死、部分力矩损失、饱和）、Table 5（观测器、卡尔曼、UIO、UKF、小波、HMM、专家系统）→ F3、F4；§5.3 性能指标 → 对应主树 L6。
- §6 非线性控制（反馈线性化、滑模、自适应、反步、NMPC）→ F5。
- §7 AI 方法：§7.1 AI 故障分类 → F4；§7.2 AI 故障后增益整定 → F5/F6；§7.3 学习故障后系统模型 → F10/F6（对应主树 M14 弱相关）；§7.4 随机方法（MDP、POMDP、粒子滤波，含 RL 容错）→ F6。
- 对应主树：M12（执行器故障容错）、M8（学习+模型基，如 RL+模型基控制）、M6（故障估计）、L6（指标）、L15（多故障同时发生）。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F1 被动 FTC | 离线设计、适应性有限；靠预设鲁棒裕度应对加性故障，不做故障隔离 | Jiang & Yu 2012（主动 vs 被动比较综述，Table 3 引）；Ali, Mehmood, Iqbal, "Fault-tolerant scheme for robotic manipulator—Nonlinear robust backstepping control with friction compensation", PLoS ONE 16(8):e0256491, 2021, https://doi.org/10.1371/journal.pone.0256491 | Table 3：只对有限故障场景有效，故障存在时控制量更大 | "a class of presumed faults"：故障类要事先假定 |
| F2/F5 主动 FTC 与重构 | 实时重构控制逻辑；利用冗余关节补偿失去的运动；MRAC、自适应滑模、神经网络自适应 | Freddi et al., "A kinematic joint fault tolerant control based on relative jacobian method for dual arm manipulation systems", SysTol 2016；Anjum, Guo, Yao, "Fault tolerant control for robotic manipulator using fractional-order backstepping fast terminal sliding mode control", Trans. Inst. Meas. Control 43(14):3244-3254, 2021（链接未核） | 机械臂上研究最多；Table 3 缺点：重构逻辑计算重、滑模抖振 | §2.2 明说：本综述对主动/混合 FTC "assumed that the fault is already identified"；多需要动力学模型 |
| R1（N3）运动学冗余 / 容错工作空间 | 关节锁死后丢一个自由度，可达空间缩小，但借冗余仍可工作（Fig. 17） | English & Maciejewski, "Fault tolerance for kinematically redundant manipulators: anticipating free-swinging joint failures", IEEE TRA 14(4):566-575, 1998；Abdi, Maciejewski, Nahavandi, "A probabilistic approach for measuring the fault tolerance of robotic manipulators", ICRA 2013（链接未核） | 较成熟的经典方向（Table 4） | 需运动学冗余；区分"自由摆动"和"锁死"两种关节失效 |
| F3/F4 FDI（机器人上） | Table 5：观测器/卡尔曼/UIO/UKF 用于执行器，小波/频域用于齿轮箱，HMM/专家系统用于整机 | Capisani, Ferrara, de Loza, Fridman, "Manipulator fault diagnosis via higher order sliding-mode observers", IEEE TIE 59(10):3979-3986, 2012；Bittencourt et al., "A data-driven approach to diagnostics of repetitive processes in the distribution domain—applications to gearbox diagnostics in industrial robots and rotating machines", Mechatronics 24(8):1032-1041, 2014（链接未核） | 有大量工业应用（齿轮箱诊断） | 模型基需模型；数据基需大量数据 |
| F4 AI 故障分类 | 采集数据 → 提取特征 → 健康状态识别（Fig. 23）；SVM、模糊、神经网络、贝叶斯网络、深度学习 | Milecki & Nowak, "Review of fault-tolerant control systems used in robotic manipulators", Appl. Sci. 13(4):2675, 2023（其中归纳的五类 AI 方法，如 Tinós et al. 2007 用 MLP/RBF 检测自由摆动与锁轴故障） | "the majority of research where AI has been employed" 都在做分类 | 有监督分类要求故障列表事先确定 |
| F6 学习型 / RL 容错控制 | 无模型 RL 适合故障后动力学未知的情形；RL 与模型基控制结合；MDP 建模的学习式容错模块在 7 自由度 Panda 上测试 | Zhang & Gao, "Reinforcement learning–based fault-tolerant control with application to flux cored wire system", Meas. Control 51(7-8):349-359, 2018；Bhan, Quinones-Grueiro, Biswas, "Fault tolerant control combining reinforcement learning and model-based control", SysTol 2021, https://doi.org/10.1109/SysTol52990.2021.9595275；Yan et al., "Active fault-tolerant control integrated with reinforcement learning application to robotic manipulator", ACC 2022, https://doi.org/10.23919/ACC53348.2022.9867641 | 作者称"open area"、"fairly recent"；在机械臂上的验证是"interesting avenue" | 多为仿真或单一平台；未讨论 RL 的安全保证 |
| F5/F6 AI 故障后增益整定 | 故障改变惯量、损失力矩后需重调增益；超过一定程度需换控制律 | Stojanović 2023（液压伺服的自适应动态规划容错，题目未在本卡核）；Alsuwian et al., "Hybrid fault-tolerant control for air-fuel ratio control system of internal combustion engine using fuzzy logic and super-twisting sliding mode control techniques", Energies 15(19):7010, 2022 | 多为非机器人领域的例子，作者认为可迁移 | 故障需在"可调增益"能补偿的范围内 |
| F10 学习故障后模型 / 预测性维护 | 用深度学习预测可靠性、学故障后模型；例子在电力系统 | Rezaei et al. 2022（电容器组可靠性预测，链接未核） | 未在机器人上应用，仅作为方向 | 需要故障后数据 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F2, F8 | "For the active and hybrid FTC, it is assumed that the fault is already identified and a suitable reconfiguration is available based on several different approaches described in the subsequent sub sections." | §2.2, p.6 | 本综述讨论主动容错时直接假设"故障已被正确识别"——诊断延迟与误诊对闭环的影响在本文中被绕开了。 |
| F1 | "the control algorithm is able to handle certain disturbances and a class of presumed faults without fault isolation." | §4.3.1.1, p.12 | 被动容错只管"事先假定的那一类故障"。 |
| F8, L10 | "it is of similar importance to avoid false alarm which can induce delays in the normal operation of the manipulator." | §5.2, p.18 | 误报会打断正常运行——诊断不只是要灵敏，还要少误报。 |
| F2, L15 | "This requires precise estimation of system states both in single as well as multiple faults happening simultaneously." | §8(d), p.26 | 多个故障同时发生时的检测与状态估计是研究空白。 |
| F1, L3 | "The design of a robust controller mainly relies on prior knowledge of faults, which may not be available in all cases" | §8(b), p.27 | 鲁棒（被动）控制器依赖对故障的先验知识，这些知识常常没有。 |
| F4, L4, L3 | "they require large amounts of data and may not be suitable for all applications" | §8(a), p.27 | 深度网络诊断要大量数据。 |
| F4, L3 | "A fuzzy inference system on the other hand can provide fast response due to rule-based reasoning and does not need any training data. However, it is not adaptive and fails in the event of unforeseen conditions." | §8(a), p.27 | 规则式诊断不要数据，但遇到没想到的情况就失效。 |
| F5, L5 | "the safety tracking problem of robot manipulators with actuator faults, process faults, uncertain dynamics, and other factors has not been fully resolved" | §8, p.28 | 执行器故障+不确定动力学下的"安全跟踪"仍未解决。 |
| F5 | "It may be noted here that gain tuning is feasible for up to a certain extent." | §7.2, p.24 | 故障后调增益只能补偿到一定程度，严重故障要换控制结构。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F6, M8 | "Such methods are useful for the situations where the post-fault dynamics and the nature of the fault are unknown." | §7, p.23 | 无模型 RL 容错适合"故障后动力学和故障性质都未知"的情形。 |
| F6, M8 | "Demonstration of such techniques for implementation of FTC for robotic manipulators is and interesting avenue for upcoming research." | §7, p.23 | （原文笔误 "is and"）RL 与模型基控制结合的容错在机械臂上实证，是未来方向。 |
| F6, L10 | "Uncertainty and faults are strongly related." / "Utilization of POMDPs in FTC is an open area of research." | §7.4, p.26 | 故障与不确定性紧密相关；用 POMDP（部分可观马尔可夫决策过程：决策者看不到真实状态，只能维护信念）做容错是开放问题。 |
| F6 | "there is still a huge gap available in the FTC design of robotic systems using stochastic tools such as MDP, POMDP, and particle filtering." | §7.4, p.26 | 用随机决策工具做机器人容错仍有巨大空白，作者认为原因之一是计算复杂度。 |
| F5, F8 | "making the control law less aggressive as the state estimates are in general less reliable than the actual values of the states obtained from the sensors" | §7.2, p.25 | 传感器坏了改用估计值时，应让控制律更"温和"，因为估计不如真实测量可信——即按信息可信度调节激进程度。 |
| L15 | "multiple faults at the same time are not considered in the literature for robotic manipulators which can be considered in future works." | §9, p.28 | 机械臂文献未考虑同时多故障，是未来工作。 |
| L6, S6 | "fault injection testing to cover maximum operating conditions of the robotic manipulator could be used for FTC verification in order to provide a guarantee for fail-safe operation." | §9, p.28 | 用故障注入测试覆盖尽可能多的工况，来验证容错控制。 |
| F6, M8 | "More effective algorithms using deep learning combined with model-based control schemes are under consideration for hybrid FTC." | §9, p.28 | 深度学习 + 模型基控制的混合容错。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：检索 "legged" "quadruped" "walking" "hexapod" "locomotion" "humanoid" "biped"，计数均为 0。"mobile" 出现 5 次（含 Table 2 "Mobile robots: Equipped with wheels or tracks"、移动机器人执行器故障自适应 FTC），"quadcopter" 1 次，"UAV" 4 次；Table 4 "Whole robot" 一行提到 "balance/stability"，但没有展开。
- 想法 1｜按关节失效形式区分"锁死"与"自由摆动"，并据此计算容错工作空间（§5，Table 4，English & Maciejewski 1998）→ 解决"同一个电机故障，后果完全不同"的问题 → 搬到足式需要：明确故障模型（锁死关节 vs 断电自由摆动 vs 部分力矩损失），并分析剩余自由度还能实现哪些步态/轮式运动 → 对应 L15 复合故障、M12W 轮足故障容错、M11F。
- 想法 2｜按估计可信度调节控制激进程度（§7.2：传感器故障后改用估计值时让控制"less aggressive"）→ 解决依赖不可信估计时的过激反应 → 学习型足式需要：策略能拿到诊断/估计的可信度信号，并在训练中学会据此保守 → 对应 L10a 自信地估错、L5。
- 想法 3｜把容错建成 POMDP（§7.4）：故障状态不可直接观测，策略基于信念（belief）决策 → 解决"不确定坏了什么时如何行动"→ 学习型足式前提：故障状态被显式建模成隐变量，并能在仿真中采样故障先验 → 对应 L10、L10a、L15。
- 想法 4｜故障注入测试覆盖工况，作为容错验证手段（§9）+ §5.3 的指标集（跟踪误差、IAE/ISE、任务成功率、完成时间、策略泛化）→ 对应 L6、L12a 轮足鲁棒评测。
- 想法 5｜"增益整定只能补偿到一定程度，超过就换控制律"（§7.2）→ 提示为学习策略划定"适应能覆盖的故障范围"与"需要切换到另一种运动模式（如轮足改纯轮/纯腿）"的边界 → 对应 M12W、L11。

## 7. 可信度标注
- 全部引文来自 R_airev2025.txt（pdftotext 阅读顺序），已逐条核对；含 en dash、带重音字母的句子未引用。§7.4 一格含两段相邻原文，用 "/" 分隔，两段各自逐字。
- DOI 链接只给了参考文献表中写出 DOI 的三篇（Ali 2021、Bhan 2021、Yan 2022），其余"链接未核"。Stojanović 2023 与 Rezaei 2022 的题目在本卡未核对。
- 综述质量：以描述与列表为主，没有定量比较；"computation time is no more a challenge"（§8(a)）等判断是作者观点。主动 FTC 部分假设诊断已完成，所以 FDI 延迟/误诊对闭环的影响（F8）在本文中基本空缺；可诊断性（F7）与主动诊断（F9）未提及。
- §4.3.3 多机器人任务重分配、§4.2 工业 4.0、网络攻击与软件故障对学习型足式参考价值较低，未展开。
