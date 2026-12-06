# 邻近领域：别的领域怎么处理"动力学变了、执行器坏了、要兜底"，哪些能搬到学习型足式 / 轮足

日期：2026-12-06。输入：19 篇邻近领域综述的阅读卡（`cards/N*.CN.md`）、迁移核查 [`_neighbor_transfer_check.CN.md`](_neighbor_transfer_check.CN.md)、主树 [`03_final_tree.CN.md`](03_final_tree.CN.md)。综述清单与全文状态见 [`01_survey_list.CN.md`](01_survey_list.CN.md) 第四节。

## 0. 为什么要看邻近领域（一段话）

主链 10 篇综述都是"学习型机器人"圈子写的，对 D 枝（出事时兜底：故障、损伤、回退）几乎沉默，连 2026 年 ETH 的 *Science Robotics* 足式综述也一样（见 02 的 R9c）。但"动力学变了怎么还能控制住、执行器坏了怎么办、怎么兜底"这个**问题**，控制圈的容错控制、航空与车辆的控制分配、机器人的冗余与损伤恢复、安全 RL、不确定性 / OOD 已经研究了 10–30 年。我们的目的只有一个：找出**那边已经成熟、但还没被搬进学习型足式 / 轮足运动**的想法，并且诚实地判断它没被搬过来是"没人想到"还是"有原因搬不过来"。

**和我们最直接的连接点**：Go2-W 有 16 个执行器（12 个腿关节 + 4 个轮子），是**过驱动系统**（执行器比必须控制的自由度多）。我们已经观察到：单电机故障训练后，坏腿自己的轮子会顶替失效的大腿 / 膝电机，也就是策略自己学会了利用冗余。在控制圈，这正是"过驱动系统的容错控制分配"和车辆领域的"功能冗余"（用驱动 / 制动替代失效的转向）要解决的问题。髋失效、多故障、锁死关节、低摩擦仍弱；"判断哪里坏了"可能自信地估错。

## 1. 读法与可信度

- 每个领域选 2–4 篇综述（权威性、年份、能拿到全文），**全部读全文**；每篇一张卡，卡内英文引文逐字来自原文，已用 `tools/verify_quotes.py` 全部核对，并用页码脚本核对引文所在页（见 `00_method_and_log.CN.md` 日志第 27 条起）。
- 下面每个领域的小树：**蓝框 = 该领域的方法族**，标记是"它在原领域的成熟度"（✅ 原领域成熟 / 工业可用；🟡 原领域仍在研究）；**红框 = 该领域自己的局限**（🔴 原领域也未解决；⭐ 被综述点名为未来方向）。这与主树的颜色含义不同。
- 迁移表里的"是否已进入学习型足式 / 轮足"来自一次专门检索（arXiv API 45 条检索式 + WebSearch 13 次；未覆盖 IEEE Xplore 原生检索、Google Scholar、OpenReview、知网）。"检索未见"是有覆盖范围的结论，不是"不存在"。
- **事实与判断分开**：每张表的前几列是综述原文或检索事实；"我们的评价"一列是判断，单独标出。

## 2. 六个邻近领域的小树

### N1 容错控制与故障诊断（FTC / FDI）

读了：Abbaspour 等 2020（*Electronics*，主动容错综述，引用 212）、Khan 等 2025（*AI Review*，工业机器人容错，含 AI / RL 一节）、Sheikhi 等 2026（*Annu. Rev. CRAS*，故障诊断的几何解释与可计算算法，TU Delft）。没拿到：Zhang & Jiang 2008（领域锚点综述，引用 2737）、Jiang & Yu 2012（被动 vs 主动对比）、Blanke 等教材，见 [`TODO_for_student.CN.md`](TODO_for_student.CN.md)。

```mermaid
graph LR
    N1["N1 容错控制与故障诊断"]
    F1["F1 被动容错 对预设故障集鲁棒 ✅"]
    N1 --> F1
    F2["F2 主动容错 诊断 + 重构 ✅"]
    N1 --> F2
    F3["F3 模型基诊断 观测器 残差 ✅"]
    N1 --> F3
    F4["F4 数据驱动诊断 🟡"]
    N1 --> F4
    F5["F5 重构控制律 切换 自适应 滑模 ✅"]
    N1 --> F5
    F6["F6 RL 容错控制 多在仿真 🟡"]
    N1 --> F6
    F7["F7 可诊断性 可隔离性分析 ✅ 线性"]
    N1 --> F7
    F9["F9 主动诊断 设计探测输入 🟡 ⭐"]
    N1 --> F9
    F10["F10 故障估计与退化 🟡"]
    N1 --> F10
    F8["F8 诊断慢了或错了 闭环会怎样 🔴"]
    N1 -.-> F8
    N1L1["要准确模型 🔴"]
    N1 -.-> N1L1
    N1L2["多故障同时发生 🔴 ⭐"]
    N1 -.-> N1L2
    N1L3["训练时没定义的故障类型 🔴"]
    N1 -.-> N1L3
    N1L4["鲁棒与灵敏的取舍 🔴 ⭐"]
    N1 -.-> N1L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N1 br
    class F1 meth
    class F2 meth
    class F3 meth
    class F4 meth
    class F5 meth
    class F6 meth
    class F7 meth
    class F9 meth
    class F10 meth
    class F8 open
    class N1L1 open
    class N1L2 open
    class N1L3 open
    class N1L4 open
```

