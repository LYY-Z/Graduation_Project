# 2026｜A systematic review of fault-tolerant control strategies for unmanned aerial vehicles: From model-based to learning-augmented approaches
- 作者与单位：Elsayed Atif Aner（通讯作者；Egyptian Russian University 与 Ain Shams University, Cairo）、Mohammed Ibrahim Awad、Nancy E. ElHady（均 Ain Shams University）、Omar M. Shehata（German University in Cairo）。单位来自全文首页（p.1）。
- 出处与状态：正式发表（期刊版 PDF）。Aerospace Science and Technology，Review 类型，文章号 113916，DOI 10.1016/j.ast.2026.113916。首页写明 2026-06-21 收稿，2026-09-01 修改，2026-09-24 接收，2026-09-28 网上发表，卷期页眉写作 "180 (2027) 113916"（即年份在 PDF 上写的是 2027，任务说明写 2026，以 PDF 为准，两者可能是网上发表年与卷年之别，未另行核对）。Communicated by Dr. Yu Lv。
- 链接：正式版 https://doi.org/10.1016/j.ast.2026.113916 ；未见 arXiv 版。
- 全文获取：已读全文（期刊 PDF，共 31 页：正文 p.1–25，之后为声明与参考文献 [1]–[251]）。引用页码为 PDF 页码。
- 覆盖范围：按 PRISMA 方法做的 UAV（无人机）容错控制（FTC）系统综述：从 4 个数据库检索 1600 条，最终纳入 243 篇研究（2010–2025 年及 2026 年在线优先），按方法族、故障类型、平台、验证等级、形式保证做"证据地图"。不做元分析（p.1）。涉及控制分配、RL、神经/模糊自适应等；完全不涉及足式、轮式或轮足机器人。
- 本卡读法：精读摘要、§1、§2.5、§4（尤其 §4.4、§4.5）、§5、§6、§7.2、§7.4、§8（8.1、8.3、8.4、8.6）、§9、§10；略读 §2 其余检索流程、§4.2–4.3、§4.6 的方程。方程（Eq.1–19）只看文字解释，没有核对推导。

