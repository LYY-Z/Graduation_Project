# E｜2025｜Learning Whole-Body Loco-Manipulation for Omni-Directional Task Space Pose Tracking with a Wheeled-Quadrupedal-Manipulator
- 作者与单位：Kaiwen Jiang, Zhen Fu, Junde Guo, Wei Zhang, Hua Chen。南方科技大学 SDIM（前四位）；Hua Chen 为浙大-伊利诺伊联合学院（ZJUI）；Wei Zhang、Hua Chen 另挂 LimX Dynamics（p.1 脚注）。Jiang 与 Fu 同等贡献。
- 出处与状态：**已正式发表**。IEEE Robotics and Automation Letters, vol.10, no.2, pp.1481–1488, 2025-02，DOI 10.1109/LRA.2024.3519856。核验处：(1) PDF p.1 页眉 "IEEE ROBOTICS AND AUTOMATION LETTERS. PREPRINT VERSION. ACCEPTED NOVEMBER, 2024" 及脚注 "Accepted November, 25, 2024. This paper was recommended for publication by Editor Abderrahmane Kheddar upon evaluation of the Associate Editor and Reviewers' comments."；(2) arXiv 2412.03012 页面列出相关 DOI 10.1109/LRA.2024.3519856（arXiv 没有 journal-ref 字段，v1 2024-12-04，v2 2025-08-13）；(3) Crossref：container=IEEE RA-L, vol 10, issue 2, pages 1481-1488, issued 2025-02, Crossref 被引 27（OpenAlex 48，2026-12 查）。本地 PDF 是 arXiv v2 "preprint version"，不是 IEEE 排版版。
- 篇幅与格式：8 页，正文约 6.5 页 + 参考文献约 1.5 页，无附录，无补充材料（视频在项目页 clearlab-sustech.github.io/RFM_loco_mani）。双栏。RA-L 标准 letter 长度（上限 8 页）。
- 全文获取与本卡读法：arXiv PDF v2（5.9 MB）已存 `01_papers/exemplars/2025_jiang_rfm.pdf`；txt 在 `.../exemplars_1207/txt/E_2025_jiang_rfm.CN.txt`（layout）与 `.raw.txt`（无 layout，引文建议在这里核）。全文 8 页通读。
- 为什么选它：c 类（轮足学习）+ d 类（RA-L 写法范本：8 页如何装下 RL 系统）。**选择过程见下面"候选与选择理由"。**

## 候选与选择理由
选择规则：发表于 RA-L/T-RO（经 Crossref DOI / arXiv 核验）、RL 方法、轮足、全文公开；在候选中取被引最多者。检索方式：Crossref（RA-L 与 T-RO，2022 年起，标题含 wheel/hybrid/roll 等关键词）、OpenAlex、网页搜索；未找到属于 ETH（Bjelonic/Lee/Hutter）或 Go2-W/B2-W 的 RA-L/T-RO 轮足 RL 论文。
| 候选 | 期刊 | 被引（Crossref/OpenAlex） | 取舍 |
|---|---|---|---|
| Jiang 等，WQM 全身 loco-manipulation（本卡） | RA-L 2025 | 27 / 48 | **选中**：RL，轮式四足（LimX W1 + 机械臂），全文 arXiv 公开，8 页篇幅小 |
| De Luca 等，Autonomous Navigation ... Wheeled-Legged Robots Using Behavior Trees（10.1109/LRA.2023.3313052） | RA-L 2023 | 22 / 33 | 否：行为树，非 RL |
| Jelavic 等，LSTP（10.1109/TRO.2023.3302239） | T-RO 2023 | 35 | 否：规划/优化，非 RL |
| Yu 等，Modeling and MPC-Based Pose Tracking for Wheeled Bipedal Robot（10.1109/LRA.2023.3322084） | RA-L 2023 | 47 | 否：MPC |
| Zheng 等，α-WaLTR（10.1109/TRO.2022.3226114） | T-RO 2023 | 92 / 100 | 否：机构设计，非 RL |
| Zhao 等，Unleashing the Agility of Wheeled-Legged Robots ... Reflexive Obstacle Evasion（10.1109/LRA.2026.3741790） | RA-L 2026 | 0–1 | RL（分层），但 2026 年刚发，被引极少，未细读 |
| Hou 等，Robust Fall Recovery for Armless Bipedal-Wheeled Robots via Force-Guided Learning（10.1109/LRA.2026.3701481） | RA-L 2026 | 1 | 学习型，但被引少，未细读 |
| Patrizi 等，RL-Augmented MPC for Non-Gaited Legged and Hybrid Locomotion（10.1109/LRA.2026.3675839） | RA-L 2026 | 1–2 | RL+MPC，是否涉及轮足未核，被引少 |
| Lee 等，ETH 轮足（本批第 1 篇） | Science Robotics | — | 不是 RA-L/T-RO，已另做卡 |
| Chamorro 等，Blind Stair Climbing with Legged and Wheeled-Legged Robots（arXiv 2402.06143） | ICRA 2024（据搜索结果，未逐项核） | — | 不是 RA-L/T-RO |
说明：以上是我检索到的集合，不能保证穷尽（Crossref 的关键词检索对标题不含 wheel 的论文有盲区；Semantic Scholar 与 arXiv API 当时被限流）。**平台限制**：Jiang 论文用的是 LimX W1，不是 Go2-W/B2-W；它做的是"轮足 + 机械臂的全身操作"，不是纯运动控制。若要换成"纯轮足运动"的 RA-L/T-RO 论文，需要等待更多 2026 年论文积累被引或扩大检索。

