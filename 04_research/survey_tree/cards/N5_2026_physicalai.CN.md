# 2026｜Physical AI: A Survey of Models, Learning, Systems, and Open Challenges
- 作者与单位：Bin Gao、Anuj Gautam、Aritra Bagchi、Yunkai Liang、Wentao Li、Ronghui Zhu、Zhi Zhou、Yancan Mao、Xiao Yan、Xin He、Qingyun Zou、Wenshuo Yue、Dan Chen、Zhanglu Yan、Fei Xu、Huize Li、Weijie Wang、Tao Ouyang、Tulika Mitra（共 19 人）。首页单位：National University of Singapore（第一作者 Bin Gao 与最后作者 Tulika Mitra 均署名 NUS），另有 IIT Bombay、中山大学、华中科大、武汉大学、华东师大、University of Central Florida、Fondazione Bruno Kessler、中南大学。
- 出处与状态：预印本。arXiv 2610.21171，v1 2026-10-15，v2 2026-10-17（本卡所读版本）；PDF 页眉分类 eess.SY。arXiv 摘要页未显示 Comments 与 journal-ref（2026-12 查看）。
- 链接：arXiv https://arxiv.org/abs/2610.21171 ；正式版：未见。
- 全文获取：只读指定章节（arXiv PDF v2，共约 87 页，其中正文到 p.76，其后为参考文献）。
- 覆盖范围：系统级的"物理 AI"综述：任务表示与记忆、预测与动作生成模型、数据、学习与适应、本体与控制、计算系统、评测、安全、开放问题。结论自己写明"Manipulation provides the main technical evidence, with examples from other robotic systems clarifying shared mechanisms and constraints."（§11, p.75），即证据以操作任务为主；足式只有零星案例（RMA、DayDreamer、ANYmal 等），不是足式专门综述。
- 本卡读法：按要求只精读 §5.5（迁移与适应）、§5.6（持续学习）、§9.3（运行时安全：监控、动作过滤、恢复与人工接管）、§10.2.2（从失败中学习）、§10.3（适应期间的安全）、§10.4.3（更少人工的恢复），加引言（§1，只读摘要与 §1.1–1.2 开头）与结论（§11）。其他章节没读；为统计足式提及，对全文做了关键词检索，检索命中的少数几处（p.32 DayDreamer、p.42 学习式状态估计）读了上下文，在下面表里标注"检索命中，不在指定精读范围"。

