# 2026｜A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems: Fault Detection, Diagnosis, Prognosis, and Fault-Tolerant Control
- 作者与单位：Nisha Pillai、Logan Cummins、Andy Perkins（Mississippi State University 计算机系）；Sudip Mittal、Noorbakhsh Amiri Golilarz、Shahram Rahimi（University of Alabama 计算机系）。单位来自 PDF 第 2 页。
- 出处与状态：**预印本，未经同行评审**（PDF 第 1 页写 "Not peer-reviewed version"；第 2 页页脚 "NOT PEER-REVIEWED | Posted: 29 September 2026 doi:10.20944/preprints202609.2443.v1"）。Preprints.org，v1，CC BY。首页还写明作者用 Claude 与 ChatGPT 辅助起草部分描述性文字（致谢，PDF 第 47 页）。
- 链接：doi:10.20944/preprints202609.2443.v1（来自 PDF 页脚）；正式版：未见。
- 全文获取：已读全文（Preprints.org PDF v1，共 57 页；正文到第 47 页，其后为附录检索式与约 140 条参考文献）
- 覆盖范围：以"机器人是被维护对象"为视角，做预测性维护（PdM）：故障检测、诊断、预后（剩余寿命）和容错控制（FTC）。分类法按故障来源分四类：传感器、执行器、机械、系统级；覆盖 8 类平台：工业臂、轮式移动机器人、**足式机器人**、协作臂、飞行器、手术机器人、水下机器人、人形机器人。检索 2022–2026，约 1800 条记录筛到 115 篇。**重要：入选标准排除了只在仿真里验证的论文**（见 §3），所以学习型（RL）足式容错里常见的纯仿真工作，大多不在其统计范围内。FTC 只占很小一部分，主体是"检测/诊断/预后"。
- 本卡读法：精读 §1（前 4 页）、§3 方法与排除标准（PDF 7–9 页）、§4.2/4.3/4.8 轮式/足式/人形（14–15、19 页）、§5.2 执行器故障（23–28 页）、§7 挑战、§8 未来方向、§9–10（42–47 页）；略读 §5.1 传感器、§5.3 机械故障、§6 各深度网络介绍（34–40 页）、参考文献（只核对了足式相关几条的题目）。

## 1. 这篇综述怎么给方法分类
- 论文自己的两层结构：
  - **按故障来源（§5，论文核心）**：§5.1 传感器故障；§5.2 执行器故障（5.2.1 工业臂关节与减速器、5.2.2 电机与驱动、5.2.3 足式与人形执行器、5.2.4 水下与手术）；§5.3 机械故障；§5.4 系统级故障。
  - **按算法族（§6，与故障类别无关）**：§6.1 经典机器学习；§6.2 深度学习（RNN、CNN、状态空间模型 Mamba、生成式）；§6.3 图神经网络；联邦学习；混合方法；§6.6 模型基与概率方法。
  - 另有 §4 八个平台、§7 挑战（7.1 数据稀缺…7.7 平台专属）、§8 未来方向（按近/中/长期）、§9 本综述自身局限。
- 映射到领域族 id：整篇主体 → F4（数据驱动 FDI）、F10（故障估计/退化/预测性维护）；FTC 部分只有零星几篇 → F6（学习型容错）、F5（重构控制）；"检测到才补偿" → F2（主动容错总体）。R7 仅指机械臂部分；R6（硬件冗余/可重构）只在 §5.3 的缆索冗余、FBG 冗余元件处出现。
- 映射到主树 id：足式部分 → **M12**（执行器故障容错）与 M6（显式估计）；人形跌倒预测/恢复 → M11；L4（数据稀缺）、L1（仿真与真机差距，§7.5）、L6（评测不统一，作者自评）。M12W、M16、L12、L12a、L15 **全文未出现**（见 6b）。
- 注意：作者的"FTC"一词用得很宽，表中的 "GRU-FTC"、"Saturation-triggered FTC" 等都被当作 FTC 方法列入，但正文对 FTC 的控制律本身讲得很少，重点仍是检测/诊断。

