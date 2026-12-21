# 教师引导与腿部身份编码：已发表工作的实现事实（2026-12-08）

范围：只记事实，不给方向建议。每条都附 URL 和阅读程度：
- 「全文」：读过 arXiv HTML 全文。
- 「摘要」：只读了摘要页或搜索摘要。
- 「代码」：读过源码。

读法说明：
- 全文是用 WebFetch 工具读的（由小模型摘读后回答），引文没有逐字对照原文。
- 第 2 部分由一个子代理检索完成，我本人没有逐条复核。
- 「未说明」= 论文没有写，不是我推断出来的。

---

## 第 1 部分　ReLimb（arXiv 2612.08960v1）

来源：https://arxiv.org/html/2612.08960v1 ，全文（v1 是初版）。
- 题目："ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot"，Zong Chen 等 10 位作者。
- 机器人与本课题同构：四条腿，每条腿有大腿、小腿、转向、轮子 4 个关节，共 16 个执行器。策略输出 12 个关节位置目标（PD 控制）和 4 个轮速目标。观测里有"十六个在线标志"。
- 训练环境：MuJoCo Warp，PPO，privileged critic（训练时能看特权信息的价值网络），共 23,000 次更新。并行环境数、PPO 超参数：未说明。
- 训练 episode 的组成：完好机体，reset 时或行进中受损，多条腿截断，传感器失效，几种混合。

### 1.1 引导机制（第 IV 节）

| 项目 | 论文原文/事实 |
|---|---|
| 教师（论文称 guide）比学生多看什么 | "adds the simulator state to the student's inputs"，即学生输入再加仿真器状态。具体是哪些状态：未说明 |
| 教师结构 | 未说明（只说了输入） |
| 教师怎么训 | "trained with PPO from scratch alongside the student"，与学生同时从头用 PPO 训。是否同一个 PPO 实例、是否用不同奖励、是否与学生共用 critic：均未说明 |
| 什么算"难例" | "a training damage class paired with a command direction"，即一个训练损伤类别配一个指令方向，并排除留出的镜像类。是"固定的一组"，怎么选出来的：未说明 |
| 混合规则 | a = β·ā^T + (1−β)·a^S。ā^T 是教师的**均值动作**，a^S 是学生的**采样动作** |
| 作用范围 | 只在被引导的难例里、而且只在其中**一半的 episode** 里用混合动作。另一半由学生单独执行 |
| β 是每个环境一个还是全局一个 | 未说明。从"每个难例各自交接"推测是按难例分别设置的，这是推测，原文没写 |
| β 初值 | "starts high"，具体数值未说明 |
| β 怎么变 | 被引导的 episode 成功则 β 降低，失败则 β 升高。步长和所用的成功统计量：未说明 |
| 交接条件 | β 降到 0，**并且**学生在无引导的测试 episode 中也成功，该难例就"handed over"，此后学生独自完成，直到训练结束 |
| PPO 怎么处理混合样本 | "Each transition stores only a^S and its log-probability"，即每条 transition 只存学生动作和它的对数概率。教师那部分动作被当作环境的一部分，"the PPO loss stays unchanged"。没有重要性修正（论文未提）。这些样本用于学生的 PPO 更新。教师用哪些样本更新：未说明 |
| checkpoint 选取规则 | 训练前定好：取最后两个 checkpoint（22k、23k 次更新）中较晚的那个；条件是它在难例集的每个条件上都达到预设阈值，否则取难例成功更多的那个。阈值数值：未说明 |
| 代码 | 未给出 |

### 1.2 引导消融（表 I，全文）

| 训练方式 | 难例成功（/960） | stepping 成功（/1536） | 平均 JJ（%，448 个条件） |
|---|---|---|---|
| ReLimb seed1（实机部署用） | 959 | 1149 | 97.3 |
| β≡0（不引导）seed1 | 743 | 920 | 89.4 |
| ReLimb seed2 | 960 | 1152 | 95.2 |
| β≡0 seed2 | 574 | 574 | 91.9 |

