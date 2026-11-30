# 查新报告：足式/轮足 RL 中"识别故障执行器并针对性适应"（基于 GRAM 分组不确定性）

检索日期：2026-11-27。工具：网页检索 + arXiv 摘要页抓取，**多数条目只核到摘要页/检索摘要，未读全文**；凡未核实处标"未核实"。
检索关键词（英文）：random joint masking; fault-tolerant quadruped locomotion; joint failure / motor failure reinforcement learning; actuator degradation legged; teacher-student fault estimation; wheel-legged / wheeled-legged fault tolerant; Go2-W / ANYmal on wheels actuator failure; epistemic uncertainty ensemble OOD legged; GRAM citations; FDI legged robot。
范围限制：未使用 Google Scholar / Semantic Scholar 引用图，GRAM 后续引用**未能查到**（不等于不存在）；未检索 Swiss-Mile / Ascento 的专门文献库；未逐篇核实 IEEE Xplore 正式页。

## 0. 先说明与 GRAM 本身的事实

- GRAM: Queeney, Cai, Schperberg, Corcodel, Benosman, How. IEEE RA-L 2026（vol.11, pp.2218-2225，DOI 10.1109/LRA.2025.3641155）；arXiv 2412.04323；平台 Unitree Go2（Isaac Lab + 实机）；官方代码 github.com/merlresearch/gram（MERL 页面）。已查到：用历史观测量化部署环境不确定性，不确定性高时把隐变量偏向鲁棒特征 ★。**其不确定性是单一标量**（本研究点的出发点），摘要层面未涉及故障识别。（只核了摘要和检索摘要）

## 1. RL 足式机器人执行器/关节故障容错（逐篇）

