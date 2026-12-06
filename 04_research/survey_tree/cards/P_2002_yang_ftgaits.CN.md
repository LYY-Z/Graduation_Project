# 2002｜Fault-Tolerant Gaits of Quadruped Robots for Locked Joint Failures
- 作者与单位：Jung-Min Yang（Department of Electrical Engineering, College of Engineering, Catholic University of Daegu，韩国庆山）。单位来自首页脚注。
- 出处与状态：正式发表。IEEE Transactions on Systems, Man and Cybernetics, Part C: Applications and Reviews, Vol. 32, No. 4, November 2002, pp. 507–516；DOI 10.1109/TSMCC.2002.807274（首页所印）。首页脚注：1999-06-27 收稿，2001-06-24 修改稿。
- 链接：DOI 10.1109/TSMCC.2002.807274（来自首页）；无 arXiv 版（未见）。
- 全文获取：已读全文（IEEE Xplore PDF，共 10 页 = 印刷页 507–516；页脚水印写明由 Shenzhen Technology University 于 2026-12-06 下载）。
- 本卡读法：全文精读（论文短，无需略读）。附录 Theorem 1 的证明只读结构，不逐步验算。
- 页码约定：下文"p.5xx（PDF n）"= 印刷页码（PDF 第 n 页）。提取的 txt 里公式处混入了多余的换页符（txt 里有 16 个"页"），按 \f 数出来的页号会虚高；本卡一律按实际 10 页 PDF 对应的印刷页码给。

## 1. 一句话做了什么（白话）
这是一篇纯理论（解析推导）论文：假设一台静态步行（每一时刻重心都落在支撑多边形里，走得很慢很稳）的四足机器人，某条腿的某一个关节突然卡死在某个已知角度。作者先分析"卡死后这条腿还能到达哪里"（可达区域缩小），再设计一套"改走法"的算法：让坏腿一直抬着、被机身带着被动前移，其余三条腿轮流迈步，并证明在给定条件下存在唯一的最大步幅周期步态。

## 2. 故障模型：哪些故障类型
- 故障类型：只有"锁死关节（locked joint）"一种："a failure mode in which a joint of a leg is locked in a known position"（§III，p.508，PDF 2）。成因举例：故障本身、失电后高减速比导致打不动、或检测软件主动抱闸（p.508 引 [10]）。不涉及自由摆动（失电无阻力）、力矩/增益下降、传感器故障（明确排除，见下）。
- 哪个关节：每条腿 3 个转动关节（joint one = 主驱动关节 / 沿身体纵轴；joint two = 抬腿关节；joint three = 膝关节，§II-A，p.508）。三种锁死情形逐一分析：joint one 锁死（足端可达区域退化为一条线，p.508）；joint two 锁死（可达区域为一段圆弧，最坏时足端够不着地面，p.508）；joint three 锁死（与 joint two 几乎相同，p.508–509）。
- 单故障：假设 "Only one fault event occurs during a whole locomotion." 与 "The fault is not recovered during the locomotion."（§II-B，p.508，PDF 2）。即单次、单腿、单关节，不恢复。
- 严重度：没有"严重度范围"的概念；故障由"锁死时的角度/足端位置"决定（如 joint one 锁死时足端落点 x1 与工作区长度 Rx 的关系），属于连续参数但作者只分区间讨论。
- 何时注入：没有仿真或实验，不存在"注入"；理论上考察故障发生在步态周期的哪个相位（腿处于支撑相或摆动相，§V-B，p.514–515）。
- 训练/测试：不适用（无学习）。

## 3. 机器人与实验
- 平台：抽象的四足机器人模型（机身质心 C，四条对称的腿，每腿两个连杆、三个主动转动关节，Fig. 1–2，p.507–508）。关于腿的几何，文中说 "legs which have the form of an articulated arm with three revolute joints"（摘要，p.507）。
- 地形与运动：理想平整地面、机身保持水平、沿机身纵轴直线前进、足端轨迹在各腿工作区中线上（§IV 开头四条假设，p.509）。
- 仿真器 / 实机 / 统计量：没有。文中全部是解析推导、示意图（Fig. 6–18）和附录证明（全文检索 "simulat"、"experiment"、"prototype"、"hardware" 均 0 次）。案例研究（§V）也是用"静态步态模式图"（stationary gait pattern）手工推出，没有数值实验、没有种子数/试验次数/指标表。

