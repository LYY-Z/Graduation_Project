# 2016｜Diagnosis and Fault-Tolerant Control（第 3 版，教科书）
- 作者与单位：Mogens Blanke（丹麦技术大学 DTU）、Michel Kinnaert（布鲁塞尔自由大学 ULB）、Jan Lunze（波鸿鲁尔大学）、Marcel Staroswiecki（里尔大学 Polytech Lille）。单位来自 PDF 4。
- 出处与状态：正式出版的教科书，Springer，**Third Edition**（PDF 1、3 页封面写 "Third Edition"；PDF 4 版权页 "© Springer-Verlag Berlin Heidelberg 2003, 2006, 2016"，ISBN 978-3-662-47942-1，DOI 10.1007/978-3-662-47943-8）。所以文件名年份 2016 正确，不改名。前两版是 2003、2006。
- 链接：https://doi.org/10.1007/978-3-662-47943-8
- 全文获取：已有全书 PDF（701 页，pdftotext 提取）。**页码写法**：[PDF 页｜书页]。书页 = 书里印的页码。书里印刷页码和 PDF 页的差值随章节变化（第 1 章差 19，第 4/5 章差约 15，第 8 章差 13，第 9 章差 12，附录差 8），推测是 PDF 删掉了章间空白页；书页是我从每页页眉/页脚读出来的。
- 覆盖范围：容错控制（FTC，fault-tolerant control：部件出故障后系统仍能完成任务）的**系统性教科书**，面向过程工业/航空/船舶。全书：Ch.1-2 引言与两个贯穿例子（单水箱、船舶），Ch.3-5 模型与结构分析，Ch.6-10 连续系统（诊断、可恢复性、故障适应与重构、分布式），Ch.11-12 离散事件系统（PDF 52 的全书导读）。**不涉及任何机器人运动、足式、强化学习**。
- 本卡读法：精读 Ch.1（PDF 20-54）、Ch.8（PDF 356-400）、Ch.9 的 9.1、9.2（虚拟执行器）、9.3 的延迟结论、9.5（PDF 401-478 的相关段）；Ch.4 读 4.1-4.3、4.5、4.7；Ch.5 读 5.1、5.4 的冗余度定义、5.6（可诊断/可隔离）、5.7.5、5.8；其余章节（Ch.2-3、6-7、10-12 及 Ch.9 的 9.4 H∞ 设计、Ch.5 的匹配算法细节）**未读**。另读了附录 D 术语表（PDF 669-673｜书 661-665）。

## 1. 这本书怎么给方法分类（含 FTC 结构、核心定义）
### 1.1 书自己的结构（章号）
- Part I 模型与结构分析（Ch.3-5）：Ch.4 按"部件与架构"做故障传播分析；Ch.5 按"结构图"做可诊断/可隔离/可重构分析。→ F7。
- Part II 连续变量系统（Ch.6-10）：Ch.6-7 诊断（残差、阈值，未读）→ F3；Ch.8 可重构性分析（本卡重点）→ F7、F5；Ch.9 故障适应与重构方法（模型匹配、虚拟传感器/执行器、轨迹跟踪、H∞、切换瞬态）→ F5、F8；Ch.10 分布式。
- 书里的方法几乎都要求**有数学模型**（线性状态空间、LQ 为主），不含数据驱动/学习型诊断（Ch.1 只在文献综述里提到别的专著讲神经网络，PDF 53｜书 34）。→ F4、F6 本书不覆盖。

### 1.2 FTC 的总结构（Ch.1 §1.3.1，图 1.6）
白话：在普通反馈控制器上面再加一层**监督层**，里面有两块——诊断块、重设计块。诊断块判断"出了什么故障"，重设计块据此改控制器；如果改不出来，就"改目标"（例如安全停机）。
- 总定义：[PDF 29｜书 10] "The diagnostic block uses the measured input and output signals and tests their consistency with the plant model." 以及 "The redesign block uses the fault information and adjusts the controller to the faulty situation."
- 两步法：[PDF 21｜书 2] "Fault diagnosis: The existence of faults has to be detected and the faults have to be identified." / "Control redesign: The controller has to be adapted to the faulty situation so that the overall system continues to satisfy its goal."
- 图中有"能否恢复？"判断块（Recoverable fault?），不能恢复就走"目标重配置"（Objective reconfiguration）。[PDF 30｜书 11 图 1.6]
- 诊断结果是理想化的：[PDF 30｜书 11] "This reflects an idealised situation, because in many applications disturbances or model uncertainties bring about uncertainties of the diagnostic results" ——实际得到的是"候选故障集合"，不是唯一的 f。→ L10a。

