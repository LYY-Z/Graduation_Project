# 系统查新（应用侧）：足式/轮足机器人执行器故障容错（RL）

检索日期：2026-11-30。本文件在 fault_identification_check.CN.md（2026-11-27）与 fault_tolerance_baselines.CN.md 的基础上补做引用链追踪与关键词检索，**已核实内容不重复**，只列新增与修正。
可信度约定：「摘要」= 仅读到 arXiv 摘要；「检索」= 仅读到检索摘要/元数据；「未核实」= 无法确认。**本次没有读任何新论文全文。**

## 1. 检索记录

### 1.1 引用链（Semantic Scholar Graph API，/citations 与 /references，均成功）

| 种子 | 被引条数（API 返回） | 与主题相关的新发现 |
|---|---|---|
| GRAM 2412.04323 | 8 | **没有任何一条是故障容错论文**。最相关：TriAdapt（人形多来源动力学变化，ICEAR 2026，仅元数据，未核实）、Task-Conditioned Uncertainty Costmaps（地形足点，非执行器）。 |
| RJM 2403.00398 | 12 | SG-CPG、FT-CPG（RA-L 2025）、Fail-Active/DEFT（机械臂）、Residual Fault Adaptation（灵巧手）、"unified fault-tolerant gait policy under single-joint sudden free-swinging failures"（Artificial Life and Robotics 2026）、Joint-Health-Aware、FT-WBC、TOLEBI、DreamFLEX、IROS26 Gait Timing |
| DreamFLEX 2502.05817 | 12 | Higher-Order Morphology Priors（IROS 2026 workshop）、SG-CPG、"Physics-Informed Ensemble Learning for Hierarchical Fault Diagnosis in Quadruped Robots"（Results in Engineering 2026，非 RL 控制）、P3、鼠蟋蟀四足单腿缺失（Advanced Bionics 2026）等 |
| TOLEBI 2602.05596 | 1 | 仅 Residual Fault Adaptation（机械手） |
| Multi-Task AFTC 2402.08996 | 19 | "Learning-Based Fault Identification and FTC for Quadruped Robots With Small Samples"（IEEE TIE 2026，仅元数据）、LocoFormer 之外无新 RL 工作；另有 Meta RL motor stuck 等 |
| Saving the Limping 2210.00474 | 13 | **Meta RL of Locomotion Policy for Quadruped Robots with Motor Stuck**（Chen 等，IEEE TASE 2024，DOI 10.1109/TASE.2024.3424328，已正式发表）、Residual Meta-RL（ICUS 2023）、CAPABLE（机械臂 VLA） |
| ADAPT 2312.17606 | 11 | Fault Joint Detection and Adaptive FTC … Joint Partial Failures（RA-L 10(10):10234-10241, 2025，Liu, Wang, Li, Zhu, Ding；仅元数据，未读摘要）、PLoS One 元 RL |
| 2111.10005 / 2608.07328 / 2606.24466 / 2609.25687 / 2610.41348 | 若干 / 3 / 0 / 0 / 0 | 无新增相关 |
| 参考文献 /references | RJM 33 条、DreamFLEX 约 47 条、TOLEBI 约 38 条、GRAM 约 50 条 | 早期工作：Fault-tolerant gaits locked joint (Yang 2006)；Reliability Reward 未知电机故障（ICIRA 2024，仅元数据）；Towards Fault-tolerant Quadruped Locomotion with RL（CAI 2024）；CERBERUS 等。GRAM 参考文献里无故障容错工作。 |

引用数来自 API 返回当日，不代表完整。

### 1.2 关键词检索

Semantic Scholar 搜索接口大量返回 429，**Q1–Q9、Q11、Q13 失败**（仅 Q10、Q12、Q14、Q15 成功）；改用 arXiv API（限定 2024-01 至今）补齐，并以引用链弥补。

