# 复核 batch3（2026-12-18）：AcL / Higher-Order Morphology Priors / MS-PPO / SGMA / CAPABLE

方法与限制：每篇通过 WebFetch 打开 https://arxiv.org/html/<id>（5 篇均成功打开，访问日期 2026-12-18）。WebFetch 由小模型对页面做摘要并回答提示，单次引文有 125 字符限制，长句被截断（下文标"截断"）；英文引文为页面返回的原文，表格数字为页面返回值。AcL 与 Hodge 各做了第二次定向取原文。未做逐字全文通读，也未打开 PDF。各节"读了哪些节"按页面返回内容记录。

---

## 1. AcL（arXiv 2503.21401，v2）

标题：AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control。作者：Tianyu Xu, Yaoyu Cheng, Pinxi Shen, Lin Zhao（新加坡国立大学）。版本 2503.21401v2 [cs.RO]，28 Mar 2025。

(a) 逐字段
- ① 链接与发表：CONFIRMED（预印本）。页面无会议/期刊名，只有 "code will be made available after the paper is accepted in this repository"。FILLED：标题、作者单位、v2 日期。
- ② 动机：CONFIRMED + FILLED。"Training all fault cases within a single model may result in gaits that do not correspond to specific faults," (I，截断)。原文未写成"记录无"的那部分现已补：摘要 "Quadrupedal robots can learn versatile locomotion skills but remain vulnerable when one or more joints lose power."；I："Most methods address only single-motor failures and lack scalability for more complex failure scenarios"；I："When a quadruped experiences multiple faults, it must adapt to different gaits tailored to each specific fault scenario."；I："Furthermore, training separate policies for each fault case and deploying them requires high-level coordination" (截断，后文页面摘要为"either through an independent estimator or manual settings, limiting the generalization")。
- ③ 问题：CONFIRMED，并补充：另一问题是现有方法只处理单电机失效、难扩展到复杂故障。
- ④ 方法：CORRECTED（教师数）。原条目"11 个故障情形各训一个教师"。原文："We first train multiple teacher policies with each corresponding to a different fault case."（III-A）；"The pre-training dataset is collected from the teacher policies and covers all 11 distinct fault cases."（III-B）；Fig.3 "Quadruped with teacher policies deployed in Gazebo for all 11 cases."。页面从未明确写教师个数，11 是故障情形数，教师数推断为 11 但原文未明说，应写"每个故障情形对应一个教师（共 11 种情形，教师个数原文未明说）"。另有未解决矛盾：Fig.4 题注 "For each leg, with one or two faulty joints, there are six possible fault scenarios."，与 11 的关系原文未解释。其余 CONFIRMED：零力矩（IV-A）、故障关节每 300 仿真步随机切换（IV-A）、学生是 RNN 编码器（监督预训练分类故障）+ RL 预训练解码器、四位二进制故障标签（III-B）、风格奖励（Eq.3、4）+ 正则奖励（Eq.5）。FILLED：教师为 3 层 MLP+PPO；Isaac Gym 3456 环境，c1=100，c2=5（附录 Table I）；教师没有向学生拷贝权重，只提供参考动作。
- ⑤ 结果：CONFIRMED（Go2；仿真 Isaac Gym 与 Gazebo；摘要 "up to four faulty joints across one or two legs"（截断）；实机单、双关节）。原"具体数字：记录无"现 FILLED 为：论文没有任何成功率、速度、误差数字；结果全为曲线/定性（Fig.4 风格奖励曲线、Fig.6 稳定性、Fig.7 消融）。实机："The quadruped is capable of completing locomotion tasks on uneven terrain."（IV-B）；"The robot exhibits the ability to resist kicks and pushes, recovering quickly from the disturbances"（IV-B2，截断）。消融（IV-C，定性）：去风格奖励则步态不像教师；去正则奖励则故障下学不会；去编码器则不能辨故障。
- ⑥ 贡献：CONFIRMED（一/两条腿、最多四关节；多教师蒸馏到一个策略；编码器-解码器 actor 识别故障并切换步态；实机双向步态转换）。
- ⑦ 阅读深度：条目"V 未核对"。本次页面覆盖 Abstract、I、III-A/B、IV-A/B/C、Conclusion、附录 Table I/II（按页面摘要）。

(b) 与原文矛盾的陈述：仅"各训一个教师/11 个教师"一处过强（见④）。"实机验证单、双关节"无矛盾。

