# 2015｜A survey of fault-tolerant controllers based on safety-related issues
- 作者与单位：Xiang Yu、Jin Jiang（The University of Western Ontario，电气与计算机工程系，London, Ontario, 加拿大）。单位来自首页。
- 出处与状态：正式发表（综述 Review）。Annual Reviews in Control 39:46–57，2015（2014-07-29 收稿，2015-01-21 接收，2015-04-10 在线）。DOI 10.1016/j.arcontrol.2015.03.004（PDF 首页印有）。
- 链接：https://doi.org/10.1016/j.arcontrol.2015.03.004 ；无 arXiv 版（未见）。
- 全文获取：已读全文（Elsevier PDF，pdftotext 提取，共 12 页：正文 PDF 第 1–10 页，参考文献第 10–12 页）。页码换算：PDF 第 n 页 = 期刊页 45+n（第 1 页 = 期刊 p.46）。下文"p.X"都指 PDF 页，括号里给期刊页。
- **关于文件名的核实**：本地文件名是 "Fault-tolerant control systems_A comparative study between active and passive approaches_A survey of fault-tolerant controllers based on safety-related issues.pdf"，容易让人以为同时含有 Jiang & Yu 2012（"Fault-tolerant control systems: A comparative study between active and passive approaches"，Annu. Rev. Control 36:60–72）。**核实结果：不含。** 该 PDF 只有 12 页，全部是 Yu & Jiang 2015（期刊页 46–57）；Jiang & Yu 2012 在全文中只是被引用——正文多处写 "Jiang & Yu, 2012"（如 p.3、p.4、p.5、p.6、p.7），参考文献表有一条（"Jiang, J., & Yu, X. (2012). Fault-tolerant control systems: A comparative study ..."）。因此"被动 vs 主动的系统比较"这里只有作者对 2012 年那篇的转述，不是原文。
- 覆盖范围：从"安全"角度看容错控制（FTC）：安全 ≠ 渐近稳定（§1.3）；被动 FTC 的历史与局限（§2）；2008 年之后主动 FTC 的进展，按"故障检测诊断 FDD → 可重构控制 → 二者的集成"三块（§3）；若干有意思的话题（可靠性、过渡过程管理、有限时间、智能部件，§3.3）。以航空、核电为背景，**没有任何机器人运动、足式、强化学习内容**；"FDD" 在本文中特指 quantitative model-based FDD（"the term FDD refers to quantitative model-based FDD"，p.6）。
- 本卡读法：精读 §1、§2、§3 全部（被动/主动取舍、FDD 延迟、误报/漏检、集成设计是重点）、§4；略读 Table 1–4 与参考文献表。

## 1. 这篇综述怎么给方法分类
- §1 引言：1.1 什么是 FTC（必须先做失效分析 FMEA/FTA/ETA 与结构分析；FTC = 控制器 + 冗余部件）；1.2 起源与分类（被动 PFTC / 主动 AFTC，按"冗余怎么用"区分）；1.3 **安全与渐近稳定的关系**；1.4 动机；1.5 结构。
- §2 被动 FTC 的发展：2.1 思想；2.2 发展与分类（Table 1：线性系统 — 稳定互素分解、图方法、返回差矩阵、参数空间法、鲁棒控制、极点配置、PI、LQ、自适应；非线性系统 — Hamilton–Jacobi 不等式、变结构、无源性、Lyapunov、滑模、模糊）；2.3 总结。→ F1。
- §3 主动 FTC 的新进展（2008 年后）：3.1 思想（Fig. 5：FDD、控制律、冗余管理三单元协同）；3.2 三大类：3.2.1 与安全相关的 FDD（残差生成、决策工具、**FDD 延迟分析**；Table 2：降低误报同时提高检测率）→ F3、F8；3.2.2 与安全相关的可重构控制（Table 3：处理状态约束 — MPC、序列规划、QP、自适应；处理不准确 FDD 信息与模型不确定 — 动态逆、滑模、虚拟执行器/虚拟传感器、Lyapunov–Krasovskii、鲁棒控制）→ F5；3.2.3 FDD 与重构的集成（Table 4：监督切换、分层结构、安全停车/安全可控性、**混合 FTC**）→ F8、F5；3.3 有意思的话题：3.3.1 可靠性与 FTC 设计结合；3.3.2 过渡过程管理；3.3.3 有限时间镇定/跟踪；3.3.4 智能部件 → F10；3.4 总结（6 条工业要求）。
- 对应主树：整体 → M12；"先兜底再诊断" → M9、M11F；FDD 延迟与误报 → L10a；可恢复性 → L5；计算与模型依赖 → L1。

