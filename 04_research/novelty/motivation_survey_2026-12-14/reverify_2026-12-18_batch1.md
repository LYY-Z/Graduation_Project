# 复核 batch1（2026-12-18）：MASA / MASQ / MASH / Sartoretti 2019 / ROLT

被核对文档：06_reports/2026-12-18_literature_and_motivation_full.CN.md（只读）。
方法：WebFetch 打开 arXiv HTML 页（MASA、MASQ、MASH、ROLT）；Sartoretti 的 HTML 不存在，用 arxiv.org/abs 取元数据，并把 arxiv.org/pdf 的原始 PDF 存下来用 pdftotext 抽取全文后逐段核对。访问日期均为 2026-12-18，页面均打开成功。
局限：WebFetch 的 HTML 抽取由小模型摘要，英文引文已对关键句做过"该字符串是否出现"的二次核对（标"字符串核对"的为二次核对通过）；其余引文是抽取结果，未逐字对页面二次核对。Sartoretti 为 PDF 全文，可信度最高。

---
## 1. MASA（2306.16316，行 732-745）
读过章节：Abstract、I、II-A、II-B、III（A/B/C）、IV-A（1/2）、IV-B（1/2/3）、V、Appendix A（任务表 Table III）；arXiv abs 页。

(a) 七字段
1. 链接与出处：CORRECTED（部分）。abs 页 Comments："accepted by ICRA 2024"，确认录用 ICRA 2024。条目里的 DOI 10.1109/ICRA57147.2024.10610949 在 arXiv 页上没有，NOT-VERIFIABLE（abs 页给的 DOI 是 10.48550/arXiv.2306.16316）。v1 2023-06-28，v2 2024-03-18。HTML 页本身没写会议名。
2. 动机：CONFIRMED。"which drastically reduces the optimization space and speeds up the learning process"（I，字符串核对）；"as the observation and action space grows exponentially"（I 第一段，字符串核对）。
3. 问题与挑战：CONFIRMED，并补 FILLED：神经网络面对高维数据有 "the curse of dimensionality"；反射/旋转对称在机器人学习里 "largely unexplored"；II-A 指出 Multi-Agent MuJoCo 上先进 MARL 仍不如单智能体算法（因为部件被随意切分）。条目所说"引言称要填补研究空白，改写成 MARL 框架"未逐字核到，NOT-VERIFIABLE 其措辞。
4. 方法：CONFIRMED。共享策略参数；每个智能体拿 T_i(o) 变换后的整机观测（旋转对称=肢体量循环移位并把环境旋到基准智能体坐标系，反射对称=反射）；多智能体 PPO；智能体数 Table III：Humanoid Tightrope 2、Humanoid Football/Dribbling 2、TriFinger 3、A1 Beam 2、Ant 4。FILLED：critic 是集中式（各智能体观测过共享层，mean 聚合，文中证明对对称变换不变）；每个智能体还控制一个共享的中心部分；离线用 BC 和 IQL。"A1 为 2"现在有 Table III 直接支持，不再是推断。
5. 结果：CORRECTED。在线：Isaac Gym 仿真，5 个任务，学习曲线（中位数加 25%-75% 带，5 种子），无数字，文中称 "significantly outperforms other baselines across all 5 tasks"；Humanoid Dribbling 处 MASA 起初更差。离线（TriFinger Lift，5 种子，成功率）：Sim-Expert IQL：SA 0.47±0.06、MASA 0.84±0.02；Sim-Expert BC：SA 0.64±0.00、MASA 0.71±0.05；Real-Expert BC：MASA 0.52±0.18 对 SA 0.27±0.09（表格排版有歧义，抽取不确定）。仿真评估每种子 100 回合，真机每种子 6 回合。MA 基线："The multi-agent structure itself (MA) cannot guarantee meaningful results at all"（IV-A2，字符串核对）。条目"全部是仿真"见 (b)。
6. 贡献：CONFIRMED + FILLED。提出 MASA（Multi-Agent with Symmetry Augmentation）网络结构，在策略和 critic 里利用反射/旋转对称；把单机器人控制改写成 MARL；分析几何先验与参数共享的关系；在线（PPO）和离线（BC、IQL）都适用，仿真和真机都测。摘要原句 "we introduce novel network structures for single-agent control learning"（字符串核对）：条目"单智能体控制的网络结构"措辞基本对。
7. 阅读深度：条目写"全文核对（V1）"。本次我读了上述章节，NOT-VERIFIABLE 对 V1 的行为本身。