要点（原文均在卡片里）：
- 被动容错只对"specified fault/failure scenarios"有保证，并且为了照顾所有故障牺牲每种情形的性能（Abbaspour §3.1 p5）——与主树 L2"域随机化保守"是同一个取舍。
- 主动容错的成败"primarily dependent on their FDI unit in providing timely and accurate fault information"（Abbaspour §5 p16）；误报和估错"would even endanger the system stability"（§3.2 p6）。混合方案：先用被动控制器兜底，等诊断可靠再切换（§3.2.5 p8）。
- Khan 等 2025 讨论主动容错时**直接假设**"the fault is already identified"（§2.2 p6）。也就是说，诊断错了怎么办，连 2025 年的综述也绕开了。
- Sheikhi 等 2026：能否把故障一一区分，取决于"从故障到测量"的通道是否可逆（§4 p17）；不加额外假设时，"偏置型"和"效率下降型"故障在测量上分不开（§5.3 p23）；主动诊断"promising yet underexplored"（§1.2 p4），难点是优化非凸（Future Issues 1）。
- 三篇都**没有提到足式机器人**（足式词频均为 0）。

### N2 过驱动系统的控制分配（含容错分配）

读了：Blaha 等 2023（*Actuators*，TU Delft，航空最优控制分配综述）、Stolte 2021（arXiv 预印本，车辆执行器容错运动控制综述，功能冗余）、Milz & Looye 2026（arXiv，DLR，动态逆综述，受邀 *Prog. Aerosp. Sci.*，有控制分配与失效处理两节）。没拿到：Johansen & Fossen 2013（*Automatica*，引用 1212，领域锚点）。

```mermaid
graph LR
    N2["N2 控制分配 过驱动系统"]
    A1["A1 伪逆分配 ✅"]
    N2 --> A1
    A2["A2 约束优化分配 QP LP ✅"]
    N2 --> A2
    A3["A3 非线性 动态 增量分配 🟡"]
    N2 --> A3
    A4["A4 容错分配 故障只改分配层 ✅ 航空"]
    N2 --> A4
    A5["A5 可达力矩集 可行性分析 ✅"]
    N2 --> A5
    A6["A6 在线估计执行器效率 🟡"]
    N2 --> A6
    A7["A7 按优先级降级 🟡"]
    N2 --> A7
    A9["A9 功能冗余 异类执行器互替 🟡 车辆"]
    N2 --> A9
    A8["A8 学习型分配 综述未见"]
    N2 -.-> A8
    N2L1["接触摩擦下线性分配失效 🔴"]
    N2 -.-> N2L1
    N2L2["仍需先检测到故障 🔴"]
    N2 -.-> N2L2
    N2L3["时变退化少有人研究 🔴"]
    N2 -.-> N2L3
    N2L4["功能极限 统一测试框架 🔴 ⭐"]
    N2 -.-> N2L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N2 br
    class A1 meth
    class A2 meth
    class A3 meth
    class A4 meth
    class A5 meth
    class A6 meth
    class A7 meth
    class A9 meth
    class A8 open
    class N2L1 open
    class N2L2 open
    class N2L3 open
    class N2L4 open
```

要点：
- 分层思想：上层只算想要的力 / 力矩，下层分给执行器，上层不必知道执行器细节（Blaha §1）。执行器坏了只改下层（Milz §6.3.4："In case of detection, control allocation can be adapted"）。
- **前提**（对足式很关键）：伪逆等简单分配不考虑执行器上下限，"unable to exploit the full capabilities (the AMS)"（Blaha §4 p10）；带约束的最优分配在嵌入式芯片上执行器超过约 15 个就难实时（表 1 p9）；**依赖轮胎摩擦的道路车辆里"linear(ized) control allocation seems widely rejected"**（§3.5 p9），大滑移时"no inverse mapping exists"（§2.1 p3）。
- 车辆（Stolte）：驱动、制动、转向之间的**功能冗余**是容错的主要手段；用轮力差代替转向"influences the overall vehicle dynamics"（§V-D p10），顶替不是免费的。多数论文默认故障方式事先已知（§III p6），时变退化少有人研究；领域默认"单故障假设"，对自动驾驶可能不成立（§I p1）；建议研究"under which conditions a fault-tolerant control approach fails"，并比较"方法能保证的功能范围"和"应用需要的功能范围"（§VII p11）。
- Milz：即使是基于测量的增量式动态逆，也"necessary to know that the control device is inoperable"（§6.3.5 p35）——分配并没有省掉诊断。
- 三篇都**没有足式**内容（词频 0）。

### N3 冗余与损伤恢复（机器人）

读了：Chatzilygeroudis 等 2020（*T-RO*，少样本策略搜索综述，含 IT&E 损伤恢复；附 QD 综述 3 条原文）、Zhang 等 2017（*Robotics*，韧性机器人综述）、Quamar & Nasir 2024（arXiv 预印本，机械臂故障诊断与容错，质量一般）。没有找到 2026 年的 QD / 损伤恢复综述；唯一 2026 年的是 French 等 *RAS* 机械臂故障检测综述（开放获取但脚本 403，列入 TODO）。

```mermaid
graph LR
    N3["N3 冗余与损伤恢复"]
    R1["R1 冗余臂 锁死关节与自由摆动关节 ✅"]
    N3 --> R1
    R2["R2 容错步态 故障后重规划 ✅ 模型基"]
    N3 --> R2
    R3["R3 行为库 + 试错 IT&E QD 🟡"]
    N3 --> R3
    R4["R4 自建模 🟡"]
    N3 --> R4
    R5["R5 少样本策略搜索 模型基 RL 🟡"]
    N3 --> R5
    R6["R6 硬件冗余 模块化 🟡"]
    N3 --> R6
    R8["R8 韧性的定义与度量 🔴 ⭐"]
    N3 -.-> R8
    N3L1["行为库只覆盖平地直行 🔴"]
    N3 -.-> N3L1
    N3L2["先验遇到新情况会误导 🔴 ⭐"]
    N3 -.-> N3L2
    N3L3["贝叶斯优化扩不到高维策略 🔴"]
    N3 -.-> N3L3
    N3L4["真机试错代价高 🔴"]
    N3 -.-> N3L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N3 br
    class R1 meth
    class R2 meth
    class R3 meth
    class R4 meth
    class R5 meth
    class R6 meth
    class R8 open
    class N3L1 open
    class N3L2 open
    class N3L3 open
    class N3L4 open
```

