# 2020｜A survey on policy search algorithms for learning robot controllers in a handful of trials
- 作者与单位：Konstantinos Chatzilygeroudis、Vassilis Vassiliades、Freek Stulp、Sylvain Calinon、Jean-Baptiste Mouret。首页脚注列出的单位：Inria / CNRS / Université de Lorraine / LORIA（法国南锡）；Research Centre on Interactive Media, Smart Systems and Emerging Technologies（塞浦路斯尼科西亚）；German Aerospace Center (DLR) 机器人与机电研究所（德国 Wessling）；Idiap Research Institute（瑞士 Martigny）。脚注符号在文本提取中丢失，无法逐一对应作者与单位。致谢写明经费来自 ERC 项目 "ResiBots"（p.17）。
- 出处与状态：正式发表。IEEE Transactions on Robotics 36(2):328–347, 2020，DOI 10.1109/TRO.2019.2958211（卷期页与 DOI 来自任务说明，PDF 首页只写 "IEEE TRANSACTIONS ON ROBOTICS. PREPRINT VERSION."）。本卡读的是 arXiv 1807.02303 v5（2019-12-04），即 T-RO 版的预印本。Semantic Scholar 被引约 175 次（任务说明给出）。
- 链接：arXiv https://arxiv.org/abs/1807.02303 ；正式版 https://doi.org/10.1109/TRO.2019.2958211
- 全文获取：已读全文（arXiv PDF v5，共 21 页，正文到 p.17，p.17–21 为参考文献）
- 覆盖范围：专讲"只用十几次试验、几分钟交互"就让机器人学会或适应控制器的策略搜索方法（作者称为 micro-data RL，微数据强化学习）。两条主线：用先验（策略结构、参数、动力学、期望回报）和学代理模型（期望回报模型 = 贝叶斯优化；动力学模型 = 模型基策略搜索）。损伤恢复（damaged robot）是它反复使用的应用场景之一，但不是专门的损伤恢复综述；不讲 MPC/规划本身，不讲大规模深度 RL。
- 本卡读法：精读 §I、§IV-B（IT&E、MLEI、安全感知 BO）、§V-B（动力学先验、GP-MI、自建模）、§VI-B/C（可迁移性方法、sim-to-real 与元学习）、§VII 全部、§VIII；略读 §III（策略表示）、§IV-A 的采集函数公式、§V-A 的长时预测推导。

## 1. 这篇综述怎么给方法分类
- §III 策略参数/结构上的先验：手工设计策略、函数逼近器、轨迹型策略（DMP，动态运动基元）、学习控制器、学习策略表示、分层/符号策略、用示教初始化。
- §IV 学"期望回报"的模型：§IV-A 贝叶斯优化（BO，用高斯过程 GP 估计"这组参数能得多少分"，再挑下一组最值得试的参数）；§IV-B 带先验的 BO（IT&E、仿真学核函数、多信息源 MF-ES、多先验选择 MLEI、安全感知的 sIT&E 与 SafeOpt）。
- §V 学"动力学"的模型：§V-A 模型基策略搜索（PILCO、Black-DROPS 等）；§V-B 动力学先验（用仿真器当 GP 的均值函数，GP-MI、VGMI、自建模）。
- §VI 其他：引导策略搜索 GPS、可迁移性方法（transferability / T-resilience）、sim-to-real 与元学习。
- §VII 挑战：可扩展性、先验、泛化与鲁棒性、与规划/MPC 的关系、计算时间；§VIII 给出 5 条"准则"。
- 对应领域族：§III → R5（+主树 M13 示教/先验）；§IV-A → R5、R3；§IV-B 的 IT&E、MLEI → R3；sIT&E / SafeOpt → R3 + N4 的 S2 安全探索（主树 M9）；§V → R5（主树 M14）；§V-B 的 GP-MI、VGMI → R5 + 主树 M2（模型辨识）；自建模（Bongard）→ R4；§VI-B 可迁移性 → R3/R4（主树 M2、L1）；§VI-C → 主树 M1、M5。R1（运动学冗余）、R6（硬件冗余）、R7（机械臂 FDI）、R8（韧性定义）均不在本综述范围内。