指标与对比条件：
- stepping 条件：四条腿各在截断等级 1/2/3、两个方向、行进中受损，外加从 reset 起就是等级 3。
- JJ：满足判据的 episode 百分比。
- 960 和 1536 的分母怎么来的：未说明。
- 原文结论："Removing privileged guidance lowers success on the hardest cases in both seeds tested."
- 只测了 2 个 seed。

### 1.3 论文自述的局限
- 镜像平均只在严格镜像对称的机体上保证期望成功率相等。机体改变后，单个类别的成功率"shift both ways"（两个方向都会偏）。
- 镜像平均的对比只训练了 8,000 次更新且无引导；引导对比是 23,000 次。两组设置不同。
- 这是初版：完整评估、消融、实现细节"将在后续版本发布"。反驳测试只是计划，还没跑。
- 实机 22 次试验，未在实机上微调。
- 论文没有描述引导本身的失败模式（比如 β 来回振荡）。

---

## 第 1 部分（续）　最接近的已有技术

| 技术 | 机制 | 与 on-policy PPO 是否兼容，离策略问题怎么处理 | 报告的收益 | 代码 / 许可 |
|---|---|---|---|---|
| **JSRL** Jump-Start RL（Uchendu 等，ICML 2023）<br>https://arxiv.org/html/2204.02372v2 全文 | 每个 episode 前 h 步由 guide 策略执行，之后交给探索策略。课程：h 从整条 horizon 开始逐级缩短；评估分数的滑动平均（D4RL 取 5 次、抓取取 3 次）达到此前最好值的容差内，就进入下一级。另有随机版 JSRL-Random，h 均匀抽样 | 实验只用了值函数类的离策略算法（D4RL 上用 IQL，抓取上用 QT-Opt），没有 on-policy 实验。整条轨迹（含 guide 执行的部分）都放进 replay buffer | antmaze-large-diverse：68.3±8.8，对比 IQL 的 58.3±6.5。<br>抓取（20 条示范）：0.91，对比 QT-Opt 的 0.00 | 只有项目页 https://jumpstartrl.github.io ，没有找到官方代码 |
| **ROLLIN**（Li、Zhai、Ma、Levine，ICML 2023）<br>https://arxiv.org/html/2212.12809v3 全文（前半） | 按概率 β（主实验取 0.1）先用"上一个 context 下的主策略"走几步，步数服从几何分布，参数 1−γ。然后切换到探索策略，在当前 context 下走完。最近 10 个 episode 的平均回报超过阈值 R，就进入下一个 context | 基础算法是 SAC（离策略）。主策略与探索策略都在离策略设定下训练，靠 replay 共享数据。没有 PPO 版本 | 1M 步时，Walker 4129 对 4032，Ant 4473 对 4249（基线是不带 roll-in 的同一课程），收益很小 | 正文没有找到代码链接 |
| **Kickstarting**（Schmitt 等，2018）<br>https://arxiv.org/html/1803.03835v1 全文 | 在 RL 损失上加 λ_k·H(π_T‖π_S)，即教师到学生的交叉熵。数据**只来自学生自己的轨迹**，教师只提供目标分布。λ 由 PBT（种群训练）自动调整，单教师时约 2B 步后几乎降到 0 | 基础算法是 IMPALA（V-trace 离策略修正）。蒸馏项只在学生自己的数据上计算，不涉及执行教师动作，所以不产生额外的离策略问题 | DMLab-30 多教师：达到 50 分所需帧数约少 9.58 倍；10B 帧时 73.8 对 51.9（+42%） | 未给出 |
| **PPO + 退火 KL 模仿**（Radosavovic 等，人形 Digit，2023）<br>https://arxiv.org/html/2303.03381 全文 | L = L_RL(π_o) + λ·D_KL(π_o‖π_s)。"both … optimized through on-policy learning"。λ 逐渐退火到 0，通常在训练中点归零 | 原生 PPO，用学生的 on-policy 数据，不执行教师动作 | 原文说"joint … outperforms either term alone"（联合优于任一单项），只有图（Fig.8），没有数字 | 未查到 |
| **CTS** 并发师生（2024）<br>https://arxiv.org/html/2405.10830v2 全文 | 8192 个环境按 3:1 分给教师（特权编码器）和学生（本体历史编码器）。两组共享策略网络和 critic，各算一个 clipped PPO 目标后相加。学生编码器另加一项回归到教师 latent 的重建损失。**不混合动作** | 原生 PPO。每组用自己的编码器产生数据，各自算比率 | 速度跟踪误差比两阶段师生方案最多降 20%；分地形降 7.9%–21.85% | 只有视频页，未给代码 |
| **DAgger β 混合**（LocoSafeDAGGER，2024）<br>https://arxiv.org/html/2407.11673v1 全文 | 每个专家步长按概率 p=α^(i−1) 随机决定由专家（NMPC）还是策略控制，α 取 0.5 或 0.8 | **纯模仿学习，不是 RL**。标签来自从轨迹点重新调用专家 | 两种方法在扰动初始条件下的成功率都略低于 90% | 未给出 |
| **HoST** 外力辅助课程（人形起身，PPO）<br>https://arxiv.org/html/2502.08378v2 全文；https://github.com/OpenRobotLab/HoST 代码页（只读 README） | 只在躯干接近竖直时，对基座施加竖直拉力。初值 200 N；episode 结束时头部高度达到目标，就减 20 N，下限 0 N。同时把动作幅度界 β 从 1 按每次 0.02 降到 0.25，条件相同 | 原生 PPO。外力属于环境的一部分，没有离策略问题 | 去掉外力后成功率：地面 0.0% 对 99.5%，墙边 0.0% 对 94.2%，斜坡 0.0% 对 98.5% | MIT（README）。README 建议拉力约为机器人重力的 60% |
| **EFGCL** 外力课程（四足 KLEIYN，PPO）<br>https://arxiv.org/html/2605.10063 全文 | 在固定时间窗（1.0–1.1 s）对指定点施加外力，例如后空翻时左右前肩胛各 175 N。缩放系数 α_i=max(0,1−0.01·i)；PPO 训练到成功率超过 0.6，就衰减一级 | 原生 PPO | Jump 任务学习约快 2 倍。无辅助的 PPO 在两种翻转任务上失败（没有给成功率数字） | 未给出 |
| **A2CF** 学习型辅助力（人形 G1，Isaac Lab PPO）<br>https://arxiv.org/html/2506.23125v1 全文 | 另训一个"辅助力 agent"，输出 6 维力和力矩，作用在骨盆上。它看特权信息，奖励为 exp(−2‖F‖/‖η‖)。力的上界 η 按力的实际使用量和技能是否学会缩放，ε=0.5，δ=0.2 | 两个 agent 都用 PPO 联合训练，辅助力属于环境的一部分 | 行走：约 4k 次迭代达到最高地形等级，基线约 10k。后空翻成功率 >90%（没给基线数字）。摘要里的"30%、40%"正文中查不到 | 未给出 |
| **Robot Parkour Learning** 软约束课程<br>https://arxiv.org/html/2309.05665 全文 | 预训练时障碍可以穿透，用穿透惩罚约束。难度 s 每次 reset 增减 0.05，看穿透奖励是否超过阈值。之后换硬约束微调。蒸馏用 DAgger，由学生执行，**不混合动作** | 原生 PPO | 去掉软约束后：攀爬 0 对 95，跳跃 0 对 82（成功率 %） | 项目页 https://robot-parkour.github.io |