要点：
- IT&E（Cully 2015）：离线生成约 1.5 万个步态的行为库，损伤后真机试十来次、用贝叶斯优化挑最好的，**不需要诊断哪里坏了**（Chatzilygeroudis §IV-B p8）。但行为库"focused on a repertoire of forward walking gaits for a hexapod robot on flat ground"（§VII-C p15）；"priors ... can also be misleading when a new task is encountered"（§VII-B p15）——这是"自信地估错"在少样本学习里的版本。
- Zhang 2017：锁死的主动关节可看作可调连杆，解锁（自由摆动）的关节可看作被动关节，两类要分开处理（§3.2.3 p9）；只会"换行为"的机器人只能应对"a certain type of damage"（§3.1 p6）；建议建立包含"识别时间 + 恢复时间与代价"的韧性度量（§5 p11）。
- Quamar 2024：多轴同时失效的容错控制直到近年才有"the first study"（§V-A p10）；文献重执行器、轻传感器故障（§IV p8）；RL 容错例子全在仿真。

### N4 安全 RL 与运行时保证

读了：García & Fernández 2015（*JMLR*，引用 2380）、Brunke 等 2022（*Annu. Rev. CRAS*，引用 1223）、Hsu 等 2024（*Annu. Rev. CRAS*，安全滤波器统一视角，引用 317）、Wang 等 2026（arXiv 预印本，HJ 可达性与 CBF 安全证书统一综述，作者来自主要安全滤波器课题组）。

```mermaid
graph LR
    N4["N4 安全 RL 与运行时保证"]
    S1["S1 约束 MDP 拉格朗日 ✅"]
    N4 --> S1
    S2["S2 风险敏感 安全探索 🟡"]
    N4 --> S2
    S3["S3 CBF HJ 安全滤波器 🟡"]
    N4 --> S3
    S4["S4 Simplex 监控 + 备份控制器 🟡"]
    N4 --> S4
    S5["S5 学习不确定动力学 + 鲁棒控制 🟡"]
    N4 --> S5
    S6["S6 认证与验证 🔴 ⭐"]
    N4 -.-> S6
    N4L1["HJ 精确解只到约 6 维 🔴"]
    N4 -.-> N4L1
    N4L2["足式混合接触动力学未覆盖 🔴 ⭐"]
    N4 -.-> N4L2
    N4L3["学习型证书无保证 分布偏移即失效 🔴"]
    N4 -.-> N4L3
    N4L4["回退策略差就频繁接管 🔴"]
    N4 -.-> N4L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N4 br
    class S1 meth
    class S2 meth
    class S3 meth
    class S4 meth
    class S5 meth
    class S6 open
    class N4L1 open
    class N4L2 open
    class N4L3 open
    class N4L4 open
```

要点：
- Brunke 2022 把足式的"hybrid dynamics"列为现有安全学习方法没覆盖的开放挑战（§5 p25）；多数方法"only been demonstrated on small toy problems"（p25）；学到的模型有误差时，滤波器会放行"falsely certified control inputs"（§3.3.2 p20）。
- Hsu 2024：HJ 精确解"no more than six continuous state variables"（§3.1 p10）；最基础的模型预测屏蔽假设"the dynamical model is fully accurate"（§3.3.1 p12）；回退策略差就"will need to be used often"（p12）。
- Wang 2026：学习型证书"carry no guarantee due to neural approximation errors"（§V-E p17）；概率保证"void under distribution shift induced by changes in the environment or interaction mode"（§VIII-B p26）。**执行器突然故障正是这种分布变化**（这是我们的联想，综述没这么说）。
- García 2015：很多系统"not ergodic"（出事后回不来，§3.3 p14）；只看当前状态判断风险"may be too late to react"（§5.2.2 p32）。

### N5 不确定性、OOD 与失败检测

读了：Lockwood & Si 2022（AIIDE，深度 RL 不确定性综述）、Sinha 等 2022（arXiv 预印本，斯坦福 ASL，系统级 OOD）、Wan 等 2026（arXiv 预印本，机器人策略"验证器"综述 No Free Checker）、Gao 等 2026（arXiv 预印本，Physical AI 综述，只读适应与运行时安全相关章节）。没有找到专讲"学习型控制 / 运动策略的失败检测"的 2024–2026 综述（检索式见日志）。

```mermaid
graph LR
    N5["N5 不确定性 OOD 失败检测"]
    U1["U1 认知与偶然不确定性分离 🟡"]
    N5 --> U1
    U2["U2 集成 dropout 等估计 ✅ 常用"]
    N5 --> U2
    U3["U3 输入层 OOD 检测 ✅ 仅协变量偏移"]
    N5 --> U3
    U4["U4 系统级 看闭环后果的 OOD 🔴 ⭐"]
    N5 -.-> U4
    U5["U5 运行时监控 + 回退 🟡"]
    N5 --> U5
    U6["U6 失败数据回收再训练 🟡"]
    N5 --> U6
    N5L1["置信度在分布偏移下自信地错 🔴"]
    N5 -.-> N5L1
    N5L2["机器人数据非独立同分布 🔴 ⭐"]
    N5 -.-> N5L2
    N5L3["自我验证给熟悉的失败打高分 🔴"]
    N5 -.-> N5L3
    N5L4["不可观测的参数分不开 🔴"]
    N5 -.-> N5L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N5 br
    class U1 meth
    class U2 meth
    class U3 meth
    class U5 meth
    class U6 meth
    class U4 open
    class N5L1 open
    class N5L2 open
    class N5L3 open
    class N5L4 open
```

