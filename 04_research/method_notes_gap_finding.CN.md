# 怎样找 gap、验 gap：方法文献笔记（2026-12-07）

用途：学生要的"找研究空白的方法"文献。每条 = 来源说了什么（链接、读法、页码）→ 我们的流程具体要改什么。最后两节列出**我们现在的做法违反了哪些**和**最小改动清单**。
做法：Sonnet 代理读全文写草稿，主编者用脚本把草稿里的英文引文对照代理保存的 pdftotext 文本逐条核对（45 条中 36 条逐字通过；9 条未通过的都是只读了摘要或题录的条目，下文已标"已读摘要 / 仅题录"，不当原文引），并抽查 7 条的页码（6 条与所称页一致；Henderson "top-N" 一条因断行连字符脚本没匹配上，人工在 raw 文本第 435 行核到）。草稿与模拟脚本在会话临时目录 `scratchpad/sol1207/`（`C_draft.CN.md`、`litC_sim.py`），不入库。
"事实"= 论文写的；"判断"= 我们的推断；带"（模拟）"的数字是代理用 numpy 做的纯统计估计，不是实验数据。

## 0. 三句话结论

1. **重复的单位是训练种子，不是 2048 只机器狗。** 2048 只只反映"这一个网络在这一格里的抽样噪声"（p = 0.8 时标准误 ≈ 0.009，正好解释"同设置重跑差 0.01–0.02"）；"A 策略比 B 好"必须在种子之间看。
2. **"扫 238 个条件挑出差 ≥ 0.05 的"和"逐条件选更好的模式"都有选择偏差。** 前者要分"探索 / 确认"，后者要跨种子交叉拟合。
3. **3 个种子够说"方向是否一致（k/3 同号）"和给一个很宽的区间，不够说"显著"或"排序"。**

## 1. 逐条：来源 → 说了什么 → 我们要改什么

### 1.1 Henderson 等 2018，Deep RL that Matters（AAAI，[1709.06560](https://arxiv.org/abs/1709.06560)，已读全文）
- 说了什么："We demonstrate that the variance between runs is enough to create statistically different distributions just from varying random seeds."（p.5）；批评 "it is not uncommon for the top-N trials to be selected from among several trials"（p.5）；"many trials must be run with different random seeds when comparing performance."（p.7）
- 改：种子用**事先写定的列表**（1、2、3），不许挑"好看的种子"；每个比较都给"种子间标准差 + 差值区间"。0.05 阈值要以**种子间**的波动为尺度，而不是以同种子重跑的 0.01–0.02 为尺度。

### 1.2 Agarwal 等 2021，Statistical Precipice（NeurIPS，[2108.13264](https://arxiv.org/abs/2108.13264)，已读全文）
- 说了什么："While claiming improvements with 3 or fewer runs may naturally raise eyebrows, folk wisdom in experimental RL suggests that 20 or 30 runs are enough."（p.5）；"with 3 runs, bootstrap CIs underestimate the true 95% CIs"（p.6）；"3-5 runs is a small sample size for bootstrapping … such CIs require at least 20-30 runs per task"（p.20）；主张用区间、性能曲线（performance profile）、"改进概率" P(X > Y)，避免只看 p < 0.05 的二分法（p.4）。
- 改：(a) **单个条件上 3 个种子用 t 区间（自由度 2，乘数 4.30），不用 bootstrap**；(b) 跨条件汇总时可以把"条件"当作"任务"做分层 bootstrap，报 P(z=0 > 部署)；(c) 加一张性能曲线（横轴存活率阈值 τ，纵轴"存活率 > τ 的条件比例"），比平均数更能看出"只在少数条件赢"。判断：IQM（去掉两头 25% 取均值）不适合我们——存活率常堆在 0 或 1 附近，去掉两头正好去掉了"崩溃条件"，只放附录。

