# 综述之后的一手论文核查：自适应、鲁棒与失败恢复的十个开放节点（2025–2026）

日期：2026-12-05。目的：综述滞后 1–2 年，逐节点查 2025–2026 年的一手论文，判断节点是"已解决 / 部分解决 / 仍开放"。

## 0. 方法与标记

- 先读仓库已核实的记录，不重复核实，直接引用：
  - `06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md`（以下简称"landscape"）
  - `04_research/novelty/fault_tolerance_check.md`、`fault_identification_check.CN.md`、`final_novelty_verdict.CN.md`、`gap_closure_search.CN.md`
  - `04_research/screening/venue_sweep_2025_2026.md`（以下简称"venue sweep"：RSS/CoRL/ICRA/IROS 2025–26 完整录用列表的人工筛选，CoRL26 和 RA-L 只有标题）、`screening/wheel_legged.md`、`candidates/pace.md`、`candidates/embodiment_scaling.md`、`candidates/asap.md`
- 再补检索：arXiv 官方 API（`export.arxiv.org`，取标题、作者、comment、journal_ref）、WebSearch、WebFetch（arXiv 摘要页）。没用 Google Scholar、IEEE Xplore 原生检索、OpenReview。
- 核实标记：
  - **[已核：arXiv 记录]**：本次用 arXiv API 取到该论文的官方元数据（标题、作者、comment/journal_ref）。
  - **[已核：arXiv 页]**：本次用 WebFetch 打开了 arXiv 摘要页。
  - **[已核：仓库 <文件>]**：仓库文件记录为已核实，本次未重核。
  - **[未核：仅检索摘要]**：只见到搜索引擎摘要。
- 状态：**正式发表** / **录用（来源：……）** / **预印本**。arXiv comment 写 "Accepted" 的记为录用；arXiv 无标注、仓库也无记录的一律记预印本。
- 作者名来自 arXiv 元数据。**单位大多没有核实**（arXiv API 不给单位），括号里的单位只供参考，引用前要核对。
- "做了什么"一栏：除非注明"全文已读（仓库）"，**都只依据摘要或 arXiv 元数据**。

---

## N1 执行器 / 接触的 sim-to-real 差距

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么（一句话） | 对节点的贡献 |
|---|---|---|---|---|---|---|
| Towards bridging the gap: Systematic sim-to-real transfer for diverse legged robots（PACE） | F. Bjelonic, F. Tischhauser, M. Hutter（ETH RSL） | 正式发表：IJRR 2026（arXiv journal_ref；仓库另核 Crossref DOI 10.1177/02783649261459628） | https://arxiv.org/abs/2509.06342 | [已核：arXiv 记录] + [已核：仓库 candidates/pace.md] | 用少量真机数据 + CMA-ES 系统辨识执行器参数，跨多种足式机器人迁移；开源 | 腿部执行器离线标定的流程已成熟、可复用 |
| Sampling-Based System Identification with Active Exploration for Legged Robot Sim2Real Learning（SPI-Active） | N. Sobanbabu, G. He, T. He 等（CMU） | 录用（来源：仓库 venue sweep 的 CoRL 2025 PMLR 列表；arXiv 无标注） | https://arxiv.org/abs/2505.14266 | [已核：arXiv 记录] | 采样式辨识 + 主动探索激励，提高辨识信息量 | 辨识数据怎么采：主动激励 |
| ASAP: Aligning Simulation and Real-World Physics for Learning Agile Humanoid Whole-Body Skills | T. He, J. Gao, W. Xiao 等（CMU / NVIDIA） | 录用：RSS 2025（arXiv comment） | https://arxiv.org/abs/2502.01143 | [已核：arXiv 记录] + [已核：仓库 candidates/asap.md] | 用真机轨迹学 delta-action 残差模型对齐仿真，再微调策略 | 处理"模型结构误差"（辨识补不上的部分），人形 |
| Actuator Dynamics Curricula for Narrow-Viability Tasks in Legged Robot Learning | K. Chakraborty 等 | 录用：CoRL 2026（arXiv comment） | https://arxiv.org/abs/2609.09492 | [已核：arXiv 记录] | 按执行器动力学设课程（摘要层面） | 执行器模型进入训练流程 |
| Extending the Speed Limit of Quadrupedal Locomotion via Refined Actuator Modeling and Adaptive Command Scheduling | Y. Tao 等 | 录用：RA-L 2026（arXiv comment，Early Access） | https://arxiv.org/abs/2609.13289 | [已核：arXiv 记录] | 细化执行器模型以提高高速运动的迁移（摘要层面） | 执行器建模在高速区仍是瓶颈 |
| Simulator Adaptation for Sim-to-Real Learning of Legged Locomotion via Proprioceptive Distribution Matching | J. Dao, A. Fern（Oregon State） | 预印本 | https://arxiv.org/abs/2604.11090 | [已核：arXiv 记录] | 匹配本体感觉分布来调仿真；不到 5 分钟真机数据拟合残差执行器模型（检索摘要） | 免标签的 real-to-sim |
| Toward Reliable Sim-to-Real Predictability for MoE-based Robust Quadrupedal Locomotion（RoboGauge） | T. Wu 等 | 录用：RSS 2026（arXiv comment） | https://arxiv.org/abs/2602.00678 | [已核：arXiv 记录] | 用 sim-to-sim 指标预测实机可迁移性 | 评估 sim-to-real 风险（也属 N8） |

