# 2020｜A Survey on Active Fault-Tolerant Control Systems
- 作者与单位：Alireza Abbaspour（通讯作者）、Sohrab Mokhtari、Kang K. Yen（Florida International University 电气与计算机工程系，迈阿密）；Arman Sargolzaei（Tennessee Technological University 机械工程系）。单位来自全文首页。
- 出处与状态：正式发表。Electronics 9(9):1513，类型 Review，2020-09-15 发表（2020-07-29 收稿，09-09 接收），MDPI 开放获取。DOI 10.3390/electronics9091513。Semantic Scholar 引用数 212（2026-12-05 查）。
- 链接：正式版 https://doi.org/10.3390/electronics9091513 ；无 arXiv 版（未见）。
- 全文获取：已读全文（MDPI PDF，pdftotext 提取，共 24 页，其中正文 1-16 页，参考文献 17-24 页；页码 = PDF 页 = 期刊 "x of 24"）。
- 覆盖范围：容错控制（FTC，fault-tolerant control：部件出故障后系统仍能稳定、性能可接受的控制）的入门级综述：故障定义与类型（§2）、被动 vs 主动 FTC（§3）、故障检测与隔离 FDI（§4：模型基、知识/数据基、两者结合）。重点是 FDI，重构控制律只各给一段。不讲机器人运动，不讲强化学习；没有提到任何足式机器人。
- 本卡读法：精读 §2、§3 全部（被动/主动的取舍是本卡重点）、§4 开头与 §4.3、§5；略读 §4.1-4.2 中各类观测器与统计方法的细节。

