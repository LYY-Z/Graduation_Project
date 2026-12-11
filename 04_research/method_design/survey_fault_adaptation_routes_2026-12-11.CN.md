# 调研：足式 / 轮足机器人在执行器失效后继续运动的几条技术路线（2026-12-11）

> **这份文件是什么**：按"技术路线"整理事实，不给建议。它是对 [state_of_the_art_2026-12-09](../novelty/state_of_the_art_2026-12-09.CN.md)（按主题整理）和 [unimplemented_baselines_feasibility_2026-12-10](../novelty/unimplemented_baselines_feasibility_2026-12-10.CN.md)（按基线可行性整理）的补充。那两份已写过的论文，这里只补这次新查到的事实（主要是：失效是不是运动中突然发生、怎么知道哪个坏了、延迟多少），其余直接引用那两份。
>
> **三个问题**（每条路线都按这三条报告"做到了哪一步"）：
> (a) 多个执行器同时失效，且分布在不同的腿上；
> (b) 失效在运动中突然发生（而不是一开始就坏着）；
> (c) 一个控制器覆盖很多种失效组合。
>
> **怎么查的**：
> - 网络检索 28 次（检索词见第 7 节，全部是通用学术词，没有带任何项目信息）。
> - 24 篇 arXiv 论文下载 PDF，用 pdftotext 转成文本后按关键词（sudden / onset / delay / latency / detect / flag / limitation 等）检索并读命中段落。表中标 **"全文检索摘读"**：读了相关段落，没有逐行通读全文。其中 ReLimb、D-Reflex、Saving the Limping、Hou 2024、Adaptive Gait Timing、TOLEBI、DreamFLEX 的关键段落是我本人逐段读过的（标 **"关键段落已读"**）。
> - 其余只看了检索结果片段（标 **"片段"**）或摘要（标 **"摘要"**）。
> - **没有核对**：IEEE Xplore / Springer 全文（Liu RA-L 2025、FT-Net、FT-CPG 仍只有题录）；论文图里的数值（只能读到坐标轴和图注，读不到曲线上的点）。
> - 发表状态：凡是我没在本次核实的，标"未核"；已在 12-09 核实表里核过的，沿用 12-09 的结论。

## 0. 先认识几个词

| 词 | 一句话解释 |
|---|---|
| 失效标志（fault flag） | 告诉控制器"第 i 个电机坏了"的输入。可以来自仿真真值、电机总线、或一个学出来的估计器 |
| 隐式推断 | 控制器不拿失效标志，只看过去一段传感器历史，自己"看出来"哪里不对 |
| 行为库（repertoire） | 事先在仿真里算好的很多种步态，坏了以后在真机上挑一个能用的 |
| 质量-多样性（QD，quality-diversity） | 一类优化方法，目标不是找一个最好的解，而是找"很多不同且各自都不错"的解，MAP-Elites 是代表 |
| 元学习（meta-learning） | 训练一个"很容易被少量新数据改好"的模型，坏了以后用几秒到几分钟的数据在线调 |
| 动力学模型 | 预测"在这个状态下做这个动作，下一刻会怎样"的模型，配合规划器（MPC）用 |
| 起始瞬态（onset transient） | 失效刚发生后的零点几秒到一两秒，机器人还在按"没坏"的方式动，最容易摔 |
| 检测延迟 | 从失效真正发生到控制器"知道"之间的时间 |

## 1. 总表（表 i）：每条路线做到的最难设置

"真机"一列只记真机上做到的；"仿真"一列记仿真里做到的。**作者事实**，出处见第 2 节。

| 路线 | (a) 多腿多执行器同时坏 | (b) 运动中突然坏 | (c) 一个控制器覆盖的组合数 | 真机最难 |
|---|---|---|---|---|
| R1 随机失效训练的单一策略（有或无失效标志） | 仿真：1–8 个关节衰减（关节健康感知，2026-10）；锁死到 6 个（ARER-MetaRL）。真机：六足 2 个大腿零力矩（CeIRL）；A1 "锁多个关节"只有一句定性（Saving the Limping） | 是：Saving the Limping 失效时刻随机；Adaptive Gait Timing 失效时刻 ~U(0,T)；DreamFLEX 真机电机过热自然失效 | 大：任意组合按概率抽，但多数论文只报单关节 | 单关节为主；Kyon 68 kg 四足运动中单关节断电（Adaptive Gait Timing） |
| R2 每种失效一个老师 → 一个学生 | 两条腿各坏大腿+小腿（AcL，11 种情形） | AcL 训练中每 300 步换一次失效；ADAPT 测了"突然衰减" | 11（AcL）；12 个单关节（ADAPT） | AcL：真机有，无数字；ADAPT：A1 单关节衰减 0.9 |
| R3 多专家 / 检测后切换 | 两条腿（IIT MoE-FT） | Hou 2024：第二阶段训练中腿的状态随机切换，专门处理"突然断电那一刻" | 4 个工况（IIT MoE-FT 论文）；3 种腿状态（Hou） | SOLO8 同一条腿 2 个关节（Hou）；IIT 真机定性 |
| R4 行为库 + 在线挑选（QD / IT&E） | 六足少两条腿（IT&E C5，真机 0.17 m/s）；六足少两条腿（进化步态重构 2025，真机） | **否**：所有 QD 工作都是"坏了以后，用若干次试验（每次一个回合）找新步态"，不处理运动中那一刻 | 一个行为库对任意损伤都可用，但每次都要在真机上试 | IT&E：5 种损伤，2 分钟内恢复；HTE：真机少一条腿 |
| R5 元学习 / 在线适应策略或动力学模型 | 仿真为主；FAMLE 真机四足一条腿损伤 | Nagabandi：仿真 Ant 在一次运行中途从正常变为瘸腿；真机六足小机器人少一条腿 | 训练时有 n 种情况，测试时可以是没见过的 | 真机都是单条腿损伤 |
| R6 形态无关 / 模块化 / 掩码策略 | 仿真：2–5 个受限（UMC），恰好 2 个（高阶结构）。LocoFormer 图中标有"Lock two legs"，只有定性 | LocoFormer：Go2 行走中锁膝，Go2-W 行驶中锁轮，"几秒"内适应 | 原理上任意，定量只有仿真 | LocoFormer：真机定性，无数字 |
| R7 基于模型的容错控制（MPC / WBC / 步态规划） | 六足两条腿（进化步态重构，假设坏腿完全脱落）；四足只做一条腿 | 本次查到的都是"已知某条腿坏了"后再规划，不处理突然发生 | 每种损伤单独设计或单独优化 | Minitaur 三条腿动态弹跳（2023 技术报告） |
| R8 专门处理"失效那一刻" | D-Reflex：一条腿上 6 个关节的多种损伤组合 | 是，这是本路线的定义 | — | TALOS 人形真机切断膝关节电源，4 次中 3 次靠扶墙没摔 |
| R9 基于历史的隐式适应（RMA 类） | 与 R1 重叠；ReLimb 用 0.1 s 历史 + 总线标志，两条腿的损伤类 | ReLimb：0 s 或 5 s 两种时刻；真机行驶中拔掉一条腿的线 | ReLimb：56 类 × 镜像 × 2 方向 × 2 时刻 = 448 个测试条件 | ReLimb：22 次真机无摔倒；拔线后 0.5–3 s 内速度为指令的 0.88–1.14 倍 |