## 2. 方法族与代表论文
（[综述引用] = 论文取自本综述正文或参考文献表；标题照参考文献表抄写。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| R3 试错学习 + 行为库（IT&E） | 先用 MAP-Elites（质量-多样性算法）在完好机器人的仿真里生成约 15000 个高性能策略，存进低维"行为图"（6 维，原策略空间 36 维）；受损后用 BO 在这张图里找最好的策略，图里存的分数作 GP 的先验均值。原文："This algorithm allowed a 6-legged walking robot to adapt to several damage conditions (e.g., a missing or a shortened leg) in less than 2 minutes (less than a dozen of trials), whereas it used a simulator of the intact robot to generate the prior."（§IV-B, p.8） | Cully, Clune, Tarapore, Mouret, *Robots that can adapt like animals*, Nature 521:503–507, 2015（链接未核）；Chatzilygeroudis, Vassiliades, Mouret, *Reset-free Trial-and-Error Learning for Robot Damage Recovery*, Robot. Auton. Syst. 100:236–250, 2018（链接未核） | 已有实机六足演示；§VIII 把 IT&E 列为"高自由度、低维策略空间且有仿真先验"时的首选；但 §VII-C 指出只在平地、直行这类单一任务上验证 | 需要完好机器人的仿真器；需要低维行为描述子和低维策略空间；行为库要离线大量计算；在线仍需十来次真机试验 |
| R3 多先验选择（MLEI） | 新采集函数 MLEI：在多个候选先验之间，按"先验对已观测数据的似然 × 期望提升"挑选；在仿真和实体六足的损伤恢复中优于随机试验和手选先验 | Pautrat, Chatzilygeroudis, Mouret, *Bayesian Optimization with Automatic Prior Selection for Data-Efficient Direct Policy Search*, ICRA 2018（链接未核） | 研究阶段，一篇会议论文 | 需要事先准备一组先验（例如不同损伤假设下的行为库）；仍需少量真机试验来算似然 |
| R3 + 安全探索（主树 M9；N4 S2） | sIT&E：MAP-Elites 同时存性能和安全估计，再用约束 BO 搜索补偿行为；SafeOpt：只在安全区内探索，需要一个初始安全控制器。原文："Their algorithm, sIT&E, allowed a simulated damaged iCub to crawl again safely."（§IV-B, p.9） | Papaspyros, Chatzilygeroudis, Vassiliades, Mouret, *Safety-Aware Robot Damage Recovery Using Constrained Bayesian Optimization and Simulated Priors*, NIPS BO workshop 2016（链接未核）；Berkenkamp, Schoellig, Krause, *Safe Controller Optimization for Quadrotors with Gaussian Processes*, ICRA 2016（链接未核） | sIT&E 只有仿真（iCub 爬行）；SafeOpt 有四旋翼实机 | 安全指标要能在仿真里给每个行为打分；SafeOpt 需要已知安全的初始控制器 |
| R5 模型基策略搜索 + 动力学先验（主树 M14、M2） | 用 GP 学动力学，把仿真器当均值函数、只学残差；GP-MI 同时调仿真器的物理参数（模型辨识）和非参数残差，"即使先验有误导也能学好"；在受损实体六足（48 维状态、18 维动作）上 1 分钟内找到步态，优于 IT&E | Chatzilygeroudis, Mouret, *Using Parameterized BlackBox Priors to Scale Up Model-Based Policy Search for Robotics*, ICRA 2018；Chatzilygeroudis et al., *Black-Box Data-efficient Policy Search for Robotics*, IROS 2017；Deisenroth, Rasmussen, *PILCO: A model-based and data-efficient approach to policy search*, ICML 2011（均链接未核） | 作者称最省数据（Message 3）；但计算极慢：GP-MI 在 16 核机上算 24 小时只做了 26 回合的 pendubot | 需要带可调参数的仿真器；GP 随数据量平方增长；状态维度高时数据需求指数增长（§VII-A） |
| R4 自建模 | 机器人先做动作、生成 15 个候选自模型、主动选最有信息量的动作；约 15 轮后选最准的模型再做策略搜索；四足机器人 20 回合内可控，受损后重跑自建模即可适应 | Bongard, Zykov, Lipson, *Resilient machines through continuous self-modeling*, Science 314:1118–1121, 2006（链接未核） | 早期代表工作，实机四足 | 候选模型族要预先设计；适应靠重新建模，需额外试验 |
| R3/R4 可迁移性方法（主树 M2、L1） | 学一个"仿真对这个策略准不准"的分类器，只在仿真可信的策略里搜索；T-resilience 让六足在一条腿受损时、不更新仿真器、25 次试验学会走 | Koos, Mouret, Doncieux, *The transferability approach: Crossing the reality gap in evolutionary robotics*, IEEE Trans. Evol. Comput. 17:122–145, 2013；Koos, Cully, Mouret, *Fast damage recovery in robotics with the t-resilience algorithm*, IJRR 32:1700–1723, 2013（均链接未核） | 实机四足、六足均有演示 | 只能找到"仿真和现实表现相近"的策略，例如静态步态 |
| 主树 M1、M5（sim-to-real、元学习） | 域随机化/动力学随机化得到鲁棒策略，但本身没有在线适应；元学习学"如何快速适应"；Clavera 等用 MAML 训练动力学先验 + MPC 控制六足小机器人应对负载、地形变化 | Chebotar et al., *Closing the Sim-to-Real Loop: Adapting Simulation Randomization with Real World Experience*, ICRA 2018；Clavera et al., *Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning*, ICLR 2019（均链接未核） | 作者认为与在线适应结合才有效（Message 4） | 元训练仍需大量交互：Clavera 一例 "still required 30 minutes of interaction time for the meta-training process"（§VI-C, p.14） |
| 主树 M8（学习 + 模型基控制） | 用 BO 调 QP 全身控制器的路点/切换时间，让 iCub 搬重物时保持平衡（§IV-B）；§VII-C 建议把学习和闭环全身控制器结合以获得内在鲁棒性 | Lober et al.（参考文献 [86]，题目未抄，链接未核） | 一两个实例 | 需要可用的模型基控制器 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| R3；主树 L3、L6 | "IT&E [15] focused on a repertoire of forward walking gaits for a hexapod robot on flat ground, rather than on various surfaces (e.g., incline surface or stairs) or various directions [80]" | §VII-C, p.15 | IT&E 的行为库只覆盖平地直行，没在斜坡、楼梯或其他方向上验证，泛化未知。 |
| 主树 L6、L4 | "assessing the robustness or the generalization abilities of a policy typically requires a significant additional interaction time." | §VII-C, p.15 | 想证明一个少样本学到的策略鲁棒，就得在很多条件下再试，真机时间成倍增加，所以多数论文没测。 |
| R3、R5；主树 L4 | "BO scales badly with respect to the dimensionality of the policy space because modeling the objective function (i.e., the expected return) becomes exponentially harder when the dimension increases [71]." | §IV-A, p.7 | 贝叶斯优化只适合几维到十几维的策略参数；神经网络策略那样的高维参数它搜不动。 |
| R5；主树 L14 | "Most of the current microdata approaches are unable to learn with such complex robots." | §VII-A, p.14 | 大多数少样本方法只在倒立摆、简单机械臂上成功，搬到上百维状态的人形机器人还不行。 |
| R3、R5；主树 L10a | "While priors can bootstrap policy search, they can also be misleading when a new task is encountered." | §VII-B, p.15 | 先验（例如完好机器人的仿真）能加速学习，但遇到新情况（例如没想到的损伤）时可能误导，相当于"自信地估错"。 |
| R3/R4；主树 L1 | "the main drawback is that it can only find policies that perform similarly in simulation and in reality (e.g., static gaits versus highly dynamic gaits)." | §VI-B, p.13 | 可迁移性方法只能挑仿真可信的保守动作，动态步态就被排除了。 |
| 主树 M1、L8 | "these approaches do not provide any online adaptation capabilities; this basically means that if for some reason the policy does not generalize to the real world instance, the robot cannot improve its performance." | §VI-C, p.13 | 只靠域随机化训练出的鲁棒策略，部署后若不适用，机器人自己没法变好。 |
| R5；主树 L14 | "Black-DROPS with GP-MI required 24 hours on a modern 16-core computer for 26 episodes of the pendubot task [17]" | §VII-E, p.16 | 省了真机时间，却花了大量计算时间，离实时在线适应还远。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| R3；主树 L10a、L15 | "an important research avenue is to design policy search algorithms that can not only incorporate well-chosen priors, but also ignore those that are irrelevant for the current task [17]. Following this line of thought, a promising idea is to design algorithms that actively select among a variety of priors [16]." | §VII-B, p.15 | 算法要能判断"这个先验现在还靠不靠谱"，并在多个先验之间主动挑选。 |
| 主树 L10 | "Every estimate (or model) should come with a measure of its uncertainty" | §VIII 准则 4, p.17 | 数据少时任何模型都不可能处处准确，必须带不确定性一起推理。 |
| 主树 M5、M1 | "If needed, use expensive algorithms before the mission: since we mostly care about online adaptation, we can have access to time and resources before the mission" | §VIII 准则 5, p.17 | 把贵的计算（例如生成行为库、元训练）放在部署前做，在线只做轻量适应。 |
| R3；主树 M12 | "can practically run in real-time because the prior is pre-computed offline." | §VII-E, p.16 | IT&E 和鲁棒策略之所以能实时运行，是因为先验离线算好了。 |
| 主树 L3、L10 | "It is also conceivable to learn models of the generalization abilities [169], although it has, to our knowledge, never been tested with real robots." | §VII-C, p.15 | 可以学一个模型预测"这个行为会不会过拟合"，再放进约束 BO；尚无实机验证。 |
| R5；主树 L4 | "future work should focus on either scaling model-based policy search algorithms so that they can learn in high-dimensional state spaces, or scaling direct policy search algorithms so that they can use higher-dimensional policies." | §VII-A, p.14 | 两条路：让模型基方法能处理高维状态，或让直接策略搜索能处理高维策略。 |

