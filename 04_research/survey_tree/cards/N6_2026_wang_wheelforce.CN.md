# 2026｜Data-driven integration of wheel force sensing and yaw stability control in distributed drive electric vehicle: A review and perspective
- 作者与单位：Wenjie Wang（重庆大学机械与车辆工程学院；韩国汉阳大学汽车工程系）, Ran Shu（重庆理工大学车辆工程学院）, Yijie Yu, Zhigang Chu, Hongyu Shu（通讯作者，均为重庆大学）。来自 PDF 第 1 页作者栏。
- 出处与状态：正式发表（期刊 Review Article）。Annual Reviews in Control 61 (2026) 101051，DOI 10.1016/j.arcontrol.2026.101051。PDF 第 1 页：收稿 2025-11-03，修改 2026-01-26，录用 2026-02-02，在线 2026-02-18。
- 链接：https://doi.org/10.1016/j.arcontrol.2026.101051 ；arXiv：无。
- 全文获取：已读全文（期刊 PDF，共 18 页：正文 14 页 + 参考文献与作者简介 4 页；按 PDF 页码引用，与期刊页码标注一致。第 14 页末尾是结论，致谢与参考文献随后）。
- 覆盖范围：四轮独立驱动电动车（DDEV）的横摆稳定性控制（主动转向、直接横摆力矩控制 DYC、集成控制），论证为什么需要"直接测量轮胎-路面力"（轮力传感 WFS），并综述轮力传感器和用 WFS 数据改进模型基与数据驱动控制的办法。这不是容错控制综述：执行器故障、故障诊断几乎不是主题（见 6b），只有一句话提到线控转向的容错。完全不涉及足式或轮足机器人。
- 本卡读法：精读摘要、§1、§2（全部）、§3.2 直接横摆力矩控制、§5.1–§5.5、§6；§3.1/§3.3 与 §4（传感器结构）只略读；参考文献只用关键词检索。

## 1. 这篇综述怎么给方法分类
作者自己的结构（PDF 第 1-2 页目录）：
- §2 偏航稳定控制的瓶颈：2.1 对轮胎力的模型依赖、2.2 模型不准的来源、2.3 模型误差的影响、2.4 间接估计与鲁棒控制的局限、2.5 轮力传感（WFS）作为直接途径、2.6 赋能数据驱动/AI 控制。
- §3 DDEV 的横摆稳定控制：3.1 主动转向（AFS/ARS/4WS）、3.2 直接横摆力矩控制 DYC、3.3 集成主动控制。
- §4 轮力传感器现状：按安装位置分为轮胎内、轮辐、轮毂、转向节、球铰五类（4.1–4.5）。
- §5 用 WFS 改进稳定性控制：A 模型基（5.1 轮胎模型在线辨识、5.2 整车动力学模型在线辨识、5.3 路面附着变化在线辨识、5.4 实时实现与 ECU 约束）；B 数据驱动控制（5.5：数据驱动建模 + DRL）；C 离线设计（5.6 道路载荷谱）。
- §6 结论：三个高优先级方向。

对应领域族 id（本文不是容错综述，仅部分对应）：§3.2 的上层横摆力矩 + 下层转矩分配 → A2（约束优化分配，含电机饱和）；§2.4 的 EKF/UKF 间接估计 → F3 的邻近（估计状态与路面参数，而不是故障）；§5.5 的 DRL → F6 的邻近（但对象是横摆稳定，不是故障）；§5.5 的"安全 DRL + 控制屏障函数" → S3；§5.5 的 PINN/高斯过程残差学习 → S5 邻近。
主树 id：L10/L10a（"估计不准却照常执行"的车辆版本：高估附着）、L1、L5、M9。
本综述特有的 N6-NEW：
- N6-NEW-005 轮力直接测量：直接测轮胎-路面接触力，作为"路面实际给了多少力"的真值，用来校准轮胎模型、估计附着系数（§2.5, §5.1–5.3）。
- N6-NEW-006 事件触发的在线参数更新：模型预测力与测量力的误差超过阈值才启动参数估计（§5.1, p12），以节省 ECU 计算。
注意：这两项处理的是"路面/轮胎侧"的不确定性，不是"执行器侧"的故障；它们的价值在于说明"路面侧"的变量在车辆领域被当作一个独立、需要专门观测的因素。

