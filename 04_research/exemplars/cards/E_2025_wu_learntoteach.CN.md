# E｜2025｜Learn to Teach: Sample-Efficient Privileged Learning for Humanoid Locomotion over Real-World Uneven Terrain
- 作者与单位：Feiyang Wu, Xavier Nal, Jaehwi Jang, Wei Zhu, Zhaoyuan Gu, Anqi Wu, Ye Zhao（首页脚注 p.1：除 Xavier Nal 外均为 Georgia Institute of Technology；Xavier Nal 为 EPFL 工程学院）。
- 出处与状态：**已正式发表**——IEEE Robotics and Automation Letters, vol.10 no.9, pp.9048–9055, 2025-09，DOI 10.1109/LRA.2025.3592131（Crossref 核到）。PDF 首页页眉 "IEEE ROBOTICS AND AUTOMATION LETTERS. PREPRINT VERSION. ACCEPTED JULY, 2025"，脚注 "Accepted July, 12, 2025"，arXiv:2402.06783v3（2025-08-09）。arXiv 标题 v1 为 "...over Diverse Terrains"，发表版改了标题。
- 篇幅与格式：双栏；正文约 7.4 页 + 参考文献约 1.4 页（p.8 下半至 p.9）= 共 9 页（PDF），RA-L 6+2 页上限内（注意：正文已用满 8 页扣掉参考文献后的版面）；无附录；有补充视频与代码链接（首页给出视频网址）。
- 全文获取与本卡读法：arXiv v3 PDF 已存 `01_papers/exemplars/2025_wu_learntoteach.pdf`；txt 在 `.../exemplars_1207/txt/E_2025_wu_learntoteach.CN.txt`（-layout，双栏会交错）和 `.CN.raw.txt`（非 layout，便于核引文）。p.1–8 全部精读；参考文献只略读。
- 为什么选它：类别 d（写得好的 RA-L）。筛选规则见任务汇报：RA-L 2025、腿足 RL、arXiv 开放，OpenAlex 2024–2026 同刊腿足 RL 论文中被引靠前（27 次，同批第 10 位）；与我们的"适应/估计"方向相邻（特权信息→学生策略）。注意：没查到该文获奖，选它凭"被引 + 主题接近"，不是奖项。

## 1. 研究点（一句话 claim）
把"先训老师、再蒸馏学生"的两阶段，合成**一阶段**：老师和学生同时训，学生的数据混进老师的回放池，从而少用约一半样本（Digit 人形，Isaac Lab）。摘要原话："Our approach recycles simulator samples and synchronizes the learning trajectories through shared dynamics, significantly reducing sample complexities and training time while achieving state-of-the-art performance."（Abstract, p.1）

## 2. 他们怎么陈述 gap、怎么引出动机
- **引言段落结构（只有 3 段 + 1 段贡献，约 0.7 栏页，非常短）**
  1. 第 1 段（大背景→问题）：RL 在运动控制很成功，但 sim 里训的策略到真机会失败；常用的 domain randomization 样本代价高。"Despite these achievements, policies trained in simulators often falter when deployed into the real world due to the inevitable simulation-to-reality gap [4]."（§I, p.1）
  2. 第 2 段（现有方法 + 不足 + 本文）：teacher-student 是主流，但两阶段有两个具体毛病，一句话讲完，紧接着说"我们提出 L2T"。"However, the conventional two-stage training discards valuable teacher interactions with the environment and often suffers from mismatches between independently trained teachers and students."（§I, p.1）
  3. 第 3 段（方法一句 + 结果数字 + 硬件）：先给 50% 样本的数字，再给 12+ 地形、推扰、载荷、湿滑，最后接贡献列表。
- **gap 的证据**：主要是"文献论证 + 断言"。两个毛病（丢弃老师交互、老师学生不匹配）在引言里没有预实验图；后面 Fig. 3/4/5 才补证据。与最近邻 CTS 的区别放在 §II（p.2）："CTS trains a shared policy across the teacher and the student, only differentiating the observation encoder and the critic. This potentially disrupts the training process as the privileged critic naturally rewards actions that might not seem valuable to the student."——这是一条**推测式**批评（"potentially"），事后在 §V-A 用 CTS 曲线和 imitation gap 解释来支撑。
- 判断：引言短而直，让评审 10 秒内抓到"做什么、为什么、数字多少"；缺点是 gap 论证偏弱（无动机实验）。

