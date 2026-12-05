# 2023｜A Survey of Optimal Control Allocation for Aerial Vehicle Control
- 作者与单位：Till Martin Blaha（通讯作者）、Ewoud Jan Jacob Smeur、Bart Diane Walter Remes，均为 Delft University of Technology 航空航天工程学院（荷兰代尔夫特）。单位来自全文首页。
- 出处与状态：正式发表。Actuators 2023, 12(7), 282，类型 Review，MDPI 开放获取（CC BY）。2023-05-31 收稿，07-04 修改，07-06 接收，07-11 发表。DOI 10.3390/act12070282（正文页眉写法；任务说明中写作 10.3390/actuators12070282，以页眉为准，未另行核对）。无外部基金。
- 链接：正式版 https://doi.org/10.3390/act12070282 ；未见 arXiv 版。
- 全文获取：已读全文（MDPI 开放获取 PDF 的 pdftotext 提取，共 12 页，含参考文献；按 PDF 页码引用）。
- 覆盖范围：讲"控制分配"（control allocation，把上层控制器要的总力/总力矩分给多个执行器的那一步）的各种算法，重点是飞行器，核心是"线性/可线性化模型 + 约束优化"的范数选择与求解器比较。不讲故障诊断，不讲容错控制本身，不讲学习方法，完全不涉及足式机器人。篇幅短（正文约 9 页），属于"方法比较型"小综述。
- 本卡读法：精读 §1、§2（问题表述与假设）、§3.2–3.5、§3.6 Table 1、§4 结论；略读 §3.3.1 中九种范数组合的逐条推导（只取结论）。