## 2. 方法族与代表论文
（[综述引用] = 取自本综述正文或参考文献表；足式部分的参考文献题目抄自参考文献表；其他只给编号，链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F4 / F10 + 主树 M12：足式关节故障识别 | 向四足的髋、膝关节注入"随时间连续变化"的故障，而不是突然开/关；用合成数据生成 + 随机森林通道扩充缓解真故障数据稀少（PDF 15 页） | [26] Wang, Li, Du, Chen, *Learning-Based Fault Identification and Fault-Tolerant Control for Quadruped Robots With Small Samples*, IEEE Trans. Industrial Electronics 2025（表 11 写方法 "TimeGAN + GRU-FTC"，平台 "Yobogo quadruped"，PDF 40 页；链接未核） | 足式只有 6 篇入选（表 4，PDF 11 页）；综述把足式描述为"较小但仍有意义的一批研究"（PDF 11 页） | 需要采集/合成故障数据；故障被建模为连续变化的力矩退化 |
| F6 / A6 + 主树 M12：部分力矩失效的检测与自适应容错 | 把"部分力矩跟踪丢失"定义成连续的"力矩保留率"，而不是"坏/好"二值；配一个实时控制器不断修正故障估计并补偿，不用重训（PDF 15、27 页） | [87] Liu, Wang, Li, Zhu, Ding, *Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures*, IEEE RA-L 2025, 10, 10234–10241（表 11：GRU 检测器 + FTC，Unitree A1 四足；链接未核） | 同上；是全篇里最贴近"足式执行器故障 + 在线容错"的一篇 | 需要先检测并估出哪个关节坏、坏多少（连续估计值）；检测器用朝向、速度、关节状态做输入（PDF 38 页） |
| F10：足式电池故障 | 只用电池电压（无需新硬件），GRU + 注意力模型区分长期退化与短期噪声，跨 5 台四足 | [88] Yang et al., *GRU-TemporalAttention Model with Time Series Decomposition Module for Battery Fault Diagnosis in Quadrupedal Robots*, ICIT 2024（链接未核） | 作者列为"中等"检测难度（表 6，PDF 25 页） | 需要机队数据 |
| F6 / R2 + 主树 M12：在线适应式恢复（足式） | 仅一句："机械退化下的容错恢复已通过快速在线适应，在一个相关的履带式及仿真足式平台上演示"（PDF 15 页） | [89] Allard, Flageat, Lim, Cully, *Getting robots back on track by reconstituting control in unexpected situations with online learning*, Nature Communications 2026, 17, 3715（链接未核；综述只用一句话带过，没有展开） | 综述未评价 | 综述未说明；见 §7 的核对提示 |
| F4 / 主树 M11：人形跌倒预测 | 凸包特征选择把 300+ 维降到 13 维，能提前一秒以上预测跌倒（零误报，物理人形实测）；多模态融合降低误报（PDF 19 页） | [122] Zhang et al., *Fall analysis and prediction for humanoids*, RAS 2025；[123] Hirashima et al., *Self-rising Bipedal Robot for Embracing Fall Impact and Fall Detection with Multimodal Sensing*, SII 2026；[124] Messina et al., SIMPAR 2025（链接未核） | 作者称人形是"最稀疏"的平台，只有 3 篇入选 | 需要物理人形硬件与小样本数据；阈值靠启发式（PDF 44 页） |
| F6 + A4/A6 类比（水下）：基于饱和触发的容错与效能估计 | 水下推进器完全/部分失效，用自适应控制器发现"扰动超过正常控制权限"就触发补偿，而不是先诊断是哪个推进器坏了（PDF 27 页）；RL + 滑模补偿舵效能损失（[115]） | [25] Chen et al., *Robust Fault-Tolerant Control for Underwater Vehicles With Saturation-Triggered Thruster Health Estimation*, IEEE RA-L 2026；[115] Ren et al., *Reinforcement learning based self-triggered sliding mode fault-tolerant control for underwater vehicles*, Ocean Engineering 2025, 342, 122989 | 综述把"控制重分配"列为水下多推进器同时失效的关键开放问题（PDF 45 页） | 需要冗余推进器；需要估计健康度/效能 |
| F2 / F5 + A7（飞行器类比） | 旋翼部分失效表示为随时间变化的"效能系数"，观测器给出早期预警指标，配容错控制器保持路径跟随（PDF 17 页） | [101] Han, Zhang, Chen, *Fault-Tolerant Control and Identification of Systematic Partial Actuator Faults for RUAV*, EECR 2025 | 综述未评价 | 需要效能系数的模型 |
| R6（硬件/缆索冗余） | 缆索冗余机械臂：物理信息的缆索张力估计 + 扩散模型轨迹规划，把载荷从受损缆索上分散出去（PDF 32 页）；FBG 力传感器带 2 个额外冗余元件（PDF 17 页） | [129]（缆索）；[102] Li et al.（FBG） | 只各一篇 | 需要多缆索 / 多元件冗余设计 |
| S4 / U5（系统级回退） | 差速小车检测到编码器/电机断线就切换到安全状态（[85]）；行星车 FDIR 的恢复动作从传感器回退到子系统断电重启（[135]，PDF 34 页） | [85] Racanelli & Mascolo；[135] Skibbe et al., *Fault Detection, Isolation and Recovery in the MMX Rover Locomotion Subsystem*, IEEE Aerospace Conf. 2023 | 综述把它们归入"系统级故障"，只做一句介绍 | 需要预先定义的安全状态 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| 足式 / 主树 M12、F7 | "a single degraded actuator changes the robot's whole-body posture and, in turn, the load and sensor readings at every other joint" | §4.3, p.15 | 足式的故障隔离难：一个关节退化，会改变整机姿态，让其它所有关节的载荷和读数都跟着变，所以很难只看一个关节就判断它坏了。 |
| 足式 / 主树 L4 | "small-sample data scarcity explicitly framed as the core challenge motivating dedicated fault-identification work on quadruped platforms" | §7.1, p.42 | 足式故障很少发生，数据集太小，难训练可靠的诊断模型。 |
| 足式 / 主树 L1 | "transformer-based temporal models have been found unable to meet real-time detection requirements for legged-robot joint fault detection due to inference speeds below one hertz" | §7.5, p.44 | 在足式关节故障检测里，Transformer 类模型推理太慢（低于 1 Hz），达不到实时要求。 |
| 足式 / F3、F8 | "with IMU drift during in-place stepping further reducing threshold-based detection effectiveness in low-motion scenarios" | §7.5, p.44 | 原地踏步时 IMU 漂移，让基于阈值的检测在"几乎不动"的场景下变差。 |
| 足式 / F10 | "restricting the available features for battery-fault diagnosis to a small set of measurements, with fixed thresholds identified as inadequate under dynamic operating conditions" | §7.7, p.44 | 四足能用的传感器很少，固定阈值在动态工况下不够用。 |
| 人形 / 主树 M11、L9 | "recovery success after a detected fall remains far from the reliability required for practical deployment in unstructured environments" | §7.7, p.44 | 人形检测到跌倒之后的"恢复成功率"远没达到实用水平。 |
| 总体 / 主树 L1 | "The most consistent challenge across all platforms and fault categories is the gap between laboratory validation and real deployment conditions." | §10, p.47 | 全篇最一致的难题：实验室验证与真实部署之间有差距。 |
| 综述自身 / L6 | "Studies reporting failed or inconclusive fault-diagnosis attempts are structurally underrepresented in the venues searched" | §9, p.46 | 作者自承：失败的诊断尝试很少发表，所以综述里方法看起来比实际更成功（发表偏倚）。 |
| 总体 / 平台差距 | "Legged, aerial, surgical, underwater, and humanoid platforms remain comparatively underserved, particularly for prognosis and fault-tolerant control" | §10, p.46 | 足式等平台相比工业臂研究更少，尤其是预后和容错控制。 |