(c) 关于故障数量/组合增长/每故障一策略不可行的原文句：
- "Most methods address only single-motor failures and lack scalability for more complex failure scenarios"（I）
- "Furthermore, training separate policies for each fault case and deploying them requires high-level coordination"（I，截断）
- 原文没有"组合爆炸/指数增长"的表述，也没有给出"每个故障配一个专家不可行"的明确语句；只有协调/泛化受限的论述。

(d) 应对：多教师蒸馏到一个学生 + 故障编码器；训练时随机切换故障关节（类似随机故障课程，但原文未称课程）；未提 masking；不跨肢体/关节共享权重（单一整机网络）；是否测试未见故障组合：原文只说策略可能应对 "the teacher policies did not explicitly cover" 的情形，没有留出组合的专门测试，无数字。

(e) 访问：2026-12-18，页面打开成功。

---

## 2. Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation（arXiv 2610.10934，v1）

作者：Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette。v1，7 Oct 2026，[cs.RO]。

(a) 逐字段
- ① 发表：CORRECTED/NOT-VERIFIABLE。原条目写"研讨会稿（IROS 2026 BLPC Workshop）"。本次页面不含 IROS、BLPC 或任何场馆名（专门询问过）。该说法在 arXiv HTML 页上不可核实，需看 abs 页 comments 字段；在核实前只能写"arXiv 预印本"。
- ② 动机：CONFIRMED。"rather than adding dedicated fault-handling mechanisms"（I，页面确认该片段，句子其余部分为"can robustness emerge simply from how the quadruped is represented in the policy?"，该后半句本次未逐字返回）。另："Actuator degradation instead directly reduces the control authority available at specific joints."（I）。
- ③ 问题：CONFIRMED。
- ④ 方法：部分 CORRECTED。复形：12 关节为 0-cell，16 条边为 1-cell（8 串联、4 髋环、4 虚拟髋-小腿闭合），5 个面为 2-cell（4 条肢体+1 躯干）；原条目"关节、连杆、肢体三层"应改为"关节（0）、边（1，含串联/髋环/虚拟闭合边）、面（2：四肢+躯干）"，"连杆"不准确。actor Hodge-F：同秩 Hodge-Laplacian 消息 + 跨秩关联消息，可学习混合系数，RMSNorm 残差，4 层；critic 为 MuJoCo Playground 标准 MLP，各 actor 共用。基线：MLP-C "centralized MLP mapping the global 48-D observation directly to all joint outputs."；MLP-D "factorized per-joint MLP with shared weights and no inter-joint message passing."（V-A）。原条目"同一个解码器逐关节使用"本次未能核实。另有基线 GCN、Hodge-L（原条目未提）。
- ⑤ 结果：数字 CONFIRMED，且 FILLED 补全。设置：Go1，MuJoCo Playground Go1JoystickFlatTerrain，PPO，每策略 4 亿步，种子 {11,12,13}；退化模型为执行器力矩上限乘 ρi∈[0,1]；66 对无序对，"unordered pairs, split into 44 training and 22 held-out pairs"（V-B）；训练每回合 30% 健康(ρ=1)、50% 弱(ρ~LogUniform(0.05,0.20))、20% 失效(ρ=0)；评价 ρ∈{0,0.025,0.05,0.075,0.10,0.15,0.20,0.25,0.50}，"Evaluation averages over all held-out pairs and all"（V-B，截断，页面后续指 ρ 值）。页面未显式说 Table I/II 仅为留出对；全文无"已见对"评价表。
  - 表 I（同域，均值±标准差，3 种子；H=健康训练/评价，D=退化训练/评价）：
    | Actor | H→H Return↑ | Surv.↑ | Vel.RMSE↓ | D→D Return↑ | Surv.↑ | Vel.RMSE↓ |
    |---|---|---|---|---|---|---|
    | MLP-C | 33.88±0.03 | 1.00±0.00 | 0.052±0.001 | 19.98±0.50 | 0.88±0.02 | 0.324±0.003 |
    | MLP-D | 31.17±0.15 | 1.00±0.00 | 0.060±0.001 | 18.15±1.09 | 0.83±0.06 | 0.320±0.008 |
    | GCN | 24.52±0.07 | 1.00±0.00 | 0.302±0.001 | 15.35±0.21 | 0.73±0.01 | 0.339±0.001 |
    | Hodge-L | 32.30±0.27 | 1.00±0.00 | 0.057±0.002 | 18.61±1.79 | 0.83±0.09 | 0.325±0.008 |
    | Hodge-F | 32.58±0.53 | 1.00±0.00 | 0.056±0.002 | 22.40±0.63 | 0.94±0.01 | 0.252±0.036 |
  - 表 II（跨域）：
    | Actor | H→D Return | Surv. | Vel.RMSE | D→H Return | Surv. | Vel.RMSE |
    |---|---|---|---|---|---|---|
    | MLP-C | 16.89±0.10 | 0.69±0.05 | 0.205±0.005 | 24.85±0.21 | 1.00±0.00 | 0.306±0.001 |
    | MLP-D | 13.87±0.41 | 0.57±0.03 | 0.208±0.003 | 24.74±0.32 | 1.00±0.00 | 0.307±0.004 |
    | GCN | 12.99±0.28 | 0.70±0.02 | 0.342±0.009 | 23.83±0.18 | 1.00±0.00 | 0.307±0.001 |
    | Hodge-L | 15.32±0.92 | 0.63±0.03 | 0.195±0.017 | 24.87±0.31 | 1.00±0.00 | 0.311±0.000 |
    | Hodge-F | 15.59±1.16 | 0.60±0.03 | 0.207±0.001 | 27.17±1.73 | 1.00±0.00 | 0.220±0.060 |
  - 度量名：Return、Survival、Velocity RMSE。原条目 MLP-C 19.98/0.88、MLP-D 18.15/0.83、Hodge-F 22.40/0.94、健康 33.88/31.17 全部与 D→D、H→H 对应。原条目遗漏：Hodge-F 在 H→H 返回低于 MLP-C（32.58 对 33.88），在 H→D 零样本低于 MLP-C（15.59 对 16.89，存活 0.60 对 0.69）；优势只出现在用退化训练后（D→D、D→H）。原文自述：H→D 中 MLP-C 回报最高，Hodge-F 不赢零样本退化。
  - 分解句（V-C）：原文 "Compared with Hodge-F, MLP-D achieves a lower return and a higher velocity error," 后接 "indicating that factorization alone does not explain the gain."。原条目引文省去了开头 "Compared with Hodge-F,"，且 "MLP-D achieves a lower return" 作为独立句首不成立（应补全）。注意此处是 MLP-D 与 Hodge-F 的比较，不是与 MLP-C。