## 2. 方法族与代表论文
（[综述引用]；DOI 综述只在参考文献中给出少数；链接未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| A2 两层结构：上层横摆力矩 + 下层转矩分配 | "The upper-level controller monitors the vehicle motion state and calculates the required total external yaw moment ... The lower-level (torque allocation) controller then optimally distributes this demand into individual wheel torque commands" 并考虑电机饱和限制（§3.2, p8） | Lin et al. 2022（分层 DYC）；Tarhini et al. 2024、Hu et al. 2025（分配时兼顾能耗/防滑）；Hu et al. 2020（轮胎利用率与功耗的折中）。链接未核 | 综述把转矩分配视为"complex optimization problem"，并说详细算法"can be found in review papers (Asperti et al., 2024; Zhao et al., 2024)"，本文不展开（p8） | 需要知道电机饱和上限；轮胎模型来自 Magic Formula 等（参数可能不准，§2.2） |
| F3 邻近：EKF/UKF 间接估计路面与状态 | "Online estimation algorithms, such as the Extended Kalman Filter (EKF) and the Unscented Kalman Filter (UKF), employ standard vehicle sensors (IMU, WSS, SWAS, GNSS) to infer key vehicle states and parameters"（§2.4, p6） | Berntorp & Di Cairano 2018；Liu et al. 2021（状态估计）。链接未核 | 综述认为是"partial remedies"，不能根治（见第 3 节） | 依赖模型假设与传感器质量；瞬态下有滞后 |
| N6-NEW-005/006 轮力传感 + 在线模型校准 | 直接测量接触力，事件触发更新轮胎/车辆模型参数（§5.1–5.3） | Shu et al. 2024, 2025（球铰型轮力传感器，本文作者团队，p11）；Maurya et al. 2020（智能轮胎）。链接未核 | 传感器目前"predominantly applied in research or testing"，量产困难（§4.5, p11）；表 1 各类型成本均为"High cost"，仅球铰型标"Low cost"（p12） | 需要额外传感器；ECU 算力有限（10-20 ms 周期，§5.4, p13） |
| F6 / A8 邻近：DRL 偏航与转矩分配 | "Recent studies propose DRL-based strategies for DYC (Jafari et al., 2025a; Wei et al., 2022) and adaptive torque distribution (Deng et al., 2023)"（§5.5, p14） | Jafari et al. 2025b（TD3 无模型 DYC）；Wei et al. 2022；Deng et al. 2023（注：其参考文献标题为"Fault-tolerant predictive control with deep-reinforcement-learning-based torque distribution for four in-wheel motor drive electric vehicles"，p15；正文只称"adaptive torque distribution"，未提容错） | 综述："the viability and efficacy of these strategies in safety-critical vehicle control are dependent on high-fidelity, real-time physical data"（p14） | 需要高保真实时物理数据（作者认为靠 WFS 提供） |
| S3 邻近：安全 DRL | 用控制屏障函数或约束策略优化防止不安全动作；WFS 提供"proximity to physical limits (friction circle)"（§5.5, p14） | Zhang, Dai, Zhang & Wang 2025（CBF 引导 DRL，场景是匝道并线）；Yan et al. 2025（约束 RL，油耗优化）。链接未核 | 只是展望，未见本文自己的实验 | 需要摩擦圆等物理极限的实时信息 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L10, L10a | "The controller may either overestimate the available tire-road friction and issue commands that exceed physical limits (risking spin-out), or conversely, be overly conservative and underutilize the vehicle's stabilization potential." | §2.3, p6 | 控制器若高估路面附着，就会下达超出物理极限的命令而甩尾；若低估，则过于保守。这是"估计不准还照常执行"在车辆里的写法。 |
| F3, L10 | "Estimators may exhibit delays or inaccuracies during rapid transients (e.g., sudden friction changes)." | §2.4, p6 | 路面摩擦突然变化时，间接估计会滞后或不准。 |
| F3 | "These methods act as partial remedies but do not fundamentally resolve the lack of direct information about the crucial tire-road interaction forces." | §2.4, p6 | EKF/UKF 和鲁棒控制只是部分补救；缺的是对轮胎-路面力的直接信息。 |
| A2 | "However, the effectiveness of differential driving during aggressive maneuvers is fundamentally constrained by motor torque saturation." | §3.2, p8 | 差动驱动产生横摆力矩的效果受电机转矩饱和限制，极端工况下可能给不出指令要的力矩。 |
| A2 | "If the combined demand at any wheel exceeds the motor's saturation limit, the delivered torque will be capped." | §3.2, p8 | 任何一个轮子的转矩需求超过饱和就被截断，横摆力矩因此给不足。 |
| L1, L3 | "While challenges remain regarding sample efficiency, real-time computation, and formal verification, the integration of WFS data will significantly enhance the potential of both data-driven modeling and data-driven control" | §5.5, p14 | 作者承认数据驱动方法的样本效率、实时计算、形式化验证仍是难点。 |
| L4（部署） | "The aforementioned structures are predominantly applied in research or testing, facing challenges in their implementation in mass-production vehicles." | §4.5, p11 | 现有轮力传感器多用于研究与测试，难以量产。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L10, F3 | "Robust multi-modal friction estimation: Advance real-time algorithms for estimating tire-road friction coefficients under combined-slip conditions, leveraging multi-axis data from WFS." | §6(1), p14 | 复合滑移工况下实时、稳健地估计路面摩擦系数。 |
| L10, M17 | "This vision-force integration can enable pre-emptive friction estimation by combining visual road recognition with ground-truth force feedback, allowing the vehicle to proactively adjust stability control strategies before entering a hazardous zone." | §6(1), p14 | 视觉识别路面 + 力反馈，在进入危险路面之前就预判摩擦。 |
| L5, S3 | "Verifiably safe data-driven control: Design safety-assured frameworks for data-driven control, such as safe DRL policies that embed WFS-derived physical constraints via control barrier functions" | §6(3), p14 | 把物理约束用控制屏障函数嵌入安全 DRL，保证学习和部署阶段的稳定。 |
| L4 | "Computationally efficient ECU adaptation: Develop lightweight, verifiable parameter estimation methods optimized for automotive-grade ECU" | §6(2), p14 | 开发能在车规 ECU 上运行、可验证的轻量参数估计。 |

