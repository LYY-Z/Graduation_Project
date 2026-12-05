# 2024｜Review on Fault Diagnosis and Fault-Tolerant Control Scheme for Robotic Manipulators: Recent Advances in AI, Machine Learning, and Digital Twin
- 作者与单位：Md Muzakkir Quamar（King Fahd University of Petroleum and Minerals 控制与仪表工程系，沙特达兰）、Ali Nasir（IEEE Senior Member；同校控制与仪表工程系，以及 Interdisciplinary Research Center for Intelligent Manufacturing and Robotics）。单位来自首页脚注。
- 出处与状态：预印本。arXiv 2402.02980 v1（2024-02-05，cs.RO），首页标 "Review Article"；无 journal-ref，未见正式发表信息。Semantic Scholar 被引约 26 次（任务说明给出）。
- 链接：arXiv https://arxiv.org/abs/2402.02980 ；正式版：无（未见）。
- 全文获取：已读全文（arXiv PDF v1，共 24 页，正文到 p.17，p.17–24 为参考文献，约 280 条）
- 覆盖范围：专讲工业/服务用机械臂的故障诊断（FD：检测、隔离、辨识）与容错控制（FTC）。顺序为：历史（硬件冗余 → 模型基 → 信号基）、传感器的作用、AI/ML（模糊/神经网络、深度学习诊断、强化学习恢复）、数字孪生（DT）、三者融合、五个行业应用场景、挑战与未来方向。不涉及移动机器人、足式或轮足；运动学冗余只在历史部分提一段。
- 本卡读法：精读 §III（历史，含冗余解析与模型基方法的局限）、§IV 开头（传感器故障 vs 执行器故障）、§V-A 末段与 §V-C（多轴失效、RL 容错）、§VI–§VII（数字孪生与融合的利弊）、§IX；略读 §III-B 信号处理细节、§V-B 各类深度网络介绍、§VIII 应用场景。