对照看，各方法在两件事上的做法：
- **混合动作存什么：** 只有 ReLimb 明确写了"执行混合动作、只存学生动作和 log-prob"。
- **执行教师动作时怎么处理离策略：**
  - JSRL、ROLLIN 靠离策略算法吸收。
  - Kickstarting、Radosavovic、CTS 根本不执行教师动作。
  - 外力类方法把辅助算作环境的一部分。
- **"每个难例单独设 β、按成功升降、交接前加无引导测试"：** 这种组合我只在 ReLimb 中见到。不过检索范围有限，不能断言别处没有。

---

## 第 2 部分　权重共享的腿/关节模块怎么知道自己在身体哪个位置

来源说明：全部由子代理检索；「全文」都是 WebFetch 读 HTML，「代码」是子代理下载源码后读的。我本人未复核。

### 2.1 汇总

| 论文 | (a) 每个模块收到的位置/身份信息 | (b) 无身份共享的尝试 | (c) 前后腿差异 | (d) 共享+每腿残差 | (e) 与单机 MLP 对比 |
|---|---|---|---|---|---|
| **URMA**（Bohlinger 等，2024）<br>https://arxiv.org/html/2409.06366 全文；github.com/nico-bohlinger/one_policy_to_run_them_all 代码 | 不用 one-hot，每个关节一个**连续描述向量**：<br>· 锚点相对躯干的 3D 位置（按机身尺寸归一化）、转轴<br>· 子关节数、标称角<br>· 力矩/速度上限、阻尼、转子惯量、刚度、摩擦、限位<br>· Kp/Kd/动作缩放、整机质量和尺寸<br>（代码 `environments/unitree_a1/environment.py` 第 393–414 行）<br>结构：用描述向量算注意力，汇总各关节状态；再由共享的逐关节解码器输出 | 没有不带描述向量的训练。附录 K 在训练好的策略上打乱描述向量，A1 一收到非零指令就摔倒 | 未讨论。前后腿只能靠相对位置的 x 分量区分（子代理读代码得出，论文没写） | 没有。迁移时全量微调，学习率降为 1/3 | 只有曲线；单机基线"每台机器人需要更多样本才能追上" |
| **MASQ**（预印本，2024-08；曾在 ICML 2025 附属活动 New In ML 以海报展示，不是主会论文；12-21 核实）<br>https://arxiv.org/html/2408.13759v2 全文 | 四条腿共享一个 actor（MLP+GRU），用 MAPPO 训，critic 看全局。输入里有 "one-hot encoding eₜ∈ℝ¹"，维度写成 1，与 one-hot 自相矛盾。原文说 "the agent ID is necessary for the shared-parameter network"。另有每条腿的相位偏移 Δᵢ，数值未给 | 未做 | 未讨论，只说四条腿关于机身中心对称 | 未说明 | 对比的是 PPO 师生基线，只有曲线，"收敛更快、最终更好"；没有公开代码 |
| **Schilling 等，六足分散控制**（2020）<br>https://ar5iv.labs.arxiv.org/html/2005.11164 全文 | 每条腿一个独立控制器，是否共享权重未明说。输入 42 维：本腿、相邻两腿和机身姿态，没有腿 ID | — | 未说明 | — | 分散式 657.11±68.07，集中式 546.70±131.23（p=.011） |
| **Schilling 等，四足版**（Neural Networks 2021）<br>DOI 10.1016/j.neunet.2021.09.017，摘要 | 比较了 8 种从集中到分散的结构 | — | — | — | 只用相邻腿信息的中间型结构，在未见过的崎岖地形上最好（摘要） |
| **SMP** Shared Modular Policies（Huang 等，ICML 2020）<br>https://ar5iv.labs.arxiv.org/html/2007.04976 全文 | 每个肢体输入全局位置、速度、旋转和关节限位，**没有肢体 ID**。区分肢体靠状态和消息传递 | 本身就是无 ID 共享。原文指出：左右腿状态相同时，消息无法打破对称（是论述，没做实验） | 未讨论 | 未说明 | Walker（1M 步）：3709.87±580.87（根在左脚）/ 3215.04±447.82（根在躯干），单体基线 3592.70±111.13 |
| **MetaMorph**（Gupta 等，ICLR 2022）<br>https://arxiv.org/html/2203.11931v1 全文 | 形态特征（形状、密度、相对父节点的位置和朝向、关节类型、限位、转轴、gear）+ 按 DFS 顺序的**可学习**位置嵌入 | 去掉位置嵌入：显著变差。改用手工 ID：略好于无嵌入，仍远差于可学习嵌入。去掉形态特征：学不出多形态策略（只有图） | 未讨论 | 未说明 | 每台机器人单独训 MLP 作"近似上界"；平地/障碍持平，起伏地形略低；无数字 |
| **Body Transformer**（Sferrazza 等，2024）<br>https://arxiv.org/html/2408.06316 全文 | 每个节点有自己的 tokenizer/detokenizer（**不共享**）；位置编码可选 | 附录 F.2：共享 tokenizer 明显差于逐节点 tokenizer；RL 中加位置编码有提升 | 未讨论 | — | A1 只有曲线；MoCapAct 上 MLP 0.623/0.572，BoT-Hard 0.751/0.691 |
| **MS-PPO / Beyond Topology**（arXiv 2512.00727）<br>https://arxiv.org/html/2512.00727v1 全文 | 图节点只分基座和关节两类，12 个关节用同一特征模板，**没有显式 ID 或位置嵌入**。只用矢状面镜像（C2），右侧节点乘反射符号掩码。前后腿是否共享参数：未明说 | 未做 | 未说明 | 未说明 | Go2 仿真，MLP→MS-PPO：<br>· 线速度误差 0.084→0.061<br>· 关节零力矩故障奖励（髋/大腿/小腿）4.80/10.24/2.22→9.42/12.72/4.02<br>· 参数量 2.11M→0.73M |
| **NCAP 四足**（2024）<br>https://arxiv.org/html/2410.07174 全文 | "share weights among forelimbs and hindlimbs to exploit bilateral symmetry"；无腿身份编码 | 未做 | 原句无法判断是左右共享还是前后共享 | 未说明 | 渐近性能与 MLP 相当；参数 92 对 79,372；实机上 MLP 立即摔倒，NCAP 多数试次能走 |
| **MS-HGNN**（2024，状态估计，不是 RL 策略）<br>https://arxiv.org/html/2412.01297v3 全文 | 节点分基座、关节、足三类，无额外 ID；Mini-Cheetah 和 Solo 用 K4 群 | — | 没有说前后腿不对称；K4 是否包含前后互换未说明 | — | Mini-Cheetah 接触 F1：K4 0.939 对 C2 0.929 |