### 1.3 被动 vs 主动；故障适应 vs 重构（容易混，必须分清）
| 概念 | 书里的定义（原文） | 页 |
|---|---|---|
| 被动 FTC | "A fault-tolerant system where faults are not explicitly detected and accommodated, but the controller is designed to be insensitive to a certain restricted set of faults." | 附录 D，PDF 672｜书 664 |
| 主动 FTC | "A fault-tolerant system where faults are explicitly detected and accommodated." | 附录 D，PDF 669｜书 661 |
| 被动的代价 | "This is a very particular situation, which is fulfilled, in general, only for objectives associated with very low levels of performances (this is a so-called conservative approach)." | §8.1.3，PDF 361｜书 348 |
| 主动的好处 | "has its own specific solution, thus allowing for much more demanding objectives." | §8.1.3，PDF 361｜书 348 |
| 故障适应 accommodation | "Fault accommodation means to adapt the controller parameters to the dynamical properties of the faulty plant." 即：控制器用的输入输出信号不变，只改参数。 | §1.3.3，PDF 38｜书 19 |
| 重构 reconfiguration | "If fault accommodation is impossible, the complete control loop has to be reconfigured. Reconfiguration includes the selection of a new control configuration where alternative input and output signals are used." | §1.3.3，PDF 39｜书 20 |
| 两者的区别判据 | "Fault accommodation and reconfiguration are distinguished according to whether the I/O signals between the controller and the plant are changed." | §8.1.5，PDF 363｜书 350 |
- 鲁棒控制/自适应控制被书归为"不够用"的老办法：[PDF 31｜书 12] "robust controllers exist only for a restricted class of changes of the plant behaviour that may be caused by faults." 以及 "However, the theory of adaptive control shows that this principle is particularly efficient only for plants that are described by linear models with slowly varying parameters."
- 故障 ≠ 扰动/模型不确定：[PDF 25｜书 6] "disturbances and model uncertainties are always present, while faults may be present or not."（扰动和模型误差永远存在，故障是"有时有"。）

### 1.4 核心形式定义
**(a) 可检测、可隔离、可诊断（Ch.1 行为法 + Ch.5 结构法）**
- 一致性诊断原理：把测得的"输入-输出对 (U,Y)"和各个故障下"系统可能产生的输入输出集合 B_f"比较。(U,Y) 不在无故障集合 B_0 里 → 检测到故障；(U,Y) 落在 B_f 里 → f 是"候选故障"。（PDF 34｜书 15）
- 可检测的反面（白话：故障让系统换了个行为，但新行为落在了正常行为集合里，就看不出来）：[PDF 33｜书 14] "However, if the faulty system produces the I/O pair represented by point B in Fig.1.3, no inconsistency occurs in spite of the fault. Hence, the fault is not detectable."
- 不可隔离是系统的毛病，不是诊断算法的毛病：[PDF 34｜书 15] "Hence, the ambiguity of the diagnostic result is caused by the system and not by the diagnoser, because the system generates the same information for both faults."
- 所以可诊断性是系统性质：[PDF 34｜书 15] "The question of whether or not a certain fault can be detected concerns the diagnosability or fault detectability of the system"；[PDF 35｜书 16] "With a given measurement configuration, not all faults can be distinguished."
- 检测只要正常模型，隔离/辨识必须有故障模型：[PDF 35｜书 16] "Fault detection is possible without any information about the behaviour of the faulty plant." / "Without information about the faults and about the way in which the faults affect the system, no fault isolation and identification is possible."
- 结构法（Ch.5）：把模型看成一组"约束"（方程），故障=某条约束被违反。"多出来的约束"叫解析冗余关系（ARR），可造残差。[PDF 189｜书 174] "Analytical redundancy occurs and analytical redundancy relations become available when there are constraints that are not needed to match the unknown variables in a system."
- 结构可监测子系统（Def 5.9）：[PDF 192｜书 177] "The structurally diagnosable (monitorable) part of the system is the subset of the constraints for which there exists ARRs that are structurally sensitive to their change."
- 结构可检测（Lemma 5.1）：[PDF 197｜书 182] "A violation of a constraint c is structurally detectable if and only if it has a non-zero Boolean signature in some residual r"。
- 结构可隔离（Lemma 5.2）：[PDF 197｜书 182] "A violation of a constraint ci is structurally isolable if and only if it has a unique signature in the residual vector, i.e. column mi of M is independent of all other columns in M"。白话：每个故障对"哪几个残差会响"的指纹必须互不相同（签名矩阵 M 的列互相区分）。
- 主动隔离（Lemma 5.3）：被动法只能"检测到但分不开"的一组故障，可以**给控制输入加扰动**再分。[PDF 208｜书 193] "Active structural isolation is possible if and only if both a structural condition and a quantitative condition are true." 结构条件：残差里含至少一个控制输入；数量条件：输入到残差（或输出）的传递对不同故障的影响不同。→ F9。
- 书的设计建议：结构分析能反推"加什么传感器能让部件从不可诊断变可诊断"：[PDF 221｜书 206] "it can also suggest which sensors should be implemented so as to change the status of system components from undiagnosable to diagnosable."
- 控制器会"遮住"故障：[PDF 28｜书 9] "In this case, the controller "hides" the effect of faults, which is not its intended purpose and makes the fault diagnostic task more difficult."