## 1. 这篇综述怎么给方法分类
- 先在 §2 定义问题：上层控制器输出"伪控制量"（pseudo-controls，即想要的加速度/角加速度，也就是机体总力与总力矩），控制分配再把它变成每个执行器的指令 u。可达集叫 AMS（attainable moment set，执行器在上下限内能产生的全部力矩集合）。§2.1 与 §2.2 列出简化假设：控制仿射（输出对执行器是线性的，系数矩阵 B 叫"效率矩阵" effectiveness matrix）、执行器带宽足够快、执行器上下限是独立的"盒子"。
- 方法按"假设由强到弱"排列：§3.1 联动与菊花链（ganging / daisy chaining，按优先级分组依次使用执行器）→ §3.2 加权广义逆（伪逆，一次矩阵乘法）→ §3.3 约束优化（把执行器上下限写进优化，先最小化"没做到的力矩"，再最小化执行器用量；§3.3.1 比较 ℓ1/ℓ2/ℓ∞ 九种范数组合与单纯形、有效集、内点法等求解器）→ §3.4 动态分配（执行器快慢不同时按频率分工；含 MPC 分配）→ §3.5 非线性分配（直接非线性优化、分段线性 + 混合整数规划、在线局部线性化/增量式）→ §3.6 Table 1 汇总。
- 对应领域族 id：§3.2 → A1；§3.3 → A2；§3.4、§3.5 → A3；§2 的 AMS 讨论与 §4 结论 → A5；§2 中"可对伪控制量排优先级"与 §3.1 菊花链 → A7（只到"优先级"层面，没有讲故障后的降级）。A4（容错分配）、A6（在线估计效率矩阵）、A8（学习型分配）、A9（异类执行器功能冗余）本文都没有专门内容。
- 对应主树 id：整体最接近 M8（模型基控制里的"分层：上层求力/力矩，下层分配"结构）；对 M12、M16 只是间接相关（见 §6）。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；该文参考文献只给 CrossRef 链接、不印 DOI，故除 arXiv 号外均写"链接未核"。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| A1 线性/伪逆分配 | §3.2：加权广义逆一次求解，若 B 不随工况变可离线算好；但执行器一饱和就不再保证结果接近要求的力矩，"it causes severe problems when the plant's control authority for one pseudo-control is much lower than for others (as shown for quadrotor yaw control in [11])"（§3.2, p.4） | Eldén 1982 加权伪逆（BIT Numer. Math. 22:487–502，链接未核）；Smeur, Höppener, de Wagter, "Prioritized Control Allocation for Quadrotors Subject to Saturation", IMAV 2017（链接未核） | 工业常用：§3.3.1 说其无约束版本"widely used in commercial and academic aircraft and UAV control packages (PX4, The Paparazzi Autopilot, QCAT [33])"（p.6） | 控制仿射（线性）、执行器足够快、不处理饱和 |
| A2 约束优化分配（QP/LP） | §3.3：两步字典序优化——先让力矩误差最小，再在所有最优解中让执行器用量最均衡；若要求的力矩在可达集内就一定能精确做到，否则给最近似解。§3.3.1 比较 ℓ1/ℓ2/ℓ∞ 组合：ℓ2-ℓ2 最常用；ℓ1-ℓ1 解不唯一、相同执行器会被不均匀使用 | Härkegård, "Efficient Active Set Algorithms for Solving Constrained Least Squares Problems in Aircraft Control Allocation", CDC 2002；Bodson, "Evaluation of Optimization Methods for Control Allocation", JGCD 2002；Petersen & Bodson, "Constrained Quadratic Programming Techniques for Control Allocation", IEEE TCST 2006；Bodson & Frost, "Load Balancing in Control Allocation", JGCD 2011（均链接未核） | 理论与算法成熟；实时性是瓶颈：Table 1 称"On embedded microprocessors, generally only real-time capable for smaller actuator counts (n < 15)"（§3.6, p.9） | 线性 B 已知；执行器上下限为独立盒约束；需要状态估计（§2.1 指出估计器会"introduces additional sources of inaccuracies"） |
| A3 动态/非线性分配 | §3.4 执行器快慢不同时，快的管瞬态、慢而省能的管稳态；更复杂动力学可用 MPC 分配"but it requires far more computational resources"（p.8）。§3.5 非线性：直接非线性优化慢且可能非凸；分段线性 + 混合整数规划在仿真中更准但难实时；在线局部线性化（增量式）可实时，但执行器作用非单调时误差大 | Härkegård, "Dynamic Control Allocation Using Constrained Quadratic Programming", JGCD 2004；Bolender & Doman, "Nonlinear Control Allocation Using Piecewise Linear Functions", JGCD 2004；Johansen, Fossen, Berge, "Constrained Nonlinear Control Allocation with Singularity Avoidance Using Sequential Quadratic Programming", IEEE TCST 2004；Tol et al., "Nonlinear Multivariate Spline Based Control Allocation for High Performance Aircraft", JGCD 2014（均链接未核） | 仍在研究：§4 说非线性求解器"often not usable in real-time digital control"（p.10）；道路车辆领域因轮胎非线性基本不用线性化分配（§3.5, p.9） | 需要可求导的非线性执行器模型（样条、分段线性等）；作用单调、执行器之间耦合弱时线性化才可靠 |
| A5 可达集/可行性 | §2 定义 AMS，指令不在 AMS 内即"不可行"，此时要返回"在某种意义上最接近"的指令；§4 指出任何静态求逆法都用不满 AMS | Durham, Bordignon, Beck, "Aircraft Control Allocation", Wiley 2017（书）；Zhang, Söpper, Holzapfel, "Attainable Moment Set Optimization to Support Configuration Design: A Required Moment Set Based Approach", Appl. Sci. 2021（均链接未核） | 概念成熟，但本文只把它当作"约束优化比伪逆好"的理由，没有讲如何在线计算或在故障后更新 AMS | 线性 B + 盒约束时 AMS 是凸多面体；非线性时本文未讨论 |
| A7 降级与优先级 | §2：不可行时"it is desirable to be able to prioritize some pseudo-controls in case they are more relevant to vehicle stability"（p.2）；§3.1 菊花链按执行器优先级依次启用；Table 1 称约束优化"Allows for prioritization of actuators, and of control objectives"（p.9，原句含公式，未整句引用）；§3.3 提到字典序（分层）最小二乘在机器人领域近年进展 | Smeur et al. IMAV 2017（见上，四旋翼偏航优先级）；Buffington & Enns, "Lyapunov Stability Analysis of Daisy Chain Control Allocation", JGCD 1996；Pfeiffer & Kheddar, "Sequential Hierarchical Least-Squares Programming for Prioritized Non-Linear Optimal Control", arXiv:2302.11891（2023） | 用权重/分层优化实现优先级是成熟做法；菊花链"allows for stability analysis even in the case of actuator saturation [17]"（§3.1, p.3） | 需要事先人为给定优先级顺序与权重 |
| A4 / A6 / A8 / A9 | 未专门讨论。只有引言提到冗余可提高可靠性；参考文献 [7] 是一篇执行器失效下的车辆控制分配 | Lee et al., "Control Allocation of Rear Wheel Steering and Electronic Stability Control with Actuator Failure", ICVES 2018（链接未核；只在引言作为应用例被引） | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| A1, A2, A5 | "explicit solutions are restricted to strong assumptions on the actuators, or otherwise fail to exploit the capabilities of the actuator constellation." | 摘要, p.1 | 有解析解的方法（伪逆等）要么假设很强，要么用不满执行器的全部能力。 |
| A5 | "any static inversion-based control allocation scheme is unable to exploit the full capabilities (the AMS) of a set of actuators due to not considering their limits." | §4, p.10 | 不考虑执行器上下限的"求逆"式分配，永远用不满可达集。 |
| A2, 主树 L5 类（实时性） | "On embedded microprocessors, generally only real-time capable for smaller actuator counts (n < 15)" | §3.6 Table 1, p.9 | 带约束的最优分配在嵌入式芯片上，执行器超过约 15 个就难以实时。 |
| A3, 主树 L14 类（模型局限） | "However, these methods struggle to find accurate solutions when the effect of an actuator is a non-monotonous function over its range or depends heavily on the state of other actuators. In these cases, nonlinear solvers may be required, which are often not usable in real-time digital control." | §4, p.10 | 执行器的作用不是单调的、或强烈依赖其他执行器状态时，线性化方法失准，而非线性求解又慢。 |
| A3 | "will decrease when the slip angles or longitudinal slip ratio states are large. In these cases, no inverse mapping exists." | §2.1, p.3 | 轮胎–地面摩擦在大滑移时反而下降，这时"想要的力 → 执行器指令"没有反函数，基础假设失效。 |
| A3 | "in road vehicle control, linear(ized) control allocation seems widely rejected [44,47] and most research focuses on nonlinear optimization using nonlinear tire models." | §3.5, p.9 | 在依靠接触摩擦的道路车辆里，线性化分配基本被放弃，转而用非线性轮胎模型优化。 |
| A1, A2 | "This introduces additional sources of inaccuracies, next to modeling errors in the model(s)" | §2.1, p.2 | 效率矩阵依赖状态，要靠估计器，估计误差和模型误差一起进入分配。 |
| A1, A7 | "it causes severe problems when the plant's control authority for one pseudo-control is much lower than for others (as shown for quadrotor yaw control in [11])." | §3.2, p.4 | 伪逆在饱和时不分轻重：例如四旋翼偏航能力远弱于俯仰滚转时会出大问题，需要优先级分配。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| A2 | "The authors recommend more research on suboptimal control allocation, where only a few iterations of active-set are performed at every discrete sample." | §3.3.1, p.7 | 建议研究"每个控制周期只迭代几步"的次优分配，换取可预测的计算时间。 |
| A2 | "research in suboptimal active-set solvers is lacking and may be very effective" | §4, p.10 | 次优有效集求解器（配合用上一时刻解做热启动）研究不足但可能很有效。 |
| A2 | "indicates that some combinations of linear and quadratic norms are not sufficiently researched." | 摘要, p.1 | 力矩误差用 ℓ1/ℓ∞、执行器用量用 ℓ2 等混合范数组合尚少有人研究。 |
| A5 | "rely on matching the AMS with a required moment set. For this, it would be instrumental to be able to actually achieve that AMS with the allocation strategy used." | §4, p.10 | 新构型设计要让可达集覆盖"需要的力矩集"，前提是分配算法真能用满可达集。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词出现次数：在全文 txt 中检索 "legged" 0、"quadruped" 0、"walking" 0、"hexapod" 0、"locomotion" 0。"robot" 3 次，均与"机器人领域的分层（字典序）最小二乘求解器"有关（§3.3, p.4 及参考文献 [24]），不涉及足式运动。"fault" 0 次、"learning" 0 次。
- 想法 1（A1/A2 → 分层结构）：原领域把"上层求机体总力/总力矩"与"下层分给执行器"分开，"Therefore, the controller itself does not need detailed information on the platform actuators."（§1, p.1）→ 解决的是：执行器配置变了（例如某个执行器不能用），只需改下层分配，上层不用重调。→ 搬到学习型足式/轮足需要：能定义一个与执行器无关的中间量（如机体期望力/力矩或期望质心加速度），并有一个把它映射到关节/轮子指令的可靠模型；端到端 RL 策略直接输出关节目标时没有这一层。→ 可能对应主树 M12W（轮足故障容错）、M11F（故障下恢复）。
- 想法 2（A5 可达集 → 故障后可行性判断）：在执行器上下限内算出"还能产生哪些力矩"，判断上层指令是否可行，不可行时返回最接近解。→ 解决：知道"故障后哪些动作还做得到"。→ 前提：线性 B + 盒约束（本文 §2.1 明说多数方法"restricted to these systems"，p.2）；足式接触力受摩擦锥和接触状态切换约束，本文没有讨论这类约束，需要另找依据。→ 可能对应主树 L10（不知道自己的适应是否可信）、L15 复合故障下的可行性。
- 想法 3（A7 优先级降级）：不可行时按"对稳定性更重要"的量排优先级，次要自由度先放弃（四旋翼偏航例，§3.2, p.4；§2, p.2）。→ 解决：执行器能力不足时保住最关键的量（如姿态/不摔倒），牺牲次要量（如航向、速度跟踪）。→ 前提：能事先排出优先级，并能实时求解分层优化（本文称 n < 15 才易实时，轮足 16 个执行器已在边界上）。→ 可能对应主树 M11F、M12W、L5。
- 想法 4（A3 的反面教训）：本文明确指出在"作用非单调、依赖接触"的系统（轮胎）上线性化分配被放弃（§3.5, p.9；§2.1, p.3）。→ 这是一个迁移障碍的证据：足端/轮地接触同样是摩擦主导、可能打滑，直接套用"已知线性效率矩阵"的分配框架前提不成立；若要借用，需要非线性或数据驱动的执行器效应模型。→ 对应主树 L1、L14。
- 本文完全未提及：故障后更新效率矩阵（A4）、在线估计效率（A6）、学习型分配（A8）、不同类型执行器互相顶替（A9）、不确定性（L10）、评测基准（L6）。这些要从其他综述（如本批的车辆容错综述）找。

## 7. 可信度标注
- 全部引文来自 MDPI 开放获取 PDF 的 pdftotext 输出（R_ 原始阅读顺序版），并已用脚本逐条核对出现在对应页。
- PDF 中的希腊字母、范数符号（ℓ1、ℓ2、ℓ∞、ν、δ 等）在提取时丢失或乱码，凡含这些符号的句子都没有整句引用；本卡对 §3.3.1 九种范数组合的描述是转述，不是引用。
- 参考文献作者名中的变音字母提取乱码（如 Härkegård、Söpper 已按常识还原），题目照参考文献表抄录；未逐篇核对 DOI，故写"链接未核"。
- 本文为短篇方法比较综述，"成熟度"判断大多是作者观点（如"widely used in ... PX4"），没有给出系统的统计。