### 1.3 Patterson 等 2024，Empirical Design in RL（JMLR 25，[2304.01315](https://arxiv.org/abs/2304.01315)，已读全文）
- 说了什么："It is clear that in almost all cases 5 runs is insufficient to make strong claims, but even 30 runs can be insufficient if the distribution is heavily skewed."（p.16）；在"不要这样做"一节里列出 "Set up an experiment. Make no hypothesis. Run the experiment and look for a performance measure where your algorithm looks best compared to the others, continually re-running the experiment"（p.43）；"Remember, the seed is NOT a tuneable hyperparameter."（p.33）；"It is better to risk giving the baselines a small advantage to mitigate over-claiming."（p.26）。还写了"先在多个配置里取最好再报它的分数"会有最大化偏差（p.21–22），以及对**差值**做配对区间比看两个区间是否重叠更有力（p.29–30），多重比较要校正（p.32）。
- 改：(a) 部署和 z=0 是**同一个网络**的两种模式，所以每个种子先算差，再对 3 个差做 t 区间；(b) 我们"扫全部条件找 gap"正是 p.43 警告的模式——必须改成探索 / 确认两段（见第 2 节）；(c) "永远 z=0""永远部署"作为基线并列在每张表里。

### 1.4 Colas 等 2018，How Many Random Seeds?（预印本，[1806.08295](https://arxiv.org/abs/1806.08295)，已读全文）
- 说了什么：N = 5 时在其例子里"there is 51% chance of making a type-II error when trying to detect an effect"（p.13）；"the bootstrap test should not be used with less than N = 20 samples"（p.19）；"Correct for multiple comparisons in order to avoid the linear growth of false positive with the number of experiments."（p.19）。推荐 Welch t 检验，先做预试验估计标准差。
- 改（功效计算是我们按标准公式算的，判断）：两组比较、双侧 α = 0.05、功效 0.8，检出差 δ 所需每组种子数 n ≈ 15.7·σ²/δ²。要检出 0.05：σ = 0.02 时约 3 个，σ = 0.03 时约 6 个，σ = 0.05 时约 16 个（配对时 σ 用"差的种子间标准差"，通常更小）。**所以种子 2/3 到了以后第一件事是算"差的种子间标准差"**，再决定 3 个种子够不够；不够就只写"k/3 个种子方向一致"。

| 想说的话 | 3 个种子够不够 | 怎么说 |
|---|---|---|
| 存在性："在条件 X 上 z=0 比部署好" | 3/3 同号且差的种子间标准差 ≤ 0.03 时可作初筛 | 报 3 个差 + t 区间 + "3/3 同号" |
| 排序："整体上 z=0 优于部署" | 不够（除非把条件当重复单位） | 跨条件分层 bootstrap + P(z=0 > 部署) |
| "显著" | 一般不够 | 不写"显著"，写区间 |

### 1.5 Kress-Gazit 等 2024，Robot Learning as an Empirical Science（预印本，[2409.09491](https://arxiv.org/abs/2409.09491)，已读全文）
- 说了什么："Providing a point estimate for success and performance metrics can be misleading"（p.8）；同总成功率的两个策略在不同初始条件上可以差很多（"72% vs 80% … success is highly dependent on the IC"，p.3）；"We recommend providing a detailed description of common and surprising failure modes encountered during the evaluation."（p.8）。要求不同策略用同一批初始条件。
- 改：(a) 每个候选 gap 条件附**失败模式表**（摔倒时刻、横滚 / 俯仰、哪条腿或哪个轮先失稳、指令落在哪个 vx/vy/wz 区间）——我们已有 `tfall`、摔倒前重力方向，缺按指令分桶；(b) 写清三种模式是否用同一批扰动和初始状态（目前是不同回合，无法逐只配对，这是已知限制）。

### 1.6 Bouthillier 等 2021，Accounting for Variance in ML Benchmarks（MLSys，[2103.03098](https://arxiv.org/abs/2103.03098)，已读全文要点）
- 说了什么："the variance due to data sampling is well explained by the limited statistical power in the test set to estimate the true performance"（p.4）；"Deciding of whether the benchmarks give evidence that one algorithm outperforms another should not build solely on comparing average performance but account for variance."（p.2）；用 P(A > B) ≥ 0.75 作判据（p.8–9）。
- 改：我们的 Wilson / 二项区间（对 2048 只）只对应他们说的"测试集抽样"那一部分方差；**只报它会系统性低估不确定性**。表里两种区间要分列、写清各自含义。

