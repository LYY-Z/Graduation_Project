# 查新：故障前姿态是否已被做成"防备式"的健康步态（2026-12-10）

这次查新要回答一个问题：在开工之前，下面这个想法有多少已经被别人发表过。

**被查的想法**（只写通用描述）：足式或轮足机器人在运动中，某个电机可能突然失去力矩。故障发生后头 0.1–0.5 s 能不能挺住，主要取决于故障前（还健康时）的姿态和载荷分配，而不是故障后策略反应得有多快。所以要训练策略，让它健康时的姿态本身就带有"防备"。具体做法是：从所有可能的突发故障来看，选一个让故障后瞬态（机身横滚/俯仰角速度、机身触地）最小的姿态，代价是正常效率可以略微下降。

名词说明：
- **瞬态**：故障刚发生那一小段时间里机身的剧烈晃动，比如横滚、俯仰角速度出现尖峰，或者机身撞地。
- **故障发生时刻（onset）**：回合中故障被注入的那一刻。可以在回合一开始就有，也可以在机器人走动中途的随机时刻注入。
- **防备式姿态**：健康时就预先采用的一种姿态，目的是让"万一出故障"时的后果更轻。
- **同行评审 / 预印本**：同行评审指正式期刊或会议论文；预印本指只在 arXiv 等平台公开、还没有正式发表的论文。

---

## 0. 结论速览

| 问题 | 结论 | 依据 |
|---|---|---|
| "先把故障前的构型选好，使故障后的后果最小"这个思想有没有人发表过？ | **有，而且很早，但不在学习型足式运动里** | English & Maciejewski 1998（机械臂，针对**自由摆动 = 失去力矩**的关节故障，在故障前优化构型，最小化力矩、加速度、摆角三种"故障敏感度"指标）；Yang & Kim 1998/2000（六足，静态"故障稳定裕度"：步态预先设计成任何时刻任一腿失效都仍然静稳）；Jamisola 等 2006（机械臂，任意时刻锁死都能完成任务的路径）；Contingency MPC 2019（汽车，为可能的打滑预先把轨迹做保守） |
| 学习型足式/轮足/人形运动中，有没有人训练"健康时就防备"的步态？ | **没找到** | 查了 18 篇容错强化学习论文和 14 篇鲁棒/风险敏感强化学习论文，见第 2–3 节 |
| 有没有人测过"故障发生时的步态相位或姿态 → 存活率"的关系？ | **没找到系统的测量**。只有 UMC 的一句定性说明，以及 D-Reflex 在人形**站立**时的初始状态分析 | UMC 附录 C；D-Reflex 第 V 节 |
| 训练时在走动中途随机注入故障的论文多吗？ | 有：Gravina 2026（均匀随机时刻）、ReLimb 2026（复位时或走动中）、Saving the Limping 2022（随机时刻）、AcL 2025（每 300 步切换一次）。其他大多是回合开始时就有故障 | 第 2 节表 |
| 这些论文有没有报告"带故障训练后，健康时的姿态或步态变了"？ | **没有一篇用姿态指标报告过**。只有零星提到"正常步态性能下降"（Kim 2024、MT-FTC 2024 的 Mix 基线）或"正常性能相当"（UMC、MoE） | 第 2 节表 |
| 反证或风险 | ① D-Reflex：反应延迟越大，可挽救的摔倒越少，说明反应速度**确实重要**，和"主要取决于故障前姿态"这个前提相冲突，需要我们自己用实验证明。② 一般鲁棒强化学习已经观察到"随机化或扰动训练会让正常行为变保守、机身变低"，所以普通的中途故障训练可能已经**隐含**产生了防备姿态，我们的方法必须和它比 | 第 2、3 节 |

**一句话判断**："故障前构型决定故障后果、应预先优化"这个思想本身**不新**（机械臂 1998、静态步态 1998；**机械臂动态版 2022**：Lee 等 RA-L，在力矩控制机械臂上实时最小化动态"故障敏感度"，见第 8 节）。把它做成**动态的、学习得到的足式/轮足健康步态**，并且**定量测量"故障时刻状态 → 短时存活"的关系**，在本次能查到的范围内**没有找到**已发表的工作。

---

## 1. 怎么查的

- **分工**：派了 4 个 Sonnet 子代理分方向检索和读全文：(a) 故障前状态；(b1) 容错强化学习的故障时刻与健康姿态；(b2) 鲁棒/风险敏感强化学习；(c,d) 经典容错步态和其他领域的类比。检索词全部是通用技术词。
- **读全文的方法**：arXiv 论文下载 PDF，用 `pdftotext` 转成文本，按关键词检索（onset、sudden、random time、healthy、nominal、posture、stance、height、conservative、transient、proactive、anticipat 等），再读命中处的上下文。"全文"指这种"检索 + 读命中段落"的读法，不是逐页通读。
- **我亲自核对过的内容**（用规范化空白后的全文文本检索，或 OpenAlex 摘要）：
  - UMC 附录 C 关于姿态的原话；Gravina 的 t* ~ U(0,T)；ReLimb 的"reset or while moving"和"0.2 s"原话；MT-FTC 关于"random time in the latter half"的原话和"proactive actions"原话；Saving the Limping 的"at the failure moment"原话；AcL 的"every 300 simulation steps"。
  - Walk These Ways 的宽站姿原话；Xiao 2025 的"lower base height"；PA-LOCO 的"0.22 m"；Xie 2021 的"overly-conservative"。
  - D-Reflex 的"31.5%"和"only a few milliseconds"。
  - Yang & Kim 1998、2000，Jamisola 2006，Alsterda 2019，English & Maciejewski 1998，Shih 2012 的摘要（OpenAlex）。
  - Schneider 2024、Shi 2024、Zeng 2026、Xie 2021、D-Reflex、Cui 2022 的出处（Crossref）。