(b) 原文与条目矛盾处
- 行 743"全部是仿真"：与原文矛盾。Abstract 写 "on simulators and real robots"，IV-B1/B3 有真机 TriFinger 集群离线评估（"Those trained on real-robot datasets are evaluated with the real-robot cluster."）。行 737 写"TriFinger 另有离线实验"但没写真机，也漏了数字。
- 行 739"A1 分 2 个是从表格推断，正文没明说"：表格（Table III，附录 A2）直接给出 A1 Beam=2，应改成"表格明确给出"。
- 行 733 的 DOI：arXiv 页未列，不可核。
- 行 737"5 个任务（人形、A1、Ant、TriFinger 等）"：任务实为 Humanoid Tightrope、Humanoid Football/Dribbling、A1 Beam、TriFinger、Ant Acrobatic（人形占两个），"等"可补成具体名。

(c) 多智能体训练事实
- 策略是否跨智能体共享：是（"The policy network parameters are shared among agents."）。
- 观测：每个智能体看到的是全局观测经对称变换 T_i 后的版本（不是纯局部）；无腿编号 one-hot 的说法（变换本身区分身份）。旋转对称：肢体量循环移位+环境旋转到基准坐标；反射对称：反射。
- critic：集中式，输入全体智能体观测（可含动作），共享层加 mean 聚合，对对称变换不变。
- 算法：在线多智能体 PPO；离线 BC 与 IQL。
- 智能体数：人形 2、A1 2、TriFinger 3、Ant 4。

(d) 组合增长/每例一个策略不现实
- "controlling robots with a large number of degrees of freedom becomes increasingly difficult as the observation and action space grows exponentially"（I，抽取；子句字符串核对）。指自由度，不是故障。
- 结论："serves as a valuable blueprint for developing robots with increased degrees of freedom, all the while keeping the complexity of observation-action space manageable"（V，抽取）。
- 没有关于"每种情形训练一个策略不现实"的句子。

---
## 2. MASQ（2408.13759，行 746-759）
读过章节：Abstract、I、II、III、IV-A/B/C/D、V-A/B/C、VI。HTML 版本 v2（2024-10-17），未写会议或期刊，哈工大深圳。

(a) 七字段
1. CONFIRMED：预印本 v2，无发表出处。
2. CONFIRMED（字符串核对）：I 中 "enhances performance in executing gaits, improves training efficiency and robustness"；I 中 "allows the robot to share experiences"；IV-C "Using a shared-parameter network instead of four separate actor networks helps reduce computational load"。FILLED：引言还说 "single-agent algorithms may have limitations in managing coordination in specific problems"，MARL 用来 "enhance cooperation between its four legs"。
3. CONFIRMED + FILLED：单四足的运动学习，建模为合作 MARL（dec-POMDP）。"鲁棒性指外力推搡"：真机鲁棒性测试是重击与侧踢（V-C2），CONFIRMED。
4. 方法：CONFIRMED。Go2，每腿一个智能体共 4 个，"All four agents share a standard actor-network"；全局 critic（Global Critic，73 维全局输入，输出 4 个价值）；MAPPO + CTDE；每腿 35 维；有 agent ID（one-hot）和时间指挥 T_i(t)=sin(2π(kt+Δ_i)) 带每腿相位偏移；未描述坐标变换。FILLED：actor 输出 12 个关节指令；多步态课程（pace/trot/bound/pronk）、域随机化、执行器网络；Isaac Gym。actor 输入的两种描述：抽取到 "takes a concatenated observation from four agents, each with 35 dimensions"（共 140），同时又说每腿输入含自己的电机量和共享量，条目"两处不一致"基本 CONFIRMED。one-hot 在抽取里维度写成 ℝ¹，含糊。
5. 结果：CORRECTED（部分）。对 "PPO student-teacher baseline"，平地与不平地，称 "faster convergence and better final performance"，数字只在图 6；"mean of rewards over five tests"（CONFIRMED）；步数和种子文中未写。条目写"约 1e8 步"：我在页面上 NOT-VERIFIABLE（字符串核对未找到任何训练步数），该数字可能来自图坐标，需自己看图 6。FILLED：有真机，测了平地、草地、沙地，鲁棒性测试后 "returns to its normal state ... within just one gait cycle"。
6. 贡献：CONFIRMED。每腿一个智能体、合作 MARL；步态、效率、鲁棒性、最终性能。
7. 条目"全文核对（V1）"：我读了全部章节，无法核 V1。

