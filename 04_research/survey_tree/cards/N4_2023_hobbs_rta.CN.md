# 2023｜Run Time Assurance for Safety-Critical Systems: An Introduction to Safety Filtering Approaches for Complex Control Systems
- 作者与单位：Kerianne L. Hobbs（美国空军研究实验室 AFRL，通讯作者）、Mark L. Mote、Matthew C. L. Abate、Samuel D. Coogan（佐治亚理工）、Eric M. Feron。单位只有通讯作者的 AFRL 一项在 txt 首页可见（"Approved for public release ... AFRL-2021-2407"），其余单位**未在 txt 核实**。
- 出处与状态：正式发表，IEEE Control Systems（即 IEEE Control Systems Magazine）第 43 卷第 2 期，第 28–65 页，2023 年 4 月，DOI 10.1109/MCS.2023.3234380（卷期页码来自 Crossref 查询，不是 PDF 里的）。本卡读的是 arXiv v2（2022-06-06），不是杂志排版版，页码是 arXiv PDF 页。
- 链接：arXiv https://arxiv.org/abs/2110.03506 （v1 2021-10-07，v2 2022-06-06）；正式版 DOI https://doi.org/10.1109/MCS.2023.3234380
- 全文获取：已读全文（arXiv PDF v2，共 79 页，含参考文献与附录式侧栏）。PDF 存于 `D:/LYY/Graduation_Project/01_papers/survey_tree/2023_hobbs_rta_tutorial.pdf`（14 MB）。
- 覆盖范围：这是一篇**教程式综述（tutorial survey）**：把运行时保证（Run Time Assurance, RTA：在任务控制器和被控对象之间加一层在线"安全过滤"）分成 Simplex（监控器 + 硬切换到备份控制器）和 ASIF（主动集不变性过滤器，用 CBF 的 QP 平滑修改动作）两大类，讲定义、性质、算法、不确定性下的做法与验证。覆盖的"学习型主控制器"只有一个侧栏（Shielded Learning）。**不是**专讲神经网络监控器的综述，也不专讲足式；足式只出现在"双足行走/外骨骼"的应用表里。
- 本卡读法：精读 引言、"The Run Time Assurance Architecture"、"Properties of RTA Systems"（含 latched/unlatched、nuisance freedom、误报漏报）、"The Simplex Architecture"、"Assurance in the Presence of Uncertainty"、"Verification"、Conclusions 与 4 个侧栏；略读 ASIF 的公式推导（CBF-QP 的算法 3–4 与 mixed monotonicity 侧栏）和参考文献。作者没有单独的 "future work / open problems" 小节（见 §4）。

## 1. 这篇综述怎么给方法分类
- 作者用**三条正交的轴**给 RTA 分类（"Properties of Run Time Assurance Systems" 一节, p.16–17）：
  1. 隐式（implicit，在线用备份控制器往前仿真轨迹）vs 显式（explicit，离线算好一块安全区域）；
  2. 零阶（zero-order，无导数、离散选择，典型是 Simplex）vs 一阶（first-order，用梯度，典型是 ASIF）；
  3. 锁存（latched，切到备份后要等"释放条件"才交还）vs 不锁存（unlatched，一回到安全区就交还）。