## 4. 作者点名的未来方向（原文引用）
作者声明：未来方向"derived directly from limitations and open problems explicitly stated by the authors of the reviewed papers"（§8, p.44），即不是本综述独立提出，并按"已在真机演示=近期 / 仅仿真=中期 / 无解=长期"分时间线（同页）。

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| 水下 / A4、A8 对应；主树 M12（类比） | "Control reallocation and mission reconfiguration have been identified as the key open problem for underwater robots that lose several thrusters at once and risk losing controllability entirely" | §8, p.45 | 多个推进器同时失效时，重新分配控制与任务重构是关键开放问题（这是全文唯一一处出现"重分配"，且指的是水下，不是足式）。 |
| F4 / 主树 L4 | 表 13 一行："Data scarcity, rare fault occurrence" → "Self-supervised / few-shot learning"，时间线 "Mid-term"，引用 [26,54,140]（[26] 就是足式那篇） | 表 13, p.45 | 数据稀缺的方向：自监督 / 少样本学习，作者估计为中期。 |
| 主树 L1 | 表 13 一行："Real-time constraints, onboard compute" → "Quantized / edge-optimized inference"，"Near-term"，引用 [87,99,124]（[87] 是足式那篇） | 表 13, p.45 | 实时性：量化 / 边缘优化推理，近期可行。 |
| 人形 / M11 | 表 13 一行："Humanoid fall-prediction fragility" → "Direction-specific, multimodal detection"，"Mid-term" | 表 13, p.45 | 人形跌倒预测不稳：方向专用的多模态检测。 |
| 总体 | "mid-term work on self-supervised learning for data-scarce platforms and federated learning standardization across robot fleets" | §10, p.47 | 结论段再次把中期方向定为自监督与联邦学习标准化。 |