- ⑥ 贡献：CONFIRMED。原文两条：高阶形态表示（秩-2 肢体与躯干单元）+ 节点-边-面 Hodge actor；容量匹配的健康/退化训练-评价研究，显示在留出的复合执行器退化上优于基线。
- ⑦ 阅读深度：本次读 I、V-A、V-B、V-C、表 I/II，未见限制节（页面无单独限制节）。

(b) 矛盾项：①IROS BLPC 说法无法核实（不是被反驳，是页面没有）；④"连杆"层不准确；引文句首缺 "Compared with Hodge-F,"；"Hodge-F 22.40..." 之所以显得全面领先需补说 H→H、H→D 不领先。

(c) 关于故障数量增长/每故障一策略：页面"no sentence about the number of fault configurations growing with the number of actuators"；只给出 (12 选 2)=66 对。没有组合爆炸或"每种故障一个专家"不可行的表述。

(d) 应对：不使用多教师/课程/mask；用 30/50/20 的健康-弱-失效混合采样，每回合随机一对执行器；MLP-D 共享权重逐关节，Hodge-F 靠消息传递；测试未见组合：是（22 对留出），数字见上；仅 2 个同时退化执行器，仅 Go1 平地，3 种子。

(e) 访问：2026-12-18，页面打开成功，读了 I、V、结果表。

---

## 3. MS-PPO（arXiv 2512.00727，v3）

标题：Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning。作者：Sizhe Wei, Xulin Chen, Fengze Xie, Garrett Ethan Katz, Zhenyu Gan, Lu Gan。

