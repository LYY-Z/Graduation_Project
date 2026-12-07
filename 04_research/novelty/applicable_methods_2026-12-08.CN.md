# 可借用的已有方法（事实汇总）：P-A"一个策略管上千种坏法"与 P-B"认不准 / 认得慢时怎么动"（2026-12-08）

> 范围（协调者 12-08 布置）：只收集事实，**不提研究想法、不给想法排序**。补在 [multifault_prior_art](multifault_prior_art_2026-12-07.CN.md)、[baseline_feasibility](baseline_feasibility_2026-12-08.CN.md) 与 [gap_solution_map](gap_solution_map_2026-12-07.CN.md) 附录 A.1 之后，那里已有的论文（AcL、MoE-FT、UMC、ROLT、Hodge、LocoFormer、URMA 的观测丢失、IT&E、PSC、Kurin/Xin 等）这里不再重复。
> 我们的问题（[cause_analysis 第 5 步](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)）：16 个电机（12 个腿关节 + 4 个轮）中任意 1–4 个在行驶中零力矩（≤ 4 个的组合共 2517 种）。给真实 16 维健康向量的通用策略（EXP-P）坏 2 / 3 / 4 个直立 0.89 / 0.67 / 0.48，专家 0.9+；换成 DAgger 训练的识别器 0.78 / 0.54 / 0.31；0.3 秒本体感觉认全"哪两个坏了"约 50 %。**P-A** = 一个策略覆盖上千种组合；**P-B** = 坏法认不准或认得慢时也要动得好。
> 做法：6 个 Sonnet 代理分方向读（形态无关策略；对称 / 条件化 / 多任务；课程与采样；P-B 学习侧；P-B 控制侧；轮足 + 对抗检索）。**全文读 18 篇**（下表标"全"），其余读相关章节（"章"）或摘要（"摘"）。主编者对 30 篇逐条用 PDF 抽取文本核对引文与页码，每篇 1–4 条，其中 18 篇核到 ≥ 3 条（SMP、MetaMorph、ModuMorph、GET-Zero、Mittal、McLean、Beck、CARE、ALP-GMM、UED 基准、Yang 对抗、A-RMA、ROA、VariBAD、ASID、Sun INDI、Heirung、Casir 论文）。只更正了几处页码（如 ALP-GMM、UED 基准、EPOpt 各差 1 页），没有发现数字错误。页码 = PDF 页。"判断"是主编者或代理的估计，其余是论文里写的事实。
> PDF 新增 47 篇，放在 `01_papers/gap_multifault/`（现共 111 个）。已逐字节查重，删掉 17 个同文异名副本：13 个是早先留下的（如 `2025_li_acl` = `2025_xu_acl`）；另 4 个是本次的新下载，其中 3 个与 `exemplars/`、`research/` 里的文件重复，1 个用不上。凡是其他文档引用过的文件名都保留了。

## 0. 术语（第一次出现时看这里）

- **形态无关策略**：同一个网络能控制关节数、连接方式不同的机器人。常见做法是把每个关节或每条肢体当成一个 **token**（网络里的一个输入单元），用图网络（GNN）或 **注意力**（Transformer 里让每个单元按权重看其他单元的机制）在 token 之间传信息。
- **拼接条件化**：把条件（例如健康向量）直接接在观测后面，这是我们现在的做法。
- **FiLM**：用条件算出每层特征的缩放和平移系数。
- **超网络**：用条件直接生成策略网络的权重。
- **对称增广**：机器人左右镜像时，把数据（观测、动作，以及我们的健康向量）也镜像一份一起训练。
- **课程 / 优先采样**：训练时不均匀地抽任务，多抽"学得最快"或"最难"的任务。
  - **regret**（遗憾）：最优表现减当前表现。
  - **CVaR 采样**：只用最差的 ε 比例样本训练。
- **贝叶斯自适应 / 信念策略**：策略输入"对环境的概率估计（均值 + 不确定度）"，而不只是一个点估计。
- **主动诊断**：故意做一些动作，让不同坏法的表现拉开，好认出来。
- **控制分配 / 效率矩阵 B**：B 描述每个执行器对总力 / 力矩的贡献。控制分配就是按 B 把"想要的总力"分给各执行器。
- **INDI**：增量非线性动态逆，一种只用测量到的加速度做增量修正的飞控。
- **多模型自适应（MMAC）**：并行准备多个"假设坏法"的模型，按预测误差挑一个。
- **功能识别**：只认出"该怎么应对"的那一类坏法，不追求认出具体是哪几个电机。

