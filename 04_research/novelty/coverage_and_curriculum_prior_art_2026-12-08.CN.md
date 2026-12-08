# 覆盖集（想法 A）与“哪里不会练哪里”（想法 B）的已有文献核查

日期：2026-12-08
做法：WebSearch（普通 + extended）约 20 次，关键词按任务说明轮换；对重点论文用 WebFetch 打开 arXiv 摘要页或 HTML 全文、或下载 PDF 直接看页面。只列事实，不给建议。

标记说明：
- **[已核对-全文]**：打开了 arXiv HTML 全文或 PDF，相关细节出自正文
- **[已核对-摘要]**：只打开了 arXiv 摘要页
- **[未核对]**：只在搜索结果摘要里看到，没打开原文

名词解释：
- **覆盖阵列 / 正交设计（covering array / orthogonal design）**：软件测试里的组合设计。“强度 2”指任意两个因素的任意取值组合至少（正交设计为恰好等次数）出现一次，用很少的组合覆盖所有“两两搭配”。
- **自动课程（automatic curriculum）**：训练中根据智能体当前表现，自动调整训练任务的抽样比例。
- **留出组合（held-out combination）**：训练时故意不给、只在测试时出现的故障组合，用来测泛化。

---

## A. 想法 A：“覆盖集”——挑一个小训练子集，泛化到没见过的组合

| 论文 | 出处/年份 | arXiv/DOI | 一句话做了什么 | 训练组合怎么选 | 代码 | 与想法 A 的差别 | 核对 |
|---|---|---|---|---|---|---|---|
| Harness Scaling for Generalizable Agentic Reinforcement Learning | arXiv 预印本 2026-10 | 2610.29458 | 大模型智能体 RL，5 个“外壳”因素 × 3 个取值 = 243 种组合，只训练 18 种 | **强度 2 正交设计**（每对取值等次数出现，λ=2，N=18），另取 18 个不重叠组合做留出测试 | 未给出 | 方法形态与想法 A 几乎一致（组合设计挑训练子集 + 测未见组合），且与“随机 18 个”对照：结构化 18 个更好（如 PinchBench 56.24 vs 51.28）；还称优于用全部 243 个（同预算，只在图中）。**但领域是 LLM 智能体，不是机器人/故障** | 已核对-全文 |
| CompoSuite: A Compositional RL Benchmark | CoLLA 2022（PMLR v199） | 2207.04136 | 机械臂 4 轴×4 取值=256 个组合任务，测组合泛化 | 在部分组合上训练、测未见组合（具体划分方式未核对；未见用组合设计挑子集） | 有（开源基准） | 机器人组合泛化基准，但组合是“物体/目标/障碍/机械臂”，不是故障；子集不是覆盖阵列 | 未核对（只看到搜索摘要） |
| Towards Embodiment Scaling Laws in Robot Locomotion | CoRL 2025 | 2505.05753 | 1012 个生成的机器人形态，训练集取 5%–100%，测留出 20% | **随机子集** | 只有项目页 | 研究“训练对象数量 vs 泛化”（对应问题 C），但对象是形态不是故障，子集随机、没有组合设计 | 已核对-全文（前 10 万字） |
| CAPABLE: Capability-Aware Policy Adaptation via Behavioral Latent Encoding | arXiv 预印本 2026-10 | 2610.11971 | Franka 机械臂关节卡死下的残差策略 | 只训练 j0、j4、j5、j6 四个关节卡死，测未见关节 j2 + 5 种未见故障类型；另做“留一关节”实验 | 只有项目页 | 有“训练子集→未见故障”的设计，且明确写“故障空间太大无法全覆盖”；**但只是单关节故障，子集选取未说明原则，不是组合设计** | 已核对-全文 |
| （软件测试侧）RL 生成成对测试集，如 APT-DRL | ScienceDirect 2025 等 | — | 用 RL 去**生成**覆盖阵列 | — | — | 方向相反：RL 是工具，不是被训练的策略 | 未核对 |

结论性事实（只陈述搜索结果）：
- 没有搜到任何把覆盖阵列 / 成对设计 / 正交设计用于**挑选机器人故障组合（或任何机器人域随机化参数组合）**作为训练集的论文。几次专门搜索（covering array + RL、pairwise + domain randomization、orthogonal array + sim-to-real）都只返回软件测试或无关结果。
- 最接近的形态是 2610.29458（LLM 智能体领域）。
- 故障容错文献里的“训练子集”都是人工指定：FT-WBC 只训单腿三关节同时削弱；MoE（2606.25965）只取 4 个代表工况并称其为“全故障空间的代表性子集”；ReLimb（2612.08960）只训左侧、靠镜像覆盖右侧；CAPABLE 只训 4 个关节。没有一篇说明子集是按组合覆盖原则选的。