旁注：另有同名 "PACE: Policy Augmentation and Compensation With Explicit Disturbance Estimation for Robust Locomotion"（arXiv 2611.27061，预印本，[已核：arXiv 记录]），**与 IJRR 的 PACE 不是同一篇**，引用时注意。

**判断：部分解决。**
- 已解决的部分：腿部电机的离线辨识（PACE）、残差对齐（ASAP）、主动采样辨识（SPI-Active）都有正式发表工作和开源代码。
- 仍开放：(1) **参数随时间漂移**（温度、老化；PACE 作者自述，见 landscape §6），离线标定不处理；(2) **接触 / 地面**的差距基本靠域随机化或隐式适应，没有见到同等成熟的接触辨识；(3) **轮电机**：venue sweep 统计 2025–26 会议中"轮足 × sim2real/辨识"为 0 篇，`wheel_legged.md` 记录几乎没人辨识轮电机响应。

**拥挤程度**：中等。venue sweep 计 sim2real/辨识标签 28 篇（人形 13、四足 6、轮足 0）。主要组：ETH RSL（Hutter）、CMU LeCAR（Guanya Shi，ASAP/SPI-Active）、Oregon State（Fern）。

---

## N2 自适应策略的 OOD 泛化；知道"估计何时不可信"

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| GRAM: Generalization in Deep RL with a Robust Adaptation Module | J. Queeney, X. Cai, A. Schperberg, R. Corcodel 等（MERL / MIT） | 正式发表：RA-L 2026（vol.11, pp.2218–2225；arXiv comment 为 Accepted，仓库核 DOI） | https://arxiv.org/abs/2412.04323 | [已核：arXiv 记录] + [已核：仓库 fault_identification_check.CN.md] | 用历史估计认知不确定性，不确定时把隐变量拉向鲁棒特征 | 本体动力学层面"适应↔鲁棒"软切换；单一标量 |
| PROOF: Perceptive Robustness via Out-of-Distribution Fallback for Legged Locomotion | S. Wang, D. Zhu, J. Lu, W. Xu, J. Wang | **录用：CoRL 2026（arXiv comment "CoRL 2026"；venue sweep 的 CoRL26 官方录用列表也有）** | https://arxiv.org/abs/2611.18305 | [已核：arXiv 页] | 学生带不确定性估计外感知特征，OOD 时压掉视觉、退回本体行为；Go2 + D435 | 视觉层面的 OOD 退回 |
| RENet: Fault-Tolerant Motion Control for Quadruped Robots via Redundant Estimator Networks under Visual Collapse | Y. Zhang, Q. Qian, T. Hou, P. Zhai 等 | 录用：RA-L 2025（arXiv comment / journal_ref） | https://arxiv.org/abs/2509.09283 | [已核：arXiv 记录] | 双估计器，深度传感器失效时切换输入（检索摘要） | 视觉失效时的冗余切换 |
| RAPT: Model-Predictive OOD Detection and Failure Diagnosis for Sim-to-Real Humanoid Deployment | H. Munn, B. Tidd 等 | 预印本 | https://arxiv.org/abs/2602.01515 | [已核：arXiv 记录] + [已核：仓库 fault_identification_check.CN.md] | 50 Hz 自监督 OOD 检测 + 21 类失败原因诊断（人形） | 只检测/诊断，不接控制退回 |
| REAL: Robust Extreme Agility via Spatio-Temporal Policy Learning and Physics-Guided Filtering | J. Liu 等 | 预印本 | https://arxiv.org/abs/2603.17653 | [已核：arXiv 记录] | 不确定性感知的速度估计 + EKF，压掉不可靠视觉特征（检索摘要） | 同属"视觉不可信时降权" |

**判断：部分解决（视觉层面），本体动力学层面仍开放。**
- PROOF 的状态需要更新：仓库记为"预印本 2026-11"，arXiv comment 和 CoRL26 官方录用列表都显示 **CoRL 2026 录用**。`final_novelty_verdict.CN.md` 与 landscape 里的"预印本"应改。
- 视觉 OOD 退回已经有 PROOF、RENet、REAL 三篇。本体动力学层面只有 GRAM（单一标量、整体退回）。按物理来源分开判断可信度、以及"模型自信地估错"（不确定性不升高）的情况，检索范围内没人处理（仓库的结论，本次补检未推翻）。
- GRAM 作者自述：极端 OOD 场景可能失败（landscape §6）。

**拥挤程度**：中等偏低。直接相关约 5–8 篇。组：MERL（GRAM）；PROOF 作者组（与 RENet 是不同组，RENet 和 MUJICA 有共同作者 Peng Zhai）；人形 OOD 检测（RAPT，昆士兰）。

---