(b) 矛盾处
- 行 751 "约 1e8 步"：页面未出现，不能作为事实。
- 行 751/757 对真机没有交代（原文有 Go2 真机，草地/沙地/重击侧踢）；若"问题"行写"全部仿真"类意思需避免。行 757 "无轮"对。
- 无其他直接矛盾。

(c) 多智能体事实
- 共享：4 腿共用一个 actor。
- 观测：每腿自己的电机位置/速度/力矩，加 IMU 导出的速度与重力投影、时间指挥（含腿相位偏移）、agent ID（one-hot）；无坐标变换。
- critic：集中式全局 critic，73 维输入，4 个价值输出。
- 算法：MAPPO（CTDE）。智能体数：4。

(d) 组合增长/每例一个策略：原文没有。最接近：IV-C "helps reduce computational load"。

---
## 3. MASH（2508.10423，行 760-773）
读过章节：Abstract、I、II、III、IV-A/B/C、V-A/B/C、VI。arXiv v1，2025-08-14，东北大学与哈工大深圳；无发表出处。

(a) 七字段
1. CONFIRMED：预印本 v1。
2. CONFIRMED（字符串核对）：摘要 "Experiments demonstrate that MASH accelerates training convergence and improves whole-body cooperation ability, outperforming conventional single-agent reinforcement learning methods."
3. CONFIRMED + FILLED：单智能体方法 "may exhibit limitations in addressing coordination challenges inherent in complex robotic systems"；分阶段上下身训练限制全身协调，全身模仿/RL 依赖昂贵动作数据。
4. 方法：CONFIRMED。BanXing 人形，四肢各一智能体（两腿、两臂）；"two arms share one shared-parameter actor-network, while two legs share another"；MAPPO（CTDE，dec-POMDP）；腿观测 32 维含 2 维 one-hot（拼接 64），无坐标变换。FILLED：臂观测 26 维（拼接 52），腿 actor 输出 12、臂 8；集中式 critic 输入 106 维全局观测（含扰动力、摩擦、质量），输出 4 维价值；时间指挥 T_i(t)；Isaac Gym。条目"每条腿 32 维观测加 one-hot"：32 维已含 2 维 one-hot，说"加"略误。
5. 结果：CORRECTED（部分）。单智能体 PPO，3000 回合（每回合 48 步）；Table II 收敛迭代数：双足 MASH 约 1306 对 PPO 1661；摆臂 1017 对 1238（CONFIRMED）；种子未写（CONFIRMED）。FILLED：动作平滑 0.107 对 0.547、躯干稳定 8.240e-4 对 3.398e-3、肢体协调 0.612 对 0.974（双足）；任务是平地前行；sim-to-sim 只提到没结果；真机仅一个稳定步态，无对基线的真机对照。注意原文基线用"回合"、收敛用"迭代"，单位不一致，条目写"同 3000 回合"后接"迭代数"，应注明单位口径。
6. 贡献：CONFIRMED。"reformulates humanoid locomotion as a cooperative-heterogeneous MARL problem"，并报告更快收敛、更好步态、仿真与真机鲁棒性。
7. 条目"全文核对（V1）"：我读了全部章节，无法核 V1。

(b) 矛盾处
- 行 764"每条腿 32 维观测加 one-hot"：原文 32 维已包含 2 维 one-hot；"加"需改为"含"。
- 行 765 与原文单位口径不一致（见上），应写明。
- 结果中的真机部分条目未提（原文有，但无基线对照）。

