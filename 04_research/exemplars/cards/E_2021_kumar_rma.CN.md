# E｜2021｜RMA: Rapid Motor Adaptation for Legged Robots
- 作者与单位：Ashish Kumar（UC Berkeley）、Zipeng Fu（CMU）、Deepak Pathak（CMU）、Jitendra Malik（UC Berkeley / Facebook）（首页作者行，p.1）
- 出处与状态：**已正式发表**——Robotics: Science and Systems (RSS) XVII, 2021；DOI 10.15607/RSS.2021.XVII.011。核对来源：Crossref 记录（container-title "Robotics: Science and Systems XVII"，2021-07-12）、RSS 官方在线论文集页面 roboticsproceedings.org/rss17/p011.html、arXiv 评论栏 "RSS 2021"。本地 PDF 是 arXiv:2107.04034v1（预印本版，PDF 本身没有 RSS 页眉）。
- 篇幅与格式：双栏。正文 9 页（含结论，参考文献自 p.9 起，共约 p.9–11）+ 补充材料 4 页（p.12–15：指标定义、训练细节、Algorithm 1/2、补充分析与仿真泛化）。有项目主页视频；论文内未写代码链接（补充材料提到训练代码来自 RaisimGymTorch 库，p.12）。
- 全文获取与本卡读法：本地 `01_papers/research/RMA.pdf`（15 页，pdftotext 全文已核）。精读：摘要、引言、§III 方法、§IV–V 实验与结论、补充 S1–S2。略读：参考文献。页码为本地 PDF 页码。
- 为什么选它：b 类（适应/鲁棒方法谱系）。它是"特权信息教师 + 历史编码学生"这一路线的奠基作，GRAM 的 teacher–student 部分直接继承它；同时是 RSS 论文，可看顶会如何写"一个想法 + 大量实机地形展示"。

## 1. 研究点（一句话 claim）
训练时让策略读取"特权环境参数"（摩擦、负载、电机强度等）编码出的低维 extrinsics 向量 z；部署时再训练一个"适应模块"，只用最近 0.5 秒的状态-动作历史去回归 z，于是四足机器人无需微调、不用真实世界试错就能在毫秒到秒级内适应新地形和新负载（全部在仿真里训练，直接上 Unitree A1）。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构：大背景（腿足机器人四十年靠建模和控制，现在想用 RL 降低人力）→ 具体问题（sim-to-real 难，三个原因：机器人模型有差、真实地形多样、仿真器接触物理不准）→ 现有方法不足（需要在新环境采数据再适应，会摔坏机器人）→ 本文方案（Fig. 2）。
- 关键原文：
  - "Collecting even 3-5 mins of walking data in order to adapt the walking policy may be practically infeasible." (§I, p.2)
  - "the truly novel contribution of this paper is the adaptation module, trained in simulation, which makes RMA possible." (§I, p.3)
  - 脚注对比："RMA takes less than 1s, whereas Peng et al. [41] need to collect 4-8mins (50 episodes of 5 - 10s) of data." (§I 脚注 1, p.3)
- gap 的证据类型：**文献论证 + 动机类比**（人在不同地面上"瞬间适应"；系统辨识要多次试验），**没有**专门的预实验或失败案例图来证明 gap；用后面的对比（AWR 需要 40k 样本，Table II，p.8）间接支撑。
- 判断：动机写得靠"直觉叙述"而不是"证据"，这在 2021 年的 RSS 可行；它的力量来自 Fig. 1 的真实地形成功率（卖点先行）。

## 3. 问题形式化
- 没有显式写 MDP / POMDP 元组。直接用符号：状态 x_t ∈ R^30（12 关节角、12 关节速度、roll/pitch、4 个足底接触，§IV-A, p.5）、上一动作 a_{t-1} ∈ R^12、环境参数向量 e_t ∈ R^17、extrinsics z_t ∈ R^8（§III-A, p.4）。
- 扰动模型：不是故障方程，而是 **随机化范围表** Table I（p.5）：摩擦、Kp/Kd、负载、质心、**电机强度**、重采样概率等，给出"训练范围"与更宽的"测试范围"。e_t 包含质量及位置（3 维）、电机强度（12 维）、摩擦（标量）、局部地形高度（标量）（§IV-A, p.5）。训练/测试时环境参数在一个回合内按概率重采样（训练 0.004、测试 0.01 每步，p.8），模拟"回合内环境突变"。
- 回报：J(π)=E[Σ r_t]（§III-A, p.4）；奖励 10 项，源自"生物能量学"：前进、侧向、功、地面冲击、平滑、动作幅值、关节速度、姿态、z 加速度、足滑（p.4）。