## N3 部署中的在线 / 持续适应（突变、非平稳；真机微调；长上下文）

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| LocoFormer: Generalist Locomotion via Long-context Adaptation | M. Liu, D. Pathak, A. Agarwal（CMU / Skild AI） | 录用：CoRL 2025（arXiv comment；仓库核 PMLR v305 pp.532–546） | https://arxiv.org/abs/2509.23745 | [已核：arXiv 页] + [已核：仓库 embodiment_scaling.md] | 跨回合长上下文 Transformer，测试时适应形态和动力学变化，能从早期摔倒中学习 | 长上下文在线适应；算力约为普通方法 500 倍，实机无统计（landscape §5） |
| SLowRL: Safe Low-Rank Adaptation Reinforcement Learning for Locomotion | E. Daneshmand, S. Omar, G. Berseth, M. Khadiv 等 | 预印本 | https://arxiv.org/abs/2603.17092 | [已核：arXiv 记录] | 真机上用 LoRA 微调 + 学习型恢复策略限制危险探索；60 分钟真机训练（检索摘要） | 真机微调的安全性 |
| Simulation Distillation: Pretraining World Models in Simulation for Rapid Real-World Adaptation（SimDist） | J. Levy, T. Westenbroek, K. Huang 等 | 录用：RSS 2026（arXiv comment） | https://arxiv.org/abs/2603.15759 | [已核：arXiv 记录] | 仿真预训练世界模型，真机少量数据快速适应（摘要层面） | 模型基真机适应 |
| Beyond Domain Randomization: Real-World Policy Adaptation in Learned Dynamics for Legged Robots | R. Dai, S. Yang, Z. Fu, M. Lei 等 | 预印本（2026-11-23） | https://arxiv.org/abs/2611.30784 | [已核：arXiv 记录] | 在学习的动力学模型里做真机策略适应，针对负载、摩擦变化（检索摘要） | 很新，需关注 |
| LoopSR: Looping Sim-and-Real for Lifelong Policy Adaptation of Legged Robots | P. Wu, W. Xie, J. Cao, H. Lai, W. Zhang（上海交大） | 录用：IROS 2025（arXiv comment） | https://arxiv.org/abs/2409.17992 | [已核：arXiv 记录] | 真机轨迹编码成隐变量，在仿真里重建数字孪生再持续训练 | 终身适应的 sim-real 循环 |
| SHOES: Sim-to-real Hardware-adaptation via On-policy Expansion of Skills for Legged Robots | K. Tsuruhara, T.-Y. Chen, K. Kawaharazuka（东京大学） | 录用：CoRL 2026（arXiv comment） | https://arxiv.org/abs/2610.16457 | [已核：arXiv 记录] | 硬件适应的技能扩展（仅标题与元数据） | — |
| Risk-Aware RL with Bandit-Based Adaptation for Quadrupedal Locomotion | Y. Zeng, A. Dixit | 录用：ICRA 2026（来源：仓库 venue sweep 的 ICRA26 程序；arXiv 无标注） | https://arxiv.org/abs/2510.14338 | [已核：arXiv 记录] | 训练一族 CVaR 风险策略，部署时 bandit 约 2 分钟选档（venue sweep 摘要） | 部署时的低风险适应 |

**判断：部分解决。**
- 慢变化 / 回合级适应（真机微调、数字孪生循环、世界模型适应）在 2025–26 年快速增长，已不算空白。
- 仍开放：(1) **运行中突然变化**的评测普遍缺失。仓库记录指出很多工作在"回合开始就换参数"下测试，却声称能应对突变（landscape §2 第 4 条）；(2) 真机微调过程中的安全性只有 SLowRL 等少数在处理；(3) 长上下文方法的算力和实机统计不足。

**拥挤程度**：拥挤。venue sweep 的"适应"标签 51 篇（四足 18）。组：CMU / Skild AI（Pathak）、上海交大（Weinan Zhang）、Berkeley / 加州系（SimDist）、多伦多 / Mila（Berseth）、东京大学。

---

## N4 学习型运动的安全 / 稳定保证

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| CBF-RL: Safety Filtering Reinforcement Learning in Training with Control Barrier Functions | L. Yang, B. Werner, M. de Sa 等（Caltech，Ames 组） | 录用：ICRA 2026（arXiv comment） | https://arxiv.org/abs/2510.14959 | [已核：arXiv 记录] | 训练时用 CBF 过滤（人形） | CBF 进入训练 |
| Safe Execution of RL Policies Via Acceleration-Based CBF-QP Constraint Enforcement for Real-World Robotic Deployments | B. Muraccioli 等 | 正式发表：IROS 2026, pp.8500–8507（arXiv journal_ref） | https://arxiv.org/abs/2607.14488 | [已核：arXiv 记录] | 部署时用加速度层 CBF-QP 约束 RL 输出（摘要层面） | 部署时安全过滤 |
| Shield-Loco: Shielding Locomotion Policies with Predictive Safety Filtering | A. Shirwatkar, S. Sanokowski, S. Kolathaya, A. Johnson 等 | 预印本 | https://arxiv.org/abs/2606.07193 | [已核：arXiv 记录] | 运动策略的预测式安全过滤（仅标题与元数据） | 直接面向足式运动 |
| ContractionPPO: Certified Reinforcement Learning via Differentiable Contraction Layers | V. Zinage 等 | 录用：RA-L（arXiv comment "Accepted to RA-L journal"） | https://arxiv.org/abs/2603.19632 | [已核：arXiv 记录] | PPO 加可微收缩度量层，给出增量指数稳定证书，四足实机（检索摘要） | 少见的"带证书"学习型运动 |
| One Filter to Deploy Them All: Robust Safety for Quadrupedal Navigation in Unknown Environments | A. Lin, S. Peng, S. Bansal（USC / Stanford） | 录用（来源：仓库 venue sweep，ICRA26 程序中标为 T-RO 转会报告；arXiv 无标注） | https://arxiv.org/abs/2412.09989 | [已核：arXiv 记录] | 观测条件可达性安全过滤器，Go1 实机（检索摘要） | 导航层安全，非步态层 |
| Bridging Adaptivity and Safety: Learning Agile Collision-Free Locomotion Across Varied Physics | Y. Zhong, C. Zhang, T. He, G. Shi | 预印本 | https://arxiv.org/abs/2501.04276 | [已核：arXiv 记录] | 适应 + 碰撞安全结合（仅标题与元数据） | 把适应和安全放到一起 |