## 1. 主表（"证据"列只写执行器失效 / 断肢相关；工作量是判断。单位 "EXP-P 一次" ≈ 4 GPU 小时：10000 次、4096 只、1 张卡，12-07 实测 17:00–20:51）

| 方法族 | 代表论文（出处，年，状态；读法） | 一句话 | 执行器失效 / 断肢证据（数字，页） | 按设计能处理任意组合？ | 代码（licence） | 用到我们这里要什么（判断） |
|---|---|---|---|---|---|---|
| 逐肢体共享模块 + 消息传递 | SMP，Huang（ICML 2020，正式；全） | 每条肢体一个共享的小网络，沿身体树双向传消息 | 用"去掉肢体"造变体：所有含躯干的连通子集（"the power set"，p.6），20 % 变体留作测试（p.6）。零样本只有回报曲线，无表格（Fig. 5）。**是开局就少肢体，不是行驶中坏** | 是（对结构）：未见过的"已知部件子集"。但网络被告知新结构 | modular-rl（licence 未标明） | 16 个电机各当一个模块。代码 20–30 h，GPU 约 2–3 × EXP-P |
| 注意力 / Transformer 形态策略 | Amorpheus（ICLR 2021，章）；MetaMorph（ICLR 2022，全）；AnyMorph（ICML 2022，章）；ModuMorph（ICML 2023，全）；Body Transformer（2024，摘）；HeteroMorpheus（IJCNN 2024，摘） | 肢体 token + 注意力，一个网络管很多形态 | MetaMorph 把"robust to hardware failures"只当动机写（p.2），测试只有参数变体，如电枢、阻尼（p.2，p.7–8）。AnyMorph 只测传感器坏（p.8）。ModuMorph：未见拓扑 1490±59 vs MetaMorph 1266±105（平地，Table 1 p.8），仍与单机器人专家有"clear performance gap"（p.6）。**都没测执行器失效** | 部分：靠掩码或 token 增删 | BoT MIT；HeteroMorpheus MIT；MetaMorph、ModuMorph 无 licence；Amorpheus 未标明 | 同 UMC（[baseline_feasibility](baseline_feasibility_2026-12-08.CN.md) §3b）：代码 30–50 h，每种子 10–20 GPU h |
| 图注意力偏置（手） | GET-Zero，Patel & Song（arXiv 2407.15002，预印本，未核录用；全） | 关节 token + 按身体图的注意力偏置 | LEAP 手拆关节 / 拆连杆：236 种图，训练 44 种，测 10 种未见（p.4–5）。训练手 16.32、未见图 10.07、未见几何 15.80（Table I, p.5）。真机少一根食指 "causes the hand to drop the cube many times"（p.6） | 是：未见过的"已知手指设计的组合"（p.5），与我们"未见坏法组合"同构 | 只有项目页 | 判断：同上一行 |
| 多形态大规模 | URMA（CoRL 2024 研讨会）；Embodiment Scaling Laws，Ai（CoRL 2025，章）；CrossFormer（CoRL 2024，摘）；UniLegs（2507.22653，摘） | 一个策略管几十到上千个机器人 | Scaling Laws 的拓扑变化是每条腿 0–3 个膝关节。真机 Go2 膝关节活动范围砍到 20/40/60 %（p.7–8）。UniLegs 学生在训练设计上为教师的 94.47 %，未见设计 72.64 %（摘要）。**都没测零力矩** | 部分 | URMA MIT；Scaling Laws BSD-3 | 判断：要先生成大量机器人，不适合单平台 |
| 解耦电机组 | DEMOS，Guo（2306.17411，预印本，章） | 按电机分组的解耦策略 | 一次一个电机卡死或加噪（Fig. 6, p.6） | 否 | 未查 | — |
| 对称增广 / 等变网络 | Mittal 等（ICRA 2024，正式；全）；SGMA，Bao（2502.01521 v4，预印本，章）；MS-PPO，Wei（2512.00727 v3，预印本，章）；MorphoSymm（IJRR 2025，摘） | 把左右 / 前后镜像的数据一起训练，或网络结构本身等变 | Mittal Table I（p.6）：攀爬回报 15.544 → 17.462，推箱 2153.3 → 2285.1。增广策略 "resilient to these asymmetries"（p.6）。SGMA 用镜像把"左前关节坏"扩成其他腿坏；真机 ANYmal D 右后 HAA 坏，训练从未见过（p.1, p.5）。MS-PPO（Go2，零力矩，单关节）Table I（p.5）：坏后回报 髋 / 大腿 / 小腿 PPO 4.80 / 10.24 / 2.22，PPO+增广 7.91 / 11.87 / 2.91，MS-PPO 9.42 / 12.72 / 4.02，方差大。**都只做单关节** | 否（只把一种坏法映射到它的镜像）。四足对称群最多把坏法数缩约 4 倍（见前文） | rsl_rl ≥ v2.2.0 自带 `extensions/symmetry.py`（BSD-3），**不支持循环网络**；MorphoSymm MIT | 我们的 rsl_rl 是 GRAM 改过的 2.0.0，要移植（4–8 h）。写 16 电机 + 健康向量的镜像表 8–16 h。GPU ≈ 1 × EXP-P |
| 条件化方式（拼接 / FiLM / 超网络） | Beck 等（CoRL 2022，全）；CARE，Sodhani（ICML 2021，全）；HyperZero（AAAI 2023，摘）；CARL / cGate（v1 预印本，章） | 用条件生成网络权重或调制特征 | 都没测执行器失效。Beck Table 2（p.7）元测试成功率：拼接 4.4 vs 超网络 42.9（Pick-Place），10.2 vs 23.9（ML10）；超网络要特殊初始化，否则失败（Table 1）。CARE（p.5–6）：MT10 FiLM 0.75、CARE 0.84、每任务一个 SAC 0.90；MT50 FiLM 0.40 = 普通任务编码器 0.40；留出 2 个任务 CARE 0.3（Table 7, p.7） | 部分（连续条件） | Beck `jacooba/hyper` MIT；CARE `mtrl` MIT（已归档）；HyperZero **CC BY-NC** | 只改演员网络头，16–24 h。GPU ≈ 1 × EXP-P / 种子 |
| 多任务 RL 规模 | McLean 等（RLC 2025，全）；PaCo（NeurIPS 2022，章）；Soft Modularization、Distral、MOORE（摘） | 比较多任务专用结构和"把普通 MLP 加大到同参数量" | 无故障实验。"simply scaling the number of parameters ... matches or, exceeds baseline architecture performance"（p.6）；"critics benefit more"（p.7） | 不适用（离散任务） | PaCo Apache-2.0；MOORE MIT；McLean 未找到代码 | 只改配置 1–2 h。步 5.5 已在测"加宽 / 加长" |
| 自适应 / 优先采样（课程） | ALP-GMM（CoRL 2019，全）；PLR / ACCEL（ICML 2021 / 2022，摘 + 表）；UED 四足基准，Gilewicz（2610.40364，预印本，全）；ACDR（预印本，章） | 按学习进度或 regret 多抽"有用"的任务 | **没有任何论文对执行器坏法组合做优先采样。** ALP-GMM：二维空间里随机采样"is a sufficient curriculum"（p.7）；较难的范围里 39.6 vs 随机 18.2（Table 1, p.7）。UED 基准（5 种四足、14 种方法、5 种子）：均匀 DR 不在任何一组最优里（p.1）。PLR 只在 Go1 和 Barkour 上胜 DR（45.9 vs 34.9），另 3 台不胜（p.6）。最常进最优组的是简单的升降级网格（Terrain-CL）。只训练"简单关卡"的 DR 就能追平 PLR / ACCEL。ACDR（单腿力矩强度课程，Ant）："UDR is inferior to the Baseline"（p.4） | 是（离散缓冲区放得下 2517 项），但没人在这个规模上试过 | ALP-GMM MIT；PLR / dcd **CC BY-NC 4.0**；minimax Apache-2.0；UED 基准 MIT | 逐组合记成功率 + 按排名重放：8–16 h。GPU 约 1.25 × EXP-P（打分步不更新策略，UED 基准 p.6） |
| 风险 / 对抗采样 | EPOpt（ICLR 2017，全）；Yang 等对抗选关节（2011.08728，预印本，全）；RARL、Tessler PR-MDP（摘）；OpenAI ADR（2019，表） | 只用最差的样本训练，或让对手挑"最伤"的坏法 | Yang：对手用贪心法逐个加"最伤的关节"（Alg. 2, p.4），"the number of joints ... is not limited"（p.2）。D'Kitty 任意 1–2 个关节，仿真 + 真机。**对照是没练过故障的 SAC，不是均匀故障采样**；结果只有热图。EPOpt：只练最差 10 %，"did not observe significant loss in performance"（p.2）；从头就只练最差会 "unstable learning"（p.3）。ADR 与手调 DR 同样耗时，真机 13.3 vs 2.7（Table 3, p.20） | 是（Yang）；其余是连续参数 | 均未找到可用代码；RARL 代码无 licence | 贪心对手每次刷新要最多 4 × 16 = 64 批评估，16–24 h + GPU 2–3 ×。CVaR 筛选 8 h，GPU 1.5–3 × |
| 用估计值微调策略 | A-RMA，Kumar & Li（IROS 2022，正式，章）；ROA，Fu（CoRL 2022，全）；RMA 第 2 阶段 | 策略在部署时用的"估计值"上再训练，或训练时就把隐变量限制在估计器学得出的范围 | 都没测执行器失效。A-RMA（Cassie，Table III p.5）回报：RMA 273.6 → A-RMA 335.8，真值上限 340.0，**补回约 94 %**；摔倒前时间 11.4 → 14.0 s（上限 14.2 s）。ROA（Table 6, p.6）存活：RMA 95.2 → 97.4（专家 97.8–98.3）；RMA 是 ROA 中 λ = 0 的特例（p.5） | 与组合数无关 | ROA 代码无 licence | **我们没做过**：EXP-P 固定、只换输入（步 5.4）。冻结 DAgger 识别器、在其输出上 PPO 微调 EXP-P：8–16 h，GPU 0.5–1 × |
| 不确定度输入 / 贝叶斯自适应 | VariBAD（ICLR 2020，全）；BOReL（NeurIPS 2021，摘）；GRAM，Queeney（RA-L 已录用，表）；PEARL 真机 DKitty，Kuzhamuratov（2021 预印本，附录） | 策略看"信念"（均值 + 不确定度）而不只是点估计 | VariBAD："conditions its actions ... on the agent's uncertainty"（p.1）。分布外时 "will not be able to interpret a changed posterior"（p.10）。GRAM Table III（p.6）远分布外（含"随机冻结一个关节"，与 3 种非故障扰动平均）：0.58 vs 上下文 RL 0.42。PEARL 未见"两腿关节反向"：真机 3/6、仿真 5/6（p.13），但要 ≥ 3 个回合才适应（p.4） | VariBAD 部分；GRAM 是（退回鲁棒隐变量） | VariBAD MIT；GRAM BSD-3（我们的基线）；BOReL 无 | 把识别器的 16 个概率（不取 0.5 阈值）当输入重训：4–8 h，GPU 1 ×。VariBAD 式重写 40 h 以上 |
| 主动探测 / 主动诊断（学习） | ASID，Memmel（ICLR 2024，全）；Poke and Strike，Aoyama（CoRL 2025，章）；FIERL，Zaccaria（2405.04938，预印本，全） | 学一个"先试探、再行动"的探索策略 | ASID 辨识的是质量、摩擦；真机 6/9 vs DR 0/9（p.9）；参数接近时 "ambiguities that hurt our system identification"（p.9）。Poke and Strike：先探索 90.1 % vs RMA 31.0 %（p.7）。FIERL：三水箱、2 个执行器、连续效率（p.5）。**都没有零力矩足式** | 否（辨识精确参数），FIERL 是连续的 | 均无 licence | 判断：我们坏后中位 0.5–1.1 s 就倒（cause_analysis 摘要），没有时间留给试探。改造 40–80 h |
| 功能等价表示 | DBC（ICLR 2021，章）；PSM、HiP-BMDP（ICLR 2021，摘）；SimBelief（ICLR 2025，摘） | 只要后续行为相同，就把两种状态 / 任务看成一类 | 无故障实验 | — | DBC 未标明 licence | 判断：无现成做法，要自己设计 |
| 无需隔离的容错飞控 | Sun 等 INDI（T-RO 2021，全）；Beyer 被动 FTC（EuroGNC 2022，章）；Tao & Joshi 直接自适应（AIAA 2008，章）；Alwi & Edwards 滑模分配（ACC 2008，章） | 不先认出哪个坏，直接靠增量反馈或自适应律补偿 | Sun 不需要气动模型（p.4），但**需要知道哪个转子坏了**（"we assume that rotor 4 is removed"，p.9）。Beyer 不给任何故障信息：单个转子坏、两个对角坏都能补；三个同时坏会坠毁；第三个晚 1 s 坏可以补（p.1）；"two adjacent rotor failures cannot be compensated"（p.13）。Tao & Joshi："Without knowing which actuators have failed"（p.3），但要求 B 的各列互相平行（p.6） | 部分（Beyer 不需隔离，但整类组合失败） | Beyer `iff-gsc/FTC_Quadrotor_EuroGNC_2022` GPL-2.0 | 判断：都假设 B 不变或慢变；足式的 B 随接触切换，不能直接用 |
| 多模型 / 主动诊断（控制） | Boskovic 等 MMST（AIAA 2008，章）；Heirung & Mesbah 综述（ARC 2019，全）；Rotondo 等 FDI 延迟界（章） | 并行多模型按误差切换；设计输入把坏法分开；算"认得慢最多能容忍多久" | Boskovic：2 个损伤参数各 5 档，25 个模型（p.9）。Heirung："rely on separate models for each possible fault"（p.13），"has not seen widespread adoption"（p.14）。Rotondo：玩具系统算出可容忍隔离延迟 0.525 s，仿真 0.748 s（p.4） | 否（模型数随组合爆炸：我们 2517 个） | 无 | 判断：只可借"延迟界"的分析思路 |
| 多旋翼学习式容错 | Kim 变换器（2505.08223，全）；Chen 选择器-控制器（2503.02649，章）；Khan 可重构（2201.07121，章） | 一个网络管多种转子故障 | Kim："Complete failure was not considered"（p.2），单电机，成功 95 % vs RMA-CNN 86 %（p.3）。Chen：任意单个转子完全失效，真机；多故障 "challenging"、未做（p.2）；FDD 约 0.1 s 延迟（p.6） | 否（都是单故障） | Chen `HITSZcjh/uav_ftc` 无 licence | — |
| 轮式 / 轮腿邻域 | Casir Ricano 博士论文（九州工大 2025，章）；Cordie 等（Frontiers R&AI 2024，全，PDF 46 MB 未存） | 腿 + 轮月球车坏轮后的步态替代；模块化轮式机器人坏执行器后重构 | Casir：只有 4 个轮驱动坏；单个好轮 "insufficient to induce forward motion"，蠕动步态 "even if all of them fail" 也能走（p.57）。组合按对称性删减，不全测（p.57）。真机沙地 180 次。Cordie：550 次仿真，重构比固定控制器好 64 %，丢弃坏模块再好 14 %（p.11–12） | 否（手工列举） | 无 | 判断：只作"轮 / 腿互相顶替"的邻域证据 |