## 1. 研究点（一句话 claim）
用 RL 让轮式四足带臂机器人直接跟踪世界系下的 6D 末端位姿；核心贡献是一个"奖励融合模块 RFM"，用非线性（乘法、相位 sigmoid）而不是加权和来合并多个任务奖励。摘要："we develop a novel reward fusion module (RFM) that systematically integrates reward terms corresponding to different tasks in a nonlinear manner."（Abstract，p.1）

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（仅 3 段，约 1 栏）：大背景（移动操作机器人受关注，RL 有前景）→ 具体问题（6D 末端位姿跟踪需要在冗余自由度间平衡）→ 现有工作不足 → 本文方案 + 贡献列表。
- 现有工作不足 1："these controllers often become highly customized for specific tasks and struggle with controlling the EE's orientation, restricting their generalization to a broader range of tasks or environments."（§I，p.1）
- 不足 2："Existing approaches such as [1], [2], [3], [4] address this challenge by dividing the loco-manipulation into decoupled locomotion and manipulation problems, which do not fully leverage the whole-body coordination capability of the mobile-manipulator robots."（§I，p.1）
- 相关工作（§II，p.2–3）把已有工作分成两类："either decoupled this problem into discrete two modes, or focus on three-dimensional EE position tracking."（§II，p.2），并逐篇点评其局限（如需要手动切换模式、不能跟踪朝向、需要 IK）。
- gap 证据类型：**文献论证**（逐篇点评）；无预实验图、无失败案例图。
- 判断：gap 的实质是"现有奖励组合方式（加权和）不适合分层多阶段任务"，这个核心论点在引言里只用一句话带过，主要靠后面的消融（Table III）来证。

## 3. 问题形式化
- 没有写出 MDP 五元组。直接给出：命令 6D 位姿 ᴮT*ₑₑ∈SE(3)（式 1，p.3），向量化为 c_t∈R^12；策略输入 = 本体观测 o_t∈R^81 + 命令 c_t + 特权潜变量估计 ẑ_t∈R^32（Table I，p.3）；动作 a_t∈R^22（18 个非轮关节位置目标 + 4 个轮速度目标）→ PD 控制器输出力矩（式 2，p.3）。
- 没有扰动/故障变量：鲁棒性来自 RMA 式 teacher-student（特权：接触力、摩擦、末端速度，p.3）+ 域随机化 + 地形高度场随机化（p.6）。
- 跟踪误差定义：dp=‖p*−p‖₂，dθ=‖log(R*ᵀR)‖_F（式 4，p.4）；综合误差 ε_t（式 9，p.5）。