## 4. 方法结构与关键方程
- 框图（Fig. 2，p.2）：Phase 1 训练 base policy π 和环境因子编码器 μ；Phase 2 训练适应模块 φ；部署时 φ 以 10 Hz、π 以 100 Hz **异步**运行。
- 关键方程：
  1. 式(1) z_t = μ(e_t)：把 17 维特权参数压成 8 维潜变量（编码器）。
  2. 式(2) a_t = π(x_t, a_{t-1}, z_t)：策略以 z 为条件，z 让它"知道当前是什么环境"。
  3. RL 目标 J(π)=E[Σ r_t]：PPO 联合训练 π 与 μ。
  4. 适应模块：ẑ_t = φ(x_{t-k:t-1}, a_{t-k:t-1})，k=50（0.5 s）；监督损失 MSE(ẑ_t, z_t)=‖ẑ_t − z_t‖²（§III-B, p.5）。回归的是 z 而不是 e，原文理由：不需要 z 在"真值意义上"正确，只要导致"对的动作"（§I, p.3）。
  5. 用 on-policy 数据（DAgger 式）训练 φ：用当前 φ 的输出驱动 π 去采样，再配上真 z 做监督（§III-B, p.5），避免只看专家轨迹而在偏离时失效。
  6. 课程：惩罚项系数从很小开始逐步放大（补充 S1 写 k_{t+1}=k_t^{0.997}，p.13），否则机器人学会"站着不动"。
- 设计取舍写明：把历史直接喂给策略会"leads to unnatural gaits and poor performance in simulation"，且只能 10 Hz（§IV-A, p.5）——解释了为什么要拆成两个模块。

## 5. 理论
- **无**定理、命题、界或稳定性证明（全文搜 theorem/proof 无结果）。
- 替代：直觉论证——它"有在线系统辨识的味道"，类比卡尔曼滤波；给出几条"speculations"（p.3）说明为什么学出来的 φ 可以奏效（神经网络可逼近"问题→解"映射；不需要完美辨识；训练范围覆盖真实情形）。分量：约半栏，明确标为"猜测"。
- 判断：RSS 的实机论文可以不要理论；作者把诚实的"我们只能猜测"写出来反而可信。

## 6. 实验设计
- 研究问题：没有显式 RQ 列表；以"Baselines → 室内 → 室外 → 仿真 → 适应分析"顺序组织。
- 基线（p.7）：A1 厂家控制器（MPC，仅实机）；Robust（域随机化，不带 z）；Expert（用真 z，上界）；RMA w/o Adaptation（消融）；SysID（直接预测 e_t）；AWR（Peng et al.，用真实 rollout 离线优化 z）。公平性："Learning baselines were trained with the same architecture, reward function and other hyper-parameters." (§V, p.7)；基线是重新训练，不是引用数字。
- 消融：RMA w/o Adapt（去掉适应模块，回答"适应模块是否必要"）；SysID（回答"回归 z 还是回归 e"）；Robust（回答"适应 vs 保守鲁棒"）。
- 指标：成功率、TTF（摔倒前时间）、前进奖励、距离、适应所需样本数、力矩、平滑度、地面冲击（p.7）。
- 种子与统计：仿真 Table II "averaged over 3 randomly initialized policies and 1000 episodes per random initialization"（p.8），**主表只有均值，无标准差**；补充 Fig. S4 才给均值与标准差（3 个策略、每设定 100 次，p.15）。实机每个设定 5 次试验（Fig. 3，p.6），成功率只能是 0/20/…/100%，**没有显著性检验**。
- sim→real：完全在 RaiSim 训练（约 24 小时 + 适应模块 3 小时，p.6），零微调直接上 A1。实机"制造扰动"的方式：台阶、泡沫、床垫、斜坡、负载逐级加重、油面加塑料包脚、户外沙泥草石（Fig. 1, 3, 4）。**没有电机故障实验**（电机强度只是随机化参数）。
- 安全处理：明确写"If a method drastically failed at a task, we only run two trials and then report a failure. This is done to minimize damage to the robot hardware."（§V-A, p.8；该句部分跨行，见 txt）——对基线失败降低试验次数，是值得学习的伦理/硬件保护写法，也是读者要注意的统计弱点。
- 失败案例：结论承认"larger perturbations such as sudden falls while going downstairs ... sometimes lead to failures"（p.9）；楼梯 70%、石堆 80% 成功率都如实写出（Fig. 1 标题，p.1）。