## 2. 按 P-A / P-B 分四档（"便宜" ≈ 代码 ≤ 16 h 且 GPU ≤ 2 × EXP-P；判断）

**P-A（一个策略覆盖上千种组合）**
- **已在实验里用过**：
  - 拼接 16 维健康向量（EXP-P）；
  - 均匀随机抽 0–4 个坏电机，比例 30 / 25 / 25 / 10 / 10 %，外加 5 % 整腿；
  - 普通 MLP 512-256-128，"加宽 2 倍"与"练 3 倍长"在步 5.5 进行中；
  - 每种坏法一个专家（7 个）；
  - GRAM 隐变量（M2 / M4）。
- **可用且便宜**：
  - 对称增广：rsl_rl ≥ 2.2.0 自带，要移植进 2.0.0，健康向量也要镜像；
  - 单独加大评论家网络（McLean p.7）；
  - 按"每种组合的成功率"做优先 / 排名重放（PLR 式），或简单升降级网格（UED 基准里最常进最优组）；
  - CVaR 式只练最差样本（EPOpt：开头要先用全部样本）。
- **可用但贵**：
  - 逐电机 token 的注意力或图网络（SMP / GET-Zero / UMC 式）；
  - FiLM 或超网络条件化：Beck 的增益要特殊初始化，CARE 里 FiLM 不胜拼接；
  - 贪心对抗选坏法（Yang）；
  - 专家蒸馏（AcL / ADAPT，见 baseline_feasibility）。
