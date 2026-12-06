# 2026｜Fault detection for serial robotic manipulators: A review
- 作者与单位：Thomas French（通讯作者）、Patrick Kosierb、Yuandi Wu、Alex McCafferty-Leroux、S. Andrew Gadsden，McMaster University（加拿大）。来自 PDF 第 1 页。
- 出处与状态：**正式发表**。Robotics and Autonomous Systems 205 (2026) 105611；doi:10.1016/j.robot.2026.105611；Received 2025-12-19，修订 2026-06-04，Accepted 2026-06-29，Available online 2026-07-07；CC BY 开放获取（PDF 第 1 页页脚）。
- 链接：doi:10.1016/j.robot.2026.105611（来自 PDF）。arXiv：未见。
- 全文获取：已读全文（出版社排版 PDF，共 26 页；正文到第 23 页，其后为参考文献，约 120 条）
- 覆盖范围：**只讲串联开链机械臂（工业臂、协作臂）的"故障检测（FD）"**，2015–2025 年共 70 篇，不含碰撞检测（p.3："does not include articles on external collision detection"）。分类：信号基 / 模型基 / 数据驱动 / 混合。不涉及足式、轮足、移动机器人，也不讲容错控制律本身。
- 本卡读法：精读摘要、§1 引言、§2 方法、§4 模型基（p.5–6）、§7 趋势与讨论（p.16–22）、§8 结论；略读 §5–§6 的各个 CNN/LSTM/Transformer 方法（p.7–16，只摘表 3–5 与与本卡有关的几项）；参考文献只抽查所列几条。