## 4. 方法结构与关键方程
- 框图 Fig.2（p.2）：RFM（三块：Reward Prioritization、Task Enhancement、Loco-Mani Fusion）→ 总奖励 R_t → GAE → PPO 更新；策略输入含特权估计器的潜变量。
- 式 (3)：r_t = r_ep + r_ep·r_eo（式号 3，p.4）。奖励型。白话：位置奖励总是起作用，朝向奖励只在位置已经够准时才起作用（偏导 ∂r/∂r_eo = r_ep）。没有需要调的参数。
- 式 (5)：r_t = r_reg + r_reg(r_ep + r_ep r_eo)（p.4）。把"规整项"（平稳/可行动作）乘在跟踪奖励前，保证不会为了高跟踪奖励冒摔倒风险。
- 式 (7)：micro enhancement，r* = r + r^M（p.4）。在误差小的区域放大奖励梯度，而不影响误差大的区域。
- 式 (8)：累计误差惩罚 e_cb,t = e_cb,t−1 + κ·ε_t（p.5）。模仿 PID 的积分项，作者"hypothesize"它帮助跳出局部极小。
- 式 (10)–(12)：r_t = (1−D)·r_mani + D·r_loco + r_basic，其中 D 是 SE(3) 距离参考 ε_ref 的 sigmoid（p.5）。白话：远处以走为主、近处以操作为主，平滑过渡，免去手动切换模式。参数按"臂展"设（μ=2l_a）。
- 汇总式 (14)（p.6）；作者强调 r_mani 中"no weights to adjust"，r_loco 中只有一个权重。

## 5. 理论
无。没有定理或稳定性证明。替代方式：对式 (3) 做偏导分析（p.4）作直觉论证；对累计惩罚只是"We hypothesize"（p.5）；一切靠消融与实机验证。分量：0。

## 6. 实验设计
- 训练设置（§V-A，p.6）：PPO（+SAC）、Isaac Gym 训练、MuJoCo 做 sim-to-sim；4096 个并行环境；teacher 7000 次迭代、student 4000 次；RTX 3090 上共约 12 小时。
- 平台：LimX W1（16 个力矩电机轮式四足）+ AIRBOT 6 自由度臂；户外靠激光惯性里程计（LIO）估计底座世界系位置（p.6）。
- 消融（§V-B，p.6–7，Table III，p.8）：去掉 Loco-Mani Fusion / 去掉 Reward Prioritization / 去掉 Enhancement / 去掉整个 RFM（标准 PPO 加权和）。指标：成功率、平均功率、平均关节加速度、末端位置/朝向误差、名义偏差。规模："We conducted 1000 experimental trials in the simulation for each ablation study policy"（p.6）。公平性：基线的加权和系数是"two-day tuning"或"48 hours"手调的最优（p.6–7），作者特意强调基线已花大力气调参（对 RFM"免调参"的论点形成对照）。结果：Ours 成功率 99.0%，无 RFM 92.9%；末端位置误差 0.022 m vs 0.168 m（Table III，p.8）。
- 实机（§V-C，p.7–8）：(1) 完整 loco-manipulation 过程（Fig.6，快照序列）；(2) 跟踪误差，Table IV：固定点 EE 位置 0.028±0.019 m、空间圆轨迹 0.048±0.022 m；声称优于 [16]、[1]（Pedipulate 与 DeepWhole-body，数字来自这些论文报告，不是同条件重测）；(3) 用 Quest 手柄遥操作捡垃圾（Fig.1）。**实机次数未写**。
- 种子数/统计：训练种子数未核到；仿真报告均值，无标准差；实机只有 Table IV 有 ±。无显著性检验。
- 失败案例：只有消融里的失败率；没有单独失败案例图。
- 作者坦率：消融里 w/o Enhancement 的功率、加速度、名义偏差反而更好（"lower power consumption, deviation and joint acceleration"，p.7），Table III 如实列出（判断：这种如实列出让消融更可信）。