注：表 13 的 12 行里**没有一行**针对足式/轮足/多执行器冗余的故障容错；足式只通过数据稀缺、实时性两行被间接引用。

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **连续的"力矩保留率"代替二值故障标签**：原领域做法 → [87] 把部分失效表示成 0–1 之间的连续保留率，控制器在线细化估计并补偿，不重训（PDF 15 页）。解决什么 → 部分失效比"锁死/失电"更常见，二值标签会错表示。前提 → 有能估计保留率的检测器（综述写其输入为朝向、速度、关节状态）；故障可近似为"输出乘一个系数"。可能对应 → M12、M12W、L10a（估错保留率就是"自信地估错"的一种）、T 类里与故障表示相关的格子。
- **连续变化的故障注入（非突发）**：原领域做法 → [26] 用时间函数让髋、膝故障逐渐加剧（PDF 15 页）。解决什么 → 更真实的渐进退化。前提 → 能在训练/测试里生成随时间变化的故障曲线。可能对应 → L15（复合与时变）、L12a（评测设计）。
- **检测器可以直接用"控制权限被超过"作为触发信号**：原领域做法 → 水下 [25] 在自适应控制器发现扰动超过正常控制权限时就启动补偿，不先问"是哪个推进器坏了"（PDF 27 页）。解决什么 → 避开误诊（诊断错就补偿错）。前提 → 控制器有明确的饱和/权限度量；剩余冗余够补偿。可能对应 → L10a、M11F、M12W。
- **水下"控制重分配"问题与轮足冗余的类比**：原领域做法 → 作者把"多推进器丢失后的重分配与任务重构"列为关键开放问题（PDF 45 页）。前提 → 有不同类型执行器可互相顶替（类比；综述没有提轮足）。可能对应 → M12W、L15。
- **检测延迟与误报要入评测**：原领域做法 → 人形 [122] 报告零误报并提前一秒以上预测跌倒；[123] 用多模态降低误报（PDF 19 页）。前提 → 有跌倒/故障事件的标注。可能对应 → L6、L10a。
- **对足式的提及情况**：S_/R_ 文本中 "legged" 37 次（R_P02，分布 p2、3、7、10、11、15、21、25、27、36、40、42、44、46、48、54 等页）、"quadruped" 22 次、"hexapod" 0 次、"biped" 10 次、"humanoid" 46 次、"locomotion" 9 次、"walking" 2 次。"wheeled-legged"、"wheel-legged" 为 0 次。**综述中足式 = 6 篇、人形 = 3 篇（表 4，PDF 11 页）**。

## 6b. 专项检索
（计数基于 R_P02.txt，含参考文献、附录检索式和页眉；"p." 为 PDF 页）

