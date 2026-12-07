# 查新（事实汇总）：足式"同时多个执行器失效"与方向 A / B 的最近文献（2026-12-07）

> 范围（协调者 12-07 收窄）：只收集事实，**不排序、不提创新点**。我们自己的 gap 见 [cause_analysis](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md) 第 4 步。
> 做法：7 个 Sonnet 代理分方向查（多故障表两份、A 显式识别、B 专家→通才、C 结构、D 轮腿替代与邻域、E 训练侧），共读全文或相关章节约 60 篇，PDF 放在 `01_papers/gap_multifault/`（77 个文件，含少量同文异名副本），核对用文本在会话临时目录（不入库）。主编者对下列 13 篇逐篇对照抽取文本核对 ≥ 3 条事实（引文、页码、数字）：AcL、Joint-Health-Aware、MoE-FT、ADAPT、UMC、metamachines、ARER-MetaRL、Chen T-ASE、Hou、FT-WBC、TOLEBI、Hodge、HORIZON，均与草稿一致，只更正一处（见第 4 节）。
> 术语：**零力矩 / 断电** = 电机不出力，关节自由摆；**锁死** = 关节卡在某角度；**弱化** = 力矩乘一个 < 1 的系数；**显式识别** = 网络直接输出"哪个执行器坏了"（向量或类别）；**隐式识别** = 网络输出一个没有物理含义的隐变量（如 RMA / GRAM 的 latent）；**专家** = 只为某一种故障训练的策略；**通才** = 一个策略覆盖多种故障。页码 = PDF 页。"判断"是主编者的推断，其余是论文写的事实。

## 1. 足式里"同时 ≥ 2 个执行器失效"的论文（事实表）