## 1. 这篇综述怎么给方法分类
- 作者自己的章节：§4 "Taxonomy of UAV FTC strategies"：4.1 总体分布；4.2 滑模与鲁棒非线性；4.3 自适应与反步法；4.4 模糊、神经与学习增强；4.5 控制分配、重构与过驱动平台；4.6 MPC/最优、H-infinity、观测器、经典与混合。§5 按故障类型与平台再分；§6 按验证证据；§7 按保证（稳定性、鲁棒性、安全）；§8 缺口与未来方向。
- 每篇论文只算一个"主方法族"（p.5）。243 篇的分布（§4.1，p.8–9）：滑模 67（27.6%）、模糊/神经自适应 48（19.8%）、自适应 44（18.1%）、控制分配 17、MPC/最优 17、强化学习 17（各 7.0%）、反步法 12、H-infinity/鲁棒 10、其他/混合 5、观测器 3、PID/经典 3。Table 3（p.9）："Model-based 173 71.2；Learning-augmented 65 26.7；Hybrid / other 5 2.1"。
- 对应领域族 id：
  - F1 被动容错：§7.2（p.18）"passive FTC usually absorbs bounded faults without explicitly reconstructing the fault"；滑模/鲁棒族（§4.2）。
  - F2 主动容错总体：§7.2（p.18）active/hybrid FTC 占"estimator-coupled evidence set"主导。
  - F3 模型基 FDI：§7.2（p.18）残差生成器、非线性观测器、扰动观测器、Kalman 估计器。
  - F4 数据驱动/学习型 FDI：§7.2（p.18）"model-free neural FDI with recovery switching" [165]；"Learning-based or neural observer approaches"。
  - F5 重构控制律：§4.2–4.3、§4.6（滑模、自适应、MPC 重构）；§4.5 重构。
  - F6 学习型/RL 容错：§4.4、§7.4、§8.6（本卡重点）。
  - F8 FDI 与控制集成、延迟与误诊的影响：§7.2（p.18）"estimator-coupled FTC should be evaluated as a closed loop"。
  - F10 故障估计：§7.2（p.18）"fault information is measured, estimated, assumed, or learned"。
  - F7 可诊断性/可重构性分析、F9 主动故障诊断：全文无专门内容（F7 只有 §4.5 p.11 关于"控制性论证"的一句，见 6b）。
  - A4 容错控制分配：§4.5（p.11）；A5 可达集/可行性：§7.3（p.18–19，Eq.16 的可行集）与 §4.5；A6 自适应/在线估计效率：§4.3（p.10，Eq.3 在线估计执行器有效性），[132] 真机螺旋桨损伤估计；A7 降级与优先级：Table 6（p.22）"degraded-mode logic"、§8.5（p.23）"reduced-capability mode"；A1/A2/A3：§4.5 的"伪逆、加权分配、约束优化"（p.11）。A8 学习型分配、A9 功能冗余（异类执行器顶替）：未见（见 6b）。
  - N6-NEW-001（新增）：分阶段验证阶梯 simulation → SIL/PIL → HIL → 实验室/系绳 → 飞行数据/实飞，并给出配对的仿真到实测指标 $S2R$（§6.1–6.2，p.14–15，Eq.9）。该阶梯与指标是综述自己提出的"报告建议"，不是已有标准。
  - N6-NEW-002（新增）：容错研究最低报告清单 Table 6（p.22）与可复现基准元组 Eq.18（p.21）。
  - N6-NEW-003（新增）：证据强度与方法流行度分开评价（§6.4，p.16；§9.3，p.24）。