**判断：仍开放（形式化保证），部分解决（工程上的安全过滤）。**
- CBF/QP 过滤、可达性过滤已经从导航层走向关节/加速度层，人形上较多（CBF-RL、ResSafe CoRL26 等，见 venue sweep）。
- 对"含接触切换的全阶足式动力学"的**认证稳定性**仍很少。ContractionPPO 是唯一见到的带证书四足工作；检索摘要提到可达性验证难以扩展到大网络（arXiv 2509.19688，未核）。
- 与适应/故障结合的安全保证（例如电机故障后约束是否仍成立）**未见**。

**拥挤程度**：中等。venue sweep 的"安全/约束"标签 27 篇（四足 14、人形 10、轮足 0）。组：Caltech（Ames）、USC/Stanford（Bansal）、CMU（Shi）、IISc（Kolathaya）。

---

## N5 执行器故障 / 损伤容错（足式；轮足）

仓库已核较全（见 landscape §4、`fault_identification_check.CN.md`、`fault_tolerance_check.md`），这里只列关键和本次新增。

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains | S. Lee, I M. A. Nahrendra 等（KAIST） | 录用：ICRA 2025（arXiv comment） | https://arxiv.org/abs/2502.05817 | [已核：arXiv 记录] | 显式估计 12 维关节故障向量并调制策略 | 显式识别坏关节 |
| Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | G. Gravina, L. Rossini, C. Rizzardo, A. Laurenzi 等（IIT） | 录用：IROS 2026（arXiv comment） | https://arxiv.org/abs/2608.07328 | [已核：arXiv 记录] + [已核：仓库 fault_tolerance_check.md，PDF 全文] | 68 kg KYON，部分失电，可学步频；结论把"轮足混合系统的容错"列为未来工作 | 纯腿；点名轮足容错是开放问题 |
| Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | G. Turrisi, O. Pali, L. Oneto, C. Semini（IIT DLS） | 预印本 | https://arxiv.org/abs/2606.25965 | [已核：arXiv 记录] | 诊断故障后选专家，4 类腿级故障，有代码 | 有开源代码 |
| TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards | H. Lee, W.-J. Baek, J. Cha, J. Park（首尔大学） | 录用：ICRA 2026（arXiv comment） | https://arxiv.org/abs/2602.05596 | [已核：arXiv 记录] | 在线关节状态估计，人形实机 | 双足 |
| FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation | Y. Zhong, P. Mai 等 | 录用：CoRL 2026（来源：venue sweep 的 CoRL26 官方录用列表；arXiv 无标注） | https://arxiv.org/abs/2606.24466 | [已核：arXiv 记录] | 故障估计 + 安全姿态，腿臂系统 | 移动操作场景 |
| Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL | 作者未知 | 录用：CoRL 2026（来源：venue sweep 的 CoRL26 官方录用列表，只有标题） | 未找到 arXiv 版本 | [未核：仅录用列表标题] | 未知（只有标题） | 新的竞争者，需在 OpenReview 上补读 |
| Joint-Health-Aware RL for Robust Robot Control Under Actuator Degradation | H. Zhang, Y. Wang, Z. Zuo（天津大学） | 预印本 | https://arxiv.org/abs/2610.41348 | [已核：arXiv 记录] | 逐关节连续健康向量，只在仿真 | 连续健康度估计 |

**判断：足式已大部分解决；轮足仍开放。**
- 足式：单关节或多关节锁死、失力、运行中途故障、显式识别都已有正式发表工作（landscape §4.4）。
- 轮足：截至 2026-12-05 仍没有学习型执行器故障容错的正式发表工作（`fault_tolerance_check.md` 复查，置信度约 75%）。LocoFormer 在 Go2-W 上做过锁轮演示，但它是通用适应，没有故障机制，也没有统计。
- 仍开放的子问题：故障与非故障变化的误归因（见 N9），检索范围内没人测过。

**拥挤程度**：足式中等且在升温（venue sweep 容错标签 10 篇，2026 年预印本又增 4–5 篇）。组：IIT（DLS、HHCM 两组）、KAIST、首尔大学、天津大学、港科大（广州）/ 上海交大（FT-WBC）。轮足：几乎没人做，但 IIT 已经点名这个方向，有抢发风险。