- 其余条目由子代理读取，表中标"子代理读"。

---

## 2. 方向 (a)+(b1)：足式容错强化学习——故障在何时注入？健康姿态有没有变？

| # | 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 / 状态 |
|---|---|---|---|---|---|
| 1 | **UMC**: Unified Resilient Controller for Legged Robots with Joint Malfunctions（Qiu 等） | 一个控制器覆盖多类关节损伤（四足 A1、人形 G1） | **唯一明确说过"难度取决于故障时姿态"**。附录 C 原话："the difficulty of overcoming obstacles and completing tasks significantly depends on the robot's posture. For example, a malfunction occurring when a limb is fully extended to support the robot's weight presents a greater challenge compared to when the limb is retracted during a recovery phase."（我核对过） | 这句话只用来说明"为什么测试时要在不同时刻注入故障"。训练表里 Malfunction Timing 为 N/A，没有中途注入。没有按相位统计存活率。正常条件下只说"does not compromise the robot's mobility"，没有分析姿态 | arXiv:2502.03035，**预印本** |
| 2 | **Gravina 等**, Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | 68 kg 四足，失电故障；步频可学习 | **训练设置和我们最一致**："uniformly sample a time instant t* ~ U(0, T) and a joint j … representing the fault onset time"（我核对过），即走动中途随机时刻、失去力矩 | 健康期的姿态项被刻意关掉："standing posture term is activated only when zero velocity is commanded and only in fully healthy conditions"（子代理读）。没有报告健康姿态的变化，也没有分析故障时的相位 | IROS 2026，DOI 10.1109/IROS61738.2026.11777386，**同行评审**；arXiv:2608.07328 |
| 3 | **ReLimb**（轮足） | 轮足机器人断肢/失电后用一个策略恢复 | 训练时混合两种故障时刻："damage at reset or while moving"（我核对过）。**唯一报告了故障后短时窗口的论文**："keeps moving through the 0.2 s before the lost motors' flags go offline … speed stays above 0.73 of the command and the stump never touches the ground"（我核对过） | 讲的是故障标志延迟期间的应对，不是健康期姿态。没有横滚/俯仰尖峰统计，也没有健康姿态分析 | arXiv:2612.08960，**预印本**（自称初步版本） |
| 4 | **Saving the Limping**（Liu 等） | A1，关节锁死，师生框架 | 承认故障时刻的状态很重要："the robot status and surroundings at the failure moment can greatly alter the result"（我核对过）。故障时刻随机 | 处理办法只是"在线随机化"，没有分析状态与结果的关系，也没有改健康步态 | arXiv:2210.00474，**预印本**（自称投 RA-L，未找到录用记录） |
| 5 | **MT-FTC**（Hou 等），Multi-Task Learning of Active Fault-Tolerant Controller | Solo8，健康/失电/锁死三套策略加切换 | 原话："controllers lack the capability to actively sense the condition of their own joints and take proactive actions"（我核对过） | "proactive"指的是故障后主动感知和切换，不是故障前防备。他们**刻意不用**中途随机时刻注入，理由是"[that] can lead to a more cautious progression of training, even lead to odd action policy"（我核对过）。这一点对我们有提示：中途注入可能让策略变谨慎。Mix 基线在健康状态下出现"minor scraping gait"，即健康步态变差（子代理读） | ICRA 2024，DOI 10.1109/ICRA57147.2024.10610151，**同行评审** |
| 6 | **Kim, Shin, Kim**, Random Joint Masking | Go1，随机关节屏蔽 + 关节状态估计 | 报告加入故障训练后"the normal gait performance was decreased"，用渐进课程解决（子代理读） | 是不想要的副作用，而不是有意的防备；没有姿态指标。故障按环境设定，没有写中途注入 | ICRA 2024，DOI 10.1109/ICRA57147.2024.10610088，**同行评审** |
| 7 | **ADAPT**（Wu 等） | 12 个单故障教师蒸馏成一个 transformer | 评测时故障在随机时刻注入（第 200–500 步之间）；报告故障后重心偏离故障腿（子代理读） | 训练时退化量在回合开始时采样；没有分析健康期姿态 | DAI '23，DOI 10.1145/3627676.3627686，**同行评审**；arXiv:2312.17606 |
| 8 | **AcL**（Xu 等） | Go2，多个故障教师 → 一个学生 | 训练中故障关节"randomly changed every 300 simulation steps"（我核对过），目的是学会应对突发故障 | 切换周期固定。健康步态由正常教师规定，没有为防备做调整 | arXiv:2503.21401，**预印本** |
| 9 | **DreamFLEX**（Lee 等） | Go1，故障估计与调制 | 有"正常→故障"的转换演示（Gazebo，小腿锁死） | 训练时每个智能体固定为正常或故障；健康期"walks normally with a trotting gait"，没有防备 | ICRA 2025，DOI 10.1109/ICRA55743.2025.11127805，**同行评审** |
| 10 | **LocoFormer**（Liu 等） | 跨本体长上下文适应 | 评测时在行走中锁死膝关节 | 训练里没有电机故障；只有定性描述"initially tips forwards"（子代理读） | CoRL 2025，PMLR 305，**同行评审** |
| 11 | **Argus**（Liu, Xia, Chen） | 对称机器人，随机禁用腿 | — | 腿在开跑前就被禁用；只报告成功率 | Science Robotics 2026，DOI 10.1126/scirobotics.aec1725，**同行评审** |
| 12 | **Turrisi 等**, Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | Go2，按故障诊断选专家 | 正常条件下"comparable locomotion performance"（子代理读） | 故障情形是静态的，没有中途注入，没有姿态分析 | arXiv:2606.25965，**预印本** |
| 13 | **TOLEBI**（Lee 等） | 人形，锁死/失电，"易摔"奖励 | 课程训练，先健康后故障 | 用参考轨迹奖励**保持**健康步态不变，与防备思路相反（子代理读） | ICRA 2026，DOI 10.1109/ICRA57385.2026.11696600，**同行评审** |
| 14 | **FT-WBC**（Zhong 等） | 带臂四足，姿态自适应模块 | 有一个"为了存活而调整姿态"的模块 | 只在**检测到故障之后**才调整姿态，是被动反应，不是预先防备 | arXiv:2606.24466，**预印本** |
| 15 | **D-Reflex**: First Do Not Fall（Anne 等） | 人形 TALOS 腿部损伤（含失去力矩），学习用手扶墙 | **故障前状态决定结局**：初始姿态随机（站立），"for about 31.5% of the situations … there are no position of the hand on the wall that prevents the fall"（我核对过） | 机器人是站着，不是在走。而且它**反证**了"反应速度不重要"：可避免的摔倒随反应延迟增大而减少，"the robot has only a few milliseconds to react"（我核对过） | IEEE RA-L 2022，DOI 10.1109/LRA.2022.3188884，**同行评审**；arXiv:2203.00316 |
| 16 | Matsuura & Sato 2026（自由摆动单关节突发故障，统一策略） | — | 题目说的是"突发自由摆动故障"，可能和我们最接近 | **全文没拿到**（Springer 需要登录，没有预印本），故障时刻和姿态都未核实 | Artificial Life and Robotics 31(2), 2026，DOI 10.1007/s10015-025-01110-5，同行评审 |
| 17 | FT-CPG（RA-L 2025）、FT-Net（RA-L 2023）、Liu 等（RA-L 2025） | — | — | **全文都没拿到**，没有 arXiv 版本，故障时刻未核实 | DOI 分别为 10.1109/LRA.2025.3572772、10.1109/LRA.2023.3329766、10.1109/LRA.2025.3598620 |