要点：
- Sinha：现有 OOD / 不确定性方法"generally only apply to covariate shifts"（§V.A p5，只管"输入分布变了"，不管"输入到输出的关系变了"）；"slowly degrading actuators can make the predictions of a learned dynamics model dangerously inaccurate"（§III p2，全文唯一提执行器处）；只检查模型输入"is not sufficient"（§V.A p5）。
- 执行器故障在这个框架里属于"关系变了"（概念偏移），而不是"输入少见"。**这从理论上预示了：用集成分歧之类的输入层不确定性去发现未见故障，很可能失败**——与本组此前"模型解释得很顺时不确定性不升高"的观察一致。
- No Free Checker 2026：用策略自己的置信打分，"A familiar-looking failure may therefore still receive a high score"（§5.1 p18）；保形校准的保证在跨任务分布偏移下失效。
- Physical AI 2026："physical parameters cannot be reliably identified when they produce indistinguishable trajectories"（§5.5.4 p37）；"Distillation cannot recover privileged information that those observations do not identify"（p37）——直接说中了教师-学生方法在"原因误判"上的上限；并建议外观变化和动力学变化分开评测（§5.5.2 p36）。
- Lockwood：认知 / 偶然的划分"not absolute"（p2）；MC-dropout"not always a good estimate of the posterior"（p6）。

### N6 无人机与车辆的容错（只补 N1、N2 没覆盖的部分）

读了：Fourlas & Karras 2021（*Machines*，无人机故障诊断与容错综述，引用 179）、Zheng 等 2026（*Annual Reviews in Control* 63:101086，自动驾驶应急规划综述，Crossref 已核）。车辆执行器容错已在 N2 的 Stolte 中覆盖。

```mermaid
graph LR
    N6["N6 无人机与车辆容错"]
    V1["无人机 主动容错 57% 滑模为主 ✅"]
    N6 --> V1
    V2["卡尔曼滤波辨识控制分配矩阵 ✅"]
    N6 --> V2
    V3["连续多桨失效 预计算混控 🟡"]
    N6 --> V3
    V4["应急规划 退化模式 最小风险机动 🟡"]
    N6 --> V4
    V5["整机异常检测 🟡 ⭐"]
    N6 --> V5
    N6L1["假设故障被立即准确检测 🔴"]
    N6 -.-> N6L1
    N6L2["渐变 模糊故障 导致延迟和来回切换 🔴"]
    N6 -.-> N6L2
    N6L3["滤波器保证与上游不确定性如何组合 🔴 ⭐"]
    N6 -.-> N6L3
    N6L4["学习型诊断受数据质量限制 🔴"]
    N6 -.-> N6L4
    classDef meth fill:#eef2ff,stroke:#6670aa,color:#222
    classDef open fill:#ffe1e1,stroke:#c62828,color:#222
    classDef br fill:#f4f4f4,stroke:#555,color:#111,font-weight:bold
    class N6 br
    class V1 meth
    class V2 meth
    class V3 meth
    class V4 meth
    class V5 meth
    class N6L1 open
    class N6L2 open
    class N6L3 open
    class N6L4 open
```

要点：
- 无人机执行器诊断 87% 是模型基的（Fourlas §7 p27），学习型"highly dependent on the quality of the available data"（p28）。**多旋翼丢桨后"放弃偏航"的做法在该综述里没有出现**（"yaw"词频 0），我们没能从综述层面核实这一常被引用的例子，只作为背景知识，不写入迁移表的证据。
- Zheng 2026：应急规划里的安全滤波器"rely on idealized fault detection, assuming the system can instantly identify the onset"（§3.1.3 p9），而真实故障"typically gradual or ambiguous ... leading to reactive latency or chattering between modes"（p9）；不确定性估计偏乐观时，安全裕度"will be insufficient"（p9）。这三句和主树的 L10a（自信地估错）、"故障下的回退"高度对应。

## 3. 迁移表（本文件的核心）

列的含义：**原领域做法** | 在原领域解决什么 | **原领域成熟度** | **是否已进入学习型足式 / 轮足**（来自 [`_neighbor_transfer_check.CN.md`](_neighbor_transfer_check.CN.md)，"检索未见"的完整检索式在那里） | 搬过来需要什么 | 可能关闭主树哪个开放节点（编号见 03） | **我们的评价**（判断，不是事实）