## 3. 问题形式化
- 先给标准 MDP M=⟨S,A,R,P,Π,γ⟩，再给 POMDP（观测 o_t∼O(·|s_t)），§III p.3。没有"扰动变量"符号；噪声模型 o_t=s_t+αε（§IV-A, p.5），α 为尺度，ε 为高斯或均匀噪声。
- 老师看特权状态 s（深度扫描、根姿态、地形、环境参数 316 维、高度图 187 维，Table I），学生只看本体感知 o（含噪声）。
- 判断：形式化只占约 0.3 栏，够用即止；对"特权 vs 受限观测"的区分直接靠 Table I 说清，而不是堆符号。

## 4. 方法结构与 3–6 个关键方程
- 框图 Fig. 2（p.3）：环境→回放池→老师 MLP（策略梯度）与学生 LSTM（模仿老师）。
- Eq.(1)（p.4）混合采样规则：以概率 α_mix 用学生动作、1−α_mix 用老师动作；α_mix 线性从 0 升到 0.2。**作用**：把学生的分布外轨迹注入老师/回放池，缓解 imitation gap。
- Eq.(2)（p.4）老师的 Policy Mirror Descent 更新（实际用 PPO 风格）。
- Eq.(3)(4)（p.4）学生损失：L2 模仿 / KL；Eq.(5) 非对称（用老师 critic）损失。实际最好的是 L_IL（§III, p.4："we observed that using the LIL imitation loss yields the best performance"）。
- Eq.(6)(7)（p.5）两个奖励项：脚高跟踪（相对 CoM 的五次多项式）和接触匹配（相位 sin 与接触符号对齐）。
- 判断：算法创新实质上是"混合采样 + 共享回放"，一条规则（Eq.1）+ 一个调度；其余方程都是已有方法的实例。

## 5. 理论
无定理。仅有一句直觉论证（p.4）："If we can maintain πs ≈ πt, any student action as ∼ πs(·|s) satisfies πt(as|s) > 0, allowing us to view these student-generated transitions as valid (albeit lower-probability) samples from the teacher's distribution."——用于说明为何可把学生样本喂给老师。没有收敛/界；由实验（Fig. 3/4/6）替代。

## 6. 实验设计
- 研究问题：没有显式 "we aim to answer"；按小节标题组织：难度进度（§V-A）、imitation gap（§V-B）、消融（§V-C）、硬件地形（§VI-A）、扰动（§VI-B）。
- 基线：CTS、ROA、DWL（非对称学习类）、传统 teacher-student（TSL，需 DAgger）、普通循环 PPO。公平性：TSL 学生与 L2T 用同样网络和超参（p.6）；DWL 未复现成功，原文坦承"We are unable to reproduce competitive performance with DWL due to missing implementation details."（§V-A, p.6）。
- 消融：Fig. 4a 有/无样本混合（L2T w/ No Mix，imitation gap 曲线）；Fig. 4b 损失函数 L_IL vs L_Asym+L_IL；Fig. 6a α_mix=0.1/0.2/0.3。
- 指标：terrain level（地形课程进度）、学生在 4096 个训练环境中的平均成功率（Fig. 3 右）。种子数/统计量：**未核到**（正文无 seed、置信区间、显著性）。
- sim→real：Digit 人形，IsaacLab 训练，50 Hz 策略 + 1 kHz PD（§IV-B, p.5），零样本迁移。实机：校园户外多种地形（草坡、沙地、碎石、楼梯 7+9 cm）、前/后推（用杆）、用吊带冲击拉扯（Fig. 7a）、湿滑（罂粟籽撒白板）。**没有定量表格**（成功率/次数未给），全靠快照图 + 视频。
- 失败案例：无独立展示；唯一的反面对比是"公司自带控制器在罂粟籽地面走不过去"（§VI-A, p.7）。