## 2. 方法族与代表论文
（[综述引用] 取自本文正文或参考文献表，链接均未核；PDF 的表中只给"作者（年）"，完整题目取自本文参考文献表。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F1 被动 FTC | 固定控制器对"正常 + 设计基准故障（design basis faults）"同时鲁棒，不需要 FDD、重构、冗余管理；必然在正常工况下做出牺牲、有保守性 | Veillette, Medanic, Perkins, "Design of reliable control systems", IEEE TAC 1992（正文 p.5 的 "Veillette et al., 1992"，参考文献表题目未展开核对）；Benosman & Lum, "Application of passivity and cascade structure to robust control against loss of actuator effectiveness", Int. J. Robust Nonlinear Control 20(6):673–693, 2010；Wang & Wang, "Passive actuator fault-tolerant control for a class of overactuated nonlinear systems and applications to electric vehicles", IEEE TVT 62(3):972–985, 2013 | 理论成熟（1980 年代起，Table 1 列 10 余类方法），但"没有显式的可恢复性分析" | 故障必须属于设计基准故障集；多为线性系统 |
| F2 主动 FTC 总体 | FDD、控制律、冗余管理三单元"在主动且平衡的框架下协同"；先求"可接受的控制"，再逐步提高性能 | Zhang & Jiang, "Bibliographical review on reconfigurable fault-tolerant control systems", Annu. Rev. Control 32:229–252, 2008（本文作为"之前的综述"引用，只综述 2008 年之后）；Hwang, Kim, Kim, Seah, "A survey of fault detection, isolation, and reconfiguration methods", IEEE TCST 18(3):636–653, 2010 | "FTCs have yet to be widely applied in industry"（§1.4） | 需要在线 FDD 与模型 |
| F3 模型基 FDI（含决策阈值） | 残差生成 + 残差评估；以降低误报且提高检测率为目标；自适应阈值、SPR、CUSUM、GLR 等统计决策 | Castaldi, Geri, Bonfe, Simani, Benini, "Design of residual generators and adaptive filters for the FDI of aircraft sensors", Control Eng. Pract. 18(5):449–459, 2010；Alwi & Edwards, "Fault detection and fault-tolerant control of a civil aircraft using a sliding-mode-based scheme", IEEE TCST 16(3):499–510, 2008；Zhang, Polycarpou, Parisini, 2010 自适应阈值（题目未核） | 工业已用；仍受模型精度限制（§3.4(6)） | 需要对象数学模型 |
| F8 FDI 与控制集成 / 延迟分析 | 延迟不可避免；短时检测延迟就可能显著影响稳定性；收敛率有解析结果 | Mariton, 1989（线性系统随机参数跳变，题目未核）；Shin & Belcastro, 在检测延迟下 FTC 的诱导 L2 范数上界（2006，题目未核）；Yang, Jiang, Staroswiecki, "Supervisory fault tolerant control for a class of uncertain nonlinear systems", Automatica 45:2319–2324, 2009 | 有理论界，但主要用于线性/低维系统 | 线性系统、已知故障类型 |
| F5 重构控制律 | MPC + 在线重新分配（含状态约束）、QP、自适应；对付不精确 FDD 的滑模、虚拟执行器、动态逆、鲁棒控制 | Benosman & Lum, "Online references reshaping and control reallocation for nonlinear fault tolerant control", IEEE TCST 17(2):366–379, 2009；Bateman, Noura, Ouladsine, "Fault diagnosis and fault-tolerant control strategy for the Aerosonde UAV", IEEE TAES 47(3):2119–2137, 2011；Richter & Lunze 的虚拟执行器（2010/2011，题目未核） | 研究为主，少量 UAV 应用 | 需要（延迟的、不精确的）故障后模型；计算量大（§3.4(6)） |
| F8/S4 混合 FTC 与安全停车 | 被动控制器当"安全控制器"争取时间，诊断可靠后再切优化的重构控制；安全停车：先维持临时安全平衡点 | Yu & Jiang, "Hybrid fault-tolerant flight control system design against partial actuator failures", IEEE TCST 20:871–886, 2012（本文引为 "Yu & Jiang, 2012"，参考文献表未在已读片段核对题目）；Gandhi & Mhaskar, "A safe-parking framework for plant-wide fault-tolerant control", Chem. Eng. Sci. 64(13):3060–3071, 2009；Du, Nease, Mhaskar, "An integrated fault diagnosis and safe-parking framework for fault-tolerant control of nonlinear systems", Int. J. Robust Nonlinear Control 22(1):105–122, 2012 | 少数工作；被作者推荐为解决实时问题的"一个可行选项" | 被动控制器要能撑过诊断时间；要存在可达的临时平衡点 |
| F7 可恢复性（recoverability） | 由系统结构性质决定"能容忍多严重的故障"；多数 FTC 设计缺少这一显式分析 | Blanke, Kinnaert, Lunze, Staroswiecki, "Diagnosis and fault-tolerant control", Springer 2006；Staroswiecki, 2002（题目未核） | 概念成熟（结构分析），设计中很少用 | 需要结构/模型信息 |
| F10 智能部件（smart components） | 带自诊断的传感器、容错执行器、容错驱动器；能预测部件故障 | Isermann, "Fault-diagnosis applications: Model-based condition monitoring: Actuators, drives, machinery, plants, sensors, and fault-tolerant systems", Springer 2011；Muenchhof, Beck, Isermann, 2009（题目未核） | 刚起步 | 硬件内置诊断 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页；期刊页） | 白话解释 |
|---|---|---|---|
| F1, L2 | "A passive FTC puts more emphasis on robustness for all conceivable cases within the design basis faults rather than striving for optimal performance in reaction to any specific fault." | §2.1, p.4（p.49） | 被动容错照顾所有预设情形，不追求某一种故障下的最优。（被动 vs 主动取舍之一） |
| F1, L2 | "Since various fault scenarios and normal conditions are included, sacrifices have to be made even under the normal operating conditions." | §2.1, p.4（p.49） | 为兼顾故障，连无故障时的性能也要让步——和"域随机化范围越大越保守"同构。 |
| F1, L15, L3 | "No alternative exists for situations where an excessive quantity of fault cases have to be accommodated simultaneously" | §2.3(1), p.5（p.50） | 要同时容忍太多种故障时，被动设计没有办法。 |
| F1, F7 | "most existing FTC design approaches lack this explicit analysis." | §2.3(1), p.5（p.50） | "这个故障到底能不能容忍（可恢复性）"，大多数设计方法都没有显式分析。 |
| F1, L5 | "the asymptotic stability of the faulty system may not be sufficient to prevent system break-down." | §2.3(2), p.5（p.50） | 故障后系统渐近稳定并不足以保证不出事故——要看瞬态是否越过安全界。 |
| F8, L10a | "If unfavourable FDD information is supplied it will produce incorrect reactions, compromising safety." | §3.2(1), p.6（p.51） | 诊断信息不好，重构就会做出错误反应，危及安全。（对"误诊代价"的直接表述） |
| F8, L10a | "FDD design needs to reach a balance between a low rate of false alarms and a high rate of fault detection." | §3.2(1), p.6（p.51） | 诊断设计要在"少误报"和"多检出"之间取平衡。 |
| F8, L10a | "The consequence of a false alarm may be incorrect and potentially expensive reactions, such as the removal of a fully functional component in an airplane, or shutting down a working NPP." | §3.2.1(1), p.7（p.52） | 误报的后果例子：把完好部件拆掉、停掉正常运行的核电站。 |
| F8 | "faults that are not detected promptly can develop into major disasters." | §3.2.1(1), p.7（p.52） | 漏检同样危险：没及时发现的故障可能发展成大事故。 |
| F8 | "A lower threshold can detect the faults quicker, but with increased rate of false alarm." | §3.2.1(2), p.7（p.52） | 阈值调低检测更快，但误报增加——检测延迟与误报率的取舍。 |
| F8, L10a | "It is found that even a short detection delay may significantly affect the stability." | §3.2.1(3), p.7（p.52） | 即使很短的检测延迟也可能显著影响稳定性（作者转述 Mariton 1989 对线性随机跳变系统的分析）。 |
| F8, F5 | "Safety-critical systems have a limited amount of time available for recovery when they are suffering malfunctions in operation" | §3.2(3), p.6（p.51） | 出故障的系统能留给恢复的时间很有限。 |
| F8, F5 | "In some urgent situations, it is required that maintaining system safety can still be achieved without waiting for the final convergence of the FDD algorithm." | §3.2(2), p.6（p.51） | 紧急情况下不能等诊断完全收敛就得先保住安全。 |
| F5, L1 | "most of the existing FTC methods solely rely on mathematical models, how to approach to the true behaviors of faulty dynamical systems with high-fidelity is still a challenge particularly for large-scale and complex systems." | §3.4(6), p.10（p.55） | 现有方法几乎都靠数学模型，如何逼近故障系统的真实行为仍是挑战。 |
| F2 | "FTCs have yet to be widely applied in industry." | §1.4, p.3（p.48） | 容错控制在工业界还没有被广泛采用。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F1, L5 | "The transient performance of system variables may need to be emphasized in future research in order to overcome this issue." | §2.3(2), p.5（p.50） | 未来要更重视瞬态性能（是否越过安全界），而不只是渐近稳定。 |
| F8 | "one viable option of addressing real-time issues is by incorporating a safe parking controller or passive FTC into an active FTC to ensure the safety of the post-fault system and earn an additional block of time for FDD." | §3.2.3, p.8（p.53） | 推荐方案：把安全停车控制器或被动 FTC 放进主动 FTC，替诊断争取时间。 |
| F8, M11F | "how to integrate safety constraints into transient management should be explicitly investigated." | §3.3.2, p.9（p.54） | 过渡（切换）过程的管理要显式纳入安全约束。 |
| F7, F5 | "the recoverability (Blanke et al., 2006; Staroswiecki, 2002) needs to be taken into account, so that the physical limits of the faulty system are not violated." | §3.3.3, p.9（p.54） | 做有限时间容错控制时要考虑可恢复性，别违反故障后系统的物理极限。 |
| F2 | "more effort still needs to be made to bridge the gap between the scientific methods proposed by the academic community and the technological solutions required by the industry." | §4, p.10（p.55） | 学术方法与工业需求之间的差距仍要弥合。 |
| F5 | "one has to consider whether the reconfigurable control can be driven by the limited energy source to ensure safety from an actuator energy point of view." | §3.4(4), p.9（p.54） | 重构后的控制量必须在执行器能量/能力范围内可实现。 |