---

## N6 跌倒恢复与正常运动一体化（一个策略：起身后接着走）

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| UniReLo: Learning a Unified Humanoid Policy from Fall Recovery to Locomotion across Diverse Terrains（早期版本名可能是 PTDL，见注） | X. Xu, Z. Chen, Y. Zhao, R. Song 等 | 预印本（v4，2026-07） | https://arxiv.org/abs/2606.08922 | [已核：arXiv 记录] | 单一本体感知策略：多地形起身 + "试探后行走"过渡接回指令行走，G1 实机（检索摘要） | 人形上"起身→接回行走"已有一体化 |
| Unified Walking, Running, and Recovery for Humanoids via State-Dependent Adversarial Motion Priors | Y. Lu, Y. Zhong, L. Zhao 等 | 预印本 | https://arxiv.org/abs/2605.18611 | [已核：arXiv 记录] | 行走、奔跑、恢复统一在一个策略里（仅标题与元数据） | 同上 |
| Learning Humanoid Standing-up Control across Diverse Postures（HoST） | T. Huang, J. Ren, H. Wang 等（上海 AI Lab） | 录用：RSS 2025（arXiv comment） | https://arxiv.org/abs/2502.08378 | [已核：arXiv 记录] | 多姿态人形起身 | 只做起身，是一体化的前置工作 |
| MUJICA: Multi-skill Unified Joint Integration of Control Architecture for Wheeled-Legged Robots | Y. Li, P. Zhai 等（复旦） | 录用：ICRA 2026（来源：仓库 venue sweep 的 ICRA26 程序；arXiv 无标注） | https://arxiv.org/abs/2605.13058 | [已核：arXiv 记录] + [已核：仓库 wheel_legged.md] | Go2-W 上一个本体策略 + 技能选择器，覆盖全向移动、爬台、倒地恢复 | 轮足上起身与行驶集成（靠选择器） |
| FR-Net: Learning Robust Quadrupedal Fall Recovery on Challenging Terrains through Mass-Contact Prediction | Y. Lu, Y. Dong 等 | 正式发表：RA-L 10(7):6632–6639, 2025（arXiv journal_ref） | https://arxiv.org/abs/2509.11504 | [已核：arXiv 记录] | 预测质量和接触，复杂地形起身 | 四足起身，不涉及接回行走 |
| Robust Fall Recovery for Armless Bipedal-Wheeled Robots Via Force-Guided Learning（FTSR） | H. Hou, Z. Yu, T. Han 等（北理工） | 录用 / 发表：RA-L 2026（arXiv comment + journal_ref） | https://arxiv.org/abs/2606.14270 | [已核：arXiv 记录] | 力引导 + 蒸馏的轮双足起身 | 轮足起身 |
| （四足一体化）Yu 等，Frontiers in Robotics and AI 2026 | 未核 | 正式发表（检索摘要称 Frontiers，2026-02） | https://pmc.ncbi.nlm.nih.gov/articles/PMC12957656/ | [未核：仅检索摘要] | A1 仿真中一个策略切换恢复、小跑、跳跑、疾驰，并能接回运动（检索摘要） | 四足一体化，但只在仿真 |

注：WebSearch 返回的 arXiv HTML 和第三方页面用的标题是 "PTDL: Multi-Terrain Fall Recovery via Phase-Terrain Decoupled Learning"，arXiv API 当前版本（v4）的标题是 UniReLo，**可能是改名**。引用时以 arXiv 最新版为准。

**判断：部分解决。**
- 人形：2026 年已有一体化策略（UniReLo、State-Dependent AMP），而且明确处理了"起身后接回行走"。
- 四足和轮足：起身大多仍是独立技能（FR-Net、FTSR、Learning to Recover），MUJICA 靠技能选择器集成；四足的一体化工作只看到仿真（Yu 等，未核）。
- 仍开放：故障下的起身与容错一体化。Kyon 论文（IROS 2026）把"统一的容错运动和跌倒恢复策略"列为未来工作（`fault_tolerance_check.md` 原文引用）。另外，恢复后真机反复摔倒的损伤问题几乎没人讨论（landscape §3.2）。

**拥挤程度**：人形拥挤、在升温；四足和轮足较稀疏。venue sweep 的跌倒/起身标签 10 篇（人形 5）。组：上海 AI Lab、各人形组（Unitree G1 平台）、北理工（轮双足）、IIT（KYON 起身）。

---