## 1. 这篇综述怎么给方法分类
- 论文自己的结构：§3 信号基（傅里叶、小波、统计过程控制；3 篇）；§4 模型基（4.1 滑模观测器等；11 篇，p.17）；§5 数据驱动（5.1 回归、5.2 神经网络、5.3 一维 CNN 等；27 篇）；§6 混合（6.1 信号基预处理 + ML、6.2 模型基 + 数据驱动混合；29 篇，p.18）；§7 趋势、公共数据缺乏、验证缺口、输出特异性、泛化、未来方向；§8 结论。三、十一、二十七、二十九合计 70 篇。
- 作者给的四类定义（p.2）："Signal-based techniques use raw sensor signals and signal processing techniques ... to extract features that contain fault signatures."；"Model-based methods have knowledge of the system in the form of a mathematical model of the system."；"Data-driven techniques do not have any prior knowledge of the system, and instead are trained on large quantities of historical operating data"；"Hybrid methods combine two or more of the above techniques."
- 评价这批工作的三个维度（p.2）：验证（validation）、输出特异性（specificity：只给"有无故障"，还是定位到关节、再到诊断、再到估计数值）、泛化性（generalizability）。
- 映射到领域族 id：整篇 → R7（机械臂 FDI/FTC，含 AI）；模型基（观测器、残差、阈值）→ F3；信号基 + 数据驱动 + 混合 → F4；"检测→定位→诊断→估计"的输出分级 → F3/F4 与 F10（预后是"下一个前沿"，p.22）；模型基 FD 的故障估计 "is also necessary for integration with fault-tolerant control schemes"（p.17）→ F2/F8（仅一句）；§6.2 的 DRL + 滑模观测器 → F6（见表）。F1、F5、F7、F9、A 系列（控制分配）、R1–R6、R8、S/U 系列：**未涉及**。
- 映射到主树 id：L6（评测与基准不统一：§7.2–7.4）；L15（复合故障：§7.1.3、§7.3）；L1（仿真与真机验证：§7.3 的 44/51、11/18 数字）；L4（数据稀缺：§7.2）；L3/L8（泛化与新任务：§7.5）；L10、L13（黑箱不可证、不可验证：§7.1.3）。M12 只在"执行器故障的检测/估计"层面出现，**没有恢复/容错策略**；M12W、M16、L12、L12a **未涉及**。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述正文或参考文献表；链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F3 模型基（观测器 + 残差 + 阈值） | 动力学方程 Euler–Lagrange 形式；卡尔曼、滑模观测器（SMO）、自适应观测器用于估计，残差与阈值比较（p.5）；SMO 快速有限时间收敛，适合突发故障；自适应观测器（NAO）渐近收敛，适合缓慢退化（p.17） | [27] Van, Franciosa, Ceglarek, *Fault Diagnosis and Fault-Tolerant Control of Uncertain Robot Manipulators Using High-Order Sliding Mode*, Math. Probl. Eng. 2016；[28] Xiao & Yin, *An Intelligent Actuator Fault Reconstruction Scheme for Robotic Manipulators*, IEEE Trans. Cybern. 48(2), 2018；[29] Piltan et al. 2019（题目未抄）；[46] Cho, Hong, Kim, *Neural Network Based Adaptive Actuator Fault Detection Algorithm for Robot Manipulators*, J. Intell. Robot. Syst. 95(1), 2019 | 作者写 "research in this field appears to be declining: only four of these contributions were published after 2020"（p.17）；几乎都只在 1–3 自由度低维度系统上测试（p.20） | "they require a system model that accurately describes the dynamics of the system"（p.17）；需要准确参数（表 1，p.3） |
| F4 数据驱动（分类器 / 残差生成） | 监督法 26/27；故障分类器（CNN、LSTM）与神经网络残差生成器两类；复合故障多数当成新类别（p.17） | [47] Zhou et al., *Harmonic reducer in-situ fault diagnosis for industrial robots based on deep learning*, Sci. China Technol. Sci. 65(9), 2022（1D CNN，同时故障诊断准确率超 97%，p.9）；[61] Wang et al., *Intelligent Joint Actuator Fault Diagnosis for Heavy-Duty Industrial Robots*, IEEE Sensors J. 24(9), 2024；[91] Yang et al., *Fault Diagnosis of Harmonic Drive With Imbalanced Data Using Generative Adversarial Network*, IEEE Trans. Instrum. Meas. 70, 2021 | 作者称近年数据驱动已超过模型基与信号基，但"success of these techniques depends on the availability of large quantities of high-quality data"（p.2） | 需要大量标注的故障数据；多数只在单一轨迹上验证 |
| F4 + 混合（信号预处理 + ML） | 29 篇混合方法中 26 篇是"信号处理预处理 + 数据驱动分类"（p.18） | 表 5 各篇（p.12–14），如 [93] Wu et al. 2025（RL 增强的 GCN）、[94] Yang et al. 2023 | 作者称是"most recent advancement"，但"research in this domain is still exploratory"（p.18） | 需要振动/电流传感器 |
| F6 + 主树 M12（弱）：深度 RL + 滑模观测器 | "decouple sensor and actuator faults"：深度 RL 用关节角与末端位置估计并补偿传感器故障；并联二阶滑模未知输入观测器检测执行器故障（p.16） | [103] Sacchi, Incremona, Ferrara, *Sliding mode based fault diagnosis with deep reinforcement learning add-ons for intrinsically redundant manipulators*, Int. J. Robust Nonlinear Control 33(15), 2023（表 5：12 个故障，7 自由度，仅仿真，p.14） | 综述只简介，未评价其容错效果 | 需要滑模观测器所需的动力学模型；"intrinsically redundant manipulators" 来自题目，综述正文未展开冗余 |
| F10 预后与健康管理（PHM） | 作者把 PHM 称为"next frontier"（p.22）；FD 只是 PHM 的第一阶段 | 综述未选具体论文 | 作者称此方向未做 | 需要公开的长期运行数据 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F4、主树 L6 | "The review finds that the lack of publicly available operating data is a major obstacle in the development of novel approaches to manipulator fault detection." | 摘要, p.1 | 作者认为最大障碍：没有公开的运行数据。 |
| F4、主树 L4 | "Faulty data are not easy to acquire, since robots are usually well-maintained, and when faults do occur it is not desirable to continue running them (for the sake of data collection) and risk aggravating the fault." | §7.2, p.19 | 机器人通常维护得好，真故障少；真出了故障也不愿继续运行去采数据，怕故障加重。 |
| F3、主树 L1 | "For model-based methods to be effective, they require a system model that accurately describes the dynamics of the system." | §7.1.2, p.17 | 模型基方法需要精确的动力学模型，高自由度时越来越难拿到。 |
| F3、F4、主树 L1 | "However, most methods in this review are tested using abrupt faults, which are easier to recreate experimentally." | §7.1.2, p.17 | 多数方法只测突发故障，慢性渐进退化测得少。 |
| F4、主树 L6、L1 | "Experiments are usually limited to a small number of fault types and operating scenarios (herein referred to as tasks), failing to reflect real-world operation." | §1, p.2 | 实验只有很少的故障类型和任务，不像真实使用。 |
| F4、主树 L6 | "Out of the 70 reviewed works, 49 use only a single motion profile or trajectory (or a static test) to validate their proposed method" | §7.3, p.19 | 70 篇里 49 篇只在一条轨迹或静态测试上验证。 |
| F4、主树 L15 | "The few compound FD methods found in this review are thus under-validated using only a small number of compound fault scenarios" | §7.3, p.19 | 复合故障（两个以上同时出现）方法很少，且只测了很少几种组合。 |
| F4、主树 L3 | "only 20 of the 70 reviewed works give any consideration to generalizability" | §7.5, p.21 | 70 篇里只有 20 篇考虑泛化。 |
| F4、主树 L10、L13 | "a neural network's behaviour is neither provable nor verifiable: a user must trust that a model will continue to perform reliably based on its training performance." | §7.1.3, p.18 | 神经网络的行为既不能证明也不能验证，只能相信它在训练时的表现。 |
| F3/F4、主树 L6 | "Finally, quantitative performance metrics (fault reconstruction error, delay, fault detection accuracy, computational load) must be reported in order to properly evaluate and compare the proposed methods." | §4.1, p.5 | 作者要求补报量化指标，包括重构误差和**延迟**。说明原论文常常不报延迟。 |
| F8（敏感性与误报） | "in industrial and construction applications, lower sensitivity may be more desirable to avoid excessive false positives in favour of enhancing productivity, whereas in more critical applications the risk-tolerance is much lower and highly sensitive systems are needed" | §1, p.2 | 误报与漏报的权衡取决于应用：工业场景宁可灵敏度低一点避免误报，关键场景则要高灵敏度。这是全文唯一直接谈"误报代价"的一处。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F4、主树 L6 | "Research efforts should focus on the collection and publication of high-quality datasets that span a wide variety of faults, manipulator models, experimental tasks, and operating conditions." | §7.6, p.22 | 优先建设公开数据集。 |
| F4、主树 L6 | "Future contributions should place greater priority on comparative evaluation." | §7.6, p.22 | 以后要重视方法之间的对比评测。 |
| F4（缓慢故障） | "Incipient fault detection using attention-enhanced network architectures like the various transformer-based methods seen in this review should be a primary focus for researchers going forward." | §7.6, p.22 | 用 Transformer 类带注意力的网络，检测缓慢发展的早期故障。 |
| F4、F3（混合） | "physics-informed neural networks (PINNs) ... have yet to be applied to robotic manipulators in this context. This is a promising research direction in the field of manipulator FD." | §7.1.4, p.18 | 物理信息神经网络还没用在机械臂故障检测上，是有希望的方向。 |
| F10 | "Researchers should also look towards prognostics and health management (PHM) as the next frontier in automated robotic manipulator maintenance." | §7.6, p.22 | 下一步是预后与健康管理。 |
| 主树 L3（迁移） | "A reasonable goal for researchers is a task-invariant FD algorithm for a given manipulator model" | §7.5, p.22 | 现实目标：对某一型号做到"与任务无关"，换速度换载荷不用重标定。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **FD 输出分级（二值 → 定位 → 诊断 → 估计）可当作评测尺度**：原领域做法 → 作者用 Fig. 7 的"specificity 层级"（p.21）给每篇方法定级：系统级二值、关节级定位、关节级诊断（含故障类型）、故障幅值估计。解决什么 → 避免"检测到有故障"和"知道哪个关节、坏多少"被混为一谈。搬到学习型足式需要什么前提 → 有逐关节的故障标签（足式里大多只有"注入了什么"，没有逐关节标签的检测器输出）。可能对应 → L10a（输出越粗，越容易估错原因）、L6。
- **"误报 vs 灵敏度"取决于应用，须明说**：原领域做法 → p.2 说工业场景为生产力而降低灵敏度，关键场景要高灵敏度。前提 → 能给出检测器的 ROC 或误报率。可能对应 → L10a、L6（足式评测应报误报率和延迟）。
- **要求报告检测延迟与重构误差**：原领域做法 → p.5 要求论文报 "fault reconstruction error, delay, fault detection accuracy, computational load"。前提 → 故障发生时刻可知（注入时刻已知）。可能对应 → L6、L10a。
- **复合故障按"逐个单故障特征组合"诊断**：原领域做法 → 更有战略性的做法是"only single fault data"训练、在复合数据中识别各单故障特征（p.17，如 [65]、[93]）。解决什么 → 复合故障类别随故障数组合爆炸。前提 → 各单故障的特征在叠加后仍可分辨（线性可分假设，综述未证明）。可能对应 → L15、M12W。
- **对足式的提及情况**：S_/R_ 文本中 "legged"、"quadruped"、"walking"、"locomotion"、"humanoid"、"mobile"、"exoskeleton" 全部 **0 次**。轮式/足式、冗余分配、锁死/自由摆动关节的内容全无。唯一出现 "locked" 的是 [27]（p.5）和另一篇（p.11）中"6 自由度机器人锁定 3 个关节"的仿真设置，只是实验设置，不是对锁死故障的讨论。

