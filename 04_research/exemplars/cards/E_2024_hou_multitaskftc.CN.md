# E｜2024｜Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped Robots
- 作者与单位：Taixian Hou, Jiaxin Tu, Xiaofei Gao, Zhiyan Dong, Peng Zhai（通讯）, Lihua Zhang；复旦大学工程与技术研究院为主，另有北京京城智通机器人公司、季华实验室、上海 AI 与机器人工程研究中心（p.1 脚注）。平台 SOLO8（8 自由度，无髋外展关节，p.3–4）。
- 出处与状态：**已正式发表**。2024 IEEE International Conference on Robotics and Automation (ICRA)，DOI 10.1109/ICRA57147.2024.10610151（Crossref 查到，标题匹配，2024-05-13）；arXiv 2402.08996v1（2024-02-14），arXiv Comments 栏写 "6 pages, 9 figures, ICRA2024 Accepted"；Gravina 2026 参考文献 [33] 引为 ICRA 2024, pp.9758–9764。PDF 本身无 venue 页眉。
- 篇幅与格式：IEEE 双栏，PDF 共 7 页：正文约 5.9 页（结论在 p.6），参考文献约 1.1 页（p.6 末–p.7）；无附录；视频在文中提到（"Watch our videos"，p.5），代码未核到。
- 全文获取与本卡读法：arXiv PDF 全文，已存 `01_papers/exemplars/2024_hou_multitaskftc.pdf`；文本 `.../txt/E_2024_hou_multitaskftc.CN.txt`（layout）+ `.raw.txt`（阅读顺序，核对引文）。全文精读。
- 为什么选它：a 类（学习式容错足式，ICRA 2024）。特点：**层次化多任务 + 主动故障判别器**，与 DreamFLEX/Gravina 的"单策略 + 隐式/显式故障信息"是不同路线；也是 Gravina 引的"层次/模块化"代表。

## 1. 研究点（一句话 claim）
训练三个任务策略（健康 / 关节锁死 "limit" / 关节失能 "weak"），共享一个前端网络，由一个故障判别器按关节状态切换；用"对称反射初始化"让策略能从健康步态平滑过渡到故障步态；在 SOLO8 零样本实机验证。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构：大背景（四足走向户外）→ 户外故障风险与经济损失 → 动物受伤后会调整（生物类比）→ 本文目标 + 3 条贡献；相关工作按"锁死挑战 / 失能挑战"分条写，并点名上一项工作 Liu et al. [23]。
- 关键原文：
  - "Typically, controllers lack the capability to actively sense the condition of their own joints and take proactive actions." （Abstract, p.1）
  - "However, this work solely focused on single joint locking scenario" （§II-A.1, p.2；原文接 "and constrained the post-failure robot's movement to a fixed speed"）
  - "Few studies research on joint power loss scenarios." （§II-A.2, p.2）
  - "This work extends prior fault-tolerant studies on quadruped robots by covering electrical failure scenarios that were rarely explored." （§I, p.1）
- gap 证据：文献论证 + 一条**自己的经验观察**：SOLO8 只有 8 个自由度，单一模型学不好前进/后退不同步态——"A Single model is hard to master distant distributions, as we will elaborate in the results discussion."（§II-B, p.2）。后面用 t-SNE 与存活率图回应了这个预告（先挖坑后填），这是写作亮点。没有预实验图。
- 判断：gap 的叙述比 DreamFLEX 更"问题驱动"（单模型分布距离问题→多任务架构），但"电机失能没人研究"的论断较强，后来 Gravina 等已覆盖。