## 1. 这篇综述怎么给方法分类
- §II 机械臂组成与故障来源；§III 容错控制的历史：早期硬件冗余 → 运动学/冗余解析 → §III-A 模型基方法（自适应、鲁棒、FDI + 控制器重构、MPC、观测器）→ §III-B 信号基方法（时域/频域/小波特征、预测性维护）；§IV 传感器在 FTC 中的作用（传感器故障诊断、多传感器切换、传感器冗余与融合）；§V AI 与 ML：§V-A 模糊/神经网络类 AI 容错控制，§V-B 深度学习故障检测诊断（RBM、自编码器、CNN、RNN），§V-C 强化学习做故障恢复；§VI 数字孪生（预测性维护、实时仿真）；§VII AI+ML+DT 融合；§VIII 应用场景；§IX 挑战与未来方向。
- 对应领域族：整篇 → R7（机械臂 FDI/FTC）。细分：§III 硬件冗余、§IV 传感器冗余 → R6；§III 冗余解析 → R1；§III-A → N1 的 F2（主动容错总体）、F3（模型基 FDI）、F5（重构控制律）；§III-B、§V-B → F4（数据驱动 FDI）、F10（预测性维护）；§V-A、§V-C → F6（学习型容错控制），在主树对应 M12、M8（RL 补偿力矩叠加在原控制上）；§VI 数字孪生 → F10，主树 M2（用实时数据更新仿真）与 M1；§V 的异常检测思路 → N5 的 U3（输入层 OOD 检测）。R3、R4、R8 未涉及。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述正文或参考文献表；标题照参考文献表抄写。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| R1 运动学冗余 / 冗余解析 | 冗余解析让机械臂在故障下继续工作：重新安排运动或改变任务空间，同时保持末端约束；早期还有按容错优化的 7 关节构型设计、每个关节两个执行器的 10 自由度臂建议 | Li, Zhang, *Fault-tolerant motion planning and control of redundant manipulator*, Control Eng. Pract. 20:282–292, 2012；Ben-Gharbia, Maciejewski, Roberts, *Kinematic design of manipulators with seven revolute joints optimized for fault tolerance*, IEEE Trans. SMC: Systems 46:1364–1373, 2015；Chen et al., *Review of the fault-tolerant strategy for space manipulators with joint failure*, IEEE Trans. Aerosp. Electron. Syst. 2022（均链接未核） | 被当作历史"里程碑"，只有一段；没有展开锁死/自由摆动关节或容错工作空间 | 需要冗余自由度；需要知道哪个关节坏了 |
| R6 硬件冗余 | 早期靠备用电机、传感器、机械件，检测到故障后切换 | Tesar, *On the design of fault-tolerant robotic manipulator systems*, SOAR 1992（链接未核） | 作者认为是被动、昂贵的老办法（见 §3 引文） | 需要额外硬件与同步 |
| F2/F5 模型基 FDI + 重构（R7） | FDI 部分 + 控制器重构部分；用控制器参数化在不同控制器之间切换，"也允许用不同的执行器/传感器组合切换"；输出反馈 H∞ 的两种容错策略（LPV 停机后稳定、Markov 跳变系统运动中稳定）；Lyapunov MPC 处理初期执行器故障 | Siqueira, Terra, Buosi, *Fault-tolerant robot manipulators based on output-feedback h-infinity controllers*, Robot. Auton. Syst. 55:785–794, 2007（链接未核） | 作者称"结构化、系统"，但模型精度与可扩展性是主要难题 | 需要准确的输入-输出模型；需要 FDI 给出正确的故障位置 |
| F3 传感器故障诊断与切换 | 高阶滑模观测器诊断传感器故障；冗余传感器机械臂用 LPV 模型 + 区域集（zonotopic）鲁棒 FD，检测到故障就切到健康传感器；用视觉区分传感器故障与执行器故障 | 正文 [154]、[161]、[171]（题目未抄，链接未核） | 作者指出文献偏重执行器故障，传感器故障研究不足 | 需要冗余传感器或额外传感器（视觉）；需要 LPV/动力学模型 |
| F4/F10 数据驱动诊断与预测性维护 | 小波 + 多层感知机诊断 PUMA 560 关节齿轮故障；电流信号 + 高斯混合模型的无监督检测；深度学习（RBM、自编码器、CNN、RNN）自动提取特征；CNN 多故障诊断 | 正文 [146]、[147]、[150]、[241]（链接未核） | 作者称深度学习"超过传统方法"，但没有给出对比数字 | 需要大量数据；多数只做"检测/分类"，不做控制 |
| F6 学习型容错控制（主树 M12、M8） | 神经网络诊断 + RL 生成补偿力矩的主动容错框架（7 自由度 Panda，MuJoCo 仿真）；DRL 隔离传感器故障 + 滑模观测器补偿执行器故障（Panda，PyBullet）；双神经网络方法"最多三个轴同时失效"仍可控制 | Yan, Tan, Liang, Liu, Yang, *Active fault-tolerant control integrated with reinforcement learning application to robotic manipulator*, ACC 2022, pp. 2656–2662；Sacchi, Incremona, Ferrara, *Sliding mode based fault diagnosis with deep reinforcement learning add-ons for intrinsically redundant manipulators*, Int. J. Robust Nonlinear Control 2023；Zhang, Wu, Song, Wang, *Dynamic learning-based fault tolerant control for robotic manipulators with actuator faults*, J. Franklin Inst. 360:862–886, 2023（均链接未核） | 列举的 RL 例子都只在仿真中验证（MuJoCo、PyBullet、两连杆平面臂） | Yan 等的框架"不依赖精确系统模型"，但仍需先由诊断模块检测出故障 |
| F10 + 主树 M2 数字孪生 | 用实时数据同步虚拟模型，做预测性维护、控制算法测试、故障场景测试、在孪生里训练 RL 恢复策略；深度数字孪生只用健康数据学分布、不需历史故障数据 | 正文 [33]、[265]–[267]（链接未核） | 作者整体乐观，但 §VII-B、§IX-A 承认依赖模型精度和数据质量 | 需要高保真模型并持续标定；数据基础设施 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F3、F5；主树 L1、L14 | "The accuracy and scalability of explicit input-output models for complex robotic systems, such as those found in modern manufacturing or surgical applications, remain substantial challenges." | §III-A, p.6 | 模型基容错要靠准确模型，复杂机器人的模型既难准又难扩展。 |
| F2、R1；主树 L15、L3 | "integrating model-based approaches with learning-based techniques, ensuring optimal redundancy management, and handling unknown faults are pivotal challenges that demand further exploration" | §III-A, p.6 | 模型与学习如何结合、冗余怎样管理、没见过的故障怎么办，都没解决。 |
| R6 | "Hardware redundancy allowed for system recovery after a fault was detected, but it did not actively prevent or predict failures." | §III-A, p.5 | 备用硬件只能事后切换，不能预防或预测故障，而且贵、难同步。 |
| F3、F7；主树 L10a | "The prevailing literature predominantly emphasizes actuator-based fault diagnosis, yet it is imperative to underscore the importance of implementing sensor-based fault detection and diagnosis." | §IV, p.8 | 多数研究只看执行器故障；传感器读数错了，控制器会基于错的状态"自信地"出错。 |
| F10、主树 M2；主树 L10a、L1 | "Modeling errors can lead to false alarms or undetected faults." | §IX-A, p.15 | 数字孪生或模型有误差，就会误报或漏报故障。 |
| F10 | "The accuracy of these models depends on the quality of data and the realism of the digital twin." | §VII-B, p.14 | 融合方法的效果取决于数据质量和孪生是否逼真。 |
| R7；主树 L15 | "enabling control even when up to three axes fail simultaneously. This was the first study to demonstrate FTC capability in case multiple axes failure." | §V-A, p.10 | 多轴同时失效（复合故障）的容错控制直到较近才出现首个研究，说明这类问题研究少。注意本句所引 [70] 的参考文献题目是冗余机械臂运动规划，与"双神经网络"描述不完全吻合，见 §7。 |
| 主树 L9 | "While a faulty robot may still produce acceptable results in the short term, its long-term efficiency and lifespan are significantly compromised" | §II, p.4 | 带故障运行短期看似可接受，长期会损伤寿命。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F5、F6；主树 L3、L8 | "Adaptive faulttolerant control strategies that can dynamically adjust to novel faults and evolving conditions represent a promising avenue for research" | §III-A, p.6 | 能针对新故障和变化条件动态调整的自适应容错控制。 |
| F6；主树 M11F | "Autonomous fault recovery, where systems can automatically adapt to and recover from faults without human intervention, presents an exciting frontier" | §III-A, p.6 | 无需人工介入的自主故障恢复。 |
| F6；主树 M12 | "Advancements in adaptive learning techniques and reinforcement learning algorithms can lead to more efficient and adaptive fault recovery strategies." | §IX-C, p.16 | 用自适应学习和 RL 得到更高效的故障恢复策略。 |
| 主树 M2、M1 | "RL algorithms can be employed within the digital twin to train and optimize fault recovery strategies [281]." | §VII-A, p.13 | 在数字孪生里训练 RL 故障恢复策略。 |
| 主树 L13、L10 | "Developing AI systems that can explain their reasoning and decision-making processes will enhance transparency and trust in fault tolerance mechanisms." | §IX-C, p.16 | 可解释 AI，让人能信任容错机制的决策。 |
| 主树 L6（跨领域迁移） | "Lessons learned from fault tolerance in one industry, such as manufacturing, can be applied to another, like healthcare robotics, with appropriate adaptations." | §IX-C, p.16 | 一个行业的容错经验可以迁移到另一个行业。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **FDI + 按执行器组合切换控制器**：原领域做法 → 用控制器参数化把容错系统拆成"FDI 部分 + 重构部分"，并能在使用不同执行器/传感器组合的控制器之间结构化地切换（§III-A, [108]）。解决什么 → 每种故障配一个专门控制器，切换有章可循。搬到学习型足式需要什么前提 → 故障集是有限的、事先列好的；FDI 能正确隔离出坏的是哪个执行器（隔离错了会切到错的策略）；每个执行器组合都有训练好的策略。可能对应 → L10a 自信地估错、L15 复合故障、M12W。
- **冗余解析：放弃部分任务空间、守住关键约束**：原领域做法 → 关节失效后重新安排运动或"改变任务空间"，但保持末端约束。解决什么 → 冗余自由度可以吸收单个关节的失效。前提 → 机器人有冗余自由度（轮足机器人同时有腿和轮，可能存在这种冗余；这是我们的类比，综述未提）；要知道失效关节位置；要事先决定哪些任务维度可以放弃（如速度、转向）而哪些必须守住（如机身姿态）。可能对应 → M12W 轮足故障容错、L12a。
- **把传感器故障和执行器故障分开诊断**：原领域做法 → 冗余传感器 + 集合型鲁棒检测，发现故障就切到健康传感器；或用额外传感器（视觉）区分传感器故障与执行器故障。解决什么 → 传感器读数出错时，学习型策略会按错的状态行动，而且看不出自己错了。前提 → 至少有部分冗余或可交叉验证的传感信息（如关节编码器 vs IMU 推算）；需要动力学模型或数据模型来做一致性检验。可能对应 → L10a、L10。
- **主动容错：诊断模块 + RL 补偿力矩叠加在原控制上**：原领域做法 → 神经网络诊断执行器故障，故障出现后由 RL 生成补偿力矩，保持安全和跟踪性能（仅仿真）。解决什么 → 不必为每种故障重训整个控制器。前提 → 诊断要先成立；原控制器在无故障时可用；补偿量有界（综述没给安全保证）。可能对应 → M8、M12、L5。
- **数字孪生里训练与测试故障场景**：原领域做法 → 实时数据更新孪生模型，在孪生里做故障场景测试和 RL 恢复训练。前提 → 高保真且持续标定的模型；综述自己承认模型误差会导致误报漏报。可能对应 → L1、L9（降低真机试错风险）。
- 对足式机器人的提及情况：S_ 与 R_ 文本中 "legged"、"quadruped"、"walking"、"hexapod"、"locomotion" 均为 0 次；"wheel" 1 次（p.6，[118] 的 "two linked-wheeled mobile robots" 自适应容错控制，只一句）。"locked"、"free-swinging"、"workspace" 均为 0 次——即任务关心的"锁死 vs 自由摆动关节"和"容错工作空间"在本综述中完全没有讨论，只在参考文献题目中出现 "joint failure"（[52]）和 "optimized for fault tolerance"（[61]）。

## 7. 可信度标注
- 引文来自 arXiv v1 的 pdftotext 输出（S_ 与 R_ 对照），页码为 PDF 页（与页眉页码一致）。本文是未经同行评审的预印本。
- 写作质量问题（影响可信度）：§III-B 有残句 "Figure 5 Figure 5 ends" 和 "ensures a 100"（p.7，数字被截断）；§V-C 有未解析的引用 "[?]"（p.12）；§V-B 中 Adam 等与 Rauf 等两项工作都标为 [241]（p.11）；§V-A 把"双神经网络、三轴同时失效、首个多轴失效研究"归于 [70]，但 [70] 的题目是 *A fault-tolerant method for motion planning of industrial redundant manipulator*，是否同一工作未核。§II 的 Contributions 用第一人称 "My contribution"，与双作者署名不一致。
- §VIII 的五个应用场景（汽车制造、医疗、太空、物流、农业）没有任何引用，结果描述（如"显著减少停机"）看起来是示意性叙述，不是具体实证，本卡未把它们当作证据。
- 综述对 AI/DT 的评价以叙述为主，没有方法间的定量比较；RL 容错的例子全部是仿真。
- 代表论文均取自参考文献表，链接均未核。