| # | 原领域做法（来源） | 在原领域解决什么 | 原领域成熟度 | 学习型足式 / 轮足里有没有 | 搬过来需要什么 | 关闭主树节点 | 我们的评价 |
|---|---|---|---|---|---|---|---|
| T5 | **可达力 / 力矩集、事先判断哪些故障可补偿**（Blaha §4；Stolte §VII"功能范围"） | 设计阶段知道坏了哪个执行器后还剩什么能力、哪些指令已不可能 | 航空成熟（线性、箱约束） | 学习型足式、轮足：**检索未见**。只有模型基足式：锁死关节容错步态（Yang & Kim 系列，未核）、健康状态的可行力旋量多面体（RA-L 2018） | 把"执行器 → 机身力 / 力矩"映射换成"关节力矩 + 轮力 → 接触力 → 机身合力"，加摩擦锥和准静态近似；对每种故障算剩余可达集，与需要的指令集对照 | M12W、L15、L12a | **本组已经试过，作为预测判据不成立**：12-05 的准静态受力可行性模型（正是这一思路的足式版）四项事先定的检验只过半项，已按规则放弃（[`wheel_leg_redundancy.CN.md` §9](../../05_experiments/wheel_leg_redundancy.CN.md)）。邻近领域的版本同样是准静态 / 线性的，不能补救。剩余价值：只作为**机理解释**（为什么同腿轮 + 大腿 / 小腿失效时该腿无法承重），并在引言中说明"控制圈的可达集工具对接触系统只给必要条件" |
| T7 | **功能冗余：异类执行器互相顶替**（Stolte §V-D） | 转向坏了用左右轮驱动力差转向 | 车辆中有大量论文，多为仿真 | 学习型轮足：**检索未见**。非学习的轮腿车有（SherpaTT 抬起坏轮的腿，未核） | 已经有（我们的现象就是它）。需要：因果对照、受力分析、与"故障时策略在做什么"对应 | M12W | **给我们的现象一个正式名字和文献谱系**。注意：概念不新，新意只能在"学习型轮足策略自发出现、可验证、可预测（配合 T5）"。Stolte 提醒顶替有副作用（耦合整车运动），评测要报副作用（如航向偏差、能耗） |
| T17 | **对诊断延迟 / 误诊鲁棒；被动转主动的混合方案**（Abbaspour §3.2、§3.2.5；Zheng §3.1.3） | 诊断错了不至于让补偿把系统搞失稳 | 原领域公认的问题，研究不充分（Khan 2025 直接假设诊断正确） | 学习型足式：**检索未见**（DreamFLEX 用真值故障向量训练，未测误诊；FT-WBC、MoE 未见误诊实验） | 在仿真里给策略喂错误 / 延迟的故障估计，测性能下降；比较"不用诊断的被动策略"与"用诊断的主动策略"在误诊率下的交叉点 | L10a、L10 | **便宜、有用**。只要现有带故障估计的策略就能做。它是"自信地估错"换了一个角度的测法：不问"不确定性升不升"（已按 G1 判据关闭），而问"估错了后果多大、什么时候该不信它" |
| T10 | **可诊断性 / 可隔离性分析**（Sheikhi §4、§5.3；Physical AI §5.5.4） | 事先知道哪些故障凭现有传感器原理上分不开 | 线性系统理论成熟 | 学习型足式：**检索未见**（DreamFLEX 同时推断地形与故障，但没分析能否区分） | 形式化工具要线性模型，搬不过来；可做**经验版本**：用特权信息训练最强分类器，看"电机变弱 vs 低摩擦 vs 负载"在多长历史下可分 | L10a、L15 | **值得做成分析章节**。如果原理上分不开，"自信地估错"就不是网络的错，而是信息不够，这会改变方法设计（例如需要主动探测，T9） |
| T6 | **按剩余能力降级：放弃次要目标、收缩指令**（Stolte §I 脚注 2；Blaha §3.2 优先级） | 坏了以后不再追求原来的全部指令 | 航空、车辆常用（优先级分配） | 部分：FT-WBC（CoRL 2026）把故障下的姿态请求改成可执行的；**显式按故障收缩速度 / 偏航指令检索未见** | 需要先知道剩余能力（T5），再定义优先级（先保平衡，再保前进速度，最后保航向） | M12W、M11F、L5 | 中等。单独做新意不足，作为 T5 的应用（"算出可达集 → 自动收缩指令"）有价值 |
| T18 | **统一容错评测：功能范围、降级曲线、识别 + 恢复时间**（Stolte §VII；Zhang §5） | 让不同方法可比 | 两个领域都**点名但未解决**（⭐） | 部分：各论文各报"存活率 vs 严重度"，无统一指标 | 定义故障族 × 严重度 × 环境条件的网格，报"能保证的功能范围" | L6、L12a | 支撑原选题 D（评测协议）。邻近领域给了指标设计的依据，但单独成文分量仍不够 |
| T3 | **控制分配分层：策略出机身指令，显式分配层分给执行器，故障只改分配**（Blaha、Milz §6.3.4） | 上层控制器不必为每种故障重训 | 航空工业级成熟 | 学习型足式：**检索未见**（FT-WBC 只改姿态指令；Joint-Health-Aware RL 是隐式分配）。轮足 WBC（Keep Rollin', RA-L 2019）有轮 / 腿力分配但不考虑故障 | 可行的、带摩擦锥的分配层；16 个执行器实时求解；仍需先检测到故障 | M12W、L15 | **没被搬过来是有原因的**：线性分配在依赖摩擦接触的系统里基本被放弃（Blaha §3.5），约束优化分配在 15 个以上执行器时难实时（Blaha 表 1），接触切换让映射不连续。3 个月内本科做不完，适合作为"讨论与展望" |
| T9 | **主动故障诊断：主动做探测动作**（Sheikhi §1.2、Future Issues 1） | 故障信号小或像正常扰动时，让它变得可区分 | 原领域"promising yet underexplored"（⭐） | RL 时代足式：**检索未见**（只有 Bongard 2006 自建模四足，细节未核） | 探测动作必须不破坏平衡；优化非凸；要先有 T10 才知道值不值得 | L10a | 有潜力但风险高；先做 T10，若发现某些故障被动分不开，再考虑 |
| T15 | **看闭环后果的系统级 OOD 监控**（Sinha §V.A） | 只报警"会影响任务"的异常 | 原领域点名为开放问题（⭐） | 部分：Agile But Safe 的可达-规避价值、CMP（CoRL 2026，足式移动操作）、人形可停性监控（预印本）；四足动力学 / 故障层面未见 | 需要定义失败（摔、偏离）并学一个"多久后会失败"的预测器 | L10、L3 | 有前景，但人形和移动操作已有人做，新意要靠"故障 / 轮足"场景 |
| T16 | **认知与偶然不确定性分离**（Lockwood） | 区分"没见过"和"本来就随机" | 原领域方法多，但划分"not absolute" | 学习型足式适应：检索未见 | 需要估计器同时输出方差与集成分歧 | L10a | **谨慎**：综述本身指出估计常常不可靠；对"概念偏移型"的故障，两种不确定性都可能不升高（Sinha）。不建议作为主线 |
| T8 | **多模型按似然加权切换（MMAE / IMM）**（Abbaspour §3.2；Chatzilygeroudis MLEI） | 对几种故障假设各备一个模型，按谁解释数据好来选 | 原领域成熟（线性） | 部分：足式有按诊断硬切换（Multi-Task AFTC，ICRA 2024）与 MoE；按似然加权的控制未见 | 每个假设要有可计算的似然（预测误差） | L15、L10 | 中等。与 MoE 太近，新意有限 |
| T4 | **连续估计执行器效率（0–1）**（Stolte §III；Fourlas [106]） | 不只知道坏没坏，还知道坏到什么程度 | 原领域常用 | 部分：已发表的只有二值故障向量；连续健康度只见 2026-10 仿真预印本 | 训练时按连续退化随机化并监督估计 | L8、L10 | 已有人在做，拥挤度上升 |
| T11 | **离线行为库 + 真机少次试错**（Chatzilygeroudis §IV-B） | 不诊断，直接试 | 六足实机成功 | 部分：六足、A1 实机（URSA，CoRL 2025）；与 GPU 并行 RL 四足 / 轮足结合未见 | 真机试错 + 复位；行为描述子低维 | L9、L3 | 真机硬件风险（L9）与时间成本高，不适合本课题 |
| T13 | **Simplex：监控器 + 已验证的备份控制器**（Hsu §3.3.1；Brunke §3.3.2） | 学习策略出事时切到可证明安全的控制器 | 原领域成熟（低维） | **已有**：SeC-Learning（四足实机）、Agile But Safe（RSS 2024）。轮足未见 | 故障后备份控制器自己的模型也变了 | L5、L9、M11F | 已被搬过来；轮足 + 故障的版本有空白，但难点（故障后的备份模型）没人解决，3 个月不现实 |
| T14 | **CBF / HJ 安全滤波器**（Hsu；Wang 2026） | 修正危险动作 | 低维成熟，高维难 | **已有**：Agile But Safe、One Filter to Deploy Them All（Go1）、CBF-RL（人形） | — | L5 | 已被搬过来，拥挤 |