## 3. 问题形式化
- 多任务 MDP：M=(S, A, P, r, {R_i, i}_{i=1..N})，任务索引 i，各任务奖励函数一致，但"实际奖励 R_i 仍受环境设置影响"（§III-B, p.3）。目标：最大化 E_i E_{τ(i)} R(τ(i))。
- 层次策略 π(a|s) := π_μ(z|s) π_i(a_i|z)：π_μ 共享前端，π_i 为任务专属低层，不共享参数；critic V(s,i):=V_μ(z|s,i)V_i(z)（p.3）。本文三个任务：health / limit / weak。
- 观测 30 维：姿态四元数、8 个关节位置与速度、上步动作、前向与偏航速度指令（§III-C, p.4）；动作为 8 个电机的目标角偏移，PD：τ=Kp(q0+a−q)−Kd q̇，仿真 200 Hz，实机 SOLO8 PD 为 10 kHz（p.4）。
- **故障模型**：正文**没有用公式写出锁死/失能在仿真里怎么实现**（没有 mask/裁剪/力矩缩放的方程），只说环境分为 "mechanical locking (limit)" 与 "electrical power loss (weak)" 两类，并在双关节（同一条腿的髋+膝）上发生（§III, p.3；Fig. 3 注）。实现细节：未核到。判断：对复现不友好，是可学的反面例子。
- 实机锁死用"larger PD"模拟（见 §6）。

## 4. 方法结构与关键方程
- 框图 Fig. 2（p.3）：观测→GRU 编码关节状态→故障判别器（MLP，输入编码的短时状态，输出 u∈R³ 为健康/锁死/失能概率，p.4）→选择低层策略；策略、前端、判别器均 50 Hz（p.4）。
- 关键点（该文只有 3 个编号公式）：
  1. 层次策略分解 π=π_μ·π_i（p.3，结构式而非公式编号）。
  2. 式(1) 足端离地奖励 r_clear = c · Σ|p_z,j − p_zm|·|p_x|，式(2) 打滑惩罚 r_slip = c · Σ I_j‖p_xy‖²（p.4）：SOLO8 专用奖励项。
  3. 式(3) R_sum(i)=max((i/N)·R_pen + R_rew, 0)：惩罚项权重随训练进度线性增加、总奖励截断为正（"奖励课程"，p.4）。
  4. **两阶段训练**（p.3–4）：第一阶段环境按 2:1:1 分，2048 健康、1024 失能、1024 锁死，每个任务的数据只更新对应低层策略与 critic（"Data collected from environments of the same task is exclusively used for updating the corresponding low-level policy and critic"，p.3）；**对称反射初始化**：故障环境每个 episode 第一步复制对称健康环境的状态（p.3，Fig. 3）。第二阶段给每个 agent 随机故障时刻，故障可恢复（"faults may recover after a brief occurrence"，p.4），并训练故障判别器。
- 白话：先让三套步态各学各的，再教它们"在中途切换"，最后教判别器何时切。

## 5. 理论
无。没有定理或稳定性论证。替代：直觉（动物类比、"单模型难以覆盖相距很远的分布"）+ t-SNE 与存活率实验。

## 6. 实验设计
- 研究问题：显式列了 4 条编号问题，引导句为 "The aim of following experiments is to investigate:"（§IV, p.4）；其中第 2 条原文含 "whether our approach can increase the survival rates when robots encounter joint electrical or mechanical failures. Does our reflection technique increase performance?"（p.5）。其余三条大意（中文转述，非逐字）：(1) 能否学到彼此距离足够远的多种步态；(3) 平面运动与速度跟踪保留多少；(4) 生成步态长什么样、能否 sim2real。这四条与后面 A/B/C/D 四小节一一对应，是值得学的结构。
- 基线：normal（只在健康环境训练）与 mix（Liu et al. [23] 式，在三种环境混合训练、无层次结构）（§IV-B, p.5）。**是自己重训的"同类训练设定"，不是复现 [23] 的完整方法**（只借其训练思路）。
- 消融：去掉反射初始化（w/o ref），中速 Vx=0.4±0.1 与高速 0.8±0.1 两种指令下比较存活率（Fig. 7，p.6）。回答"反射技术是否必要"。
- 指标：存活率（episode 内摔倒视为"死亡"，p.5）；Table II 故障腿接触地面时长；速度跟踪曲线（Fig. 8/9）。
- **统计**：存活率实验分 16 组，每组 100 个环境，共 1600 个，Vx=0.4±0.1，每 episode 8 s（"The experimental environments were divided into 16 groups, each consisting of 100 environments, totaling 1600 environments."，p.5）；故障设置同第二阶段。**没有种子数、没有标准差/置信区间/显著性检验**；Fig. 6/7 是否带误差棒未核到。步态分布实验只取 6 个 agent × 3 类 × 120 步做 t-SNE（Fig. 5，p.5）。
- 关键结果句："Our approach significantly improved survival rates under both joint faults, especially in the weak fault scenario."（p.5）；"The mixed strategy hardly learned anything in the weak environment."（p.5）。
- **实机**（SOLO8，零样本）：Fig. 1 给出健康 / limit / weak 三种状态的快照；"Limit" 和 "Weak" 是同一条左前腿上两个关节的故障；注释写明 "locking(we simulate with larger PD)"（Fig. 1 注，p.2）——即**锁死用提高 PD 增益来模拟**（不是真的卡死）。失能（weak）在实机上如何实现：未核到（文中未写）。安全措施：未核到。
- 实机试验次数、成功率：**无**，只有快照与（仿真）速度曲线；Table II 用来佐证"锁死腿接触时间短→更适合实机"（p.6）。作者还以此解释为何 normal/mix 在仿真里有存活率但实机不可行："the Sim2Real difference renders the application of the same gaits in the real world impractical"（§IV-D, p.6）。
- 失败案例：用 normal/mix 的"锁死腿频繁擦地滑行"作为反面（p.6）。