## N7 轮足混合运动的鲁棒性（Go2-W、ANYmal-on-wheels 等）

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| Learning Robust Autonomous Navigation and Locomotion for Wheeled-Legged Robots | J. Lee, M. Bjelonic 等（ETH / Swiss-Mile） | 正式发表：Science Robotics 9(89), 2024（arXiv journal_ref） | https://arxiv.org/abs/2405.01792 | [已核：arXiv 记录] | 走-驶平滑切换 + 分层导航，城市级实机 | 2024 年基线，必引 |
| A Reconfigured Wheel-Legged Robot for Enhanced Steering and Adaptability（FLORES） | Z. Song 等（港科大（广州）） | 正式发表：RA-L 11(6):7444–7451, 2026（arXiv journal_ref） | https://arxiv.org/abs/2507.22345 | [已核：arXiv 记录] + [已核：仓库 wheel_legged.md] | HIMLoco + 定制奖励，有环境、权重、部署代码 | 唯一齐全开源的轮足工作 |
| Unleashing the Agility of Wheeled-Legged Robots for High-Dynamic Reflexive Obstacle Evasion（AWARE） | Y. Zhao 等 | 正式发表：RA-L 2026（arXiv journal_ref） | https://arxiv.org/abs/2604.23761 | [已核：arXiv 记录] | 分层 RL 反射式避障，M20 实机；实机失败来自轮速/力矩饱和 | 暴露执行器饱和问题 |
| RAIWAY: A Large-Wheeled Bipedal Robot with Contact-Informed Blind Locomotion | K. Nam 等（KAIST，Hwangbo 组） | 正式发表：RA-L 11(12):15076–15083, 2026（arXiv journal_ref） | https://arxiv.org/abs/2610.33172 | [已核：arXiv 记录] | 以接触信息为特权，部署时推断 | 轮地接触推断 |
| MUJICA | 见 N6 | 录用：ICRA 2026（仓库） | https://arxiv.org/abs/2605.13058 | [已核：arXiv 记录] | Go2-W，建模 DC 电机力矩-速度极限，力矩超限从 90% 以上降到 3.5% 以下 | 执行器约束对轮足很关键 |
| Long-Distance Real-World Navigation of the Legged-Wheeled Robot Go2-W Using DRL | T. Matsuzawa 等 | 预印本 | https://arxiv.org/abs/2606.21387 | [已核：arXiv 记录] + [已核：仓库 wheel_legged.md] | Go2-W 约 2.8 km 实机，长时间行驶导致髋电机过热 | 真机长时运行暴露的热问题 |
| LocoWM: High-Precision Locomotion through World-Model-Guided Residual Adaptation | Z. Zhao 等 | 预印本 | https://arxiv.org/abs/2609.39179 | [已核：arXiv 记录] | 世界模型 + 残差，Go2-W 实机姿态扰动（检索摘要） | Go2-W 上的扰动适应 |

**判断：部分解决（基本运动），鲁棒性仍开放。**
- 基本的走-驶混合、越障、避障已有多篇 RA-L / Sci. Robot.。
- 鲁棒性层面：负载、推扰、打滑、轮电机辨识、执行器故障的系统评测几乎没有（`wheel_legged.md` U3/U4/U8）。venue sweep 统计：2025–26 会议里"轮足 × sim2real/辨识""× 安全/约束""× 学习型状态估计"都是 0 篇。

**拥挤程度**：稀疏但在增长。venue sweep 会议中轮足学习类只有 9 篇（占 2%），另有 RA-L 若干。组：ETH / Swiss-Mile、KAIST（Hwangbo）、IIT（KYON）、复旦（MUJICA）、港科大（广州）（FLORES）、DeepRobotics 用户组。

---

## N8 鲁棒性评测 / 基准

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| Toward Reliable Sim-to-Real Predictability for MoE-based Robust Quadrupedal Locomotion（RoboGauge） | T. Wu 等 | 录用：RSS 2026（arXiv comment） | https://arxiv.org/abs/2602.00678 | [已核：arXiv 记录] | 多地形、多难度的 sim-to-sim 本体指标，预测实机表现（检索摘要） | 最接近"标准化评测"的 2026 工作 |
| Rethinking Robustness Assessment: Adversarial Attacks on Learning-based Quadrupedal Locomotion Controllers | F. Shi, C. Zhang, T. Miki, J. Lee 等（ETH） | 录用：RSS 2024（arXiv comment；早于 2025，作背景） | https://arxiv.org/abs/2405.12424 | [已核：arXiv 记录] | 用对抗扰动搜索策略弱点；指出固定推扰测试覆盖太窄（检索摘要） | 方法论背景 |
| Keep on Going: Learning Robust Humanoid Motion Skills via Selective Adversarial Training | Y. Zhang 等 | 录用：AAAI 2026（arXiv comment） | https://arxiv.org/abs/2507.08303 | [已核：arXiv 记录] | 在预算内对最脆弱的状态/动作施加对抗扰动（检索摘要） | 对抗式压力测试，人形 |
| Quadrrl（软件） | Njoroge, Helal | 软件，无论文 | https://github.com/lbnmahs/quadrrl | [已核：仓库 wheel_legged.md] | Isaac Lab 2.3.2 上的多四足 / 轮足任务和"足 vs 轮"对比脚本 | 评测工具雏形，非基准 |

**判断：仍开放。**
- 没有找到面向足式 / 轮足运动、覆盖负载、摩擦、故障、推扰及其组合，并区分 ID / OOD 的公开标准化基准。各论文的指标、扰动和协议都不一样（landscape §6；`wheel_legged.md` 共同回避第 (e) 条）。
- RoboGauge 关注的是 sim-to-real 可预测性，不是扰动 / OOD 套件。对抗评测（RSS 2024）是方法，不是共享基准。

**拥挤程度**：稀疏。直接相关 2–4 篇。组：ETH RSL（对抗评测）、RoboGauge 作者组。