- **不适用**：
  - 多形态大规模训练（Scaling Laws、CrossFormer）：要上千种机器人，目标不同；
  - 多任务专用结构（Soft Mod、PaCo、MOORE）：在 Meta-World 上不胜加大的 MLP（McLean p.6）；
  - ALP-GMM：要求连续参数空间，2517 个离散组合不能直接用。

**P-B（认不准 / 认得慢）**
- **已在实验里用过**：
  - MLP 识别器 + 阈值 0.5；
  - DAgger 3 轮，坏 2 个从 0.47 到 0.78（步 5.4）；
  - 锁存 N = 3 / 8，结果更差；
  - 热身（历史填满才判断）；
  - GRAM 隐变量 + α 退回鲁棒点（M2 / M4，[cause_analysis](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md) §2.5，坏 ≥ 2 个时不帮忙）。
- **可用且便宜**：
  - 在识别器输出上用 PPO 微调策略（A-RMA：补回约 94 % 差距；我们没做过）；
  - 把 16 个概率直接当输入，不取阈值；
  - ROA 式正则（RMA 是它 λ = 0 的特例）。
- **可用但贵**：
  - VariBAD 式信念策略，要重写编码器与训练；
  - 多假设并行（LLA-MPPI 已在 multifault_prior_art；只有 5 个假设）。