| 编号 | 关键词 | 来源 | 命中 | 筛出（与主题相关） |
|---|---|---|---|---|
| A1 | fault-tolerant + locomotion + reinforcement | arXiv | 4 | 4（Gait Timing、MoE、TOLEBI、AcL） |
| A2 | "joint failure" + quadruped/legged | arXiv | 1 | 1（SGMA） |
| A3 | "motor failure" + quadruped/legged/biped | arXiv | 1 | 1（LocoFormer） |
| A4 | "actuator failure" + legged/quadruped | arXiv | 4 | 2（MoE、FT-WBC） |
| A5 | damaged leg locomotion learning | arXiv | 7 | 2（UMC、2604.03397）；Hebbian plastic NN（形态损伤，低） |
| A6 | "locked joint" + legged | arXiv | 0 | 0 |
| A7 | "fault-aware" + locomotion | arXiv | 3 | 3（均已知） |
| A8/A9 | wheel-legged/wheeled-legged + fault/failure | arXiv | 6 | 0（均为导航/规划等，无故障容错） |
| A10 | wheeled quadruped + actuator/joint/motor failure | arXiv | 0 | 0 |
| A11 | "actuator degradation" + legged/quadruped | arXiv | 3 | 3（Morphology Priors、SG-CPG、Gait Timing） |
| A12 | "joint malfunction" + legged | arXiv | 1 | 1（UMC） |
| A13 | fault + Go2 + reinforcement | arXiv | 2 | 2（Joint-Health-Aware、AcL） |
| A14 | fault + uncertainty + legged + policy | arXiv | 0 | 0 |
| A15 | anomaly + legged + policy + adaptation | arXiv | 0 | 0 |
| A16 | "hybrid locomotion" + fault/failure/malfunction | arXiv | 0 | 0 |
| A17 | "limb loss"/"leg loss" + locomotion | arXiv | 8 | 0（人体/假肢） |
| A21 | fault + legged + wheel + reinforcement | arXiv | 0 | 0 |
| A22 | wheel-legged + RL + robust/adaptation/slip/disturbance | arXiv | 15 | 0 与故障相关（全是导航、能效、摩擦、避障） |
| A23–A27 | motor failure quadruped policy；fault+quadruped+RL；fault+humanoid+RL+joint；joint failure humanoid；fault diagnosis legged policy | arXiv | 0/3/2/1/1 | 0 新增 |
| A28/A29 | OOD / epistemic uncertainty + locomotion | arXiv | 2/3 | PROOF（概念邻居）、Costmaps（非执行器） |
| A31–A38 | payload + joint failure；unseen joint fault；zero-shot actuator fault；sudden fault；omni-wheel wheel failure；in-context embodiment failure；damage legged adaptation；resilient legged RL | arXiv | 2/0/1/0/5/1/0/0 | 0 新增（SGMA、LocoFormer 重复命中） |
| Q10 | hybrid locomotion mode switching failure legged wheeled | S2 | 161 | 0（机构/规划类） |
| Q12 | actuator fault estimation sim-to-real legged | S2 | 2 | 1（RA-L 2025 Fault Joint Detection） |
| Q14 | fault-tolerant wheeled-legged locomotion | S2 | 42 | 1：Fault tolerant control for displacement sensor fault of wheel-legged robot based on deep learning（WRC SARA 2018，传感器故障，非 RL 执行器，低）；其余为六足/三足经典步态 |
| Q15 | epistemic uncertainty legged OOD fallback | S2 | 2 | 同 A28 |
| 补充 | 网页检索：TriAdapt、Rapid Embodiment Adaptation 等 | WebSearch | - | Rapid Embodiment Adaptation、Residual Recovery 2603.07775、Cerebellar 2602.07227 |

注：A30（misidentification 等）关键词被 arXiv 全文匹配污染（返回天文/粒子物理），无效，已弃。
经典元学习（未单独重查，来自 GRAM/RJM 参考文献链确认）：Cully 等 Nature 2015（Robots that can adapt like animals）、Nagabandi 等 ICLR 2019（Learning to Adapt in Dynamic, Real-World Environments through Meta-RL，S2 在 GRAM 参考中出现）。二者是"受损机器人快速适应"的经典，非 RL 足式容错的对手，作背景引用。

