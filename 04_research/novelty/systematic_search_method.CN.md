# 系统查新（方法侧）：按来源分组的不确定性门控

检索日期：2026-11-30。检索对象：情境 RL（教师—学生 / RMA 类）中，把上下文隐变量按物理来源分块（环境组 / 执行器组，可再分腿、轮），每块用 epistemic 不确定性单独估计可信度 α_g，部署时 z=[α_g·μ̂_g]（不可信块收缩到 0），训练时随机让部分块不可信。基础为 GRAM（Queeney et al.，RA-L 2026）。

## 0. 检索方法与局限（先说明）

- 实际可用工具：WebSearch + WebFetch（读 arXiv 摘要页）。Semantic Scholar Graph API 几乎全程 HTTP 429（限流），仅一次小查询成功（"factorized uncertainty latent context RL partial distrust"，total=8，无相关命中）；arXiv 官方 API（export.arxiv.org）在本机不可达（301/超时）。因此"命中数"为 WebSearch 每次返回的约 9–10 条结果，不是数据库的 total；"筛出数"为经摘要页核对后保留的条目数。
- 本文所有标注"已核"的条目，均在 arXiv 摘要页核对过标题/作者/日期；只读了摘要，未读全文。其余标"未核实"。
- 经典控制文献中，仅 Chen & Patton、Isermann 2005、Haddadin 2017 做了在线核对；其余书目信息凭记忆给出，标"凭记忆，未逐条核实"。
- 不含：Web of Science / IEEE Xplore 的受控词检索、Google Scholar 的被引追踪（GRAM 的完整被引列表未取得）。

## 1. 各方向检索记录

| 方向 | 关键词（代表） | 返回/筛出 | 结果 |
|---|---|---|---|
| 1 按因素的不确定性 | per-factor / factorized epistemic uncertainty latent context；per-group gating latent；per-modality epistemic uncertainty gating；meta-RL per-dimension uncertainty；uncertainty decomposition by source | 约 4 次检索 × 9–10 条 / 筛出 5 | 无"按物理来源分块 + 每块 α_g 收缩"的先例。最近的是 VLA 的按输入模态分头（2610.29730）和 PROOF 的感知 vs 本体二分门控 |
| 2 解耦/分块上下文表示 | disentangled latent context RL；factorized system identification；PA-LOCO 多编码器；HIMLoco 显式+隐式 | 约 3 次 / 筛出 5 | 有"分块/解耦表示"，但都不带分块的不确定性或可信度 |
| 3 OOD 来源归因 | OOD attribution robot RL；root cause distribution shift；RAPT；causal taxonomy of shifts | 约 2 次 / 筛出 3 | RAPT 有"每维偏差 + 事后诊断"，不进入策略闭环 |
| 4 不确定性门控切换 / 回退 | uncertainty-aware switching adaptive robust legged；ABS；shielding；GRAM 后续 | 约 4 次 / 筛出 6 | 切换/回退都是整体（二选一或单标量），无按块 |
| 5 控制理论 | UIO disturbance decoupling；structured residuals；parity space；legged FDI；robot actuator FDI（momentum）；L1 / 参数投影 | 约 4 次 / 筛出 8 | 见第 3 节 |

另检索了"四足执行器故障 + RL"一线（腿足容错 RL），筛出 4 篇，见 2.5。

## 2. 相关论文逐条（重叠度 高/中/低）