(c) 多智能体事实
- 共享：两腿共用一个 actor，两臂共用另一个（异构：腿与臂不共享）。
- 观测：每腿 32 维（电机位置速度各 6、上一动作 6、步态时序 2、躯干欧拉角与角速度各 3、指令 4、2 维 one-hot）；臂 26 维；无坐标变换。
- critic：集中式，106 维全局输入。
- 算法：MAPPO。智能体数：4（2 腿 2 臂），实际 2 个共享 actor。

(d) 组合增长/每例一个策略：原文没有。最接近："it significantly reduces computational overhead compared to maintaining separate networks for each limb"（IV-B，抽取，字符串核对）。

---
## 4. Sartoretti 等 2019（1901.08537，行 774-787）
读过章节（PDF 全文，pdftotext）：Abstract、I、II（A3C 与 MARL）、III（蛇形，仅略读）、IV（六足 CPG，含 IV-A 到结果）、V Discussion、VI Conclusion。
出处：arXiv abs 页写 "submitted to IEEE T-RO"，预印本 2018-10 提交、2019-05 接收；PDF 页眉 "IEEE TRANSACTIONS IN ROBOTICS, JUNE 2019"；DOI 10.1109/TRO.2019.2922493（abs 页给出）。v1 2019-01-24，v2 2019-06-09。卷期（35(5)）abs 页未列，NOT-VERIFIABLE。

(a) 七字段
1. CONFIRMED（出处）；卷期 35(5) 不可核。
2. 动机：CORRECTED（章节）。 "standard approaches using a centralized controller simply cannot train the agent fast enough"（V Discussion，PDF 原文，CONFIRMED）；"most joint approaches fail as the dimensions of the state-action spaces explode combinatorially, requiring an absurd amount of training data to converge"（II-B 讨论 MARL 的维数灾难，PDF 原文，CONFIRMED，指联合状态-动作空间）。
3. 问题与挑战：CONFIRMED + FILLED。在线训练的两个挑战：同一机器人上各智能体经验高度相关，用 experience replay 去相关；智能体动作影响他人状态，需要做信用分配。
4. 方法：CORRECTED。各腿一个 A3C 工作器，共用一个全局 Actor-Critic（共享策略，critic 也是同一网络的输出，不是 MARL 意义的集中式 critic，输入只是该腿自己的状态）；每腿状态=该腿三个模块的关节角和外力矩加该腿估计的垂直误差 VE_i（局部），奖励是共享的全局奖励；每腿 3 个动作 a_i∈{-1,0,1}（执行时用 {-0.3,0,0.3}），联合动作 729；网络为 5 层全连接各 128 加 LSTM 128，带残差，softmax 策略头与价值头。任务：靠 CPG 肩部偏移调平机体姿态与高度，在线在硬件上训练。条目"每个只看本腿局部量"CONFIRMED，补充：状态里的 VE_i 是由整机估计的高层运动学误差（"higher-level kinematic information about the overall vertical position error of the same leg"），不是纯本腿传感器量。
5. 结果：CORRECTED。集中式网络 500 回合"无明显改善"（Fig.8 图注称网络大一倍；正文又称因状态空间大六倍而把分布式网络宽度加倍），分布式在 176 回合收敛；500 回合对应"超过三小时真机训练"；分布式约 45 分钟墙钟；原文写集中式 "nearly three times more training episodes" 仍无改善；单次运行，种子未写（CONFIRMED）。六足真机，斜板与石堆。FILLED：把六足改成四足（去掉每侧中间腿）只做静态站稳，"would not allow stable locomotion"；并说分布式策略可推广到"a hexapod where a leg has failed"（V，"quadruped or a hexapod where a leg has failed"）。条目"六足拆成四足的静态站稳定性演示"CONFIRMED，但说"故障仅设想"需修正：见 (b)。
6. 贡献：CONFIRMED。摘要："individual agents in the A3C algorithm can be defined by independently controlled portions of the robot's body, thus enabling distributed learning on a single robot for efficient hardware implementation."
7. 条目"全文核对（V1）"：本次读了 PDF 全文关键章节，蛇形部分只略读。

