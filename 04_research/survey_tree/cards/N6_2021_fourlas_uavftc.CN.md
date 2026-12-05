# 2021｜A Survey on Fault Diagnosis and Fault-Tolerant Control Methods for Unmanned Aerial Vehicles
- 作者与单位：George K. Fourlas、George C. Karras（通讯作者），RCS-Robotics & Control Systems Lab, Department of Computer Science and Telecommunications, University of Thessaly（希腊拉米亚）。首页注明其前身为会议论文 "A Survey on Fault Diagnosis Methods for UAVs"（ICUAS'21, Athens, 2021）。单位来自全文首页。
- 出处与状态：正式发表。Machines 2021, 9(9), 197，类型 Review，MDPI 开放获取（CC BY）。2021-07-19 收稿，09-08 接收，09-13 发表。DOI 10.3390/machines9090197。无外部基金。（任务说明称 Semantic Scholar 被引 179 次，本卡未另行核对。）
- 链接：正式版 https://doi.org/10.3390/machines9090197 ；未见 arXiv 版。
- 全文获取：已读全文（MDPI 开放获取 PDF 的 pdftotext 提取，共 34 页，其中正文约 28 页、参考文献约 6 页；按 PDF 页码引用）。
- 覆盖范围：无人机（多旋翼、固定翼、垂直起降等）的三件事：传感器故障诊断（§3）、执行器故障诊断（§4）、容错控制（§5）、异常检测（§6）。只收 2010 年以后的文献。写法是"逐篇一段摘要 + 表格归类 + 百分比统计"，几乎没有对方法优劣的比较，也几乎没有未来方向。完全不涉及足式机器人。
- 本卡读法：精读 §1（含 §1.1 术语）、§4、§5、§7；略读 §3（传感器诊断）与 §6（异常检测），只抽取学习型方法相关条目。