**(b) 可恢复性 recoverability 与可重构性 reconfigurability**
- 可恢复（Ch.1）：[PDF 29｜书 10] "If such a solution exists, the fault is said to be recoverable, otherwise it is non-recoverable."
- 关键观点——这是**被控对象（含故障）的性质**，不是控制器的：[PDF 38｜书 19] "Hence, the question whether a fault-tolerant controller exists is not a property of the controller or the control redesign method, but a property of the plant subject to faults."
- 可重构性：[PDF 40｜书 21] "the possibility of finding a new controller that satisfies the control aims for the faulty system is a property of the plant, which is called here reconfigurability. Conditions for the reconfigurability are given in terms of the plant model."
- 术语表（附录 D）：Reconfigurability = [PDF 672｜书 664] "The possibility to recover a fault by using the reconfiguration strategy: switching off the faulty components, and changing the control law so as to achieve the specified objective by using only the healthy components."；Recoverability = [PDF 673｜书 665] "Possibility ot accommodate the fault or to reconfigure the system if fault occurs."（"ot" 为原书笔误）
- 正式定义（Ch.8，LQ 设定）：Def 8.1 允许性 admissibility = 故障后的最优代价 ≤ 某个预设倍数 × 正常代价；Def 8.2：[PDF 371｜书 358] "if the accommodation or the reconfiguration problem has an admissible solution (equivalently, fault IF occurring at time tf is said to be recoverable)." 其中三种常用的"倍数"选法：只要可控即可；代价有绝对上界；代价退化比有上界。

**(c) 三种冗余**
| 类型 | 书里的说法 | 页 |
|---|---|---|
| 硬件（物理）冗余 | "Use of more than one independent instrument to accomplish a given function." 例：飞机关键部件三重备份。书认为只适合安全关键系统，太贵。 | PDF 672｜书 664；PDF 22｜书 3 |
| 解析冗余 | "Use of two or more, but not necessarily identical ways to determine a variable where one way uses a mathematical process model in analytical form."（PDF 669｜书 661）"Model-based fault-tolerant control is a cheaper way to enhance the dependability of systems than traditional methods based on physical redundancy."（PDF 22｜书 3） | 同左 |
| 功能冗余（异类执行器互相顶替） | **书里没有这个词**（全书 "functional redundan*" 命中 0）。最近的概念：Ch.4 的"服务版本"——同一服务可由不同资源组合提供；"the severity of the failure of a given resource with respect to the service can be evaluated by counting the number of versions which still are available after the failure has occurred."（PDF 127｜书 112）；Ch.9 例 9.1/9.3：两个水阀并联，故障时换另一个，两阀"效率不同"（PDF 408-409、431）。 | 见左 |
- 重构需要的冗余不一定是全套备份：[PDF 42｜书 23] "redundant sensors or actuators are necessary for control reconfiguration. However, this does not mean that all sensors or actuators have to be implemented in duplicate."
- 结构冗余度（Def 5.7，PDF 168｜书 153）：过约束部分的约束数减去其变量数，量"多出几条可用来检查的方程"。
- 冗余的量化（Ch.8 §8.6，PDF 390-391｜书 377-378）：强冗余度 k_strong = "最少丢几个执行器就会变成不可恢复"；弱冗余度 k_weak："the largest set of actuators whose loss can be tolerated from the current configuration"（最多能丢几个）；coverage = 可恢复配置数/总配置数。例 8.9：[PDF 394｜书 381] "meaning that the system operation can go on in the single failure case, whatever the failed actuator (the system is said to be fail-operational with respect to the first fault)"。

