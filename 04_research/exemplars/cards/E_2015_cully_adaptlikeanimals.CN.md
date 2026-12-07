# E｜2015｜Robots that can adapt like animals

- 作者与单位：Antoine Cully（Sorbonne Univ./UPMC, ISIR；CNRS）、Jeff Clune（Univ. of Wyoming）、Danesh Tarapore（ISIR）、Jean-Baptiste Mouret（ISIR、Inria、CNRS-Loria、Univ. de Lorraine）（p.1 脚注）。
- 出处与状态：**已正式发表**——Nature 521(7553): 503–507, 2015-05-27，DOI 10.1038/nature14422（Crossref 核到；arXiv v4 第 1 页页眉也写"For the final, post-review version, please see ... nature14422"）。arXiv 1407.3501 共 4 版（v1–v3 题为 "...like natural animals"，v4 才是 "...like animals"）。
- 篇幅与格式：我们手里的是 arXiv v4 的 **pre-submission manuscript**（审稿前稿，不是 Nature 终稿排版），共 26 页：正文约 3.3 页（p.1–4，含 4 张主图），参考文献 p.5，Methods p.6–19（含 Extended Data Fig.1–10，10 张），补充实验 p.20–25，视频说明 p.26。无主表。有源码链接（Methods，p.15）与 2 个补充视频（说明在 p.26）。
- 全文获取与本卡读法：arXiv v4 PDF（已存 `01_papers/exemplars/2015_cully_adaptlikeanimals.pdf`；文本 `.../txt/E_2015_cully_adaptlikeanimals.CN.raw.txt`，页码=该 PDF 页）。精读 p.1–4、p.6–9、p.15–16、p.20–22；略读 p.10–14（Extended Data 图与描述子定义）、p.23–25。注意：先前下载曾因临时目录撞名拿到别的论文，已更正并核对首页。
- 为什么选它：类 a/b 的"祖师爷"——把"损伤恢复"当成**试错适应**问题的 Nature 范本；我们要学的是它如何把一个工程问题包装成"像动物一样"的科学故事，以及它的实机试验统计怎么设计。

## 1. 研究点（一句话 claim）
- 事实：机器人在受损后，不靠自我诊断和预置应急方案，利用出厂前在仿真里算好的"行为-性能地图"，用不到 2 分钟的贝叶斯试错，就能找到补偿步态（abstract p.1："adapt to damage in less than two minutes, without requiring self-diagnosis or pre-specified contingency plans"）。
- 判断：claim 是一个"算法 + 数字"的双钩子：方法名（Intelligent Trial and Error）+ 一个可记的指标（< 2 min、约 8 次试验）。

## 2. 他们怎么陈述 gap、怎么引出动机
- 结构（p.1）：大背景（机器人改变制造业、搜救……）→ 具体问题（"fragility"，受损）→ 现有做法两阶段（自诊断 + 选预设应急方案）不足 → 动物是试错学习 → 现有学习算法受"维数灾难"所限 → 本文。
- 原文：
  - "Robots presently pale in comparison to natural animals in their ability to invent compensatory behaviors after an injury (Fig. 1A)." （§Intro, p.1）
  - "Such self-diagnosing robots are expensive, because self-monitoring sensors are expensive, and are difficult to design, because robot engineers cannot foresee every possible situation" （§Intro, p.1）
  - "We have robots store knowledge from previous experience in the form of a map of the behavior-performance space." （§Intro, p.1）
- gap 的证据：**文献论证 + 生物类比**，没有"现有方法失败"的预实验图；用数字量化对手："fastest algorithms constrain the search to a few behaviors (e.g. tuning only 2 parameters, requiring 5-10 minutes)... Algorithms without these limitations take several hours"（p.1，大意，引自综述 [17]）。真正的对比证据放在 Extended Data Fig.2 的"敲除变体"（p.8）。
- 判断：动机一半靠"动物能做到"的类比，让读者接受"试错"这一范式；后文反复回扣（p.3 讨论段列出 4 条与动物的平行）。