补充一条关于"为什么要几分钟内适应"的原文（§I, p.1），说明作者心目中的场景就是损伤："if a humanoid robot falls, damages its knee, and needs to learn how to limp: in most cases, adaptation has to occur in a few minutes or within a dozen trials to be of any use."

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **离线行为库 + 在线贝叶斯优化挑行为（IT&E）**：原领域做法 → 在完好机器人的仿真里离线生成一大张多样化的行为库，受损后用 BO 以库中分数为先验、十来次真机试验找能用的行为。解决什么 → 不需要先诊断"坏了哪里"，直接按真实表现挑行为，适合未知或复合损伤。搬到学习型足式的前提 → 需要离线算好的行为库（QD 预算约 2000 万次评估，见附录）；需要低维行为描述子（例如步态参数或策略的指令/潜变量空间）；需要几次真机试验，每次试验后要能回到起点或做到免复位（本综述正文没讨论复位，只在 §VII-C 引用了 reset-free 工作 [80]）；需要能在机上测量的回报（如前进速度）。可能对应 → M11F 故障下恢复、L15 复合故障、L10a（绕开诊断）。
- **多先验选择（MLEI）**：原领域做法 → 准备多个候选先验，按"先验对已观测试验的似然"加权选。解决什么 → 先验错了还会自信地往错方向搜的问题。前提 → 离线准备多个故障假设下的先验；少量真机试验来计算似然。可能对应 → L10a 自信地估错、L15。
- **参数化仿真器 + 残差模型（GP-MI）**：原领域做法 → 仿真器参数（如连杆长度）当可辨识量，GP 学剩余误差，在两者之间自动平衡；先验误导时仍能学好。前提 → 仿真器里要有能表示故障的可调参数（如某关节力矩比例）；计算量大（pendubot 也要 24 小时）；GP 在高维状态下数据需求指数增长。可能对应 → M2、M14、M12，L10a。
- **安全约束的试错（sIT&E、SafeOpt）**：原领域做法 → 行为库同时存安全估计，在线用约束 BO 只试"估计安全"的行为；SafeOpt 从一个已知安全的控制器出发只在安全区扩展。解决什么 → 真机试错时摔坏硬件。前提 → 安全指标能在仿真里给每个行为打分；需要一个已知安全的初始控制器；sIT&E 只有仿真验证。可能对应 → L9 真机试错风险、L5。
- **可迁移性分类器**：原领域做法 → 学一个分类器判断"仿真对这个行为准不准"，只在可信区域搜索，T-resilience 让受损六足 25 次试验内恢复行走、不更新仿真器。前提 → 需要若干真机试验来标注可迁移性；只能得到偏保守的动作。可能对应 → L1、L10。
- 对足式机器人的提及情况（统计 S_ 文本）：正文 p.1–17 中 "walking" 出现于 p.1、8、10、11、12、13、15、16；"hexapod" 3 次（p.9、12、15）；"quadruped" 正文见 p.7、13；"6-legged / six-legged" 3 次（p.8、13、14）；"locomotion" 正文见 p.7、14；"wheel" 只在参考文献 p.20 出现 1 次。全文总计：legged 7、quadruped 4、walking 12、hexapod 3、locomotion 10（部分在参考文献）。足式例子以六足损伤恢复为主，没有轮足；也没有大规模深度 RL 训练出的足式策略。