## 2. 逐篇相关论文（新增 / 修正）

已在前两份笔记中核实的（RJM、DreamFLEX、TOLEBI、AcL、UMC、MoE、Joint-Health-Aware、FT-WBC、2604.03397、Hou 2402.08996、ADAPT、Saving the Limping、Gait Timing、Meta RL PLoS One）不再重复，仅在 §3 统一评级。以下为新增。

列：故障类型 / 时机 / 识别具体关节 / 不确定性 / 测非故障变化误判 / 平台 / 开源。

| # | 论文 | venue | 链接 | 关键事实（来源） | 重叠度 |
|---|---|---|---|---|---|
| N1 | **Rapid Embodiment Adaptation for Quadrupedal Locomotion**，Li, Ai, Bohlinger, Peters, Su, Christensen | arXiv 2608.01506（2026-08），预印本 | arxiv.org/abs/2608.01506 | 关节限位变化（含完全锁死一条腿）+ 躯干质量变化（5 kg 负载）；适配模块在 0.5 s 内显式识别硬件变化；Go2 实机，非适应方法失败。**显式识别、同时覆盖"故障类"与"负载类"**；未见不确定性、未见分来源门控、是否测"正常机器人被误判"未核实；开源未核实（摘要） | **高**（对"负载 vs 故障""识别慢"同一问题域，但方案是显式参数识别） |
| N2 | SG-CPG: Severity-Gated CPG … Continuous Actuator Degradation，Kosta, Roy | arXiv 2609.25687（2026-09），预印本 | arxiv.org/abs/2609.25687 | 连续退化（力矩上限/增益），Go2 仿真 + 实机（28/29 次通过，最大 93% 小腿力矩退化）；"严重度门控"：冻结健康策略 + 残差门 + 幅值门；故障腿由严重度驱动。**门控的是"退化程度"，不是"不确定性/来源可信度"**；是否识别关节：严重度输入含逐腿信息（摘要）；不测环境变化误判；开源未核实 | **中-高**（Go2、门控 + 保守回退形式相近，但信号不同） |
| N3 | LocoFormer: Generalist Locomotion via Long-context Adaptation，Liu, Pathak, Agarwal | CoRL 2025（arXiv 2509.23745，评论称 accepted） | arxiv.org/abs/2509.23745 | 通用多机型，含**轮式与足式**机器人，抗大扰动：重量变化与电机故障；隐式长上下文适应，无识别、无不确定性（摘要） | 中 |
| N4 | Symmetry-Guided Memory Augmentation (SGMA)，Bao, Li, As, Krause, Hutter | arXiv 2502.01521，预印本（发表状态未核实） | arxiv.org/abs/2502.01521 | 多任务含关节故障与负载变化，四足/人形，仿真 + 实机四足；记忆隐式推断；无不确定性 | 低-中 |
| N5 | Meta RL of Locomotion Policy for Quadruped Robots With Motor Stuck，Chen, Li, Lu, Wang, Xiong | **IEEE TASE 2024**（DOI 10.1109/TASE.2024.3424328，检索核实）；前身 ICUS 2023 | doi.org/10.1109/TASE.2024.3424328 | 电机卡死（锁死）；上下文编码器 + RAG 提供策略；仿真 + 实物；无不确定性；摘要层面 | 中 |
| N6 | FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots | IEEE RA-L 2023（S2 元数据） | - | DreamFLEX 的基线；作者未核（Luo 等据 baselines 笔记）；未读摘要 | 中（已被 DreamFLEX 比过） |
| N7 | FT-CPG: Learning CPGs for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures，Zhang, Hua, Qiu, Ding（据 FT-WBC 参考文献，作者待核） | IEEE RA-L 2025（元数据） | - | **多关节**故障、CPG；摘要未读，识别/不确定性**未核实** | 中（未核实，需读摘要） |
| N8 | Fault Joint Detection and Adaptive FTC of Legged Robots Under Joint Partial Failures，Liu, Wang, Li, Zhu, Ding | IEEE RA-L 10(10):10234-10241, 2025（researchr 页核实） | researchr.org/publication/LiuWLZD25 | 题目显示**故障关节检测 + 自适应容错**；是否 RL、是否不确定性：**未核实**（TOLEBI 引用） | 中（未核实） |
| N9 | Learning a unified fault-tolerant gait policy under single-joint sudden free-swinging failures | Artificial Life and Robotics 2026 | - | 突发单关节自由摆动；仅元数据，未读 | 低-中（未核实） |
| N10 | Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward | ICIRA 2024 | - | "未知电机故障"，奖励设计；仅元数据 | 低-中（未核实） |
| N11 | Stability-Aligned Residual Adaptation for Rapid Recovery from Dynamics Shifts，Jayasinghe 等 | arXiv 2603.07775，预印本 | arxiv.org/abs/2603.07775 | 冻结 RL 策略 + 残差；**中途**执行器/质量/接触变化；"稳定对齐门"调节残差权限；Go1/Cassie/H1 仿真；不显式识别；**关注恢复时间（对应"识别慢"）**；未见按来源分组 | 中 |
| N12 | Cerebellar-Inspired Residual Control for Fault Recovery | arXiv 2602.07227，预印本 | arxiv.org/abs/2602.07227 | MuJoCo 基准（HalfCheetah/Humanoid）执行器/动力学/环境扰动；保守元自适应抑制不必要干预；非足式真机 | 低 |
| N13 | PROOF: Perceptive Robustness via OOD Fallback for Legged Locomotion，Wang 等 | CoRL 2026（arXiv 2611.18305 评论称） | arxiv.org/abs/2611.18305 | **概念邻居**：学生输出带不确定性的外感知特征，OOD 时抑制并退回本体感觉策略，Go2 实机。针对**视觉**来源，不是执行器；可作"按来源不确定性→退回保守"的先例 | 低（主题不同；但对"分源回退"新意有削弱作用，需引用） |
| N14 | Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation | IROS 2026 workshop（arXiv 2610.10934） | arxiv.org/abs/2610.10934 | Go1，图神经网络演员，无识别，仿真 | 低 |
| N15 | Physics-Informed Ensemble Learning for Hierarchical Fault Diagnosis in Quadruped Robots | Results in Engineering 2026 | - | 故障诊断，非 RL 控制；只见元数据 | 低 |
| N16 | Residual Fault Adaptation（手，2609.17404）；DEFT（臂，ICRA 2026，2602.02895）；CAPABLE（VLA，2610.11971）；Test-Time Adaptation of Manipulation Policies Under Actuator Degradation（2609.36182） | 预印本/ICRA | - | 非足式，作旁证：整个"执行器故障自适应"趋势很热，运动之外也有 | 低 |
| N17 | Fault tolerant control for displacement sensor fault of wheel-legged robot based on deep learning | WRC SARA 2018 | - | 轮腿**传感器**故障，非 RL、非执行器 | 低 |