## 5. 与上一篇综述相比
由主编者补。（提示：本文与 Zhang & Jiang 2003/2008 同一课题组；作者自己说本文只覆盖 2008 年之后的主动 FTC，且以"安全"为线索重新组织。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：legged / quadruped / walking / locomotion / robot / hexapod 在全文（含参考文献）均为 0 次；"wheel" 2 次，都是航天器反作用轮容错控制的参考文献（Hu, Huo, Xiao 2013 等）。没有任何机器人运动内容。
- 想法 1｜"安全 ≠ 稳定"的判据（§1.3）：关键变量不得越过硬安全界，哪怕只是瞬态 → 把"摔倒/关节越限/力矩饱和"当作安全界，评价故障后是否越界而不只看最终是否稳定 → 学习型足式需要：定义安全变量与界（如躯干姿态、足端离地时间）并做评测 → 对应 L5、L6、L12a。
- 想法 2｜恢复时间预算（§3.2(3)、Fig. 6）：可用恢复时间取决于"系统状态、故障、故障发生时刻"，诊断需要的时间取决于工作点、故障类型和严重度 → 把"诊断+重构耗时 < 可用恢复时间"当作可测量的评测量 → 学习型足式需要：估计跌倒前剩余时间，并测量诊断延迟 → 对应 M11F、L9、L10a。
- 想法 3｜混合 FTC（§3.2.3(4)）：被动"安全控制器"在故障被检出后立刻启用，给 FDD 争取时间，再切到针对性的重构控制 → 解决诊断需要时间而系统等不起 → 需要：一个对多种故障"够用"的鲁棒基础策略，加诊断可信度判据 → 对应 L10a、M9、M11F。
- 想法 4｜误报/漏检率作为一对设计指标（§3.2.1，Table 2；一个例子里两者均低于 0.3%）→ 学习型足式评测可同时报告误诊率与漏诊率，而不只是诊断精度 → 需要：带标注的故障注入测试集 → 对应 L10a、L6。
- 想法 5｜不要为追求性能把剩余执行器逼到极限（§3.4(3)(4)）：优雅降级，并检查重构控制是否在执行器能量/能力范围内 → 需要：故障后的可达力矩范围或饱和监测 → 对应 M12W、F7。