### 1.5 什么条件下"剩下的执行器能补偿故障执行器"（本卡重点，只限书里的线性模型结论）
设故障后只剩健康执行器集合 I_N（"重构策略"= 关掉坏的，只用好的）。书里的条件按严格程度排：
1. **能控是底线**：[PDF 370｜书 357] "it is obviously necessary that the system (8.7) or (8.9) is still controllable"；若不管代价：[PDF 370｜书 357] "is fault tolerant with respect to the situation IF occurring at time tf if and only if system (8.8)--when accommodation is used--or (8.9)--when reconfiguration is concerned--is controllable."（用 (A,B_f) 的能控性判定；白话：剩下的执行器还能把每个状态推到任意位置。）[PDF 371｜书 358] "any fault such that the system remains controllable is recoverable"（对应"不计代价"的选法）。
2. **加代价限制才叫"允许"**：还要最优代价不超过正常最优代价的 γ 倍（Def 8.1；例 8.3 的 4 执行器 7 状态系统中，10 种丢法能控，但只有 6 种满足能量上限，PDF 377｜书 364）。书强调：[PDF 367｜书 354] "It is shown that fault tolerance can only be achieved if admissible (rather than optimal) solutions exist."
3. **配置格（lattice）结构**：所有"剩余执行器子集"组成一个格，可恢复的集合有单调性：[PDF 379｜书 366] "Note that any subset of a non-recoverable configuration is non-recoverable, while any superset of a recoverable configuration is recoverable." 因此只要找出"最小可恢复配置"和"临界执行器子集"即可（Def 8.5-8.6，PDF 379）。同时丢几个也一并处理——但假设各执行器故障互相独立（式 8.32，PDF 391）。
4. **精确模型匹配（Ch.9 §9.1.4）**：想让故障后闭环行为和正常时一模一样，要求剩余执行器能产生原来的"推力方向"：矩阵 B_f（坏执行器的列置零）的列空间要包含 B 的列空间，等价写法 rank B_f = rank [B_f B]（PDF 407｜书 395，Lemma 9.2；PDF 提取把包含号弄乱了，这里按文中给的等价秩条件复述）。原文提示："Equation(9.7) cannot be satisfied unless B and B f have the same image (like in the case of a redundant actuator)."（PDF 404｜书 392）。重新分配公式 N = B_f⁺B（伪逆）：把原控制指令乘 N 再发给剩余执行器。
5. **这条"推力方向"条件很苛刻**——书自己给了反例（例 9.1，PDF 409｜书 397）：两阀并联、阀由积分电机驱动时，两个执行器作用在不同状态上，"Hence, there is no control input at all. The model-matching approach fails." 补救：不去匹配"力的作用点"，改匹配整个输入-输出行为（Markov 参数法，PDF 410-411｜书 398-399），可利用"内部耦合带来的冗余"。原文：[PDF 409｜书 397] "The failure of the model-matching approach lies in this idea and can be circumvented by extending the model-matching aim to the whole plant as described below."
6. **虚拟执行器（Ch.9 §9.2.4）**：不改控制器，在故障对象前面加一块"重构块"，让控制器以为还是原来的执行器：[PDF 415｜书 403] "because it acts like the faulty actuator but replaces the effect of this actuator by using the control input of the other actuators appropriately." 结论：对任意 M、N，重构后对象和正常对象的输入输出行为相同（Thm 9.3，PDF 425｜书 413：[PDF 425] "Hence, the virtual actuator yields a reconfigured plant that satisfies the fault-hiding goal for arbitrary matrices M and N."），闭环极点 = 正常闭环极点 ∪ 虚拟执行器极点 A−B_f M（Thm 9.4）；能否稳定取决于：[PDF 426｜书 414] "This corollary shows that the stabilisation goal can be satisfied by using the generalised virtual actuator as long as the faulty plant is stabilisable."（即 (A,B_f) 可镇定。）
   - 为什么不动原控制器：[PDF 414｜书 402] "The rationale for keeping the controller as before is given by the fact that the existing control law includes valuable implicit knowledge about the process and the possible performance of the closed-loop system."
   - 前提：[PDF 417｜书 405] "It is assumed that the faulty process is still controllable and observable. This assumption implies that a stabilising controller exists." 控制器可以任意甚至非线性（PDF 417），但**被控对象要有线性模型，且要知道 B_f**。强目标（输出完全一样）"only feasible in very special cases"（PDF 417）；弱目标=稳态一致+动态差不多。
7. **不可恢复的例子**：[PDF 38｜书 19] 不稳定模态因故障变得不可控/不可观 → 没有控制器能镇定 → 只能改目标（如安全停机）。目标改变本身见 §8.1.6（PDF 363-364）与 Ch.4（用不同"使用模式"，书承认 "very important role to human operators"，PDF 129｜书 114）。
8. **只做"检测+隔离"也行（重构策略的好处）**：[PDF 375｜书 362] "the solution can be switched on-line as soon as the FDI has provided the current subset of faulty actuators (this needs only fault detection and isolation)." 且 "neither is it needed to assume that the faulty actuators be described by a linear model ... nor is it needed to identify this model."——不需要估计故障执行器到底怎么坏的，因为直接"关掉"。代价：不再使用残余能力。

