# E｜2026｜GRAM: Generalization in Deep RL with a Robust Adaptation Module
- 作者与单位：James Queeney（MERL / MIT）、Xiaoyi Cai（MIT）、Alexander Schperberg（MERL）、Radu Corcodel（MERL）、Mouhacine Benosman（Amazon Robotics）、Jonathan P. How（MIT）。Benosman 与 How 为并列资深作者（"MB and JPH contributed equally as senior authors"，脚注，p.3）。
- 出处与状态：**已正式发表**——IEEE Robotics and Automation Letters (RA-L), vol. 11, no. 2, pp. 2218–2225, 2026-02；DOI 10.1109/LRA.2025.3641155。核对来源：(1) Crossref 记录（container-title "IEEE Robotics and Automation Letters"，volume 11，issue 2，page 2218-2225）；(2) 本地 PDF 封面 "IEEE Robotics and Automation Letters (RA-L) 2026" 与 p.3 脚注 "Manuscript received: August 14, 2025; Revised: October 24, 2025; Accepted: November 20, 2025."；(3) arXiv 2412.04323v3 评论栏 "Accepted for publication in IEEE Robotics and Automation Letters (RA-L)"。
- 篇幅与格式：IEEE 双栏。正文加参考文献共 **8 页**（arXiv v3 的 8 页；本地 PDF 前面多 2 页 MERL 封面，所以本地 PDF 页码 = 印刷页 + 2；下文页码一律用本地 PDF 页码）。参考文献 37 条，从最后一页（本地 p.10）开始。无附录；有补充视频（"See the Supplementary Material for videos of all experiments."，p.9）；代码公开 github.com/merlresearch/gram（p.3 脚注）。
- 全文获取与本卡读法：**本地 `01_papers/research/GRAM.pdf` 是 MERL 技术报告版（TR2026-057, 2026-05-20，封面写 RA-L 2026，版权页 © 2026 IEEE，内容为录用稿），不是 IEEE 排版的期刊 PDF，也不是 arXiv 版**。另下载了 arXiv v3（8 页，同一内容）存为 `01_papers/exemplars/2026_queeney_gram.pdf`，抽查关键段落一致。另读了 arXiv v1（19 页，ICLR 风格 "Preprint"，仅仿真，4 位作者）以对比"期刊版压缩了什么"（页码标 v1）。全文精读：全部 8 页；略读：参考文献。txt 位置：`.../exemplars_1207/txt/E_2026_queeney_gram.CN*.txt`。
- 为什么选它：b 类（适应/鲁棒方法谱系）+ d 类（写得好的 RA-L），并且是**我们的基础方法**，要学它如何把一个改进讲成一篇 8 页的 RA-L。

## 1. 研究点（一句话 claim）
用"认知不确定性（epistemic uncertainty）"把隐变量估计分成"可信就适应、不可信就退回鲁棒默认值"，并用"自适应训练 + 对抗训练交替"的联合训练，使**同一个策略网络**既在训练见过的动力学（ID）上适应，又在没见过的动力学（OOD）上保持鲁棒。Fig. 1 标题原话："GRAM generalizes to both ID and OOD environment dynamics at deployment time with a single unified architecture." (Fig. 1, p.3)

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（共 3 段 + 贡献列表，约 0.8 页）：第 1 段大背景（真实世界多样，泛化是可靠部署的前提）→ 第 2 段"两类互补方法"（adaptation vs robustness）各自的缺点 → 第 3 段"本文把两者的好处合在一个框架"+ 3 条贡献。
- 关键原文：
  - "learn to identify and adapt to the current environment dynamics to achieve the best performance, but this adaptation is only reliable for the range of in-distribution (ID) scenarios seen during training." (§I, p.3)
  - "providing generalization to out-of-distribution (OOD) scenarios at the cost of conservative performance in ID environments." (§I, p.3)
  - "This work shows how to extract the benefits of these complementary approaches in a unified framework called GRAM" (§I, p.3)