- 对应主树 id：M12W（轮足执行器故障容错）无直接内容；M9（安全与约束）对应 §7.4 的"安全滤波器/监督器/回退"；M10（不确定性与 OOD）对应 §7.4 与 §8.6 的"held-out 与 out-of-distribution 故障"；L5（缺乏安全/稳定性保证）对应 §7.1、§7.4；L6（评测不统一）对应 §6.3、§8.3–8.4；L15（复合故障）对应 §8.1、§8.5；L10a（自信地估错）对应 §7.2 对"假定精确故障信息"的批评；L1（sim-to-real）对应 §6.2。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述参考文献表；DOI 为参考文献表中印出者。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F5/F1 滑模、鲁棒非线性 | §4.2（p.9–10）：最大主族（67 篇），"SMC should be treated as a high-activity and technically central FTC family, not as a solved solution class"；60/67 为执行器故障；38 仅仿真，10 对比仿真，11 HIL，3 实飞，5 实验室 | [26]、[49]（具体题名本卡未逐条核对，链接未核） | 理论完备但验证偏仿真 | "bounded actuator degradation or uncertainty that can be compensated within the available control authority"（p.10） |
| F5/A6 自适应、反步 | §4.3（p.10）：44 篇自适应 + 12 篇反步；自适应覆盖 31 执行器故障、7 多故障、4 通信/网络、1 传感器；6 实飞 + 7 实验室；反步"disproportionately simulation-heavy"（p.10） | [28]、[59]、[132] Mao, Yeom, Nair, Loianno, "From propeller damage estimation and adaptation to fault tolerant control: enhancing quadrotor resilience", IEEE RA-L 9(5) 2024, doi:10.1109/LRA.2024.3380923（真机螺旋桨损伤估计 + 自适应补偿） | 自适应在大族中实机比例相对高 | 需要有效性参数的结构已知；持续激励 |
| F6 模糊/神经自适应 | §4.4（p.10–11）：48 篇；30 执行器、11 多故障、5 传感器、1 通信；29 仅仿真、10 对比仿真、3 HIL、1 实飞、5 实验室。"fuzzy/neural FTC usually extends nonlinear adaptive control"（p.10） | [11]、[77]、[147]（airship HIL）、[149] Huang, Liao, Teo, "AI-based fault-tolerant controller design for handling both actuator and sensor faults of multirotors", ICUAS 2022（链接未核）、[150] Zhang et al., Sci. Rep. 15 (2025) | 作者称"broad but still simulation-heavy"（p.10） | Lyapunov 分析中近似误差/权重有界，常依赖持续激励与紧致运行区（§7.4, p.19） |
| F6 强化学习 | §4.4（p.10）：17 篇（7.0%）；15/17 为执行器故障；12 仅仿真（p.10, p.16 又给出"3 implementation-oriented"）；"a few HIL or real-world rotor-failure examples" | [20] Liu, Yuan, Gao, Zhang, "Reinforcement learning-based fault-tolerant control for quadrotor UAVs under actuator fault", IEEE Trans. Ind. Inf. 20(12) 2024, doi:10.1109/TII.2024.3438241；[30] Chen, Zhao, Liu, Li, Lou, "Learning-based passive fault-tolerant control of a quadrotor with rotor failure", IROS 2025, doi:10.1109/IROS60139.2025.11245951；[116]、[81]、[82]（链接未核） | "a promising FTC design class whose credibility rises sharply when the paper reports the training environment, fault randomization, baseline comparisons, safety constraints, and performance under out-of-distribution disturbances"（§7.4, p.19） | 训练场景覆盖、仿真保真度、奖励设计（p.19） |
| A4/A1/A2 控制分配与重构 | §4.5（p.11）：17 篇（全为执行器故障），"a redundancy-management mechanism: after an actuator degrades, saturates, or fails, the controller redistributes the commanded forces and moments across the remaining actuators"；9 仅仿真、1 对比、3 HIL、4 实飞（p.11） | [8] Wang & Zhang, "An adaptive fault-tolerant sliding mode control allocation scheme for multirotor helicopter subject to simultaneous actuator faults", IEEE TIE 65(5) 2018, doi:10.1109/TIE.2017.2772153；[9] Chen, Cai, Quan, "Passive fault-tolerant control of lifting-wing quadrotors ...", IEEE TIE 73(5) 2026；[21] Fuhrer et al., "Fault-tolerant flight control of a VTOL tailsitter UAV", ICRA 2019；[29] Saied et al., "Active versus passive fault-tolerant control of a redundant multirotor UAV", Aeronaut. J. 124(1273) 2020 | "one of the more practically grounded branches of the FTC corpus"（p.11） | "allocation can only redistribute authority that physically exists"（p.11）；需要已知故障后的有效性（Eq.6, p.11；Table 6 要求报告 "Post-fault control effectiveness or remaining authority"，p.22） |
| F2/F3/F8 估计-补偿耦合 | §7.2（p.18）：残差生成器、观测器、Kalman 估计器、神经估计器和 FDI 块"decide when the controller should switch, adapt, reallocate control authority, or compensate" | [7] Rudin, Ducard, Siegwart, "Active fault-tolerant control with imperfect fault detection information: applications to UAVs", IEEE TAES 56(4) 2020, doi:10.1109/TAES.2019.2959928（固定翼实飞）；[161]；[163] Eltrabyly, Ichalal, Mammar, NMHE + NMPC, IEEE L-CSS 2022；[153] Asadi 2024（多旋翼试验台 FDI + 自适应滑模） | 有少数实飞/试验台案例 | 故障信息来自测量、估计、假定或学习（p.18） |
| F5/A5 MPC/最优 | §4.6（p.11）：17 篇；14 执行器故障；"constrained predictive recovery" | [18]、[19]（链接未核） | 6/17 为实现导向证据（p.16） | 需要模型与可行性集合（Eq.16） |
| F7/F9/A8/A9 | 未见 | — | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| N6-NEW-003、L6 | "Validation remained the main maturity bottleneck, with 147 studies (60.5%) limited to simulation and far fewer reporting hardware-in-the-loop, laboratory/testbed, real-flight, or flight-data validation." | 摘要, p.1 | 243 篇里 147 篇只有仿真，实验和实飞很少。 |
| N6-NEW-003 | "The synthesis shows that method popularity, formal stability proofs, and deployable fault tolerance are not equivalent." | 摘要, p.1 | 方法多、有稳定性证明，不等于能部署。 |
| F6、L5 | "its limitation is that approximation capacity or reward optimization is not the same as dependable fault tolerance." | §4.4, p.11 | 神经/RL 的"拟合能力或奖励优化"不等于可靠容错。 |
| F6、L3、M10 | "flight success over tested faults is not the same as proof over all actuator-loss, wind, payload, and estimator-error combinations" | §7.4, p.19 | 在测过的故障上成功，不能推出对所有执行器丢失、风、载荷、估计误差组合都成功。 |
| F6、M1、M10 | "Domain randomization can broaden training coverage, but it is not sufficient assurance unless held-out and out-of-distribution faults, unsuccessful or aborted trials, safety violations, and repeatability across training seeds are reported." | §7.4, p.19 | 域随机化不够，必须报告留出的、分布外的故障，以及失败、安全违规和多种子重复性。 |
| F6、L1 | "A reward that favors tracking recovery can still hide excessive control effort, unsafe transient states, or fragile behavior under untrained fault timing." | §7.4, p.19 | 奖励只看跟踪恢复时，可能掩盖过大力矩、危险瞬态，和训练里没见过的故障时刻下的脆弱行为。 |
| F8、L10a、T17 | "a controller that assumes exact fault information may overstate deployability unless it includes delay, false alarms, missed detections, or bounded estimation error in the proof and validation." | §7.2, p.18 | 假定故障信息精确的控制器，会高估可部署性；证明和验证里应包含延迟、误报、漏报、估计误差。 |
| L15 | "testing one isolated degradation at a time can therefore overstate recoverability." | §8.1, p.20 | 一次只测一种故障，会高估恢复能力。 |
| A4、A5 | "allocation can only redistribute authority that physically exists" | §4.5, p.11 | 分配只能重新分配物理上还存在的控制权限。 |
| N6-NEW-003 | "The descriptive counts therefore indicate evidence concentration, not controller superiority." | §9.3, p.24 | 数量只说明研究集中在哪里，不说明哪种方法更好。 |
| 综述自身方法局限 | "As this review was conducted by a single reviewer, a complete duplicate independent coding dataset was not produced." | §2.5, p.5 | 编码由一人完成，只做了自我一致性复查（κ = 0.84），没有第二人独立编码。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| 总括 | "Future work should prioritize standardized fault injection, explicit baselines, platform-stratified experimental validation, and assurance cases linking learned components to runtime monitoring and fallback control." | 摘要, p.1 | 标准化故障注入、显式基线、按平台分层的实验、把学习模块与运行时监控和回退连起来的保证论证。 |
| L6、N6-NEW-002 | "report not only tracking error but also detection delay, false alarms, remaining control authority, safe-envelope violation, mission degradation, and recovery limits." | §8.1, p.20 | 报告指标要含检测延迟、误报、剩余控制权限、越出安全包线、任务降级和恢复极限。 |
| L15 | "it is to move representative coupled-fault cases up the validation ladder." | §8.5, p.22 | 多故障要从仿真往 HIL、实验室、实飞逐级推。 |
| F6、M9、L5 | "learning should propose or adapt commands, but the final command should remain inside an admissible set defined by degraded actuation, state constraints, fault estimates, timing limits, and mission safety requirements." | §8.6, p.23 | 学习模块出建议，最终指令必须落在由故障后执行器能力等定义的可行集合内。 |
| F6、M10、L10 | "It should then specify a runtime monitor or supervisor: what variables are checked, how unsafe commands are rejected or projected, when control reverts to a robust fallback law, and how estimator confidence or fault-detection uncertainty changes the controller mode." | §8.6, p.23 | 要给出运行时监控：查什么、怎么拒绝或投影不安全指令、何时切回鲁棒回退律、估计置信度怎样改变模式。 |
| F6、M10 | "It should report recovery distributions over randomized fault onset, severity, wind, payload, sensor noise, communication delay, and model mismatch; it should show failures or aborts, not only successful recoveries" | §8.6, p.23 | 学习型容错要报告随机化故障时刻、严重度等条件下的恢复分布，并展示失败而不只是成功。 |
| N6-NEW-001 | "A practical validation sequence should be staged." | §8.5, p.23 | 比较仿真 → HIL → 实验室 → 实飞，逐级验证。 |
| F2 展望（作者的"更广情景"） | "This would shift part of the FTC problem from reactive accommodation toward predictive reconfiguration." | §8.7, p.23（数字孪生） | 数字孪生可在故障变严重前预先算好恢复路径。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）

