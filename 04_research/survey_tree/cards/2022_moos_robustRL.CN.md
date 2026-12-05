# 2022｜Robust Reinforcement Learning: A Review of Foundations and Recent Advances
- 作者与单位：Janosch Moos, Kay Hansel, Hany Abdulsamad, Svenja Stark, Debora Clever, Jan Peters；Technical University of Darmstadt（Moos 与 Clever 也隶属 Institute for Mechatronic Systems；Clever 另属 ABB AG）。
- 出处与状态：正式发表，Machine Learning and Knowledge Extraction (MAKE) 2022, 4(1), 276–315；DOI 10.3390/make4010013；开放获取（CC BY）。
- 链接：DOI https://doi.org/10.3390/make4010013；arXiv 号未核。
- 全文获取：已读全文（TU Darmstadt 版 PDF，共 40 页；正文在 PDF 第 1–35 页，其余为作者声明和参考文献）
- 覆盖范围：通用强化学习（RL）理论综述，讲"鲁棒 RL"的基础（优化、最优控制、博弈论）和近二十年的方法；按"在 MDP 的哪个部分放扰动"分四类。不是专讲机器人，更不是专讲足式；实验例子几乎都是仿真基准（OpenAI Gym / MuJoCo）。
- 本卡读法：精读 §1（引言）、§3（四类鲁棒设计和 3.5）、§4（结论与展望）；§2（预备知识：优化、最优控制、博弈论、MARL）只略读，抓与鲁棒 RL 的关系。

> 白话背景："鲁棒"在这篇里特指：当环境参数（质量、摩擦等）有变化、有扰动时，策略依然表现好。它的做法的核心是"假想一个对手（adversary）专门捣乱，让策略在最坏情况下也不垮"。

## 1. 这篇综述怎么给方法分类
作者自己的分类（§3）：
- §3.1 Transition and Reward Robust（转移/奖励鲁棒）：对手改"状态转移函数"本身，即 MDP 动力学放进"不确定集合"；包括解决过于保守的三条路（权衡鲁棒与名义性能、非矩形不确定集、分布鲁棒）以及函数近似扩展。
- §3.2 Disturbance Robust（扰动鲁棒）：对手施加外力。
- §3.3 Action Robust（动作鲁棒）：对手篡改智能体输出的动作。
- §3.4 Observation Robust（观测鲁棒）：对手扭曲策略看到的状态。
- §3.5 与最大熵 RL、风险敏感 RL 的关系（它们在数学上与转移鲁棒等价或给出下界）。