| # | 标题 / 作者 | venue+年份（核实） | 识别具体故障关节 | 不确定性 | 中途故障 | 平台 | 开源 | 与本点异同 |
|---|---|---|---|---|---|---|---|---|
| 1 | Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking, Kim, Shin, Kim; arXiv 2403.00398 | ICRA 2024（检索源称 pp.9751-9757，IEEE Xplore 页未直接核到，**半核实**） | **是**：关节状态估计器对每个关节判 正常/受损（观测历史） | 未见 | 未核实 | Go1 实机 | 项目页 sites.google.com/view/learning-impaired-joints-loco；代码未核实 | 已做"识别坏关节+适应"，但是确定性分类，无不确定性、无软切换 |
| 2 | Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped Robots, Hou et al.; arXiv 2402.08996 | ICRA 2024（arXiv 评论 "ICRA2024 Accepted"） | 部分：感知"断电/锁死"两类故障并切换对应策略（每类一策略） | 未见 | 未核实 | SOLO8 实机 | 未见 | 故障类型分策略切换，无不确定性 |
| 3 | DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains, Lee et al.; arXiv 2502.05817 | ICRA 2025（检索称 accepted） | **是**：FEMNet 估计二值关节故障向量并调制策略隐层 | 未见 | 未核实 | 四足，实机（后腿故障） | dreamflex.github.io（项目页；代码未核实） | **与本点"识别+适应"最接近的已发表工作之一**；无不确定性、无轮足 |
| 4 | Saving the Limping: Fault-tolerant Quadruped Locomotion via RL, Liu, Zhang, Yin, See; arXiv 2210.00474 | **仅 arXiv（页面称投 RA-L，未查到正式发表）** | 关注关节锁死；师生框架；是否显式识别：未核实 | 未见 | 未核实 | Unitree 四足实机 | 仅视频页 | 早期锁死工作，预印本 |
| 5 | Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios (ADAPT), Wu et al.; arXiv 2312.17606 | DAI'23 会议（arXiv 评论 + DOI 10.1145/3627676.3627686，次级会议） | 未明确 | 未见 | **是**（"sudden joint actuator faults"） | A1 实机 | 未见 | 统一策略应对退化，无显式识别/不确定性 |
| 6 | AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control, Xu et al.; arXiv 2503.21401 | 预印本 | 否（每种故障一教师→蒸馏学生） | 未见 | 未核实 | Go2 实机，最多 4 关节 | 未见 | Go2 平台相同，但无识别/不确定性 |
| 7 | UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions, Qiu et al.; arXiv 2502.03035 | 预印本 | 摘要层面称不需先验故障信息，细节未核实 | 未见 | 未核实 | 未明确（腿足+人形） | 声称将开源 | 掩码训练思路，同 #1 |
| 8 | Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion, Turrisi, Pali, Oneto, Semini; arXiv 2606.25965 | 预印本（2026-06） | 部分：用故障诊断信息选专家（一次检索摘要称含"从近期状态历史识别故障执行器"的模块，PDF 未能解析，**未核实**） | 未见 | 未核实 | 四足，Isaac Lab | github.com/iit-DLSLab/fault-locomotion-isaaclab | **近期最相关预印本**："识别→选专家"，与"分组不确定性→退回保守"思路不同 |
| 9 | Joint-Health-Aware RL for Robust Robot Control Under Actuator Degradation, Zhang, Wang, Zuo; arXiv 2610.41348 | 预印本（2026-10-30） | **是**：连续的逐关节健康向量，HealthNet 估计，策略把力矩转给健康关节 | 摘要未提 | 未核实 | **仅仿真**：Walker、Go2、Cassie、Panda | 未见 | 最新、与"识别哪个执行器+针对性适应"重叠度高；无不确定性/软切换/轮 |
| 10 | Learning Fault-Tolerant Locomotion with Adaptive Gait Timing, Gravina et al.; arXiv 2608.07328 | **IROS 2026（arXiv 页称 accepted）** | 否（隐式，潜变量对齐） | 未见 | 未核实 | 68 kg 四足实机 | 未见 | 隐式适应+可学步频，无识别/不确定性 |
| 11 | TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards, Lee et al.; arXiv 2602.05596 | **ICRA 2026（arXiv 页称 accepted）** | **是**：在线关节状态分类 | 未见（置信度未讨论） | 未核实 | TOCABI 人形实机 | 未见 | 识别+适应，双足；无不确定性 |
| 12 | FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation, Zhong et al.; arXiv 2606.24466 | 预印本 | **是**：Fault Estimator 估计故障关节 | 未见 | 未核实 | 腿式机械臂实机 | 未见 | 同类识别+适应 |
| 13 | Learning-Based Fault Detection for Legged Robots in Remote Dynamic Environments, Stewart-Height, Jahagirdar, Matni; arXiv 2604.03397 | 预印本 | 检测单肢故障（离线学习） | 未见 | 未核实 | 四足 | 未见 | 偏检测 |
| 14 | Meta RL for robust quadruped locomotion under joint failures, Wu et al. | PLoS One 21(10):e0361099, 2026（已发表，非顶会） | 隐式（潜变量），作者把"改进故障识别"列为未来工作 | 无量化 | 否（先探测再部署） | 仅仿真 12-DoF | 数据在 protocols.io | 说明"显式识别"仍被认为是开放点 |
| 15 | RL with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control; arXiv 2111.10005 | 检索结果中出现，**venue/作者未核实** | 未核实 | 未核实 | 未核实 | 未核实 | 未核实 | 早期（2021）故障课程随机化 |
| 16 | Adaptive Compensation for Robotic Joint Failures Using POMDP RL, Pham et al.; arXiv 2409.14435 | 预印本 | 否（隐式） | 无 | 未核实 | Franka 机械臂 | 称已开源 | 机械臂非足式 |

要点：**"识别具体故障关节 + 针对性适应"已有多篇（#1、#3、#9、#11、#12，另 #8 部分）；其中 #1(ICRA24)、#3(ICRA25)、#11(ICRA26) 为顶会已发表/接收。**

## 2. 不确定性 / OOD 检测用于运动控制的故障检测或模式切换

- RAPT: Model-Predictive OOD Detection and Failure Diagnosis for Sim-to-Real Humanoid Deployment, Munn et al.; arXiv 2602.01515；预印本；50 Hz 自监督监测，逐维度预测偏差信号，OOD 检测 + 失败原因诊断（21 类，75%）；人形；有代码页。**与本点异同**：用于检测/诊断，非执行器组级软切换到保守策略。
- Task-Conditioned Uncertainty Costmaps for Legged Locomotion, arXiv 2605.00261；预印本；基于集成/MC dropout 的认知不确定性，面向地形足点，不是执行器故障（仅检索摘要，未核实细节）。
- Uncertainty-aware Latent Safety Filters (UNISafe), arXiv 2505.00779；预印本；集成分歧 + 回退策略，Franka 机械臂，非足式。
- Safe Domain Randomization via Uncertainty-Aware OOD Detection and Policy Adaptation, arXiv 2507.06111；预印本；未核实细节。
- Breaking the Epistemic Trap（arXiv 2605.26627）：仿真运动，复合不确定性系数，非执行器级。
- 结论：**未查到**"按执行器组分组的认知不确定性 → 仅对不可信组回退"的工作；未查到不等于不存在。