## 4. 故障如何被检测/表示
- 有无估计器：没有。本文不提出任何故障检测方法。
- 检测是怎么回事：算法第 1 步写 "As soon as a locked failure at joint one of a leg is detected, the quadruped robot halts the movement of the robot body."（§IV-A，p.509，PDF 3），即"检测到了"是假设条件；作者把检测方案归到前作 [4]："In [4], a fault detection scheme for legged robots was proposed in a logical setting"（§I，p.507，PDF 1；[4] = Yang & Kim, IEEE TSMC-B 1998，本卡未读）。本文摘要说"理论基础覆盖 fault detection and tolerance"，但正文只做 tolerance。
- 输入是真值还是估计值：故障位置和锁死角度被当作已知——"locked in a known position"（p.508），并且 "there are no errors in sensors attached to legs ... information about the current position or velocity of the leg joint is successfully relayed to the robot controller from the leg's internal sensors"（§II-B，p.508，PDF 2）。所以锁死的角度可从关节编码器读出，传感器视为无误差。
- 二值/类别/连续：故障类别（哪条腿、哪个关节）被当作已知离散信息，锁死位置为已知连续值。
- 检测延迟的数字：没有。有无误诊/估错/延迟注入实验：**没有**（全文检索 "false alarm"、"misdiagnos"、"detection delay"、"FDI" 均 0 次）；算法假设"检测到就立即停身"，不考虑检测滞后或误报。
- 一点与检测相关的描述：作者考虑的 "locked joint" 可能来自"检测软件主动抱闸"（p.508 引 [10]），这是故障检测与容错耦合的一个角度，但文中没展开。

## 5. 作者声称的贡献与主要结果（原文引用）
- "This paper lays a theoretical foundation for fault detection and tolerance in static walking of legged robots."（摘要，p.507，PDF 1）
- "We show that locked joint failures do not reduce stability of a gait but constrain the workspace of the failed leg."（§I，p.507，PDF 1）。白话：卡死不改变静态稳定性本身，改变的是坏腿能去的地方。
- "A kind of fault event (locked joint failure) is defined ... an algorithm of fault-tolerant gaits for a quadruped robot is proposed in which the robot can continue its walking after a locked failure occurs to a joint of a leg."（摘要，p.507，PDF 1；中间用 "..." 省略一小段）
- "By taking the proposed periodic gait, the quadruped robot avoids any deadlock caused by the locked joint failure and has the maximum stride length in a cycle."（§VI，p.515，PDF 9）
- 关键定理（Theorem 1，p.511，PDF 5）：给定 joint one 锁死（腿 1），定义 1 的周期步态是"每条腿只向前迈、机身步幅最大"的唯一周期步态；步幅 = Rx − x1（当 Rx/2 ≤ x1 ≤ Rx），或 Rx/2（当 0 ≤ x1 < Rx/2），其中 x1 是锁死时腿 1 的足端落点、Rx 是工作区长度（式 (4)，p.511）。
- 对 joint two / three：改用膝关节抬/放坏腿；如果坏腿在摆动相，还可以把落点"镜像"到工作区中线另一侧以增大步幅（§IV-B，p.512–513，Fig. 9）。

## 6. 作者承认的局限与未来方向（原文引用）
本文没有专门的"局限"或"未来工作"段落（结论 §VI，p.515，只总结结果，未见局限；全文检索 "limitation"、"future" 均 0 次）。可作为局限/未来方向的陈述散见于正文：
- 地形与运动形式受限："rule out any irregular motion such as crab walking, walking over uneven terrain, etc. Thus, for developing the fault-tolerant gaits for irregular motions, the method that will be presented with these assumptions should be extended according to the characteristics of the motions."（§IV，p.509，PDF 3；句首 "Assumptions 1)-4)" 中的破折号在提取文本里是乱码，引文从 "rule out" 起）。这是作者自己点名的"需要扩展"的方向。
- 最坏情形无解："This is the worst case of a locked failure at joint one because there exists no gait sequence for the fault-tolerant locomotion in the forward direction."（Remark 2，p.511，PDF 5）。对应 x1 = Rx（锁死位置恰在运动学极限）时步幅为 0；另 p.514 对 t1 = 0 的情形说 "the quadruped robot is fallen into a deadlock"。
- 边缘稳定："The proposed gait will have the marginal stability in which the center of gravity is on a boundary of the support pattern. A gait with the marginal stability has the risk of falling unstable caused by a noise in the sensor readings, the involved force/torque on the center of gravity, etc."（Remark 5，p.512，PDF 6）；作者给出缓解办法：缩短步幅让重心落入支撑多边形内部，得到非零稳定裕度。
- 需要预调整："some preadjustment of leg position and the body movement are necessary"（Remark 4，p.512，PDF 6），因为故障发生时的步态一般不在所提周期步态的某个相位上。
- 其他：不涉及动力学（静态步行假设）、不涉及多重故障、不涉及其他故障类型（自由摆动、力矩下降）、不涉及不平地面——这些是我们读出来的"文中没做"，不是作者承认的，归入判断栏。