- gap 的证据类型：**文献论证 + 后续对比实验**。引言只是断言两类方法各有缺陷；真正的证据是 §VII-a 的基准比较（Table III：情境 RL 在远 OOD 掉到 0.42，鲁棒 RL 在 ID 只有 0.87）和 Fig. 5（训练范围改变时胜负反转）。没有单独的预实验或失败案例图放在引言里。
- 判断：gap 用一张"二分图"（Fig. 1）+ 一句"适应 vs 鲁棒"的对称叙述表达，易记；缺点是"一个策略兼得"的必要性靠实验后验证明，而不是动机阶段。
- 补充事实：v1（预印本，19 页）把 gap 写成 4 个假设 H1–H4（v1 p.7，如 "H2. GRAM can achieve strong ID and OOD generalization with a single unified policy."）；RA-L 版**删掉了假设列表**，改成以"benchmark / impact of ID set / ablation"三个小节组织。

## 3. 问题形式化
- 模型：**上下文 MDP（Contextual MDP, CMDP）**："We model the problem of dynamics generalization in deep RL as a Contextual Markov Decision Process (CMDP) [1]." (§III, p.4)。上下文集合 C 定义一族 MDP {M_c}，M_c=(S, A, p_c, r, ρ_0, γ)；转移 p_c 依赖上下文 c（动力学变化），奖励 r 在各上下文间相同（同一任务）。
- 式(1) J(π,c)=E_{τ~(π,c)} Σγ^t r(s_t,a_t)：给定上下文的折扣回报。
- 上下文划分：训练可见 C_ID ⊂ C，OOD 为 C_OOD = C \ C_ID；训练时上下文是特权信息，部署时不可得。
- 式(2) 目标："Our goal is to train a single policy that performs well in both ID and OOD contexts at deployment time" (§III-b, p.4)，约束 c ∈ C = C_ID ∪ C_OOD。
- **鲁棒 RL 的角色**：不在形式化里写出显式的 min-max 或不确定集，而是文字说"robust RL 最大化一组转移模型上的最坏情况表现"（p.4）；用对抗者在训练时近似。即：形式化是 CMDP，鲁棒性是"工具"而不是目标式的一部分。
- 上下文（扰动）变量：Table II（p.7）——摩擦倍数 [0.05,4.50]（1 维）、附加质量 [-1,3] kg（1 维）、电机强度倍数 [0.8,1.2]（12 维）、关节角偏置 [-0.1,0.1] rad（12 维）；共 26 维。OOD 场景（p.7）：近 OOD 6 kg 负载/5° 坡/5 cm 粗糙地形/后髋冻结；远 OOD 9 kg/10° 坡/10 cm 地形/随机关节冻结。**电机强度只在训练分布里随机化，OOD 里没有测"电机变弱"，只测了"关节冻结"。**
- 一句关键提醒："Note that adaptive ID performance and robust OOD performance represent two distinct types of generalization with different objectives, making it challenging to achieve both with a single policy." (§III-b, p.4)