### 6a. 候选想法
- 想法 1（N6-NEW-001 验证阶梯与 $S2R$ 指标）：原领域做法：用 Eq.9 的配对指标 $S2R$（目标环境相对仿真的指标恶化百分比）、恢复比、安全试验比，并要求"stated trial count and safety criterion"（§6.2, p.15）。解决：把"sim 里恢复成功"与"实机上同一指标下降多少"并列报告。搬到学习型足式需要：同一故障场景和同一指标在仿真与实机都有。综述自己说现有研究"do not provide standardized paired values"（p.15）。对应主树 L1、L6、L12a（轮足鲁棒评测）。
- 想法 2（N6-NEW-002 最低报告清单 Table 6）：原领域做法：要求报告故障类型、位置、严重度、起始时间、持续时间、起始顺序；"detection delay, missed detections or false alarms; estimator uncertainty"；训练与测试故障分开；"unsafe or failed trials"、随机种子（Table 6, p.22）。解决：让不同论文的故障评测可比。搬到学习型足式需要：约定执行器故障描述符。对应 L6、L12a、T18、T17。
- 想法 3（F8/L10a 把估计误差放进证明和验证）：原领域做法：将"fault information is measured, estimated, assumed, or learned"分开声明，并要求验证同时加压估计器和补偿律（§7.2, p.18）。解决：避免只在真值故障标签下评估。搬到学习型足式需要：能产生错误或延迟的估计。对应 L10a、T17。
- 想法 4（F6/M9 学习模块外的"安全滤波/监督/回退"）：原领域做法：Eq.17 的 $u_{cmd}=\Pi_{safe}(\pi(\cdot))$ 模板，学习输出被投影到故障后的可行集；监控器决定何时切回鲁棒回退律（§7.4, p.19；§8.6, p.23）。解决：学习策略在未见故障下不越界。搬到学习型足式需要：能计算故障后可行集（需要 A5 可达集类分析）与可靠回退控制器。对应 L5、M9、T6（降级）、T8（切换）。
- 想法 5（A4/A5 控制分配的限度）：原领域做法：控制分配"redistributes the commanded forces and moments across the remaining actuators"，且实机验证相对强（17 篇中 7 篇实现导向，p.16）。限制：证据集中于有显式冗余的平台，对"minimally actuated UAVs"泛化有限（§4.5, p.11）。对应 M12W、T3、T7。