### 2.2 对五个问题的直接回答
- **(a)** 有三种做法：
  - 连续几何描述：URMA、MetaMorph。
  - agent ID：MASQ。
  - 不给 ID，只靠状态、类型或对称掩码：SMP、MS-PPO、NCAP。
- **(b)** 没有找到"共享并去掉身份信息"的训练对照。
  - 最接近的是 MetaMorph 去掉位置嵌入（显著变差）和 URMA 推理时打乱描述向量（摔倒）。
  - SMP 本身就是无 ID 共享，原文承认它有左右对称无法打破的问题。
- **(c)** 检索到的工作里，没有一篇报告前腿与后腿表现有差异，也没有一篇说前后腿不能共享。
- **(d)** 没有找到"共享模块 + 每条腿一个小残差/适配器"的用法。
- **(e)** 有数字的单机对比只有三处：MS-PPO（Go2）、SMP（Walker）、Schilling（集中式对比）。其余只有曲线。

---

## 无法访问或未核实的内容
- ReLimb：教师网络结构、β 初值/步长/阈值、并行环境数、代码。这些论文正文都未给出，v1 也注明细节将在后续版本补充。
- JSRL：HTML 最后约 14k 字符没读；没有找到官方代码。
- ROLLIN：HTML 后半（约 100k 字符）没读，可能遗漏附录中的代码链接。
- Kickstarting、CTS、EFGCL、A2CF：正文没有给代码链接，所以许可无从核实。
- Radosavovic 2023：Fig.8 的数值只在图里，文字中没有。
- 没有找到"在 RL（PPO）训练中按 β 执行教师动作"的腿式运动论文，ReLimb 除外。LocoSafeDAGGER 是纯模仿学习。
- Schilling 等 2021 年 Neural Networks 全文被出版方拦截；"Decentralized deep RL in a modular architecture for motor control"这个题目没有找到确切对应的论文。
- MASQ 没有找到公开代码；MS-PPO、MS-HGNN 的代码没有读，Go2 上前后腿是否绑定权重未经代码核实。
- URMA HTML 末尾约 3.5k 字符没读；URMA 仓库的许可未查。