## 3. 问题形式化
- 不是 MDP/RL，而是**黑箱优化**：未知性能函数 f(x)，x 是低维"行为描述子"空间（六足机器人 6 维 = 每条腿的触地占空比 duty factor，p.2、p.6 式(1)的描述子定义在补充）；每次在实机上试一个行为 = 采一个样本。
- **故障建模**：没有故障的数学模型——这正是卖点。损伤只在实机上发生（p.4 Fig.3 图注）："C2: One leg is shortened by half. C3: One leg is unpowered. C4: One leg is missing. C5: Two legs are missing. C6: A temporary, makeshift repair to the tip of one leg."（缩短/不供电/缺一条/缺两条/临时修复；机械臂 14 种，含卡死在 45°、偏置 45°）。仿真里只模拟**未受损**机器人（Fig.4 图注 p.4：仿真用 ODE）。
- 符号表在 Methods 开头（p.6）：P（性能表）、C（控制器表）、χ（已在实机测过的描述子）、P1:t、f()、σ²_noise、k(·,·)、μt(x)、σt²(x)。

## 4. 方法结构与关键方程
- 两步（p.6 §1.1，Ext. Data Fig.1 p.7）：**① MAP-Elites 造地图**（仿真里 4000 万次迭代，约 13,000 个步态，约两周单机，p.7 图注）；**② M-BOA 适应**（实机上"选-测-更新"循环）。
- 关键式：
  1. 式(1) P(f(x)|x)=N(μ(x),σ²(x))（p.7）：高斯过程把性能函数建成带不确定度的分布。
  2. 式(2)（p.9）：标准 GP 后验均值/方差（估计器）。
  3. 式(3)（p.9）：μt(x)=P(x)+kᵀK⁻¹(P1:t−P(χ1:t))——**核心改动**：GP 只建模"仿真预测与实机的差"，把地图当先验（白话：先信仿真，再用实测纠偏）。
  4. 式(4)（p.9）：Matérn 核 ν=5/2，决定一次实测能影响多少邻近行为。
  5. 式(5)（p.15）：UCB 采集函数 x_{t+1}=argmax(μt(x)+κσt(x))，平衡探索/利用。
  6. 式(8)（p.16）停止规则：已测最佳 ≥ 0.9 × 地图中预测最大值就停。原文："when one of the tested solutions has a performance of 90% or higher of the maximum expected performance of any behavior in the map, the algorithm terminates."（p.16）
- 触发：性能明显下降时才启动适应；"The simplest way to choose that threshold is to let the user specify it."（p.16）

## 5. 理论
- **无定理、无收敛保证**（只有一句 worst case 的平凡保证：地图里所有行为测完必停，p.16）。用什么替代：①直觉（GP + 贝叶斯优化是已有工具）；②大量对照实验与 p 值；③与动物学习的类比。理论篇幅 0。
- 判断：Nature 稿不靠定理；"为什么有效"由敲除实验（p.8, p.21）回答。

## 6. 实验设计
- 研究问题：未以"we aim to answer"列出；隐含：能否恢复？多快？比现有算法快多少？各组件是否必要？换描述子/换坡度/换机器人（臂）是否仍成立？
- 基线与对照：手工三脚架步态（tripod）作参照（p.2）；Ext. Data Fig.2 的 5 个"敲除变体"——地图+随机搜索 / 地图+BO无先验 / 地图+策略梯度 / 原参数空间 BO（Lizotte 2007 类）/ 原空间策略梯度（Kohl 2004 类）（p.8）。机械臂对照：原空间传统 BO（p.20）。公平性：变体同样限制试验次数（17、150 次比较），数据汇总六个损伤条件；变体 4/5 即"最新算法"，结果为 0.04、0.02 m/s（p.21）。
- 消融结论（p.21）："After 17 trials on the robot, Intelligent Trial and Error significantly outperforms all the variants"，且地图构造（MAP-Elites）是最关键组件。
- 实机试验量（p.2）：六种条件 × 5 次重复 × 8 张独立地图（"we ran our adaptation step 5 times for each of 8 independently generated behavior-performance maps"）= 240 次；另用"身体朝向"描述子在两种损伤上再做 2×5×8 = 80 次。机械臂：14 种损伤 × 15 张独立地图 = 210 次，对照也 210 次（p.4 图注、p.20）。
- 统计量：箱线图（中位数、25/75 百分位、须线、离群点）；正文用"中位数 [5th; 95th 百分位]"，如"66 [24; 134] seconds, 8 [3; 16] trials"（p.2）；变体间用 p 值（如 p<10⁻⁶⁷，p.21；机械臂 p<10⁻²⁴，p.20）。**随机性的单位是"独立生成的地图"**（而非随机种子一词），这是该文的重复设计。
- 失败/边界：20 次试验仍未满足停止准则时取最优——240 次中只出现 2 次（p.16）；机械臂两个场景（11、12）成功率仅 60%、80%（p.20）。
- sim→real：仿真造地图，实机测；差距由 GP 在线修正，不做域随机化。实机损伤是**人手物理制造**（缩短、断电、拆腿），六足体量小、安全。
- 额外泛化：坡度 −20°~20°，仿真 3280 + 10080 次（p.21–22）；换描述子（含 63 个候选中随机取 6 个，p.2、p.10）。