| 关键词组 | 命中数与位置 | 原文说了什么 |
|---|---|---|
| redundan*、over-actuat*、functional redundancy | redundan* 6 次（p11、17×2、27、32×2）；over-actuat* 0；functional redundancy 0 | 表 4（p.11）把飞行器的特点写成"no structural redundancy"；p.17 说旋翼"essentially no structural redundancy"；p.27 说水下与手术机器人 "rely on a single or redundant set of actuators whose partial failure can, to some degree, be compensated for by the remaining healthy actuators"（逐字，"remaining operating margin" 为中心问题）；p.32 缆索机械臂利用 "the redundancy inherent in a hyper-redundant, multi-cable transmission design"。**足式、轮足、轮-腿冗余：完全未提**。 |
| control allocation / reallocation / effectiveness matrix | reallocat* 2 次（p45：正文 1、表 13 1）；control allocation 0；effectiveness matrix 0 | 仅 §8（p.45）把水下多推进器失效的"控制重分配"列为开放问题（见 §4）。"effectiveness" 本身 12 次（p17、18、25、26、27、28、40、44），都指"执行器效能损失"，如旋翼效能系数 [101]、舵效能 [115]、手术连续体 [127]，不涉及足式。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | "actuator fault" 21 次、"actuator failure" 2 次（p26）、stuck 4 次（p18、25、26、27）、lock*/seiz* 5 次（p17、25、26、28、43） | 足式相关只有表 6（p.25）三行：髋/膝电机"连续变化故障"[26]、关节电机"部分力矩失效"[87]（"Overheating, saturation-driven loss"，检测难度 High）、电池欠压 [88]。stuck 出现在水下喷口机构 [119]（"even when one active actuator becomes stuck"，p.27）和手术臂锁死电机 [105]；**足式没有"锁死/卡死/失电"类故障被讨论**。 |
| wheel*、wheeled-legged、in-wheel、rover | wheel 61 次（多在 p14，16 次，及 p30、41、53）；wheeled-legged / wheel-legged 0；in-wheel 0；rover 6 次（p33、34、41、56） | 轮式部分（§4.2, p.14–15）全是单一轮式小车：Mecanum、差速、全向 AGV；故障是轮毂轴承、电机、编码器、IMU；"fault signatures are entangled with its ongoing motion"（p.14，故障特征与运动纠缠）。p.34 提到行星车 MMX 的 locomotion subsystem FDIR（[135]）。**轮足混合平台：未提**。 |
| legged / quadruped / hexapod / walking / locomotion | 见 §6 末条 | 足式细节见 §2、§3。"locomotion" 出现处（p10、15、16、21、27、33、34、41、56）主要在 "locomotion dynamics"（p.10）、"Locomotion couples all four limbs mechanically"（p.16，图 5 说明）、行星车 "locomotion subsystem"（p.34）。 |
| diagnosab* / isolab* / detectab* / identifiab* | 5 次（p20、23、26、30、34） | 都是一般用法，如 p.20 "a fault that produces no detectable signal is, for practical purposes, invisible to any of the diagnostic methods surveyed"；p.34 "the fault type is typically assumed to be identifiable from data alone"。**未见形式化的可诊断性/可隔离性分析（F7）**。"isolat*" 13 次，多数指"隔离某故障"，如 p.15 "isolating a single faulty joint especially difficult"。 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI error | false positive 2 次（p19，人形，见下）；misdiagnos* 0；missed detection 0；false alarm 0 | 只有人形："zero false-positive rate"（[122]，p.19）和 "reduces false positives compared to any single sensing modality alone"（[123]，p.19）。**足式部分没有误报/误诊/漏检数字；全文没有"误诊对闭环的影响"（F8）的讨论**。检测延迟：只在水下 [113] 提到 "a substantial lag between fault occurrence and detection"（p.28）；"Detection-to-occurrence time lag" 列在表 6（p.25）。 |
| learning-based / reinforcement learning FTC | "reinforcement learning" 6 次（p10、34、51、53、55、56） | 与 FTC 有关的仅 [115]（水下 RL 自触发滑模容错，p.18、27，表 12 "RL self-triggered sliding-mode"）和 [132]（机械臂抓取元强化学习，p.34）；足式学习型容错是 GRU 检测 + 自适应控制器（[87]），不是 RL。**RL 学出的足式容错策略：未提**。 |

足式相关结论：表 11（p.40）把足式三篇记为 [26]（S/A，TimeGAN + GRU-FTC，Yobogo 四足）、[87]（A，GRU-FTC，Unitree A1）、[88]（A，GRU + 注意力，五台四足）。全部为**有物理机器人的检测/识别/估计类**工作；在本综述的入选标准下，纯仿真的 RL 足式容错（例如把故障注入仿真训练策略）被排除，所以综述"足式 FTC 很少"这一印象部分来自它自己的排除标准，而不是证明这个领域没有仿真研究。

## 7. 可信度标注
- 读的版本：Preprints.org v1 PDF，**未经同行评审的预印本**，发布日期 2026-09-29。引文来自 R_P02.txt 的 pdftotext 输出；页码为 PDF 页（比页眉的 "N of 56" 大 1）。
- 精读的页：1–11、14–19、23–28、34–35、37–38、40–47；略读：12–13、20–22、29–33、36、39；参考文献只抽查了 [24]–[26]、[87]–[89]、[101]、[115]、[122]–[124]、[135]。附录检索式（p.47–48）只看了开头。
- 无法核实/需要注意：
  - [89] 的说明为 "a related tracked and simulated legged platform"，而 §3 的入选标准明确排除纯仿真论文（表 1）。综述没解释这篇为什么入选或是如何同时满足"物理平台"与"仿真足式"，我们没有读 [89]，其实验平台与方法未核。
  - 表 4 的"6 篇足式"与表 11 的足式条目（[26]、[87]、[88]，加 §4.3 中的 [89]、[28]、[29]）不完全一一对应；本卡只按表 11 的 3 篇与 §4.3 的描述写。
  - 表 11 里 [26] 的"Yobogo quadruped"、[87] 的"Unitree A1"来自表格，本卡未对照原论文。[87] 是否在真机还是仿真里验证，综述的表格只写了平台名，未见"simulation/real"标注。
  - 综述承认使用 AI 辅助起草；§4–§5 多处以"某作者做了 X"逐篇叙述，没有方法间的定量对比（也没有跨足式论文的精度、延迟数字）。我们没有看到任何关于 FDI 延迟、误诊对闭环影响的数字。
  - 本卡的足式信息全部来自综述对 [26]、[87]、[88]、[89] 的转述，不是对这些原论文的核实。