## 1. 这篇综述怎么给方法分类
- 诊断（§1.1 Figure 3）：硬件冗余（多套相同器件比较）、解析冗余（再分为模型基——用模型算残差，和知识基——依赖历史数据与专家知识，包括神经网络、SVM 等）、信号处理。
- 容错控制（§1.1、§5，Tables 5–6）：被动 FTC（PFTC，"a fixed controller is designed to be robust against a predefined fault in the system"，§1.1, p.4）、主动 FTC（AFTC，带 FDI 模块与监督控制器重构）、以及二者混合。表中再标具体方法：滑模、自适应、反步、增益调度 PID、控制分配、MPC、LQG、虚拟执行器、神经网络自适应等。
- 异常检测（§6，Table 7）：分类、统计、聚类、谱方法、模型基。
- 对应领域族 id：被动 FTC → F1；主动 FTC → F2 + F5；模型基诊断（观测器、卡尔曼滤波、多模型）→ F3；知识基诊断与异常检测 → F4（主树 M10 的输入层异常检测，约 U3）；容错中用到控制分配的条目（[75][85][86][99][112][129]）→ A2/A3/A4；用卡尔曼滤波辨识"控制分配矩阵"的 [106] → A6；故障估计 → F10。没有 A5（可达集）、A7（降级/放弃偏航）、A8（学习型分配）的专门讨论；F6（RL 容错控制）没有，只有一篇用强化学习做电机温度异常检测（[141]）。
- 对应主树 id：M12（执行器故障容错）、M10（异常检测）；神经网络自适应容错与主树的"学习"只在"用网络逼近未知项"这一层相关，不是 RL 策略。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；MDPI 参考文献只给 CrossRef 链接，不印 DOI，故均写"链接未核"。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F3 模型基 FDI | 观测器（H∞、Thau、滑模、未知输入观测器）、卡尔曼滤波（UKF、多模型自适应估计、交互多模型）生成残差；执行器诊断中占 87%（§7 Table 9, p.27） | Ducard, SMAC-FDI（[68]，链接未核）；Saied et al. 八旋翼滑模观测器诊断（[63]，链接未核）；Avram, Zhang, Muse, "Quadrotor Actuator Fault Diagnosis and Accommodation Using Nonlinear Adaptive Estimators", IEEE TCST 2017（[58]，链接未核） | 主流；作者称已有"excellent mathematical models that can be utilized for fault diagnosis"（§7, p.28） | 需要较准确的无人机模型；多为仿真验证 |
| F4 知识基 / 学习型 FDI 与异常检测 | 神经网络、CNN-LSTM、SVM、LSTM 预测、孤立森林等；异常检测中分类方法占 55%（§7, p.28） | Fu et al., "A hybrid CNN-LSTM model based actuator fault diagnosis for six-rotor UAVs", CCDC 2019（[71]）；Lu et al., "Motor Anomaly Detection for Unmanned Aerial Vehicles Using Reinforcement Learning", IEEE IoT J. 2018（[141]）；Keipour, Mousaei, Scherer, "Automatic Real-time Anomaly Detection for Autonomous Aerial Vehicles"（[136]）（均链接未核） | "promising"但受数据质量限制，应用仍有限（§7, p.28） | 需要大量带标签或正常运行的数据 |
| F1 被动 FTC | 固定控制器对预设故障鲁棒；多为滑模（NFTSMC、积分滑模、超扭曲）、RISE、动态逆等 | Mallavalli & Fekih 系列（[77–79][84]，链接未核）；Avram et al., "Nonlinear Adaptive Fault-Tolerant Quadrotor Altitude and Attitude Tracking..."（[93]，"without using a failure diagnostic module"，§5, p.20，有实验） | 占 38%（§7 Table 10, p.28） | 故障集合需事先规定；多为仿真 |
| F2 + F5 主动 FTC（诊断 + 重构） | 增益调度 PID + 在线诊断、自适应补偿、LQG、虚拟执行器、MPC、自适应滑模 + 神经网络等；占 57% | Sadeghzadeh et al. 增益调度 PID（[100][102]，四旋翼与固定翼实验，链接未核）；Vey & Lunze, "Experimental evaluation of an active fault-tolerant control scheme for multirotor UAVs", SysTol 2016（[109]，观测器组 + 虚拟执行器，六旋翼实验）；Rudin, Ducard, Siegwart, "Active Fault-Tolerant Control With Imperfect Fault Detection Information: Applications to UAVs", IEEE TAES 2020（[107]，真机飞行） | 最常见类型；§5 Table 6 中真机实验仍是少数 | 需要 FDI 模块及时、正确；[107] 专门处理"检测不完美"，基于三条假设（原文未展开） |
| A2/A4 容错控制分配 | 在 FTC 中把控制分配作为重构手段：分段线性非线性分配 [75]；滑模 + 在线控制分配 [85]；L1 自适应反步 + "fault-dependent control allocation" [86]；"As fault tolerant control technique the control allocation algorithm was used."（[99], §5, p.21）；六旋翼自调度控制分配 [112]；离线"control mixing"应对八旋翼连续多次失效 [121] | Nguyen, Saussié, Saydy, "Fault-Tolerant Control of a Hexacopter UAV based on Self-Scheduled Control Allocation", ICUAS 2018（[112]，仿真 + 实验）；Saied et al., "Fault tolerant control for multiple successive failures in an octorotor: Architecture and experiments", IROS 2015（[121]，真机）；Sørensen & Breivik, "UAV fault-tolerant control by combined L1 adaptive backstepping and fault-dependent control allocation", CCA 2015（[86]）（均链接未核） | 有若干实例，但综述没有把它单独成类，也没评价 | 需要已知各旋翼/舵面的效率（故障后由 FDI 给出） |
| A6 在线估计执行器效率 | [106]："Using Kalman Filter, the elements of the control distribution matrix were identified and thus actuators faults were diagnosed and a linear quadratic regulator (LQR) controller was reconfigured."（§5, p.21） | Hajiyev, "Reconfigurable fault-tolerant UAV flight control against actuator faults"（[106]，链接未核） | 单篇，仿真（线性化纵向模型） | 线性化模型；控制分配矩阵可由滤波辨识 |
| N6 多旋翼丢桨 / 旋翼完全失效 | 只有零星条目：四旋翼"complete rotor loss"的终端滑模控制 [114]；电机失效时"reconfigure the thrust system based on optimal control" [117]；八旋翼连续失效 [121] | Hou, Lu, Tu, "Nonsingular terminal sliding mode control for a quadrotor UAV with a total rotor failure", Aerosp. Sci. Technol. 2020（[114]）；Chung & Son, "Fault-Tolerant Control of Multirotor UAVs by Control Variable Elimination", IEEE/ASME T-Mech 2020（[117]）（均链接未核） | 综述未评价；[114] 只有仿真，[117] 有仿真与实验 | 综述未说明；[117] 标题提示"消去控制变量"，但综述正文没有解释是否即放弃偏航，需读原文确认 |
| 神经网络自适应 FTC（不是 RL） | 用 RBF 网络、递归网络等在线逼近未知动态或故障，与滑模/反步结合 | Song et al., "Neuroadaptive Fault-Tolerant Control of Quadrotor UAVs: A More Affordable Solution", IEEE TNNLS 2019（[92]）；Abbaspour et al., "A Neural Adaptive Approach for Active Fault-Tolerant Control Design in UAV", IEEE TSMC 2020（[110]）（均链接未核） | 有一定数量，多为仿真 | 网络只作为控制律中的逼近器，仍需模型结构 |