- **不适用**：
  - 学习式主动探测（ASID、Poke and Strike）与控制领域的主动诊断：要时间试探，而我们坏后约 0.5–1.1 s 就倒；每种坏法要一个模型。
  - INDI / 自适应分配 / MRAC：假设 B 不变或各列平行（Tao & Joshi p.6）。
  - MMAC：模型数随组合爆炸。
  - 功能等价表示：没有现成做法。

## 3. 三个最意外的事实（只陈述）

1. **"自适应采样坏法组合 vs 均匀采样"在任何领域都没有人比过。**
   - 唯一一篇对抗选关节（Yang 2020）的对照是没练过故障的 SAC，最多 2 个关节，结果只有热图。
   - 四足 UED 基准里，PLR / ACCEL 的收益大多来自"多练简单关卡"，PLR 只在 5 台机器人里的 2 台上胜均匀 DR。
2. **形态无关策略这一整族没有一篇测过"行驶中某个执行器零力矩"。**
   - 所谓"断肢"都是开局就拿掉，网络也被告知新结构（SMP、GET-Zero）。
   - "robust to hardware failures"只出现在动机里（MetaMorph p.2）。
   - 最接近我们"未见组合"的是 GET-Zero：未见手指组合 10.07 vs 训练手 16.32，约 62 %。