## 7. 图表
- 主文 4 图 0 表：Fig.1 概念图（动物 vs 机器人损伤→试错，p.2）；Fig.2 方法示意（地图创建与适应，p.3）；Fig.3 结果（实机 6 种损伤的速度/时间/试验次数箱线图 + 机械臂，p.4）；Fig.4 一张实际地图的前后对比（p.4）。
- Extended Data 10 图（p.7–19、p.23）：算法总览、敲除变体、坡度鲁棒、描述子鲁棒、探索过程、机械臂细节、参数影响……把全部"防审稿人追问"的证据放这里。
- 判断：4 张主图分别承担"概念/机制/证据/直观"，几乎无冗余。

## 8. 论文骨架与篇幅分配（arXiv v4）
- Abstract 0.2 页；Intro（背景→gap→insight→方法）约 1.3 页；结果+六足+臂 约 1 页（含 4 图占 2 页）；讨论（动物类比）0.4 页；Methods 约 10 页（MAP-Elites、M-BOA、核、采集、硬件、参数、计算量）；补充实验 6 页（臂的 14 场景、5 变体、坡度、MAP-Elites 对比、描述子）。
- 判断：核心 <4 页、方法证据 >15 页——典型 Nature 结构：主文讲故事，细节全部后置。

## 9. 作者承认的局限与未来工作
- "if the map does not contain a behavior able to cope with the damage, the robot will not be able to adapt."（Supp. S1, p.20）
- "Automating the selection of this value, and the impact of triggering the algorithm prematurely, is an interesting question for future research"（p.16，指适应触发阈值）。
- 主文没有"局限"小节；局限藏在补充实验中。坡度过大性能下降被归因于"控制器被刻意保持简单"（p.22）。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（Nature 2015 未公开）。我的判断：审稿人会追问 ①仿真与实机差距大时地图是否失效（作者用坡度/换描述子回答）；②每次适应前性能下降如何检测（作者留给用户，p.16）；③相对"自诊断"方法的直接比较缺席（只与学习算法比）；④只测单一任务"向前走快"。

## 11. 写作上值得学的 2–4 点（判断）
1. **命名 + 类比**：Intelligent Trial and Error，把算法拆成"直觉（地图）+ 实验（试错）"，与动物对位，全文一条主线（p.3 讨论段）。
2. **数字即标题**：abstract 与结果都带"< 2 minutes""约 8 次试验"，结果句式统一为"中位数 [5th; 95th]"。
3. **把重复设计写进句子**：如"5 times for each of 8 independently generated ... maps ... 240 experiments in total"（p.2），读者一眼看到样本量。
4. **边界当作证据**：补充里主动给出失败场景与"地图里没有就适应不了"（p.20），反而提高可信度。

## 12. 核对清单（协调者抽查，页码=arXiv v4 PDF 页）
1. "Robots presently pale in comparison to natural animals in their ability to invent compensatory behaviors after an injury" — p.1。
2. "we ran our adaptation step 5 times for each of 8 independently generated behavior-performance maps" — p.2；240 次总数同页。
3. "For the four damage scenarios, the robot adapts in approximately one minute (66 [24; 134] seconds, 8 [3; 16] trials)." — p.2。
4. "this event only occurred in 2 of 240 experiments performed on the physical robot" — p.16。
5. "if the map does not contain a behavior able to cope" ... "the robot will not be able to adapt." — p.20；以及 Extended Data Fig.1 图注中的地图创建耗时 "roughly two weeks on one multi-core computer" — p.7 图注。