## 3. 局限与开放问题（原文引用）
（本综述几乎不写局限，下表是全文中能找到的全部相关表述。）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F4, 主树 L4 | "the knowledge-based techniques appear quite promising; however, their performance is highly dependent on the quality of the available data, thus their employment is still limited." | §7, p.28 | 数据驱动/学习型诊断有前景，但吃数据质量，所以实际用得还少。 |
| F3 | "the most commonly used methods are Model-Based with a percentage of 87%." | §7, p.27 | 执行器诊断几乎都靠模型，意味着依赖精确模型。 |
| F1, F2 | "the predominant method appears to be the Sliding Mode with percentage of 29%, while the most common type of fault-tolerant control system is the active one with 57%." | §7, p.27 | 容错控制以滑模、主动式为主。 |
| F8, 主树 L10 | "is resilient against small actuator failures that may be undetected" | §5, p.22（[107]） | 有工作专门考虑"小故障没被检测到"的情况，说明诊断不完美是现实问题；综述只用一句带过。 |
| F2, 主树 L9 | "any intervention by the ground operator is usually limited, most likely insufficient or even overdue." | §1, p.2 | 地面人员来不及干预，所以飞行器必须自己发现并处理故障。 |
| F3 | "The simulation findings confirm that a single actuator fault can be diagnosed." | §4, p.14（[46]） | 典型条目只验证单一执行器故障，且只在仿真里。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F4, 主树 M10 | "a promising approach that seems to have attracted the attention of researchers in recent years is the anomaly detection that holistically address the issue of abnormal behavior of an unmanned aerial vehicle." | §7, p.28 | 作者唯一明确看好的方向：不针对某个部件，而是整体检测"行为异常"。 |
| F4 | "a huge number of academics have performed extensive studies on UAV control systems and developed excellent mathematical models that can be utilized for fault diagnosis." | §7, p.28 | 作者认为无人机的模型已足够好，模型基诊断会继续是主力（这是现状判断，不算新方向）。 |