### 1.7 Lipton & Steinhardt 2018，Troubling Trends（[1807.03341](https://arxiv.org/abs/1807.03341)，已读全文）；Engstrom 等 2020，Implementation Matters（ICLR，[2005.12729](https://arxiv.org/abs/2005.12729)，已读摘要 + 引言 + 消融节）；Melis 等 2018（[1707.05589](https://arxiv.org/abs/1707.05589)，已读摘要 + 引言）
- 说了什么：Lipton："Too frequently, authors propose many tweaks absent proper ablation studies, obscuring the source of empirical gains."（p.3）；"Three practices that are common in the strongest empirical papers are error analysis, ablation studies, and robustness checks"（p.8）。Engstrom：代码级细节常是收益的真正来源（p.1、p.4 的 24 种组合消融）。Melis：调好的旧基线能推翻"新方法更好"。
- 改：robot_lab 基线和 GRAM 的**奖励项不同**（零指令静止、关节偏离、站立环境，见 [capability_map §7.3](../05_experiments/capability_map.CN.md)）；凡是"GRAM 在 X 上不如 robot_lab"的 gap，先做单项消融（把那一项奖励加进 GRAM 或从 robot_lab 去掉）再称 gap。基线要么同预算调参，要么明说"未调参，仅作参照"。

### 1.8 Shi 等 2024，Rethinking Robustness Assessment（RSS，[2405.12424](https://arxiv.org/abs/2405.12424)，已读摘要 + 引言 + 相关工作）；Ribeiro 等 2020，CheckList（ACL，[2005.04118](https://arxiv.org/abs/2005.04118)，已读摘要 + 方法节）
- 说了什么：Shi："even state-of-the-art robust controllers can fail significantly under well-designed, low-magnitude adversarial sequence"（p.1）；"these testbeds with fixed settings cover only a very limited range of scenarios."（p.2）。CheckList 用"能力 × 测试类型"矩阵，其中"方向性测试"规定输入变化时输出应怎么变（p.2）。
- 改：(a) 固定剂量网格会漏掉序列 / 组合弱点，所以候选 gap 要配一个小的**组合 / 时序扰动确认集**；(b) 给每条轴写出"剂量增大，存活不应上升"的方向性预期，违反的格子先当 bug 查（如此前"20 秒直立"记录错误），再当现象。

