# 2026｜Fault Diagnosis in Dynamical Systems: Geometric Interpretation and Tractable Algorithms
- 作者与单位：Mohammad Amin Sheikhi、Gabriel de Albuquerque Gleizer、Tamás Keviczky（均 Delft University of Technology, Delft Center for Systems and Control）、Peyman Mohajerin Esfahani（TU Delft；University of Toronto 机械与工业工程系）。单位来自全文第 2 页（期刊首页）。
- 出处与状态：正式发表。Annual Review of Control, Robotics, and Autonomous Systems 9:147-179（2026），2025-12-10 作为 Review in Advance 首发。DOI 10.1146/annurev-control-030123-015422。CC BY-NC-ND 4.0 开放获取。
- 链接：正式版 https://doi.org/10.1146/annurev-control-030123-015422 ；本卡所读为 TU Delft 机构库的 "Final published version"。无 arXiv 版（未见）。
- 全文获取：已读全文（TU Delft 库 PDF，第 1 页是机构库封面，第 2-34 页对应期刊页 147-179，即 PDF 页 = 期刊页 − 145；参考文献在 PDF 28-34 页）。下文同时标 PDF 页与期刊页。
- 覆盖范围：故障诊断（fault diagnosis）中的检测、隔离、估计三件事，线性/非线性、精确模型/不精确模型/纯数据、被动/主动诊断都覆盖；核心视角是"几何解释"：诊断滤波器把输入-输出测量空间切成"健康"和各故障模式的区域。明确不讲故障后的控制（"skipping mitigation"），也不讲博弈论诊断。没有任何足式或学习型控制内容。
- 本卡读法：精读 §1、§2.1、§3.1（鲁棒化）、§4（隔离与可隔离性条件）、§4.2.2 与 §5.4（主动诊断/输入设计）、§6、Summary Points 与 Future Issues；略读 §2.2-2.3 与 §5.1-5.3 的多项式矩阵推导。