## 4. 最有希望的可迁移想法（排序，含诚实的限制）

排序标准：(1) 学习型足式 / 轮足里是否检索未见；(2) 能否直接作用于本组已有结果；(3) 没被搬过来是不是"有原因的"；(4) 本组是否已经试过（12-05 的受力可行性检验）。

1. **T7 功能冗余（命名与文献谱系）**。不是新方法，是给本组现象一个控制圈承认的名字（Stolte 的功能冗余、过驱动系统容错分配），让论文引言有根。限制：审稿人可能认为"概念已知"，新意必须来自学习型策略自发出现、因果对照和实机。
2. **T17 误诊 / 延迟注入评测**。成本最低，直接测"自信地估错"的后果，并给出"什么时候用诊断、什么时候用被动鲁棒"的依据（Abbaspour 的混合方案）。限制：需要一个显式输出故障估计的策略作为对象；如果本组策略是隐式的，要先加一个估计头。
3. **T10 经验可诊断性**。回答"电机失效 vs 低摩擦在本体感知里能不能分开"；分不开就说明问题出在信息而非网络。限制：结论依赖所用历史长度和分类器容量，只能给"在这种设置下分不开"的证据。
4. **T18 统一容错评测指标**（作为评测部分）。限制：单独成文分量不够。
5. **T6 按剩余能力收缩指令**。限制：本组 12-05 已发现单电机故障下"按故障编号查表"就够，学习式限速器没有空间；剩余能力又无法由受力模型可靠预测（见下一条），只能来自实测能力地图。
6. **T5 可达力集**：**降为机理解释工具**。本组 12-05 已检验同类准静态受力模型的预测力，不达标（[`wheel_leg_redundancy.CN.md` §9](../../05_experiments/wheel_leg_redundancy.CN.md)）。
7. **T9 主动探测诊断**（视 T10 结果决定）。限制：探测动作的安全性与非凸优化。
8. **T3 显式分配层**（只作为展望）。限制：接触与摩擦让线性分配失效、16 个执行器实时性、仍需故障检测——"没被搬过来"有充分原因。

## 5. 哪些"没迁移"是有原因的（批判性小结）

- **需要准确模型**：模型基 FDI（N1 F3，87% 的无人机诊断用它）、HJ 可达性、Simplex 的已验证备份控制器。足式接触动力学难以建模，故障后模型又变了，这是它们在学习型足式中缺席的主要原因。
- **需要线性 / 箱约束 / 准静态**：控制分配和可达集。依赖摩擦的道路车辆已经放弃线性分配（Blaha §3.5）。本组 12-05 把准静态可达性搬到 Go2-W 上做预测，也没有通过事先定的检验——这是"没迁移有原因"的一个亲身例子。
- **需要低维**：HJ ≤ 6 维（Hsu）、贝叶斯优化扩不到高维策略（Chatzilygeroudis §IV-A）。
- **需要真机试错**：IT&E、少样本策略搜索，与 L9（真机风险）冲突。
- **原领域自己也没解决**：多故障同时发生（N1、N2、N3 都点名）、诊断错了怎么办（N1、N6）、统一评测（N2、N3）、系统级 OOD（N5）。这些不是"搬过来就有答案"，而是"两边都开放"——对选题是好事（问题被多个领域承认），对方法是坏事（没有现成解）。

## 6. 本文件的不确定性