## B. 想法 B：“哪里不会练哪里”——按每种故障的当前成功率重新分配抽样

### B(i) 通用方法（经典论文）

| 论文 | 出处 | arXiv | 一句话 | 核对 |
|---|---|---|---|---|
| Teacher-Student Curriculum Learning | IEEE TNNLS 2019（arXiv 2017） | 1707.00183 | 老师按“学习进度”斜率给子任务分配抽样 | 已核对-元数据（标题/日期） |
| Teacher algorithms for curriculum learning of Deep RL in continuously parameterized environments（ALP-GMM） | CoRL 2019 | 1910.07224 | 在连续任务参数空间用高斯混合 + 绝对学习进度选任务 | 已核对-元数据 |
| Active Domain Randomization | CoRL 2019 | 1904.04762 | 学一个采样器，专挑与参考环境差异大的随机化参数 | 已核对-元数据（代码有） |
| Solving Rubik's Cube with a Robot Hand（ADR） | OpenAI 2019 | 1910.07113 | 自动域随机化：表现达标就扩大随机化范围 | 已核对-元数据 |
| Prioritized Level Replay | ICML 2021 | 2010.03934 | 按 TD 误差等“学习潜力”分数优先重放关卡 | 已核对-元数据 |
| Emergent Complexity … via Unsupervised Environment Design（PAIRED） | NeurIPS 2020 | 2012.02096 | 对手按“遗憾值”生成环境 | 已核对-元数据 |
| Evolving Curricula with Regret-Based Environment Design（ACCEL） | ICML 2022 | 2203.01302 | 遗憾值 + 编辑关卡的进化课程 | 已核对-元数据 |
| Rapid Locomotion via RL | RSS 2022 | 2205.02824 | 四足速度指令的网格自适应课程（达标格子向邻格扩展） | 已核对-元数据 |

（venue 中 TNNLS/ICML/NeurIPS 来自记忆，arXiv 元数据里没写，属 **[未核对]**；CoRL 2019、RSS 2022 在 arXiv comment 中写明。）

### B(ii) 用在故障 / 损伤上的（重点）

