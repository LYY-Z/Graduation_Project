# 2021｜Actuator Fault-Tolerant Vehicle Motion Control: A Survey
- 作者与单位：Torben Stolte（单作者），Institute of Control Engineering, Technische Universität Braunschweig（德国布伦瑞克）。研究在德国联邦教研部（BMBF）资助的 "UNICARagil" 项目（FKZ 16EMO0285）中完成。单位来自全文首页脚注。
- 出处与状态：预印本。arXiv:2103.13671v2 [eess.SY]，2021-07-24。首页页眉为 IEEE "TRANSACTIONS ON INTELLIGENT VEHICLES" 模板（卷期为占位符 "VOL. AA, NO. B"），并注明"This work has been submitted to the IEEE for possible publication"；未找到正式发表记录（任务说明称 Semantic Scholar 被引 6 次，本卡未另行核对）。
- 链接：arXiv https://arxiv.org/abs/2103.13671 ；正式版：未见。
- 全文获取：已读全文（arXiv PDF v2 的 pdftotext 提取，共 19 页，其中参考文献约 9 页；按 PDF 页码引用）。
- 覆盖范围：道路车辆（乘用车级）在驱动、制动、转向执行器退化及爆胎时，怎样用"其余健康执行器"保持车辆运动（功能冗余，functional redundancy：不同类型的执行器都能影响纵向/横向运动，所以能互相顶替）。核心收录 172 篇（Table I 逐篇列出执行器拓扑、退化类型、控制方法、实验类型）。明确不收：越野车、全向机器人、其他移动机器人、多于四轮的车辆、主动悬架、只在执行器内部做冗余的工作。不讲故障诊断（FDI）本身，不讲学习方法。完全不涉及足式机器人。
- 本卡读法：精读 §I–§III（退化建模与分类）、§IV（执行器拓扑）、§V（控制目标/技术/结构，尤其 §V-B 控制分配与 §V-D "用驱动/制动来转向"）、§VI（实验）、§VII（结论与展望）；Table I 只抽查与"三类执行器全有"的拓扑相关的行。