## 5. 与上一篇综述相比
由主编者补。（本文摘要自称"prior reviews cover yaw stability control or sensor technologies separately, few integrate them for DDEVs"，p1。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（全文 txt）："legged"、"quadruped"、"hexapod"、"walking"、"locomotion"、"humanoid" 均为 0；"robot" 6 次，全部在参考文献（会议名 "intell robot appl"、期刊 International Journal of Intelligent Robotics 的一篇论文）和作者简介（"robot joint reducers"、"robotic joints"）；正文 0 次；"rover" 0 次（唯一命中是作者名 Roveri）。结论：综述本身与足式、轮足无关。
- 想法 1（N6-NEW-005：路面侧变量需要被单独观测）。原领域做法：把"路面附着系数、轮胎特性漂移、载荷变化"列为三类参数变化（§2.2, p3），并为它们专门设计观测手段（EKF/UKF，直接力测量）。→ 解决：控制器"高估附着"导致失稳（p6）。→ 搬到学习型轮足需要：有能反映"实际接触力或打滑"的信号（力传感、足端力估计、轮速差等），才可能把"路面给的力不够"与"电机没出够力"分开；本综述没有讨论这种分开，这是判断，不是论文结论。→ 主树 L10a、T10 邻近、L12a。
- 想法 2（A2：转矩饱和使分配结果打折）。原领域做法：下层分配必须服从电机饱和（转速、温度、母线电压决定上限，p8），上层需要的横摆力矩可能给不满。→ 前提：能知道各执行器此刻真实的力矩上限。→ 对应：执行器力矩上限随温度、电压下降，与"力矩上限下降"类故障在输出层表现相似；本综述没有把二者联系起来。→ 主树 M12W、L15 邻近。
- 想法 3（N6-NEW-006：事件触发的在线更新）。原领域做法：只有"模型预测力与测量力的误差超过阈值"才触发参数估计（§5.1, p12），以省算力。→ 前提：有测量真值（WFS）。对学习策略的类比是"仅在预测误差超阈值时才更新适应模块"。→ 主树 L8（在线适应）。
- 想法 4（S3：用物理极限做安全 DRL 的约束）。原领域做法：WFS 提供"摩擦圆"接近程度，作为 CBF 或约束策略优化的输入（§5.5, p14）。→ 前提：需要实时的力极限信息；本文仅作为展望，没有结果。→ 主树 L5、M9。
- 本综述未提及：执行器故障的分配（只有一句线控转向容错）、效率矩阵、功能冗余、可诊断性、误诊代价、足式与轮足。

## 6b. 专项检索
（"正文"指不含参考文献；"全部"含参考文献与作者简介。）