## 3. 重叠度汇总（含前两份笔记已核实的）

- **高**：RJM、DreamFLEX、TOLEBI、Joint-Health-Aware、FT-WBC（识别坏关节并适应）；MoE-RL（识别→选专家）；**N1 Rapid Embodiment Adaptation（新）**；N2 SG-CPG（新，门控形式）。
- **中**：Hou 2402.08996、N5 TASE、N6 FT-Net、N7 FT-CPG、N8 Fault Joint Detection、UMC、AcL、N11 稳定对齐残差、N3 LocoFormer、Gait Timing、ADAPT。
- **低**：其余。

## 4. 结论

### (a) 重叠度"高"的工作逐条说明

- **RJM / DreamFLEX / TOLEBI / FT-WBC / Joint-Health-Aware**：重叠在"显式或半显式识别哪个执行器有问题，并据此调制策略"。我们的"识别"不是新意。它们都没有不确定性与回退。
- **MoE-RL**：重叠在"诊断→专家"；是硬选择，不是不确定性。
- **N1 Rapid Embodiment Adaptation（最需警惕）**：同一平台（Go2），同时处理"锁死腿"（故障）和"5 kg 负载"（环境类变化），主张 0.5 s 内识别（正面处理"识别慢"）。重叠在**问题陈述**（区分负载与故障，且快速）。差异：它用显式参数辨识，两类变化被统一为"embodiment 参数"，并不是让不可信来源回退到保守模式；是否检验了误判未核实。
- **N2 SG-CPG**：重叠在"冻结健康策略 + 门控残差，Go2，连续退化"。差异：门控信号是严重度而非来源可信度；仅单关节退化腿，未见轮足。
- 一个微妙削弱点：**PROOF（N13）**已把"不确定性→抑制不可信输入→退回保守行为"用于视觉来源；我们的新意必须强调**应用到执行器分组 + 故障训练的保守模式**，而不是"分来源回退"这一泛化想法本身。