## 1. 这篇综述怎么给方法分类
- 作者按"研究者会从哪个角度找文献"组织，而不是按算法：§III 按退化类型分 9 类（爆胎；驱动/制动 4 类：零扭矩、扭矩范围缩小、非预期扭矩、车轮抱死或空转；转向 4 类：转角范围缩小、转向速率降低、非预期转角、转向零力矩即"自由摆动"）→ §IV 按执行器拓扑（前轴/后轴/全轮，是否每轮独立）→ §V 按控制方法：§V-A 控制目标（车辆动力学、横向动力学、路径跟踪、横摆角、位姿序列）、§V-B 控制技术（PID、LQR、滑模、H∞、MPC、Lyapunov、模糊、无模型自适应；非反馈类的控制分配、前馈、基于规则的重构）、§V-C 控制结构（分层/并联）、§V-D 用前轮驱动或制动差动来代替失效的转向 → §VI 实验类型与参考轨迹。
- §III 给出两种统一的退化建模：一是"集合视角"（执行器可用范围缩小，极端情况卡死为常数，常见卡在 0）；二是"效率因子视角"（每个执行器乘一个 0 到 1 之间的效率系数，再加一个附加偏置，可表示卡死、失效、效率下降）。这正是容错控制分配里"更新效率矩阵"的基础。
- 对应领域族 id：§III → F10/A4 的故障建模部分；§V-B 中的在线优化分配（OCA，44 篇）→ A2 + A4；解析分配/伪逆（ACA，22 篇）→ A1 + A4；"直接分配"（平均分或按轮胎法向力比例分）→ A1；基于规则的重构 → F5；§V-D 转向由驱动/制动代替、§I 的功能冗余 → A9；滑模、H∞、自适应等 → F1/F5；§VII 对"功能极限"的要求 → A5（只是方向，未成体系）；§VI → 主树 L6。A6（在线估计效率）、A8（学习型分配）、F4/F6（学习型）基本没有。
- 对应主树 id：M12（执行器故障容错，只是在车辆上）、M8（分层：上层运动控制 + 下层分配）；与 M16 轮足相关的是"每轮独立驱动 + 制动 + 转向"这一过驱动拓扑。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表。参考文献表为双栏排版，提取后编号与条目有错位；下列 DOI 只写我能在条目原文中看清的。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| A9 功能冗余（异类执行器互相顶替） | 驱动、制动、转向都同时影响纵向和横向运动，因此可以互相补位；"fault-tolerant vehicle motion control, which exploits functional redundancies among the actuators, is one means to achieve the required degree of fault tolerance."（摘要, p.1）；最常见拓扑是"每轮独立驱动 + 前轴转向"（§IV, p.7） | Stolte, Liao, Nee, Nolte, Maurer, "Investigating Functional Redundancies in the Context of Vehicle Automation – A Trajectory Tracking Perspective", IEEE ITSC 2018, DOI 10.1109/ITSC.2018.8569243（[126]，驱动/制动/转向全部每轮独立，MPC，位姿跟踪）；Jonasson & Wallmark, "Control of electric vehicles with autonomous corner modules: Implementation aspects and fault handling", Int. J. Veh. Syst. Model. Test. 3(3), 2008, DOI 10.1504/IJVSMT.2008.023839（[70]，三类执行器全有） | 研究已很多（"widely studied"），但以仿真为主；作者结论是"high potential"，仍需安全论证（§VII, p.10） | 需要车辆模型与轮胎模型；多数假设退化方式事先已知（见 §3） |
| A9（特例）用驱动/制动"转向" | §V-D：前轴转向失去助力后，用左右前轮驱动或制动力差产生绕主销的力矩来转动车轮（steer-by-drive / steer-by-brake）；但会影响整车动力学 | Hu et al., "Fault-Tolerant Control of FWIA Electric Ground Vehicles with Differential Drive Assisted Steering", IFAC SAFEPROCESS 2015, DOI 10.1016/j.ifacol.2015.09.686（[59]）；Kirli, Okwudire, Ulsoy, "Limitations of Torque Vectoring As a Backup Safety Strategy for Steer-by-Wire Vehicles due to Vehicle Stability Control", ASME DSCC 2017（[75]，链接未核） | 有专门一组文献，且已有人研究其局限（[75]）与对纵向动力学的副作用（[171]） | 需要特定的悬架几何前提："given that certain prerequisites with regard to suspension kinematics such as a positive mechanical trail are fulfilled."（§V-D, p.10） |
| A2 + A4 在线优化分配（重分配） | §V-B：控制分配是最常用的非反馈技术，多数作为反馈控制器下面的一层；44 篇在线求解优化，22 篇用解析解（多为伪逆） | Wang & Wang, "Fault-Tolerant Control With Active Fault Diagnosis for Four-Wheel Independently Driven Electric Ground Vehicles", IEEE TVT 60(9), 2011, DOI 10.1109/TVT.2011.2172822（Table I 中 Wang and Wang 2011 两篇之一，编号因排版错位未核）；Krüger, Pruckner, Knobel, "Control Allocation for Road Vehicles – a system-independent approach for integrated vehicle dynamics control", Aachen Colloq. 2010（[79]，链接未核） | 常用；Table I 显示多为"上层滑模/PI/MPC + 下层 OCA"的分层结构 | 需要已知执行器效率（故障后效率系数要已知或估计）；作者说综述"neglected"了故障估计部分（§V-C, p.9） |
| A1 直接/解析分配 | 平均分或按轮胎法向力比例分配；"Commonly, all direct control allocation techniques cannot directly take into account physical tire limits."（§V-B, p.9），因此有时要加规则式再分配 | Hac, Doman, Oppenheimer 系列（[54][55]，链接未核）；Moseberg & Roppenecker 2015（[103][104]，伪逆类，链接未核） | 简单、常用，但不处理轮胎极限 | 线性、无约束 |
| F5 基于规则的重构 | 离散、简单的重构，例如"disabling the non-faulty drive of an axle when the axle's other drive motor stops providing torque to a wheel."（§V-B, p.9） | Mutoh & Tomita 2007、Mutoh 2009（[106][107]，链接未核） | 工程上直观；作者认为广义上多数重构都按规则进行 | 需要事先知道故障类型与位置 |
| F1/F5 鲁棒/自适应反馈（不显式分配） | 滑模最常见，另有 Lyapunov、H∞、MPC、模糊、无模型自适应（§V-B, p.9）；部分工作不用分配层，直接由反馈律吸收故障 | Wang & Wang, "Passive Actuator Fault-Tolerant Control for a Class of Overactuated Nonlinear Systems and Applications to Electric Vehicles", IEEE TVT 62(3), 2013, DOI 10.1109/TVT.2012.2232687（编号因排版错位未核） | 多为仿真验证 | 需要车辆模型；多数假设已知故障集合 |
| A5 可达力集（仅被引用） | 正文未讨论可达集；只在 §IV 说明拓扑缩写方案时引用了一篇"全局力潜能"论文 | Jonasson, Andreasson, Jacobson, Trigell, "Global force potential of over-actuated vehicles", Veh. Syst. Dyn. 48(9), 2010, DOI 10.1080/00423110903243232（[268]） | 本文未评价 | — |
| 主树 L6 评测 | §VI：实验设置差异很大，绝大多数是 model-in-the-loop 仿真（CarSim 最常用），少量硬件在环、整车在环 | Stolte, Qiu, Maurer, "Reference Trajectories for Investigating Fault-Tolerant Trajectory Tracking Control Algorithms for Automated Vehicles", IFAC AAC 2019, DOI 10.1016/j.ifacol.2019.09.007（[269]）；Calzolari, Schürmann, Althoff, "Comparison of Trajectory Tracking Controllers for Autonomous Vehicles", IEEE ITSC 2017, DOI 10.1109/ITSC.2017.8317800（[270]，不含故障） | 作者认为目前"hardly possible"直接比较（§VII, p.11） | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F10, 主树 L3 | "Overall, researchers expect that there are more or less defined ways of how actuators degrade." | §III, p.6 | 大多数论文默认执行器怎么坏是事先知道的（例如电机故障后扭矩为零），即"黑箱式的已知故障模式"。 |
| F10 | "Still, time-varying degradations are rarely encountered in the literature covered in this survey." | §III, p.3 | 随时间变化的退化（逐渐变差、时好时坏）很少有人研究。 |
| A2, A4 | "physical actuator limitations are mostly not taken into account explicitly." | §III, p.3 | 用"附加偏置"建模故障时，多数工作没把执行器物理上下限显式放进去，只靠挑选实验数值来避开。 |
| A1 | "Commonly, all direct control allocation techniques cannot directly take into account physical tire limits." | §V-B, p.9 | 简单分配法不考虑轮胎能提供的最大力，超限时只能靠规则补救。 |
| A9 | "Of course, using wheel torques as backup steering mechanism influences the overall vehicle dynamics as these are strongly coupled with the dynamics of the steering system." | §V-D, p.10 | 用驱动力差来"转向"会连带改变整车运动，顶替不是免费的。 |
| 主树 L15 复合故障 | "if the currently accepted single fault assumption for vehicle systems [3] does not hold true for automated vehicles." | §I, p.1 | 车辆领域目前默认"同一时间只坏一个"；对无人驾驶这一假设可能不成立，功能冗余可作第二道防线。 |
| 主树 L6, L1 | "the experimental setups used for validation differ considerably in the covered literature and make comparisons between approaches difficult, even when similar topologies and degradations are used." | §VI, p.10 | 即使拓扑和故障类型相同，各论文实验条件不同，也无法比较。 |
| 主树 L1, L9 | "Researchers use model-in-the-loop experiments in the vast majority of publications" | §VI-A, p.10 | 绝大多数只在仿真模型里验证，真车实验很少。 |
| F2, F8 | "The same applies to fault estimation techniques, which are included in some publications." | §V-C, p.9 | 本综述把故障估计/诊断部分略去不谈，所以它不能回答"诊断错了或慢了会怎样"。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| 主树 L1, L9 | "advanced real world testing would increase the validity when arguing real-time capability and suitability since the majority of publications uses simulation experiments." | §VII, p.11 | 需要更多真车测试来证明实时性与适用性。 |
| A5, 主树 L5 | "investigating the limits would allow a statement under which conditions a fault-tolerant control approach fails." | §VII, p.11 | 不要只展示成功案例，要研究方法在什么条件下会失败（功能极限）。 |
| A5, 主树 L5 | "This would enable a comparison of the functional range that an approach can ensure with the functional range required by a specific application." | §VII, p.11 | 把"方法能保证的功能范围"和"应用需要的功能范围"对照，判断够不够用。 |
| 主树 L6 | "a general framework to test different approaches under otherwise identical conditions (i. e., standardized vehicles as well as reference trajectories) would be of high value for researchers and practitioners." | §VII, p.11 | 需要统一的测试框架：标准车辆模型 + 标准参考轨迹。 |
| 主树 L5 | "However, further research is required to support the mandatory thorough safety argumentation." | §VII, p.10 | 要上量产，还需要能支撑安全论证的研究。 |
| 上层规划 | "higher layers such as trajectory planning and decision making must adapt to the degradation as well." | §I 脚注 2, p.1 | 执行器退化后，不只是底层控制要变，上层轨迹规划和决策也要跟着降级。 |

