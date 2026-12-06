# 2026｜Contingency Planning for Safety-Critical Autonomous Vehicles: A Review and Perspectives
- 作者与单位：Lei Zheng（CMU 机器人所；香港科技大学）、Luyao Zhang（TU Delft）、Peiqi Yu（CMU）、Yifan Sun（CMU）、Sergio Grammatico（TU Delft）、Jun Ma（香港科技大学）、Changliu Liu（CMU 机器人所）。单位来自全文首页。
- 出处与状态：**已正式发表（期刊记录）**：Annual Reviews in Control 63:101086，DOI 10.1016/j.arcontrol.2026.101086（主编者 2026-12-06 经 Crossref 核实；Crossref 标注卷年为 2027，即提前在线）。本卡所读为 arXiv 2601.14880v2（2026-11-16），arXiv 页 journal-ref 为空，正式版与 v2 是否有差异未核。
- 链接：arXiv https://arxiv.org/abs/2601.14880 （v2）；正式版 DOI 见上，未核。
- 全文获取：已读全文（arXiv PDF v2，共 26 页，含参考文献；正文到 p21）。页码 = 换页符计数，与文内 "Page x of 26" 一致；因双栏版式在 S_（layout）文本里行序混乱，核对用 R_（阅读顺序）版。
- 覆盖范围：自动驾驶车辆（AV）的"应急规划"（contingency planning）：把应急事件定义成"离散逻辑模式的转换"（如传感器故障发生、执行器故障、他车突然切入），分成 Reactive（反应式：模式已知后做安全滤波/回退）和 Proactive（前瞻式：模式未定时做情景树分支规划）两类，并按"外部（环境、交互）/内部（系统故障）"再分。**不是**足式综述；全文没有任何足式词汇（见 §6）。
- 本卡读法：精读摘要、§1、§2、§3（全部）、§5.1–5.2、§6.1、§6.3、§6.5；略读 §4（情景树 MPC、博弈、学习型、求解器）和 §5.3–5.4。

## 1. 这篇综述怎么给方法分类
- 总组织线索（Fig. 3, p4）：应急模式是否已被"观测到或可靠推断"。
  - §3 Reactive Safety（模式已解决）
    - §3.1 任务保持的运行时滤波器（CBF、HJ 可达性、神经证书）→ **S3**；Backup CBF、切换式滤波器 → **S4**
    - §3.2 任务终止的故障安全监督（目标是最小风险状态 MRC）→ **S4** + 新增 **N6-NEW-003**；其中连续轨迹综合（Pek & Althoff）、离散逻辑监督（LTL / 形式化综合）、系统级冗余架构 → 后者对应 **R6**；执行器/动力学故障的"故障缓解控制 / 控制分配"（§3.2.1，Table 2 称 "Control Alloc."）→ **F5 / A4**（综述只点名文献，未展开；未核是否真正做了分配）
  - §4 Proactive Safety（模式未定）：4.1–4.2 从 min-max MPC 到 Contingency MPC → **N6-NEW-001**；4.3 博弈型；4.4 学习型（含基础模型的异常检测与回退）→ **F6 / S3**（边缘）；4.5 求解器
  - §5 讨论：5.1 两范式的关系与混合架构 → **N6-NEW-002**；5.2 适用趋势："内部故障多用 Reactive，外部交互多用 Proactive"，以及"验证鸿沟"→ **S6**；5.3 闭环模式转换；5.4 动态分支时刻（N6-NEW-001 的子问题）
  - §6 未来方向：6.1 鲁棒可扩展建模；6.2 不变集合成；6.3 运行时保证；6.5 基准与评测 → **S6**