## 7. 图表
- Fig.1（p.2）teaser 快照：Digit 在湿草、碎石、沙地、湿滑面——"能在真实复杂环境走"。
- Fig.2（p.3）方法框图：老师/学生/回放池/共训潜变量。
- Fig.3（p.6）三联：左 terrain level 曲线（对比 CTS/ROA/DWL/PPO）；中 TSL 学生训练曲线；右 成功率柱状——"L2T 样本效率高于所有非对称基线，且无需先训老师"。
- Fig.4（p.6）消融：a imitation gap；b 损失函数。
- Fig.5（p.7）步态对比图：DAgger 学生 vs L2T 学生脚板姿态。"学生更像老师"。
- Fig.6（p.7）a α_mix 消融；b 速度跟踪；c 轨迹。
- Fig.7（p.7）硬件：吊带扰动、碎石箱、台阶、碎石坡。
- 表：Table I 观测项（老师 vs 学生勾选对照）、Table II 奖励权重、Table III 域随机化项。总数：图 7（含多联图）、表 3、算法框 1。
- 判断：图都"一图一句话"，无复杂图注；Table I 用勾选矩阵一眼讲清特权/非特权，值得学。

## 8. 论文骨架与篇幅分配（双栏，按页粗估）
I 引言 ~0.7 页；II 相关工作 ~0.8 页（4 个加粗小标题的段落，其中 CTS 的对比放第一段）；III 方法（含 Eq.1–5、Algorithm 1）~1.2 页；IV 环境设计（观测/动作/奖励/随机化）~1.3 页；V 仿真结果（含 3 个子节）~1.6 页；VI 硬件实验 ~0.7 页；VII 结论 ~0.15 页；参考文献 ~1.4 页。正文共约 7.2 页，**扣掉 Fig.1 的横跨版面后实际仍接近 8 页上限**。
- 判断：方法 + 环境设计占 35%，硬件只占 10% 但配图密度高；没有"局限"一节。

## 9. 作者承认的局限与未来工作
- 没有局限小节。仅有两处：不声称超过 TSL 终局质量——"While we do not claim that L2T outperforms TSL in final policy quality, we save equivalently 50% training time, or roughly 12 hours of GPU time"（§V-A, p.6）；LfD 延展作为未来方向——"our proposed framework can be easily extended to the LfD setting, which we leave as a future direction."（§II, p.2）。

## 10. 审稿人可能想要什么（判断）
无公开评审（RA-L 不公开）。判断：会要 (a) 多种子与统计量；(b) 真机定量表（成功率、推力大小）；(c) 与 CTS 的更公平对比（作者没复现 DWL）；(d) 为什么"样本少一半"在真机性能上的意义；(e) 只测 Digit 一台机器的泛化。

## 11. 写作上值得学的 2–4 点（判断）
1. **摘要结构**：背景（一句）→ 现有方法的共性缺点（enormous samples）→ "This work proposes ..." → 机制（recycles samples, synchronizes trajectories）→ 验证（sim + 硬件 + 12+ 地形）。数字（50%）放引言末而不是摘要，是个可以反过来改进的地方。
2. **贡献列表**：每条是"加粗名词短语 + 一两句"，三条分别对应方法 / 机制（mixing 缓解 imitation gap）/ 硬件。原文："Efficient training framework", "Mitigation of teacher-student imitation gap", "Humanoid RL agent deployment"（§I, p.1）。第三条把硬件演示也当成贡献。
3. **结果措辞**：先承认再声称——"While we do not claim ... we save equivalently 50% training time"；对无法复现的基线直接说"unable to reproduce"。这类坦承让审稿人更信数字。
4. **相关工作**：用加粗小标题段落，而不是长文献堆砌；最近邻（CTS）直接点名并说出差异。
- 不该学：硬件部分只有"Surprisingly"式叙述，无定量；gap 无预实验。

## 12. 核对清单（供协调者抽查）
1. 状态："ACCEPTED JULY, 2025"（p.1 页眉）；"Accepted July, 12, 2025"（p.1 脚注）。
2. 两阶段缺点："the conventional two-stage training discards valuable teacher interactions with the environment"（§I, p.1）。
3. CTS 批评："CTS trains a shared policy across the teacher and the student"（§II, p.2）。
4. α_mix=0.2：Eq.(1) 后 "which is 0.2 in our implementation"（§III, p.4）。
5. 50% 与 12 小时："we save equivalently 50% training time, or roughly 12 hours of GPU time"（§V-A, p.6）。