## 1. 这篇综述怎么给方法分类
- §2 故障分类：按位置分（plant 对象故障 / sensor 传感器故障 / actuator 执行器故障）；按时间特性分（abrupt 突发 / incipient 早期缓变 / intermittent 间歇）；并列出执行器具体失效形式：floating（自由浮动不出力）、runaway/hardover（冲到饱和）、lock/stuck（卡死）。
- §3 FTC 两大类：§3.1 被动 FTC（预先设计一个固定的鲁棒控制器，不需要知道故障信息）→ F1；§3.2 主动 FTC（先检测诊断，再由监督层改控制器）→ F2，下分五种"补偿方式"：§3.2.1 切换式（预设一组控制器按故障切换）→ F5；§3.2.2 分层式（FDI 后用自适应或滚动时域控制重构）→ F5、F8；§3.2.3 安全停车（safe parking，先把系统停在临时安全平衡点）→ F5（也接近 N4 的 S4 备份策略）；§3.2.4 解析反馈补偿（把估计出的故障量直接反馈抵消）→ F5、F10；§3.2.5 混合 FTC（被动控制器先兜底，等诊断可靠后再切主动）→ F1+F2、F8。
- §4 FDI 三大类：§4.1 模型基（卡尔曼滤波 KF/EKF/UKF、未知输入观测器 UIO、H∞ 鲁棒检测、滑模观测器 SMO）→ F3；§4.2 知识基（统计：PCA、ICA、PLS、SVM；非统计：神经网络 ANN、模糊逻辑）→ F4；§4.3 模型+知识结合（如神经网络+非线性观测器）→ F3+F4。
- 对应主树：执行器故障容错整体 → M12；FDI 中的状态/故障估计 → M6；安全停车、混合 FTC 的"先兜底" → M9；神经网络 FDI → M10 只算弱相关（它不讲不确定性量化）。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；参考文献表无 DOI 字符串，以下链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F1 被动 FTC | 固定鲁棒控制器 + 硬件冗余；方法有滑模、H∞、LQ、模糊、Lyapunov、控制分配；"less lag between fault occurrence and accommodation"，计算量低 | Alwi et al., "Fault tolerant sliding mode control design with piloted simulator evaluation", J. Guid. Control Dyn. 31:1186-1201, 2008；Wang & Wang, "Passive actuator fault-tolerant control for a class of overactuated nonlinear systems and applications to electric vehicles", IEEE TVT 62:972-985, 2013（链接未核） | 设计简单、应用广（§3.1，p.5）；缺点：依赖硬件冗余、保守、对预设集合外的故障无保证 | 故障必须属于"specified fault/failure scenarios"（预设故障集）；常需要冗余硬件 |
| F2 主动 FTC 总体 | 三步：Detection → Supervision → Control（Fig. 4）；三个设计要点：诊断准确、对不完美诊断鲁棒、重构比"可用恢复时间"快 | Zhang & Jiang, "Bibliographical review on reconfigurable fault-tolerant control systems", Annu. Rev. Control 32:229-252, 2008；Jiang & Yu, "Fault-tolerant control systems: A comparative study between active and passive approaches", Annu. Rev. Control 36:60-72, 2012（链接未核） | 作者称近年研究重心已转向主动 FTC（§3.1 末，p.5） | 需要在线 FDI 单元能给出故障位置和大小 |
| F5 重构：切换式 | 预设候选控制器按故障类型与严重程度切换；关键是驻留时间（dwell time，两次切换之间的最短间隔），其上界是"检测区间" | Allerhand & Shaked（用 LMI 保证切换 FTC 稳定，题目未在正文给出）；Yang, Jiang, Staroswiecki, "Supervisory fault tolerant control for a class of uncertain nonlinear systems", Automatica 45:2319-2324, 2009（链接未核） | 有稳定性理论（LMI、驻留时间分析） | 故障种类要事先列举，每种配一个预设控制器 |
| F5 重构：安全停车 | 故障时先把系统维持在一个临时安全平衡点，等主动控制器再推回正常平衡点 | Gandhi & Mhaskar, "A safe-parking framework for plant-wide fault-tolerant control", Chem. Eng. Sci. 64:3060-3071, 2009；Du, Nease, Mhaskar, "An integrated fault diagnosis and safe-parking framework for fault-tolerant control of nonlinear systems", Int. J. Robust Nonlinear Control 22:105-122, 2012（链接未核） | 只一段介绍，未评价 | 需存在可达的临时平衡点 |
| F5/F10 解析反馈补偿 | 用实时 FDI 估计出的故障量作反馈抵消；"need very accurate FDI information with minimum delay" | Abbaspour et al., "An Adaptive Resilient Control Approach for Pressure Control in Proton Exchange Membrane Fuel Cells", IEEE TIA 55:6344-6354, 2019；Hu, Niu, Wang, "Spacecraft attitude fault-tolerant control based on iterative learning observer and control allocation", Aerosp. Sci. Technol. 75:245-253, 2018（链接未核） | 多为作者团队自己的工作（燃料电池、多智能体、航天器） | 故障估计要准且快 |
| F8 混合 FTC（FDI 与控制集成） | 被动控制器先当安全控制器，FDI 得到可靠信息后再做最优重构 | Yu & Jiang, "Hybrid fault-tolerant flight control system design against partial actuator failures", IEEE TCST 20:871-886, 2012（链接未核） | 一段介绍，作为兼顾两者优点的方案 | 被动控制器要能撑过诊断所需时间 |
| F3 模型基 FDI | 观测器产生残差（residual，实测与模型预测之差），超过阈值报警；KF/EKF/UKF、UIO、H∞、SMO 各有 Table 1 优缺点 | Willsky & Jones（广义似然比 GLR 方法，题目在参考文献中截断）；Talebi, Khorasani, Tafazoli, "A recurrent neural-network-based sensor and actuator fault detection and isolation for nonlinear systems with application to the satellite's attitude control subsystem", IEEE TNN 20:45-60, 2009（综述把它放在 §4.3 模型+神经网络结合型；链接未核） | 最老、理论最完备（1971 年起）；主要弱点是依赖模型精度 | 需要数学模型（可线性化）；KF 需高斯噪声；SMO 需匹配条件与最小相位条件 |
| F4 数据驱动/知识基 FDI | 把诊断看成模式识别；PCA/ICA/PLS/SVM/ANN/模糊 | Li, Liu, Qin, Zhou, "Quality relevant data-driven modeling and monitoring of multivariate dynamic processes: The dynamic T-PLS approach", IEEE TNN 22:2262-2271, 2011；Yi & Etemadi, "Line-to-line fault detection for photovoltaic arrays based on multiresolution signal decomposition and two-stage support vector machine", IEEE TIE 64:8546-8556, 2017；结合型（§4.3）：Sheibat-Othman et al., "Support vector machines combined to observers for fault diagnosis in chemical reactors", Can. J. Chem. Eng. 92:685-695, 2014；Abbaspour et al., "Neural adaptive observer-based sensor and actuator fault detection in nonlinear systems: Application in UAV", ISA Trans. 67:317-329, 2017（链接均未核） | 工业中已大量应用（柴油机、轴承、电驱动、风机） | 需要大量历史数据（含故障数据，若为有监督）；可能检测不到"未定义"的故障类型 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F1, L3, L15 | "Passive FTC strategies rely on the assumption that the system will maintain its asymptotic stability of the closed loop under specified fault/failure scenarios. However, this assumption may not be sufficient to prevent system break down in the presence of a large number and unforeseen faults." | §3.1, p.5 | 被动容错只对"事先想到的"故障有保证；故障多或没预料到时可能崩溃——类似只在训练分布内鲁棒。 |
| F1, L2 | "passive FTC systems focus on the robustness of the system considering all the scenarios rather than the optimal performance for each scenario" | §3.1, p.5 | 被动方案为了照顾所有故障情形而牺牲正常情形的性能——与"域随机化范围越大越保守"是同一个取舍。 |
| F8, L10, L10a | "False fault alarm and inaccurate fault measurement have a direct impact on the performance of the active FTC system. This inaccuracy will lead to a negative reaction to the fault and would even endanger the system stability." | §3.2, p.6 | 主动容错一旦误报或估错故障，会做出错误的补偿，甚至让系统失稳——"自信地估错"的经典表述。 |
| F8 | "Third, the time spent for fault recovery should be less than the available time for recovery." | §3.2, p.6 | 诊断+重构的总时间必须短于系统还能撑住的时间（对会摔倒的系统尤其关键）。 |
| F5, F8 | "These approaches need very accurate FDI information with minimum delay." | §3.2.4, p.7 | 直接用故障估计值去抵消故障的方法，对诊断的精度和延迟最敏感。 |
| F3, L1 | "the dependency of the model-based FDI approaches to the accuracy of the dynamic model can be considered to be their main weakness" | §4.1.3, p.12 | 模型基诊断的最大短板是要准确模型。 |
| F3, F10 | "However, this strong robustness makes them insensitive to incipient faults when they have small size during the initial phase" | §4.1.3, p.12 | 对扰动越鲁棒的观测器（如滑模），越看不见刚开始的小故障——鲁棒性与灵敏度的冲突。 |
| F4, L3, L4 | "knowledge-based approaches need a large amount of data for training and suffer from the high computational load, and they may not be able to detect undefined fault types." | §4.3, p.15 | 数据驱动诊断要大量数据，而且训练时没定义过的故障类型可能检测不到——与学习策略的 OOD 问题同构。 |

