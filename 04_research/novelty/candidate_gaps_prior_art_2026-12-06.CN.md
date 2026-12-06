# 候选 gap 的跨领域查新（C1–C4）与三篇经典 / 一手论文全文，2026-12-06 深夜

对象：[candidate_gaps](../../05_experiments/capability_map/candidate_gaps.CN.md) 的卡片 1（门控）、2（侧向力）、3（组合交互）、7（偏航 / 低摩擦），以及卡片 4、5 和切入点 F 受 Liu RA-L 2025 的影响。
做法：Sonnet 代理分 7 路并行（2 张全文卡、1 路找 Hespanha 开放版、4 路跨领域查新），主编者对每篇全文卡抽查 ≥ 3 条引文（对照 PDF 文本或页面图像），对每路查新抽查 ≥ 3 条原文（重新下载 arXiv PDF 核对），并自己核了 GRAM 表 III。
标记：**已读全文** = 读过 PDF 全文或与问题相关的全部章节；**已读摘要**；**仅题录**。"事实"是论文里写的；"判断"是我们的推断。

## 摘要（≤ 40 行）

1. **C1 门控（gap 1）：部分开放。** (i)"足式里自适应模式在一些 OOD 条件下系统性地比自己的鲁棒点差、而不确定性不触发"——**没找到系统记录**；GRAM 自己只在平均层面报告远 OOD 时与单独训练的鲁棒 RL 持平（表 III：0.58 ± 0.01 对 0.59 ± 0.01），没有逐条件分解，也没有强制 z=0 的对照。(ii)"按闭环后果门控 / 切换"——**思想已有**：控制理论（Rohrs 1985 建议切换到已知稳定的备份控制器；Hespanha 等 2003 按闭环输出预测误差在候选控制器间切换）、足式 / 人形（VB-Com 按估计回报切策略、SAC-Loco 按学到的安全价值切策略、Zeng & Dixit 按回合回报选鲁棒等级、ROAM 按价值选行为）。**剩下的**：在 RMA / GRAM 类"同一策略里的自适应隐变量 vs 鲁棒隐变量"上，(a) 系统记录并量化不确定性门控的漏触发，(b) 比较不确定性 / 价值 / 跟踪或预测残差三类门控信号，(c) 打赢"永远用 z=0"（0.648）这个强基线。
2. **C2 侧向力（gap 2）：部分开放，空间比原来小。** SAC-Loco（Go2，预印本）已写明四足"纵向比侧向更耐力"，并用偏航对准把侧向扰动变成纵向；**LocoWM（同平台 Go2-W，预印本）报告的方向性与我们相反**：所有方法对侧向推更耐受（指标是背上货物不掉、0.5 m/s 前进中的推）。四篇点名论文（FACET、HAC-LOCO、H∞、2506.00472）id 与标题都对，都不是轮足，都没报纵横不对称。剩下的：轮足上持续大侧向力的系统记录与机理、与普通 Go2 对照（E2.1）、用轮子实现对准。
3. **C3 组合交互（gap 3）：部分开放。** "单因素相乘预测 vs 实测"的**方法已有先例**（LIBERO-Plus §5，VLA 机械臂，带卡方检验；LIBERO-CTRL 逐样本配对）；"组合更难"在 RL 基准里早有（Dulac-Arnold 2021、Colosseum）。足式 / 轮足 RL 里按因子交叉量化超加性的论文**没找到**。所以新意只能是"足式物理因子上的超加性证据 + 原因区分（饱和 / 没练到 / 独立性不成立）"，不能是方法本身。
4. **C4 偏航与低摩擦（gap 7）：部分开放，但论文价值低。** 没人报告"鲁棒 / 自适应策略在偏航或低摩擦跟踪上输给普通 DR"；一般性的"DR / 鲁棒训练使策略保守"有人写过（2503.10484、2011.02404、2207.02016），也有反例（2507.08303）。Go2-W 偏航只能靠轮差速、高偏航率下载荷转移严重（2606.26313）。审稿人最可能说"训练配置问题"。维持"只作 GRAM 局限说明"。
5. **Liu 等 RA-L 2025（已读全文）**：估计的是**逐关节连续"力矩保留率"η∈[0,1]**（模型 τ_real = η·τ_cmd），GRU 先检测并给初值（阈值 0.7），再用基于关节位置 / 速度误差的积分自适应律细化；平台 A1（实机）+ 人形（仅仿真）；控制器是 NMPC + WBC（`legged_control`），**不是 RL 策略**；故障是部分力矩跟踪失效，1–2 个关节、阶跃常值、留存率约 0.4–0.5；实机故障用软件缩放力矩指令模拟，共 48 次试验。**没有误诊 / 延迟 / 估错注入实验**。→ 卡片 4（轮足）不变；卡片 5（全身整体变弱）仍未见；**F 的改变条件第 9 条未触发**（F 的 S4 不降）。
6. **Rohrs 1985（已读全文）**：自适应律里有两个对正弦输入"无穷增益"的算子；持续的高频参考或任意频率的小正弦 / 直流输出扰动会让参数漂移，进入"带未建模动态时闭环失稳"的区域，而固定线性控制器的稳定性与输入无关。对 GRAM 只能**借教训、不能借定理**：GRAM 没有在线参数律，是冻结权重的前馈估计器。可字面借用的两点：评价适应必须对照"同名义的不适应设计"（即 z=0）；"参数仍在稳定区内"（p.886）≠ 闭环好。
7. **Hespanha 等 2003（已读全文）**：学校未订阅，但在 Yale 课题组站点找到**期刊版式的同文副本**，不需要替代品。核心事实：切换由每个候选模型在闭环里的**输出预测误差的积分范数（监控信号）**决定，不由参数不确定性决定（p.51、p.53）；文章是教程性概述，保证都转引别文。
8. **分数变化**（详见第 6 节）：gap 1 20 → 19（S4 4 → 3：足式里已有按回报 / 价值切换策略的实例，方法新意收窄）；gap 2 18 → 17（S4 3 → 2：偏航对准已在四足做过，同平台有相反的方向性结果）；gap 3 18 → 17（S5 4 → 3：方法有先例，只剩足式证据）；gap 4、5、7 不变。**排序**：1（19）与 4（19）并列第一，2、3、7 并列其后（17）。
9. **学生需要下载**：没有决定性的付费文献。只有一篇可选：IEEE T-ASE 2025 轮足残差策略论文（10.1109/TASE.2025.3620908），看它有没有推扰评测（第 7 节）。
10. **覆盖缺口**：Semantic Scholar 与 OpenAlex 在本轮几乎全部 429（主编者在写稿前再试 4 条、各 3 次退避，仍 429）；Google Scholar 被验证页拦截；IEEE Xplore 返回 418 / 空页（JS 渲染）。实际覆盖 = arXiv API + WebSearch + Crossref + OpenReview（少量）+ arXiv 全文。GRAM 的引用只拿到 Semantic Scholar 的 8 篇（OpenAlex 记被引 11）。"没找到"的把握因此比平常弱一档。