---

## 3. 方向 (b2)：鲁棒/风险敏感强化学习——扰动训练会不会改变正常步态？

| # | 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 / 状态 |
|---|---|---|---|---|---|
| 1 | **Walk These Ways**（Margolis & Agrawal） | 一个策略覆盖一族步态参数，由人在部署时调节 | **最接近的一句话**："Widening the stance can make a quadruped more robust to hard shoves, but absent a perception module to anticipate a human kick, the robot would always need to walk in a widened stance to be prepared for a shove. This interferes with performance in other tasks like running efficiently"（我核对过）。图 1 也写宽站姿、低抬脚能抗踢 | 是设计层面的论述，不是训练出来的结果。扰动是外力踢，不是电机故障。防备姿态由人来选，不是学出来的 | CoRL 2022，PMLR 205，**同行评审**（子代理给出的出处）；arXiv:2212.03238 |
| 2 | **Xie 等**, Dynamics Randomization Revisited | Laikago 动力学随机化消融 | "dynamics randomization can sometimes lead to policies that are overly-conservative"（我核对过） | 没有具体的姿态数字；扰动是动力学参数，不是故障 | ICRA 2021，DOI 10.1109/ICRA48506.2021.9560837，**同行评审** |
| 3 | **Xiao 等**, Learning Robotic Policy with Imagined Transition | 缓解鲁棒性和最优性之间的权衡 | 引用别人的结论："when trained with large payload variations, the learned policy tends to maintain a lower base height"（我核对过） | 这是转引的说法，原始证据（文中的 [8][9]）没有读。扰动是负载 | arXiv:2503.10484，**预印本** |
| 4 | **PA-LOCO**（Xiao 等） | 自适应外力扰动 | 被踢时"trunk height decreases to around 0.22 m to enhance its own robustness"（我核对过） | 是被踢之后的反应，不是正常状态下的防备 | arXiv:2407.04224，**预印本** |
| 5 | **Schneider 等**, Risk-Aware Quadrupedal Locomotion using Distributional RL | 分布式 PPO，风险参数可调 | 风险规避的策略"slow but safe walking gate"（我核对过），会拒绝上高台阶 | 风险来自地形；变化只体现在速度和拒绝行为上，没有姿态 | ICRA 2024，DOI 10.1109/ICRA57147.2024.10610137，**同行评审** |
| 6 | **Shi 等**, Robust Quadrupedal Locomotion via Risk-Averse Policy Learning | CVaR 式优化值分布的下尾 | 一般性地说风险规避会降低速度和回报 | 没有姿态分析，没有电机故障 | ICRA 2024，DOI 10.1109/ICRA57147.2024.10610086，**同行评审** |
| 7 | **Zeng & Dixit**, Risk-Aware RL with Bandit-Based Adaptation | PPO 加 CVaR 约束，在线选风险等级 | 风险规避"too slow or conservative on flat ground" | 同上 | ICRA 2026，DOI 10.1109/ICRA57385.2026.11695854，**同行评审**；arXiv:2510.14338 |
| 8 | **Long 等**, Learning H-Infinity Locomotion Control | 可学习的对抗外力 | — | 没有报告正常步态的变化（子代理读） | CoRL 2024，PMLR 270（子代理给出）；arXiv:2404.14405 |
| 9 | **RARL**（Pinto 等） | 对抗式鲁棒强化学习 | 没有对手时表现也更好 | 没有讨论姿态或步态 | ICML 2017，PMLR 70；arXiv:1703.02702 |
| 10 | 人形恢复类：Poddar 等 2026（捕获点等平衡奖励）、UniReLo 2026（支撑可行性奖励） | 给"离不可恢复状态有多近"加奖励 | 思路上接近"给状态打可恢复性分" | 只用在摔倒或扰动之后的恢复阶段，不作用于健康步态 | arXiv:2603.08619、2606.08922，**预印本** |
| 11 | 安全摔倒类：SafeFall、Kumar 等 2017 等 | 预测摔倒或保护性摔倒 | — | 预测到摔倒之后才动作 | 只读了摘要 |