(a) 逐字段
- ① 链接与发表：CONFIRMED 预印本；页面无场馆名（"在审"字样本次页面未出现，不可核实）。页面日期戳 "09 Nov 2026" 与元数据不一致，原因未明。FILLED：标题（原条目未写）。
- ② 动机："Parameter sharing based on topology therefore does not guarantee that mirrored observations result in correspondingly transformed actions." 本次 NOT-VERIFIABLE（摘要超 125 字符，页面只转述）。可验证的引文："most systems still use relatively unstructured policy representations"（I）。
- ③ 问题：CONFIRMED（图连通性本身不规定对称部件如何变换）。
- ④ 方法：CONFIRMED + FILLED。图沿运动学树，基座特征给两个由反射互换的虚拟基座节点（III-B）；actor 等变（Eq.4），critic 不变（Eq.5）；左右部件共享编码器和解码器（IV-C，G1）；Go2 用 PPO（MS-PPO），G1 用 FastSAC（MS-SAC）。原条目"PPO-EMLP 对照的策略均值服从相同反射约束"本次未单独验证。
- ⑤ 结果：大体 CONFIRMED。Go2：Walk-These-Ways 环境，零力矩，12 关节一次一个均匀抽取，故障概率 0.3，5 个种子（1、4、23、42、123），筛选规则："所有 16 个并行环境在首回合终止则该种子被排除"，30 帧本体历史。表 I（Eligible / 参数 / 线速度误差 / 角速度误差 / 奖励）：PPO 5/5, 2,113,945, 0.084, 0.150, 13.295；PPO-EMLP 2/5, 1,056,979, 0.086, 0.130, 14.206；MI-PPO-Aug 4/5, 864,142, 0.293, 0.603, 6.945；MS-PPO 5/5, 732,046, 0.061, 0.101, 14.679。732,046/2,113,945=34.6%，CONFIRMED。FILLED：关节类型奖励 hip 9.418/thigh 12.719/calf 4.023；比最强基线线误差降 20.8%，角误差降 22.3%；实机 Go2 右后小腿失效（挑选的一次试验）：8 字线 0.211 m/s、角 0.220 rad/s；零力矩线 0.405、角 0.246；G1：MS-SAC 仿真奖励 0.159，0.338 m/s、0.123 rad/s，实机 0.7 m/s 时 0.146 m/s、0.139 rad/s（约比 SAC-EMLP 低 14%）；消融（表 V，3 种子）MLP-MLP 5.561，MLP-不变 critic 6.764，等变 actor-MLP 8.146，二者 8.522；算力（表 IV）5k 次迭代 MS-PPO 6.010 h 对 PPO 3.005 h，批 1 推理 0.2002 ms 对 BoT 0.6087 ms。原条目"回合开头起、30% 回合、不告知位置""MS-PPO 更早达到最高回报"本次未能核实；"30% 回合"对应故障概率 0.3 一致。局限 CONFIRMED：原文（VI）"Fault experiments focus on single-joint zero-torque failures"；页面另述 "does not establish robustness to simultaneous faults or other failure modes"。
- ⑥ 贡献：CONFIRMED（形态对称图表示；等变均值 actor + 不变 critic；MS-PPO（Go2）与 MS-SAC（G1），G1 零样本仿真到实机）。
- ⑦ 阅读深度：本次读 I、III-B、IV-C、V 表 I-V、VI。

(b) 矛盾项：未发现被直接反驳的陈述；"把四条腿当可互换的是基线 MI-PPO"、"MS-PPO 更早达到最高回报"、"不告知位置"三处本次未核实；原条目⑤漏写了 G1 与实机结果。

(c) 故障数量/组合/每故障一策略：页面确认 "The source doesn't discuss how the number of fault combinations grows"，只做单关节故障；无此类表述。

(d) 应对：不用多教师/课程/masking；左右反射对称轨道共享参数（等变 actor），critic 不变；所以跨肢体共享权重是（左右镜像共享，不是四肢全共享）；测试未见故障组合：否，只测单关节，同时失效明确未建立鲁棒性。

(e) 访问：2026-12-18，打开成功。

---

## 4. SGMA（arXiv 2502.01521，v4）

标题：Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning。作者：Kaixi Bao, Chenhao Li, Yarden As, Andreas Krause, Marco Hutter（ETH Zurich）。v4，24 Mar 2026，[cs.LG]。