| 论文（状态） | 平台 | 故障类型 | 最多同时失效（仿真 / 实机） | 整腿失效 | 识别 | 实机 | 代码（licence） |
|---|---|---|---|---|---|---|---|
| AcL, Xu 等 arXiv 2503.21401（预印本） | Go2 | 零力矩 | 4 个关节（两条腿的大腿 + 膝）/ 2 个 | 一条或两条腿的大腿 + 膝（未提髋） | 显式：RNN 编码器输出 4 位腿级码，共 11 类（p.2, p.3）；每类一个教师，蒸馏成一个学生 | 有 | github.com/ACT-legmotion/ACL-ActionLearner：只有 README 和视频，无代码、无 licence |
| MoE-FT, Turrisi 等 arXiv 2606.25965（预印本，IIT） | Go2 | 整腿失效；代码里是把 PD 刚度、阻尼置 0（= 零力矩） | 两条腿（论文评测 4 种：无 / 左前 / 左后 / 两后腿，p.5）；代码里定义了 34 种失效类型、6 个专家 | 有 | 显式：分类器输出类别分布，选一个专家（p.4）；"A key assumption ... is the availability of information about the current actuator failure condition"（p.4） | 一次定性演示 | github.com/iit-DLSLab/fault-locomotion-isaaclab（BSD-3，Isaac Lab） |
| Hou 等 ICRA 2024 | SOLO8（8 自由度，每腿 2 个关节） | 断电（weak）、锁死（limit） | 同一条腿 2 个关节 / 2 个 | 有（8 自由度下即整腿） | 显式 3 类判别器切换 3 个任务策略 | 有 | 未找到 |
| UMC, Qiu 等 arXiv 2502.03035（预印本） | A1、Solo8、H1、G1，仅仿真 | 活动范围限制、力矩上限、速度上限、传感器置零；**不是零力矩** | A1 训练 2–4 个、测试 4–5 个随机关节（附录 Table 10, p.13） | 否 | 每关节一个 token 的 Transformer，坏关节在注意力里被掩掉；掩码来自"检测模块"，实现没写 | 无 | 说"将公开"，未找到仓库 |
| Joint-Health-Aware, Zhang 等 arXiv 2610.41348（预印本，2026-10） | Go2、Cassie、Walker、Panda，仅仿真 | 动作乘健康值 h ∈ {0.7, 0.5, 0.3, 0}；Go2 上缩放的是目标动作偏移量（p.5）→ h = 0 时关节被 PD 拉回默认位（判断：更接近"锁在站姿"，不是零力矩） | Go2 1–8 个（每个个数抽 256 种掩码，p.5） | 未单列 | 显式连续向量（HealthNet：MLP，10 步历史） | 无 | 未找到 |
| ADAPT, Wu 等 DAI '23 | A1 | 力矩 ×(1−d)，d ≤ 1 | 训练 1 个；附录零样本测 2、3、12 个部分退化（d ≤ 0.9，p.12）/ 1 个 | 否 | 半显式（代码里有预测退化向量的头，论文未写） | 有 | github.com/WentDong/Adapt（MIT，legged_gym） |
| Chen 等 IEEE T-ASE 2024 | Jueying Lite3（PyBullet） | 锁死 | 1–6 个，**每个个数单独训一个模型**（p.12）/ 1 个 | 否 | 隐式上下文 + 一个输出每条腿受损概率的识别网络 | 有 | github.com/chenci107/MetaRL_for_Quadruped（无 licence） |
| ARER-MetaRL, Wu 等 PLoS One 2026 | 12 自由度四足，Isaac Sim | 只有锁死 | 训练 0–3、测试到 6 个（p.9） | 未说明 | 隐式上下文 + 模块路由 | 无 | 无 |
| Higher-Order Morphology Priors, arXiv 2610.10934（研讨会稿） | Go1，MuJoCo Playground | 两个关节弱化到断（严重度分档） | 2 个（66 对中 44 对训练、22 对留作测试，p.3–4） | 否 | 无（靠网络结构） | 无 | 未找到 |
| Liu 等 RA-L 10(10) 2025（**非 RL**，MPC + WBC） | A1 + 人形 | 部分力矩保留率 η | 2 个（不同腿）/ 2 个（48 次） | 否 | 显式 12 维 η̂，约 1 s 内认出（p.7） | 有 | github.com/zhongrenjiexing/GRUFD-FTC（数据集，licence 未核到） |
| Fu 等 CoRL 2025（CFP） | 四足仿真 + 自制六足 | 零力矩 | 四足表格每次 1 个；六足实机 2 个中腿大腿（p.7） | 训练含"整腿失灵"，构成没写 | 隐式，用对比学习让隐变量按腿掩码分开 | 六足 | 无 |
| LocoFormer, Liu 等 CoRL 2025 | Go2、**Go2-W（轮足）** | 锁死腿 / 锁死轮 | 一到两条腿锁死（p.7），**只有视频，没有数字** | 有（锁死，不是断电） | 隐式（长上下文） | 有 | 未找到官方代码 |
| Metamachines, Yu 等 arXiv 2505.00784 | 模块化机器人（每条腿是 1 自由度模块） | 截肢（模块整个拿掉） | 拿掉 1 条、2 条后腿，只剩 1 个模块（实机，未见过的截法） | 有 | 不识别："could not explicitly detect when, how or if it was damaged"（p.8） | 有 | github.com/Chenaah/modularlegs（MIT） |
| FT-CPG, Zhang 等 RA-L 10(7) 2025 | Go1 | 锁死或断电 | 摘要：同一条腿"any number of joints" | 摘要暗示有 | 网络推断故障 | 有 | **只读到摘要**（IEEE 付费） |
| FT-Net, Luo 等 RA-L 2023 | 四足 | 部分 / 完全电机失效 | 未核到（摘要：完全失效后转三足） | 未核到 | 隐式 | 有 | **只读到摘要** |

**只做单个执行器失效的**（对照用）：Random Joint Masking（ICRA 2024，"0 is normal, 1 to 12 indicates each impaired joint"，p.2）、DreamFLEX（ICRA 2025）、TOLEBI（双足；"Future work will focus on handling multiple simultaneous failures"，p.8）、FT-WBC（"does not yet address concurrent multi-joint failures"，p.8）、Gravina 等（IROS 2026）、SG-CPG、ROLT（六足）、MS-PPO、SGMA、Matsuura & Sato（2026）、Saving the Limping（定量只到 1 个，"lock multiple joints" 只是定性演示，p.7）。

**表里的共同点（事实）**：(1) 没有一篇在零力矩下按"同时坏几个"报告成功率或存活率；指标多为回报、跟踪误差、距离或只有视频。(2) 没有一篇报告"通才 vs 逐种故障的专家"在多故障组合上差多少。单故障上有：ADAPT（12 个单关节专家 vs 直接训一个策略，d ≥ 0.9 时单策略 "suffer a severe performance deterioration"，p.6）、Anne 等 IROS 2021（Table I）、Hou（混训 "hardly learned anything in the weak environment"，p.5）。(3) 轮足 + 执行器故障 + RL：只有 LocoFormer 的定性演示。(4) AcL 在引言里写过与我们现象同向的预判，但没有数据："Training all fault cases within a single model may result in gaits that do not correspond to specific faults ... especially when two legs fail simultaneously"（p.1–2）。