### 2.1 基础：GRAM
1. **GRAM: Generalization in Deep RL with a Robust Adaptation Module**，James Queeney, Xiaoyi Cai, Alexander Schperberg, Radu Corcodel, Mouhacine Benosman, Jonathan P. How。arXiv 2412.04323（v2 2025-06）；venue：IEEE RA-L 2026（DOI 10.1109/LRA.2025.3641155，据 MERL 页面与作者主页，RA-L 全文未取得，v1/v2 与期刊版差异未核实）。链接 https://arxiv.org/abs/2412.04323
   - 机制（v2 HTML 核对）：适应网络 = 基网络 + epinet；对 N 个高斯输入 ξ 得 N 个潜变量估计，取逐维均值与方差；α_t = exp(−β(‖σ̂‖²−δ)₊)，δ 取 ID 验证方差的 0.90 分位，β 使 0.99 分位处 α=0.01；输出 α_t·μ̂ + (1−α_t)·z_rob，z_rob=0；训练时每个环境每次迭代在 ID / OOD（对抗策略 + z_rob）之间交替。
   - 关键事实：‖σ̂‖² 是**对全部潜变量维度汇总的单一标量**；v2 未讨论多种不确定性来源或"部分可信"；未来工作只提到别的不确定性量化方法、不同鲁棒程度、扩展到视觉等模态。
   - 重叠度：我们的基线，不计入先例判断。

### 2.2 方向 1：按因素/分组的不确定性
2. **Post-hoc Epistemic Uncertainty for Vision-Language-Action Policies**，Keller, Bloße, Lindenmeyer, Neumuth, Schneider。arXiv 2610.29730（2026-10-21，已核，预印本）。https://arxiv.org/abs/2610.29730
   - 机制：对相机、指令、状态等每个输入分别建核方差头（GP 条件方差），标出各模态是否陌生；另有融合头。不确定性只用于主动学习和转交监督者，不改变策略动作。
   - 重叠度：中。"按输入来源分头估计 epistemic 不确定性"的思想同构，但不是潜变量块、不做收缩门控、不是动力学上下文。
3. **PROOF: Perceptive Robustness via Out-of-Distribution Fallback for Legged Locomotion**，Siyuan Wang, Dongjie Zhu, Jinxuan Lu, Wenjun Xu, Jiankun Wang。arXiv 2611.18305（2026-11-13，已核；页面标注 CoRL 2026，录用状态未核实）。https://arxiv.org/abs/2611.18305
   - 机制：教师学两种行为（感知驱动 + 本体回退）；学生预测外感知特征及其不确定性（学得的对数方差），OOD 时抑制视觉特征，退回本体行为。
   - 重叠度：中高。这是"不确定性门控 + 抑制一块潜在特征、其余保持"的最近邻，但只有一块（视觉）对一块（本体）的二分，按感知可靠性而非物理来源（环境/执行器）分组；不确定性是重建对数方差，非 epistemic 校准量（据检索摘要，需读全文确认）。这是**必须精读**项。
4. **Breaking the Epistemic Trap: Active Perception Under Compound Uncertainty**，Chayan Banerjee, Ethan Goan。arXiv 2605.26627（2026-05-26，v2 2026-06-29，已核）。https://arxiv.org/abs/2605.26627
   - 机制：把状态不确定性与动力学不确定性的耦合（复合不确定性系数 κ）作为度量，耦合越强安全约束越紧；讨论隐藏故障与环境变化互为竞争解释（来自检索摘要，摘要页未写成"区分故障与环境"）。
   - 重叠度：低到中。问题陈述（故障 vs 环境混淆）与我们动机相近，但解法是主动感知与安全约束，不做分块门控。是否有"故障 vs 环境"的显式辨识需读全文，未核实。
5. **Task-Conditioned Uncertainty Costmaps for Legged Locomotion**，Kartikeya Singh, Christo Aluckal, Romeo Orsolino, Karthik Dantu。arXiv 2605.00261（2026-04-30，v2 2026-07-18，已核摘要）。https://arxiv.org/abs/2605.00261
   - 机制：对落脚点预测建 epistemic 不确定性，区分 ID/OOD，生成规划代价图。WebSearch 摘录称其相关工作把 GRAM 描述为"用地形引起的 epistemic 不确定性检测 OOD 并触发鲁棒适应模块"（摘要页不含此句，来自检索摘录，未核实全文）；"按腿平均方差"同样来自检索摘录，未核实。
   - 重叠度：低。是 GRAM 的引用方，但用于规划，不做潜变量分块门控。