**在轮足上**：本次专门查了 "wheel-legged fault-tolerant"、"wheel-legged leg motor failure"，仍然只有 ReLimb 和 LocoFormer（与 12-09 结论相同）。基于模型的轮足容错控制：**没有查到**，只查到轮足的 MPC 平衡（不涉及失效）和带推进器的混合机器人 M4 的仿真容错。

## 2. 按路线的作者事实

### R1. 随机失效训练的单一策略

12-09 文件已覆盖：Random Joint Masking、CeIRL、UMC、关节健康感知、ARER-MetaRL、Argus、TOLEBI、DreamFLEX、FT-WBC 的基本设置。这里只补**失效时刻**和**怎么知道坏了**。

**① Saving the Limping**（Liu, Zhang, Yin, See；arXiv 2210.00474，预印本；关键段落已读）
- 机器人：Unitree A1。失效：**单关节锁死**，用 Isaac Gym 改关节限位，允许一个小范围 tol ~ N(0, σ²)。
- **突然发生**：每个回合随机抽失效时刻 T_f ~ U(T_min, T_max)、关节 J_f ~ U{1..12}；锁死角取失效那一刻的关节角。
- 谁知道哪个坏了：老师的特权输入里有失效标志 f_t；学生只看 50 步历史（1D CNN），**隐式推断**。论文有"去掉失效标志的老师"消融。
- 仿真（每种地形 1500 次，失效后最多 20 s）：全部地形平均存活时间 56.5 %（不练失效的 44.7 %）；**P25 只有 10.8 %**（对 5.0 %）。原文："the critical failure mostly kills the robot **within seconds after joint locking**"；不练失效的策略"fails within 5 s for half of the instances"。最难的是大腿关节。
- 真机（20 s 上限）：软锁（运动中任意时刻把指令裁剪到锁死范围）髋 / 大腿 / 小腿都是 100 %（不练失效的 100 / 20 / 5 %）；硬锁（3D 打印卡扣，回合开始就锁）100 %（对 35 %，A1 自带控制器 0 %）。原文还写"We further lock multiple joints … the quadruped can still safely move forward even this situation is never seen during the training"，**没有给个数和数字**。
- 局限：只测了前进；只做单关节锁死。

**② Adaptive Gait Timing**（Gravina 等；IROS 2026，12-09 已核实；关键段落已读）
- 机器人：Kyon，68 kg 四足。失效：力矩乘效率 k，课程从部分失效逐步到 k = 0（完全断电）。
- **突然发生**：每回合抽失效时刻 t* ~ U(0, T) 和一个关节；从 t* 起到回合结束都坏。
- 怎么知道：**不给失效标志**，演员从本体历史重建特权隐变量（latent alignment）。历史长度 H ∈ {1,2,3,5,7} 的消融：**从 H=1 到 H=2 提升最大，再加长只有边际收益**，作者写"one-step temporal variations is sufficient"，取 H=3。
- 结果：仿真按前/后腿、关节类型分组报跟踪误差和存活时间（只有图，本次没读到数字）。真机：平地上运动中后左膝断电，零样本迁移，定性。
- 局限：单关节；真机只在平地。

**③ FT-WBC**（Zhong 等；arXiv 2606.24466，预印本；全文检索摘读）
- 带机械臂的四足。失效：12 个腿关节逐个注入部分（k=0.1）和完全（k=0）衰减；锁死只作泛化测试。
- 失效估计器：5 步观测窗口，输出每个腿关节的失效概率。有"用真值标签代替估计器"的消融。
- 锁死泛化：6 种锁死情况平均存活 91.1 %；90 cm 高度下存活 70 %、任务成功 45 %。
- 原文局限："currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional"。
- 失效时刻、检测延迟：本次检索到的段落里**没有给**。

**④ DreamFLEX**（Lee 等；ICRA 2025；关键段落已读）
- 补充 12-09：失效估计网络 FEMNet 输入 **5 步观测历史**（N=5），输出二值关节失效向量（BCE 训练），再用仿射变换调制策略隐变量。单关节锁死或衰减（k ≤ 0.25）。
- 图 6：Gazebo 里从正常到"右前小腿锁死"的 8 s 过程，估计的失效向量上升、步态转换，"slight increase in velocity command tracking error right after the fault occurred"。**没有给检测延迟的数字**。
- 真机：夏天实验时右前电机**过热自然失效**，"quickly detected the fault location in real-time"（没有数字）。

**⑤ TOLEBI**（ICRA 2026；HTML 全文，WebFetch 摘要，关键段落已读）
- 补充 12-09：TOCABI 人形 100 kg，12 个腿关节，**一次 1 个**，锁死或断电。90 % 的并行环境有失效。估计器：单层 GRU，输出 13 维（总体 + 每个电机）概率，阈值 0.7；**不区分锁死和断电**；**没有报估计延迟**。
- 回合内失效时刻：本次读到的内容**没有写明**是否在回合中途随机注入。
- "易摔"奖励里有一项接触力（故障阶段权重 0.3），作者说它用来减小真机上"可达 2000 N"的冲击力——这是本次查到的少数**针对失效后冲击**的奖励项。