### 1.9 只读了摘要或题录的
- Jordan 等 2020 ICML（[2006.16958](https://arxiv.org/abs/2006.16958)，已读摘要 + 引言）：把性能当"随机性来自种子的随机变量"。→ 表头写明"一个值 = 一个种子下 2048 只的存活率"。
- Benjamini & Hochberg 1995（[DOI](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)，已读摘要）：控制错误发现率（FDR）。→ 238 个条件的探索清单用 BH，q = 0.1。
- Nosek 等 2018 PNAS（[DOI](https://doi.org/10.1073/pnas.1708274114)，已读摘要）：预注册 = 看结果前写定问题和分析计划；把事后解释当成事先预测会降低可信度。→ 见第 3 节第 1 条。
- Nushi 等 2018（[1809.07424](https://arxiv.org/abs/1809.07424)，已读摘要 + 引言）：单一分数掩盖重要缺陷，要按失败原因拆分。→ 同 1.5 (a)。
- Gelman & Loken "garden of forking paths"、Sculley 等 2018 "Winner's Curse?"、Wu 等 2019 Errudite：**仅题录**（没拿到原文，不引具体论断）。补读办法见 [TODO](survey_tree/TODO_for_student.CN.md)。

## 2. 三个具体问题的答案（判断，依据见上）

**(1) 2048 只 vs 种子：两种区间各管什么**

| 区间 | 对什么抽样 | 包含的波动 | 不包含 |
|---|---|---|---|
| Wilson / 二项（2048 只） | 同一网络、同一格的不同个体 | 个体抽样噪声（p = 0.8 时 ≈ 0.009） | 换训练种子带来的整体变化 |
| 种子间 t 区间 | 不同训练种子的网络 | 训练随机性 + 抽样噪声 | 条件是怎么被挑出来的（选择偏差） |

**(2) "完美门控上限 0.656"站不住。** 代理的模拟：若两模式在 238 个条件上真实差都为 0、观测差的标准差为 0.02，"逐条件挑较好者"也能凭噪声多得约 0.008——正好等于我们算的 0.656 − 0.648。所以这个上限**不能**当作"门控有空间"的证据。修法：交叉拟合——用种子 1 决定每个条件用哪个模式，用种子 2、3 打分（再轮换），减去"永远用最好的单一模式"。反过来，同一模拟里，噪声标准差 0.014–0.02 时纯噪声几乎产生不了"差 ≥ 0.05"的条件，所以 21 + 6 条**在种子 1 内部**大概率是真的；问题只在跨种子是否稳定。

**(3) 怎样避免从 238 个条件里挑樱桃。** ① 种子 1 = 探索集，种子 2、3 = 确认集，**挑选规则在看种子 2/3 之前写死**；② 探索清单做 BH-FDR（q = 0.1），确认时只检验少数事先写定的假设，用 Holm 校正；③ 另加 5–10 个"保留条件"（网格外的新剂量、两轴组合），同时用种子 2/3 测。

## 3. 我们现在的做法违反了哪些

| # | 现状 | 谁标出的 | 严重性（判断） |
|---|---|---|---|
| 1 | 每个模型 1 个训练种子，就按"差 ≥ 0.05"解读 | Henderson p.5、p.7；Patterson p.16；Agarwal p.5 | 高（种子 2/3 到之前，所有差都只是"种子内"） |
| 2 | 用同种子重跑的 0.01–0.02 当"噪声" | Bouthillier p.4；Colas p.13 | 高 |
| 3 | 扫描全部条件，挑出差 ≥ 0.05 的称为候选 gap | Patterson p.43；Nosek 2018（摘要） | 高 |
| 4 | "逐条件选最好模式"的上限 0.656 | Patterson p.21–22；代理模拟 | 高（增益与纯噪声同量级） |
| 5 | 238 个条件没有多重比较校正 | Colas p.19；Patterson p.32；BH 1995 | 中 |
| 6 | 阈值固定 0.05，不随种子间波动调整 | Agarwal p.4；Patterson p.16、p.30 | 中 |
| 7 | robot_lab 与 GRAM 奖励项不同，没有逐项消融 | Engstrom p.1；Lipton p.3；Melis | 中（直接影响"站立漂移"线索的解释） |
| 8 | 失败只记存活率 / 分数，没有按指令分桶的失败模式表 | Kress-Gazit p.8；Nushi | 中 |
| 9 | 以单轴剂量扫描为主，组合 / 时序扰动很少 | Shi 2024 p.1–2 | 低–中 |
| 10 | 预设规则里"类"没定义、阈值不随标准差变、标准差大时怎么办没写 | Nosek 2018 | 低（形式是对的） |

做得对的：已有事先写定的判据、已测重跑噪声、"< 0.05 不解读"的保守习惯、三模式（含教师上限）分解。

代理模拟对现有预设规则（"3 个种子中 ≥ 2 个在 ≥ 3 类非地形扰动上 z=0 ≥ 部署 + 0.05"）的检查：差的种子间标准差 ≤ 0.03 时纯噪声误触发概率极低（约 0.03%），= 0.05 时约 15%（假设每类 1 个条件、各类独立）。即**规则够不够严取决于明天实测的标准差**。

## 4. 最小改动清单（≤ 10 项，按先后）

1. 种子 2/3 结果打开**之前**，写一页预注册：候选筛选规则、"一类扰动"的定义（建议 = 一条轴上事先指定的 1–2 个剂量）、阈值、确认集、不通过时的退路；冻结后不改。
2. 种子到了先只算两样：每个候选条件"部署 − z=0"的**种子间标准差**，和"k/3 同号"；再看均值。
3. 区间：单条件用种子 t 区间（自由度 n − 1）；n = 3 不报 bootstrap；Wilson 区间只标注为"个体抽样噪声"。
4. 阈值改为 max(0.05, 2 × 差的种子间标准差)。
5. 门控上限改为交叉拟合版，并与"永远 z=0""永远部署"并列。
6. 21 + 6 条写成"探索清单"而不是"发现"；探索清单做 BH（q = 0.1），确认假设用 Holm。
7. 每个进入候选的 gap 附失败模式表（时刻、腿 / 轮、指令桶）和一个能做的消融。
8. 加 5–10 个保留条件（新剂量、两轴组合）与种子 2/3 一起测。
9. robot_lab 基线：写明是否调参；"站立"相关奖励项单项消融后再谈"站姿漂移" gap。
10. 报告主图换成"逐条件差值（带种子区间）+ 性能曲线 + P(z=0 > 部署)"。