## 1. 这篇综述怎么给方法分类
- 问题维度（§1.1）：检测 detection（有没有故障）→ 隔离 isolation（哪个部件坏了）→ 估计 estimation（坏了多少、随时间怎么变）；第四件"缓解/容错控制"本文跳过。
- 设定维度（§1.2，Table 1）：动力学（线性/非线性）× 信息（精确模型/不精确模型/数据驱动）× 自由度（被动诊断/主动诊断）。
- 章节：§2 问题定义（残差 residual：故障为零时应为零、故障不为零时应非零的诊断信号；健康行为集 B_healthy；DAE 统一模型；零空间法、未知输入观测器 UIO、奇偶关系 parity relation 三种残差生成，且彼此等价）→ §3 检测（§3.1 非线性与鲁棒化：用无故障数据把线性滤波器"鲁棒化"，凸优化求解；§3.2 无模型/数据驱动：子空间辨识、Willems 基本引理）→ §4 隔离（滤波器组 bank of filters、方向残差 directional residual、§4.1 非线性、§4.2 多模型假设下的被动与主动方法、§4.3 数据驱动）→ §5 估计（线性、非线性、§5.3 乘性故障、§5.4 主动方法与输入设计、§5.5 无模型）→ §6 应用（电网、自动驾驶、机电、工业打印机）。
- 映射到领域 id：§2-§3 → F3（模型基 FDI）；§3.1 鲁棒化 → F3 + F7（检测性与 FAR/MAR 取舍）；§3.2、§4.3、§5.5 → F4（数据驱动 FDI，但主要是线性系统辨识而非深度学习）；§4 中的可检测/可隔离秩条件 → F7；§4.2.2、§5.4 → F9 主动故障诊断；§5 估计（含乘性故障，即参数退化）→ F10。F1/F2/F5/F6/F8（控制侧）本文不涉及。
- 对应主树：故障估计 ≈ M6（显式参数/状态估计）；多模型隔离 ≈ M12 的诊断部分；鲁棒化用的"高保真仿真器/数字孪生数据" ≈ M2；场景法统计保证 ≈ M10/L10（弱对应）。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；参考文献表无 DOI，以下链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F3 模型基残差生成（零空间 / UIO / 奇偶空间） | 三种参数化相互等价；建议"用奇偶空间设计、用观测器形式实现"（§3.2） | Frisk & Nyberg, "A minimal polynomial basis solution to residual generation for fault diagnosis in linear systems", Automatica 37(9), 2001；Chow & Willsky, "Analytical redundancy and the design of robust failure detection systems", IEEE TAC 29(7)（链接未核） | LTI（线性时不变）情形理论成熟（"well-established"，§1.3） | 线性、模型已知、无噪声时阈值可为零 |
| F3/F7 鲁棒化线性检测滤波器 | 用无故障轨迹（真机、高保真仿真器或数字孪生）量化"模型失配签名"，最小化其对残差的影响；化为一串二次规划；可借场景法给出对未见情形的统计保证 | Mohajerin Esfahani & Lygeros, "A tractable fault detection and isolation approach for nonlinear systems with probabilistic performance", IEEE TAC 61(3), 2015；Pan, Palensky, Mohajerin Esfahani, "Dynamic anomaly detection with high-fidelity simulators: a convex optimization approach", IEEE Trans. Smart Grid 13(2), 2021（链接未核） | 有理论（凸、可扩展、统计保证）且已有电网、风机应用（§6.1） | 需要一个线性名义模型 + 有代表性的无故障数据；数据代表性直接决定性能 |
| F4 数据驱动 FDI | 无监督（PCA/PLS/CVA）与有监督（子空间辨识：两步法先辨识再诊断，或直接从数据得到奇偶空间） | Ding et al.（数据驱动奇偶关系滤波器组，参考文献 80）；Sheikhi et al., "Data-driven fault isolation in linear time-invariant systems"（2025）；非线性：Irani, Yadegar, Meskin, "Koopman-based deep iISS bilinear parity approach for data-driven fault diagnosis"（2024）（链接未核） | 直接法"only recently begun to emerge"；一般故障矩阵的数据驱动隔离"underresearched" | 训练数据无故障；输入持续激励（persistency of excitation）；多数只针对 LTI 与加性执行器/传感器故障 |
| F7 可检测性 / 可隔离性 | 用秩条件判断：故障能否被检测（normal rank [H F] > rank H），第 i 个故障能否与其他故障区分；滤波器组存在性与"故障→输出子系统左可逆"相关 | Massoumnia, Verghese, Willsky, "Failure detection and identification", IEEE TAC 34(3)；De Persis & Isidori, "A geometric approach to nonlinear fault detection and isolation", IEEE TAC 46(6), 2002（非线性可诊断性几何条件）（链接未核） | 线性情形有充要条件；非线性几何方法"suffer from sheer design complexity" | 线性 DAE 或输入/故障仿射的非线性系统；需要知道故障进入系统的方向（F 矩阵） |
| F9 主动故障诊断（输入设计） | 设计激励输入让不同故障模式更易区分；集合法（zonotope）与随机法（Bhattacharyya、Cauchy-Schwarz 散度） | Heirung & Mesbah, "Input design for active fault diagnosis", Annu. Rev. Control 47, 2019；Scott, Findeisen, Braatz, Raimondo, "Input design for guaranteed fault diagnosis using zonotopes", Automatica 50(6), 2014；Gleizer, Mohajerin Esfahani, Keviczky, "Active estimation of multiplicative faults in dynamical systems", arXiv 预印本 2025（链接未核） | "promising yet underexplored"；优化非凸，计算贵 | 有多模型（每种故障一个模型）或乘性故障模型；需要能注入额外激励 |
| F10 故障估计（含乘性故障/参数退化） | 加性故障：左逆/延迟重构；乘性故障（如执行器效率下降）：残差生成器 + 回归器生成器 + 滑动窗线性回归 | van der Ploeg, Alirezaei, van de Wouw, Mohajerin Esfahani, "Multiple faults estimation in dynamical systems: tractable design and performance bounds", IEEE TAC 67(9), 2022；van der Ploeg et al., "Robust fault estimation with structured uncertainty: scalable algorithms and experimental validation in automated vehicles", IEEE TCST 33(5), 2025（链接未核） | 已在实车（Renault 自动驾驶平台）验证，0.15 s 内估出转向故障（§6.2） | 故障形状需先验（分段常数、多项式、带限、稀疏）；非最小相位零点使估计需长延迟 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页 / 期刊页） | 白话解释 |
|---|---|---|---|
| F3/F7, L10 | "minimizing the influence of model mismatch often leads to reduced fault sensitivity and vice versa." | §3.1, PDF p.12 / p.157 | 对建模误差越"不敏感"，对故障也越不敏感：误报率与漏报率（FAR/MAR）只能取舍。 |
| F3/F4, L1, M2 | "The data may compensate for the missing knowledge of the system. As a result, the extent to which the acquired data are representative of the model mismatch can directly affect the filter performance." | §3.1, PDF p.12 / p.157 | 用数据补模型缺口时，数据是否覆盖真实失配决定成败——与 sim-to-real 的覆盖问题相同。 |
| F7, L15 | "Although handling simultaneous faults is straightforward with a bank of filters, it is generally more challenging in the directional residual method. On the other hand, a bank of filters imposes stricter requirements on the system structure." | §4, PDF p.17 / p.162 | 同时多故障：滤波器组好处理但对系统结构（传感器数量等）要求高；方向残差法要求低但多故障难。 |
| F7 | "The existence of a solution to the bank of filters is linked to the left invertibility of the fault subsystem, i.e., the system from f to y (6, 50)." | §4, PDF p.17 / p.162 | 能不能把每个故障分开，取决于"从故障到测量"这条通道是否可逆；直观上测量通道数要不少于要区分的故障数。 |
| F3, L14 | "a drawback of this approach is that the computational complexity of the filters, in both design and implementation, increases significantly as the system dimension and the number of modes increase." | §4.2.1, PDF p.18 / p.163 | 故障模式一多、系统一大，滤波器组的计算量显著上升。 |
| F4 | "data-driven fault isolation for general fault matrices remains a relatively underresearched area." | §4.3, PDF p.19 / p.164 | 只靠数据去区分"任意形式"的故障仍研究很少。 |
| F10 | "faults in non-minimum-phase systems can only be estimated accurately with very long delays." | §5.1, PDF p.22 / p.167 | 某些系统结构决定了故障只能"很晚才估准"——诊断延迟有时是物理上的下限，不是算法不够好。 |
| F10, L15 | "it is not possible to separate the individual contributions from the additive and multiplicative components" | §5.3, PDF p.23 / p.168 | 不加额外假设时，"偏置型故障"和"效率下降型故障"在测量上可能分不开。 |
| F9, L10 | "For linear systems with perfect model information, the performance of additive fault estimation does not depend on the input. This is not the case in the presence of model uncertainties or multiplicative faults." | §5.4, PDF p.24 / p.169 | 一旦模型不准或故障是乘性的，"给什么输入"会影响诊断好坏——这是主动诊断的理由。 |
| F10, F3 | "lower-magnitude faults (e.g., milliradian-level tilts) evading reliable detection." | §6.3, PDF p.28 / p.173 | 实机里小幅故障会逃过检测：存在一个可检测幅度下限。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F9 | "While most existing work has focused on passive fault diagnosis, where the system is monitored without intervention, a promising yet underexplored direction is active fault diagnosis." | §1.2, PDF p.4 / p.149 | 主动诊断（主动施加探测输入）是有前景但研究不足的方向。 |
| F9 | "Active strategies are particularly valuable in low signal-to-noise ratio settings (25) or when fault effects on measurements closely resemble those caused by normal disturbances (26)." | §1.2, PDF p.4 / p.149 | 当故障信号小、或故障看起来像正常扰动时，主动诊断最有用。 |
| F9, L14 | "A formidable challenge in active design is the inherent nonconvexity of the resulting optimization problems." | Future Issues 1, PDF p.28 / p.173 | 设计最优探测输入的优化问题非凸、难算。 |
| F3/F7, L2 | "Robust fault diagnosis often leads to conservative designs. Promising directions to alleviate this conservatism include game-theoretic and distributionally robust optimization approaches." | Future Issues 2, PDF p.29 / p.174 | 鲁棒诊断偏保守；建议用博弈论与分布鲁棒优化降低保守性。 |
| F4, L4 | "performance characterization of direct approaches under noisy conditions is still missing. Furthermore, access to fault-free data is often a prerequisite in these approaches, which may not be available in certain applications." | Future Issues 3, PDF p.29 / p.174 | 直接数据驱动诊断在噪声下的性能没有刻画；且往往要求先有"干净无故障"数据。 |
| F3/F4, M2 | "integrates available model information with fault-free data obtained from the real system (24), a high-fidelity simulator (21), or a digital twin (113)." | §3.1, PDF p.12 / p.157 | （已有方法，作者重点推荐）模型 + 仿真器/数字孪生数据的半监督鲁棒化。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：检索 "legged" "quadruped" "walking" "hexapod" "locomotion" "humanoid" "biped"，计数均为 0。机器人只出现在 §6.3 的 SCARA 晶圆搬运机械臂例子；"vehicle" 只指 §6.2 自动驾驶汽车。
- 想法 1｜先做可隔离性分析再学诊断：用秩条件/左可逆性判断"在现有传感器下，哪些故障组合原理上分得开"（§4）→ 解决"策略对坏了什么自信地估错"时，先区分是算法问题还是信息不足 → 搬到学习型足式需要：一个（局部线性化的）关节-本体模型，把各电机故障写成进入系统的方向（F 矩阵）；非线性/接触切换会使条件只在局部成立 → 对应 L10a 自信地估错、L15 复合故障。
- 想法 2｜主动诊断（设计探测动作）：当故障效应"closely resemble"正常扰动时，主动注入激励让不同故障模式分开（§1.2、§4.2.2、§5.4）→ 解决被动观测下分不清"地形扰动"与"电机效率下降"的问题 → 足式需要：可以安全施加的小幅探测动作（不能破坏平衡）、多模型或乘性故障描述；输入设计非凸，可能要近似 → 对应 L10a、L15、M11F。
- 想法 3｜用仿真器/数字孪生数据鲁棒化诊断器，并用场景法给"对未见情形"的统计保证（§3.1）→ 解决模型失配导致的误报 → 足式前提：线性名义模型 + 有代表性的无故障轨迹（仿真里很便宜）；性能取决于数据覆盖 → 对应 L10、L5、L6。
- 想法 4｜乘性 vs 加性故障分开估计（§5.3）：执行器效率下降（乘性）与力矩偏置（加性）在测量上可能不可分，需要额外假设或激励 → 提醒足式故障估计/潜变量设计应区分这两类，并检查是否可辨 → 对应 L15、M12W（轮电机效率下降 vs 轮地打滑）。
- 想法 5｜报告 FAR/MAR 与"可检测幅度下限"、诊断延迟（§3.1、§6.2 的 0.15 s、§6.3）作为评测指标 → 对应 L6 评测、L12a 轮足鲁棒评测。

## 7. 可信度标注
- 全部引文来自 R_sheikhi2026.txt（TU Delft 库最终出版版本，pdftotext 阅读顺序）；PDF 页从机构库封面算起，期刊页由页眉核对（PDF 页 = 期刊页 − 145）。含特殊符号（≥、≠、μ、度数等）的句子未引用。
- 代表论文取自参考文献表，题目、期刊、卷号按表抄录；年份按表（其中部分年份与卷号不一致，如 Massoumnia 等标 2002 年但卷号为 1989 年左右的 34(3)，以表为准未改）。参考文献 24 只在正文中被确认为 van der Ploeg et al. 2025 TCST。
- 这是一篇偏理论、偏线性系统的综述，作者团队自引比例高（Mohajerin Esfahani 组的鲁棒化、乘性故障、数据驱动隔离）；"可扩展、凸"的结论主要指线性滤波器设计。
- 不涉及控制重构与学习型策略，故 F1/F2/F5/F6/F8 未出现。