## 7. 图表
- Fig.1 teaser + 实机三状态快照；Fig.2 控制方案框图；Fig.3 第一阶段训练架构 + 反射初始化；Fig.4 第二阶段腿状态随机转换示例；Fig.5 关节数据 + t-SNE（步态分布）；Fig.6 存活率对比；Fig.7 反射消融存活率；Fig.8/9 线速度/角速度跟踪（0.45、0.8 m/s）。
- Table I 域随机化；Table II 故障腿接触地面时长。
- 总数：图 9（与 arXiv Comments "9 figures"一致）、表 2。

## 8. 论文骨架与篇幅分配（双栏，粗估，正文约 11.5 栏）
- I 引言 + 贡献 ≈ 1.5 栏；II 相关工作（A 容错 ≈1.5 栏，B 层次/多任务 ≈ 1 栏）≈2.5 栏；III 方法（概览 0.5，训练架构 1.5，环境与奖励 1.5）≈3.5 栏；IV 结果（4 个研究问题的 4 小节 + 实机）≈ 3.5 栏；V 结论 ≈ 0.4 栏；参考文献 ≈ 2 栏。

## 9. 作者承认的局限与未来工作
- "Future work involves integrating proprioceptive and visual sensors for diverse terrains, as well as implementing parallel training for a wider range of skills"（§V, p.6）。
- 无专门局限段。判断：未讲明的局限——平地、仅单腿双关节故障、判别器误判后果未分析、仅 8 自由度机器人。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（ICRA）。我的判断：批评点会是——基线偏弱（normal / mix 是自制的）、缺统计与种子、未与 [23] 的完整方法直接对比、故障模型未形式化、实机试验次数不明、判别器误检与延迟没量化、"失能"实机如何实现。
- 能被录用可能因为：面向"电机失能"这一少见场景、双关节同时故障、架构直观、零样本实机。

## 11. 写作上值得学的 2–4 点（判断）
- **在相关工作里先预告、在结果里兑现**：II-B 写"单模型难以覆盖分布"，IV-A 用 t-SNE 与动作分布图证明；实验节开头列 4 条编号的研究问题，后面小节一一对应。
- 摘要 "problem → what → how → result" 完整，并在最后一句明确"zero-shot Sim2Real on SOLO8"。
- 反面教材：故障注入没写公式、实机失能实现未交代、无统计——对我们写论文是"要补的东西"清单。
- 结果句式简单直接："Our approach significantly improved survival rates..."（p.5），先结论后解释。

## 12. 核对清单
1. 贡献中点出创新：这篇"extends prior fault-tolerant studies ... by covering electrical failure scenarios that were rarely explored"（§I, p.1）。
2. 环境划分："we partition the environments in a ratio of 2:1:1"（§III-B, p.3）；2048 / 1024 / 1024（p.3）。
3. 反射初始化："the faulty environment group only copy the states at the beginning of an episode"（§III-B, p.3）。
4. 存活率评测规模：16 组 × 100 = 1600 环境，Vx 0.4±0.1（§IV-B, p.5）。
5. 实机锁死模拟："locking(we simulate with larger PD)"（Fig. 1 注，p.2）；基线为 normal 与 mix（§IV-B, p.5）。