### 6b. 专项检索
（统计范围：正文 p.1–25，不含参考文献；PDF 文本为 pdftotext 原序提取。）
- redundan*：25 处；over-actuat*：7 处；"functional redundancy"：0。实质内容：冗余都是同类执行器（旋翼、舵面）：§4.5（p.11）"multirotors, redundant rotorcraft, hybrid VTOL/fixed-wing aircraft, tailsitters, over-actuated platforms"；"The main limitation is that allocation and reconfiguration evidence is concentrated around platforms with explicit redundancy."（p.11）；§8.7（p.23–24）"UAV airframes designed to be fault-aware from the outset"（"managing a system with structural redundancy"，p.24）。异类执行器互相顶替（轮顶腿类）：未提及。
- control allocation / reallocation / effectiveness matrix：control allocation 约 60 处；reallocat*/redistribut* 约 12 处；"effectiveness matrix"3 处（Eq.6, p.11；§8.1 control-effectiveness matrix（无引号，原文片段）, p.20；Table 6）。核心内容：§4.5（p.11）"all 17 control-allocation studies address actuator faults"；Eq.(6) 的故障后分配映射含"actuator effectiveness after degradation"。
- actuator fault / failure / loss of effectiveness / lock / stuck：actuator fault 相关约 53 处（194/243 研究，79.8%，p.12）；loss of effectiveness 约 7 处；stuck 8 处。故障模型写法见 Eq.(10)（§6.3, p.16）：$\rho_i(t)$ 表示 loss of effectiveness，$\beta$ 表示 additive bias or stuck-actuator effects。"locked"（关节锁死）作为独立类别：未见；"free-swing/失电自由摆"：未见（stuck 仅作为偏置/卡死项出现）。Table 6 要求区分"loss of effectiveness, bias, stuck input, complete rotor loss, servo failure, or control-surface degradation"（§8.4, p.21）。
- wheel* / wheeled-legged / in-wheel / rover：0。
- legged / quadruped / hexapod / walking / locomotion：全部 0（只有 "mobile-manipulator UAVs" 一处，p.10，指无人机）。
- diagnosab* / isolab* / detectab* / identifiab*：0。"fault detection and diagnosis (FDD)"、"FDI"（约 7 处）、"fault estimation"出现，但没有可诊断性/可隔离性分析。
- false alarm / misdiagnos* / missed detection / detection delay / FDI error：false alarm 3 处、missed detection 2 处、detection delay 3 处（均在 §7.2 p.18、§8.1 p.20、Table 6 p.22、§8.5 p.23）；"misdiagnos*" 0。实质内容：作者把"误报、漏报、延迟"列为应报告的指标，但综述自己没有统计有多少篇研究做了此类实验。唯一明确点名的案例是 [7]（固定翼实飞，"Robust active FTC with imperfect FDI"，p.18）。"cost of misdiagnosis"（误诊代价）的定量数据：未提供。
- learning-based / reinforcement learning FTC：reinforcement learning 约 15 处、RL 约 20 处、learning-augmented 约 30 处、neural 约 56 处。详见本节下方"学习增强 FTC 要点"。