**⑥ FT-Net**（Luo, Xiao, Lu；RA-L 2023；**片段**，全文仍打不开）
- 片段：用可变高度倒立摆模型和支撑多边形引导的无模型 RL；"identifies the fault implicitly with a neural network-based adaptor"；完全电机失效时"switch from four-legged to three-legged walking mode"；有真机。题目里有 "Failure Recovery"。失效个数、时刻、延迟：**未知**。

**R1 小结（作者事实）**：运动中突然失效 + 单关节，在真机上已有多篇（A1、Kyon、DreamFLEX 的 Go1 类平台）。多关节在不同腿上同时失效 + 运动中突然发生 + 定量真机：本路线内**没有查到**。

### R2. 每种失效一个老师，蒸馏到一个学生

12-09 已覆盖 ADAPT、AcL 的结构。本次补充：

- **AcL**（arXiv 2503.21401，预印本；全文检索摘读）："fault joints are randomly changed **every 300 simulation steps**, and the corresponding teacher policy is simultaneously switched"——训练里**有运动中切换**。故障码是 4 位二值（哪条腿坏），学生用历史动作和本体观测自己推断。零力矩在仿真和真机里都是"manually set to zero"。
- **ADAPT**（DAI'23；片段 + 12-09 已复核）：图 1 标题为 "Sudden Degradation"。片段：真机 A1 左前小腿衰减 0.9 时，单一策略和 MLP 都摔；作者解释 MLP 没有历史，"could not sense sudden state changes and switched to an adaptive gait only after large deviations, which was too late"。这是本次查到的**"检测晚了就来不及"在真机上的定性描述**之一。
- **ReLimb 的特权老师**（见 R9）：不是"每种失效一个老师"，而是一个老师只在固定难例上与学生按 β 混合控制，β 随学生变好而下降。
- **Saving the Limping**（见 R1）：一个特权老师（带失效标志）+ 一个历史学生，属于"特权蒸馏"，不是"每种失效一个老师"。

**R2 小结**：做到的最难设置是 AcL 的"两条腿、每条腿大腿+小腿零力矩"，共 11 种手工列出的情形，真机无数字。老师数随情形数线性增长，"任意组合"在这一路线里**没有查到**。

### R3. 多专家 / 检测后切换策略

- **IIT MoE-FT**（arXiv 2606.25965，预印本；全文检索摘读）：失效检测器"Following the approach of RMA"，用和状态估计器同一段观测历史，监督训练成分类器，输出故障类别分布，**按类别直接激活一个专家**（one-hot 硬选择）。原文："actuator failures cannot always be reliably identified from a single state measurement"。奖励按失效腿数切换（两条腿坏时关掉机身高度和姿态项）。**检测延迟、误判时的后果：没有报**。局限：专家不共享全部参数，每个专家只拿到对应子集的样本，策略梯度噪声更大。
- **Hou 等 2024**（ICRA 2024；关键段落已读）：SOLO8，同一条腿髋+膝两个关节，健康 / 机械锁死 / 电气断电三种状态，各一个任务策略，上层网络 + 故障判别器（MLP，输入编码后的短期状态，输出三类概率，50 Hz）。**第二阶段训练中"leg status randomly transforms"，而且可以从故障恢复到健康**。原文明确说要处理"the stable transition of gait skills at the moment of abrupt electrical failure, regardless of the robot's current joint states"，为此提出"对称环境反射初始化"（每个故障回合第一步用对称反射的状态初始化）。消融：去掉反射初始化后，中速和高速（0.8 m/s）切换的存活率下降（只有图）。**检测延迟没有报**。
- **FT-Net**（见 R1）：片段称从四足切到三足步态，但是一个网络内部切换还是多个策略切换，**未知**。
- **AcL**：一个学生、内部按故障码切步态，严格说属于 R2。

**R3 小结**：切换类方法都依赖一个分类器；查到的论文都**没有报分类器从失效到正确输出需要多久，也没有报误分类时的表现**。

### R4. 行为库 + 在线挑选（质量-多样性 / 试错学习）

**⑦ Intelligent Trial and Error（IT&E）**（Cully, Clune, Tarapore, Mouret；Nature 2015；全文检索摘读）
- 18 自由度六足真机。用 MAP-Elites 在完好机器人的仿真里算出约 13000 个步态（按每条腿着地时间比例 6 维离散）；坏了以后用贝叶斯优化在真机上逐个试。
- 损伤（真机）：C2 一条腿缩短一半，C3 一条腿断电（unpowered），C4 少一条腿，C5 **少两条腿**，C6 临时修补。
- 结果（中位数 [5%, 95%]）：参考三角步态在 C2–C5 只有约 0.04 m/s；IT&E 后 C2 0.24、C3 0.22、C4 0.21、**C5 0.17 [0.12; 0.24] m/s**。摘要："adapt to damage in less than two minutes"，约十几次试验。
- 不需要诊断哪里坏了；**每次试验是一个回合**，不处理运动中那一刻，试验之间要回到起点（这是 RTE 后来要解决的）。

**⑧ Reset-free Trial-and-Error（RTE）**（Chatzilygeroudis, Vassiliades, Mouret；arXiv 1610.04213，据检索为 Robotics and Autonomous Systems 2018，**未核**；全文检索摘读）
- 不需要重置：用 MCTS 在行为库上规划下一步动作，用高斯过程学"损伤后实际效果与库中预测的差"。仿真差速小车、仿真六足、**真机六足**；损伤：少一条腿、一条腿变短、电机故障（片段）。真机"recovers most of its locomotion abilities"。

**⑨ APROL**（Kaushik, Desreumaux, Mouret；Frontiers in Robotics and AI 2020；**片段**）
- 在仿真里为**多种情况（含多种损伤）各算一个行为库**，真机上在线挑最合适的库并用模型修正。真机受损六足避障到达目标，片段称 100 % 成功（最多 30 步）。对照 RTE。