(a) 逐字段
- ① CONFIRMED 预印本，页面无场馆名。FILLED：标题、作者、v4 日期。
- ② 动机：部分 CONFIRMED。原文片段 "inherently sample-inefficient"（I）、"achieving such performance typically requires millions of interactions with the environment"（I）、"rely on collecting costly data for every possible scenario"（VII）。原条目另引两句（"This strategy is inherently sample-inefficient: the agent wastes interactions ..."、III-B 的左前膝对称对偶句）本次页面没有逐字返回，NOT-VERIFIABLE。
- ③ 问题：CONFIRMED。
- ④ 方法：CORRECTED（缺记忆部分）。原条目只写"整机 MLP/RNN 加 PPO；对称变换用于轨迹增广"，漏了方法的第二半：对策略记忆（LSTM 隐状态）也做对称变换（IV-B：变换后的观测序列过 RNN 得增广隐状态，每次更新的初始隐状态承接上一次的末状态）。增广在 IV-A：以群元素 g=(g_o,g_a) 变换轨迹，奖励不变，增广数据用于 PPO 更新。架构（Table II）：LSTM 1 层，隐层 256（G1 速度跟踪 512）；策略/critic MLP，ELU，ANYmal 128-128-128、G1 256-128-128。页面："The paper does not describe weight sharing across limbs." CONFIRMED。
- ⑤ 结果：大体 CONFIRMED。机器人 ANYmal D（四足）与 Unitree G1（人形），Isaac Lab；任务位置跟踪与速度跟踪；变化类型关节失效与载荷；共 8 个运动实验；直接任务：ANYmal 左前腿关节（HAA/HFE/KFE）失效与 30-40 kg 载荷，G1 左髋（pitch/roll/yaw）失效与左肩 40-50 kg 载荷；增广任务映射到其他关节/侧；基线 Rand、NoAug（各带记忆或 MLP）、SGA-MLP；5 个种子；无数值，只有曲线。V-B 句 "applying augmentation leads to a performance drop on direct tasks, with SGA-MLP performing worse than NoAug-MLP." CONFIRMED。FILLED：实机只在 ANYmal D（位置跟踪+关节失效），页面述 SGMA 在训练中未见的 RH HAA 失效上零样本追踪多目标；SGA-MLP 对已见失效适应有限、常失去平衡；定性："SGMA converges faster than Rand-Memory, and matches Rand-Memory on direct and augmented tasks"。原条目"实机"写成笼统有实机，应限定为 ANYmal D。
- ⑥ 贡献：CORRECTED（缺记忆）。原文：对称感知增广 + 基于记忆的上下文建模；避免冗余交互同时在部分可观测下保持自适应；仿真与实机验证。
- ⑦ 本次读 I、IV-A/B、V-A、V-B、VII、Table I/II。

(b) 矛盾项：④⑥漏记忆增广；"有实机"过宽；原文 "整机 MLP/RNN" 其实是 LSTM+MLP；"SGMA 只对称增广 trajectory"不完整。

(c) 故障数量：无组合增长表述；只有 "costly data for every possible scenario"（VII）与 "inherently sample-inefficient"（I）。

(d) 应对：对称增广（把一种故障的数据镜像成对侧故障的数据）+ LSTM 记忆；无多教师/课程；不跨肢体共享权重（整机网络）；未见故障：是，实机 RH HAA 失效为训练中未见（零样本），但是单关节、无数字；训练中增广任务是镜像对应，不是任意组合。

(e) 访问：2026-12-18，打开成功。

---

## 5. CAPABLE（arXiv 2610.11971，v1）

标题：CAPABLE: Capability-Aware Policy Adaptation via Behavioral Latent Encoding。作者：Mohammad Khoshnazar, Mohammad Dehghani Tezerjani, Deyuan Qu, Zhiyuan Gao, Yanxiang Zhan, Jeroen Schäfer, Andrew Melnik, Qing Yang, Michael Beetz。v1，08 Oct 2026，[cs.RO]。