- 干预方式两大类（p.27 起）：**Simplex**（"The Simplex Architecture"，p.27–）= 监控器 + 备份控制器 + 决策逻辑，硬切换；**ASIF**（"Active Set Invariance Filtering"，p.34–）= 在 CBF 约束下解 QP，取最接近任务输出的安全动作，平滑过渡。
- Simplex 的监控器分三种（"Simplex RTA Safety Monitor Approaches", p.31）：边界越界型（explicit）、轨迹预测型（implicit）、可达管预测型（nondeterministic）。
- 变体：嵌套 RTA、多备份 RTA（多个恢复控制器并存，由切换逻辑选）、多监控器 RTA（边界监控 + 故障监控 + 互锁监控 + 人类监督）（p.29–31）。
- 设计性质（p.21–26）：innocuity（无害，不破坏其他子系统约束）、viability（可行，不堵死以后的安全动作）、nuisance freedom（少打扰）、integrity monitoring（RTA 自己的健康监控）、误报/漏报。
- 不确定性下（"Assurance in the Presence of Uncertainty", p.46–50）：显式用鲁棒 CBF（RCBF-QP）；隐式用在线可达集过估计（mixed monotonicity）。
- 验证（p.50–53）：形式规约、形式分析（模型检验/定理证明/静态分析）、组合验证（assume-guarantee）。
- 映射到我们的节点：整体 → 领域族 **S4**（Simplex/备份/运行时保证）与 **S3**（ASIF=CBF 过滤器）；不确定性下的 RCBF/可达集 → **S5**；验证 → **S6**；"Shielded Learning" 侧栏 → **S1/S2** 边界与主树 **M9**；"备份控制器 = 恢复/回退" → 主树 **M11**。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| S4 Simplex（显式，区域式） | 监控器发现状态越过安全区边界缓冲带就硬切到备份控制器；备份控制器必须让安全区前向不变（p.17–18, p.27） | Sha, "Using Simplicity to Control Complexity", IEEE Software 18(4), 2001（Zheng 2026 的参考文献列出，Hobbs 引的是 Sha 等 1995/1996 CMU/SEI 技术报告）；Bak, Manamcheri, Mitra, Caccamo, "Sandboxing controllers for cyber-physical systems", ICCPS 2011 | 工业与航空应用（ASTM F3269 已把 Simplex 写成无人机 RTA 标准，p.32 "Simplex RTA as a Near-Term Certification Path"） | 有一个已知的前向不变安全集 C_S 与对应备份控制器；有模型来证明这一点 |
| S4 Simplex（隐式，轨迹式） | 每步假想执行候选动作，再在线仿真"之后一直用备份控制器"，若轨迹仍在约束内并最后到达备份集就放行（p.18–19, p.32 算法 2） | Swihart et al., Auto-GCAS 设计与飞行试验, IEEE AES Magazine vol. 26（年份未核；F-16 自动防撞地，p.1–2 开篇案例）；Mehmood, Bak, Smolka, Stoller, "Safe CPS from Unsafe Controllers", arXiv 2102.12981（黑箱备份控制器） | 已在 F-16 上服役（Auto-GCAS 2014 起）；综述称 RTA "is emerging as the dominant approach"（p.3） | 需要能向前仿真的模型；预测误差随备份轨迹变长而增大（p.19） |
| S3 ASIF（CBF-QP） | 一阶方法：QP 求最接近 u_des 的安全动作，输出平滑、无抖动，但计算量大（p.20, p.34–） | Ames et al., "Control barrier functions: Theory and applications"（综述引文 [120]，具体刊物未在 txt 抽取核对）；Robotarium 用显式 ASIF 防撞（p.58 侧栏） | 在多机器人、Segway、双足/外骨骼等实机上有应用（Table 1, p.21） | 控制仿射动力学；需要有效的 CBF；显式法需离线求不变集 |
| S5 不确定下的 RTA | 显式：鲁棒 CBF（对扰动集的所有顶点加线性约束）；隐式：在线算可达集过估计 | Abate & Coogan, "Enforcing safety at runtime for systems with disturbances", CDC（综述 [140]，年份未核）；Abate & Coogan 的 mixed-monotone 可达集系列 | 理论 + 小系统演示（双积分器、航天器角速度，p.43–46） | 扰动要有**已知有界集 W**；备份集在扰动下仍须鲁棒不变 |
| S1/S2 + M9 Shielded Learning | RL 常用奖励塑形或 shielding（=RTA）两条路；RTA 能在训练和部署中过滤 RL 动作 | Alshiekh et al., "Safe reinforcement learning via shielding", AAAI 2018（综述 [35]，Zheng 2026 的参考文献也列出）；García & Fernández 2015 safe RL 综述（卡 N4_2015_garcia_saferl） | 综述称"仍在研究"（p.56） | 同上；RL 部分只有一个侧栏 |
| S6 验证 | 形式规约、模型检验、assume-guarantee 组合验证；"谁来检查检查者"（p.50） | 综述引用大量航空应用文献，未在表中逐一列出 | 工业实践中以"简单切换逻辑 + 预先验证的备份动作"降低验证负担（p.50） | 监控器、备份控制器、切换逻辑都要能单独验证 |