- 迁移表的"检索未见"依据 arXiv API + WebSearch，没有 IEEE Xplore、Google Scholar、OpenReview、知网（列在 TODO 第 23–26 项）。模型基足式的老工作（只在 IEEE / Springer、不在 arXiv）可能漏掉，所以 (b) 栏偏少。
- ~~三篇锚点文献没有拿到全文（Zhang & Jiang 2008、Johansen & Fossen 2013、Blanke 教材）~~（2026-12-06：Johansen & Fossen 2013、Blanke 教材已读全文；Zhang & Jiang 只拿到 2003 会议版。见第 7 节）。
- N5、N4 的 2026 综述（Wang、No Free Checker、Physical AI）都是 arXiv 预印本，未同行评审。
- "多旋翼丢桨放弃偏航"是常见例子，但本次读的综述里没有出现，未作为证据。

## 7. 2026-12-06 全文补读后的修订

输入：学生下载的 12 份邻近领域全文（卡片见下表），以及三篇最近的学习型足式容错一手论文全文（`cards/P_2026_*`）。上面第 0–6 节保持原样，下面只写变化。所有引文已过 `verify_quotes.py`，主编者逐卡抽查页码（`00_method_and_log.CN.md` 第 53 条起）。

### 7.1 各领域新增的卡

| 领域 | 新卡（全文） | 这篇补上了什么 |
|---|---|---|
| N1 容错控制 | [Blanke 教材第 3 版](cards/N1_2016_blanke_textbook.CN.md)（只读第 1、4、5、8、9 章）；[Zhang & Jiang 2003 会议版](cards/N1_2003_zhang_reconfigftc.CN.md)；[Yu & Jiang 2015](cards/N1_2015_yu_safetyftc.CN.md)；[Noun 等 2026 RL 容错](cards/N1_2026_noun_rlftc.CN.md)；[Khalastchi & Kalech 2018](cards/N1_2018_khalastchi_robotfdd.CN.md)；[Pillai 等 2026（预印本）](cards/N1_2026_pillai_robotpdm.CN.md) | 可诊断性 / 可恢复性的**形式定义**（Blanke）；诊断延迟与误报的经典表述（Zhang 2003、Yu 2015）；"RL 容错在控制圈做到哪"（Noun）；机器人 FDD 里"区分内部故障与外部事件"（Khalastchi） |
| N2 控制分配 | [Johansen & Fossen 2013](cards/N2_2013_johansen_controlallocation.CN.md) | 锚点综述；把锁死执行器写成"上下限等于锁死值"（p.7）；足式行走 = 效率矩阵随接触周期变化（p.13） |
| N3 冗余与损伤 | [French 等 2026 机械臂故障检测](cards/N3_2026_french_manipulatorfd.CN.md) | N3 的第一篇 2026 综述；评测问题（70 篇中 49 篇只用一条轨迹，p.19） |
| N4 安全 | [Manchester 等 2026](cards/N4_2026_manchester_nnloop.CN.md)；[Robey 等 2026（观点文章）](cards/N4_2026_robey_contextsafety.CN.md) | 稳定性 / 鲁棒性"内建于网络"的路线及其代价（规模、保守）；与执行器故障无关 |
| N6 车辆与无人机 | [Liu 等 2026 轮毂电机](cards/N6_2026_liu_inwheelmotor.CN.md)；[Wang 等 2026 轮力感知](cards/N6_2026_wang_wheelforce.CN.md)；[Aner 等 2026 UAV](cards/N6_2026_aner_uavftc.CN.md) | 轮毂电机故障后的转矩重分配被列为仍需研究（Liu p.40）；"置信度不足就切回被动容错"被列为未来方向（Liu p.39）；UAV 学习型容错 60.5% 只有仿真、要求报告误报 / 漏检 / 延迟（Aner p.1、p.18、表 6） |

**仍然没有轮足**：12 份全文的正文里"wheeled-legged"出现 0 次；"legged"在 Johansen 2013（§4.4 一段）、Noun 2026（两篇四足 RL 容错）、Pillai 2026（3 篇足式检测 / 容错）中出现，均不涉及异类执行器冗余。

### 7.2 迁移表（第 3 节）逐行修订

| # | 原判断 | 全文之后 | 依据 |
|---|---|---|---|
| T4 连续估计执行器效率 | 部分；"已发表的只有二值" | 部分（不变），但理由更正：**学习型 RL 策略**里已发表的仍只有二值（FT-WBC 的 FE 是逐关节二值标签监督，p.4）；SG-CPG 的严重度是给定的不是估计的（p.3）；**模型基 / 混合足式**已有连续"力矩保留率"在线估计（Liu 等 RA-L 2025，Pillai p.15 转述，原文未读） | 卡 P_2026_ftwbc、P_2026_sgcpg、N1_2026_pillai_robotpdm |
| T5 可达集 | 学习型未见；模型基有（未核） | 不变；模型基 (b) 已核一篇：Yang 2002 给出静步态锁死第一关节时容错步态存在且唯一（Theorem 1，p.511），只是运动学判据。Blanke 的可恢复性（能控性 + 代价允许线 + 单调配置格，PDF 370、379）给了"事先判断能否补偿"的形式版本，但只适用于线性模型 | 卡 P_2002_yang_ftgaits、N1_2016_blanke_textbook |
| T3 分配层分离 | 未见；没迁移有原因 | 不变，原因更充分：Johansen 2013 自己指出高层控制与分配"cannot always be independent"（p.2），足式的效率矩阵随接触周期变化（p.13）；Blanke 指出重分配只在剩余执行器能产生同方向作用时精确成立（例 9.1，PDF 409） | 卡 N2_2013_johansen、N1_2016_blanke |
| T7 功能冗余 | 学习型轮足未见 | 不变；Liu 2026 把"驱动、制动、转向、悬架协同"列为未来方向（p.39），Noun 2026 只有一例 DDQN 在四个轮毂电机之间分配转矩（Deng 2023，p.9） | 卡 N6_2026_liu、N1_2026_noun |
| T17 误诊 / 延迟 | 学习型足式未见 | 不变（🔴），⭐ 新增：FT-WBC、MoE 全文确认无误诊 / 延迟实验，SG-CPG 只有一次实机偶然观察（p.6）；邻近领域 2026 综述明确要求报告（Aner p.18、表 6）或列为方向（Liu p.39）；Yu & Jiang 2015："even a short detection delay may significantly affect the stability"（p.7）；Blanke：可恢复性部分取决于诊断延迟（PDF 454），但书里**没有**误诊的闭环代价分析 | 卡 P_2026_*、N6_2026_aner、N1_2015_yu、N1_2016_blanke |
| T10 可诊断性 | 学习型足式未见 | 不变（🔴），⭐ 新增：SG-CPG 只有一句可观测性陈述（力矩上限型故障在需求低于上限时本体感知看不见，p.4）；Blanke 把诊断歧义界定为系统的性质（PDF 34），并给出结构可隔离性判据（PDF 197）和"被动分不开就主动加激励"的条件（Lemma 5.3，PDF 208）；Khalastchi 2018 与 Zhang 2003 都把"区分故障与环境 / 工况变化"列为挑战 | 卡 P_2026_sgcpg、N1_2016_blanke、N1_2018_khalastchi、N1_2003_zhang |
| T18 统一评测 | 部分 | 不变；FT-WBC 只有两档严重度、无种子数（表 2）；Aner 2026 给出最低报告清单（表 6，p.22）；French 2026 指出多数检测论文只用一条轨迹（p.19） | 卡 P_2026_ftwbc、N6_2026_aner、N3_2026_french |
| T8 多模型切换 | 部分 | 不变；MoE 是按诊断 one-hot 硬切换（p.3），不是按似然加权；Blanke 的 PACT（为每个"最小可恢复配置"配一个控制律、兼顾更轻故障，PDF 381）是减少策略数量的现成思路 | 卡 P_2026_moe、N1_2016_blanke |