## 7. 与"轮足机器人上利用轮-腿冗余的执行器故障容错"的重叠
| 项目 | 论文事实（页码） | 判断（主编者可改） |
|---|---|---|
| 平台是否轮足 | 不是。抽象四足、足端点接触，无轮（全文检索 "wheel" 0 次） | 不重叠 |
| 是否利用异类执行器冗余 | 否。利用的是"腿数冗余"：Intro 写 "legged systems with static walking have redundancy in the number of legs, that is, they can preserve static stability or continue walking even if a leg is injured or mutilated"（p.507）。同时明确说关节层面没有冗余："in general, they have legs which are nonredundant manipulators"（p.507）。 | 这是"同类执行器（腿）数量冗余"，与"轮可顶替腿"的异类冗余不同；但"坏腿被动前移、其余腿重排步序"的思路，对轮足可类比为"坏腿抬起、其余腿+轮继续" |
| 故障类型重叠 | 只有锁死关节（已知角度）。不含自由摆动、力矩衰减 | 与我们关心的"锁死"一类重叠；其余类型无 |
| 检测-表示方式 | 无检测方法；假设已检测、故障位置与角度已知、传感器无误（p.508–509） | 对"检测不完美"的问题完全没有回答 |
| 降级或命令改写 | 有一种隐式降级：步幅缩短（式 (4)，p.511）、机身运动改为不连续、直线前进速度下降；x1 = Rx 时前进被放弃（p.511）。没有"改命令"一说 | 属于"按运动学条件自动降级"的经典例子，可与 T6 对照 |
| 评测指标 | 步幅（stride length）是否最大化、是否死锁（deadlock）、稳定性（重心是否在支撑多边形内，边缘稳定）；无数值实验 | 指标是解析的，没有可对比的数字 |
| 开源代码与权重 | 无（1999–2002 年的理论论文） | 不适用 |

## 8. 对迁移核查表 `_neighbor_transfer_check.CN.md` 中相关格子的回答
- **T5（可达力/力矩集、容错工作空间、可补偿性事先分析）**：原表写："(b) Yang & Kim 等的锁死关节容错步态系列（六足 1998–2005，四足 2002；Robotica 2005 ...）[未核，检索摘要]：推导锁死关节下容错步态存在的运动学条件和稳定裕度"。全文显示：基本属实，但要精确。(1) 论文确实推导了"锁死后坏腿可达区域"（joint one 锁死 → 一条线；joint two/three 锁死 → 一段圆弧；p.508–509），并给出"容错周期步态存在且唯一"的条件：步幅 = Rx − x1（或上限 Rx/2），x1 = Rx 时无解（Theorem 1 与 Remark 2，p.511）；joint two/three 且坏腿在支撑相时，机身平移所需的逆运动学无解（p.512）。(2) "稳定裕度"方面：论文只达到"边缘稳定"（重心落在支撑多边形边界，Remark 5，p.512），并建议缩短步幅以获得非零裕度，没有给出稳定裕度的定量公式；§V 引用 Song 的 stationary gait pattern 来"测量"裕度（p.513–514），是图解法。(3) 这是静态、运动学、足端点的"容错工作空间"分析，不是力/力矩可达集（wrench polytope）。结论：T5 的(b)格有页码证据支持，且是纯运动学/静态版本；(a)(a')格不受影响。
- **T1（主动容错：显式 FDI + 重构/切换）**：原表(b)栏列的是"四足键合图残差 FDI 加重构，SpringSim 2010"，未提本文。全文显示：本文做的是"重构"（故障后换步态，Fig. 6 算法）而不是 FDI；检测被假设成已完成，并归给 [4]（p.507, p.509）。因此对 T1 只能算"仅重构一半、且重构依据是运动学条件"，不能算 FDI + 重构的完整实例。
- **T6（降级与优先级）**：原表(b)栏写"经典容错步态降速/固定速度"。全文显示：确有"步幅随锁死位置缩短、锁死在极限位置时放弃前进"（式 (4)，Remark 2–3，p.511）；是由运动学自动给出的降级，不是显式的优先级方案。
- **T17（对 FDI 误诊/延迟鲁棒）**：原表(b)栏写 (c)。全文显示：本文没有误诊/延迟分析（见第 4 节），与原表一致。
- **T10（可诊断性）**：本文没有涉及"哪些故障能被区分"（diagnosab、isolab、detectab、identifiab 均 0 次）。原表(b)栏写"零星"，本文不属于其中。
- **T18（容错评测指标）**：原表(b)栏提到 Robotica 上的"容错准则与行走能力分析"；本文只给出步幅/死锁/稳定性三项解析判据，没有统一指标，不改变原结论。

## 9. 可信度标注
- 版本：IEEE Xplore 正式版全文（10 页）。引文来自 `R_P15.txt`，已对照文本核对；公式、希腊字母、破折号处提取为乱码，引文都避开了这些位置，只有一处（§IV 开头 Assumptions 1)-4) 一句）取了乱码后的半句。
- 页码：提取文本被公式处的换页符切成 16 段，所以按 \f 数出的页号不可靠；本卡页码是按印刷页码（507–516）和章节位置人工对应的 PDF 页（1–10）。若主编者用脚本按 \f 核对页码，会和本卡不一致，应以实际 PDF 页为准。
- 精读/略读：全文精读；附录证明只确认结论与结构（"periodicity ... self-evident"，p.515；证明唯一性靠"必须先抬腿 4、重心上线 2-3"等论证，p.515–516），未逐步验算不等式。
- 无法核实：[4]（Yang & Kim 1998）里的检测方案细节未读；"检测方案归 [4]"这一点只依据本文 §I 的一句话。第 8 节 T5 的"系列工作 1998–2005"之说只依据原表，本卡只读了 2002 这一篇。
- 判断栏（第 7 节右列、第 8 节部分表述、第 6 节最后一条）是我们的解读，不是作者原话。