**⑩ 分层 QD（HTE）**（Allard, Smith, Chatzilygeroudis, Lim, Cully；GECCO 2022 / 期刊版 arXiv 2210.09918，期刊据片段为 ACM TELO 2023，**未核**；全文检索摘读）
- 三层行为库（技能 → 原语 → 单腿控制器）。仿真损伤：一条腿抬起卡住（每个场景换一条腿）等；**真机只做了一种：拆掉右中腿**（15 个 Dynamixel 电机）。真机结果：动作数最多少 43 %，完全失败少 78 %（片段）。

**其他 QD**（片段或检索摘读）：
- DA-QD（Lim 等，arXiv 2109.08522）：在学到的动力学模型里做 QD，六足真机导航和损伤恢复。
- ME-ES（Colas 等，GECCO 2020）：用进化策略把 MAP-Elites 扩到深度网络控制器，"recovers from joint damage in a high-dimensional control task"（仿真）。
- DA-PPO（12-09 已覆盖）：小空间里枚举全部损伤类，最多 2 处。

**R4 小结**：(a) 做到真机少两条腿（六足）；(b) **没有**——全部以回合为单位试错，失效那一刻不在问题里；(c) 一个行为库对所有损伤共用，不需要诊断，但每次损伤后需要真机上几次到几十次试验（几十秒到几分钟）。查到的工作都是六足或机械臂，**四足和轮足上没有查到**。

### R5. 元学习 / 在线适应策略或动力学模型

**⑪ Nagabandi 等**（ICLR 2019；全文检索摘读）
- 元学习一个动力学模型先验，用最近几步数据在线更新（GrBAL 梯度式、ReBAL 循环式），配 MPPI / 随机打靶规划。
- 仿真 Ant：训练时每次随机瘸一条腿；测试时瘸一条**没见过的**腿，**并测了"一次运行中途从正常变为瘸腿"**。真机：六足小机器人少一条腿、斜坡、负载、位姿误差。真机数据量：1.5–3 小时。

**⑫ FAMLE**（Kaushik, Anne, Mouret；IROS 2020；全文检索摘读）
- 在仿真里为 n 种情况（如损伤）各学一个"情况嵌入"，共享一个条件动力学模型；真机上每 K 步用最近 M 个观测挑最像的嵌入，再和模型一起做几步梯度更新。真机四足腿部损伤或姿态传感器故障，片段称比 MAML 版本快约 66 %。

**⑬ ES-MAML / 批量爬山**（Song 等；IROS 2020；**片段**）：Minitaur 真机，用进化策略做元学习，50 个回合（约 150 s 真机数据）适应电池电压下降、加负载；引言提到"motor is broken"，**片段里没有电机失效实验**。

**⑭ Meta Strategy Optimization（MSO）**（Yu, Tan, Bai, Coumans, Ha；RA-L 2020；全文检索摘读）：带隐变量输入的策略，测试时只搜隐变量。"Weakened motors" 任务：把 Minitaur **右前腿两个电机的 P 增益设为 0.2**（从本次读到的段落看是仿真任务）；真机只演示了斜坡，15 个回合适应。

**⑮ Anne, Wilkinson, Li**（arXiv 2101.07599，预印本；全文检索摘读）：基于模型的元学习，每种训练情况一个隐向量，在线挑选，配随机打靶 MPC。仿真 SpotMicro：外力、打滑、**电机故障、截肢**。

12-09 已覆盖：ARER-MetaRL（锁死到 6 个，仿真）、Motor Stuck T-ASE 2025（只读摘要）、六足多腿元学习 CIS-RAM 2024（片段）。

**R5 小结**：真机上都是一条腿损伤；只有 Nagabandi 在仿真里明确测了"运动中途变坏"。在线更新需要的数据量从几十步到几分钟不等。

### R6. 形态无关 / 模块化 / 掩码策略

12-09 和 12-10 已覆盖：UMC（每关节一个词元，坏关节在注意力里被遮掉，2–5 个，仿真）、MS-PPO、高阶结构、Body Transformer、NerveNet、MASQ、URMA、SMP。本次补充：

- **LocoFormer**（CoRL 2025；全文检索摘读）：原文称"most locomotion controllers are myopic and only use a few hundred milliseconds of history to adapt"，所以用跨回合的长上下文。真机：Go2 **行走中**把一个膝关节的 PD 设定点改成固定值（锁死）；Go2-W **滚动中**在软件里把轮子增益置零（相当于零力矩），"instantly alters the robot's dynamics"；图 5 有 "Lock one leg"、"Lock two legs" 标签。12-09 记的"2 到 3 秒适应后能走"沿用。**只有定性，没有成功率**。如果一次试验内适应不了，会在下一次试验利用记忆改进。
- **UMC**（全文检索摘读）：把 8 类故障分成"可检测"和"不可检测"两组（例如 Detected / Undetected Motor Failure），有一个损伤检测模块从观测序列输出每关节的损伤信息。这是本次查到的**唯一把"检测得到 / 检测不到"作为评测维度**的工作。
- SMP、AnyMorph、GCNT、URMA（片段）：跨形态共享模块或 Transformer，**都没有查到失效 / 截肢的定量实验**。

**R6 小结**：把"坏关节"当成"身体变了"处理，在仿真里做到 2–5 个任意组合（UMC）；真机只有 LocoFormer 的定性演示。

### R7. 基于模型的容错控制