| 论文 | 出处/年份 | arXiv | 一句话 | 训练故障怎么选/抽 | 是否“按当前表现重分配故障类型” | 代码 | 与想法 B 的差别 | 核对 |
|---|---|---|---|---|---|---|---|---|
| Residual Fault Adaptation for Dexterous In-Hand Manipulation Under Runtime Joint Faults | arXiv 预印本 2026-09 | 2609.17404 | 16 关节 LEAP 灵巧手转方块，运行中关节故障 | 6 种故障模式（卡死、限位、间歇掉线、增益降、延迟、偏置）×随机关节×严重度×发生时刻；**每次只 1 个关节** | **是**：按“故障模式”统计成功率（EMA），权重 ∝ 1 − 平均成功率，每 500 步更新，只改 6 种模式的相对频率 | 未提 | 与想法 B 机制几乎相同，但单位是“故障模式”而不是“多关节组合”；是机械手不是足式；对比是“固定权重”而非严格均匀，提升很小（混合故障成功率 90.55→91.26） | 已核对-全文 |
| Fault-Aware Robust Control via Adversarial RL | arXiv 预印本 2020 | 2011.08728 | D'Claw 手与 D'Kitty 四足，任意 1–2 个关节损坏 | **对手贪心搜索**：逐个试关节，选让策略表现最差的加入损坏集合，然后在该配置上训练 K 回合，再搜索 | 是（对抗式“挑最差组合”），不是概率重加权 | 未给 | 最接近“在足式机器人上挑当前最差的故障组合来练”；但用贪心找单个最差配置，不维护各组合成功率表；没和均匀抽样对比 | 已核对-全文 |
| RL with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control（ACDR） | arXiv 预印本 2021 | 2111.10005 | MuJoCo Ant，一条腿执行器扭矩乘 k | 每回合均匀选 1 条腿；k 的区间按平均回报是否过阈值自动平移；发现“难→易”优于“易→难” | 自适应的是**严重度区间**，不是故障组合；只有单腿 | 未给 | 只调严重度，不分组合 | 已核对-全文 |
| Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | IROS 2026 | 2608.07328 | 68 kg 四足 Kyon，电机失力 | 每回合均匀抽 1 个关节；**按关节**记录扭矩效率 k，跟踪误差达标就把该关节的故障加重 | 按关节分别推进严重度（性能门控），不改关节的抽样概率 | 只有项目页 | 单关节；是“严重度课程”不是“抽样重分配” | 已核对-全文 |
| Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking | 2024（venue 未核对） | 2403.00398 | Go1，零力矩/卡死 | 渐进课程：平均奖励达标后依次加入膝→髋俯仰→髋横滚故障，最后均匀抽所有 | 性能门控的**阶段式**，不是按每类成功率加权 | 未提 | 单关节；阶段式 | 已核对-全文 |
| DreamFLEX | ICRA 2025 | 2502.05817 | 四足卡死/削弱 | 故障关节在 12 个中均匀抽；奖励过阈值才扩大故障参数范围 | 性能门控的严重度范围扩张 | 只有项目页 | 同上 | 已核对-全文 |
| Deep RL for Single-Shot Diagnosis and Adaptation in Damaged Robots（DA-PPO） | arXiv 预印本 2019 | 1910.01240 | Ant 与六足，关节卡死/断小腿，最多 2 处同时损伤 | **枚举全部损伤类**（Ant 33 类，六足 73 类）；六足用 4 阶段固定比例课程：100% 健康 → 60/40 健康/单损 → 70/30 健康/多损 → 全部等概率 | 否（固定阶段比例） | 未给 | 有“组合数公式 + 全枚举 + 每类结果条形图”，但阶段切换不按表现 | 已核对-全文（PDF） |
| FT-WBC | arXiv 预印本 2026-06 | 2606.24466 | Go2+机械臂，关节削弱 | 每故障回合一条腿三关节全削弱；严重度按时间线性课程 | 否 | 只有项目页 | 局限里原话：仅单执行器故障，**多关节并发故障的组合是高维的，尚未处理** | 已核对-全文 |
| AcL: Action Learner | arXiv 预印本 2025-03 | 2503.21401 | Go2，最多 4 个关节（1–2 条腿）力矩为零 | 每个故障工况一个老师（文中“11 种”与“每腿 6 种”说法矛盾）；学生每 300 步随机换故障 | 否 | 声称录用后开源 | 人工列举工况 | 已核对-全文 |
| Saving the Limping | arXiv 2022（v3 2023） | 2210.00474 | A1，单关节卡死 | 12 关节均匀抽 1 个 | 否 | 未给 | 只单关节，称多关节卡死仍能走但无数字 | 已核对-全文 |
| Multi-Task Learning of Active FT Controller for Leg Failures | ICRA 2024（搜索结果称） | 2402.08996 | SOLO8，失力/卡死 | 环境按 2:1:1 分给健康/失力/卡死 | 否（固定比例） | 未给 | — | 已核对-全文（venue 未核对） |
| Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | arXiv 预印本 2026-06 | 2606.25965 | Go2，按腿分故障，每种工况一个专家 | 4 个工况，每个约 4096 环境 | 否 | **有**：github.com/iit-DLSLab/fault-locomotion-isaaclab | — | 已核对-全文 |
| Teaching a Robot Dog New Tricks …Adversarial Task Selection | arXiv 预印本 2026-10 | 2610.10601 | B1 多技能，专练表现最差的任务 | 对抗式选最差任务 | 是，但对象是**技能/指令**，不是故障 | 未给 | 无故障 | 已核对-摘要 |
| Adversarial Fine-tuning in Offline-to-Online RL for Robust Robot Control | arXiv 2025 | 2510.13358 | 在线微调时注入对抗力矩扰动模拟执行器故障，扰动概率按课程升高 | — | 不清楚 | — | — | 未核对 |
| Meta-RL of Hierarchical FT Controller for Multiple Leg Failures in Hexapod | IEEE（文档号 10673134） | — | 六足 1/2/3 条腿失效的全部配置 | 搜索摘要称“训练全部 1–3 腿失效配置” | 未知 | 未知 | — | 未核对（IEEE 页打不开） |
| ARER-MetaRL（PMC 上的 “Meta reinforcement learning for robust quadruped locomotion under joint failures”） | 期刊未核对 | — | 卡死关节，三阶段课程逐步扩大卡死角度；称能泛化到未见故障+地形组合 | 按关节类型分阶段 | 未知 | 未知 | — | 未核对（PMC 页被验证码拦截） |
| FT-CPG | IEEE RA-L 2025（据他文参考文献） | — | Go1，一条腿任意数量关节卡死/失力 | “分段训练”，细节未查到 | 未知 | 未知 | — | 未核对 |