## 2. 方法族与代表内容（本书自己的方法，非引文献）
| 领域方法族 id | 书里的说法 | 代表内容（书内位置） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| F2 主动 FTC 总结构 | 诊断块+重设计块+监督层（图 1.6、8.1） | Ch.1 §1.3.1；Ch.8 §8.2 | 教科书框架，给出严格定义 | 有模型；诊断结果被认为可用 |
| F7 可诊断/可隔离/可重构分析 | 行为法定义；结构法给充要条件；LQ 下的可重构格 | Ch.1、Ch.5 §5.6、Ch.8 §8.3-8.6 | 理论完备（线性/结构层面） | 结构分析对"几乎所有"同结构系统成立（PDF 220｜书 205）；LQ 部分要线性模型 |
| F5 重构：模型匹配/伪逆 | 用伪逆把原指令重分配给剩余执行器 | Ch.9 §9.1 | 经典，反例已给 | 线性；B_f 已知；推力方向条件 |
| F5 重构：虚拟执行器 | 在故障对象前加重构块，控制器不变 | Ch.9 §9.2.4 | 有定理，作者另引实验（实验室液位/电导/直升机/燃料电池，见文献注 PDF 477｜书 465） | 线性对象，(A,B_f) 可镇定，B_f 已知 |
| F5 控制器库（被动-主动 PACT） | 每个"最小可恢复配置"配一个可靠控制律，覆盖其前驱 | Ch.8 §8.5.2 | 有可靠控制定理（Thm 8.1） | LQ；R 为对角阵 |
| F8 FDI 延迟对重构的影响 | 渐进式适应（anytime Newton 迭代）、控制器切换防冲击 | Ch.9 §9.3、9.5 | 有算例，无一般定理 | LQ；延迟已知 |
| F9 主动隔离 | 加扰动输入区分"成组可检测"的故障 | Ch.5 Lemma 5.3-5.4 | 只在结构层面给条件 | 残差/输出里含控制输入 |
| F10 故障估计 | 适应策略需要估计 B_f；重构策略不需要 | Ch.8 §8.1.4、8.3.4 | 书只说明需求，方法在 Ch.6-7（未读） | 线性执行器模型 |
| A4/A9（控制分配/功能冗余）的近亲 | 伪逆重分配、虚拟执行器、服务版本 | Ch.9 §9.1-9.2；Ch.4 §4.7 | 书中不叫"控制分配"（该词命中仅为"任务分配"） | 线性 |
| N4-S4 回退/安全停机 | 监督层决定目标重配置；安全系统与 FTC 分区工作 | Ch.1 §1.2.2（图 1.5）；Ch.8 §8.1.6 | 原则层面 | — |

## 3. 局限与开放问题（作者原文）
本书没有专门的"局限"章，下面是作者在正文里承认的限制：
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F7, L5, L3 | "no method can guarantee a complete description of all possible faults of a system. Hence, 100%-fault tolerance is impossible." | §1.3.4，PDF 42｜书 23 | 永远有想不到的故障，不可能百分之百容错。 |
| F2, F8, L6 | "Fault accommodation and control reconfiguration is a recently started subject of research." | §1.3.3，PDF 41｜书 22 | 重构/适应本身还是新方向。 |
| L6 | "Fault-tolerance evaluation is a research field still to be developed" 以及 "there are only a few approaches to the evaluation of the efficiency of fault-tolerance strategies." | §1.5，PDF 51｜书 32 | 诊断有成熟指标，容错效果怎么评价还没有统一办法。书里只给"冗余度、覆盖率、成功概率"等初步度量（Ch.8 §8.6）。 |
| L9, L5 | "fault-tolerant control methods cannot be sufficiently tested in operation (in contrast to control methods for the nominal system), because under practical circumstances it is usually impossible to provoke faults in the plant in order to test the reaction of the control system." | §1.3.4，PDF 42｜书 23 | 实机很难为测试而故意制造故障，所以书强调要靠可证明的分析。 |
| F8 | "there is no single, systematic way to design a control system with reconfiguration as depicted. Most research work deal either with diagnosis or controller reconfiguration, but not both." | §8.2，PDF 365｜书 352 | 诊断和重构常被分开研究，缺一体化设计。 |
| F5, L15 | "This approach, however, presupposes that for each fault a reasonable controller has been designed before the plant is put into operation. From a practical point of view, this is not reasonable if a considerable number of faults has to be taken into account." | §8.2，PDF 365｜书 352 | 预先为每种故障设计控制器（控制器库）在故障种类多时不现实。 |
| F7, L15 | "It will be demonstrated that this strong goal is only feasible in very special cases." | §9.2.2，PDF 417｜书 405 | 故障后完全复原原闭环行为只在特殊情况可行。 |
| F7 | "Structural analysis cannot help in defining fault accommodation strategies, because these strategies are aimed at investigating the means of achieving the system objectives, in spite of faults, without changing its structure." | §5.8，PDF 221｜书 206 | 结构分析适合重构，不适合"不改结构、只改参数"的适应。 |
| F7 | "is a serious obstacle to a pure Boolean analysis of fault propagation." | §4.5.1，PDF 110｜书 95 | 布尔式的故障传播分析处理不了闭环反馈；"The non-existence of a logical model for a closed loop is not equivalent to instability in the continuous model representation."（PDF 110） |
| F7 | "Which of the two happens depends on the dynamical properties of the control loop and this question is outside the scope of the FPA analysis." | §4.5.3，PDF 112｜书 97 | 闭环会放大还是削弱故障影响，故障传播分析回答不了。 |
| F2, M11F | "thus leaving a very important role to human operators in fault situations." | §4.7.3，PDF 129｜书 114 | 故障后改什么目标，只能部分自动化。 |
| F1, F5 | "However, the theory of adaptive control shows that this principle is particularly efficient only for plants that are described by linear models with slowly varying parameters." | §1.3.1，PDF 31｜书 12 | 自适应控制不适合故障常见的"突变+非线性"。 |
- 书的前提也写明：Ch.4 故障严重度评估假设单故障：[PDF 112｜书 97] "This has as prerequisite that a single-fault assumption is sufficient for the analysis."；Ch.8 的格分析概率度量假设各执行器故障相互独立（式 8.32，PDF 391）。