- **三足动态步态**（Minitaur 技术报告，arXiv 2303.02280，预印本；全文检索摘读）：已知"缺一条腿"（把右前腿收起不着地），调整其余三条腿的静息长度和力把质心移进支撑三角形，做出三足前后弹跳。作者称是"first time a tripedal dynamic gait has been implemented on a physical quadrupedal robot"。**故障已知，不处理检测和起始瞬态**。综述部分把已有工作分成"先检测再选行为"和"假设故障已知"两类，并指出准静态锁死关节步态研究多、截肢（不承重）研究少。
- **进化步态重构**（arXiv 2506.19968，预印本，作者称投 RA-L；全文检索摘读）：24 自由度六足，基于已知损伤的闭式动力学 + 差分进化优化每条腿轨迹，**不需要试错训练**；场景包括少 1 条腿、**少 2 条腿（1、6 号；3、4 号）**；约 30 代收敛，"under one hour"。假设：只要腿上任何关节坏就整条腿视为不起作用并"completely detached"。
- **Cui 等 2022**（Complex & Intelligent Systems；**片段**）：关节锁死的四足，姿态优化 + 准静态全身控制。
- **Yang & Kim 1998**（IEEE T-SMC-B；**片段**，经 Hou 2024 引用）：六足锁死关节的容错步态，经典工作。
- **自建模**：Bongard 等 2006（Science，片段）先用自模型发现与实际不符，再选动作推断损伤，然后重新找步态；T-Resilience（Koos, Cully, Mouret 2013，片段）学"在模型里和在现实里表现不一样的行为"并避开；Farghdani 等 2025（片段）只用 IMU 做损伤识别。
- **轮足**：只查到轮足 MPC 平衡（arXiv 2611.04357，扰动和力矩上限，**不涉及失效**）和 M4 混合机器人的 NMPC 仿真容错（片段）。

**R7 小结**：都假设"哪里坏了"已知或已识别；做到的最难是六足少两条腿（实物）、四足少一条腿（实物三足步态）。**运动中突然失效后的 MPC / 接触时序重构：没有查到**。

### R8. 专门处理"失效那一刻"

**⑯ D-Reflex**（Anne, Dalin, Bergonzani, Ivaldi, Mouret；RA-L 2022；关键段落已读）
- 100 kg 的 TALOS 人形（30 自由度）。思路：失效后先"别摔"——伸手扶最近的墙；之后再由别的算法辨识模型、恢复运动（原文明确把这两步分开）。
- 损伤：一条腿 6 个关节上的**组合**：截肢、被动（零力矩，可自由转）、锁死。网络输入姿态、墙距、墙角，输出手的接触点；接触点交给**不更新模型**的全身控制器（因为不知道损伤程度）。
- 检测：假设坏关节的控制板"do not answer or return an error"，机器人**周期性查询控制板**发现。
- 时间：原文"a falling humanoid robot has only a few milliseconds to make a decision"；**图 1 下半部分画了"可避免的摔倒比例随反应延迟（0 到 5 s）下降"**（曲线数值本次读不到）；机载 CPU 上分类器平均 16.7 ms（14.0–21.9 ms）。
- 结果：仿真避免了超过 75 % 的可避免摔倒；真机切断膝关节电源，4 种情形中 3 种没摔，不加反射时都摔。
- 局限：必须有墙；作者设想任务中机器人保持静平衡、动作不剧烈。

**Hou 2024 的反射初始化**（见 R3）：明确针对"突然断电那一刻、无论当时关节处于什么状态"的步态切换。

**ReLimb 的起始瞬态测试**（见 R9）：失效后 0.2 s 内总线标志还没变，策略靠原始读数撑过去。

**TOLEBI 的接触力奖励**（见 R1）：针对失效后的冲击力。

**Saving the Limping 的观察**：失效后"within seconds"内摔倒是主要失败方式（P25 存活时间很低），但论文**没有为这一段单独设计机制**。

本次专门检索"failure onset curriculum"、"recovery reflex after actuator failure"：在足式 / 轮足上，**没有查到把失效后第一秒单独训练（单独的策略、单独的课程或单独的奖励阶段）的工作**。最近的是 D-Reflex（人形，扶墙，基于模型的全身控制）和 Hou 2024（四足，反射初始化）。

### R9. 基于历史的隐式适应（RMA 类）用于执行器失效

**⑰ ReLimb**（arXiv 2612.08960，预印本 v1；关键段落已读）——补充 12-09 / 12-10 没写的部分：
- **失效时刻**：评测中损伤"at reset (0 s) or while moving (5 s)"，两种都测；训练中两种混合。
- **检测方式**：电机总线。部件丢失或断电后，该电机的数据包停止，策略**继续收到最后一次有效读数**，电机的在线标志要 **0.2 s 后**才变为离线；**一个"软瘫"（limp）的电机，编码器还在报数，标志一直在线——没有任何失效信号**。训练中还模拟了传感器掉线，所以"标志掉线"本身不等于部件丢失。
- **起始瞬态**：仿真中以 0.3 m/s 行驶时切掉前小腿，384 个回合里在标志变离线前的 0.2 s 内速度始终 > 指令的 0.73 倍，残肢从不触地。
- **对延迟和标志的敏感性**（本次查到的唯一一组系统数字）：
  - 四个轮子全丢时，屏蔽标志 → 没有一个回合达标；正常运行 → 每个方向 192 个里至少 190 个达标。
  - 一条腿截到大腿残肢，屏蔽标志 → 仍然全部达标。作者结论："flags matter mainly where the gait has to change"。
  - 四个轮子全丢、**标志晚 2 s 才报** → 384 个回合中 377 个达标。
  - 把"保持最后读数"换成"读数置零" → 前腿断电后速度谷值从指令的 0.93 倍变成 −0.27 倍。
  - 软瘫关节（无任何信号）→ 全部达标。
- **历史长度**：受控设置下 MLP 读 0.2 / 0.5 / 1 / 2 s 历史的平均 J 是 69.9 / 66.7 / 67.2 / 61.7 %，0.1 s 是 72.9 %；完整设置下 1 s 的 GRU 比 0.1 s 低 2.2 个点。
- **真机**：22 次，无摔倒。其中 8 次是**行驶中拔掉一条腿大腿以下的线**（0.18–0.30 m/s，每条腿两次）：小腿、转向、轮电机断电，标志 0.2 s 后离线；拔线后 0.5–3 s 内中位速度是指令的 0.88–1.14 倍，之后继续行驶 7–12 s 并按指令倒车。另有站立时拆掉前轮或前小腿 8 次、砂轮切后左腿 1 次、少两个或四个轮 4 次。
- 局限（原文）：初版，完整实验、消融、实现细节留到后续版本；其中计划的测试包括"1 s 和 5 s 上下文的 GRU / Transformer，有无在线标志"。