## 7. 图表
- 图 6 张 + 表 4 张。Fig.1（p.1）teaser：写字、户外、拿杯子、进电梯。Fig.2（p.2）训练框图。Fig.3（p.4）micro-enhancement 曲线。Fig.4（p.5）sigmoid D(x) 曲线。Fig.5（p.6）WQM 平台。Fig.6（p.8）平滑 loco-manipulation 的 4 帧快照。Table I（p.3）策略输入；Table II（p.4）奖励汇总；Table III（p.8）消融；Table IV（p.8）实机误差。

## 8. 论文骨架与篇幅分配
Abstract（约 0.4 栏）→ I Introduction（约 1.3 栏，含 2 条贡献）→ II Related Works（约 1 栏）→ III Pipeline（约 1.5 栏）→ IV RFM（约 3 栏，全文核心）→ V Experiments（约 3.5 栏：设置 0.7、消融 1.8、实机 1）→ VI Discussion and Limitation（约 0.5 栏）→ References（约 1.5 页）。判断：方法与实验约各占一半，方法节写得很细（几乎每个设计都配公式 + 一段直觉）。

## 9. 作者承认的局限与未来工作
- "For future research, it is critical to provide our agent with perceptive information."（§VI，p.7）
- "Since our end-to-end method excludes any manual instruction for base, it obviously requires a more powerful policy to coordinate whole-body motion in some scenarios such as confined space or obstacle-in-way."（§VI，p.7）
- 判断：局限节只有两句，且没有提 sim-to-real 的失败、实机重复次数或平台通用性。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（RA-L 不公开；仅脚注说明 "recommended for publication ... upon evaluation of the Associate Editor and Reviewers' comments"）。
- 判断：(1) 与 [1][16] 的对比数字来自它们论文中的报告（不是同平台同任务），公平性存疑；(2) 实机次数、种子数缺失；(3) 缺单项奖励项的对比（如乘法 vs 加权和在同样调参预算下）——消融已部分覆盖；(4) 平台单一；(5) 只有 6D 跟踪，没有"操作"成功率（如抓取）。

## 11. 写作上值得学的 2–4 点（判断）
1. 贡献列表写成两条且互相支撑：方法（RFM）+ 在真实任务上的有效性（"achieves state-of-the-art loco-manipulation performance in real-world experimental tests"，§I，p.2）。
2. 方法节每个设计先说"线性加权的缺点"，再给公式，再给一句直觉（如式 3 后的 "reo only takes effect when rep is sufficient"，p.4）。
3. 消融的基线明确写出调参预算（"two-day tuning"、"48 hours"），把"免调参"优势量化。
4. 摘要结尾直接给数字："achieving state-of-the-art tracking position error of less than 5 cm, and rotation error of less than 0.1 rad."（Abstract，p.1）。注意：实机 Table IV 的 EE 朝向误差为 0.089 / 0.085 rad，接近 0.1，摘要数字是上界式写法。

## 12. 核对清单（供协调者抽查，建议在 .raw.txt 中核）
1. 状态："ACCEPTED NOVEMBER, 2024"，页眉，p.1；"This paper was recommended for publication by Editor Abderrahmane Kheddar upon evaluation of the Associate Editor and Reviewers' comments."，p.1。
2. 核心 claim："we develop a novel reward fusion module (RFM) that systematically integrates reward terms corresponding to different tasks in a nonlinear manner."，Abstract，p.1。
3. 消融规模："We conducted 1000 experimental trials in the simulation for each ablation study policy to collect data."，§V-B，p.6。
4. Table III："Success Rate" 行 "99.0% 82.1% 93.0% 98.7% 92.9%"；"EE pos. error (m)" 行 "0.022 0.023 0.045 0.036 0.168"，p.8。
5. 实机 Table IV："0.028 ± 0.019 0.048 ± 0.022"（EE pos.），p.8。
6. 平台："The WQM consists of LimX W1, a wheeled quadruped robot equipped with 16 torque-controlled actuators, and a AIRBOT 6-DoF torque-controlled arm"，§V-A，p.6。
7. 局限："For future research, it is critical to provide our agent with perceptive information."，§VI，p.7。