## 4. 方法结构与关键方程
- 框图：Fig. 1（概念图）、Fig. 2（部署时的鲁棒适应模块：epinet 输出样本均值/方差 → α 混合）、Fig. 3（联合训练流程）、Alg. 1（4 行伪代码）。
- 关键方程（编号为原文）：
  1. 式(3) L_RL=E_{c∈C_ID}[L_π(c)+L_V(c)]：教师-学生里的标准 actor-critic（PPO）损失，用特权上下文编码 z=f(c)。
  2. 式(4) L_enc=E‖f(c_t)−φ(h_t)‖²：学生"适应模块"回归特权潜变量（"implicit system identification across ID contexts"，p.5）。
  3. 式(5) φ(h_t,ε)=φ_base(h_t)+φ_epi(h̃_t,ε)：**认知神经网络（epinet）**，ε~N(0,I) 是随机输入；同一历史给出一组潜变量样本。式(6)(7)：样本均值 μ̂ 与方差 σ̂²。
  4. 式(8) L_enc^GRAM：在 ε 上取期望的编码器损失；效果：方差在训练见过的历史分布上小，"but not for histories in OOD contexts with different dynamics not seen during training." (§IV, p.5)——即 OOD 历史上方差大。
  5. **式(9) φ_GRAM(h)=(1−α_t)·z_rob+α_t·μ̂(h)**，α_t=exp(−(σ̂²−β)_+ 的缩放形式)∈[0,1]，z_rob=0：不确定性低时用适应估计，高时偏向鲁棒锚点。"This formulation is motivated by the posterior predictive mean in evidential deep learning [34]" (§IV, p.6)。尺度/平移参数由 ID 验证集的方差分位数确定（umin=0.90, umax=0.99，p.7），是**切换规则**，只在部署时用。
  6. 式(10) L_RL^GRAM=L_RL^ID+L_RL^OD：自适应环境用 z=f(c)，鲁棒环境用 z=z_rob 并让对抗者采集数据；"We alternate these assignments between iterations, which allows full trajectories to contain a mixture of both forms of data." (§V, p.6)
- 对抗者：训练时对机身施加前向/侧向外力，"the adversary applies forward and lateral external forces to the robot's body 5% of the time during data collection" (§V, p.6)。
- 判断：整套方法是"两个已有积木（teacher-student + adversarial RL）+ 一个新胶水（epinet 不确定性 α 混合 + z_rob 锚点）"；创新的清晰度来自"把 OOD 作为隐空间里的一个点 z_rob"这一设计。

## 5. 理论
- **无**定理、命题、引理或证明（全文搜 Theorem/Proposition/Lemma/Proof 无结果；v1 的 19 页版同样没有）。
- 替代：(1) 直觉论证（式(8) 之后"为什么方差在 OOD 大"）；(2) 引用动机（evidential deep learning 的后验预测均值，p.6）；(3) 实验。作者把"没有保证"写在局限里："OOD generalization of GRAM depends on how well the robust RL training pipeline captures worst-case OOD dynamics, which may lead to failures in extreme OOD scenarios." (§IX, p.10)
- 分量：理论占 0 栏；形式化与方法占约 2.5 栏。对 RA-L 而言可以接受；但作为"原则性"方法，只有结论里说"a principled step"（p.10）。