## 3. 轮足机器人故障容错

- 在 Go2-W / ANYmal on wheels / Swiss-Mile / Ascento 上，用 "wheel-legged fault tolerant / actuator failure / reinforcement learning" 等关键词，**未查到**专门做执行器故障容错的 RL 工作（多次检索均只回到四足/双足/轮式移动机器人结果）。
- 相邻：Enabling robustness to failure with modular field robots, Cordie et al., Frontiers in Robotics and AI 11, 2024（已发表，DOI 10.3389/frobt.2024.1225297）：模块化野外机器人，通过改变瞬心/步态风格及弹出故障模块应对执行器失效；轮式/模块化，非 RL、非腿轮冗余，仅摘要核实。
- Fault-Tolerant Control for Heavy-Duty Wheeled Mobile Robots, arXiv 2502.03278；Fault Tolerant Control of Mecanum Wheeled Mobile Robots, arXiv 2512.06444；均为纯轮式、预印本（venue 未核实）。
- 注意：检索引擎在一次回答中曾把 RAPT/2604.03397 描述成"四足轮式 loose wheel 主动诊断"，经抓取核对**该描述与这两篇不符，不予采信**。

## 4. GRAM 后续引用工作

- **未能查到**任何引用 GRAM 的工作（未使用 Google Scholar / Semantic Scholar 引用图；建议用户自行在 Semantic Scholar 查 2412.04323 的 citations）。上面所有故障类论文中，未发现提及 GRAM 的证据（多数只核了摘要）。

## 5. 经典 FDI + 容错控制（说明"老问题"）

- Reconfiguration of a four-legged walking robot for actuator faults（bond graph + 解析冗余关系产生残差，隔离后重构），SpringSim 2010，作者未核实（检索摘要）。
- Fault detection, isolation and reconfiguration of a bipedal-legged robot（bond graph/ARR，仿真+硬件），2019（学位论文/英国图书馆条目，作者未核实）。
- Yang J.M., Tripod Gaits for Fault Tolerance of Hexapod Walking Machines with a Locked Joint Failure, 2005（六足，已知故障假设，venue 未核实）。
- 另：SAGE 2017 顺应四足自由摆动执行器失效文章（journals.sagepub.com/doi/full/10.1177/0959651817743410，作者/刊名未核实）。
- 说明：经典做法"检测→隔离→重构"，早于 RL；"识别故障执行器"本身不是新问题。

## 6. 结论

**(a) 已有人做的部分**
- "RL 足式机器人 + 识别坏关节 + 适应"：**重叠度高**（#1、#3、#9、#11、#12）。仅靠"识别哪个执行器坏了"不能作为创新点。
- 师生/特权信息框架、关节掩码训练、故障向量调制策略：重叠度高。
- 用不确定性/OOD 检测做运动控制监控：重叠度**中**（RAPT 等有，但不是逐执行器组、不是软切换）。
- 轮足 + 执行器故障 + RL：**未查到**（重叠度低，但为未查到而非已证无）。

**(b) 尚未被做（本次检索范围内未查到）、可作新意的部分**
1. 把 GRAM 式 epistemic 不确定性**按执行器组分解**，只对不可信组退回保守/鲁棒（对比现有的"硬分类"或"整体隐变量"）。
2. 不确定性驱动的**软切换**与**未见过故障（OOD 故障组合）**的泛化：现有识别类方法（#1、#3、#9）多为训练分布内的故障假设。
3. **轮足腿-轮冗余**下的故障策略（轮坏用腿走、腿坏多靠轮）：未查到。
4. 以上均需自行在 Semantic Scholar / Google Scholar 复核后再写入论文创新点。

**(c) 必须对比的 2–3 篇**
1. Random Joint Masking（ICRA 2024，Go1）：显式关节状态估计，最经典基线；
2. DreamFLEX（ICRA 2025）：故障向量估计 + 调制，若有代码优先复现；
3. GRAM 原版（标量不确定性，有开源）：消融"标量 vs 分组"；
可选补充：Joint-Health-Aware RL（arXiv 2610.41348，预印本，无代码，复现成本高）、MoE-RL（有代码，预印本）。

## 7. 局限

- 绝大部分条目只核实到摘要页，"是否中途故障""是否开源"多为"未核实"。
- 预印本与已发表已分别标注；ICRA 2026/IROS 2026 的接收状态来自 arXiv 页面自述，未在会议官网核对。
- 未使用引用图谱工具，故第 4 项为空缺。