## 7. 可信度标注
- 所有引文来自 arXiv v5 的 pdftotext 输出（S_ 版式文本与 R_ 原始顺序文本互相对照），页码为 PDF 页。正式 T-RO 版的卷期页、DOI 与被引数来自任务说明，未在 PDF 内核对。
- 代表论文均取自本综述参考文献表，arXiv/DOI 链接均未核。
- 本综述作者团队就是 IT&E、Black-DROPS、GP-MI、reset-free 等方法的作者（Mouret 组），对这些方法的评价有"自家方法"的倾向，例如 "outperformed IT&E that excels in this setting" 这类比较也来自同组论文。
- "reset-free / 免复位" 在正文没有专门讨论（关键词只命中参考文献 [80]、[135]），本卡对复位前提的说法是根据方法流程（每次试验要评估回报）推断的，属于我们的判断。

### 附：QD 综述的相关原文
来源：Chatzilygeroudis, Cully, Vassiliades, Mouret, *Quality-Diversity Optimization: a novel branch of stochastic optimization*，书章预印本（arXiv 2012.04322 v2，2020-12-17；首页写明将收入 Springer 文集 "Black Box Optimization, Machine Learning and No-Free Lunch Theorems"）。只摘录与损伤恢复和 QD 局限有关的 3 条：

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| R3；主树 M12 | "behavioral repertoires that enable robots to adapt to damage in a matter of minutes [17, 74], perform complex tasks [23], or even adapt to damage while completing their tasks [10]" | §2（介绍 MAP-Elites 应用处）, p.2 | QD 生成的行为库已用于几分钟内的损伤适应，以及边做任务边适应。 |
| R3；主树 L4、L14 | "MAP-Elites is typically given a budget of 20 million evaluations to find about 15,000 effective gaits for a 6-legged robot, with 36 parameters that define the gait [10, 17]." | §5.1, p.6 | 行为库要离线评估约 2000 万次，只在快速仿真里可行。 |
| R3；主树 L10 | "a noisy BD measure might place a solution in a wrong cell (or region of the BD space), while a noisy fitness value might over-estimate the quality of the solution and lead to its undeserved preservation in the collection." | §5.5, p.10 | 评估有噪声时，行为会被放错格子或被高估分数，行为库本身就可能不可信；重复评估能缓解但很费数据。 |