**RMA**（Kumar 等，RSS 2021；片段）：环境编码里有"电机强度"，但范围是正常波动，**不是失效**。IIT MoE-FT 的检测器"Following the approach of RMA"。

**其他用历史隐式推断的**：Saving the Limping（50 步）、Adaptive Gait Timing（H=3）、DreamFLEX（5 步）、FT-WBC（5 步）、TOLEBI（GRU）、ADAPT（Transformer）、LocoFormer（跨回合长上下文）。

**R9 小结**：ReLimb 和 Adaptive Gait Timing 两篇各自独立地发现"短历史就够、更长不更好"（前者 0.1 s 最好，后者 H=2 之后边际）；LocoFormer 的说法相反（需要数秒），但它面对的是没练过的大范围形态变化。

## 3. 表 ii：哪些工作处理失效刚发生的那一段，怎么处理

| 工作 | 机器人 | 失效是否在运动中突然发生 | 对起始瞬态做了什么 | 报了什么 | 读取 |
|---|---|---|---|---|---|
| D-Reflex（RA-L 2022） | TALOS 人形 | 是（仿真 4 s 时触发；真机切膝电源） | 单独的"反射"：学一个网络选扶墙接触点，交给全身控制器；先别摔，之后再恢复运动 | 仿真避免 > 75 % 可避免摔倒；真机 3/4；反应延迟 0–5 s 的成功率曲线（数值未读到）；计算 16.7 ms | 关键段落已读 |
| Hou 2024（ICRA 2024） | SOLO8 | 是（训练第二阶段腿状态随机切换，可恢复） | 对称环境反射初始化，专为"突然断电那一刻"的步态切换 | 去掉后中速、高速切换存活率下降（只有图） | 关键段落已读 |
| ReLimb（预印本） | 16 电机轮足 | 是（0 s 或 5 s；真机行驶中拔线） | 训练直接用原始总线读数（保持最后读数 + 0.2 s 后标志离线）；没有单独的反射策略 | 0.2 s 内速度 > 0.73 倍指令；真机拔线后 0.5–3 s 速度 0.88–1.14 倍；改成读数置零则跌到 −0.27 倍 | 关键段落已读 |
| TOLEBI（ICRA 2026） | TOCABI 人形 | 未写明 | 接触力奖励（故障阶段权重 0.3）减冲击；终止罚 −100 | 真机冲击力"可达 2000 N"，加奖励后减小（只有图） | WebFetch 摘要 |
| Saving the Limping（预印本） | A1 | 是（T_f 随机） | 没有专门机制；锁死角取失效那一刻的关节角 | 主要失败是失效后几秒内摔倒；P25 存活 10.8 % | 关键段落已读 |
| Adaptive Gait Timing（IROS 2026） | Kyon 68 kg | 是（t* ~ U(0,T)） | 没有专门机制；动作里加可学的步频，让策略自己调接触时序 | 失效后切到三足步态，步频在单支撑时升高（只有图） | 关键段落已读 |
| DreamFLEX（ICRA 2025） | 四足 | 是（Gazebo 中途触发；真机自然过热） | 没有专门机制；靠估计器 + 调制 | 失效后速度跟踪误差"slight increase"（8 s 曲线） | 关键段落已读 |
| AcL（预印本） | Go2 | 是（每 300 步换失效） | 训练中频繁切换，以学"smooth gait transitions" | 无数字 | 全文检索摘读 |
| ADAPT（DAI'23） | A1 | 是（"Sudden Degradation"） | 没有专门机制；Transformer 用历史 | 真机：无历史的 MLP"切换太晚"而摔 | 片段 |
| Nagabandi（ICLR 2019） | 仿真 Ant | 是（一次运行中途变瘸） | 每步用最近数据更新模型 | 有曲线（本次未读数值） | 全文检索摘读 |
| LocoFormer（CoRL 2025） | Go2、Go2-W | 是（行走中锁膝、滚动中锁轮） | 没有专门机制；长上下文；"Initially the robot takes a few unstable steps" | 定性；"2 到 3 秒"（12-09） | 全文检索摘读 |
| QD / IT&E / RTE / HTE / APROL | 六足 | 否 | 问题定义里不含失效那一刻 | — | — |
| 基于模型的三足步态 / 进化重构 | Minitaur / 六足 | 否 | 故障已知，从静止开始 | — | 全文检索摘读 |

## 4. 表 iii：失效怎么被检测、延迟多少、控制器对延迟有多敏感

| 工作 | 检测来源 | 报了的延迟 | 对延迟 / 检测错误的敏感性 | 真机？ |
|---|---|---|---|---|
| ReLimb | **电机总线**：数据包停止 → 0.2 s 后在线标志离线；软瘫电机不报 | 0.2 s（硬件和仿真一致） | 有数字：标志晚 2 s，四轮全丢 377/384 达标；屏蔽标志，四轮全丢 0 达标、单腿截肢仍全部达标；读数置零代替保持，速度谷值 0.93 → −0.27 | 是（8 次运动中拔线） |
| D-Reflex | **控制板不应答或报错**，周期性查询 | 计算 16.7 ms；检测延迟本身没给 | 有曲线：可避免摔倒比例随反应延迟（0–5 s）下降，作者称"only a few milliseconds to react with a high success rate" | 是（4 次） |
| DreamFLEX | 学习的估计器（5 步历史，BCE） | 没给数字；"quickly detected"（真机过热） | 没有测；FEMNet 去掉后跟踪变差 36.49 %（仿真） | 是 |
| FT-WBC | 学习的估计器（5 步窗口，每关节概率） | 没有查到 | 有"用真值标签代替估计器"的消融，本次没读到数字 | 是 |
| TOLEBI | 学习的估计器（GRU，阈值 0.7，不分锁死 / 断电） | 没有 | 没有 | 是（定性） |
| IIT MoE-FT | 学习的分类器（RMA 式，观测历史），硬选专家 | 没有 | 没有；误分类后果没报 | 是（定性） |
| Hou 2024 | MLP 判别器（短期状态，50 Hz），三类 | 没有 | 没有 | 是（SOLO8） |
| Saving the Limping / Adaptive Gait Timing / ADAPT | 隐式（历史） | 没有单独报 | Adaptive Gait Timing：历史 1→2 步提升最大；ADAPT：无历史的 MLP 切换太晚而摔（定性） | 是 |
| LocoFormer | 隐式（长上下文） | 适应约 2–3 s（12-09） | 没有 | 是（定性） |
| UMC | 学习的检测模块；把故障分"可检测 / 不可检测"两组评测 | 没有 | 按两组分别报（12-09 已记数字范围） | 否 |
| 学习式故障检测（arXiv 2604.03397，预印本） | 离线自编码器重构误差（只用完好数据训练），Minitaur 弹跳数据，单肢 | 没有 | — | 数据来自真机，离线 |
| Liu 等 RA-L 2025（Fault Joint Detection …） | 题目称"故障关节检测 + 自适应容错控制"，部分失效 | **只有题录**，无法确认 | — | 未知 |
| 自建模（Bongard 2006、T-Resilience、Farghdani 2025） | 模型预测与观测不一致（后者只用 IMU） | 分钟级（片段） | — | 是（片段） |