对应我们的节点：整篇几乎都落在 M3（鲁棒/对抗 RL）；EPOpt 一条挨着 M1（模型集合随机化）；风险敏感、集成方差、证书类方法挨着 M9/M10；"在线适应更快"一句挨着 M5/L8。没有一类对应 M4、M6、M11、M12、M16、M17 等。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M3 转移鲁棒 | §3.1：把转移概率放进不确定集合，对手从中挑最坏的；矩形性（rectangularity）假设下有收敛保证。 | ① Bagnell, Ng, Schneider, Solving Uncertain Markov Decision Processes, CMU Robotics Institute 技术报告（Moos 的 [23]，链接未核）② Nilim & El Ghaoui, Robust control of Markov decision processes with uncertain transition matrices, Oper. Res. 2005；Iyengar, Robust dynamic programming, Math. Oper. Res. 2005（链接未核）③ Abdullah et al., Wasserstein robust reinforcement learning, arXiv:1907.13196, 2019（在高维 MuJoCo 机器人环境测试） | 优点：有数学保证。缺点：只对有限状态 MDP 给保证，要靠严格的矩形性假设，结果过度悲观；高维、非线性函数近似时保证多数失效（见 §3）。 |
| M3 扰动鲁棒（H∞ 思想） | §3.2：参数变化（摩擦、质量）等价为外力；对手施力，不必显式写不确定集合。 | ① Morimoto & Doya, Robust Reinforcement Learning, Advances in Neural Information Processing Systems 13, MIT Press, 2001（链接未核）② Pinto et al., Robust Adversarial Reinforcement Learning (RARL), ICML 2017（链接未核）③ Pinto et al., Supervision via Competition: Robot Adversaries for Learning Tasks, ICRA 2017（链接未核） | 优点：去掉了显式不确定集合；RARL 在含"机器人行走"的 Gym 环境里对质量、摩擦变化有效。缺点：较新的工作"只有经验、无数学保证"。 |
| M3 动作鲁棒 | §3.3：对手混入/替换动作。Tessler 提出 NR-MDP（持续噪声）与 PR-MDP（以概率 α 让对手接管，模拟突然推力）。 | ① Tessler et al., Action Robust Reinforcement Learning and Applications in Continuous Control, ICML 2019（arXiv:1901.09184）② Pan et al., Risk Averse Robust Adversarial Reinforcement Learning, arXiv:1901.08021, 2019 ③ Tan et al., Robustifying reinforcement learning agents via action space adversarial training, 2020 American Control Conference (ACC)（链接未核） | 优点：不需要事先知道不确定集合。缺点：无法处理最坏情形的扰动；Pinto 一类没有理论保证。 |
| M3 观测鲁棒 | §3.4：对手篡改策略看到的状态，策略被迫走到"意外转移"，等价于动力学变了。 | ① Pattanaik et al., Robust Deep Reinforcement Learning with Adversarial Attacks, AAMAS 2018 ② Mandlekar et al., Adversarially robust policy learning: Active construction of physically-plausible perturbations, IROS 2017 ③ Zhang et al., Robust Deep Reinforcement Learning against Adversarial Perturbations on State Observations (SA-MDP), arXiv:2003.08938, 2020 ④ Lütjens et al., Certified adversarial robustness for deep reinforcement learning (CARRL), CoRL 2019 | 优点：不用解 min-max 均衡，可直接套标准 RL；SA-MDP、CARRL 给出鲁棒性证书。缺点：Pattanaik 等没有给出与参数扰动的理论联系；固定对手训练会过拟合（Gleave）。 |
| M1（边缘） | §3.1 末尾"稍微越界"介绍 EPOpt：用一组参数不同的仿真环境（模型集合）训练，并用目标域数据逐步更新参数分布。**综述全文没有出现"domain randomization / 域随机化"这个词**。 | Rajeswaran et al., EPOpt: Learning robust neural network policies using model ensembles, arXiv:1610.01283, 2016 | 评价：在 hopper 环境上躯干质量变化范围内无性能损失；即使源域初始化很差也只要几轮就能适应目标域。 |
| M10（边缘，理论层面） | 贝叶斯后验与不确定性：URBE（Derman 等）；RARARL 用 Q 函数集成的方差当风险项。 | ① Derman et al., A Bayesian Approach to Robust Reinforcement Learning, UAI 2019（链接未核）② Pan et al.（同上） | 没有把"不确定性估计"当独立主题，也没有 OOD 检测。 |
| M9（边缘） | 风险厌恶、证书、"不在系统上真正执行危险动作"的 TD 学习。 | ① Pan et al.（RARARL）② Klima et al., Robust temporal difference learning for critical domains（会议未核）③ Lütjens et al.（CARRL） | 目标是减少灾难事件和给最小性能保证，但不是安全约束 RL、也没有安全滤波器或恢复策略。 |
| M5 / L8（边缘） | DQN-URBE：相对固定不确定集合的鲁棒方法，能"更快在线适应变化的动力学"。 | Derman et al.（同上） | 只有一句话，没有讲元学习或历史编码。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L2 | "However, to remain tractable, the strict assumption of rectangularity is required. A consequence is overly pessimistic policies." | §4.1, p34 | 要让转移鲁棒方法算得动，就得加很强的假设，结果策略过于悲观。 |
| L2 | "The worst-case analysis is prone to produce overly conservative policies that achieve only mediocre performance across all possible model parameters in exchange for increasing the worst-case performance" | §3.1, p18 | 只盯最坏情况会换来"各处都平庸"的策略，这和域随机化过于保守是同一个问题。 |
| L2 | "applying worst-case analysis to problems with only a small sim-to-real gap may lead to worse" | §3.1, p18（句末"performance."在 p19）| 如果仿真本来就准，鲁棒设计反而比普通 RL 更差。 |
| L2 | "It further is often unclear how to obtain mentioned uncertainty sets" | §3.3, p26 | 不确定集合（范围）从哪里来，通常不清楚，等价于范围靠人定。 |
| L5 | "Convergence guarantees are only given for strictly constrained frameworks" | §4.2, p35 | 理论保证只存在于限制很强的设定里（主要是转移鲁棒）。 |
| L5 | "With the extension to high dimensional problems with non-linear function approximation, these guarantees are mostly invalid." | §4.2, p35 | 换成深度网络和高维问题后，这些保证基本作废。 |
| L5 | "However, more recent contributions are only demonstrated empirically without mathematical guarantees" | §4.1, p34 | 较新的扰动鲁棒方法（Pinto 等）只有实验，没有保证。 |
| L6 | "First, no coherent baseline exists for comparing different robust RL methods. Most research is benchmarked against non-robust methods." | §4.2, p35 | 没有统一基线，大家只拿普通 RL 当对照，鲁棒方法之间无法互相比较。 |
| L6 | "the presented literature misses a consistent measure for robustness." | §4.2, p35 | 没有统一的"鲁棒程度"度量。 |
| L6 / L3 | "Recent experiments mainly center around variations of a few physical parameters of the environments. However, realistic problems are rarely restricted to variations of single parameters." | §4.2, p35 | 现有实验大多只改一两个物理参数，而真实问题是多参数同时变化。 |
| L1 | "The difference between simulation and reality is often too large to handle for the trained policy during transition." | §3, p15 | 论文自己承认：仿真—现实的差距常常大到训练好的策略无法承受（这是动机，不是方法局限）。 |
| L9 / M9（弱） | "without ever executing critical adversarial actions on the system as only the future estimate is affected by the adversary" | §3.3, p28 | Klima 的方法只让对手影响"未来价值估计"，不在系统上真正执行危险动作；这是 Moos 里最接近"避免真机试错风险"的一句。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L6 | "an important objective for future research is the development of a common baseline--including a set of benchmark tasks and evaluation of pre-existing methods." | §4.2, p35 | 建立统一基线、基准任务集，并重新评测已有方法。 |
| L6 | "Developing a metric to assess adaptability to uncertainty across large sets of system parameters and disturbances is important." | §4.2, p35 | 需要一个度量，评估策略在大量参数、扰动下的适应能力。 |
| L5 / L3 | "it remains an open research to push robust methods to realistic and complex systems." | §4.2, p35 | 如何把鲁棒方法推到真实复杂系统，仍是开放问题。 |