---

## 4. 方向 (c)：经典容错步态与姿态

| # | 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 / 状态 |
|---|---|---|---|---|---|
| 1 | **Yang & Kim**, Fault-tolerant locomotion of the hexapod robot | 定义"故障稳定裕度"，推导在该裕度非负条件下最优的周期步态 | **思想完全一致，静态版本**："The fault stability margin is defined to represent potential stability which a gait can have in case a sudden fault event occurs to one leg"；"the derived quadruped gait is the optimal one the hexapod can have maintaining fault stability margin nonnegative"（摘要，我核对过） | 只考虑静态稳定，腿"不能再支撑"，是几何/运动学裕度，靠解析设计。不涉及力矩丢失的动态瞬态，也没有学习 | IEEE T-SMC B 28(1), 1998，DOI 10.1109/3477.658585，同行评审（早于 2010） |
| 2 | **Yang & Kim**, A fault tolerant gait for a hexapod robot over uneven terrain | 不平地形上的容错四足式步态 | 定义原话："The fault tolerant gait of legged robots in static walking is a gait which maintains its stability against a fault event preventing a leg from having the support state"（摘要，我核对过） | 同上；代价是步幅和地面上腿数受到约束 | IEEE T-SMC B 30(1), 2000，DOI 10.1109/3477.826957，同行评审 |
| 3 | Yang & Kim 1999（重叠可达区域、蟹行） | 放宽约束以恢复步幅 | 说明防备式步态有步幅代价 | 静态 | IEEE T-SMC A 29(1)，DOI 10.1109/3468.747858（子代理读摘要） |
| 4 | Yang 2002/2003（四足锁死关节）、Yang 2005（Robotica、RAS）、2006/2008（JIRS） | 锁死故障**之后**继续行走的步态 | — | 都是故障后的步态设计，不是故障前防备 | DOI 10.1109/TSMCC.2002.807274、10.1017/S0263574705001578、10.1016/j.robot.2005.04.002、10.1007/s10846-006-9054-4、10.1007/s10846-008-9282-x（只核对了元数据） |
| 5 | **Shih 等**, Comparison of Alternative Gaits for Multiped Robots with Severed Legs | 为断腿情况预先列出备用步态表 | "The tables of recommended gaits in this paper are useful for robots when a leg failure is foreseen"（摘要，我核对过） | 预先准备的是**故障后**用的步态，健康步态不变 | Int. J. Adv. Robot. Syst. 2012，DOI 10.5772/52083，同行评审 |
| 6 | **Cui 等**, Fault-tolerant motion planning … posture optimization and whole body control | 优化机身姿态和站高 | 是"姿态优化"这条线在 2010 年后最接近的工作 | 在关节**锁死之后**才优化，准静态 | Complex & Intelligent Systems 2022，DOI 10.1007/s40747-022-00652-6，同行评审（只读了摘要） |
| 7 | Du 2014、Liu 2020、Xi 2025、《机械工程学报》2021 六足容错步态 | 六足锁死/断腿步态 | — | 没有读，无法判断是否属于故障前防备 | DOI 10.1115/detc2014-34212、10.3390/app10082959、10.1016/j.mechmachtheory.2024.105895、10.3901/jme.2021.01.100（只有元数据） |