| 关键词组 | 命中数（正文 / 全部） | 文本说了什么 |
|---|---|---|
| redundan*、over-actuat*、functional redundancy | 0 / 0；over-actuat* 0 / 1 | 未提及。唯一命中是参考文献表里 Tarhini 等 2025 一篇论文的标题（题目含 "over-actuated iwm vehicles"，p17），正文没有"过驱动/冗余"的讨论。 |
| control allocation / torque allocation / reallocation | 9 / 11 | p2：横摆稳定控制由三部分构成，"The third part allocates torque to each wheel."；p6：§2.5(2)(d) "accurately distributing the desired total yaw moment ... among individual wheel torques requires a precise understanding of how wheel torque translates to longitudinal and lateral forces"（"精确知道轮转矩如何变成纵向、侧向力"）；p8 §3.2 两层结构与电机饱和（见第 2、3 节）。全部是健康执行器下的分配；没有效率更新。 |
| effectiveness matrix | 0 / 0 | 未提及。（"effectiveness"三次均为普通用法。） |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator fault/failure 1 / 1；其余 0 / 0 | 全文唯一一处：§3.1 p8 "recent studies have focused on the fault-tolerant control of SBW systems to ensure safety under actuator failures, which is a prerequisite for their application in stability control (Yang et al., 2025)"（线控转向，不是驱动）。p8 的 4WIS 列表里还有 "adaptive fault-tolerant MPC (Oh et al., 2023)" 一笔。参考文献里另有 Xing 2024（轮毂电机故障下的制动转矩重分配）、Zhang 2024（AFS+DYC 的故障诊断与容错）、Deng 2023，正文均未展开。 |
| wheel*、in-wheel、rover | wheel* 88 / 148；in-wheel 3 / 12；rover 0 / 0 | 车辆语境。p7 "Recent advancements in in-wheel motor technology ... have facilitated the implementation of four-wheel independent steering (4WIS)"；p11 轮毂电机使转向节演变为电机壳体，进而提出球铰力传感。 |
| legged / quadruped / hexapod / walking / locomotion / humanoid / wheeled-legged | 各 0 / 0 | 完全未提及。 |
| diagnosab* / isolab* / detectab* / identifiab* | 各 0 / 0 | 未提及。"diagnos"仅三处（p10），指轮毂轴承的故障诊断："Presently, this method is primarily applied to fault diagnosis rather than high-precision dynamic control that demands real-time feedback."，与执行器故障无关。 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI | 各 0 / 0 | 未提及。最近的一句是对估计器的滞后："Estimators may exhibit delays or inaccuracies during rapid transients (e.g., sudden friction changes)."（p6），指路面参数估计，不是故障检测。 |
| 电机故障 vs 路面（打滑、附着） | friction/adhesion 16 / 35；slip 10 / 24 | 本文对"摩擦"讲得很细，是主要不确定性来源之一（p3 "Road adhesion changes: The tire-road friction coefficient () varies significantly and unpredictably with environmental factors."）；但没有一处把"电机力矩没出来"与"路面摩擦不够"作为需要区分的两种原因来讨论。可对照的是：作者建议靠测量轮胎-路面力来更可靠地识别峰值附着（p13："identify the peak friction coefficient () with higher confidence and faster convergence compared to purely dynamics-based methods"）。 |
| learning-based / RL / DRL | learning-based/data-driven 11 / 34；reinforcement/DRL 3 / 24 | §5.5 p13-14：数据驱动建模（RNN、LSTM、NARX、GP 残差、PINN）与 DRL（DYC、转矩分配）；见第 2 节。没有"学习型容错"的讨论。 |

## 7. 可信度标注
- 版本：期刊正式版 PDF（Annual Reviews in Control 61:101051），不是预印本。正文 14 页均有读到，详见下一行。
- 精读页：1-3、5-9、11-14；第 4 页（2DOF 模型）、第 10 页（传感器分类）、第 12 页表 1 略读；参考文献只做关键词检索。
- 提取质量：R_ 顺序版中希腊字母和下标丢失（如摩擦系数 μ、侧偏刚度 C），引文中凡缺符号处已避免或以 "( )" 保留；一处引文 "Road adhesion changes: The tire-road friction coefficient () varies..." 括号内的 μ 缺失。
- 摘要与正文的小差异：摘要称"limited algorithm adaptability to nonlinear force transmission"，正文未再展开此点；本卡不引。
- 本卡"想法 1、2"中把本综述与执行器故障/可诊断性连起来的部分是我的判断，综述本身没有这样写。
- 未能验证：参考文献 DOI；Deng et al. 2023 全文（只见题目含 "Fault-tolerant"）。