## 5. 与上一篇综述相比
上一篇：Ibarz et al. 2021 IJRR（How to train your robot with deep reinforcement learning: lessons we have learned）。Moos 全文没有引用 Ibarz（我在 txt 里搜过作者名和题目，没有命中），也没有讨论真机机器人 RL 的经验教训。仅凭 Moos 自己的文本，可以确认的差异只有：
- 视角不同：Moos 讲理论上怎么形式化"鲁棒"（min-max、不确定集、对手），实验几乎全是仿真基准；真机只出现在 Pinto 的两台机器人对抗抓取（§3.2, p25）和一句"sim-to-real gap"的动机（§1, p2）。
- 其余具体对比（Ibarz 的现场经验与哪些问题 Moos 没覆盖）：由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。

## 6. 对我们领域的空白说明
**Moos 自己的文本里与足式（腿式）机器人的关系**（先说结论：没有任何一处明确讲足式或轮足机器人）：
| Moos 提到的设置 | 原文位置 | 是否足式？ |
|---|---|---|
| RARL（Pinto）："including complex robot walking"，§3.2, p25 | Moos 只说"robot walking"，未说是哪种机器人，也未说是否真机 | 仿真 Gym 环境里的行走；Moos 没说是足式。 |
| EPOpt："OpenAI hopper environments"，躯干质量变化，§3.1, p23 | hopper 是仿真基准 | 只有仿真；Moos 没把它称作足式。 |
| Pattanaik 观测攻击："Cartpole or Hopper"，§3.4, p30 | 仿真基准 | 同上。 |
| Tessler / Mandlekar / Abdullah / Gleave："MuJoCo robotics" 环境，§3.3–3.4 | 仿真 | 具体机器人形态 Moos 未说。 |
- 以上全是仿真，没有任何真实足式机器人的例子；没有四足、双足、轮足、全身控制、地形、台阶、负载、摩擦变化的真机实验。
- "摩擦、质量"确实作为扰动例子出现（§3 开头 p15 "mass or friction"；§3.2 p24 把摩擦变化解释为作用在接触点的外力），这是最贴近我们领域的内容。
- "突然推力"：PR-MDP 用对手以概率接管动作来模拟 "sudden pushes"（§3.3, p27），但 Moos 把它的典型场景写成自动驾驶碰撞，不是机器人推扰恢复。