- 主树对应：M9（安全与回退）、M12（执行器故障）的"故障当作模式切换"的视角、L5、L6、L10。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]，链接未核） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| S3 反应式任务保持滤波器（CBF / HJ） | 把应急建模为离散模式切换，按"当前模式"的证书做最小干预（CBF-QP）或切换到备份策略（§3.1.2）；CBF 手工、低维、可解释，HJ 最大不变集但"curse of dimensionality" | Hsu, Hu, Fisac, "The safety filter...", Annu. Rev. Control Robot. Auton. Syst. 7, 2024；Fisac et al., "A general safety framework for learning-based control in uncertain robotic systems", IEEE TAC 64, 2019；Choi et al., "Robust control barrier–value functions for safety-critical control", CDC 2021 | 理论较完备；高维合成和"如何与上游感知不确定性组合"仍开放（§3.1.3） | 需要有效的动力学模型、扰动界和状态信息；模式已知；CBF-QP 常假设控制仿射（§6.1） |
| S4 Backup CBF / 切换滤波器 | 用预设备份策略隐式构造可恢复的控制不变集，保证滤波优化可行；"inner approximation" 偏保守（§3.1.1） | Chen, Jankovic, Santillo, Ames, "Backup control barrier functions: Formulation and comparative study", CDC 2021 | 已有应用但偏保守 | 需要预设的备份策略与终端安全集 |
| S3 + F5 容错 CBF | 对"执行器失效"给出安全保证；在波音 747 横向控制上验证，舵机严重失效下仍保持飞行安全（§3.1.3） | Zhang, Li, Clark, "Safe control for nonlinear systems under faults and attacks via control barrier functions", IEEE TAC 70, 2025 | 仅点名一项工作，成熟度综述未评 | 已知故障模型（执行器失效的形式）；非学习型 |
| S3 模型可靠度监控 | HJ 价值函数在检测到动力学失配时覆盖学习型控制器（空中车辆遇突风）（§3.1.3，Table 2 称 "Model Reliability Monitor"） | Fisac et al. (IEEE TAC 2019) | 理论成熟，实验为小规模 | 需要一个名义模型和扰动界 |
| S4 + N6-NEW-003 任务终止的故障安全监督（MRC） | 严重故障使任务不可行时，转入"最小风险状态"（如路肩停车），数学目标从"保持不变"变为"有限时间收敛"（§3.2） | Pek & Althoff, "Fail-safe motion planning for online verification of autonomous vehicles using convex optimization", IEEE T-RO 37, 2021；Krook et al., "Design and formal verification of a safe stop supervisor for an automated vehicle", ICRA 2019；Laine, Chiu, Tomlin, "Eyes-closed safety kernels: Safety for autonomous systems under loss of observability", RSS 2020 | 汽车领域有标准（ISO）与量产冗余（如 DRIVE PILOT，§3.2）；算法层 "remains an open research problem"（p11） | 假设故障检测理想、他车遵守模型行为（p10）；冗余有成本与重量代价 |
| F5 / A4 车辆故障缓解控制 | 转向失效、爆胎、执行器效率损失下的安全停车/稳定：自适应滑模同时做故障检测与补偿（Lee 等）、NMPC 在转向力矩受限下算停车轨迹（Lodder 等）、基于信任的共享控制处理爆胎（Li 等）（§3.2.1） | Lee et al., "Adaptive fault detection and emergency control of autonomous vehicles for fail-safe systems using a sliding mode approach", IEEE Access 10, 2022；Lodder, van der Ploeg, Ferranti, Silvas, "Optimization-based fault mitigation for safe automated driving", IFAC-PapersOnLine 56, 2023 | 综述只列文献，不评成熟度 | 需要车辆动力学模型；故障形式预先已知 |
| R6 系统级冗余 | 冗余、多样性、隔离、自诊断、重构；"redundancy provides the highest robustness" 但有成本和切换逻辑复杂（§3.2） | Julitz, Tordeux, Lower, "Computer-aided design of fault-tolerant hardware architectures for autonomous driving systems", Proc. Design Society 3, 2023 | 量产（Mercedes-Benz DRIVE PILOT 在制动与转向上冗余） | 允许加装硬件 |
| N6-NEW-001 情景树 / 分支 MPC（Proactive） | 共享"主干"+ 各模式的"分支"，非预期性约束；用于路面摩擦突变（"Plan B"）、他车意图未决（§2.4, §4.1–4.2） | Alsterda, Brown, Gerdes, "Contingency model predictive control for automated vehicles", ACC 2019；Geurts et al., "A contingency model predictive control framework for safe learning", IEEE CSL 9, 2025 | 车辆领域多个应用；在线计算重（§4.5） | 需要对未来模式的枚举（"known unknowns"）、各模式的动力学模型；树大小限制可扩展性 |
| N6-NEW-002 Reactive + Proactive 混合架构 | 把离线算好的模式相关控制不变集当作每条分支的终端约束，以建立递归可行；Reactive 滤波器是 Proactive 规划器的"runtime safety net"（§2.5、§5.1） | 综述自己的框架；引用 Bansal et al. 2017、Hsu et al. 2024 | 综述把它作为趋势与建议，未给统一实验验证 | 需要可算的不变集 + 在线求解器；各自的假设（模型有效、终端集不变、优化可行）都要成立 |
| F6 / S3 学习型与基础模型的异常 → 回退 | LLM 嵌入空间的快速异常检测触发慢速生成式决策，同时分支 MPC 保持可行回退（Sinha 等）；FORTRESS 用多模态基础模型预判语义失效并生成新回退（§4.4） | Sinha et al., "Real-time anomaly detection and reactive planning with large language models", RSS 2024；Ganai et al., "Real-time out-of-distribution failure prevention via multi-modal reasoning", CoRL 2025 | 研究阶段；经验验证为主，缺形式保证（§5.2） | 需要大模型推理的延迟被回退轨迹覆盖 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S3, L5, M12W | "these methods suffer from a fundamental model-mismatch issue: the shield's safety guarantees are only as reliable as its underlying model" | §3.1.3, p8 | 用一个安全"盾"保护黑箱策略时，保证的可靠程度完全取决于盾背后的模型；盾和被保护的策略都没建模的故障（如结冰路面）会让保证失效。 |
| N6-NEW-005, M9 | "where the nominal agent fails to learn robust behaviors because the filter systematically masks its errors" | §3.1.3, p8 | 滤波器总是替名义策略兜底，名义策略就学不到鲁棒行为（综述转引自 Oh 等 2025 的 "skill degradation"）。 |
| F8, L10 | "these approaches typically rely on idealized fault detection, assuming the system can instantly identify the onset of a sensor fault or occlusion" | §3.1.3, p9 | 这类滤波器假设故障一发生就被立刻识别出来。 |
| F8, L10 | "In practice, faults are typically gradual or ambiguous (e.g., calibration drift), leading to reactive latency or chattering between modes" | §3.1.3, p9 | 真实故障往往是渐变或模糊的，导致反应延迟或在模式之间来回切换。 |
| S3, L10, L10a | "If the learned uncertainty estimate is miscalibrated (e.g., underestimating the risk of an OOD sample), the resulting safety margin will be insufficient to guarantee invariance" | §3.1.3, p9 | 用不确定性自适应调整安全裕度可以"优雅降级"，但如果不确定性估得偏乐观（自信地估错），裕度不够，保证落空。 |
| S6, L5 | "Systematically quantifying how these filter guarantees compose with upstream perception uncertainty remains a critical open challenge" | §3.1.3, p9 | 滤波器的保证如何与上游感知/估计的不确定性组合，是开放问题。 |
| N6-NEW-004, L15 | "These switches can induce instantaneous discontinuities in the safety landscape, drastically altering the feasible control space" | §3.1.1, p6 | 模式一切换，原来的安全价值函数会瞬间不连续、可行控制空间骤变；故障/模式组合越多越难预先算好。 |
| N6-NEW-004, L9 | "invariance is not guaranteed if the transition occurs in an inevitable collision state" | §3.1.1, p7 | 如果故障发生时系统已处在"必然失败"的状态，任何反应式滤波器都救不回来。 |
| S4, L2 | "This inherent conservatism restricts the system to a reduced safe operating region" | §3.1.1, p7（指固定备份策略诱导的可恢复集只是最大控制不变集的内近似） | 备份策略越固定，可用安全区域越小，系统越保守。 |
| S3, S6, L5 | "Although this synthesis effectively shifts the computational burden offline, formally certifying that these learned representations provide rigorous safety guarantees for contingency events" | §3.1.1, p7（句子延续到 p8："in safety-critical AVs remains a significant open problem"，该后半句未做逐字核对） | 学习型证书把计算放到离线，但要给应急事件提供严格保证，仍是重大开放问题。 |
| S4, F8 | "Most methods operate under idealized assumptions regarding fault detection, actuation, and communication" | §3.2, p11 | 故障安全监督的方法大多假设检测、执行和通信都理想。 |
| S4, F8 | "Constructing backup trajectories robust to tracking errors, actuator saturation, and noisy fault indicators is critical" | §3.2, p11 | 备份轨迹必须对跟踪误差、执行器饱和和带噪的故障指示鲁棒。 |
| R6 | "While redundancy provides the highest robustness, it incurs high cost and weight penalties" | §3.2, p10 | 硬件冗余最稳，但贵且重。 |
| S4, L5 | "Mapping these discrete guarantees to the continuous, nonlinear dynamics of a vehicle executing a high-speed emergency stop remains a significant validation challenge" | §3.2, p10 | 形式化综合在离散抽象上给保证，要映射到连续非线性动力学很难验证。 |
| S6, L5, L10 | "the field currently lacks equivalent formal frameworks to guarantee the correct interpretation of complex semantic scenarios, necessitating the future development of verified runtime monitors for learning-based components" | §5.2, p17 | 对复杂语义场景与学习型组件，目前没有等价的形式化框架，需要"经过验证的运行时监控器"。 |
| S6, L3 | "strict safety guarantees are typically lost when accounting for the potentially unbounded and semantically complex perception errors" | §5.2, p17 | 一旦感知误差无界且语义复杂（分布外），严格保证就丢了。 |
| N6-NEW-001, L4 | "Managing combinatorial uncertainty from multiple contingency events or long horizons requires aggressive pruning" | Table 1, p15 | 多个应急事件或长时域同时出现时，情景树组合爆炸，需要强力剪枝（对"多故障同时发生"相关，见 §6）。 |
| N6-NEW-001 (非 AV 专有) | "rather than modes governing internal system faults (e.g., degraded dynamics or sensor outages)" | §4.3, p13（句首为 "these methods primarily address logical modes that alter the safety specification"，原句有省略号处已略） | 博弈型应急规划主要处理"改变安全约束"的模式，而不是内部故障（动力学退化、传感器失效）。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L5, L1 | "Many existing planners depend on simplified dynamics, such as kinematic bicycle or point-mass models, which typically overlook important physical phenomena like roll, pitch, terrain interaction, or actuator degradation" | §6.1, p19 | 现有规划器的简化模型漏掉了执行器退化和地形交互等，故障下精确建模对安全回退尤其关键。 |
| S5, L8 | "A promising direction involves detecting modeling errors and combining physics-informed priors with real-time data-driven adaptation" | §6.1, p19 | 方向：检测建模误差，并把物理先验与在线数据自适应结合。 |
| L3, L5 | "These assumptions typically fail in complex, high-dimensional scenarios, such as deformable terrain or adversarial traffic" | §6.1, p19（前一句说学习型证书"typically assume representative offline datasets, consisting of independent and identically distributed samples"，未单独引） | 学习型证书的"同分布、不确定性有界"假设在复杂高维场景（如可变形地形）会失效。 |
| S4, F8, L9 | "runtime monitors should detect faults and trigger intervention before safety margins are exhausted, accounting for sensing, computation, and actuation delays" | §6.3, p20 | 运行时监控要在安全裕度耗尽之前触发，并考虑传感、计算、执行的延迟。 |
| S4, M11F | "Even when failures are detected, planners may not have sufficient time to replan a safe trajectory under degraded information conditions" | §6.3, p20 | 即使检测到故障，信息退化时也可能来不及重规划。 |
| L6, S6 | "Standard safety metrics, such as collision rate, are insufficient for evaluating contingency planners, as catastrophic failures are rare by definition" | §6.5, p21 | 碰撞率不够用，因为灾难性失败本来就罕见，需要更细的指标。 |
| L6, N6-NEW-003 | "for fail-safe supervision, a critical metric involves the time to MRC, quantifying the system's latency in transitioning from a fault injection to a verified safe state" | §6.5, p21 | 提出"到达最小风险状态的时间"（从注入故障到进入已验证安全状态）作为故障安全监督的关键指标。 |
| L6 | "allows for the injection of raw sensor noise and mechanical degradation" | §6.5, p21（此句主语是 CARLA 仿真平台） | 评测应在能注入传感器噪声和机械退化的高保真物理仿真里做。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **把故障当作"离散模式切换"来建模，证书按模式分别定义**。原领域做法：模式变量同时影响动力学、安全约束和观测（§2.1，如"正常 → 退化的执行"），为每个固定模式定义安全集和控制不变集（§2.2–2.3）。→ 解决：把"故障发生"写成明确的数学对象，并说明反应式滤波器在故障发生瞬间会遇到证书不连续（p6 脚注 1）和"必然失败"状态（p7）。→ 搬到足式需要：事先列出有限的故障模式（综述把应急定义为 "known unknowns"，§1，即结构已知、发生时间未知），每个模式有可用的动力学/仿真；组合故障会让模式数爆炸（见 Table 1 "aggressive pruning"）。→ L15、L5、M11F。
- **优雅降级而不是二元回退**。原领域做法：ATOM-CBF 根据实时认知不确定性连续调整安全裕度，在分布外测量下"降级但不急停"（§3.1.3, p9；综述写明二元回退 "tend to be excessively conservative for highway speeds"）。→ 解决：故障被模糊识别时的抖动与过度保守。→ 搬到足式需要：校准良好的不确定性估计；综述明确指出估计偏乐观时保证落空（见 §3 表第 5 行）。→ L10、L10a、M12W。
- **故障评测指标套件**。原领域做法：最小到失败集边界的带符号物理距离、相对"无应急预案 oracle"的性能损失（保守代价）、干预频率与冲击（jerk）、到 MRC 的时间、在注入机械退化的物理仿真里评测，并建议用安全-效率的 Pareto 前沿而不是单一标量（§6.5, p21）。→ 解决：评测不统一、碰撞率不适用于罕见故障。→ 搬到足式需要：明确"最小风险状态"（如稳定趴下/站立）的定义和故障注入协议。→ L6、L12a、L9。
- **混合架构：离线不变集作为在线规划的终端锚点**（§2.5, §5.1）。→ 解决：长时域安全 vs 在线算力。→ 搬到足式需要：能算出的（近似）控制不变集和可滚动的模型；对高维、地形不确定的系统，综述在 §6.2（p20）说在放宽假设下合成不变集是主要挑战（转述，未加引号）。→ L5、M11F。
- **综述没有的内容**：足式 0 次；"legged / quadruped / biped / humanoid / locomotion / walking / hexapod" 全文各 0 次；"wheel" 1 次（p10，指 "wheel-speed ... sensors" 的盲停应用）；quadrotor 2 次（p9 Agrawal 等的避障、p14 Sinha 的着陆验证）。执行器相关：actuator 7 次（p1、p8、p10、p11、p16、p19、p20），全部指车辆/飞机。复合故障（L15）只以"多个应急事件需要剪枝"一笔带过；L9（真机试错风险）：未提及；M12W（轮足故障容错）：未提及。

## 7. 可信度标注
- 全部引文取自 arXiv v2 PDF 的 pdftotext 阅读顺序版（R_），页码按换页符计数；写完后已逐条在 R_ 文本中检索核对。
- 转述（无引号）部分：§2 表格中的"前提假设/成熟度"列、各方法的说明、§6 中对 known unknowns 一词的解释（该词原文见 §1, p1）。
- 不确定：正式版（Annual Reviews in Control）的卷期页与与 arXiv v2 的差异；Table 2 中 "Control Alloc." 一类文献是否真的做了控制分配；Lee 等、Lodder 等的具体做法只依据综述 §3.2.1 的一两句话；§3 表第 9 行（学习型证书）的后半句在 p8，未核。
- 版式提示：正文中的数学符号（模式变量、集合）在提取时丢失，故本卡引文均避开公式。