### (b) 仍未被覆盖的部分（证据：本次检索范围内未查到，不等于不存在）

1. **GRAM 的引用列表（8 条）没有任何故障容错工作**，A14（fault+uncertainty+legged+policy）、A15、A21 命中 0；即"在 GRAM 上加故障训练"与"按执行器来源分解 epistemic 不确定性"**未见先例**。
2. **轮足 + 执行器故障 + RL**：A8/A9/A10/A21/A22 与 Q14 共数十条命中，无一篇是轮足执行器故障容错；唯一相邻是 2018 年传感器故障（非 RL）与 LocoFormer（通用，含轮式机型，隐式）。**腿—轮冗余利用未见先例**。
3. **"环境变化被误判为故障"的误判率评测**：RJM、DreamFLEX（已全文核）都没有；N1 摘要提到负载但未核实是否做了误判对照；其余摘要未涉及。需读 N1 全文确认。
4. **"识别慢"**：N1 声称 0.5 s，N11 关注恢复时间；"用不确定性在识别尚未可信时先保守"这一机制**未见**。

### (c) 必须精读全文的论文（按优先级，≤6）

1. **N1 Rapid Embodiment Adaptation（2608.01506）**：与我们问题陈述最贴近；需核：是否测负载下误判、识别延迟的定义、是否开源、是否有不确定性。
2. **N2 SG-CPG（2609.25687）**：Go2、门控回退；需核：门控信号、是否有分腿/分来源信号、基线。
3. **MoE-RL（2606.25965，有代码）**：已有代码可作基线骨架；需核其诊断模块的细节（前笔记"未核实"）。
4. **N8 Fault Joint Detection and Adaptive FTC（RA-L 2025）与 N7 FT-CPG（RA-L 2025）**：均为已正式发表的 RA-L，摘要未读，可能覆盖"部分故障 / 多关节"；若其含误判分析，会改变新意判断。
5. **Joint-Health-Aware RL（2610.41348）**：连续逐关节健康，"可靠性"概念最接近我们的"可信度"；需核其对非故障变化的处理。
6. **PROOF（2611.18305）**：不确定性→分源回退的方法论先例，决定论文写法与引用方式。

（TOLEBI、DreamFLEX、RJM 已全文/摘要读过，作为对比基线保留，不在此列。）

### (d) 检索局限

- S2 搜索接口频繁 429，Q1–Q9、Q11、Q13 未成功；以 arXiv API（2024-01 至今，标题/摘要全文匹配，短语引号较严，可能漏掉用词不同的论文）与引用链补足，**覆盖不全**。
- 未检索 IEEE Xplore / Google Scholar / 中文库（知网、万方；国内轮足、四足故障容错可能有中文工作）。
- 新增条目 N6–N10、N15、N17 仅见元数据（题名/刊名/年），内容"未核实"；N1、N2、N11–N14 仅读摘要。
- 2026-10 之后的预印本更新很快，本报告日期之后可能出现新的重叠工作。
- 未查到不等于不存在；"未见先例"的三点均需在写论文前再复核一次。