## 2. 方向 A（显式逐执行器健康估计）：最近 3 篇

| 论文 | 做了什么（事实） | 没做什么（事实） | 代码 |
|---|---|---|---|
| Joint-Health-Aware RL（arXiv 2610.41348） | 12 维连续健康向量，HealthNet 从 10 步（观测, 动作）历史估计，拼进策略；Go2 测 1–8 个同时退化；消融（相对完整方法 100 %）：标量健康 82.3 %、不给健康 74.6 %、不用 HealthNet 65.4 %："Scalar health reaches 82.3%, indicating that global severity cannot capture heterogeneous joint failures"（p.7）；3 个种子 | 没有估计精度、延迟、混淆、置信度；没有与 RMA 式隐变量对比；没有和专家比；指标是回报；h = 0 不是零力矩（见表）；仅仿真 | 未找到 |
| FT-WBC（arXiv 2606.24466，CoRL 2026 作者自述录用） | 12 维故障概率向量（sigmoid，5 步历史）；唯一找到的检测延迟数字："locks onto the correct joint index within approximately 0.05 s after injection"（p.5，一条时间线，非统计） | 只做单故障；无准确率、误诊率、置信度 | 只有项目页 |
| AcL（arXiv 2503.21401） | 显式腿级分类（11 类），监督训练编码器；去掉编码器 "cannot identify different fault cases, which leads to a failure when faults are enabled"（p.5） | 识别的是"哪几条腿"不是"哪几个关节"；无准确率、延迟、置信度，无任何成功率表（Table I、II 只是网络结构和随机化设置） | 无代码 |

其他事实（一行一条）：DreamFLEX 是唯一有"有 / 无故障向量"消融的 ICRA 足式论文（单故障）。Ji 等 RA-L 2022："tracking performance does not benefit a lot from utilizing the implicit estimator"（p.6），总回报显式 4.72 / 无估计器 4.46 / 隐式 4.44（Table III）——估计的是速度，不是故障。**同一训练分布下"故障向量 vs RMA 隐变量"的头对头比较没有找到。**邻域：Cacace 等 2024（多旋翼，LSTM）有混淆矩阵和反应时间（0.45–0.55 s），只做单故障，电机从 4 个增到 6 个时召回率 0.92 → 0.73；LLA-MPPI（arXiv 2610.10465，非 RL）用 5 个"整腿失效"假设并行仿真、按预测误差选假设，成功率 97.5 %，给真模型 98.5 %（Table I），局限写明 "distinguishability of candidate models from recent motion"（p.8）。

## 3. 方向 B（一个策略按识别出的故障调节 / 专家合成一个）：最近 3 篇

| 论文 | 做了什么（事实） | 没做什么（事实） | 代码 |
|---|---|---|---|
| AcL | 11 个故障情形各训一个教师，学生用"风格奖励"跟教师动作（不是严格模仿），故障码接进解码器；训练中每 300 步换一次故障 | 无专家 vs 学生的数字；不测未见过的组合 | 无代码 |
| MoE-FT | 每个故障类别一个小专家，按诊断结果一对一选专家；两后腿失效时比单体 PPO 提升最大；小 MoE ≈ 大单体；作者说扩大故障数 "may require either additional simulation environments or more sophisticated parameter-sharing strategies"（p.7） | 只评测 4 种；指标是回报；无"单体 + 故障向量输入"对照；无专家数增长的实验 | BSD-3，Isaac Lab（含故障注入、RMA、并行状态估计、形态对称、PCGrad 开关） |
| ADAPT | 12 个单关节专家（各自以退化率 d 为输入）用行为克隆蒸馏成一个 Transformer 学生（1.2 M 参数 vs 合计 4.8 M），与"直接训一个策略"定量比：学生 "closely matches the Teacher Policy's performance"（p.6） | 只到单关节；多关节只做零样本测试（部分退化） | MIT，legged_gym |