结论性事实：
- 搜到的足式/轮足故障论文中，**没有一篇**按“每种故障组合”的当前成功率重新分配抽样。足式里出现的自适应都是“严重度范围随表现推进”（ACDR、2608.07328、DreamFLEX、2403.00398）。
- 按故障类别成功率加权抽样，**已在机械手上出现**（2609.17404，单位是 6 种故障模式、单关节）。
- “挑当前最差的故障组合来练”在足式机器人上**已出现对抗贪心版**（2011.08728，D'Kitty，1–2 关节）。

## C. 性能随“训练故障组合数量”变化 / 专才 vs 通才差距

| 论文 | 内容 | 核对 |
|---|---|---|
| Towards Embodiment Scaling Laws（2505.05753，CoRL 2025） | 训练形态数从 5% 到 100%，留出形态上奖励约翻倍；四足/六足约 100 个形态后饱和 | 已核对-全文 |
| Harness Scaling（2610.29458） | 结构化 18 个组合 vs 随机 18 个 vs 全部 243 个 | 已核对-全文 |
| MoE（2606.25965） | 按故障分专家 vs 单一 PPO：故障工况下 MoE 奖励更高，双后腿失效差距最大；只有图，无数字 | 已核对-全文 |
| DA-PPO（1910.01240） | 报告了每个损伤类（73 类）的奖励条形图，可看出按类差异 | 已核对-全文 |
| AutoMate（2407.08028，装配） | 通才由更多专才蒸馏时成功率下降（10/20 个约 80%，40 个约 30%）；非故障 | 未核对 |

**没搜到**任何故障容错论文专门测“训练故障组合数量 → 未见组合性能”的曲线，也没有按组合报告“专才 vs 通才”差距的。

## D. arXiv 2612.08960（ReLimb）细节

[已核对-全文，arXiv HTML v1]

- 标题：ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot。机器人未具名：四腿（FL/FR/RL/RR），每腿 大腿、小腿、转向、轮 4 个关节，每腿电机共用一根电源+CAN 线；仿真 MuJoCo Warp。
- **56 类是什么**：18 个单腿类 + 38 个双腿类（都是“有不同镜像的类”）。损伤按**截断等级**定义：1 级=丢轮；2 级=丢转向模块+轮；3 级=丢小腿（剩大腿残端）；4 级=整条腿。另外电机可以“软瘫（limp）”或“断电（unpowered）”。正文**没有逐一列出 56 类**。
- 448 个测试条件 = 56 类 + 各自镜像（112）× 2 个指令方向 × 2 种发生时刻（复位时 / 运动中）；每条件 192 回合。
- **训练怎么抽**：训练回合混合了完好机体、复位时/运动中损伤、多腿截断、传感器掉线；单腿类**只在左侧训练**（FL 或 RL），镜像类不训练，靠“输出与镜像输出取平均”迁移到右侧。**没写是均匀还是加权抽样**。特权老师的引导权重 β 针对固定“难例”，随学生成功而下降。
- 每电机的总线在线标志（16 个）作为输入。
- **是否提到扩展到任意执行器级组合**：没有。局限与结论里的 4 项后续测试都不涉及任意执行器级故障组合；卡死关节只在相关工作里提到。
- 代码：未提；注明完整论文将在后续版本发布。

## 没查到 / 没法查的

- **IEEE Xplore**：直接打开文档页返回空内容（六足 meta-RL 论文 10673134、FT-CPG 无法看全文）。
- **Google Scholar**：未使用（无法自动访问）。
- **CNKI / 万方**：未检索。
- **PMC（ARER-MetaRL 一文）**：被 reCAPTCHA 拦截，标题、期刊、DOI 均未核对。
- **OpenReview / ICLR、NeurIPS 投稿**：只经由通用网页搜索间接覆盖，没有逐会检索。
- **Semantic Scholar / OpenAlex 引用图**：未做“谁引用了 PLR/ALP-GMM 且做故障”的前向引用检索，这是最可能漏掉想法 B 足式应用的地方。
- 搜索工具为通用网页搜索，结果偏 arXiv；带 2026 年编号的近期预印本未经同行评审。
- CompoSuite 的具体训练/测试划分、DA-PPO 之外的早期六足工作、无人机多旋翼多故障组合的工作：只做了浅搜，未见相关结果。