**合起来的作者事实**：在真机足式 / 轮足上**报了具体检测延迟**的只有 ReLimb（总线 0.2 s）；**系统地测了控制器对延迟有多敏感**的只有 ReLimb（2 s 晚报）和 D-Reflex（0–5 s 延迟曲线，人形）。学习式估计器的论文都没有报"失效后多少毫秒估计器输出翻转"。

## 5. 资料之间的不一致或存疑

1. **TOLEBI 失效时刻**：本次 WebFetch 摘要说没写明回合中途随机注入；12-09 文件写的是"锁死成功率"等，没写时刻。引用前要看原文第 III 节。
2. **FT-WBC 发表状态**：PDF 元数据里有一个 IROS 2025 的 DOI，但核对参考文献表，那是第 [18] 条（另一篇论文）的 DOI，不是 FT-WBC 自己的。按预印本处理（与 12-09 一致）。
3. **LocoFormer "Lock two legs"**：只看到图 5 的标签文字，没看到对应正文和数字。
4. **MSO 的"weakened motors"** 是仿真还是真机：本次读到的段落像是仿真任务；片段说"real Minitaur weakened leg"。未核。
5. **RTE、HTE、APROL 的期刊信息**：来自检索片段，**未核**。
6. **D-Reflex 延迟曲线**和 **Hou 2024、Adaptive Gait Timing、DreamFLEX 的曲线**：只读到坐标轴和图注，数值没读到。
7. **LocoFormer 的历史长度说法**（"myopic … few hundred milliseconds"不够）与 ReLimb、Adaptive Gait Timing 的结果（短历史最好或足够）方向相反；但三者训练分布和任务不同，不是同一条件下的比较。

## 6. 参考文献（本次新增或补充的；12-09 已列的只写简称）

| 编号 | 题目 | 状态 | 链接 | 读取 |
|---|---|---|---|---|
| ① | Saving the Limping: Fault-tolerant Quadruped Locomotion via Reinforcement Learning | 预印本（12-09 核实） | https://arxiv.org/abs/2210.00474 | 关键段落已读 |
| ② | Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | IROS 2026（12-09 核实） | https://arxiv.org/abs/2608.07328 | 关键段落已读 |
| ③ | FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation | 预印本 | https://arxiv.org/abs/2606.24466 | 全文检索摘读 |
| ④ | DreamFLEX | ICRA 2025（12-09 核实） | https://arxiv.org/abs/2502.05817 | 关键段落已读 |
| ⑤ | TOLEBI | ICRA 2026（12-09 核实） | https://arxiv.org/abs/2602.05596 | WebFetch 摘要 |
| ⑥ | FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots | RA-L 2023（12-09 核实） | https://doi.org/10.1109/LRA.2023.3329766 | 片段 |
| — | AcL；ADAPT；IIT MoE-FT；Hou 2024；UMC；关节健康感知；LocoFormer；ReLimb | 见 12-09 第 9 节 | 见 12-09 | 本次全文检索摘读（ADAPT 为片段） |
| ⑦ | Robots that can adapt like animals（Cully, Clune, Tarapore, Mouret） | Nature 2015 | https://arxiv.org/abs/1407.3501 | 全文检索摘读 |
| ⑧ | Reset-free Trial-and-Error Learning for Robot Damage Recovery（Chatzilygeroudis, Vassiliades, Mouret） | 期刊信息未核（片段：RAS 2018） | https://arxiv.org/abs/1610.04213 | 全文检索摘读 |
| ⑨ | Adaptive Prior Selection for Repertoire-Based Online Adaptation in Robotics（Kaushik, Desreumaux, Mouret） | Frontiers in Robotics and AI 2020，6:151（片段） | https://arxiv.org/abs/1907.07029 | 片段 |
| ⑩ | Online Damage Recovery for Physical Robots with Hierarchical Quality-Diversity（Allard 等） | 期刊信息未核（片段：ACM TELO 2023）；会议版 GECCO 2022（arXiv 2204.05726） | https://arxiv.org/abs/2210.09918 | 全文检索摘读 |
| — | Dynamics-Aware Quality-Diversity for Efficient Learning of Skill Repertoires（Lim 等） | 预印本（状态未核） | https://arxiv.org/abs/2109.08522 | 片段 |
| — | Scaling MAP-Elites to Deep Neuroevolution（Colas 等，ME-ES） | GECCO 2020（片段） | https://arxiv.org/abs/2003.01825 | 全文检索摘读 |
| ⑪ | Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning（Nagabandi 等） | ICLR 2019（12-09 核实） | https://arxiv.org/abs/1803.11347 | 全文检索摘读 |
| ⑫ | Fast Online Adaptation in Robotics through Meta-Learning Embeddings of Simulated Priors（Kaushik, Anne, Mouret，FAMLE） | IROS 2020（片段） | https://arxiv.org/abs/2003.04663 | 全文检索摘读 |
| ⑬ | Rapidly Adaptable Legged Robots via Evolutionary Meta-Learning（Song 等） | IROS 2020（片段） | https://arxiv.org/abs/2003.01239 | 片段 |
| ⑭ | Learning Fast Adaptation with Meta Strategy Optimization（Yu, Tan, Bai, Coumans, Ha） | RA-L 2020（PDF 页眉：accepted January 2020） | https://arxiv.org/abs/1909.12995 | 全文检索摘读 |
| ⑮ | Meta-Reinforcement Learning for Adaptive Motor Control in Changing Robot Dynamics and Environments（Anne, Wilkinson, Li） | 预印本 | https://arxiv.org/abs/2101.07599 | 全文检索摘读 |
| — | One Policy to Control Them All（SMP）；AnyMorph（arXiv 2206.12279）；GCNT（arXiv 2505.15211）；URMA | 见 12-09 / 未核 | 见链接 | 片段 |
| — | Technical Report on: Tripedal Dynamic Gaits for a Quadruped Robot | 预印本（技术报告） | https://arxiv.org/abs/2303.02280 | 全文检索摘读 |
| — | Evolutionary Gait Reconfiguration in Damaged Legged Robots | 预印本（作者称投 RA-L） | https://arxiv.org/abs/2506.19968 | 全文检索摘读 |
| — | Fault-tolerant motion planning and generation of quadruped robots synthesised by posture optimization and whole body control（Cui 等） | Complex & Intelligent Systems 2022（片段） | https://link.springer.com/article/10.1007/s40747-022-00652-6 | 片段 |
| — | Fault-tolerant locomotion of the hexapod robot（Yang, Kim） | IEEE T-SMC-B 1998（经 Hou 2024 参考文献） | — | 只见引用 |
| — | Resilient machines through continuous self-modeling（Bongard 等） | Science 2006（片段） | — | 片段 |
| — | Fast Damage Recovery in Robotics with the T-Resilience Algorithm（Koos, Cully, Mouret） | 片段称 2013 | https://arxiv.org/abs/1302.0386 | 片段 |
| ⑯ | First do not fall: learning to exploit a wall with a damaged humanoid robot（Anne 等，D-Reflex） | RA-L 2022（PDF 页眉） | https://arxiv.org/abs/2203.00316 | 关键段落已读 |
| — | Learning-Based Fault Detection for Legged Robots in Remote Dynamic Environments | 预印本 | https://arxiv.org/abs/2604.03397 | 全文检索摘读 |
| — | Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures（Liu 等） | RA-L 2025（12-09 核实） | https://doi.org/10.1109/LRA.2025.3598620 | 只有题录 |
| — | RMA: Rapid Motor Adaptation for Legged Robots | RSS 2021（经 ReLimb 参考文献） | https://arxiv.org/abs/2107.04034 | 片段 |
| — | Moving Horizon Estimation and Constrained MPC for Balancing a Wheel-Legged Robot Under Unknown Disturbances | 预印本（不涉及失效，只作"轮足基于模型容错没查到"的旁证） | https://arxiv.org/abs/2611.04357 | 片段 |