其他事实：Metamachines（4 个专家 → 自回归序列模型通才，对未见截肢有效，无通才 vs 专家数字，MIT 代码）。**反方向证据** HORIZON（arXiv 2606.05143，Go2，预印本）："offline distillation of isolated experts cannot substitute for the joint interaction generated by on-policy curriculum"（p.1）——单轴专家蒸馏在组合外推上 16.5 %，联合课程训练 36.8 %（Table 1, p.7）；它的专家是单扰动轴，不是整种故障配置。非足式：Policy Distillation 10 个游戏时学生为教师的 89.3 %（p.7）；Parkour in the Wild 9 个地形专家 DAgger 蒸馏掉 10.4 %，再 RL 微调反超 3.1 %（p.7–8）；BumbleBee 随机分专家无益（35.36 % vs 33.01 %，按聚类分 66.84 %，p.8）；固定翼 Marquis & Farhood（arXiv 2604.03392）用超网络 / FiLM / LoRA 以故障参数调节策略，一次一个卡死舵面，故障参数是给定的。

## 4. 方向 C–E（各一行，已有就写）与更正

- **C 结构**：Hodge 结构先验在留出的双故障对上 0.94 vs MLP 0.88；只练健康时结构先验不比 MLP 好（p.4）。对称群最多把类别数缩约 4 倍（代理自算：坏 2 个，120 → 36 类）。CompoSuite：训练任务覆盖低时模块化反而更差（56/256 时 0.08 vs 0.18）。
- **D 轮腿替代与邻域**：未找到"轮子顶替腿关节"的论文。六旋翼坏两个时剩余力：相对 31.5 N、隔一个 17.4 N、相邻 4.5 N，"the number of failed rotors alone does not determine severity"（arXiv 2606.05663, p.6–7）；多旋翼没有找到"一个学习策略覆盖所有多转子失效组合"的工作，Arasanipalai 2020 每种情形一个 RL 控制器。
- **E 训练侧**：没有足式故障论文按表现重采样故障组合。最近的 PSC（ANYmal，arXiv 2609.37070）重放风险事件只多 1–4 个百分点（91.20 → 95.19，Table 1, p.6）；Kurin、Xin（NeurIPS 2022）：调好的均匀加权与 PCGrad 等持平；PLR 代码 CC BY-NC 4.0。
- **更正**：[fault_identification_check](fault_identification_check.CN.md) 把 AcL 记为"否（无识别）"有误：AcL 有显式腿级分类编码器（p.2–3）。该文件表 #9 把 Joint-Health-Aware 的平台写为"Walker、Go2、Cassie、Panda"属实，但没写 h = 0 是"拉回默认位"。

## 5. 检索记录、没查到的地方、给学生的清单

- **用过的来源**：WebSearch（约 60 条，含主编者 11 条对抗检索，如 "multiple actuator failures wheeled-legged robot reinforcement learning"、"distilling fault-specific expert policies into a single fault-tolerant quadruped policy"、"actuator health estimation legged robot multiple simultaneous joint failures"、"hypernetwork policy conditioned on fault vector"、"RL single policy any combination of rotor failures"）；arXiv API（多次 429 限流，空结果不算"没有"）；GitHub API（licence）；OpenAlex / Crossref（题录）。各代理的完整查询串在临时草稿 §1。
- **结果**：没有找到同时具备"轮足 + 多执行器零力矩 + 单策略 + 与专家定量比较"的论文；最接近的是 AcL 和 Joint-Health-Aware 的拼合。把握：中（下面的库都没查）。
- **查不了**：Google Scholar、IEEE Xplore、知网、OpenReview 在审稿件、2026-11 之后的 arXiv（API 限流）。
- **请学生做**：(1) IEEE Xplore 下载 FT-CPG（DOI 10.1109/LRA.2025.3572772）、FT-Net（10.1109/LRA.2023.3329766）、Wang 等 T-IE 2026（10.1109/TIE.2025.3618921）全文；(2) Springer 下载 Matsuura & Sato 2026（10.1007/s10015-025-01110-5）、ICIRA 2025 "Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward"；(3) Google Scholar 查谁引用了 arXiv 2503.21401（AcL）、2610.41348、2606.25965、2502.05817（DreamFLEX）；(4) Scholar / Xplore 检索式：`"wheel-legged" OR "wheeled-legged" AND (fault OR failure) AND "reinforcement learning"`、`quadruped "multiple joint failures" reinforcement learning`、`"joint health" OR "actuator health" legged policy`、`轮腿 机器人 电机故障 强化学习`；(5) 核实 AcL、FT-WBC、UMC 的录用状态。