---

## 5. 方向 (d)：其他领域的"故障前构型为故障后可恢复性而优化"

| # | 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 / 状态 |
|---|---|---|---|---|---|
| 1 | **English & Maciejewski**, Fault tolerance for kinematically redundant manipulators: anticipating free-swinging joint failures | 在故障**之前**选择机械臂构型，最小化三种"故障敏感度"（关节力矩/力、加速度、摆角），并给出梯度 | **与"给健康期状态加'预测瞬态严重度'奖励"在形式上最像**。故障类型是自由摆动，也就是失去力矩，和我们相同。摘要原话："focusing on how to best configure a slow-moving manipulator before a failure"（我核对过） | 对象是慢速机械臂，没有接触、摔倒或步态；用解析梯度优化，没有学习 | IEEE Trans. Robot. Autom. 14(4), 1998，DOI 10.1109/70.704223（Crossref 核对），同行评审 |
| 2 | **Jamisola, Maciejewski, Roberts**, Failure-tolerant path planning … anticipating locked-joint failures | 规划路径，使"任意时刻任一关节锁死"后仍能到达目标 | "despite any single locked-joint failure at any time"（摘要，我核对过） | 锁死故障，纯运动学，静态环境 | IEEE T-RO 22(4), 2006，DOI 10.1109/TRO.2006.878959，同行评审 |
| 3 | **Alsterda, Brown, Gerdes**, Contingency Model Predictive Control for Automated Vehicles | 在主预测时域之外并行一条"应急时域"，让应急方案始终可行 | "CMPC anticipates events that might take place, instead of reacting when emergencies occur"（摘要，我核对过）。正常轨迹会为可能的路面打滑主动变保守，代价是偏离期望路径 | 事件是一个已识别的具体风险；在线 MPC，不是学习得到的策略 | ACC 2019，DOI 10.23919/ACC.2019.8815260，同行评审 |
| 4 | **Magdici & Althoff**, Fail-safe motion planning of autonomous vehicles | 始终保留一条可以安全停车的应急轨迹 | 正常规划受"应急可行"这一约束 | 事件是其他交通参与者的意外行为，不是执行器故障 | IEEE ITSC 2016，DOI 10.1109/ITSC.2016.7795594（子代理读摘要） |

---

## 6. 判断

### 6.1 已经发表的（必须引用、不能声称首创）

1. **"在故障前优化构型，使故障后后果最小"这个思想**：
   - English & Maciejewski 1998：机械臂，自由摆动故障，最小化故障敏感度。
   - Yang & Kim 1998/2000：六足，故障稳定裕度，步态预先设计成任何时刻失效都仍然静稳。
   - Jamisola 等 2006：机械臂路径规划。
   - Alsterda 等 2019：汽车 Contingency MPC。
2. **"防备姿态有效率代价"**：Walk These Ways 2022（宽站姿抗踢，但影响高效奔跑）；Yang & Kim 1999/2000（步幅受限）。
3. **"故障时姿态影响难度"的定性说法**：UMC（预印本，附录 C）。
4. **"故障前状态决定能否避免摔倒"**：D-Reflex 2022（人形站立，31.5% 不可避免）。
5. **训练时在走动中途随机注入失去力矩故障**：Gravina 2026（IROS）、ReLimb 2026（预印本）、Saving the Limping（预印本）。
6. **"随机化或扰动训练会让正常行为变保守"**：Xie 2021、Schneider 2024，以及 Xiao 2025 转引的"机身降低"。

### 6.2 没有找到的

1. 学习型足式、轮足或人形运动中，**有意**把健康期步态或姿态塑造成对突发电机故障有防备的工作。查到的奖励、蒸馏目标、CVaR 目标都没有作用于健康期、并以故障瞬态为对象。
2. **系统测量"故障发生时的步态相位、姿态、载荷 → 故障后 0.1–0.5 s 内的瞬态和存活"**的工作。
3. 对比"带故障训练"和"不带故障训练"的策略在**健康期**的姿态差别（机身高度、站宽、足端力分配）的工作。
4. 动态版本（考虑力矩丢失后的动力学瞬态）的"故障稳定裕度"或"故障敏感度"在足式运动中的定义。

### 6.3 前提本身的风险（必须先用实验回答）

- **D-Reflex 的证据是反应延迟越大越糟。** 所以"主要取决于故障前姿态，而不是反应速度"不能当作已知事实，要用"交换实验"来证明（见 6.5 第 5、6 条）。
- **MT-FTC 提到中途随机注入"can lead to a more cautious progression of training"。** 这说明普通的中途注入训练**可能已经隐含**产生了防备姿态。如果真是这样，我们的贡献就变成"测量并显式控制这个隐含效应"，而不是"提出防备"。