---

## N9 多种变化同时出现 / 区分原因

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| Disentangled Multi-Context Meta-Learning（DMCM） | S. Kim, J.-G. Kang, T. Kim, S. Hong | 录用：CoRL 2025（arXiv comment） | https://arxiv.org/abs/2509.01297 | [已核：arXiv 记录] + [已核：仓库 gap_closure_search.CN.md] | 机器人属性和地形分别用一个上下文向量；无不确定性；作者自述实时适应未完成 | 按因素分开表示的先例 |
| Rapid Embodiment Adaptation for Quadrupedal Locomotion（REA） | D. Li, B. Ai, N. Bohlinger, J. Peters 等（TU Darmstadt / UCSD） | 预印本 | https://arxiv.org/abs/2608.01506 | [已核：arXiv 记录] + [已核：仓库 final_novelty_verdict.CN.md] | 20 步历史回归机体参数（关节限位、躯干质量分开输出）；负载与关节变化**没有同时出现** | 两类变化都有，但没测组合和误判 |
| Evaluating Factor-Wise Auxiliary Dynamics Supervision for Latent Structure and Robustness in Simulated Humanoid Locomotion | C. Chamachot | 预印本 | https://arxiv.org/abs/2603.21268 | [已核：arXiv 记录] | 负结果：按因素监督**没有**得到可解码、功能上可分离的隐表示 | 说明"分开原因"并不容易 |
| Beyond Domain Randomization: Real-World Policy Adaptation in Learned Dynamics for Legged Robots | R. Dai 等 | 预印本（2026-11-23） | https://arxiv.org/abs/2611.30784 | [已核：arXiv 记录] | 针对负载、摩擦变化（检索摘要，是否同时出现、是否区分原因**未核**） | 需读全文确认 |
| MULE – Multi-Terrain and Unknown Load Adaptation for Effective Quadrupedal Locomotion | 未核 | 录用：ICRA 2026 / RA-L（来源：仓库 venue sweep，只有标题） | 未取得链接 | [未核：仅录用列表标题] | 地形 + 未知负载同时适应（按标题判断） | 两类环境变化的组合 |

**判断：仍开放。**
- 绝大多数工作每次只测一种变化。"负载 + 故障 + 低摩擦同时出现"，以及判断是哪个原因造成的，在检索范围内没有学习型运动工作系统测过（`final_novelty_verdict.CN.md` §3.1 第 2 条；本次补检未推翻）。
- 经典控制里有"故障与扰动解耦"（UIO、结构化残差），但需要精确模型，输出的是报警（landscape §4.2）。
- 需要警惕：2611.30784（11 月下旬）和 MULE 可能涉及组合变化，需要读全文。

**拥挤程度**：稀疏。直接相关不到 5 篇。组：TU Darmstadt（Peters）、DMCM 作者组（韩国）、2611.30784 作者组（与 Multi-Loco 有共同作者 S. Yang、Z. Fu）。

---

## N10 大规模预训练 / 跨形态运动策略及其鲁棒性

| 标题 | 作者 / 单位 | 出处与状态 | 链接 | 核实 | 做了什么 | 贡献 |
|---|---|---|---|---|---|---|
| One Policy to Run Them All: an End-to-end Learning Approach to Multi-Embodiment Locomotion（URMA） | N. Bohlinger, G. Czechmanowski 等（TU Darmstadt / Poznań） | arXiv 无录用标注，本次未核 venue → 记预印本 | https://arxiv.org/abs/2409.06366 | [已核：arXiv 记录] | 形态无关的编码 / 解码，一个策略控制多种足式机器人 | 跨形态架构的基础 |
| Towards Embodiment Scaling Laws in Robot Locomotion | B. Ai, L. Dai, N. Bohlinger 等（UCSD / TU Darmstadt） | 录用：CoRL 2025（arXiv comment；仓库核 PMLR v305 pp.3483–3515） | https://arxiv.org/abs/2505.05753 | [已核：arXiv 记录] + [已核：仓库 embodiment_scaling.md] | 约 1000 种形态，比较"增加形态"和"增加数据"；不含轮 | 规模化实验 |
| LocoFormer | 见 N3 | 录用：CoRL 2025 | https://arxiv.org/abs/2509.23745 | [已核：arXiv 页] | 摘要称对"重量变化和电机失效"等大扰动鲁棒；含轮式机器人，Go2-W 实机 | 跨形态 + 在线适应 |
| Multi-Embodiment Locomotion at Scale with extreme Embodiment Randomization（URMAv2） | N. Bohlinger, J. Peters | arXiv 无标注；仓库记为 Humanoids 2025 工作坊 → 记预印本 | https://arxiv.org/abs/2509.02815 | [已核：arXiv 记录] + [已核：仓库 embodiment_scaling.md] | 50 种基础型号、1000 万变体 | 更大规模随机化 |
| PolyMorph: Learning Locomotion Policy for Cross-Embodiment Adaptation | H. Oh 等（KAIST，Hwangbo 组） | 录用：RA-L（来源：仓库 venue sweep 的 RA-L Crossref 标题；arXiv 无标注） | https://arxiv.org/abs/2610.19615 | [已核：arXiv 记录] | URDF + 图 Transformer 的跨形态适应（仓库摘要级） | — |
| Scalable and General Whole-Body Control for Cross-Humanoid Locomotion（XHugWBC） | Y. Xue 等 | 预印本 | https://arxiv.org/abs/2602.05791 | [已核：arXiv 记录] | 12 种仿真人形 + 7 台实机（检索摘要） | 人形跨形态 |
| Multi-Loco: Unifying Multi-Embodiment Legged Locomotion via RL Augmented Diffusion | S. Yang, Z. Fu 等 | 录用：CoRL 2025（来源：仓库 venue sweep / value_supplement；arXiv 无标注） | https://arxiv.org/abs/2506.11470 | [已核：arXiv 记录] | 扩散先验 + 共享残差 RL，含轮双足 | 含轮的跨形态 |