### 7.3 对第 4 节排序的影响（判断）

- **T17 误诊 / 延迟注入**：从第 2 位**升为与 T7 并列第 1**。理由：三篇最近的学习型足式容错都走"检测 → 条件策略"路线（FT-WBC 的 FE、MoE 的 one-hot 诊断、SG-CPG 的严重度输入），却都没测诊断出错的代价；MoE 公开了代码（p.1），可以直接作为被测对象；两篇 2026 邻近综述把它写成必须报告的项目。
- **T10 经验可诊断性**：维持第 3，但有了形式依据（Blanke 的签名矩阵与"成组可隔离"），分析章节可以写成"结构分析给出候选的分不开组合 → 用实验检验"。
- 其余排序不变。T5、T3 仍不推荐作为方法核心（理由见第 4、5 节和 7.2）。

## 8. 2026-12-07 补薄处（R13）后的修订

输入：运行时保证（N4）、RL 的 OOD（N5）各补两篇 2023–2026 综述 / 议程，以及"解法地图"代理为候选 gap 跨领域查到的一手论文（汇总见 [`../novelty/gap_solution_map_2026-12-07.CN.md`](../novelty/gap_solution_map_2026-12-07.CN.md)）。引文都经脚本对照 pdftotext 核过。

### 8.1 新增的卡

| 领域 | 新卡 | 这篇补上了什么 |
|---|---|---|
| N4 安全 / 运行时保证 | [Hobbs 等 2023 IEEE CSM](cards/N4_2023_hobbs_rta.CN.md)（已读全文） | Simplex / RTA 的教程级综述：监视器只看安全（越界、轨迹预测、可达管），**不看性能**；切换抖振用滞回或插值缓解；"如何把 RTA 放进训练"仍是开放问题（p.56） |
| N4 | [Zheng 等 2026](cards/N4_2026_zhengx_rta.CN.md)（预印本，议程论文） | 把"不确定性升高 → 收紧约束 → 切到安全控制器"写进 Simplex 层（p.21），但承认阈值只是经验校准，分布偏移会让校准失效（p.25） |
| N5 OOD | [Hodge 等 2025](cards/N5_2025_hodge_oodsafety.CN.md)（预印本） | 区分"语义偏移"（动力学变了，例：轮胎摩擦系数，认知不确定性）与"感知偏移"（输入变了）；前者要靠"观测行为与学到的行为是否一致"来检测（§3.7 p.9） |
| N5 | [Nasvytis 等 AAMAS 2024](cards/N5_2024_nasvytis_oodrl.CN.md)（已读全文） | 一步预测检测器抓不到时间相关、单步影响小的异常；提出时序检测（DEXTER）；自认只在仿真（§8 p.8） |

### 8.2 迁移表新增两行（接第 3 节编号，判断）

| # | 可迁移想法 | 来源领域 | 学习型足式 / 轮足状态 | 依据 |
|---|---|---|---|---|
| T19 按闭环后果切换（非证伪 / 监督切换、共形分位数开关） | 自适应控制、保形预测 | **部分**：足式有价值切换（SAC-Loco，预印本）和回报老虎机（Zeng & Dixit，预印本）；"同一策略自适应隐变量对自身鲁棒点"的秒级切换未见 | 解法地图 §2.1；共形开关表 I（学到的仲裁在训练外不如手写开关） |
| T20 动力学层 / 时序 OOD 检测 | RL 的 OOD | **未见**于足式；RL 里只在小型仿真环境 | Nasvytis p.2、p.8；Hodge p.9 |

### 8.3 对第 4 节排序的影响（判断）

- T19 不进前三：方法本身在别处成熟，能迁移的空位只剩"信号选择 + 校准"，而我们的门控上限 0.656 对"永远 z=0"0.648 只高 0.008，处在噪声量级（[方法笔记](../method_notes_gap_finding.CN.md) §2）。
- T20 作为 T19 的"信号"候选记录，不单列方向。
- T7（功能冗余）、T17（误诊 / 延迟）并列第一不变。