### 2.3 方向 2：解耦/分块的上下文表示
6. **Decomposed Mutual Information Optimization for Generalized Context in Meta-RL (DOMINO)**，Yao Mu, Yuzheng Zhuang, Fei Ni, Bin Wang, Jianyu Chen, Jianye Hao, Ping Luo。NeurIPS 2022，arXiv 2210.04209（已核）。https://arxiv.org/abs/2210.04209
   - 机制：显式学习解耦的上下文，最大化上下文与历史轨迹的互信息并最小化转移预测误差；对多个混杂因素更稳。具体分解结构摘要页未写，需读全文。
   - 重叠度：低到中。有"解耦上下文"，无可信度或不确定性。
7. **PA-LOCO: Learning Perturbation-Adaptive Locomotion for Quadruped Robots**，Zhiyuan Xiao, Xinyu Zhang, Xiang Zhou, Qingrui Zhang。IROS 2024，arXiv 2407.04224（已核）。https://arxiv.org/abs/2407.04224
   - 机制：多个编码器分别处理不同类型的特权信息（地形、状态、外力扰动），潜变量拼接，加残差策略。
   - 重叠度：中。**特权信息按来源分块编码**与我们的分组结构同构，但学生端无分块不确定性、无门控。
8. **Hybrid Internal Model: Learning Agile Legged Locomotion with Simulated Robot Response (HIMLoco)**，Junfeng Long 等。ICLR 2024，arXiv 2312.11460（据检索结果，未逐页核对作者全名）。https://arxiv.org/abs/2312.11460
   - 机制：显式速度估计 + 隐式对比学习的响应嵌入（H 默认 5），本体感知即可。
   - 重叠度：低。显式+隐式不是按来源拆分，无不确定性。
9. **Context-aware Dynamics Model for Generalization in Model-Based RL (CaDM)**，Kimin Lee 等。ICML 2020，arXiv 2005.06800（据检索结果，作者未逐页核）。重叠度：低（上下文编码 + 前后向预测，无分块可信度）。
10. 另见 CASRL（arXiv 2101.00531，安全元 RL，在线贝叶斯潜变量 + 不确定性感知轨迹采样，未核实细节）：重叠度低。

### 2.4 方向 3：OOD 来源归因与诊断
11. **RAPT: Model-Predictive OOD Detection and Failure Diagnosis for Sim-to-Real Humanoid Deployment**，Humphrey Munn, Brendan Tidd, Peter Bohm, Marcus Gallagher, David Howard。arXiv 2602.01515（2026-02-02，v2 2026-07-21，预印本，已核）。https://arxiv.org/abs/2602.01515
    - 机制：自监督 50 Hz 监视器，输出校准的逐维预测偏差；事后诊断 = 时间显著性 + 关节运动学摘要 + LLM 零样本归类（21 类失效，75% 语义诊断准确率，仅限难 OOD 子集）。
    - 重叠度：低到中。"逐维偏差定位 OOD 来源"的思路相近，但是事后诊断，不进入策略的自适应输入，不做门控。
12. **A Unified Causal-Origin Taxonomy of Distributional Shifts in RL**，arXiv 2606.16933（据检索，作者/日期未核实）。按 RL 生成过程的哪一部分变化来分类分布偏移。重叠度：低（概念框架，无机制）。可用于引用"分布偏移有来源结构"。
13. **A System-Level View on OOD Data in Robotics**，arXiv 2212.14020（作者/venue 未核实）。重叠度：低（综述性）。

### 2.5 方向 4：不确定性门控的切换/回退与腿足故障 RL
14. **Agile But Safe (ABS)**，Tairan He 等，RSS 2024，arXiv 2401.17583（据检索页面，作者未逐页核）。https://arxiv.org/abs/2401.17583
    - 机制：敏捷策略 + 可达—避免（HJ）价值网络 + 恢复策略；V̂<阈值用敏捷策略，否则恢复策略（整体二选一）。
    - 重叠度：低。整体硬切换、风险来自碰撞价值而非潜变量不确定性。