## 6b. 专项检索
（计数基于 R_P12.txt，含参考文献；"p." 为 PDF 页）

| 关键词组 | 命中数与位置 | 原文说了什么 |
|---|---|---|
| redundan*、over-actuat*、functional redundancy | redundan 7 次（p3、12、19、20、22、23、25）；over-actuat 0；functional redundancy 0 | **几乎都不是"执行器冗余"的意思**：p.3 / p.19 / p.22 / p.23 的 "redundant research effort"、"redundancy and lack of coordination" 指研究重复；p.12 "data redundancy in the AE signal" 指数据冗余；p.25 只出现在参考文献 [103] 题目 "intrinsically redundant manipulators"。**冗余自由度作为容错资源：未讨论**。 |
| control allocation / reallocation / effectiveness matrix | allocation 0；reallocation 0；effectiveness matrix 0（"effectiveness" 7 次，都是"方法有效性"，非执行器效能） | **未提及**。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | "actuator" 59 次（p5–p10、p12–p17、p19–p20、p23–p24，主要在表 3–5 的故障类型列、和 p.5–6 的模型基描述）；stuck 0、jam 0；lock 仅 "3 joints locked"（p5、p11） | 执行器故障主要被归为：执行器力矩偏移（"actuator torque offset"，表 3 的 [27]）、乘性故障（"Multiplicative actuator faults"，表 3 的 [32]）、执行器偏置（"Actuator offset"）。**没有"卡死、锁死、失效、自由摆动"作为故障类型的讨论**；"3 joints locked" 是 [27] 的仿真设置（p.5 文本称 6 自由度 PUMA 560，表 3 标 3 自由度，综述内部描述不完全一致）。 |
| wheel*、wheeled-legged、in-wheel、rover | 0 | **未提及**。"mobile" 0 次。 |
| legged / quadruped / hexapod / walking / locomotion | 0 | **未提及**。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0（"fault detection and isolation" 作为检索词在 p3 出现 1 次；p22 "in isolation" 指单独评测） | **无形式化的可诊断/可隔离/可检测/可辨识性分析**。 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI error | false positive 1 次（p2）；false alarm 0；misdiagnos 0；missed 0；"delay" 在 p5（"reconstruction delay"，"delay" 作为应报指标）、p24（参考文献 "time delay control"） | 见 §3 倒数第二行引文（p.2）：灵敏度与误报的应用依赖。p.5 记载 [28] "demonstrates negligible root mean squared error (RMSE) and reconstruction delay, outperforming other benchmark methods"，但"no quantitative results are presented"。p.4 记载 [15] "though no details on response time are given"。**检测延迟与误报率几乎没有量化，作者自己指出该缺口**。也没有"误诊/误检对闭环或容错的影响"的讨论（F8）。 |
| learning-based / reinforcement learning FTC | reinforcement 6 次（p14×2、15、16、25×2） | 只有 [93]（p.14–15：DRL 用于优化 GCN 层数，是网络结构优化，不是容错）与 [103]（p.16：DRL 估计并补偿传感器故障 + 滑模观测器检测执行器故障，仿真，表 5 记 7 自由度）。"fault-tolerant" 4 次：p17（"integration with fault-tolerant control schemes, where model-based FD is typically used"）、p23 与 p24（参考文献题目）。**未讨论学习型容错控制**。 |