### 6.4 安全的贡献写法（建议）

- 可以写："我们把 English & Maciejewski（1998）、Yang & Kim（1998）、Lee 等（2022）提出的故障前构型优化思想，从机械臂和静态步态推广到**学习型动态足式/轮足运动**中突发失去力矩的情形。"（已按第 8.4 节更新）
- 可以写："据我们检索，首次**定量**刻画学习型策略在故障发生时的健康期状态与故障后短时存活之间的关系，并显式地以故障敏感度塑造健康期步态。"
- 必须带上"据我们检索"，并引用 6.1 中的工作。
- **不要写**："首次提出预见性/防备式容错"、"首次在运动中注入故障"、"首次发现故障时姿态影响结果"。

### 6.5 审稿人会要求的基线和消融

| # | 基线/消融 | 目的 |
|---|---|---|
| 1 | 不带故障训练的普通策略 | 提供正常效率的参照，并测它的故障瞬态 |
| 2 | **中途随机时刻注入故障训练的标准容错策略**（Gravina 式，t* ~ U(0,T)） | **最关键的基线**：先测它的健康期姿态是否已经自发变保守。如果已经变了，就必须证明我们的显式方法优于这种隐含效果 |
| 3 | 回合开始就带故障训练的容错策略（UMC/DreamFLEX 式） | 区分"中途注入"本身的作用 |
| 4 | 人工的简单防备：固定降低机身或加宽站姿（Walk These Ways 式命令） | 如果简单启发式就能达到同样效果，方法本身的贡献就很弱 |
| 5 | 反应速度对照：故障信息即时给出 vs 延迟给出，以及只换故障后策略 | 检验"主要靠故障前姿态"这个前提（回应 D-Reflex） |
| 6 | **交换实验**：健康期用策略 A，故障瞬间切换成策略 B，交叉组合 | 把瞬态的差别按因果归到"故障前状态"或"故障后反应" |
| 7 | 按故障时相位/腿/关节扫描（支撑相 vs 摆动相） | 给出"状态 → 存活"的地图，也是本工作的主要证据 |
| 8 | 效率代价曲线：正常速度跟踪误差、能耗 vs 瞬态，在不同权重下画出取舍曲线 | 量化"防备"的代价 |
| 9 | 风险敏感替代方案：对故障分布取 CVaR 或最坏情况目标（Schneider/Shi 式） | 说明为什么不直接用通用风险敏感强化学习 |
| 10 | 泛化：没见过的故障类型或注入时刻；sim2sim 或实机 | 防止防备只对训练分布里的故障有效 |

注：多种子重复留到创新点定型以后，按记忆中的约定先问用户。

---

## 7. 检索记录与未能访问的部分

**数据库和工具**：arXiv API；arXiv PDF 全文（pdftotext）；OpenAlex（摘要）；Crossref（出处和 DOI）；通用网页搜索。Semantic Scholar 多次返回 429（被限流），没有用上。

**主要查询词（均为通用词）**：
- joint failure during stance phase quadruped survival；gait phase at failure onset legged robot；actuator failure timing quadruped fall
- failure-aware locomotion posture；anticipatory / proactive fault tolerance legged；precautionary gait；fault-ready gait；risk-aware gait motor failure
- pre-failure configuration recoverability；wheel-legged actuator failure；humanoid joint torque loss fall
- random push training changes gait posture；risk-sensitive locomotion CVaR；conservative gait robust RL；training with perturbations lowers base height；recoverability / viability reward；H-infinity locomotion
- fault stability margin hexapod；fault tolerant gait locked joint；fail-safe motion planning；contingency MPC；manipulator anticipating joint failure；free-swinging legged
- arXiv API 组合：abs:proactive AND fault AND quadruped；abs:failure-aware AND locomotion；abs:fault AND susceptibility AND robot；abs:anticipatory AND failure AND legged（最后这条没有结果）

**没能访问或核实的**：
- Matsuura & Sato 2026、FT-CPG、FT-Net、Liu 等 RA-L 2025：没有全文，故障注入时刻未知。Matsuura 题目写的是"突发自由摆动故障"，**需要用学校账号补读**。
- Yang & Kim 系列、Cui 2022、Magdici 2016：只读了摘要。
- IEEE Xplore、ScienceDirect、Springer 全文；Google Scholar；知网/万方中文文献：都没有查。
- 没有沿引用链系统追查（English & Maciejewski 1998、Yang & Kim 1998 的被引列表），**这是最值得补的一步**：被引文献里可能有 2010 年后把"故障敏感度"用到足式机器人上的工作。
- 附带看到但没有读的：RENet（RA-L 2025，"Fault-Tolerant Motion Control … Redundant Estimator Networks"）、Joint-Health-Aware RL（arXiv:2610.41348）、轮式四足 arXiv:2510.23902。
- Walk These Ways 和 H-infinity 的会议出处由子代理给出，我没有用 Crossref 再核。
- 子代理下载的 PDF 和文本在本次会话的临时目录里，会话结束后可能被清理。
- 引用链追查和 Matsuura & Sato 的情况见第 8 节（补充）。