## 6b. 专项检索
（对 R_P14.txt 全文检索，计数含参考文献表；12 页干净文本层，无 OCR 重复。）

| 关键词组 | 命中 | 文本怎么说 |
|---|---|---|
| redundancy / over-actuated / functional redundancy | redundan* 42 次；over-actuat* 0（仅参考文献标题 "overactuated nonlinear systems ... electric vehicles"，Wang & Wang 2013）；functional redundancy 0 | 全文最核心概念：§1.1（p.2）"In most cases redundancy is the key for FTCs; with proper design, a FTC becomes a successful real-time redundancy management process."；并说冗余应从更广的意义理解，不只是多余的传感器/执行器（p.2）："It can include the way how system reconfigures its remaining resources to deal with the fault conditions."；§1.2（p.3）"FTC is about the management and utilization of system redundancy."；"analytical redundancy can replace hardware redundancy for FDD purpose"（p.2）。没有讨论异类执行器互相顶替。 |
| control allocation / reallocation / effectiveness matrix | allocat* 1 次（仅参考文献 "control reallocation"）；正文 "re-al-location"（连字符断行）1 次；effectiveness 1 次（参考文献标题 "loss of actuator effectiveness"） | §3.2.2（p.8）只一句：基于 MPC 的在线 re-allocation（重新分配）策略来自 Benosman & Lum 2009，作用是 "modifying the output reference and explicitly integrating with the system state constraints"。未提效率矩阵，未展开控制分配。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator 约 34 次；lock/stuck 作为故障类型 0 次（"lock" 只来自 "block"）；outage 1 次（"actuator outages"，p.5） | 执行器故障多作为被动 FTC 的设计基准（Veillette 1995 "only a certain subset of actuator failures can be accommodated, instead of all possible faults"，p.5）和有限时间 FTC 的对象（p.9）。未区分卡死、失效、效率下降等故障类型。 |
| wheel* / wheeled-legged / in-wheel / rover | wheel 2 次（参考文献："Reaction wheel fault tolerant control for spacecraft..."）；in-wheel、rover 0 | 无轮式移动机器人内容；参考文献里有电动车 passive FTC（Wang & Wang 2013）。 |
| legged / quadruped / hexapod / walking / locomotion | 0 | 未提及。 |
| diagnosab* / isolab* / detectab* / identifiab* | 全为 0；recoverab* 4 次（p.5、p.9） | 没有"可诊断性"，但有"可恢复性（recoverability）"：§2.3(1)（p.5）"How serious faults can be tolerated is solely dependent on the recoverability."；并指出多数设计缺少显式分析。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI error | false alarm 15 次；missed detection 4 次；misdiagn* 0；delay 19 次（含 "time delay" "FDD delay" "switching delay"） | **本文的强项**：§3.1（p.6）"The FDD unit needs to indicate the true status of the whole system as promptly and accurately as possible, while rejecting false alarms resulting from noise or spurious signals."；§3.2.1（p.7）误报/漏检的代价与取舍（引文见 §3）；§3.2.1(3) FDD 延迟分析：参数估计型 FDD 收敛率 "proportional to 1/k"，状态估计型 "exponential rate of convergence"（p.7–8）。引用的案例里一个滤波器组做到 "both the rates of false alarm and missed fault detection are less than 0.3%"（p.7，Castaldi et al. 2010）。没有出现 misdiagnosis（把 A 故障当作 B 故障）一词，也没有"误诊类型"的分析；其"incorrect reactions"指向的是诊断信息不好。 |
| learning-based / RL FTC | learning、reinforcement、neural 均 0；fuzzy 7 次（被动 FTC 的模糊控制、模糊逻辑调模型切换概率） | 无学习型 FTC 或学习型 FDD。 |

## 7. 可信度标注
- 版本：Elsevier 正式版（Annu. Rev. Control 39:46–57），文本层干净；全部引文逐条用脚本对照 R_P14.txt 核对过。
- 本 PDF 不含 Jiang & Yu 2012（已核实，见开头）。涉及"被动 vs 主动"系统比较的内容，本卡只引用本文对 2012 篇的转述。
- 表中"代表论文"题目取自本文参考文献表，只在已读到的片段中核对了部分条目；标"题目未核"的表示只有作者年份。链接均未核。
- 精读范围：正文 PDF 第 1–10 页；参考文献只用于核对题目。
- 作者在本文中对"FDD 延迟的影响"主要转述前人线性系统理论结果（Mariton 1989 等），未提供数值例子；因此不能把它读成"实测延迟对闭环的影响"的量化结论。