(a) 逐字段
- ① CONFIRMED 预印本；页面无场馆名。FILLED：标题、作者。
- ② 动机：CONFIRMED。"the fault space—spanning the affected joint, failure type, and severity—is too large to cover during training"（I）。"an estimator learned from failures of one joint can transfer to another" 本次页面未单独返回，NOT-VERIFIABLE；但 I 中有 "encodes each joint's command–response history using one temporal encoder shared across all seven joints"。
- ③ 问题：CONFIRMED（冻结 VLA 在关节故障改变指令执行方式时失效；无故障标签地在线推断执行器能力）。
- ④ 方法：CONFIRMED + FILLED。共享时序编码器处理 7 个关节；组件：Jacobian 接地、跨关节注意力、自监督物理预测、通过 FiLM 以 64 维能力潜变量条件的残差 SAC actor；VLA 冻结，修正有界 η=0.1，只作用于 6 个臂维度，夹爪不改。原条目 IV-B 引文 "Because the encoder weights are shared..." 本次页面没有返回，NOT-VERIFIABLE。共享的是估计器而非动作策略：CONFIRMED。
- ⑤ 结果：CONFIRMED，FILLED。基准 28 个 LIBERO 任务（40 个筛选），基础策略 OpenVLA-OFT；训练锁死 j0、j4、j5、j6，j2 留出；3 种子；每种子 140 万环境步。表 II（未见 j2）：Base VLA 24.8%，经典冗余解析 32.9%，Global-history SAC 41.9%，CAPABLE 59.3%，DEFT（用真值故障与任务状态）62.8%；健康：CAPABLE 90.8% 对零修正 91.4%；差距 +17.4 点。留一执行器（表 V，6 个关节，8 个任务，Global→CAPABLE）：j0 55.0→76.7，j1 39.4→56.2，j2 46.6→69.3，j3 39.6→63.6，j4 44.7→88.1，j5 29.3→48.2，均值 42.4→67.0。未见故障族（表 IV，j2，Global→CAPABLE）：持续锁死 41.9→59.3，阻尼 55.6→67.8，摩擦 51.8→64.2，延迟锁死 61.5→72.4，部分有效 64.1→62.3（CAPABLE 更低），范围限制 54.7→48.2（CAPABLE 更低）。消融（表 VI，j2，括号内参数量）：完整 59.3（0.82M），Global-history SAC 41.9（0.82M），无历史 39.4（0.60M），不共享的逐关节编码器 45.8（1.23M），无跨关节注意力 46.1（0.71M），无能力损失 43.7（0.80M），无 Jacobian 查询 47.8（0.81M），无 z_cap 条件 49.6（0.76M），拼接代替 FiLM 52.6（0.84M），等层重放 46.4（0.82M，健康 92.3%）。实机 Franka Panda，每方法 30 次（表 VII）：CAPABLE 24/30（80.0%），Global-history SAC 13/30（43.3%），合并差异显著（Fisher 精确检验 p=0.007），单个条件不显著。原条目"去掉共享编码器 45.8%（参数多 50%）"：1.23M 对 0.82M，确为约 +50%，CONFIRMED。原条目遗漏：部分有效与范围限制两族上 CAPABLE 不优于基线；实机结果。
- ⑥ 贡献：CONFIRMED。原文三条：针对冻结 VLA 的执行器故障能力化表述（无故障标签）；按执行器因子化的架构以做留出执行器迁移；区分因子化与容量、覆盖任务/关节/故障族/实体机器人的评估。
- ⑦ 本次读 I、IV、V、VII、VIII 与表 II-VII。"关键词 combinat、exponential、enumerat 均 0 次"本次未重做，NOT-VERIFIABLE（但页面也说无故障组合数的表述）。

(b) 矛盾项：无被直接反驳项；遗漏项见⑤；局限节 VIII："The broad study remains simulation-heavy"、"CAPABLE does not outperform global-history SAC under partial effectiveness or range restriction."、训练仅持续锁死、硬件只 3 个任务-关节条件且为软件锁死。

(c) 故障数量：I 中 "the fault space—spanning the affected joint, failure type, and severity—is too large to cover during training"（唯一相关句）；无组合增长/每故障一策略的表述；未检索到 per-fault expert 论述。

(d) 应对：不用多教师；单一策略，跨 7 个关节共享时序编码器权重（但共享的是估计器）；训练只有单关节持续锁死，留出 j2/留一法测未见关节（数字见上）；5 种未见故障族（3 优 2 劣）；未测多关节/组合故障。

(e) 访问：2026-12-18，打开成功。

---

## 全局提醒

- WebFetch 是摘要式取页，不是逐字全文；本文凡标 NOT-VERIFIABLE 的项应在下次用 PDF 或 HTML 原文复查。
- 无一篇论文给出"故障组合数指数增长，所以每个组合一个专家不可行"的原文句。最接近的是 AcL I 的 "lack scalability for more complex failure scenarios" 与 "training separate policies for each fault case ... requires high-level coordination"，以及 CAPABLE I 的 "fault space ... too large to cover during training"。
