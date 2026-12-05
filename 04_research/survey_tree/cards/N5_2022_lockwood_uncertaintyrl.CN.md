# 2022｜A Review of Uncertainty for Deep Reinforcement Learning
- 作者与单位：Owen Lockwood（Rensselaer Polytechnic Institute 计算机系）、Mei Si（Rensselaer Polytechnic Institute 认知科学系）。单位来自全文首页。
- 出处与状态：正式发表。Proceedings of the AAAI Conference on Artificial Intelligence and Interactive Digital Entertainment (AIIDE) 18:155–162, 2022（卷页由主编者提供，本卡未在正式版页面上核对）。arXiv 2208.09052 v1（2022-08-18）。Semantic Scholar 引用约 103（主编者提供）。
- 链接：arXiv https://arxiv.org/abs/2208.09052 ；正式版 DOI 未核。
- 全文获取：已读全文（arXiv PDF v1，共 9 页：正文 7 页 + 参考文献 2 页；pdftotext 提取，按 PDF 页码引用）。
- 覆盖范围：深度强化学习（deep RL，用神经网络做决策的试错学习）里「不确定性」的入门短综述：先区分偶然不确定性与认知不确定性，再介绍 bootstrap 集成、MC-dropout、方差网络、随机先验等估计方法，以及它们在探索和离线 RL 中的用法。出发点是游戏 AI（会议是游戏 AI 会议），实验环境是 Atari、MinAtar、MuJoCo、D4RL。不讲机器人、不讲部署时的监控与回退，也不讲足式机器人。论文没有章节编号，下文用小节标题定位。
- 本卡读法：精读 "Uncertainty in Deep Reinforcement Learning"（Aleatoric / Epistemic）、"Common Techniques"、"Bootstrapping"、"Combinations and Other Approaches"、"Discussion"；略读 RL 背景、Table 2 的 D4RL 分数。

## 1. 这篇综述怎么给方法分类
综述自己的结构（无编号）：
1. Reinforcement Learning（背景：MDP、无模型算法、离线 RL）
2. Uncertainty in Deep Reinforcement Learning：Aleatoric Uncertainty（偶然不确定性：环境本身的随机性，再多数据也消不掉）、Epistemic Uncertainty（认知不确定性：模型没学够，数据多了能减少）
3. Exploration and Uncertainty：计数法、伪计数、RND 等「隐式」不确定性
4. Addressing Uncertainty in Reinforcement Learning：Common Techniques（bootstrap 多头、MC-dropout、方差网络）→ Bootstrapping → Monte Carlo Dropout → Combinations and Other Approaches；Table 1 列 14 篇工作及各自估计的不确定性类型，Table 2 比较离线方法在 D4RL 上的分数
5. Discussion / Conclusion