**判断：部分解决（跨形态能力），鲁棒性评测仍开放。**
- 跨形态的零样本 / 少样本迁移在 2025–26 年进展很快，已不是空白。
- 鲁棒性多停在摘要里的说法（如 LocoFormer 的"电机失效"），缺少系统的 OOD 扰动评测、失败率统计和可信度机制。轮足在这些工作里占比很小（只有 LocoFormer、Multi-Loco 涉及）。仓库 `embodiment_scaling.md` 认为"轮足形态的缩放与跨驱动类型迁移"仍有空档。

**拥挤程度**：拥挤，资源门槛高。venue sweep 跨形态标签 17 篇（人形 11）。组：TU Darmstadt（Peters / Bohlinger）、CMU / Skild AI、UCSD、KAIST、人形各组。

---

## 总表

| 节点 | 状态 | 一句话依据 |
|---|---|---|
| N1 执行器 / 接触 sim-to-real | 部分 | 腿电机离线辨识成熟（PACE、ASAP、SPI-Active）；参数漂移、接触、轮电机仍开放 |
| N2 OOD 与"估计何时不可信" | 部分（视觉）/ 开放（本体动力学） | PROOF（CoRL26）、RENet 管视觉；本体只有 GRAM 单一标量 |
| N3 在线 / 持续适应 | 部分 | 真机微调、世界模型适应增多；运行中突变的评测和安全仍弱 |
| N4 安全 / 稳定保证 | 开放（认证）/ 部分（过滤） | CBF / 可达性过滤增多；带证书的足式工作只有 ContractionPPO |
| N5 执行器故障容错 | 足式大部分解决；轮足开放 | 足式多篇正式发表；轮足学习型容错零正式发表 |
| N6 跌倒恢复一体化 | 部分 | 人形已一体化；四足 / 轮足和"故障下起身"开放 |
| N7 轮足鲁棒性 | 部分 / 开放 | 基本运动有 RA-L；负载、推扰、打滑、故障的评测几乎为零 |
| N8 鲁棒性基准 | 开放 | 无标准化扰动 / OOD 套件 |
| N9 多变化同时出现 / 区分原因 | 开放 | 几乎全是单因素测试；DMCM、REA 不涉及组合与误判 |
| N10 跨形态大模型 | 部分 | 迁移能力强；鲁棒性只停在说法层面，轮足占比小 |

## 需要回写仓库的更正

1. **PROOF 是 CoRL 2026 录用**（arXiv comment "CoRL 2026"，CoRL26 官方录用列表也有），不是预印本。`final_novelty_verdict.CN.md` 与 landscape §4.4、§10 应改。
2. 新增竞争者：CoRL 2026 "Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL"（只有标题），需在 OpenReview 或 arXiv 补读，确认是否涉及负载误判或轮足。
3. 新预印本 arXiv 2611.30784（Beyond Domain Randomization，2026-11-23）涉及负载 + 摩擦，需读全文，看是否组合测试、是否区分原因。
4. "PACE"重名：arXiv 2611.27061 是另一篇（扰动估计），引用 IJRR PACE 时用 2509.06342。

## 未能访问或未核实的内容

- Google Scholar、IEEE Xplore 原生检索、OpenReview（CoRL 2026 摘要需人机验证）、知网 / 万方：都未覆盖。
- 只拿到标题、没拿到摘要或 arXiv：Damage-Aware Quadruped Locomotion（CoRL26）、MULE（ICRA26 / RA-L）。
- 只靠检索摘要：Yu 等 Frontiers 2026 四足一体化恢复（PMC12957656）。UniReLo 与 PTDL 的标题不一致，未打开 HTML 确认。
- 状态只依据仓库记录、本次未重核：SPI-Active（CoRL 2025）、MUJICA（ICRA 2026）、Risk-Aware Bandit（ICRA 2026）、One Filter（T-RO / ICRA26）、PolyMorph（RA-L）、Multi-Loco（CoRL 2025）、FT-WBC（CoRL 2026）。
- URMA（2409.06366）的正式 venue 本次未核实，表中按预印本记。
- 除 PROOF 和 LocoFormer 两篇打开了 arXiv 摘要页外，本次新增条目的"做了什么"都来自 arXiv 元数据或检索摘要，没读全文。
- 2026 年 12 月的新预印本：arXiv API 检索可能有延迟，未覆盖。