## 6. 实验设计
- 研究问题：RA-L 版**没有**显式的 "we aim to answer" 列表；改用三个小节标题（Benchmark comparison / Impact of ID context set / Ablation analysis）。目标句："Our goal is to investigate the generalization behavior of deep RL methods when faced with deployment environments that differ from those used in training." (§VII-a, p.7)。v1 版有 H1–H4（见上）。
- 基线（§VII-a, p.7）：鲁棒 RL（对抗训练）、情境 RL（teacher-student）、域随机化。**全部在同一个 ID 上下文集 C_ID（Table II）上、平地训练**。是否同样训练步数/重新训练：RA-L 版正文写 PPO 10,000 次更新 + 5,000 次监督更新（p.7），但对基线是否同预算未明写（未核到）；v1 附录写 "we repeat this training process over 5 random seeds"（v1 p.15）。
- 消融（Table III 下半，p.8）：No φ_GRAM（去掉鲁棒适应模块，保留联合训练）→ 问"不确定性模块有没有用"；Separate Data（分开的 ID/对抗数据而不是交替）→ 问"交替数据采集有没有用"；Modular（两个独立策略按不确定性阈值切换）→ 问"统一策略 vs 模块化切换"。
- 指标：归一化平均任务回报 [0,1]；GRAM 内部量 α_t 的平均值和 25%-CVaR（Fig. 4）；实机成功率与 time-to-goal。
- **种子与统计**：RA-L 版 Table III 给 "± " 但**不说明是标准差/标准误、种子数、评估轨迹数**（全文搜 seed、standard deviation、standard error 均无结果）。v1 附录写明："performance is averaged over a total of 25,000 evaluation trajectories (5,000 evaluation trajectories per seed across 5 training seeds)." (v1 p.17)。**这是压缩成 8 页时被删掉的重要信息**。没有显著性检验。
- Table III 主要数值（归一化回报，ID / 近 OOD / 远 OOD，p.8）：GRAM 0.92/0.79/0.58；鲁棒 RL 0.87/0.74/0.59；情境 RL 0.94/0.75/0.42；域随机化 0.93/0.74/0.43；No φ_GRAM 0.93/0.80/0.55；Separate Data 0.92/0.74/0.46；Modular 0.94/0.74/0.41。
- 判断：近 OOD 上 No φ_GRAM（0.80）≥ GRAM（0.79）；文中说 GRAM "outperforming all other methods in this setting" (p.8) 是相对三条基线而成立，对消融并不成立；远 OOD 上 α 混合的增益约 0.03（0.55→0.58）。大部分鲁棒性来自联合训练。
- sim→real：Isaac Lab 仿真，Unitree Go2；纯本体感知观测，动作 50 Hz，200 Hz PD（Kp=25, Kd=0.5）；部署零样本，"all computation is performed onboard"（p.9）。"All policies were trained on flat, solid ground with the moderate variations described by C_ID in Table II, which differs from prior works on legged locomotion that evaluate generalization after training on a broad set of diverse environments" (§VIII, p.9)。
- 实机试验：7 个受控场景 × 3 算法 × 每格 5 次 = "a total of 105 controlled hardware trials" (§VIII-a, p.9)。4 个温和场景（正常、后髋冻结、5° 下坡、5° 上坡）所有算法 20/20 成功，比较 time-to-goal（Table IV）；3 个困难场景（9 kg 负载、湿滑、斜坡到泡沫）GRAM 15/15，鲁棒 RL 12/15，情境 RL 2/15（Table V，p.9）。另有户外定性测试（Fig. 7）：路面、草地、带排水沟、泥土、木屑。
- 判断：每格 5 次、15 对 12 的差异在统计上很弱；"后髋冻结"在实机上如何制造正文**未说明**（未核到）；没有电机失效类实机故障。
- 失败案例：展示的是**基线**的失败原因（情境 RL 在动力学突变时摔，鲁棒 RL 因宽步态卡住），**没有展示 GRAM 自己的失败案例**；局限只用文字承认。

## 7. 图表
- Fig. 1（p.3）：概念图，GRAM 在 ID/OOD 下的统一架构；Fig. 2（p.5）：部署时鲁棒适应模块（上：epinet 样本；下：ID/OOD 时 α 与输出）；Fig. 3（p.6）：联合训练流程；Fig. 4（p.8）：α 的均值与 CVaR，三个子图（场景、质量范围、运行中突然加 9 kg）；Fig. 5（p.8）：9 kg 场景下默认训练 vs 宽范围训练（训练范围改变胜负反转）；Fig. 6（p.9）：三个困难实机场景快照序列；Fig. 7（p.9）：户外定性快照。
- Table I 超参（p.7）；Table II ID 上下文集（p.7）；Table III 仿真结果+消融（p.8）；Table IV 温和场景实机；Table V 困难场景实机（p.9）。
- 总数：图 7，表 5，算法 1。判断：8 页里图表占约 2.5 页，约三分之一；算法框很短，因为方法本身简单。