#### 学习增强 FTC 要点（本卡重点，全部来自 §4.4、§6.4、§7.4、§8.6）
- 规模：学习增强 65 篇（26.7%）= 模糊/神经自适应 48 + RL 17（Table 3, p.9）。RL 17 篇中 15 篇为执行器故障，12 篇仅仿真，3 篇属实现导向（§4.4, p.10；§6.4, p.16："Reinforcement learning is smaller, with 12 of 17 studies simulation-only and only 3 implementation-oriented studies"）。模糊/神经 48 篇中 29 仅仿真，只有 9 篇为 HIL/实飞/实验室（§6.4, p.16）。
- 什么有效（作者承认的）："Its strength is flexibility under uncertain dynamics, incomplete fault information, and changing operating conditions"（§4.4, p.11）；真机例子：[30] 旋翼故障的"Learning-based passive fault-tolerant control"（IROS 2025）与 [20] "real-flight reinforcement-learning recovery after quadrotor actuator faults"（§7.4, p.19）。
- 仿真与实飞：见上规模；"HIL and real-flight RL examples are therefore important evidence anchors [20,30,116], but the broader RL group is still dominated by simulation-based formation, attitude, and optimal-control studies"（§7.4, p.19）。
- 对未见故障的鲁棒性：综述没有提供任何定量的"未见故障"成绩，只给要求："held-out and out-of-distribution faults ... repeatability across training seeds"（p.19）；Eq.17 提醒"tested fault cases may not be contained in the training data"（p.19）。
- FDI 误差/延迟：学习型 FDI 只有一句"increase dependence on training coverage, excitation conditions, and validation scenarios, as seen in model-free neural FDI with recovery switching and fixed-time observer-based intelligent FTC [165,166]"（§7.2, p.18）；没有学习型 FDI 的误诊统计。
- 安全认证：§7.4 整节；作者明确说"The reviewed learning-augmented FTC papers are not being treated as compliant with those frameworks"（DO-178C、ARP4754B、EASA AI roadmap，p.19）。结论："Without these elements, learning-augmented FTC remains useful for approximation and adaptation, but it should be cited as evidence of recoverability under tested scenarios rather than as evidence of certifiable UAV fault tolerance."（p.19）。