---

## 8. 补充（同日）：引用链追查 + Matsuura & Sato 2026

### 8.1 怎么查的

这一节由我亲自完成，没有用子代理。

- **数据来源**：用 OpenAlex 的 `filter=cites:<作品ID>` 拉取每篇的被引列表，每篇最多取 200 条，实际都没有超过 200 条，所以是全量。

| 种子论文 | OpenAlex 被引数 | 拉到的条数 |
|---|---|---|
| English & Maciejewski 1998（10.1109/70.704223） | 125 | 119 |
| Yang & Kim 1998（10.1109/3477.658585） | 83 | 83 |
| Yang & Kim 2000（10.1109/3477.826957） | 45 | 45 |
| Yang & Kim 1999（10.1109/3468.747858） | 34 | 34（顺带查了） |

- **规模**：去重后共 221 篇。按题目或摘要里出现 legged、quadruped、hexapod、biped、humanoid、walking、gait、wheel、locomotion 等词，并且年份 ≥ 2005，筛出 90 篇。
- **筛选方法**：对这 90 篇的摘要检索 fault stability margin、before the failure、prior to、any time、anticipat、precaution、susceptib、in advance、foreseen、proactive、reinforcement/learning 等词，再逐篇看与故障相关的题目和摘要。English 1998 的被引列表（主要是机械臂）也按 free-swinging、pre-failure、anticipat、dynamic 等词筛了一遍。
- **补查一层**：发现了 Lee 等 2022（见 8.2 第 1 行），又追查了它的被引列表（10 篇）。
- **局限**：
  - 90 篇里有 24 篇在 OpenAlex 没有摘要（多为 Elsevier、Springer 的老文章），只能看题目判断。这 24 篇的题目都是"锁死/断腿后的步态"一类。
  - Crossref 的被引接口需要会员权限，没有用；Google Scholar 没有查。OpenAlex 的覆盖率低于 Google Scholar，可能有漏掉的。

### 8.2 命中的论文

| # | 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 / 状态 |
|---|---|---|---|---|---|
| 1 | **Lee, Tsagarakis, Ott, Lee**, A Generalized Index for Fault-Tolerant Control in Operational Space Under Free-Swinging Actuation Failure（引用 English 1998） | 提出动态的"广义故障敏感度（GFS）"，同时包含运动学和动力学效应。在力矩控制的 7 自由度机械臂上，用冗余自运动**实时**最小化 GFS | **到目前为止形式上最接近的工作**：同样是失去力矩，考虑动力学，在故障**之前**实时调整姿态。原文："the robot optimally reconfigures the arm posture by self-motion minimizing the GFS measure"；"protect vulnerable joints even prior to the failure"。故障关节由设计者指定（selection matrix of fault anticipation）（我读了 DLR 开放全文） | 对象是固定基座的机械臂，没有接触切换、摔倒或步态。只针对设计者**指定的**单个关节，不是"任意关节"。用解析指标加梯度投影，不是学习。没有讨论效率代价曲线 | IEEE RA-L 7(2), 2022，DOI 10.1109/LRA.2022.3140425，**同行评审**；开放版 https://elib.dlr.de/148173/1/elib_RAL_2022_JLEE.pdf |
| 2 | Gravina 等 2026（引用 English 1998） | 见第 2 节 | 引用 English 1998 只是为了给"power loss"下定义（原文列表"(ii) power loss [11], [12]"，我核对过），没有用到"故障前构型"这一思想 | 同第 2 节 | IROS 2026 |
| 3 | 《机械工程学报》2021：Instability Adjustment and Fault-tolerant Gait Design for Hexapod Robot Single Leg Failure（引用 Yang & Kim） | 分析六足在运动中**支撑腿**突然失效时的稳定性（ZMP 和 FASM 判据），给出倾翻调整策略和 CPG 容错步态 | 关注"运动中、支撑相失效"这种具体情形 | 摘要只描述故障**后**的调整，没有提到故障前姿态的选择（只读了摘要） | 机械工程学报 2021，DOI 10.3901/jme.2021.01.100，同行评审 |
| 4 | Fault-Tolerant Gait Planning of Multi-Legged Robots（2006，书章节，引用 Yang & Kim 1998） | 综述性介绍容错步态 | 沿用 Yang & Kim 的定义："a gait which can maintain the gait stability and continue its walking against the occurrence of a leg failure" | 只讲静态步行 | DOI 10.5772/4739（只读了摘要） |
| 5 | Shih 等 2012（引用两种子） | 见第 4 节 | 同第 4 节："when a leg failure is foreseen" | 同第 4 节 | DOI 10.5772/52083 |
| 6 | Modeling and Analysis of Fault Tolerant Gait of a Multi-legged Robot Moving on an Inclined Plane（2014） | 斜面六足容错步态 | 考虑"sudden fault event in one of the legs" | 故障后才转身调整，静态慢走 | Procedia Technology 2014，DOI 10.1016/j.protcy.2014.08.013（只读了摘要） |
| 7 | Automatic robot design for fault-tolerant robots（Sci. Rep. 2025，引用 Lee 2022） | 自动设计足式机器人的结构，同时训练控制器，使其在随机关节故障下不用切换控制器也能走 | 设计阶段就为故障做准备 | 改的是**机器人结构**，不是健康期姿态；没有讨论故障时刻 | Scientific Reports 2025，DOI 10.1038/s41598-025-12750-9（只读了摘要） |
| 8 | 其余约 80 篇足式被引文献（2005–2026） | 锁死/断腿/失控关节**之后**的静态容错步态、六足步态分析、CPG 损伤补偿、强化学习六足容错（PMTRL-CPG 2025）、MT-FTC、TOLEBI、蝼蛄臂四足 2026 等 | — | 按题目和摘要判断，全部是故障**后**的步态设计或适应，或者是静态"故障稳定裕度"型设计。没有一篇把 Yang & Kim 的故障稳定裕度推广到动态步态或学习策略 | 列表留在临时目录 citers/leg_hits.json，没有逐条进表 |