## 4. 作者点名的未来方向
**未见专门的"未来工作/展望"章节**。查过的位置：Ch.1 §1.5（PDF 50-52｜书 31-33）、各章 Bibliographical Notes（Ch.1 PDF 53-54、Ch.4 PDF 132、Ch.5、Ch.8 PDF 399、Ch.9 PDF 477-478）、全书检索 "future research / open problem / remains open"（命中 0 或与此无关）。能算"方向"的只有：
| 节点 | 原文 | 位置 | 白话 |
|---|---|---|---|
| L6 | "Fault-tolerance evaluation is a research field still to be developed" | PDF 51｜书 32 | 容错评价指标是待发展方向。 |
| F8 | 书的做法：Ch.9 §9.5.2 用"渐进适应"缩短诊断延迟的影响："Design an algorithm that computes a sequence of controls that will eventually converge to uf and will stabilise the system as soon as possible." | PDF 470｜书 458 | 让控制器边收敛边用，是书给的缓解办法，而非"未来方向"。 |

## 5. 与上一篇相比
由主编者补。（可参照同卡族 N1_2020_abbaspour_aftc：Abbaspour 综述是诊断为主的入门综述；本书是重构/可恢复性有定义有定理的教科书。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本书内容）
**足式提及**：全书检索 legged / quadruped / hexapod / biped / humanoid / walking / gait / locomotion / rover 全部 **0 次**；"robot" 5 次（作者简介 PDF 18、工业机器人举例 PDF 20、多智能体"teams of robots" PDF 479、离散事件"robot gripper" PDF 532），没有一处讲机器人运动。"wheel" 6 次，仅在 Ch.5 练习 5.6 的 ABS 试验台（PDF 225）。以下全是"思路迁移候选"，**不声称足式领域是否已做**。
- **想法 A（T10 可诊断性/可隔离性）**：书的做法 = 把模型看成一组约束，故障 = 约束被违反；用"故障签名矩阵 M"检查哪些故障"列不同"，相同的列就是分不开的（Lemma 5.1/5.2，PDF 197）；分不开是**系统+传感器配置**的性质（PDF 34、35），换更好的诊断算法也没用。→ 用来回答"只靠本体感知（关节角/力矩、IMU）能否把'某关节失效'和'地面摩擦变了'区分开"：先写出"每种故障/环境变化会让哪些可测量关系（例如轮速与机身速度的一致性、力矩-加速度关系）被破坏"，看签名是否可区分；区分不了的组合属于"成组可隔离"，需要**主动动作**才能分开（Lemma 5.3：给输入加扰动；条件是残差中含控制输入、且传递对不同故障不同）。前提：要有每个子系统的（近似）约束方程，结构法不需要精确参数但需要知道"哪个变量出现在哪条方程里"；学习策略若是黑箱，需要先写出物理约束集。→ 主树 L10a、L6、F9/T9。
  - 提醒：[PDF 28｜书 9] 控制器会"hides"故障影响，让诊断更难——鲁棒的学习策略可能把摩擦变化和轻度故障都吸收掉，使本体感知里的症状变小；做可隔离性分析时应在**闭环**里看信号，而不是开环动力学。