3. **在控制领域，不需要先认出坏转子的被动容错也有整类组合救不了**（Beyer：相邻两个转子坏、三个同时坏）。但第三个转子晚 1 s 再坏时可以补回。另一方面，A-RMA 只是"在估计值上再训练"一步，就补回 94 % 的估计损失，而这一步我们的步 5.4 正好没做。

## 4. 检索记录与覆盖缺口

- **WebSearch 约 80 条**（各代理草稿逐条记录），例：
  - `morphology-agnostic policy removed limbs held-out morphologies zero-shot transformer locomotion 2025`
  - `symmetry data augmentation legged robot reinforcement learning joint failure damaged leg mirrored`
  - `adversarial selection of which joint fails reinforcement learning fault-tolerant locomotion adversary`
  - `curriculum reinforcement learning actuator failure sampling joint failures legged robot`
  - `policy conditioned on belief over fault hypotheses reinforcement learning robot joint failure ambiguity act while uncertain`
  - `active fault diagnosis reinforcement learning exploration policy discriminate faults`
  - `reinforcement learning single policy any combination of rotor failures multirotor hexacopter octocopter multiple simultaneous motor failures unseen`
  - `interacting multiple model actuator fault diagnosis combinatorial number of models multiple simultaneous actuator faults`
  - `轮腿 机器人 电机故障 容错 强化学习`
  - `轮足机器人 关节电机失效 容错控制 四足轮足`
- **对抗检索**（找"已经整题解决"的论文，2025–2026）：
  - OpenAlex 约 30 条，例：`"any subset of actuators disabled locomotion policy"`（194 条命中）、`"fault-tolerant locomotion unseen failure combinations"`（31）、`"multiple simultaneous motor failures single policy quadruped"`（766）、`"generalist versus specialist fault-tolerant locomotion"`；
  - arXiv API 约 25 条，例：`abs:"actuator failures" AND abs:"single policy"`（0）、`abs:"wheel-legged" AND (abs:failure OR abs:fault)`（6，均无关）；
  - GitHub 仓库搜索 5 条；
  - 引用追踪：AcL 有 10 篇引用、UMC 5 篇（OpenAlex），MoE-FT 4 篇（Semantic Scholar），Joint-Health-Aware 0 篇。