### 8.3 Matsuura & Sato 2026 能确定的情况

| 项目 | 内容 | 来源 |
|---|---|---|
| 题目、作者、出处 | Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures；Keisuke Matsuura, Noritaka Sato；Artificial Life and Robotics 31(2): 405–417，2026 年 1 月 8 日在线 | Crossref |
| 能不能读到 | **不能**。OpenAlex 标为 closed，没有开放版本；Springer 页面跳转到登录；没有 arXiv 版本；Semantic Scholar 注明"abstract elided by publisher"，Crossref 也没有摘要 | 我核对过 |
| 已知内容 | ① Semantic Scholar 自动生成的一句话摘要（机器生成，不等于原文）："any single joint suddenly fails … in a quadruped robot … using deep reinforcement learning and analyzed the **post-failure** locomotion behavior for each joint"。② 参考文献表（Crossref，21 条）包含：Go2、Isaac Sim、Orbit、PPO、legged_gym、Saving the Limping、Liu 2024 CAI、Fault-aware 对抗、Lee 2019 恢复控制器、Kim 2024、MT-FTC、Chen 2015 单故障执行器步态、Stewart-Height 2023，还有一个 YouTube 补充视频。参考文献里**没有** Yang & Kim、English & Maciejewski，也没有任何关于故障时姿态或相位的文献 | Semantic Scholar API；Crossref |
| 前身会议论文 | Matsuura & Sato，Fault-Tolerant Gait of a Quadruped Robot at One Joint Using Deep Reinforcement Learning，Robomec 2024，DOI 10.1299/jsmermd.2024.1A1-H05。摘要："The objective of this study was to create a gait that can cope with failures during walking. The two cases of failure are considered, a fixed motor and a free motor … continue walking without tipping over, even if it suddenly breaks down while walking." | J-STAGE 页面（WebFetch 读取） |
| 结论 | 可以确定：故障是**在走动中突然发生**（free motor = 失去力矩），对象是任意单关节，方法是强化学习，平台大概率是 Go2 + Isaac Sim（根据参考文献推断）。**有没有分析故障前状态或相位，无法确定**：现有的唯一线索（机器生成摘要）说分析的是"故障后"行为；参考文献里也没有相关文献。按目前证据，**更可能没有**分析故障前姿态，但必须读全文才能下结论 | — |

### 8.4 对判断的修改

- **第 6.1 节要补一条**：Lee, Tsagarakis, Ott, Lee（RA-L 2022）已经把"故障前构型优化"做成了**动态版本**：在力矩控制机械臂上，针对失去力矩的故障，实时最小化包含动力学的故障敏感度，并调整故障前的姿态。所以第 6.4 节的安全写法要改成：
  > "我们把故障前构型优化（English & Maciejewski 1998；Yang & Kim 1998；Lee et al. 2022）从固定基座机械臂和静态步态，推广到有接触切换、会摔倒的**动态足式/轮足运动**，并且用学习得到，覆盖**任意关节**的突发失去力矩。"
- **对我们的核心区别**（审稿人会问"和 Lee 2022 有什么不同"）：
  1. 浮动基座、有接触、会摔倒，而且故障后果取决于步态相位，机械臂没有这个问题；
  2. 要防的是任意一个关节，而不是设计者指定的一个；
  3. 健康期本身有运动任务，防备会和速度、能耗产生取舍；
  4. 方法是学习得到的，而不是解析指标加梯度。
- **基线表（第 6.5 节）可以加一项**：把 Lee 2022 的思路移植过来，作为一个"模型式"基线。具体是：用简化动力学模型计算"每个关节失去力矩时的机身加速度"，把它当作健康期的惩罚项。这正好可以和"用故障专家蒸馏"或"预测瞬态"的做法对比。
- **其余结论不变**：引用链里没有找到把故障稳定裕度或故障敏感度用到**动态足式、轮足、人形**运动或学习策略上的工作。Matsuura & Sato 2026 是需要优先补读的一篇，它可能有按关节的故障后分析，但目前没有证据表明它分析了故障前状态。