---

## 1. 三篇全文卡（任务 A、B）

| 论文 | 卡片 | 读法 | 主编者抽查 |
|---|---|---|---|
| Liu, Wang, Li, Zhu, Ding，"Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures"，IEEE RA-L 10(10):10234–10241, 2025，DOI [10.1109/LRA.2025.3598620](https://doi.org/10.1109/LRA.2025.3598620) | [P_2025_liu_gruftc](../survey_tree/cards/P_2025_liu_gruftc.CN.md) | 已读全文（学生下载的出版社 PDF） | 5 条引文全部在所称页上（p.4 自适应律含义、p.6 故障注入方式、p.6 48 次实机、p.7 约 1 s 检出、p.8 漏检）；阈值 0.7、Algorithm 1、人形仅仿真、数据集链接另核 |
| Rohrs, Valavani, Athans, Stein，"Robustness of continuous-time adaptive control algorithms in the presence of unmodeled dynamics"，IEEE TAC 30(9):881–889, 1985，DOI [10.1109/TAC.1985.1104070](https://doi.org/10.1109/TAC.1985.1104070)（含 Åström 评注） | [NC_1985_rohrs_adaptive](../survey_tree/cards/NC_1985_rohrs_adaptive.CN.md) | 已读全文（学生下载的扫描版，OCR 差，代理按页面图像转录） | 8 条引文对照页面图像核过（p.881 摘要两句、p.881 "nonadaptive linear designs"、p.882 "futile to try to model"、p.882 "panacea"、p.886、p.887、p.888、p.889 Åström）；脚本逐字核对的 17 条失败全部来自 OCR 粘连 |
| Hespanha, Liberzon, Morse，"Overcoming the limitations of adaptive control by means of logic-based switching"，Syst. Control Lett. 49(1):49–65, 2003，DOI [10.1016/S0167-6911(02)00342-0](https://doi.org/10.1016/S0167-6911(02)00342-0) | [NC_2003_hespanha_switching](../survey_tree/cards/NC_2003_hespanha_switching.CN.md) | 已读全文（[Yale 副本](https://www.eng.yale.edu/controls/2003/overcoming.pdf)，期刊版式 49–65 页） | 4 条引文在所称期刊页上（p.50、p.53、p.56、p.62）；脚本的 5 条失败来自提取时丢掉的 "fi" 连字 |

### 1.1 Hespanha 原文去哪找了（任务 B 的检索记录）

| 地方 | 结果 |
|---|---|
| OpenAlex（DOI 查询） | 期刊版标为非开放获取 |
| Semantic Scholar API | 给出 openAccessPdf：eScholarship（UC，GREEN） |
| eScholarship 落地页与 PDF | 脚本 403（CloudFront），未取到 |
| Unpaywall | 拒绝占位邮箱（422），跳过（不填个人邮箱） |
| CiteSeerX | 404 |
| Hespanha 的 UCSB 主页 | 无法连接 |
| Liberzon 的 UIUC 主页 | 403 |
| **Yale controls 组站点** | **开放，取到期刊版式全文，已读** |

权威性：版式、页码与正式发表版一致，可视为同一文章；网站未写授权条款，所以只引用、不再分发。与原文相比**没有内容损失**，只是 pdftotext 丢了希腊字母和下标（引文避开了这些位置）。替代品（Hespanha 的监督控制教程、Morse 1996、Anderson 等多模型自适应、Safonov 未证伪控制）**因此没有去读**；未证伪控制只有本文的一句指向（p.50），要用作依据需另读 Safonov & Tsao 1997。

### 1.2 Liu RA-L 2025 对 gap 4、5 和切入点 F 的影响

| 项目 | 事实（页码见卡片） | 判断 |
|---|---|---|
| 估计什么 | 逐关节连续力矩保留率 η_j∈[0,1]，τ_real = η·τ_cmd（p.2）；GRU 给全 12 关节的 η̂ 并按滤波后 < 0.7 判故障（p.3、p.5）；被判故障的关节再用积分自适应律 η̂̇ = Γ·(q̃ + μ·q̃̇) 细化（p.4）；没有稳定性证明 | 是"已发表的连续健康度在线估计"，但只在被判故障的关节上、模型基 |
| 平台与控制器 | A1 实机 + 人形仅仿真；NMPC + WBC（`legged_control`），η̂ 只进 WBC 力矩项（p.4–5）；**无 RL 策略** | 与学习型策略的条件输入不同类 |
| 故障与实验 | 部分力矩跟踪失效，1–2 关节，第 15 s 阶跃、常值；实机用缩放力矩指令模拟（p.6），48 次（4 策略 × 4 故障 × 3 速度），重复次数未写 | 没有锁死 / 自由摆 / 轮子；没有渐变故障 |
| 估错的后果 | **没有**误诊、延迟、阈值敏感性实验；只有三处顺带观察：只用自适应律会对健康关节"过补偿"（p.6–7）、只用 GRU 估计抖动导致振荡（p.7）、IMU 漂移这类轻微退化被漏检（p.8，作者唯一承认的局限） | T17 记为"无（有对照策略层面的观察）" |
| gap 4（轮腿冗余） | 无轮（"wheel" 0 次） | **不变** |
| gap 5（执行器整体变弱） | 逐关节、1–2 个，不是全身统一变弱；不是 RL | "全身整体变弱 + RL"仍未见；S4 维持 3（连续估计已发表这一点本来就算进去了） |
| F 的改变条件第 9 条 | "若 Liu 已做估计误差对补偿的影响实验，F 的 S4 降 1" | **未触发**，F 的 S4 维持 4；但 Liu 是 F 必须引用的最近模型基工作（它的漏检观察可作动机） |

---

## 2. C1：自适应 / 上下文策略比自己的鲁棒回退差；何时信任适应模块；按闭环后果门控

### 2.1 结论：**部分开放**
- (i) **系统记录：未找到（开放）。** 事实：GRAM §IX 只说可能 "lead to failures in extreme OOD scenarios"；结果段说远 OOD 时 "GRAM achieves robust performance comparable to robust RL"；表 III 远 OOD 平均 GRAM 0.58 ± 0.01、单独训练的鲁棒 RL 0.59 ± 0.01（主编者用 arXiv v3 PDF 核过）。这是 4 类远 OOD 的平均，对照的是**另一个策略**而不是 GRAM 自己的 z=0，也没有看门控是否触发。A-RMA（2205.15299，已读摘要）只说估计器不准会伤害策略；Cerebellar-Inspired（2602.07227，MuJoCo）报告最严重故障下自适应性能下降。没有一篇做"自适应 vs 自己的鲁棒点"的逐条件对照。
- (ii) **按闭环后果门控：思想已有，核心组合未见。** 事实见 2.3 表。足式 / 人形里切换的对象都是"两个独立策略"或"一族策略"，信号是估计回报 / 学到的安全价值 / 回合回报；没有一篇在**同一策略的自适应隐变量与鲁棒隐变量之间**、用**跟踪误差 / 动力学预测残差 / 价值骤降**做秒级门控，并与估计器不确定性门控对照。
- (iii) **剩余空间（判断）**：见摘要第 1 条的 (a)(b)(c)。新意不能写成"按后果切换"，只能写成"隐变量自适应分支的信任判据：不确定性为什么漏触发、哪种闭环信号够用"。前提仍是种子 2/3 复核（E1.1）。

### 2.2 最近的 3 篇与审稿人会怎么说
1. **VB-Com: Learning Vision-Blind Composite Humanoid Locomotion Against Deficient Perception**（Ren 等，arXiv [2502.14814](https://arxiv.org/abs/2502.14814)，预印本，已读全文 §IV）。人形，回报估计器只用本体历史，估计两个策略的回报，"we introduce a threshold G_th trigger that can also prompt the policy switch"（§IV-C，主编者核过）。审稿人："按估计回报在两个策略间切换已有，你们只是把两个策略换成 gram 与 zero。"回应：它切的是感知配置；回报估计器本身在动力学 OOD 下也会错，它只测了感知失效。
2. **SAC-Loco: Safe and Adjustable Compliant Quadrupedal Locomotion**（Zhang 等，arXiv [2509.23223](https://arxiv.org/abs/2509.23223)，预印本，已读相关章节）。Go2，教师-学生的顺从策略 + 基于捕获点的安全策略，部署时由学到的安全价值选策略。审稿人："自适应策略 + 鲁棒回退 + 价值门控，就是你的架构。"回应：它的目标是外力顺从，价值在训练内的失败数据上学；没有"自适应比回退差"的分析，也没有隐变量可信度。
3. **Risk-Aware Reinforcement Learning with Bandit-Based Adaptation for Quadrupedal Locomotion**（Zeng & Dixit，arXiv [2510.14338](https://arxiv.org/abs/2510.14338)，预印本，已读相关章节）。Go2，一族 CVaR 风险等级策略，"a multi-armed bandit framework that uses only observed episodic returns, without any privileged environment information"（摘要，主编者核过）。审稿人："在线按闭环回报选鲁棒等级已有，还有硬件。"回应：回合级、分钟量级，没有隐变量自适应分支。

次近：**Adapt On-the-Go (ROAM)**（Chen 等，arXiv [2311.01059](https://arxiv.org/abs/2311.01059)，已读摘要，venue 未核）：Go1 实机，单回合内按"perceived value"选择并调整预训练行为。

### 2.3 相关论文（按领域）

| 领域 | 论文（状态，id / DOI） | 做了什么 | 与 (i)/(ii) 的距离 | 读法 |
|---|---|---|---|---|
| 足式（基础方法） | GRAM（RA-L 2026，DOI 10.1109/LRA.2025.3641155，arXiv [2412.04323](https://arxiv.org/abs/2412.04323)） | 认知方差把隐变量偏向 z=0 | (i) 只承认、平均层面持平；(ii) 门控是不确定性 | 已读全文（arXiv v3；RA-L 版未读） |
| 人形 | VB-Com（预印本，2502.14814） | 估计回报切换视觉 / 盲策略 | (ii) 最近；非隐变量 | 已读全文 |
| 四足 | SAC-Loco（预印本，2509.23223） | 学到的安全价值切换策略 | (ii) 价值门控 | 已读相关章节 |
| 四足 | Zeng & Dixit（预印本，2510.14338） | 回合回报老虎机选鲁棒等级 | (ii) 按回报，回合级 | 已读相关章节 |
| 四足 | ROAM（2311.01059） | 按价值选预训练行为 | (ii) 价值选择 | 已读摘要 |
| 四足 | CARO（预印本，[2608.24217](https://arxiv.org/abs/2608.24217)） | 物理模型力矩残差作为策略输入 | (ii) 用残差但不门控 | 已读摘要 + 引言 |
| 四足 | RENet（预印本，[2509.09283](https://arxiv.org/abs/2509.09283)） | 双估计器，感知失效触发切换 | (ii) 由传感器故障触发 | 已读相关段 |
| 人形 | RAPT（预印本，[2602.01515](https://arxiv.org/abs/2602.01515)） | 50 Hz 模型预测偏差监控 | (ii) 预测残差，只报警不切换 | 已读摘要 |
| 人形 | BAT（预印本，[2604.01064](https://arxiv.org/abs/2604.01064)） | 按输入熟悉度路由两个控制器 | (ii) 输入层，非后果 | 仅题录 |
| MuJoCo | Cerebellar-Inspired Residual Control（预印本，[2602.07227](https://arxiv.org/abs/2602.07227)） | 冻结策略 + "performance-gated adaptation" | (i)(ii) 都沾边，仅仿真 | 已读相关段 |
| 空中 | Ward 等（预印本，[2509.02808](https://arxiv.org/abs/2509.02808)） | 归一化流 OOD 分数切到安全控制器 | (ii) 输入分布监控 | 已读摘要 |
| 操作 | TRIAGE（预印本，[2603.08128](https://arxiv.org/abs/2603.08128)） | 区分观测噪声与模型失配再路由 | 支持"一个标量门控不够" | 已读摘要 |
| 元 RL | SPARC（AAAI 2026，[2511.09737](https://arxiv.org/abs/2511.09737)）、MIER、CORRO 等 | 上下文推断在偏移下失效的修补 | (i) 通用层面 | 仅摘要 / 题录 |
| 控制理论 | Rohrs 1985；Hespanha 等 2003 | 见第 1 节 | 思想谱系 | 已读全文 |
| 控制理论 | Sun & Jadbabaie（预印本，[2603.14762](https://arxiv.org/abs/2603.14762)） | 在线学习监督切换，线性系统 | (ii) 理论最近 | 已读摘要 |
| 引用 GRAM 的 | S2 返回 8 篇：Post-Hoc Robustness（2606.03521）、Task-Conditioned Uncertainty Costmaps（2605.00261）、2506.00472 等；TriAdapt、FDC-MPPI、Bridging Nav-Loco 无 arXiv、未读 | 都不涉及 (i)(ii)（按题名 / 摘要判断） | — | 仅题录 / 摘要 |

---

## 3. C2：持续侧向力 / 侧向冲击（轮足）

### 3.1 结论：**部分开放，空间比原来小**
- 事实：四足"持续力 / 冲击 + 方向"工作很多；SAC-Loco（Go2）在 2304 种力 × 方向 × 时长配置上扫描，原文："due to its structural anisotropy, it can sustain a larger force in the longitudinal (x-axis) direction than in the lateral (y-axis) direction"，并通过偏航对准 "converting lateral disturbances into longitudinal ones"（Sec. III），还测出 HAC-LOCO 侧向明显掉分（Sec. IV）。
- 事实：**LocoWM（Go2-W）**："all methods tolerate larger lateral pushes than forward or backward pushes"（Sec. 4.4，主编者核过）；它的指标是背上未固定货物不掉，机器人 0.5 m/s 前进中推躯干。
- 事实：没找到轮足底座被持续大力拉 / 大冲量的系统评测；没找到轮足纵横不对称的记录与机理；没找到轮足用转轮 / 偏航对准力的工作。
- 判断：剩下的只有"轮足上（轮子只能前后滚）持续大侧向力的系统记录 + 机理（横滚主导）+ 与普通 Go2 对照 + 用轮子实现对准"。LocoWM 的相反结果让"方向性取决于训练 / 指标"（H2）的可能性上升，**E2.1（普通 Go2 对照）和 E2.2（K2）变得更必要**；还应在我们的数据里用与 LocoWM 相近的"推力大小 × 方向"扫描对齐指标。

### 3.2 最近的 3 篇与审稿人会怎么说
1. **SAC-Loco**（2509.23223）：审稿人："四足的纵横不对称和偏航对准都已有，你只是装了轮子。"回应只能靠"轮子带来本质不同（滚动方向约束、横滚主导）"的证据。
2. **LocoWM: High-Precision Locomotion through World-Model-Guided Residual Adaptation**（Zhao 等，arXiv [2609.39179](https://arxiv.org/abs/2609.39179)，预印本，已读相关章节）：审稿人："同一平台已有方向性结果且与你相反，请解释（指标、推力形式、训练分布）。"
3. **HAC-LOCO**（[2507.02447](https://arxiv.org/abs/2507.02447)）/ **FACET**（[2505.06883](https://arxiv.org/abs/2505.06883)）：HAC-LOCO 实机有 45 N 侧向持续绳拉（Fig. 4 图题 "Compliant performance of different controllers at impact and persistent lateral forces."，主编者核过）；FACET 训练含 y 向持续力。审稿人："侧向持续力不新。"

### 3.3 卡片 2 点名的四篇：核验

| 论文 | arXiv / 状态 | 机器人 | 力 | 方向 | 纵横不对称 | 读法 |
|---|---|---|---|---|---|---|
| FACET: Force-Adaptive Control via Impedance Reference Tracking for Legged Robots | 2505.06883，预印本 | Go2，无轮 | 训练持续力 x、y ≤ 40 N；冲击峰值 80–200 N、持续 0.4–0.6 s；实机拉到 100 N | 训练 x、y 都有 | 未报告 | 已读全文 |
| HAC-LOCO: Learning Hierarchical Active Compliance Control for Quadruped Locomotion under Continuous External Disturbances | 2507.02447，预印本 | Go1，无轮 | 训练 ≤ 50 N；实机侧向冲击 + 45 N 绳拉 | 实机侧向 | 未报告（SAC-Loco 测出它侧向掉分） | 已读全文 |
| Learning H-Infinity Locomotion Control | 2404.14405，预印本 | Aliengo / A1，无轮 | 训练 ≤ 100 N；冲击 150 N | x、y 分别测，只给图 | 文字未写 | 已读全文 |
| Disturbance-Aware Adaptive Compensation in Hybrid Force-Position Locomotion Policy for Legged Robots | 2506.00472，预印本（S2 标 ICRA，未核） | Go2，无轮 | X、Y 各 100 N，每 5 s 换向；实机侧向摆锤 | X、Y 分开 | 未报告 | 已读全文 |

**更正**：卡片 2 原写 FACET "冲量到 200 N·s"，核不到；原文是峰值力 80–200 N（持续 0.4–0.6 s）。其余数字与卡片一致。

### 3.4 其他相关（节选；全部条目见代理草稿，已并入此表的为决策相关者）

| 领域 | 论文 | 测侧向？ | 轮子？ | 读法 |
|---|---|---|---|---|
| 四足 | PA-LOCO（[2407.04224](https://arxiv.org/abs/2407.04224)，预印本）：摆锤侧向冲击 | 只测侧向 | 无 | 已读相关章节 |
| 四足 | PACE（[2611.27061](https://arxiv.org/abs/2611.27061)，预印本）：关节空间扰动观测器 + 前馈补偿，含外力 | 摘要未分方向 | 无 | 已读摘要 |
| 轮式四足 | 2601.10723（预印本）：随机推，成功率表 | 前后与侧向混合 | 有 | 已读相关章节 |
| 轮足 | 2609.13779（预印本）：末端操作力估计 | 末端力，非底座 | 有 | 已读摘要 |
| 轮足 | Machines 14(5):568, 2026（DOI 10.3390/machines14050568，MDPI 开放获取） | 未知（站点对脚本 403） | 有 | 仅题录 |
| 轮足 | IEEE T-ASE 2025，DOI 10.1109/TASE.2025.3620908 | 未知 | 有 | 仅题录 |
| 轮式双足 | 2611.04357（预印本）：MHE + MPC，只做矢状面 | 否 | 有 | 已读相关章节 |
| 人形 | 2611.04204（预印本）：左右两向耐推 175 N 对 80 N | 是，左右不对称 | 无 | 已读相关章节 |
| 人形 | 2611.38538（预印本）：侧向边界大于前后 | 是 | 无 | 已读相关章节 |
| 车辆 | 横向载荷转移率 LTR 与侧翻预防（Larish 2013 T-VT 等） | 自身转向引起的侧向加速度 | 车轮 | 仅题录 |

判断（车辆类比）：LTR（左右轮垂直力差 / 和）可当"侧向力把重量压到外侧轮"的可测代理量，用来解释横滚摔倒；但车辆文献研究的是自身转向，不是外推，不能当同类先行工作。

---

## 4. C3：组合扰动的超加性交互

### 4.1 结论：**部分开放**
- 事实：LIBERO-Plus（[2510.13626](https://arxiv.org/abs/2510.13626)，CVPR 2026 poster 按搜索结果，未核官方页）§5 对两两组合做"独立乘积 vs 联合实测"，卡方检验，"Generalization is intrinsically non-decomposable. The consistent negative compositionality gap reflects interaction effects among perturbations"（Finding 9，主编者核过）。LIBERO-CTRL（[2609.15940](https://arxiv.org/abs/2609.15940)，预印本）摘要："Compound robustness therefore cannot be characterized from aggregate single-axis success rates alone"（主编者核过）。Dulac-Arnold 等（Machine Learning 2021，DOI 10.1007/s10994-021-05961-4）§2.10："combining them together creates a surprisingly difficult task"（主编者核过）。
- 事实：足式 / 轮足 RL 中按因子交叉、报告"组合比单因素预测更差"的论文**没找到**；AcL（2503.21401）只有故障 + 推 / 踢 / 背包的演示；"让鲁棒性可组合"的方法（2210.00350、DMCM 2509.01297）面向未见组合，没检验超加性。
- 判断：作为**足式物理因子上的新现象**仍开放；作为**方法**不能声称（必须引 LIBERO-Plus、LIBERO-CTRL）。足式的优势是能直接检验"力矩饱和"（E3.2）和"练过单因素后交互是否消失"（E3.1/E3.2），这是 VLA 感知扰动做不到的。

### 4.2 最近的 3 篇与审稿人会怎么说
1. LIBERO-Plus：审稿人："诊断方法已有，你只是换了领域。"
2. LIBERO-CTRL：审稿人："只看汇总存活率的乘积有盲点，应逐初始状态配对。"——我们的三模式 / 单因素是不同回合，配对做不到，必须写成限制。
3. Dulac-Arnold 2021：审稿人："组合更难是常识。"回应：新增的是量化的超加性和原因区分。

### 4.3 相关论文（节选）

| 领域 | 论文 | 测交互？ | 读法 |
|---|---|---|---|
| 机器人鲁棒性 | LIBERO-Plus（2510.13626） | 是（VLA） | 已读 §5 |
| 机器人鲁棒性 | LIBERO-CTRL（2609.15940） | 是（配对） | 已读摘要 + 主体 |
| 机器人鲁棒性 | THE COLOSSEUM（RSS 2024，[2402.08191](https://arxiv.org/abs/2402.08191)）："When multiple perturbations are applied in unison, the success rate degrades 75%." | 只测组合 | 已读摘要 + 相关段 |
| 机器人鲁棒性 | VLA-GAUGE（[2610.16567](https://arxiv.org/abs/2610.16567)，预印本） | 只测组合 | 已读摘要 + 引言 |
| RL 基准 | Dulac-Arnold 2021（arXiv 2003.11881） | 只测组合 | 已读 §2.10 |
| RL 基准 | RRLS（2406.08406）、Packer 2018（1810.12282） | 否 | 已读相关节 / 摘要 |
| 组合泛化 | 2210.00350；DMCM（CoRL 2025，2509.01297）；CausalWorld；CompoSuite | 方法 / 基准，非交互诊断 | 已读相关节 / 摘要 |
| 足式 | AcL（2503.21401）；Rethinking Robustness Assessment（RSS 2024，2405.12424）；Dynamics Randomization Revisited（2011.02404） | 否 | 已读相关节 / 摘要 |
| 容错控制 | 变桨四旋翼执行器失效 + 风（Sensors 2023，PMC 开放）；双转子失效 + 风（2002.07837） | 方法，非交互量化 | 仅题录 |
| 测试方法 | ComOpT（2110.00761）；覆盖数组用于 CPS 测试（1908.01094）；NIST 组合测试 | 方法先例（t-way 覆盖） | 已读摘要 / 仅题录 |

---

## 5. C4：偏航指令与低摩擦跟踪（GRAM 不如原生 DR）

### 5.1 结论：**部分开放，论文价值低**
- 事实：没找到"鲁棒对抗 / 自适应训练的足式策略在偏航或低摩擦跟踪上输给普通 DR"的报告；没找到把轮足偏航跟踪当弱点量化的论文。
- 事实（间接）：Go2-W 偏航只能靠轮差速，"These platforms must generate yaw entirely through differential wheel torque and are especially susceptible to load transfer at high yaw rates."（2606.26313 §I，主编者核过）；"DR / 鲁棒训练使策略保守"：2503.10484 摘要 "leading to overly conservative behaviors that sacrifice peak performance"（主编者核过）；2207.02016 附录 E："For more complex tasks (locomotion), DR still performs better since the performance is more affected by the model mismatch."（主编者核过）；反例 2507.08303（人形选择性对抗训练，跟踪误差降 32%，摘要核过）。
- 判断：剩下的很窄，审稿人最可能说"训练配置问题"。**关闭条件**：读 GRAM 与 M0 的指令采样配置（不需 GPU），若 |wz| 分布不同，直接关闭。维持"只作 GRAM 局限说明"。

### 5.2 最近的 3 篇与审稿人会怎么说
1. **Racing a Wheeled Quadruped: Active Load Transfer Mitigation via Model Predictive Control**（arXiv [2606.26313](https://arxiv.org/abs/2606.26313)，预印本，已读全文）：审稿人："它支持'轮足转向是物理难点'，但它是 MPC 赛车，不是鲁棒性对比。"
2. **Learning Robotic Policy with Imagined Transition**（Xiao 等，arXiv [2503.10484](https://arxiv.org/abs/2503.10484)，预印本，已读前部）：审稿人："这是 DR 对名义训练的权衡，不能推出对抗 / 自适应比 DR 差，需要你自己证明。"
3. **Keep on Going: Learning Robust Humanoid Motion Skills via Selective Adversarial Training**（Zhang 等，arXiv [2507.08303](https://arxiv.org/abs/2507.08303)，预印本，已读摘要与片段）：审稿人："对抗训练不必然保守，可能只是 GRAM 的对抗太强。"

其余：Lee 等 Sci. Robot. 2024（DOI 10.1126/scirobotics.adi9641，Crossref 核过）低层策略 yaw 采样 ±1.5 rad/s、只报线速度误差；FLORES（2507.22345）加 hip-yaw 转向机构，测能耗不测偏航误差；Friction-Aware Safety Locomotion（2409.09845）平台是轮式倒立摆而非四足；skid-steer 车辆打滑模型（2402.18065）只作物理类比。

---

## 6. 对 [candidate_gaps](../../05_experiments/capability_map/candidate_gaps.CN.md) 的改动（判断；S1–S5 标准不变）

| # | 原分 | 新分 | 改了什么 | 为什么 |
|---|---|---|---|---|
| 1 门控 | 5/5/3/4/3 = 20 | 5/5/3/**3**/3 = **19** | S4 4 → 3 | 足式 / 人形里已有按估计回报、安全价值、回合回报、行为价值切换策略的实例（VB-Com、SAC-Loco、Zeng & Dixit、ROAM），"按后果门控"作为方法的新意收窄；"系统记录漏触发"仍未见，所以不降到 2 |
| 2 侧向力 | 4/4/5/3/2 = 18 | 4/4/5/**2**/2 = **17** | S4 3 → 2 | 四足的纵横不对称与偏航对准已写进 SAC-Loco；同平台 LocoWM 报告相反方向性，审稿人必问；若 E2.1 显示轮足特有，S5 仍可 +1（原条件保留） |
| 3 组合交互 | 3/4/3/4/4 = 18 | 3/4/3/4/**3** = **17** | S5 4 → 3 | "独立乘积 vs 实测"的诊断方法已有（LIBERO-Plus、LIBERO-CTRL），"组合更难"是已知结论；只剩足式证据与原因区分 |
| 4 轮腿冗余 | 19 | 19 | 只改文献初查一栏 | Liu 无轮 |
| 5 执行器整体变弱 | 16 | 16 | 只改文献初查一栏 | Liu 是逐关节、模型基；全身整体变弱 + RL 仍未见 |
| 7 偏航 / 低摩擦 | 17 | 17 | 只改文献初查一栏 | 结论与原卡一致 |
| F（04 第四部分） | 19 | 19 | — | 改变条件第 9 条未触发 |

**这些分数的改变条件**：Semantic Scholar / OpenAlex 恢复后补跑（尤其 GRAM 的 11 篇引用、足式 + compound / interaction、轮足 + push）若找到"足式里自适应 vs 自身鲁棒点的逐条件对照"，gap 1 的 S4 再降 1；若找到轮足持续侧向力的系统评测，gap 2 的 S4 降到 1。

## 7. 学生需要下载（合并清单，只列付费且影响判断的）

| # | 题目 | DOI | 为什么 | 优先 |
|---|---|---|---|---|
| 1 | Residual Policy Optimization With Trust Region Constraints: A Learning Framework for Stable and Agile Wheel-Legged Locomotion（IEEE T-ASE, 2025） | [10.1109/TASE.2025.3620908](https://doi.org/10.1109/TASE.2025.3620908) | 2025 年正式发表的轮足 RL；Xplore 页面脚本取不到，**不知道有没有推扰 / 侧向力评测**，决定 gap 2 的"轮足未见"是否成立 | 中 |
| — | （非付费，只是脚本被 403）Robust Locomotion Control of Quadrupedal Wheel-Legged Robots via Contrastive History-Aware Reinforcement Learning in Complex Environments，*Machines* 14(5):568, 2026 | [10.3390/machines14050568](https://doi.org/10.3390/machines14050568) | 同上；MDPI 开放获取，浏览器直接下载 | 中 |

其余决策相关论文都有 arXiv 全文；Rohrs、Hespanha、Liu 已读完，不再需要下载。

## 8. 覆盖（在哪里查了、什么失败、为什么）

| 来源 | C1 | C2 | C3 | C4 | 备注 |
|---|---|---|---|---|---|
| arXiv API（检索 + id_list 核对） | 5 条检索；15 个 id 核对 | 约 25 条 | 约 26 条；25 个 id 核对 | 约 18 条；14 个 id 核对 | 布尔 / 短语检索很窄，0 命中常见；所有用到的 id 标题都对得上 |
| arXiv 全文（PDF / HTML） | 5 篇 | 12 篇 | 6 篇 | 4 篇 | 主编者另下载 13 篇 PDF 抽查引文 |
| WebSearch（代 Google Scholar） | 16 条 | 约 14 条 | 约 14 条 | 6 条 | 主编者另 2 条（GRAM 后续、自适应比鲁棒差），找到 ROAM、PACE |
| Semantic Scholar API | 引用接口成功一次（8 篇）；4 条关键词全 429 | 约 10 条，8 条 429 | 全 429 | 前两条 429 | 主编者写稿前再试 4 条 × 3 次退避，仍全 429 |
| OpenAlex | 解析到 GRAM（被引 11），引用查询被"免费日预算用尽"拒绝 | 同 | 同 | 6 条全 429 | 需要注册 key（要邮箱），没有用个人信息去注册 |
| Google Scholar 直连 | 重定向到验证页 | 无入口 | 未查 | 未查 | |
| IEEE Xplore 公共检索页 | HTTP 418 | 空页（JS） | 未查 | 未查 | |
| OpenReview API | 2 条，噪声大，只出 PROOF 等已知条目 | 约 4 条，无新条目 | 未查 | 未查 | |
| Crossref | 沿用前一轮 | 约 6 条 | Dulac-Arnold DOI | Lee 2024 DOI | |
| Unpaywall / CiteSeerX / 作者主页（任务 B） | 见 1.1 | | | | |

**由此可能漏掉的**：只在 IEEE / Springer / Elsevier 发表、没上 arXiv 的轮足与容错论文（尤其中文团队的轮足期刊论文）；引用 GRAM 但 S2 未收录的 3 篇以上；措辞与检索式不同的工作。学生的原生检索（TODO 第 23–26 项）仍是补这块的唯一办法。

代理草稿与核对用文本：`scratchpad/c1–c4/*_draft.CN.md`、`scratchpad/spot1206/`（会话临时目录，不入库）。