## 5. 与上一篇综述相比
由主编者补。（本文 §2 Table 2 自述的前作：Shraim et al.（四旋翼综述，含少量 FDI/FTC）、Gao et al.（传感器诊断）、Qi et al.（单旋翼）、Sadeghzadeh & Zhang（UAV 容错控制综述）。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词出现次数：全文 txt 中 "legged" 0、"quadruped" 0、"walking" 0、"hexapod" 0、"locomotion" 0；"robot" 8 次，全部在参考文献的期刊/会议名中。另外 "yaw" 0 次——本综述完全没有讨论"丢桨后放弃偏航控制"这一降级做法；"reinforcement" 2 次，都指 [141] 用强化学习做电机温度异常检测（§6, p.26 及参考文献），不是 RL 容错控制。
- 想法 1（A6 + A4：估计效率矩阵后只改下层）：[106] 用卡尔曼滤波在线辨识"控制分配矩阵"的元素，借此诊断执行器故障并重构控制器（§5, p.21）；[86][99][112] 则把"故障相关的控制分配"放在上层控制器之下。→ 解决：故障后不必重新设计整套控制器。→ 搬到学习型足式需要：存在一个可辨识的、近似线性的"执行器 → 机体运动"映射，并有足够激励来辨识它；足式接触会切换，这个映射随步态相位变化，本综述没有讨论这一点。→ 可能对应主树 M12W、L10（估计是否可信）。
- 想法 2（主动容错要面对"诊断不完美"）：[107] 设计对"可能未被检测到的小执行器故障"仍可靠的主动容错（§5, p.22，真机飞行）；[93] 则不用诊断模块直接自适应容错（§5, p.20）。→ 解决：诊断延迟、漏检时闭环不崩。→ 搬到学习型足式需要：在训练/评测中显式加入"故障信息缺失或错误"的情形，而不是默认策略知道哪个电机坏了。→ 对应主树 L10a（自信地估错）、L10、F8。
- 想法 3（连续多次失效）：[121] 在共轴八旋翼上用离线"control mixing"处理"successive failures"，有真机实验（§5, p.23）。→ 解决：一个接一个坏的复合故障。→ 前提：执行器冗余度足够（八旋翼），且每种失效组合的分配可事先算好。轮足有 16 个执行器，组合数很大，离线枚举是否可行需另行判断。→ 对应主树 L15 复合故障、M12W。
- 想法 4（任务级降级决策）：[76] 用模糊逻辑根据"悬停能力"和电量决定"whether a MAV must abort or continue its mission"（§5, p.16）；§5 开头把容错定义为继续任务"(even in an acceptable degradation mode) or to land safely"（p.16）。→ 解决：控制层容错之外，还要有"继续还是终止/安全停机"的决策层。→ 搬到足式需要：能评估剩余运动能力的指标。→ 对应主树 M11F、L11、L5。
- 想法 5（整体行为异常检测）：作者唯一看好的方向是不针对具体部件的异常检测（§7, p.28），已有 LSTM 预测区间、孤立森林、SVM 等做法（§6）。→ 解决：未建模、未列入故障清单的异常。→ 前提：有足够正常运行数据，且需界定"异常"的阈值；本综述未讨论误报/漏报对闭环的影响。→ 对应主树 M10、L3、L10。
- 本综述未提及：可达集/可行性（A5）、优先级降级如放弃偏航（A7）、学习型分配（A8）、RL 容错控制（F6）、统一评测基准（L6）。

## 7. 可信度标注
- 全部引文来自 MDPI 开放获取 PDF 的 pdftotext 输出（R_ 阅读顺序版），已用脚本逐条核对出现在所标页。
- Tables 4–7 在提取时行列错乱（作者名、方法、机型分成几段），本卡对"某篇用什么方法、什么机型"的描述以正文逐篇段落为准，不以表格为准。
- 参考文献作者名中的变音字母（Saussié、Sørensen）提取乱码，已按常识还原；题目为照抄，未逐篇核对 DOI。
- 百分比统计（87%、57%、29% 等）是作者对其收录文献的统计；作者没有说明收录数量与筛选标准的细节（只给了检索库、关键词与"2010 年以后"）。
- 本综述是"逐篇摘要式"综述，评价性内容很少；"成熟度"一栏多为我根据条目的验证方式（仿真/真机）归纳，已尽量注明。