15. **Robust Quadrupedal Locomotion via Risk-Averse Policy Learning (RALL)**，arXiv 2308.09405（据检索，作者未核）。用分布式价值函数的 aleatoric 风险，高风险时切到风险规避策略。重叠度：低。
16. **Learning When to Switch**，arXiv 2011.00440。训练切换估计器。重叠度：低。
17. **Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion**，Giulio Turrisi, Ozan Pali, Luca Oneto, Claudio Semini。arXiv 2606.25965（2026-06-24，v2 06-30，已核）。https://arxiv.org/abs/2606.25965
    - 机制：用故障诊断信息激活对应故障模式的专家控制器；摘要页未说明诊断如何做，也未提不确定性。
    - 重叠度：中。同样是"执行器故障 + 地形"问题，但是离散故障分类 + 专家混合，无连续可信度、无 epistemic 不确定性。需读全文确认其如何分开地形与故障。
18. **Learning Fault-Tolerant Locomotion with Adaptive Gait Timing**，Gravina, Rossini, Rizzardo, Laurenzi, Tsagarakis。arXiv 2608.07328（2026-08-07，IROS 2026 已核页面）。https://arxiv.org/abs/2608.07328
    - 机制：非对称 actor-critic，学生/actor 从本体重建特权潜变量，加可学习步频。摘要无不确定性与门控。
    - 重叠度：低到中（同一问题，机制不同）。
19. **Saving the Limping: Fault-tolerant Quadruped Locomotion via RL**，arXiv 2210.00474（作者/venue 未核实）。教师—学生，应对关节锁死。重叠度：低。
20. **Learning-Based Fault Detection for Legged Robots in Remote Dynamic Environments**，Abriana Stewart-Height, Seema Jahagirdar, Nikolai Matni。arXiv 2604.03397（2026-04-03，已核）。离线学习从本体数据检测单肢故障，输出选择三足步态。重叠度：低（学习化 FDI，非潜变量门控；可作"足式学习化 FDI"代表）。
21. **BAS（ABS 扩展，加物理参数估计器）**，arXiv 2501.04276（未核实）。重叠度：低。
22. **Bayesian Controller Fusion**（arXiv 2107.09822）与 **Multiplicative Controller Fusion**（arXiv 2003.05117）：用集成 epistemic 不确定性在先验控制器和学习策略间按不确定性融合。作者/venue 未核实。重叠度：低到中：不确定性加权融合的思想，但在动作层、整体而非按潜变量块。

### 2.6 GRAM 的直接后续
- 仅找到 2605.00261（引用 GRAM，用途为规划）。**未发现把 GRAM 扩展为按来源分块的工作**。GRAM 论文自述的未来方向（别的不确定性量化、不同鲁棒程度、扩展模态）也不含分块。限制：未取得 GRAM 完整被引列表，也未检索 2026-10 之后更新的论文全量。

## 3. 控制领域的对应理论（回答控制背景老师）

下表为 3–6 篇经典/综述。"核对状态"：在线核对 / 凭记忆。

