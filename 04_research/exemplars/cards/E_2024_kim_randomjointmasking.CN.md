# E｜2024｜Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking

- 作者与单位：Mincheol Kim、Jung-Yup Kim（Seoul National University of Science and Technology，Humanoid Robot Research Lab）、Ukcheol Shin（Carnegie Mellon University, Robotics Institute）（p.1 脚注）。
- 出处与状态：**已正式发表**——2024 IEEE International Conference on Robotics and Automation (ICRA)，2024-05-13，DOI 10.1109/ICRA57147.2024.10610088（Crossref 核到）；arXiv 2403.00398v1（2024-03-01）的 Comments 写 "Appear to ICRA 2024"（arXiv API 核到）。我们的 PDF 是 arXiv v1，不是会议终稿。
- 篇幅与格式：IEEE 双栏 ICRA 格式；正文约 6 页（p.1–6，含附录观测/动作定义）+ 参考文献 p.7；无补充材料正文，有补充视频与项目页（arXiv 注释给出 Google Sites 链接，未打开）。4 图、3 表、1 个算法框。
- 全文获取与本卡读法：arXiv PDF 已存 `01_papers/exemplars/2024_kim_randomjointmasking.pdf`；文本 `.../txt/E_2024_kim_randomjointmasking.CN.raw.txt`（页码=PDF 页）。全文精读（篇幅短）。
- 为什么选它：类 a——**最小可行"故障容错"论文**：公式极简（两行掩码）、实验全套（仿真消融 + 室内动捕 + 室外 0.5 km），适合看"一个简单想法如何撑满一篇 ICRA"。

## 1. 研究点（一句话 claim）
- 事实：提出一个深度强化学习框架，让四足机器人在关节受损时仍能行走，由三部分构成："1) a random joint masking strategy ..., 2) a joint state estimator ..., and 3) progressive curriculum learning ..."（Abstract, p.1）。
- 判断：不是新网络，而是"训练时随机让某关节失效 + 让策略知道哪个关节坏了 + 课程学习防遗忘"的配方式贡献。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（p.1）：背景（救援、灾害）→ 运动能力会被外部事故/内部故障破坏 → 后果（摔倒、损坏本体，Fig.1）→ 已有工作的三条不足 → 难点（不同关节坏法对应不同策略）→ 本文三组件 + 三条 novelty（p.2）。
- 关键原文：
  - "the existing fault-tolerant locomotion study just provides a naïve fall-recovery functionality [8], requires an accurate robot body model [9], [10], and not validated in real-world environments [11], [12]." （§I, p.1；原文有 "na�ive" 编码字符，此处按语义写成 naïve）
  - "all previous works assume the ideal condition that every joint is fully functional." （§II-A, p.2）
- gap 证据：**文献断言 + 一张失败图**——Fig.1(b) 展示 Rudin 基线在关节受损时摔倒损坏机体（p.2）；无预实验定量。
- 判断：把"别人没做实机"写进 gap，直接对应本文后面的室内/室外实机实验——gap 与实验设计是对位的。

## 3. 问题形式化
- 无 MDP 五元组的正式写法；只在式(1)给目标：J(π)=E[Σ γ^t r_t]（p.3），T 为场景长度。观测 o_t∈R^62、动作 a_t∈R^12（关节角，PD 控制出力矩）在**附录**给出（p.6）。
- **故障模型**（p.3，§III-B，式(2)(3)）：训练时对被指定的"受损关节 p"，把期望力矩与策略动作都置零——
  - 式(2) τ_des(p) ← 0（受损）否则不变；式(3) a_t(p) ← 0（受损）否则不变。
  - 即"零力矩"（自由摆动）直接用力矩置零模拟；"锁死"论文的说明是 "such as zero torque and locking up"，但式里只有置零，**锁死如何在仿真里实现正文没有写**（判断：此处不够清楚）。
- 故障上下文变量：关节掩码 m_t∈{0,1,…,12}（0 正常，1–12 为 12 个关节之一），作为特权观测 e_t=[fr_t, gr_t, m_t]（脚注 1，p.2）。

## 4. 方法结构与关键方程
- 框架（Fig.2，p.3）：教师估计器 T(e_t)→z_t，学生估计器 S(历史 o_{t−30:t−1})→ẑ_t，共用策略 π(o_t,z_t)，PPO 训练；动作与力矩被"掩码模块"按当前课程场景屏蔽。
- 关键式：
  1. 式(1) 回报目标（p.3）。
  2. 式(2)(3) 力矩/动作掩码（p.3）——**把故障当训练时的随机操作**，不改动力学模型。
  3. 式(4) L_KD=‖ẑ_t−z_t‖²（p.4）：蒸馏损失，让学生从 30 步历史里推断"哪个关节坏了"。
  4. Algorithm 1（p.4）：平均回报 R_avg 超过阈值 th_level1/2/3，依次把场景集合从 {正常} 扩到 +膝 pitch、+髋 pitch、+髋 roll。
- 奖励（p.2，Table I p.3）：沿用既有奖励，但**受损场景下去掉三项**（swing/stance/foot-swing 跟踪）："we exclude the three reward terms (i.e.,Table I) for impaired joint scenarios."（§III-A, p.2）
- 课程顺序的依据（p.4）："the order is decided by the disturbance level based on empirical findings"——仅经验判断，无消融。