## 4. 作者点名的未来方向（原文引用）
本综述没有专门的"未来方向"章节，结论（§5）只是总结。以下是正文里作者明确推荐或总结为"更好"的做法，严格说属于"推荐方案"而非"未来方向"：

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F8, M9 | "the passive controller is used as a safe controller until a reliable controller based on the information received from the FDI unit is achieved." | §3.2.5, p.8 | 混合容错：先用被动鲁棒控制器兜底，等诊断可靠了再切到针对该故障的控制器。 |
| F3+F4 | "To leverage the advantages of these two types of FDI approaches and reduce their dependency on model accuracy and computational power, a combination of these two methods was suggested." | §4.3, p.15 | 把模型基与数据驱动诊断结合，减少对模型精度和数据量的依赖。 |
| F2, F8 | "the controller performance is primarily dependent on their FDI unit in providing timely and accurate fault information." | §5, p.16 | 结论：主动容错的好坏主要取决于诊断是否及时、准确。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：在全文中检索 "legged" "quadruped" "walking" "hexapod" "locomotion" "humanoid" "biped"，计数均为 0。"robot" 出现 5 次（含参考文献；正文例子是机械臂 IMU 故障、移动机器人定位），没有任何足式或轮足内容。
- 想法 1｜混合 FTC："被动兜底 → 诊断可信后切主动"（§3.2.5）→ 解决诊断需要时间、而系统等不起的矛盾 → 搬到学习型足式需要：一个对多类故障都"够用"的鲁棒基础策略（相当于被动部分），一个能给出"诊断可信度"的估计器，以及切换时机的判据 → 对应 L10a 自信地估错、M11F 故障下恢复、L5。
- 想法 2｜"恢复时间预算"作为设计约束："the time spent for fault recovery should be less than the available time for recovery"（§3.2）→ 把诊断延迟+重构延迟与"离摔倒还有多久"比较 → 需要能估计跌倒前剩余时间（或稳定裕度）→ 对应 M11F、L9、L6（评测时可报告"检测延迟"与"可用恢复时间"）。
- 想法 3｜安全停车（safe parking）：故障时先进入临时安全平衡点，再回正常工况（§3.2.3）→ 解决"边诊断边保持安全"→ 足式需要定义"安全姿态"（如降低重心站稳、轮足切到纯轮静止）且该姿态在故障下仍可达 → 对应 M11F、M12W、L9。
- 想法 4｜切换的驻留时间与检测区间（§3.2.1）→ 解决频繁切换导致失稳 → 若足式策略按诊断结果切换子策略/潜变量，需要类似的"最短驻留时间"约束 → 对应 L11（技能切换）、L5。
- 想法 5｜鲁棒性—灵敏度冲突：对扰动越鲁棒的观测器越看不见早期小故障（§4.1.3）→ 提醒：一个对扰动高度鲁棒的学习策略，其内部估计也可能"淹没"慢性退化 → 需要单独的退化检测通道 → 对应 L15 复合故障、L10。

## 7. 可信度标注
- 全部引文来自 R_abbaspour2020.txt（pdftotext 阅读顺序版），已逐条核对；PDF 中 H∞、χ²、破折号等特殊字符提取为乱码，引文避开了这些位置。
- 代表论文均取自参考文献表；参考文献只标 [CrossRef]，没有 DOI 字符串，故全部"链接未核"。Allerhand & Shaked 的题目在提取文本中被截断，未写全题。
- 本综述水平：入门级、描述性；很多结论（如被动 FTC 更保守）是定性陈述，无定量对比；不少代表工作来自作者团队自己（燃料电池、UAV、网络攻击）。"主动 vs 被动"的系统比较请以其引用的 Jiang & Yu 2012 为准。