| 文献 | 核对状态 | 核心内容 | 与我们机制的类比 |
|---|---|---|---|
| J. Chen, R. J. Patton, *Robust Model-Based Fault Diagnosis for Dynamic Systems*, Springer, 1999（Google Books 标 1998，年份两源不一致） | 在线核对书目；第 4 章"Robust Residual Generation Using Unknown Input Observers"，pp.65–108 | 未知输入观测器（UIO）与扰动解耦：设计残差对故障敏感、对扰动不敏感（对扰动分布矩阵做解耦） | 残差 ↔ 我们的 epistemic 方差；"扰动"（环境变化）与"故障"（执行器）要分开处理，对应我们的环境组 / 执行器组 |
| R. Isermann, "Model-based fault-detection and diagnosis – status and applications," *Annual Reviews in Control* 29(1):71–85, 2005 | 在线核对（卷期页） | 参数估计、奇偶方程、状态观测器三大路线的综述，含执行器、汽车、发动机应用 | 提供 FDI 总框架：检测 → 隔离 → 辨识；我们是"检测（方差）+ 隔离（分组）+ 动作（收缩）" |
| P. M. Frank, "Fault diagnosis in dynamic systems using analytical and knowledge-based redundancy – a survey and some new results," *Automatica* 26(3):459–474, 1990 | 凭记忆，未核实（检索未命中） | 解析冗余综述，残差生成与评估 | 同上，背景引用 |
| J. Gertler, *Fault Detection and Diagnosis in Engineering Systems*, Marcel Dekker, 1998 | 凭记忆，未核实 | 结构化残差（structured residuals）：每个残差只对一部分故障敏感，由此做隔离；方向残差 | 与我们**最接近**：每个残差/每个块"只对一类来源敏感"，对应按来源分块的 α_g |
| R. J. Patton, J. Chen, "A review of parity space approaches to fault diagnosis," IFAC SAFEPROCESS 1991 | 凭记忆，未核实 | 奇偶空间：对输入输出做代数冗余，投影到对扰动不敏感的子空间 | "投影掉扰动方向"：我们的"收缩到 0"在潜空间里是类似的块级投影 |
| A. De Luca, R. Mattone, "Actuator failure detection and isolation using generalized momenta," ICRA 2003；S. Haddadin, A. De Luca, A. Albu-Schäffer, "Robot Collisions: A Survey on Detection, Isolation, and Identification," *IEEE T-RO* 33(6):1292–1312, 2017 | Haddadin 卷期页在线核对；De Luca 题目/venue/年份来自他文引用，未核对作者与内容 | 机器人广义动量观测器：逐关节残差，用同一残差区分执行器故障与碰撞（阈值判断哪个关节越界） | 机器人上的"故障 vs 外部扰动"区分，逐关节隔离，对应我们按腿/轮分块 |
| 鲁棒自适应控制：Ioannou & Sun, *Robust Adaptive Control*, 1996（凭记忆，未核实）；L1 自适应：Hovakimyan & Cao, *L1 Adaptive Control Theory*, SIAM 2010（凭记忆，未核实） | 未核实 | 参数投影（projection）、死区（dead-zone）、σ 修正：参数估计不可信时停止或限制自适应；L1 用低通滤波把自适应与鲁棒性解耦 | α_g 收缩 = "软投影/软死区"：对不可信参数块把估计拉回标称点（0），其余块继续自适应 |

足式机器人上的模型基 FDI 代表作：检索只找到零散工作（动量观测器的四足扰动估计 ScienceDirect S0094114X21001701，四足锁关节故障与补偿 S0094114X17304706，以及基于 bond graph 解析冗余关系的跳跃四足故障隔离），均**未取得作者与年份核对，不建议直接引用**。学习化的足式 FDI 见 2.5 的第 20 条。

## 4. 结论

**(a) 方法机制是否已有直接先例？**
未发现直接先例。依据：按我们的 5 个特征（①潜变量按物理来源分块 ②每块 epistemic 不确定性单独估计 ③每块可信度 α_g 乘到该块 ④不可信块收缩到鲁棒点而其余适应 ⑤训练时随机让部分块不可信）逐条对照，没有任何一篇同时满足 ①–④。
- PROOF（2611.18305）：满足②④的雏形（不确定性抑制一块特征、退回本体），但分块是感知 vs 本体，不确定性是重建方差，非"环境 / 执行器"来源，也无⑤的"随机部分不可信"（摘要未述，需读全文）。重叠度：中高。
- PA-LOCO（2407.04224）：满足①（特权信息分块编码），缺②③④⑤。重叠度：中。
- VLA 按模态 epistemic 头（2610.29730）：满足②（按输入分头），缺①潜变量块、③④⑤；不改变动作。重叠度：中。
- GRAM：满足④的整体版（单标量，全部退回），缺①②③分块与⑤。
- MoE 容错（2606.25965）：同一问题（故障 + 地形），离散分类 + 专家切换，不是连续可信度。重叠度：中。
- 其余（DOMINO、HIMLoco、RAPT、ABS、BCF）各只覆盖一个侧面。
结论的可靠度受 2.6 与第 0 节的检索局限限制；"没找到"不等于不存在。尤其 2026-09 以后的预印本与未被 WebSearch 收录的工作可能漏检。