对应领域 id：
- 第 2 部分 → U1（两类不确定性的区分）
- 第 3 部分 → U7（不确定性用于探索）
- 第 4 部分 → U2（集成 / bootstrap / dropout / 方差网络）；离线 RL 里「对不熟悉的状态-动作加惩罚」的一组方法 → 新建 **N5-NEW-pessimism**（悲观惩罚：把认知不确定性从价值估计里减掉，让策略不去数据没覆盖的地方）。它不属于 U3（并不检测输入是否 OOD 并报警），而是把不确定性直接用进训练目标里，所以单列。
- 主树对应：M10（不确定性 / OOD），M14（MOPO、Kalweit 等基于学习动力学模型的方法）；局限对应 L10、L10a、L3、L6。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| U1 认知 vs 偶然的区分 | 大多数方法只估认知不确定性；少数工作把两者分开估：Clements 用两组近似 MAP 参数之差估认知、用预测的协方差估偶然；Moerland 用 MC-dropout 估认知、网络多输出一个方差估偶然；Mai 用方差网络集成把两者都估出来 | Clements et al., "Estimating risk and uncertainty in deep reinforcement learning", arXiv 1905.09638, 2019；Moerland et al., "Efficient exploration with double uncertain value networks", arXiv 1711.10789, 2017；Mai, Mani, Paull, "Sample Efficient Deep Reinforcement Learning via Uncertainty Estimation", arXiv 2201.01666, 2022 [综述引用] | 仍在研究：Table 1 的 14 篇里只有 3 篇同时估两类；结果多为 MinAtar / gym 小任务上的「适度提升」 | 偶然部分靠方差输出头用最大似然训练，需要「带噪声的标签」可观测；两类的划分本身依赖问题设定（见 §3 第 1 条） |
| U2 bootstrap 集成 | 共享主干 + K 个输出头，看各头预测的方差来近似后验；后来发展成完全独立的 K 个网络、SAC 上 N 个 Q 函数（有时要 500 个） | Osband et al., "Deep exploration via bootstrapped DQN", NeurIPS 29, 2016；Peer et al., "Ensemble bootstrapping for Q-Learning", ICML 2021；An et al., "Uncertainty-based offline reinforcement learning with diversified q-ensemble", NeurIPS 34, 2021 [综述引用] | 最常用、实现简单；在 Atari、MuJoCo、D4RL 上有实证收益，但缺少对估计质量本身的检验 | 不需要环境模型；成本是多个头 / 网络；估计放在 critic（价值网络）上，不在策略上 |
| U2 MC-dropout | 推理时保留 dropout 反复采样，用方差估认知不确定性；比 bootstrap 少见，因为每次采样要跑完整网络 | Gal & Ghahramani, "Dropout as a bayesian approximation", ICML 2016；Wu et al., "Uncertainty weighted actor-critic for offline reinforcement learning", arXiv 2105.08140, 2021；Hiraoka et al., "Dropout Q-Functions for Doubly Efficient Reinforcement Learning", ICLR 2022 [综述引用] | 有竞争力但不常用；综述引 Osband 2018 指出 MC-dropout 不一定是好的后验估计 | 推理时多次前向，计算开销大 |
| U2 随机先验 | 给每个 bootstrap 头加一个固定不训练的随机「先验网络」，让不确定性不完全由数据决定 | Osband, Aslanides, Cassirer, "Randomized prior functions for deep reinforcement learning", NeurIPS 31, 2018 [综述引用] | 当时在 Montezuma's Revenge 上达到 SOTA；被综述视为对 dropout 与计数法缺陷的修补 | 需要 K 个先验网络；先验尺度要调 |
| U7 不确定性用于探索 | 计数 / 伪计数、RND 等把「访问少」当作「认知不确定性高」，作为内在奖励引导探索；Mavor-Parker 用偶然不确定性避开「噪声电视」陷阱 | Bellemare et al., "Unifying count-based exploration and intrinsic motivation", NeurIPS 29, 2016；Burda et al., "Exploration by random network distillation", arXiv 1810.12894, 2018；Mavor-Parker et al., "How to Stay Curious while avoiding Noisy TVs using Aleatoric Uncertainty Estimation", ICML 2022 [综述引用] | 探索研究很活跃；综述称两者关系"often implicit" | 计数法假设「状态密度与真实不确定性相关」，综述明确指出这一假设会失效 |
| N5-NEW-pessimism 悲观惩罚（离线 RL） | 用集成的标准差惩罚奖励或 Q 值，使策略远离数据没覆盖的区域；EDAC 还主动拉大 OOD 数据上 Q 函数的方差 | Yu et al., *MOPO: Model-based offline policy optimization*, NeurIPS 33, 2020；Bai et al., "Pessimistic Bootstrapping for Uncertainty-Driven Offline Reinforcement Learning", ICLR 2022；Ghasemipour, Gu, Nachum, "Why So Pessimistic? Estimating Uncertainties for Offline RL through Ensembles, and Why Their Independence Matters", arXiv 2205.13703, 2022 [综述引用] | 离线 RL 中最成熟的一支：综述称不确定性方法"hold the current state of the art performance for offline reinforcement learning"（引言，p.1） | 需要固定的离线数据集；MOPO 需要学习的动力学模型集成 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（小节, PDF 页） | 白话解释 |
|---|---|---|---|
| U1, L10a | "It is important to acknowledge that the division of these uncertainties are not absolute but represent helpful context dependent heuristics" | Uncertainty in Deep RL, p.2 | 「认知」和「偶然」的划分不是绝对的，只是依情境而定的经验划分。换一种状态表示，同一份不确定性可能从一类变成另一类。 |
| U1, L10 | "This highlights the challenges of reducing epistemic uncertainty, which is not always trivially reducible through more data or training." | Epistemic Uncertainty, p.3 | 认知不确定性理论上「可以减少」，但实际不一定靠多训练就能降下来（例如 Q 值高估、灾难性遗忘）。 |
| U2, L10a | "First, they show that MC-dropout (and the distribution it generates) is not always a good estimate of the posterior." | Combinations and Other Approaches, p.6 | MC-dropout 给出的「不确定性」不一定反映真实的不确定程度，可能该不确定时不报警。 |
| U3, U7, L10a | "they can be a very poor proxy for uncertainty for cases in which state density does not correlate with the true uncertainty." | Combinations and Other Approaches, p.6 | 计数法把「见得少」等同于「不确定」；若「见得多」的地方其实也没学会，或「见得少」的地方其实很简单，这个代理量就会失灵。 |
| U3 | "the quality of this approximation is dependent on the density model's task relevance" | Exploration and Uncertainty, p.4 | 用密度模型近似不确定性，效果取决于这个密度模型关注的特征是否和任务相关，这是「只看输入是否少见」的局限。 |
| U2 | "most approaches to uncertainty estimation in deep RL focus on the critic (which is also the policy in the case of DQN variants)." | Discussion, p.7 | 现有方法几乎都只给价值网络估不确定性，而不是直接给真正出动作的策略网络估。 |
| U2, L6 | "the relative quality of the estimates from bootstrapped heads and full MC Dropout remains an important but under explored area." | Discussion, p.7 | bootstrap 多头与 MC-dropout 哪个估得更准，还没有人系统比过。 |
| N5-NEW-pessimism | "figuring out the optimal way to incorporate and learn from this uncertainty remains very much an open problem." | Bootstrapping, p.5 | 估出不确定性之后怎么用（减到 Q 上？加权损失？），没有公认的最好做法。 |
| L10, L6 | "Further empirical insight is needed into the relative performance of different uncertainty quantification methods" | Discussion, p.7 | 不同方法之间缺少公平的实证比较。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L10, L6 | "It is also important to quantify how good the uncertainty estimates are. Seeing how close the estimates are to true values would enable better comparisons of methods." | Discussion, p.7 | 要直接检验不确定性估计本身准不准（和真实值比），而不只看最终得分有没有提高。这正是「校准」问题。 |
| L6 | "These also speak to the need to develop environments that enable the testing and evaluation of uncertainty estimation." | Discussion, p.7 | 需要专门用来检验不确定性估计的测试环境。 |
| U2 | "This does not preclude uncertainty considerations for the actor (and this is likely the directions of many future works in uncertainty estimating RL)" | Discussion, p.7 | 给策略网络（actor）本身估不确定性，可能是未来方向。 |
| U7 | "More work formalizing and experimenting with the relationship between epistemic uncertainty and common exploration strategies could also be beneficial." | Discussion, p.7 | 把认知不确定性与常见探索策略的关系形式化。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数：全文 「legged」 0 次、「quadruped」 0 次、「walking」 0 次、「hexapod」 0 次、「locomotion」 0 次；「robot」 2 次（均为参考文献中的会议名 Conference on Robot Learning）。唯一与运动有关的是 Table 2 的 D4RL 仿真任务名 HalfCheetah、Hopper、Walker2D（各 4 次，pdftotext -layout 版），只作为离线 RL 分数出现。全文没有 fault、actuator、calibrat、fallback 等词。
- 可借鉴点 1（分开估两类不确定性）：Clements / Moerland / Mai 的做法是认知部分用集成或 dropout 的分歧、偶然部分用网络额外输出的方差头 → 解决「这里不确定是因为没学过，还是因为本来就随机」的区分，综述指出只看总不确定性会在纯随机区域白白浪费探索 → 搬到学习型足式的前提：估计器（如适应潜变量或参数估计网络）要能输出方差头，并有集成或 dropout；还要承认综述 p.2 所说「划分依情境而定」，两类信号可能互相混淆 → 对应 L10、L10a。
- 可借鉴点 2（随机先验防止集成「一致地错」）：Osband 2018 给每个集成成员加固定随机先验，使「没有数据的地方」各成员不会因为共享训练过程而收敛到同一个答案 → 解决「分歧不升高、模型却在平滑地解释错误数据」的问题（综述原意是 dropout 与计数法不是好的后验估计） → 前提：多个成员 + 先验尺度要调；综述只在 Atari 价值函数上展示 → 对应 L10a 自信地估错。
- 可借鉴点 3（把不确定性放到出动作 / 估计的那个网络上）：综述指出现有方法几乎都在 critic 上估计，部署时 critic 通常不用 → 前提：在策略或估计器上做集成 / dropout，并承担推理开销（综述 Discussion 指出 MC-dropout 每个样本要跑完整网络） → 对应 L10。
- 可借鉴点 4（悲观惩罚）：MOPO / PBRL / EDAC 把集成分歧从奖励或 Q 中减去，让策略在训练时就避开数据没覆盖的区域 → 解决 OOD 时价值高估、做出冒险动作的问题 → 前提：离线数据集或学习的动力学模型集成，且分歧确实随 OOD 升高（可借鉴点 2 的前提） → 对应 L3、L5。
- 可借鉴点 5（先检验不确定性本身准不准）：综述的未来方向要求"Seeing how close the estimates are to true values"，并要有专门环境 → 前提：仿真中能拿到真值（如真实参数、真实回报）来对比估计的不确定性 → 对应 L6、L10。
- 本综述没有的内容（空白）：没有输入层 OOD 检测器（U3 只以「计数法代理量」的形式出现），没有系统级 / 闭环后果的 OOD（U4），没有运行时监控与回退（U5），没有数据闭环（U6）；不涉及机器人部署、执行器故障、安全保证（L5、L9）。

## 7. 可信度标注
- 所有引文来自 arXiv v1 PDF 的 pdftotext 输出（raw 版 R_A_2208.09052.txt，双栏阅读顺序；已与 -layout 版对照页码）。页码按换页符计数：p.1 引言，p.2 两类不确定性定义，p.3 偶然 / 认知小节，p.4 Table 1 与 Common Techniques，p.5 Table 2 与 Bootstrapping 后半，p.6 MC-Dropout 与 Combinations，p.7 Discussion 与 Conclusion，p.8–9 参考文献。
- 正式出版信息（AIIDE 18:155–162）与引用数来自主编者的任务说明，本卡未独立核对；arXiv 首页的版权行写的是 AAAI 2022。
- PDF 中的数学符号（γ、θ、π 等）在提取时丢失，故引文全部避开公式。
- 本综述篇幅短（正文约 7 页）、以游戏 / 离线 RL 为主，评价多为作者概括，Table 2 的分数取自各原论文，非统一复现。它适合作为 U1/U2 的入门概念来源，不适合作为机器人部署时不确定性可靠性的证据来源。