(b) 矛盾处
- 行 785"无故障（结论里仅'设想'可用于失效）"：不完全准确。V 节的结果段写了 "scale/generalize to a different robot morphology, such as a quadruped or a hexapod where a leg has failed"，并称 "more scalable and robust to failures (i.e. removing legs from the hexapod robot)"；VI 结论为 "We envision ... joint/limb failures in the field"。所以"发表在结果/讨论里的断言"是有的，但实验只给了去掉两条腿后的四足静态站立，没有训练中或行驶中的故障。
- 行 776 动机引文章节：条目把 "explode combinatorially" 标为 II-B：PDF 里它在 II 的 MARL 小节，章节号可保留，但需注意它是引用他人对 MARL 的一般论断（[23]），不是作者对自己任务的实测。
- 行 779"集中式网络（文中称大一倍）"：对，但正文另一处说分布式因状态空间大六倍而加宽一倍，口径需分清。
- 行 784"局部观测，我们每次读全车"：局部观测对，但 VE_i 含整机信息，不能说完全局部。

(c) 多智能体事实
- 共享：全部工作器共用一个全局网络，策略共享。
- 观测：局部（本腿三个模块的关节角与力矩，加该腿垂直误差 VE_i）；无腿编号，无坐标变换。
- critic：无独立集中式 critic；A3C 全局网络有 actor 头与 value 头；奖励为共享全局奖励；各智能体不通信。
- 算法：A3C（多智能体扩展），在线时加 experience replay。
- 智能体数：六足 6，蛇形 6 个窗口。

(d) 句子
- "most joint approaches fail as the dimensions of the state-action spaces explode combinatorially, requiring an absurd amount of training data to converge"（II）。
- "the immense action space (729 actions), standard approaches using a centralized controller simply cannot train the agent fast enough"（V）。
- "a centralized approach could not converge due to the associated large-dimensional state-action space (Section IV)"（V）。
- 没有"每个故障一个策略不现实"的句子。

---
## 5. ROLT（2507.04039，行 843-856）
读过章节：Abstract、I、II、III-A/B/C、IV-A/B/C/D、V（两轮抽取）。HTML 页版本 arXiv v1（2025-07-05），页面本身不写会议名。条目里的 IROS 2025 与 DOI 10.1109/IROS60139.2025.11247492 以及会议原文链接，NOT-VERIFIABLE（页面上没有）。