**(b) 与 FDI"故障/扰动解耦"的关系，如何表述新意**
- 对应关系：UIO 把"扰动"和"故障"分开，使残差对故障敏感、对扰动不敏感；Gertler 的结构化残差让每个残差只对一部分故障敏感，从而隔离。我们的做法是：把"环境变化"（类似扰动）与"执行器故障"分到不同的潜变量组，各自独立估计可信度，错误来源不再相互污染。这是 FDI 解耦与隔离的**学习化、软化对应**，思想同源。
- 本质不同（建议如此表述，需在论文里自行论证，不是已证结论）：
  1. FDI 的输出是"报警/隔离结果"，用于后续重构或容错；我们的输出是**可信度权重，直接乘到策略的输入潜变量上**，是连续的、闭环的、端到端训练的。
  2. FDI 解耦靠已知模型结构（扰动分布矩阵）做代数解耦；我们的分组是**基于来源的先验分块**，不依赖解析模型，用 epistemic 不确定性（epinet / 集成）做判据。
  3. 我们的动作是"收缩到鲁棒点 0 而其余块继续适应"，对应鲁棒自适应控制里的"按参数块投影/死区"，而不是 FDI 的"停机 / 切换到备份"。
  4. 训练时随机部分置零，相当于在训练里**让策略预先练习"部分来源失效"的情形**，经典 FDI 没有对应物。
- 建议表述：避免说"首次解决故障与扰动区分"。更稳妥：把 FDI 的"故障/扰动解耦与结构化残差"作为动机与类比，把新意限定为"在情境 RL 的潜变量上做按来源分块的不确定性门控与部分可信训练"。需向控制老师说明：我们不提供 UIO 那样的可检测性/可隔离性保证，这是一处与经典理论的差距。

**(c) 必须精读全文的论文（≤6）**
1. GRAM（arXiv 2412.04323 / RA-L 2026）：基线，确认方差汇总、训练细节，及期刊版有无分块相关讨论。
2. PROOF（arXiv 2611.18305）：最近邻，确认不确定性来源、抑制机制、是否有部分不可信的训练。
3. PA-LOCO（arXiv 2407.04224）：分块特权编码是否可作为我们的编码器基础，及其与"分块不确定性"的差距。
4. Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion（arXiv 2606.25965）：同问题，确认如何区分故障与地形。
5. Breaking the Epistemic Trap（arXiv 2605.26627）：确认是否有"故障 vs 环境"的显式辨识。
6. Chen & Patton 1999 第 4 章（UIO）与 Gertler 1998 的结构化残差（合并为 1 项，用于回答控制老师）。
备选：Post-hoc Epistemic Uncertainty for VLA（2610.29730）、RAPT（2602.01515）。

**(d) 检索局限**
- Semantic Scholar API 限流（429），arXiv API 不可达，故无法做大规模关键词全量扫描，也没有取得 GRAM 完整被引列表。
- 命中数为 WebSearch 返回条数，非数据库 total。
- 所有论文仅读摘要页（部分仅读检索摘录），未读全文；"重叠度"为据摘要的判断。
- 带 2026 年 6 月后 arXiv 编号的论文，均仅在 arXiv 摘要页确认存在，是否被录用、期刊版是否与预印本一致，未核实。
- 经典控制文献的书目细节中，Frank 1990、Gertler 1998、Patton & Chen 1991、Ioannou & Sun 1996、Hovakimyan & Cao 2010 为凭记忆，使用前须逐条核对。
- 足式 FDI 一节只有零散文献，没有找到可当作"代表作"的核实条目，需另行检索。