- **想法 B（T5 可补偿性先验分析）**：书给的"能不能补偿"是**事先可算**的性质：能控性/可镇定性（PDF 370、426）+ 性能允许线（代价倍数，Def 8.1）+ 配置格里的最小可恢复配置（PDF 379）。→ 搬到轮足：把每个执行器（髋/膝/轮电机）的失效当作"剩余执行器子集"，用线性化模型（或可达力/力矩集）逐一检查 (A,B_f) 是否仍可镇定、代价是否在允许线内，得到一张"哪些丢法一定补偿不了"的表，用于选故障训练集、判定评测里"本就不可恢复"的故障，避免把物理上不可能的情形算成策略失败。前提：线性化模型；足式的接触切换/混合动力学超出书的线性设定，需要在每个步态相位分别算，或改用可达集（A5）。→ L12a、L6、M12W。
- **想法 C（T3 / T7 控制分配式重构，功能冗余）**：虚拟执行器/伪逆 N = B_f⁺B 的思想 = **上层指令不变，只改"指令→剩余执行器"的映射**（PDF 407、415）；并且书明确说原因是"existing control law includes valuable implicit knowledge"（PDF 414），这对应**不重训策略，只在其输出端加重构层**。书也警告：重分配只在剩余执行器能产生同样的"力方向"时精确成立，否则要匹配整个输入输出行为（PDF 409-411）。→ 轮顶腿/腿顶轮的"异类顶替"正好落在书说的苛刻情形（执行器作用于不同状态、效率不同，例 9.1），所以用它判断"哪些顶替可行"。前提：线性化的 B 矩阵、已知（或估计出的）B_f；书的方法不处理接触/摩擦非线性；输入饱和只出现在 Ch.8 的问题定义（PDF 357、360）和 Ch.9 切换瞬态的抗饱和（PDF 468、478），没有"饱和/力矩上限下降时怎样重分配"的分析。→ M12W、M11F、T3、T7。
- **想法 D（T17 诊断错误/延迟对重构的影响）**：书把延迟写成设计量：时间窗 [t_f, t_r] 里"faulty system is controlled using the nominal control law"（PDF 41｜书 22），延迟三来源：检测隔离延迟、故障估计延迟、重设计延迟；并给出判据——故障是否可恢复**取决于延迟**（Remark 9.3，PDF 454；图 9.33，PDF 457｜书 445：延迟小时可恢复、大时不可恢复）。→ 评测协议可借：在训练/测试中按"延迟 d 秒"和"假警/漏警"系统扫描，画"可恢复率—延迟"曲线，并报告"能撑住的最大延迟"。前提：能量化"可用恢复时间"（离摔倒的时间）；书只处理线性 LQ 系统和固定延迟，未处理**误诊**（见 6b）。→ L10a、L6、M11F。
- **想法 E（T8 控制器库 + 被动-主动 PACT）**：[PDF 381｜书 368] "each minimal recoverable configuration is associated with its own control law (the active part of the strategy), and this control law recovers the set of all its predecessors (the passive part)." → 不必为每种故障组合各训一个策略：只为"最小可恢复配置"各训一个对其"更轻故障"都够用的策略，再用诊断来选；书还给了"最小库"化简算法（Alg 8.1，PDF 385）。前提：故障可按"丢掉哪些执行器"组织成格，且更轻故障=子集（单调）。→ L15、M12。