(a) 七字段
1. 出处：NOT-VERIFIABLE（arXiv 页无发表信息）；预印本 v1 本身 CONFIRMED。
2. 动机：CONFIRMED（III-A，抽取）：假想一条腿小腿坏了并学会这样走，"the fault-tolerant experience mastered by this leg could be transferred to other legs"。FILLED：引言开头 "A key challenge for robots in the real world is the distribution shift between training and deployment."；还有 "it's time-consuming to simulate all the situations that robot may encounter in the real world"（I）。
3. 问题：CONFIRMED。分布外（动力学差距与感知差距）泛化，针对在所有训练条件下都属分布外的任务。
4. 方法：CORRECTED。每腿一个 token（过去 10 步关节位置、速度、上一动作加速度指令与基座 IMU），两层 MLP 逐 token 投影；上一动作线性嵌入成"动作 token"，与腿 token 拼接而非相加；高程图切成 N² 块作为 patch token（A1 用 12 块），patch token 有可学习位置编码，腿 token 没有，文中没有腿编号嵌入；Transformer 编码器 2 层，隐藏维 160；输出用线性层解码，并选取对应腿 token 的输出得到关节目标角；一致性 dropout（特征 dropout 0.1，PE dropout 0.75，rollout 与更新用同一掩码）；标准 PPO，critic 未指明；4096 并行环境，4e8 步，A1 约 4 小时、六足约 6 小时，单卡 RTX 3090。关于"共享 2 层 Transformer、每腿共用权重"：原文没有明说腿 token 是否共享权重，只说同一个编码器处理所有 token（自注意力天然对各 token 同一组权重），条目"共享"应改成"同一个 Transformer 处理所有 token"；"单智能体 PPO"CONFIRMED（一个策略输出所有腿）。条目"含指令、IMU"CONFIRMED。
5. 结果：CORRECTED。A1 仿真（刚度/锁死测试）：训练含健康与右前腿小腿锁死，测试其他腿单独锁死；文中称两条新腿受限时 ROLT 仍能行走，RMA "quickly falls in two out of three failures"，ROAM 三个全摔；精确数在图 3。六足损伤（Table II）：训练禁用 FRT、MRT、MLC 三个关节之一加健康，测试 9 个其他大腿/小腿关节，每次 20 秒、0.75 m/s；ROLT 距离 12.56-16.06 m、9 例摔倒时间均为 20.0 s（不摔）；RMA 距离 1.83-13.83 m，9 例中 7 例提前摔倒（2.31-7.52 s）。条目"RMA 9 例摔 8 例"与此矛盾，见 (b)。ROAM 1.78-15.18 m，Module PE 1.90-15.06 m；MLP 基线不在表中（CONFIRMED）。种子未写（CONFIRMED）。故障何时发生未写（CONFIRMED）。Go1 真机零样本：只训练了右前腿受限，10 秒内 ROLT 对 RMA：weaken&lock 2.8 对 0.0 m；pulling box 1.5 对 0.4 m；rolling skates 4.8 对 1.2 m。噪声实验：训练用干净高程图，测低频偏移与高频高斯噪声。"raise one and infer three"原文有："even robot controllers can have the ability to raise one and infer three"，CONFIRMED。
6. 贡献：CONFIRMED + FILLED：ROLT 多模态 Transformer（本体感觉与外部感知 token 注意力融合）；身体 token 化与一致性 dropout；四足与六足实验，仅在有限情形、干净观测下训练。
7. 条目"协调者亲自读过相关段落"：NOT-VERIFIABLE；我读了上述章节。

(b) 矛盾处
- 行 848"RMA 9 例摔 8 例"：原文 Table II 为 9 例中 7 例（MRC 与 MLT 两例为 20.0 s 不摔）。需改成 7。（此数来自一次专门的抽取，建议你对着 Table II 再看一眼。）
- 行 848"Go1 实机零样本"CONFIRMED，但"各单独一条腿、每次一个关节"不全适用真机：真机 pulling box 是后腿外加拉力，rolling skates 是两只前脚绑滑轮，不是关节故障。
- 行 847"共享 2 层 Transformer"："共享"权重在原文没有说明，只能写成同一个 Transformer 处理所有 token。
- 行 844 的出处信息：页面核不到，不能由本次复核确认。

(c) 多智能体事实
- 这不是多智能体，是单智能体 PPO，一个策略；"智能体"是 token（腿数 L，A1 4 个，六足 6 个）。
- 观测：每个腿 token 含该腿本体量（10 步历史）、速度指令、基座 IMU；无腿编号 one-hot，无坐标变换；另有 patch token（高程图）和动作 token。
- critic：未说明（"standard PPO"）；非集中式 MARL 设定。
- 4096 个并行环境不是智能体数。

(d) 句子
- "it's time-consuming to simulate all the situations that robot may encounter in the real world"（I）。
- 提到 ROAM 各行为模块在各自场景中独立训练，限制泛化（IV 对比方法处）。
- 没有关于故障数量/组合增长或"每例一个策略不现实"的明确句子。

---
## 汇总：需要改条目的地方
1. MASA 行 743"全部是仿真"：错，有真机 TriFinger 离线评估。
2. MASA 行 739：A1=2 表格直接给出。
3. ROLT 行 848："RMA 9 例摔 8 例"应为 7（建议对 Table II 再核）。
4. ROLT 行 847："共享"权重原文未明说。
5. Sartoretti 行 785：结果/讨论处有"一条腿失效的六足"说法，实验只有去掉腿后的静态四足站立。
6. MASQ 行 751："约 1e8 步"页面上找不到。
7. MASH 行 764："加 one-hot"应为"含"；行 765 单位口径（回合 vs 迭代）要写明。
8. MASA 与 ROLT 的发表信息（ICRA DOI、IROS DOI）arXiv 页不可核；MASA 只核到 "accepted by ICRA 2024"。