### 6c. 对迁移核查表（`_neighbor_transfer_check.CN.md`）相关格子的回应
- T3（分层分配，故障只改分配层）：§4.5（p.11）以 17 篇给出原领域证据；"distinctive FTC mechanism is the feasibility and redistribution step"（p.11）；7/17 实现导向。全文无足式内容。
- T5（可达集/事先可补偿性分析）：Eq.16（p.18）把post-fault 可行集作为条件，"If this feasible set is empty under the post-fault condition, a stability proof ... is not enough"（p.18）；没有给出系统的可达集计算方法。
- T6（降级与优先级）：Table 6（p.22）"degraded-mode logic"；§8.5（p.23）"whether the mission continues in a reduced-capability mode"；非专门章节。
- T7（功能冗余）：未提及异类执行器顶替；冗余只指同类。
- T8（多模型/切换）：§7.2（p.18）提到 FDI 触发"switch"，§8.6（p.23）的"runtime monitor ... reverts to a robust fallback law"；没有系统综述多模型方法。
- T17（对 FDI 延迟/误诊鲁棒）：见上。综述点名这是缺口，但没给出已有研究的比例。
- T18（容错评测指标）：§6.3（p.15–16）与 Eq.11、Table 6、§8.4（p.21）；"it does not yet provide a shared benchmark suite"（p.16）。

## 7. 可信度标注
- 版本：Elsevier/ScienceDirect 期刊 PDF（Aerosp. Sci. Technol. 180 (2027) 113916，网上发表 2026-09-28），共 31 页，已读全文正文（p.1–25）。
- 精读页：p.1–2、p.5、p.8–11（§4）、p.12–16（§5–§6）、p.18–19（§7.2–7.4）、p.19–24（§8–§9）。略读：p.3–4、p.6–7（检索流程与质量评分）、p.9–10（§4.2–4.3）。参考文献 [1]–[251] 只核对了本卡用到的约 25 条题名。
- 引文逐条对照提取文本核对。PDF 中的数学符号提取后丢失，含公式的句子未整句引用；公式符号（$\rho_i$ 等）是我按上下文复述的，非引文。Eq.9 的 $S2R$ 为综述自己定义的符号（p.15）。
- 作者是单一评审者（p.5、p.24），分类和计数属于作者的编码，没有独立复核；"主方法族"是主观归类（p.5）。
- 综述自称不做元分析（p.1），其数字（如 60.5% 仅仿真）是文献计数，不是性能比较。
- 本综述所有"学习增强"的真机证据均转述自作者；我没有打开 [20]、[30] 等原论文核对其实验细节，因此"真机成功"的范围（几次试验、哪些故障）本卡无法说明。
- 页眉年份与任务说明（2026）不一致，已在"出处"里注明。