## 1. 这篇综述怎么给方法分类
- 本综述自己的结构：§5 Learning and Adaptation（§5.5 Transfer and Adaptation：5.5.1 任务适应、5.5.2 环境适应、5.5.3 跨本体迁移、5.5.4 仿真到真实；§5.6 Continual Learning：5.6.1 变化存放在哪里——外部记录与技能库 / 独立参数模块 / 共享参数更新，5.6.2 能力保持）；§9 Safety（§9.3 Runtime Safety：9.3.1 监控、9.3.2 动作过滤、9.3.3 恢复与人工接管）；§10 Open Challenges（§10.2.2 从失败中学习、§10.3 适应期间的安全、§10.4.3 更少人工的恢复）。
- 映射到主树 id：§5.5.2 环境适应（随机化、条件策略、校准）→ M1、M4（RMA）、M2（SimOpt 校准）；§5.5.4 仿真到真实 → L1、M1、M2、M4；§5.6 持续学习 → M7、L8；§9.3.1 监控 → M10；§9.3.2 动作过滤（CBF、可达性、预测安全滤波器、Simplex）→ M9、L5；§9.3.3 恢复与接管 → M11（恢复技能）、M9（回退）、L9、L11；§10.3 → L5、L8、L15（"combined failures"，类比）；§10.4.3 → M11F（故障下恢复）。
- 映射到领域方法族 id（本卡归 N5 为主，但 §9.3 大量与 N4 重叠）：§9.3.1 监控（健康 / 新鲜度、一致性与进度、预测式）→ **U5**、**U4**；KnowNo 等用保形预测的求助 → **U2**、**U5**；§9.3.2 → N4 的 **S3**（安全滤波器）与 **S4**（Simplex / 备份策略）；§9.3.3 "回退阶梯"与"学习型恢复"→ **S4**、**U5**；§10.2.2 → **U6**（失败数据回收与诊断）；§10.3 → **S6**（验证）。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| M4 / 条件推断（环境适应） | RMA：先在仿真里用特权的条件隐变量训练策略，再训练模块从状态-动作历史推断这些隐变量；真机上只有推断出的隐变量在变，是"条件推断而非在线参数学习" | Kumar, Fu, Pathak, Malik, "RMA: Rapid Motor Adaptation for Legged Robots", 2021, arXiv:2107.04034；Lee, Hwangbo, Wellhausen, Koltun, Hutter, "Learning quadrupedal locomotion over challenging terrain", Science Robotics 2020, arXiv:2010.11251 [综述引用] | 真机已验证（A1、ANYmal） | 隐变量要能从可部署观测中辨识；综述指出"Distillation cannot recover privileged information that those observations do not identify"（p.37） |
| M1 / M2 随机化与校准 | 随机化扩大覆盖，校准处理具体失配；自动域随机化（ADR）按边界处表现调整范围；SimOpt 用真实回合校准仿真分布 | ADR（综述 [169]，题目未核）；SimOpt（综述 [172]，题目未核）[综述引用] | 灵巧手等已验证 | 只能适应被选来随机化的参数；综述写明窄分布会漏、过宽浪费容量 |
| U5 / U4 监控（§9.3.1） | 三类监控：系统健康与新鲜度；动作一致性与任务进度；预测式（潜空间动力学 + 失败分类器） | Agia et al., "Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress", 2024, arXiv:2410.04640（Sentinel）；Liu, Dass, Martín-Martín, Zhu, "Model-Based Runtime Monitoring with Interactive Imitation Learning", 2023, arXiv:2310.17552；REFLECT、AHA（题目未核）[综述引用] | 研究阶段，多在操作与移动操作 | 预测式需要模型精度与低计算延迟；进度监控需要任务语义理解 |
| S3 / S4 动作过滤（§9.3.2） | 安全滤波器 = 监控 + 干预；可达性滤波器、CBF-QP、预测安全滤波器、Simplex（切换到已验证的备份控制器） | Hsu, Hu, Fisac, "The Safety Filter: A Unified View of Safety-Critical Control in Autonomous Systems", 2023, arXiv:2309.05837；Wabersich & Zeilinger, "A Predictive Safety Filter for Learning-Based Control of Constrained Nonlinear Dynamical Systems", Automatica 129, 2021；Ames et al., "Control barrier functions: Theory and applications", ECC 2019；Sha, "Using simplicity to control complexity", IEEE Software 18(4), 2001 [综述引用] | 理论较完备；工业 / 机械标准里有成熟的停止类别 | 需要已知动力学、新鲜的状态估计、可行的备用控制；CBF-QP 在约束边界附近可能无解 |
| U5 / M11 / S4 恢复与接管（§9.3.3） | 回退阶梯（受控减速、隔离制动、断电）；学习型恢复 Recovery RL；ThriftyDAgger 在"新颖或高风险"时请人接管，受监督预算限制 | Hoque et al., "ThriftyDAgger: Budget-Aware Novelty and Risk Gating for Interactive Imitation Learning", 5th Conference on Robot Learning；Luo et al., "Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning", 2024, arXiv:2410.21845 [综述引用] | 研究阶段（操作、仿真） | 需要人在环、受控交接、恢复状态覆盖足够 |
| M7 / L8 持续学习（§5.6） | 变化可存放在外部记录与技能库、独立参数模块（适配器）、共享参数（回放、EWC）；评价要看前向迁移、遗忘、后向迁移 | TAIL、LOTUS、LIBERO 的终身学习基线（综述 [233]、[59]、[177]，题目未核）[综述引用] | 研究阶段，操作任务序列 | 需要任务序列与保留测试；共享更新有遗忘风险 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| M4, L3 | "Calibration and condition inference are limited by observability: physical parameters cannot be reliably identified when they produce indistinguishable trajectories." | §5.5.4, p.37 | 校准和条件推断受"可观测性"限制：不同参数造成同样轨迹时，无法可靠分开。 |
| M4, L1 | "Distillation cannot recover privileged information that those observations do not identify." | §5.5.4, p.37 | 把特权教师蒸馏给学生，补不回学生观测里根本辨识不出的信息。 |
| L2 | "A narrow distribution can miss deployment conditions, while an overly broad one wastes capacity; neither covers unmodeled contact or execution effects." | §5.5.4, p.37 | 随机化范围太窄漏掉真实情况，太宽浪费容量，而且都覆盖不了没建模的接触和执行效应。 |
| M4, L6 | "Appearance and dynamics shifts should be evaluated separately, such as varying lighting and texture while fixing physics, then changing payload or friction." | §5.5.2, p.36 | 评测要把外观变化和动力学变化分开测。 |
| L8 | "Shared updates may improve new tasks while degrading earlier skills." | §5.6.1, p.37 | 在线更新共享参数可能提高新任务、却破坏旧技能。 |
| L8, L5 | "Continual learning must therefore determine which past experiences to retain, how to protect existing capabilities, and when updates are safe to deploy." | §5.6.1, p.37 | 持续学习要回答保留什么经验、怎么保护已有能力、什么时候更新才可安全上线。 |
| U5, L10 | "Signals differ in cost and warning time, and no single signal proves task failure." | §9.3.1, p.67 | 不同监控信号成本、预警时间不同，没有哪个信号能证明任务失败。 |
| L10a（自信地估错的另一面：监控看不见语义错误） | "However, these monitors cannot verify task semantics: grasping the wrong cup may trigger no system-health alarm." | §9.3.1, p.67 | 系统健康类监控只看传感器 / 新鲜度，抓错杯子这类语义错误它不会报警。 |
| U5 | "Predictive monitoring provides earlier warnings, but its effectiveness depends on model accuracy and computational latency." | §9.3.1, p.67 | 预测式监控预警更早，但取决于模型精度和计算延迟。 |
| U5, L6 | "Evaluation must therefore consider missed failures, false alarms, lead time, and intervention costs, rather than detection accuracy alone." | §9.3.1, p.68 | 监控器要同时报告漏报、误报、提前量和干预成本，不能只报准确率。 |
| S3, L5 | "Continuous-time guarantees do not automatically extend to sampled or delayed execution." | §9.3.2, p.68 | 连续时间的 CBF 保证搬到离散采样、有延迟的实际执行里并不自动成立。 |
| S3, L10 | "Small tracking errors do not prove model validity, and excessive perception latency can invalidate physical safety guarantees." | §9.3.2, p.68 | 跟踪误差小不能证明模型有效；感知延迟太大会让安全保证作废。 |
| S4, L5 | "Safe switching requires a justified recoverable region, sufficient lead time for sensing and switching delays, and rules for returning control without compromising safety or causing excessive switching." | §9.3.2, p.68 | 切换到备份控制器要有被论证过的可恢复区域、足够提前量，以及不抖动的"切回"规则。 |
| L15（共因故障） | "Shared scheduling, memory, power, or state-estimation failures can disable both the policy and its safeguards." | §9.3.2, p.68 | 共享的调度、内存、供电或状态估计故障可能同时让策略与保护层失效。 |
| M11, L9 | "Importantly, stopping is not always safe: freezing a legged robot mid-stride may cause a fall." | §9.3.3, p.69 | 停下不一定安全：腿式机器人迈步中途冻结可能摔倒。这是综述里唯一直接涉及足式安全的一句。 |
| M11F, L11 | "Reaching a safe state does not establish that the remaining task is feasible" | §9.3.3, p.69 | 到了安全状态不代表剩下的任务还能做。 |
| M11, U5 | "Its reliability depends on coverage of recovery states and calibration of the switching rule, including missed detections and false alarms." | §9.3.3, p.69 | 学习型恢复策略是否可靠，取决于恢复状态覆盖是否够、触发规则校准得好不好。 |
| L9, U5 | "However, its risk estimate concerns task success rather than physical harm, so human takeover complements rather than replaces physical safety mechanisms." | §9.3.3, p.69 | 求助判据估的是"任务会不会失败"而不是"会不会造成物理伤害"，所以人工接管不能代替物理安全机制。 |
| U6, L10 | "However, identifying difficult states does not establish their causes." | §10.2.2, p.72 | 找到"难状态"并不等于知道失败的原因。 |
| U6 | "Observed outcomes constrain possible explanations, but do not identify causes or validate corrective actions by themselves." | §10.2.2, p.72 | 只看结果缩小不了原因，也验证不了修正是否有效。 |
| L15, L5 | "Payload changes, occlusion, unavailable operators, hardware faults, and adversarial attacks can invalidate multiple safety mechanisms simultaneously" | §10.3.1, p.73 | 负载变化、遮挡、没人可求助、硬件故障等可以同时让多个安全机制失效。 |
| L8, L10 | "Adaptation can invalidate these claims by changing policy behavior, monitor calibration, or filter compatibility." | §10.3.2, p.73 | 适应本身会改变策略行为、监控器校准和滤波器兼容性，使旧的安全结论失效。 |
| L10（检索命中，不在指定精读范围） | "Learned representations can simplify estimation pipelines but do not guarantee calibrated uncertainty or generalization to unseen dynamics. Runtime monitoring therefore requires explicit confidence estimates or independent consistency checks." | §6.2.3, p.42 | 学习式状态估计不保证校准的不确定性与对没见过的动力学的泛化，因此运行时监控要有显式置信度或独立一致性检查。此处在讲 RMA / ANYmal 类估计。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L5, L15 | "The key challenge is maintaining safety guarantees under changing conditions and combined failures." | §10.3.1, p.73 | 核心挑战：在条件变化与多重故障同时出现时仍保持安全保证。 |
| L5, L10 | "Reliable safety requires timely detection, valid fallback actions, and verification under joint failures." | §10.3.1, p.73 | 可靠的安全需要及时检测、有效的回退动作，以及在联合故障下的验证。 |
| L5, L8 | "Release tests therefore need to exercise the updated policy together with its monitor, filter, and fallback under the changed conditions." | §10.3.2, p.73 | 更新后的发布测试要把新策略连同监控器、滤波器、回退一起测。 |
| M11F | "The challenge is connecting these stages after a failure changes the physical state and remaining goal." | §10.4.3, p.73 | 挑战是在失败改变了物理状态和剩余目标之后，把"安全态恢复、任务可行性恢复、任务续做"几个阶段接起来。 |
| M11F, L6 | "Compare methods from identical failed states through resumption, assistance, or justified termination without intervening resets." | §10.4.3, p.73 | 评测恢复方法要从同一个失败状态出发，比较续做、求助或有理由的终止，中途不能人工复位。 |
| U6 | "Choosing between targeted data collection and direct system repair requires considering diagnostic uncertainty, potential errors, and total correction costs rather than defaulting to more data." | §10.2.2, p.72 | 失败后是补数据还是直接修系统，要看诊断的不确定性与总成本，不要默认"多收数据"。 |
| L8, L5 | "Advancing Physical AI requires moving beyond isolated model performance toward integrated systems capable of robust, efficient, safe, and autonomous physical interaction under changing real-world conditions." | §11, p.76 | 结论：不能只看单个模型表现，要做能在变化的真实条件下稳健、安全、自主运行的整体系统。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（-layout 全文，正文 p.1–76，按行计）：legged 4（p.39 腿式操作、p.41 腿式状态估计、p.44 全身控制、p.69 停止与摔倒）、quadruped 8（p.6, 24, 32, 36, 40, 42, 70）、locomotion 6（p.6, 24, 36, 42, 45, 52）、wheeled 2（p.40 跨本体 token、p.70 攻击实验）、humanoid 16、walking 0、hexapod 0、biped 0；actuator 10、fault 10（多数在计算系统 / 安全章节）。足式的实质内容只有：RMA 与 ANYmal 的环境适应（§5.5.2、§5.5.4）、DayDreamer 四足无复位学站立行走（p.32，检索命中）、p.69 那一句"停止不总是安全"。没有任何轮足混合运动内容，没有执行器故障的专门讨论。
- 可借鉴点 1（回退阶梯与"安全态不等于任务可续"）：原领域做法 = 把应急分成受控减速、隔离制动、断电等层级，并区分三种结果：安全态恢复、任务恢复、任务续做；明确"断电可能让机器人失稳"（§9.3.3） → 解决"监控报警之后怎么回退才不引入新危险" → 前提：对具体机器人做系统级危险分析，验证回退时传感与执行能力仍可用；对足式 / 轮足而言"停下是否安全"取决于当前步态相位 → 对应 M11F、M12W、L9。
- 可借鉴点 2（监控器的评价三件套：误报、漏报、提前量）：原领域做法 = 阈值监控器用"提前量 = 报警到失败事件的间隔"评价，误报需要独立的失败或前兆标签，且"成功阻止了失败不算误报"（§9.3.1） → 解决"只报准确率看不出能不能来得及干预" → 前提：能定义失败事件并给回合打标签，监控与控制切换的延迟已知 → 对应 L6、L10a。
- 可借鉴点 3（多机制联合失效要成组测试）：原领域做法 = 把学习、规划、监控、滤波、恢复视为相互依赖的一组，要求在"联合故障"下验证，且更新后重新验证（§10.3.1–10.3.2），并指出共享的状态估计 / 供电 / 调度故障可同时拖垮策略与保护层（p.68） → 解决"单独测每个模块都过，叠加故障就崩" → 前提：保护层与策略在资源与状态估计上要有独立性，或至少知道共享部分 → 对应 L15、L5。
- 可借鉴点 4（先诊断失败原因再决定补数据还是修系统）：原领域做法 = 失败可能来自定位误差、缺纠正行为、接触 / 坐标系失配或延迟，各有不同对策；"只识别难状态不等于知道原因"（§10.2.2） → 解决"遇到失败就盲目加数据" → 前提：要有组件级的测试能指向失败来源（观测、延迟、动力学、执行器），并同时记录人工与复位成本 → 对应 U6、L10。
- 本综述没有的内容：没有专门针对足式 / 轮足的失败检测与恢复；"自信地估错"（L10a）只以"监控看不见语义错误""学习式估计不保证校准"两句体现；没有执行器故障诊断。

## 7. 可信度标注
- 所有引文来自 arXiv v2 PDF 的 pdftotext -layout 输出，页码按换页符计数（PDF 页与页脚页码一致）。引文避开含破折号 / 特殊字符的句子。
- 综述的关键证据来源是操作任务；其中 ThriftyDAgger 的人工实验是"十名参与者监督仿真插销机器人"，不是足式。
- 作者单位按首页上标整理，只写到单位层级。
- ADR、SimOpt、TAIL、LOTUS、LIBERO、REFLECT、AHA 的完整题目没有逐条核，只写综述编号或名称。ThriftyDAgger 的年份未写（综述参考文献只标 "5th Conference on Robot Learning"）。
- 本卡没有读 §3、§4、§6（除 p.42 一处）、§7、§8、§9.1–9.2、§9.4、§10.1、§10.5–10.6；若某节点"未提及"仅指本卡读过的范围，不代表全文没有。