## 3. 局限与开放问题（原文引用）
说明：这篇是教程，**没有集中列出"局限"的小节**。下面的引文是散见于正文的、作者自己写的限制性陈述。

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S4, L5, L10 | "RTA is envisioned to increase safety confidence, not provide a substitute for having some level of confidence in the safety of a primary controller." | 引言, p.3 | RTA 不能让一个很差的主控制器变安全，只是在它之上加一道保险。 |
| S4, S5, L1, L10a | "real-world systems generally deviate from their models. When this deviation is significant, safety guarantees derived from the models are invalid." | "Modelling Cyber-Physical Systems", p.6 | 备份控制器背后的安全证明是基于模型的：模型错得厉害时，切换的"保证"本身就作废。这正是"备份控制器自己的模型错了怎么办"。 |
| S4, S5, L1 | "trajectory-based approaches rely on the ability to accurately forecast recovery trajectories, and the predicted behavior may be increasingly sensitive to noise (i.e. less accurate) as the length of the backup trajectory is increased." | "Implicit and Explicit RTA Approaches", p.19 | 在线往前推演备份轨迹的方法，越往远推越不准，噪声越敏感。足式的接触动力学更难推演（判断：综述未讨论）。 |
| S3, S4 | "Explicit identification of forward invariant subsets is typically obtained only at the expense of conservatism." | "Implicit and Explicit Definitions of the Safe Set", p.12 | 离线算安全区域，往往得到的区域偏小、偏保守。 |
| S4 | "one may observe the effects of chatter; i.e. variations in the output of the RTA mechanism are not smooth with respect to variations in the initial state or desired input." | "Zero-Order and First-Order Methods", p.20 | Simplex 式硬切换会"抖振"：任务策略与备份之间来回跳，输出不连续，会磨损执行器、打断其他部件。 |
| S4 | "Latched RTA systems switch to a backup controller and remain under its control until a specified release condition is met, while unlatched implementations return to the primary control as soon as the system returns to a safe set." | "Properties of Run Time Assurance Systems", p.17 | 对抗抖振的两种设计：锁存（要等释放条件才交还）与不锁存。综述没有给出驻留时间（dwell time）的理论，只给了这两种设计分类。 |
| S4, L10 | "False alarms erode confidence in the RTA system." | "Missed Detections and False Alarms", p.26 | 监控器误报会让人关掉保护；后文用飞行员说"一次误拉起就会关掉系统"为例。 |
| S4, S6 | "A key question in trusting RTA systems is "who checks the checker?"" | "Verification of RTA Algorithms and Architectures", p.50 | RTA 自己（监控器、切换逻辑）也要被验证。 |
| S4, L6 | "RTA is not a panacea for controller safety." | 侧栏 "To RTA or not to RTA?", p.57 | RTA 增加复杂度、部件和被攻击面；简单控制器能满足要求时不该用。 |

## 4. 作者点名的未来方向（原文引用）
说明：作者没有"Future Directions"小节；下面是正文里明说"仍在研究"的句子，数量很少。

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S1/S2, M9 | "Determining the appropriate way to include RTA in the training process is still an area of active research." | 侧栏 "Shielded Learning", p.56 | 怎样把 RTA 放进 RL 训练过程，作者认为尚无定论。 |
| S4 | "The best approach to designing multiple recoveries is ... an area of active research." | "Variations on Simplex", p.29–30 | 多个备份/恢复控制器并存时，怎样设计切换，是开放问题。 |
| S4, S5 | "A backup controller should be present for the case where a feasible solution is not found." | "Additional Design Considerations", p.44 | 当 ASIF 的 QP 无解（例如模型扰动把状态推出安全区）时，需要一个兜底备份控制器。 |
| S4, L5 | "reversionary controllers detect inappropriate behavior of the primary controller and revert to a simpler, verified controller to complete the rest of the tasks." | 侧栏 "RTA Aliases", p.55 | 作者区分"恢复型"（只管脱险，尽快还权）与"回退型"（reversionary，长期换成更简单的验证控制器）。本文只深入讲恢复型。 |