- **对抗检索结果**：**没有找到**同时满足"任意多执行器零力矩 + 一个策略 + 与专家定量比"的论文。最近的候选都只做单关节，或不是足式：
  - Artif. Life Robotics 2026 统一步态（单关节自由摆，仅题录）；
  - CAPABLE 2610.11971（Franka，一次一个）；
  - Residual Fault Adaptation 2609.17404（灵巧手）；
  - Pham 2409.14435（Franka 单关节：永久坏 96 %，后半程坏 82 %，p.11）；
  - GitHub `ouri-A/fault_tolerant_go2`（单关节锁死）。
- **轮足**：仍没有找到"轮足 + 执行器故障"的 RL 或模型基论文。只有邻域：月球车论文、模块化轮式机器人论文，以及被动轮综述（Frontiers 2026，不谈故障）。
- **查不了**：
  - Google Scholar、IEEE Xplore 与 Springer 全文、知网、万方、百度学术全文；
  - OpenReview 在审稿件；
  - Semantic Scholar（几乎全部返回 429 限流）；
  - 付费的 Tjønnås & Johansen、Alwi & Edwards 的 Automatica 原文；
  - Zhang & Jiang 2008 综述；
  - Šimandl、Scott、Eide & Maybeck 原文（DTIC 被拦）；
  - Tao / Chen / Joshi 2004 专著；
  - NerveNet、CrossFormer 全文。
- **没核到的**：
  - GET-Zero 是否已录用；
  - SGMA、MS-PPO 的录用状态与 licence；
  - Amorpheus 附录表里的未见形态数字（代理读、主编者未核）；
  - CARE 留出任务里 FiLM 的数值。
- **把握**：对"没人在执行器坏法上比过自适应采样"和"形态无关族没测零力矩"两条，把握为中。这两条只覆盖英文开放来源；中文与 IEEE 付费库没有查全文。

## 5. 请学生下载或检索（可直接粘贴）

1. **IEEE Xplore 下载**（我们拿不到全文）：
   - Eide & Maybeck, "An MMAE failure detection system for the F-16", IEEE T-AES 1996；
   - Tjønnås & Johansen, "Adaptive control allocation", Automatica 44(11) 2008；
   - Alwi & Edwards, "Fault tolerant control using sliding modes with on-line control allocation", Automatica 44(7) 2008；
   - Zhang & Jiang, "Bibliographical review on reconfigurable fault-tolerant control systems", ARC 32(2) 2008（查它对 FDI 延迟的说法）；
   - Šimandl & Punčochář, Automatica 2009。
2. **Springer**："Learning a unified fault-tolerant gait policy"（Artificial Life and Robotics, 2026），看是否做了多关节组合。
3. **Google Scholar 检索串**：
   - `"joint failure" OR "actuator failure" OR "motor failure" quadruped "single policy" "combinations"`
   - `"fault" "curriculum" OR "prioritized" "actuator" legged reinforcement learning`
   - `"symmetry" augmentation "joint failure" OR "actuator failure" legged`
   - `"wheel-legged" OR "wheeled-legged" fault OR failure OR damaged`
   - `"leg-wheel" OR "wheel-leg" "fault-tolerant" locomotion`
4. **Google Scholar 引用追踪**：
   - GET-Zero（arXiv 2407.15002）的被引；
   - A-RMA（"Adapting Rapid Motor Adaptation for Bipedal Robots"）的被引，看有没有人在执行器故障上用"估计值微调"；
   - Yang "Fault-Aware Robust Control via Adversarial Reinforcement Learning"（arXiv 2011.08728）的被引。
5. **知网 / 万方**：
   - `轮腿 AND (故障 OR 失效 OR 容错)`
   - `轮足 机器人 电机 失效`
   - `四足 机器人 多关节 故障 强化学习`
   - `执行器 故障 组合 课程学习`
6. **核实录用状态**：GET-Zero、SGMA（2502.01521）、MS-PPO（2512.00727）、UED 四足基准（2610.40364）、FIERL（2405.04938）。

来源：上表各 PDF（`01_papers/gap_multifault/`，文件名见代理草稿）。代理草稿与抽取文本在会话临时目录 `amfault/`，不入库。