## 7. 可信度标注
- 读的版本：Robotics and Autonomous Systems 正式发表版（出版社 PDF，26 页）。引文来自 R_P12.txt；页码为 PDF 页（与页脚的 "N" 一致，p.1 = 第 1 页）。
- 精读页：1–6、8–9、16–23；略读：7、10–15（各类 CNN/LSTM/Transformer/混合方法介绍）；参考文献只抽查了 [27]、[28]、[46]、[47]、[61]、[91]、[103]、[68]。表 3–5 只看了模型基表全部、数据驱动表前半。
- 无法核实/需要注意：
  - [29] Piltan et al. 与 [32]、[65]、[93] 的参考文献题目未抄（本卡没有提取到）。
  - [27] 的描述：p.5 文本写 "6-DOF PUMA 560 with 3 joints locked"，表 3 写 "3-DOF Sim"，综述内部不完全一致；本卡未核原论文。
  - 综述把"检测"定义得很窄（只含内部故障，不含碰撞），也未涉及容错控制；作者说模型基 FD 是"typically used"与容错集成，但并没有分析容错层面的结果。
  - 70 篇的分类计数（3 + 11 + 27 + 29）来自 §7.1.1–7.1.4（p.16–18），与图 5 标注的 "Signal-based methods (n=2)"（p.20）略有差别：图 5 已排除了"连续故障量表"的非数值条目。