## 7. 图表
- Fig. 1（p.1）：teaser，真实地形拼图 + 成功率，一句话："一个策略、无微调、能走沙泥草石楼梯"。
- Fig. 2（p.2）：方法框图（训练两阶段 + 部署异步），一句话："π 用特权信息，φ 用历史去估计它"。
- Fig. 3（p.6）：实机柱状图/表（RMA vs 厂家控制器 vs 无适应），含负载曲线。
- Fig. 4（p.7）：单次实机试验的时间序列（膝力矩、步态、ẑ 分量），一句话："踩上油面时 ẑ 发生变化＝适应模块检测到打滑"。
- Table I（p.5）：随机化训练/测试范围；Table II（p.8）：仿真对比表。
- 补充：Fig. S2 奖励曲线、S3 负载抛掷分析、S4 仿真泛化曲线（3 张，p.13–15）；Algorithm 1/2。
- 总数：图 4（正文）+3（补充），表 2，算法 2。

## 8. 论文骨架与篇幅分配（双栏，粗估）
- 摘要 + Fig.1：~0.5 页；§I 引言：~1.3 页（含 Fig.2 和"为什么会奏效"猜测）；§II 相关工作：~0.8 页；§III 方法：~1 页；§IV 实验设定与训练细节：~1.3 页；§V 结果与分析：~2 页（含 Fig.3/4、Table II）；§VI 结论：~0.2 页；参考文献：~2.5 页；补充：4 页。
- 判断：方法只占 ~1 页，结果占 ~2 页；引言长（1.3 页）是因为需要把"想法为什么合理"讲清。

## 9. 作者承认的局限与未来工作
- "However, a blind robot has limitations. Larger perturbations such as sudden falls while going downstairs, or due to multiple leg obstructions from rocks, sometimes lead to failures." (§VI, p.9)
- "To develop a truly reliable walking robot, we need to use not just proprioception but also exteroception with an onboard vision sensor." (§VI, p.9)

## 10. 审稿人可能想要什么（判断）
- 无公开评审（RSS 不公开 OpenReview 评审）。
- 判断：审稿人可能追问：(1) 主表没有方差、实机仅 5 次试验；(2) 适应模块在训练范围外（真 OOD）是否会给出错误的 z——论文没有"不确定性"机制，只靠测试范围略大于训练范围（Table I）；(3) 对基线失败只跑 2 次的做法不均衡。GRAM 正是针对第 (2) 点（OOD 时 ẑ 不可靠）提出的改进。

## 11. 写作上值得学的 2–4 点（判断）
1. **卖点先行**：Fig. 1 把最难的实机场景和成功率放在首页，标题图说明直接写"never seen ... during training"。
2. **方法讲"为什么"**：用"speculations"小节承认不确定，同时给出直觉（卡尔曼滤波类比），读者信任感高。
3. **设计取舍用反问+实验回答**：如"把历史直接喂给策略"被明确列出三条缺点（p.5），避免审稿人问"为什么不更简单"。
4. **硬件保护的说明写进正文**，让少量试验显得合理。

## 12. 核对清单（供协调者抽查）
1. 摘要："RMA is trained completely in simulation without using any domain knowledge like reference trajectories or predefined foot trajectory generators and is deployed on the A1 robot without any fine-tuning." (p.1)
2. 适应模块用 0.5 s 历史："In our experiments, we use k = 50 which corresponds to 0.5s." (§III-B, p.5)
3. 异步频率：Fig. 2 标题 "the base policy generates the desired joint positions at 100Hz which are converted to torques using A1's PD controller" (p.2)；适应模块 10 Hz 见同一图题
4. Table II 统计设定："The numbers reported are averaged over 3 randomly initialized policies and 1000 episodes per random initialization." (p.8)；RMA 成功率 73.5，Expert 76.2，Robust 62.4（Table II，p.8）。
5. 实机试验次数："We run 5 trials for each method and report the success rate, time to fall (TTF), and distance covered." (§V-A, p.8)