## 6b. 专项检索（全书文本 PDF 1-677，不含参考文献；"页数"指命中的 PDF 页数）
| 关键词组 | 命中 | 书里怎么说 |
|---|---|---|
| redundan* | 187 次/95 页 | 书的核心概念之一，见 §1.4(c)。"analytical redundancy" 75 次；"hardware/physical redundancy" 6 次（PDF 22、36、41、193、353）；**"functional redundancy" 0 次**；"over-actuat*" 仅 1 次（练习 8.1，PDF 395）。 |
| control allocation / reallocation / effectiveness matrix | allocation 3 次（均为"计算任务分配"，PDF 507、510、530）；"effectiveness" 无"效率矩阵"含义，只在 PDF 431 说 "the lower valve between the tanks has a higher effectiveness than the upper one" | **书中没有"控制分配"概念**；功能上最近的是伪逆重分配 N=B_f⁺B（PDF 407）和虚拟执行器。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator fault(ure) 63 次；"loss of efficiency" 1 次（Def 8.1 的"允许效率损失"，PDF 371）；"blocked/locked/stuck" 21 次 | 故障模型是"B 矩阵对应列置零"（完全失效）或"线性模型 ^B_i"（部分失效，PDF 372），例子是阀门"closed and blocked / open and blocked"（PDF 416）；"部分失效"也可建成可用输入集合变小：例 8.1 续，[PDF 360｜书 347] "the pump is faulty and can only deliver a fraction of its nominal maximum output flow"（饱和上限 umax 降低，对应力矩上限下降）。没有"效率下降 λ∈[0,1]"的连续参数化专节。 |
| wheel* / rover | wheel 6 次（只在 ABS 练习，PDF 225）；rover 0 | 不涉及轮式机器人。 |
| legged / quadruped / hexapod / walking / locomotion | 全部 0 | 未提及。 |
| diagnosab* / isolab* / detectab* / identifiab* | 60 / 65 / 127 / 15 次 | 核心内容，见 §1.4(a)；identifiab* 多在 Ch.7 参数辨识（未读）。 |
| recoverab* / reconfigurab* | 194 / 39 次 | 核心内容，见 §1.4(b)。 |
| false alarm | 37 次/20 页 | 多在诊断阈值/统计检验章（Ch.6-7，未读）；与重构的闭环影响相关的只有 PDF 365：[PDF 365｜书 352] "The selection of the controller to be used for the present working mode must be assumed to be achieved with some delay and possibly false alarms."（只作假设提出，未分析后果）。 |
| misdiagn* / mis-isolation / missed detection | misdiagn 0；"mis-isolation(s)" 与 "missed detection(s)" 各 2 次（PDF 51、493） | 只是诊断评价指标名单，**书中没有"误诊导致错误重构"的后果分析**：[PDF 51｜书 32] 评价指标列表（false alarm、missed detection、detection delays、mis-isolation），然后说 "there are only a few approaches to the evaluation of the efficiency of fault-tolerance strategies."。 |
| detection delay / diagnosis delay / accommodation delay | 33 次/22 页（约一半集中在 PDF 289-317，应是 Ch.7 的检测延迟统计，未读） | 与重构相关：Ch.1 PDF 41、Ch.8 PDF 380｜书 367、Ch.9 PDF 454、457、470、474；见 §1.5 第 7 条与想法 D。书的原话："The fault detection and isolation delay is unavoidable in active fault-tolerant control."（PDF 41｜书 22）；"If ta - tf is not small enough, although the new control law uf will recover the system stability and provide the best possible performance when applied, the system state may violate some physical limits or it may lead to a non-admissible value of the system cost."（PDF 470｜书 458）；Remark 9.3："the recoverability of a fault depends on the fault itself (for example faults that result in the loss of controllability of unstable systems are not recoverable), but also partly on the delay introduced by the diagnosis and accommodation processes"（PDF 454｜书 442）。缓解：渐进适应 "progressive accommodation practically rubs out the effect of the accommodation delay"（PDF 474｜书 462）。 |
| 诊断信息不完整时怎么办（§8.1.4，PDF 361-362｜书 348-349） | — | 三种情形：(1) 诊断给出故障影响估计→按估计设计（可能估计的模型满足而真实对象不满足）；(2) 给出估计的"集合"→转成鲁棒控制问题；(3) 只检测+隔离、无估计→只能用重构（关掉坏部件）。[PDF 362｜书 349] "The control engineer is faced with the problem of designing the control of a completely unknown system, which is not possible." 另有"检测到但隔离不了/没检测到"：[PDF 362｜书 349] "In the first case, the only possibility to keep mastering the system is to move to a fall back mode, while in the second case, any catastrophic behaviour is possible." |
| learning-based / reinforcement learning FTC | reinforcement learning 0；machine learning 0；neural network 1（PDF 53 文献综述）；data-driven 1（同处）；"learning" 2（PDF 362 一句"Obtaining knowledge about that system could be thought of, using e.g. learning approaches, but then an estimation of the fault impact could indeed be obtained, which would bring the problem back to case 2."；PDF 399 参考"adaptive or learning observers"） | 不涉及学习型 FTC。仅有的一句：未知故障影响可以用学习方法去估，但那就退回到"有估计"的情形 2。 |

## 7. 可信度标注
- 读的是第 3 版全书 PDF 的 pdftotext 原序文本（R_P09.txt），不是期刊/预印本。所有引文已用脚本在该文本里逐条核对，找到 PDF 页；书页取自该页页眉/页脚（偏差来源见上"全文获取"）。含数学符号的原文行（如 Def 8.1 的不等式、Lemma 9.2 的包含号）在提取文本里是乱码，我只引文字部分，数学条件按文中给的等价文字/秩条件复述，并已标注。
- 精读：Ch.1 全章、Ch.8 全章、Ch.9 的 9.1、9.2.1-9.2.4（含定理 9.3-9.5）、9.3 的延迟结论、9.5.2、附录 D 术语表；Ch.4 的 4.1-4.3 导言、4.5、4.7；Ch.5 的 5.1、5.4 冗余度定义、5.6 全节、5.7.5、5.8。略读/只用于检索：Ch.4 其余、Ch.5 匹配算法、Ch.9 的 9.4（H∞）、9.2.5-9.2.7 实验节。**未读**：Ch.2-3、6-7、10-12，所以"诊断阈值与误报"的统计细节、"辨识"等不作判断。
- 6b 的计数是对 R_P09.txt 的正则统计（PDF 1-640 计数，未含参考文献 PDF 678 起），带少量重复（页眉）；"redundan*" 等计数仅作量级参考。
- 书不含实机足式/轮足内容；第 6 节全是我（卡片作者）的迁移推演，已标明前提；本卡未判断足式领域是否已做过这些。