**对各节点的逐条说明**：
- M1 域随机化：全文未出现"domain randomization"一词（搜过 randomiz）。最近的是 EPOpt（§3.1, p23）。
- M2 系统辨识/执行器建模：未提及执行器模型；只有一个与之无关的"known or learned transition dynamics"假设（Lutter 的 rFIR，§3.1, p23）。
- M4 隐式适应/特权学习、M6 显式估计：未提及。
- M5 元学习：未提及；只有 DQN-URBE"更快在线适应"一句（§3.1, p23）。
- M7 真机微调：未提及；EPOpt 用目标域数据更新参数分布（p23）是仅有的相近做法。
- M8 学习+模型基控制：未提及。
- M9 安全：只在风险厌恶、证书、"安全关键领域"的动机里出现（§3.3 p28、§3.4 p30–31）；不是安全 RL 的综述。
- M10 不确定性/OOD：只一笔带过：RARARL 用 Q 函数集成方差当风险项（§3.3, p28）、Bayesian 后验（Derman, p23）；没有 OOD 检测。
- M11 跌倒恢复、M12 执行器故障/损伤：未提及；Moos 的"鲁棒"限定为参数/扰动变化（Definition 1, §1, p1），不含结构性故障。
- M13 运动先验、M14 世界模型、M15 基础模型、M16 轮足混合、M17 感知运动：未提及。
- L9 真机试错风险：只有 Klima 一句（见 §3）；L10 估计是否可信：未提及；L11 多技能整合：未提及；L12 轮足研究：未提及；L13 可解释性：未提及；L14 仿真局限：只在动机里说"a simulation rarely captures all physical aspects of the real system"（§1, p2）。

## 7. 可信度标注
- 全文已读 §1、§3、§4 和参考文献中被引用的题目；§2（预备知识）只略读，未逐条核查数学推导。
- 引文来自 txt，页码为 PDF 页（= 期刊页码 − 275）。个别含数学符号的句子我只引了纯文字部分，用 "..." 或截取避开公式。
- 代表论文的会议/arXiv 信息取自 Moos 参考文献；各论文的 arXiv/DOI 链接大多没有逐一核实，已写"链接未核"；题目与会议取自 Moos 参考文献。
- 关于"Moos 没有提到足式"的结论来自在全文搜索 legged/locomotion/quadruped/biped/humanoid/walker 等关键词均无命中，仅 "robot walking"（RARL，一处）与 hopper（两处）。
- 第 5 节只能凭 Moos 本文比较，Ibarz 一侧的内容未使用。