## 5. 理论
- **无**。替代：直觉（受损腿对其余三条腿是扰动；灾难性遗忘用课程规避，p.4）+ 实验。

## 6. 实验设计
- 无"we aim to answer"式研究问题；按三个场景递进：仿真消融（§IV-A）→ 室内动捕（§IV-B）→ 室外（§IV-C）。
- 基线：Rudin 等 legged_gym 并行 PPO（[13]）及三个逐步叠加的变体（+Masking、+Masking+Status Est、Ours）。他们明说其他 RL 容错方法"publicly unavailable ... not able to compare"（p.5）——**没有与别的容错方法比较**。
- 公平性：正文未写各变体的训练步数、种子、观测是否一致（未核到）。
- 指标：给定前进速度指令 1.0 m/s 的 RMSE（Table II，p.5），14 种受损条件（前左/后右 × 髋 roll/髋 pitch/膝 pitch × 零力矩/锁死）+ 正常。基线总平均 0.5787，Ours 总平均 0.1951（p.5 表 II，PDF 抽取顺序读出）；+Masking、+Masking+Status Est 的总平均我读到约 0.37、0.25（抽取顺序，请核）。
- 种子数/试验次数/置信区间：**均未报告（未核到）**；仿真是单一指令、单一数值。
- 实机（p.5–6）：Go1，"without any fine-tuning"；室内 OptiTrack 6 相机，前进与原地转，速度"averaged over a 5m distance and 10 seconds"（Table III，每个条件一个数，无重复次数）；室外 RTK-GPS，两条路线（缓坡硬地、草地碎石），共 0.5 km（p.6）。
- **实机怎么制造故障**：正文只写 "forcing the joint at a fixed state (i.e., locked up) or setting the joint torque as zero (i.e., zerotorque)"（§IV-B, p.5），未说明硬件手段，是否用软件（改命令）也没说（判断：这是该文的信息缺口，与 Liu 的 3D 打印锁具形成对比）。
- 展示的失败：Fig.1(b) 基线摔倒；Fig.3 基线"loses the locomotion capability"；自身的退化只用文字承认（髋 pitch 比膝 pitch 更伤，p.6）。

## 7. 图表
- 图 4：Fig.1 teaser（受损条件/基线摔倒/本文稳定，p.2）；Fig.2 方法框图（p.3）；Fig.3 速度跟踪响应曲线（正常/零力矩髋 roll/零力矩膝 pitch，p.5）；Fig.4 室外轨迹+快照（p.6）。
- 表 3：Table I 选用的奖励项（p.3）；Table II 仿真 RMSE 消融（p.5）；Table III 动捕速度（p.6）。算法框 1（p.4）。

## 8. 论文骨架与篇幅分配（双栏）
- Abstract+Intro 约 1.7 栏；Related Work 约 1 栏；方法 III 约 3.5 栏（框架 1、掩码 0.8、估计器 0.6、课程 1.1）；实验 IV 约 3 栏；结论 0.4 栏；附录+致谢 0.5 栏；参考文献 1 页。
- 判断：方法与实验各占约一半；理论为零。

## 9. 作者承认的局限与未来工作
- "Still, there is a lot of room to improve in that the performance of impaired locomotion decreases according to the impaired joint positions and frontbiased center of gravity." （§IV-B, p.5–6）
- "In future work, we plan to study walking in challenging terrains such as mountains and caves." （§IV-C, p.6）
- 没有独立的 Limitations 小节。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（ICRA 不公开）。判断：审稿人大概率问 ①无种子/重复，差异是否显著；②与同类 RL 容错方法没有对比；③锁死如何仿真；④实机故障如何制造、重复几次；⑤课程顺序与阈值的敏感性；⑥未做多关节同时故障。

## 11. 写作上值得学的 2–4 点（判断）
1. **三组件 = 三条贡献 = 三个消融行**，一一对应（p.2 贡献列表、p.5 表 II 的逐步叠加列）。
2. **Fig.1 先给"坏的/好的"对比**，一眼说清问题价值（p.2）。
3. 明确写出"别人没有开源所以没比"，把缺基线转为交代（p.5）。
4. 反例：缺种子和重复次数、实机造故障方法含糊——这些是可被攻击处，我们自己写时应补齐。

## 12. 核对清单（协调者抽查）
1. "We propose a random joint masking strategy that simulates diverse joint malfunction scenarios, such as zero torque or locking up, by randomly masking joint actions and torques." — §I, p.2。
2. "Unfortunately, fault-tolerant reinforcement learning methods [11], [12] are publicly unavailable, so we were not able to compare these methods." — §IV-A, p.5。
3. "The body and yaw velocities are averaged over a 5m distance and 10 seconds." — §IV-B, p.5。
4. 观测 62 维、历史 H 设为 30：附录 p.6（"Observation ot ∈ R62"）与 §III-C p.4（"where H is set to 30"）。
5. 课程顺序"in the order of knee-pitch, hippitch, and hip-roll" — §III-D, p.4；室外"total distance of 0.5 km" — §IV-C, p.6。