## 5. 与上一篇综述相比
由主编者补。（本文是 RTA/安全滤波器的教程，与已有卡 N4_2024_hsu_safetyfilter 同属安全滤波器主题，但本文偏航空工程与 Simplex，Hsu 卡偏统一理论与 HJ/CBF。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **切换判据只有"安全"一种，没有"性能"或"不确定性"判据**：原领域做法：监控器只看"状态/预测轨迹是否碰安全边界"（p.31 三类监控器：越界、轨迹预测、可达管）；性能只通过 nuisance freedom（少打扰）间接体现（p.24–25 的"激活次数、控制量大小、侵入性、安全集大小"四个指标）。→ 它解决什么：保证性；→ 搬到学习型足式需要：先定义失败集合（摔倒、关节超限）和一个能在其中判定的备份控制器；综述没有"按预测误差或闭环性能切换"的做法（判断：这是缺口，本卡不下结论）。→ L5、L10。
- **备份控制器基于的模型出错时**：作者承认安全证明依赖模型（p.6），隐式法对模型误差更敏感（p.19），并给出两条补救：鲁棒 CBF/可达集（要有界扰动集 W，p.46–50），和"QP 无解就切到兜底备份控制器"（p.44）。→ 搬到足式：需要给执行器故障/负载变化一个**有界的扰动描述**，否则这两条补救都用不上。→ L10a、M12W、L15。
- **抖振与锁存**：Simplex 硬切换会抖振，作者给出的缓解是 hysteresis、在 u_b 与 u_des 之间插值，或改用一阶 ASIF（p.20）；"锁存"设计（等释放条件再交还，p.17，Auto-GCAS 即如此，p.20–21）。→ 搬到足式：腿式步态在切换瞬间对不连续敏感，锁存加释放条件（例如"姿态稳定持续若干周期"）是可借鉴的设计，但综述没有给驻留时间的定量判据。→ L5、L9、M11F。
- **误报/漏报与可信**：把监控器看作假设检验，Type I = 误报、Type II = 漏报（p.26–27，Table 2），并强调误报会让人关掉系统。→ 搬到足式：对"是否在故障/OOD"的触发器同样要统计这两类错误率。→ L10、L10a。
- **综述自身的足式提及统计**：用 grep 在 R_ 版 txt 搜索 legged/quadruped/locomotion/walking/hexapod/wheel，共 7 行；其中只有 "bipedal walking"（正文 p.3 的应用列表；Table 1, p.21 的"bipedal walking/exoskeletons"一行）和外骨骼文献标题（参考文献）。**四足、轮足、legged、locomotion（正文）均为 0**。没有任何地方讨论接触丰富系统的备份集或监控器。

## 7. 可信度标注
- 引文取自 arXiv v2 PDF 的 pdftotext -raw 输出；页码以 -layout 版（S_）换页符计数为准。数学公式在提取中丢失（希腊字母、下标），所有引文避开了公式。
- 正式版（IEEE CSM 43(2):28–65）的小节名与页码可能与 arXiv v2 不同；本卡所有页码均为 arXiv PDF 页。
- 作者单位（除 AFRL）未在 txt 核实；Table 1 里的参考文献编号对应的具体论文只核对了 [60]、[61]、[105]、[106]、[108]、[119]。
- 第 2 节表中 "Control barrier functions: Theory and applications" 与 Abate & Coogan 论文的刊物年份来自综述参考文献编号，未逐条核对；标注"链接未核"。
- Sha 2001（Simplex 原文，IEEE Software 18(4), doi:10.1109/ms.2001.936213）**未下载未读**，只在 Zheng 2026 的参考文献里看到其题录；它在 IEEE Software 上，视为付费内容，仅列给学生。
- 本卡读了全文，但 ASIF 部分的算法细节与 mixed monotonicity 侧栏只略读。