本次新增并实际用到的论文约 22 篇，连同按路线重新整理的 12-09 已有论文共约 35 篇。

## 7. 检索词（全部为通用学术词）

1. quality-diversity damage recovery legged robot online adaptation repertoire hierarchical
2. reset-free trial-and-error learning robot damage recovery hexapod
3. FAMLE fast online adaptation meta-learning embeddings simulated priors robot damage
4. quadruped motor failure during locomotion sudden onset fall prevention reinforcement learning recovery
5. quadruped robot model predictive control actuator failure three-legged gait fault-tolerant
6. wheel-legged robot actuator fault-tolerant control joint failure
7. meta-learning dynamics model online adaptation crippled leg real robot Nagabandi learning to adapt
8. FT-Net learning failure recovery fault-tolerant locomotion quadruped Luo RA-L 2023 joint failure detection
9. legged robot joint fault detection latency torque residual learned estimator milliseconds
10. mixture of experts policy switching fault detection quadruped leg failure reinforcement learning
11. Rapidly adaptable legged robots via evolutionary meta-learning motor failure Minitaur
12. self-modeling robot damage recovery legged "self-model" continuous self-modeling resilient machines
13. Scaling MAP-Elites to deep neuroevolution damage adaptation ant broken legs ME-ES
14. adaptive prior selection repertoire-based online adaptation robotics APROL damaged hexapod
15. dynamics-aware quality-diversity damage recovery hexapod real robot skill repertoire 2022 2023 2024
16. shared modular policy morphology agnostic locomotion robustness to limb removal damaged agent generalization transformer
17. hexapod multiple leg failures fault-tolerant gait reinforcement learning 2025 2026 arXiv
18. humanoid locomotion joint failure reinforcement learning actuator fault mid-motion 2025 2026
19. Fault joint detection and adaptive fault-tolerant control of legged robots under joint partial failures Liu Ding RA-L 2025
20. quadruped locked joint fault-tolerant whole-body control posture optimization model-based gait leg failure MPC 2023 2024 2025
21. wheel-legged robot leg motor failure balance continue locomotion wheel failure model predictive control
22. FT-CPG central pattern generators fault-tolerant quadruped multi-joint failures RA-L 2025 abstract
23. "Meta-Reinforcement Learning for Adaptive Motor Control in Changing Robot Dynamics and Environments" motor failure quadruped
24. legged robot abrupt actuator failure transient first second recovery reflex policy switching fall avoidance hexapod quadruped
25. rapid motor adaptation adaptation module motor failure dead motor legged robot history encoder zero torque real robot
26. quadruped "three legs" OR "tripedal" locomotion leg failure model predictive control hardware 2024 2025 arXiv convex MPC damaged leg
27. ADAPT actuator degradation transformer quadruped sudden degradation onset real robot A1 results joint torque decay
28. QD-RL MAP-Elites deep reinforcement learning damage adaptation broken leg ant few-shot adaptation repertoire 2023 2024 2025

另外直接下载了 24 篇 arXiv PDF（编号见第 6 节链接）做全文关键词检索。