## 8. 论文骨架与篇幅分配（粗估，印刷页）
- I 引言 ~0.8 页（含 Fig.1 与 3 条贡献）→ II 相关工作 ~0.4 页（分 3 小段：情境 RL / 鲁棒 RL / 多模式切换）→ III 问题形式化 ~0.7 页 → IV 鲁棒适应模块 ~0.6 页（含 Fig.2）→ V 训练 ~0.6 页（含 Fig.3、Alg.1）→ VI GRAM 算法 ~0.4 页（含 Table I/II）→ VII 仿真实验 ~1.5 页 → VIII 实机实验 ~1.2 页 → IX 结论与局限 ~0.4 页 → 参考文献 ~0.9 页，合计 8 页。
- 与 RA-L 页数的关系：IEEE RAS 的 RA-L 页面写明 "Papers are six pages long, with at most two extra pages allowed at a charge" (ieee-ras.org/publications/ra-l，网页检索，非论文内容)。GRAM 用满 8 页，即用了两页超页（需付费）。判断：作者在 8 页里把方法压成 4 个小节（≈2.3 页）、实验占 2.7 页；从 v1 的 19 页压缩，删掉了假设列表、多种子曲线、大量附加实验，换成实机实验。
- 版本对比（事实，v1 p.10）：v1 局限中写 "We plan to deploy our GRAM framework in real-world hardware experiments on the Unitree Go2 quadruped robot as part of future work."；RA-L 版把这条做成了第 VIII 节实机实验。**判断：审稿循环（8/14 投稿→10/24 修改→11/20 录用）很可能促使加入实机实验。**

## 9. 作者承认的局限与未来工作
- "Because OOD contexts are unknown during training by definition, the OOD generalization of GRAM depends on how well the robust RL training pipeline captures worst-case OOD dynamics, which may lead to failures in extreme OOD scenarios." (§IX, p.10)
- "it would be interesting to combine GRAM with other robust RL techniques and explore its generalization capabilities across a broader range of unstructured environments." (§IX, p.10)

## 10. 审稿人可能想要什么（判断）
- 无公开评审（RA-L 双盲，不公开）。只有时间线：投稿 2025-08-14，修改 2025-10-24，录用 2025-11-20，编辑 Jens Kober（"This paper was recommended for publication by Editor Jens Kober upon evaluation of the Associate Editor and Reviewers' comments."，p.3）。
- 判断（审稿人最可能的要求）：(1) 实机验证（v1 无，终版有）；(2) 更强/更新的基线与其他不确定性估计（集成、MC Dropout）；(3) 统计信息（种子、误差棒含义）——终版其实删掉了；(4) 鲁棒性只来自"推力对抗者"，为何能泛化到负载/坡/地形/关节冻结，文中没解释；(5) 没有任何保证。

## 11. 写作上值得学的 2–4 点（判断）
1. **标题 + 摘要对称结构**：标题含方法缩写和一句话机制（"with a Robust Adaptation Module"）；摘要先立两类泛化（ID 与 OOD），再给两个部件（模块 + 联合训练），最后一句结果，不堆数字。
2. **贡献列表三条严格对应三个章节**（"in Section IV / V / VII–VIII"，p.3），审稿人能一一核对。
3. **对称叙述的相关工作**：用与引言完全相同的"情境 RL vs 鲁棒 RL"两段式，再补第三段"多模式切换"，直接引出本文。
4. **实验用"设置对照"而不是"数字堆砌"**：Fig. 5 把同一场景在"默认训练范围"与"宽训练范围"下对比，证明"GRAM 随训练范围自动调整"，一图支撑一个主张。

## 12. 核对清单（供协调者抽查）
1. 录用时间线："Manuscript received: August 14, 2025; Revised: October 24, 2025; Accepted: November 20, 2025." (p.3)
2. 形式化："We model the problem of dynamics generalization in deep RL as a Contextual Markov Decision Process (CMDP) [1]." (§III, p.4)
3. 实机试验规模："We collected 5 trials per scenario for each algorithm, resulting in a total of 105 controlled hardware trials." (§VIII-a, p.9)；Table V 合计 GRAM 15/15、鲁棒 RL 12/15、情境 RL 2/15（p.9）。
4. Table III："GRAM" 行三列 0.92 ± 0.01、0.79 ± 0.02、0.58 ± 0.01（p.8，需对 layout txt 的三行对齐查）；正文未给种子数。
5. 训练规模："We perform 10,000 updates during RL training, followed by a supervised learning phase where we train the adaptation network for 5,000 updates." (§VI-a, p.7)