## 5. 与上一篇综述相比
由主编者补。（本文 §I 自述：此前相关综述 Zhang & Jiang 2008、Johansen & Fossen 2013 "Control Allocation – A Survey"、Wanner et al. 2012、Huang et al. 2019 等只零星覆盖车辆执行器容错运动控制。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词出现次数：全文 txt 中 "legged" 0、"quadruped" 0、"walking" 0、"hexapod" 0、"locomotion" 0。"robot" 12 次，全部出现在 §II（p.2）说明"不收录"的部分及其参考文献：越野车、全向移动机器人 [15–18]、其他移动机器人 [19–21]（例如 [20] Zhang et al., "Fault-Tolerant Dynamic Control of a Four-Wheel Redundantly-Actuated Mobile Robot", IEEE Access 2019）。"learning" 1 次，只出现在一篇参考文献标题（机器学习估计胎压），正文无学习型方法。
- 想法 1（A9 功能冗余）：原领域做法是"任一执行器坏了，用其他类型的健康执行器补上它对整车运动的贡献"，例如前轮转向失效时用左右前轮驱动/制动力差来转向（§V-D, p.10）。→ 解决：不加硬件冗余也能容错，或作为第二道防线（§I, p.1）。→ 搬到轮足需要：能写出"每个执行器（腿关节、轮电机）对机体运动的贡献"，并且有足够的冗余度让剩余执行器仍覆盖所需的运动；本文也提醒顶替会带来耦合副作用和几何前提（正主销后倾拖距）。在学习型策略里，这对应"策略是否学会了用轮子顶替失效腿关节（或反之）"，需要训练中包含相应故障。→ 可能对应主树 M12W（轮足故障容错）、M11F。
- 想法 2（A4 统一退化模型）：§III 把各种执行器故障统一成"可用范围缩小"或"效率系数 0–1 + 附加偏置"，并分出 9 类（零扭矩、范围缩小、非预期扭矩、抱死/空转、转向自由摆动等）。→ 解决：给故障场景一个系统的、可枚举的清单。→ 搬到学习型足式需要：执行器级别的故障可在仿真中按这两种形式注入；前提是故障可以用"执行器输出被改写"来近似。作者同时指出文献默认故障方式已知、随时间变化的退化很少研究（§III, p.3, p.6），这也提示训练分布之外的故障形式是盲区。→ 对应主树 L15 复合故障、L3、L12a 轮足鲁棒评测（作为故障清单）。
- 想法 3（分层：上层运动控制 + 下层分配）：§V-B 显示多数方法是"上层反馈控制器算整车需要的力/力矩 + 下层在线优化分配到四个车轮"，故障后主要改下层。→ 解决：上层不需重新整定。→ 前提：已知（或估计出）故障后的执行器效率；本文略去故障估计（§V-C, p.9）。在端到端学习策略中没有显式下层，需要另行设计中间接口。→ 对应主树 M12W、M8。
- 想法 4（功能极限与统一评测）：作者建议研究"方法在什么条件下失败"，并与应用所需功能范围对照，再用标准车辆与标准参考轨迹统一比较（§VII, p.11）；还统计了参考轨迹类别（单/双移线、弯道、直线等，§VI-B）。→ 解决：容错方法之间无法比较、只报成功案例的问题。→ 搬到轮足需要：一套标准故障清单 + 标准运动任务 + 失败边界的度量（例如在多大故障程度下仍能完成任务）。→ 对应主树 L6、L12a 轮足鲁棒评测、L5。
- 本综述未提及：可达力集的在线计算（只引用了 [268]）、不确定性/估计是否可信（L10、L10a）、学习型方法、故障诊断与控制的相互影响（F8）、跌倒或失稳后的恢复。

## 7. 可信度标注
- 全部引文来自 arXiv v2 PDF 的 pdftotext 输出（R_ 阅读顺序版，正文双栏），已用脚本逐条核对出现在所标页。
- 参考文献表为双栏，提取后编号与条目错位（例如编号列与另一栏条目交错）；论文题目与 DOI 是从条目文字直接抄录的，但个别论文与编号的对应（如 Wang & Wang 2011/2013 的编号）靠 Table I 的作者-年份推断，已注明"编号未核"。[75] 的 DOI 在提取文本中格式异常，未写出。
- 作者名中的变音字母（Krüger、Schürmann 等）在提取中乱码，已按常识还原。
- 预印本状态：页眉为 IEEE T-IV 模板但卷期是占位符；我未检索到正式发表版本，此判断来自任务说明与 PDF 首页，未上网核对。
- 本文的数字（172 篇核心文献、66 篇零扭矩、44 篇在线优化分配等）是作者对其收录集的统计，不是对整个领域的普查（作者自称"without claiming to be exhaustive"）。
