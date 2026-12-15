# raw_S4：同一动机（组合爆炸 / 训练效率）在腿式容错之外的领域（检索员 S4，2026-12-14）

范围、规矩见 `00_main.CN.md` §1–2。本文件只记事实；"阅读程度"= FULL TEXT 表示我下载了 PDF 全文（pdftotext）并在正文里 grep/通读了相关章节；摘录均从下载的文本复制，pdftotext 产生的乱码字符（如 `璟`、`�`）已按原文意思还原为连字符/破折号，未改词。
标签含义：M1 = 故障/配置组合爆炸；M2 = 同等训练量下效率更高、一个模块学到的被其他模块复用；"方法" = 参数共享的逐肢/逐智能体网络（我们的 P1）；"问题" = 多执行器突然失效（P2）。
每张卡的 URL 均为 `https://arxiv.org/abs/<id>`（PDF 在 `/pdf/<id>`），除非另注。

---

## 0. 速览表（按"与 M1/M2 的关系"分组；详情见下面各卡）

| 组 | 论文 | M1（组合数爆炸被点名） | M2（样本效率/复用） | 方法=逐肢共享 | 问题=执行器失效 |
|---|---|---|---|---|---|
| 形态/模块 | Whitman 2105.10049 | 是（设计数"combinatorial exponential explosion"） | 是（同类模块共享，10 倍少数据，仅动力学模型实验） | 是（"all legs on a hexapod share the same network parameters"） | 否 |
| 形态/模块 | MetaMorph 2203.11931 | 是（"exponentially large number of possible robot morphologies"） | 是（"5× sample-efficient" vs 每形态独立 MLP） | 部分（Transformer，按肢 token） | 否 |
| 形态/模块 | SMP 2007.04976 | 否（讲泛化，未点名数量爆炸） | 部分（"exploit modularity and reuse advantages both at training and execution"） | 是（每个执行器一个相同模块） | 否 |
| 形态/模块 | Kurin 2010.01856 | 否 | 是（多任务"data efficiency"，AMORPHEUS 样本效率） | 部分 | 否 |
| 对称/等变 | SGMA 2502.01521 | 部分（"wide range of ... joint failures"，未数组合） | 是（对称增广少交互；含关节失效） | 否（增广，不是共享网络） | 是（单关节失效，左前腿↔对侧增广） |
| 对称/等变 | Su 2403.17320 | 否 | 是（严格等变策略样本效率最高） | 否 | 否 |
| 对称/等变 | Mittal 2403.04359 | 否 | 是（"faster convergence"） | 否 | 否 |
| 对称/等变 | MDP-HN 2006.16908 | 否 | 是（"converge faster"，缩小解空间） | 否 | 否 |
| 对称/等变 | Wang SO(2) 2203.04439 | 否 | 是（"substantial improvement in sample efficiency"） | 否 | 否 |
| 对称/等变 | Yu&Lee 2502.20500（四旋翼） | 否 | 是（一个构型学到的动作经对称自动推广到其他构型） | 否 | 否（正常动力学） |
| 置换/实体 | HPN 2203.05285 | 是（状态空间随智能体数指数增长） | 是（"low sample efficiency"→置换不变/等变模块） | 部分（同实体共享模块） | 否 |
| 置换/实体 | Zhou 2203.05960 | 部分（"curse of dimensionality"、组合目标） | 是（"reusing shared skills ... enhancing learning efficiency"，更少数据） | 否（Deep Sets/自注意力） | 否 |
| MARL 共享 | Gupta 2017 | 否 | 是（"trained more efficiently using parameter sharing"） | 是 | 否 |
| MARL 共享 | SePS 2102.07475 | 否 | 是（"sample efficient"、"shared latent representations can significantly decrease learning requirements"） | 是 | 否 |
| MARL 共享 | Terry 2005.13625 | 否 | 弱（"computationally efficient"） | 是 | 否 |
| MARL 失效 | Fiscko 2304.12458 | 是（"2^N realizations ... untenable"，智能体掉线） | 部分（用一个"robust MDP"代替 2^N 次评估） | 否 | 是（智能体掉线，MDP 层面） |
| MARL 失效 | Zhao 2309.14792 | 否 | 否 | 部分（执行器级别拆成多智能体） | 是（智能体失效，真机 1 个） |
| MARL 失效 | MARTA 2508.08800 / AACFT 2412.00534 | 否 | 否 | 否 | 是（智能体失灵，对抗/注意力） |
| 操作臂失效 | DEFT 2602.02895 | 是（"scales combinatorially with the robot's degrees of freedom"） | 否 | 否（扩散模型+失效编码） | 是（任意关节组合，任务） |
| 操作臂失效 | CAPABLE 2610.11971 | 是（"fault space ... too large to cover during training"） | 部分（共享编码器 → 未见关节迁移；"parameter-matched" 对比） | 是（一个时序编码器共享 7 个关节） | 是（单关节锁死） |
| 失效-多关节 | Joint-Health-Aware 2610.41348 | 否（枚举掩码，未点名爆炸） | 否 | 否（共享 MLP 仅用于历史编码） | 是（Go2 最多 8 个关节） |

**最强的 M1 先例（非腿式容错）**：Whitman 2105.10049、MetaMorph 2203.11931（形态组合数）、HPN 2203.05285（智能体数→状态空间）、Fiscko 2304.12458（智能体掉线 2^N）、DEFT 2602.02895 与 CAPABLE 2610.11971（失效组合/故障空间）。
**最强的 M2 先例**：SGMA 2502.01521（对称增广 + 关节失效 + 少交互）、MetaMorph（5×）、SePS（共享更省样本）、Gupta 2017（共享用全体智能体经验训练）、Zhou 2203.05960、等变系列。
**M1/M2 与执行器/智能体失效同时出现、且答案是"共享/对称/模块化"的**：本次检索中只有 CAPABLE（共享编码器，单关节，机械臂，冻结 VLA）与 SGMA（对称增广，单关节失效，腿式）两篇；DEFT 点名组合爆炸但答案不是共享。均为检索范围内的发现，非穷尽结论。

---

## 1. MARL 参数共享：为什么有用

### 1.1 Gupta, Egorov, Kochenderfer — Cooperative Multi-Agent Control Using Deep Reinforcement Learning
- 标识：无 arXiv 号；AAMAS 2017 Workshops，LNCS vol. 10642，DOI 10.1007/978-3-319-71682-4_5（来自检索结果的出版信息，未在 Springer 页打开全文）；我打开的是作者 workshop 版 PDF：https://ala2017.cs.universityofgalway.ie/papers/ALA2017_Gupta.pdf　年份 2017。
- 领域：合作多智能体控制（连续/离散动作，数百智能体）。
- 方法：把 TRPO/DQN/DDPG 推广到合作多智能体；"PS-TRPO"：所有智能体共用一个策略网络（观测里含智能体编号），去中心化执行。
- 动机（Intro）原文："using a decentralized parameter sharing neural network policy with an appropriate training protocol and choice of reward function leads to emergent cooperative behavior without explicit communication between agents."
- 参数共享的理由（§4.3 Parameter Sharing）原文："If the agents are homogeneous, their policies may be trained more efficiently using parameter sharing." / "This allows the policy to be trained with the experiences of all agents simultaneously. However, it still allows different behavior between agents because each agent receives different observations, which includes their respective index."
- 挑战原文（Abstract）："Using deep reinforcement learning with a curriculum learning scheme, our approach can solve problems that were previously considered intractable by most multi-agent reinforcement learning algorithms."
- 组合增长：未见。样本效率：只有上面的"trained more efficiently"一句，未见同预算对比"共享 vs 不共享"的数字（我只读了 §4.3 和摘要/引言，未逐段读实验）。
- 证据：四个合作任务上评估 PS-TRPO；文中称"scales to ... hundreds of agents"。
- 阅读程度：FULL TEXT（workshop 版，grep 相关段）。
- 标签：M1 否（无组合说法）；M2 是（§4.3 "trained more efficiently"；"experiences of all agents simultaneously"）；方法 是（共享 + 智能体编号 + 局部观测）；问题 否。

### 1.2 Terry et al. — Revisiting Parameter Sharing in Multi-Agent Deep Reinforcement Learning
- arXiv:2005.13625 (v8, 2023-10-31)；https://arxiv.org/abs/2005.13625；出处：arXiv（正式刊出未在文本中核实）；2020/2023。
- 领域：MARL 理论。
- 方法：形式化 "agent indication"（在观测里加智能体指示），证明可收敛到最优；用 padding 扩展到观测/动作空间异构。
- 动机（Abstract）原文："Parameter sharing, where each agent independently learns a policy with fully shared parameters between all policies, is a popular baseline method for multi-agent deep reinforcement learning. Unfortunately, since all agents share the same policy network, they cannot learn different policies or tasks."
- 动机（§2.3）原文："Parameter sharing is important to reduce the computational cost of separate policy or action-value function for multiple agents and hence commonly used with CTDE methods."；"However, these methods do not scale well with the increasing number of agents. In a practical scenario methods like parameter sharing are computationally efficient."（§2.4）
- 挑战原文（§1）："Because parameter sharing has only one policy network or function, it is easy to assume that it can only handle agents with identical behavior in the environment, which is a significant limitation."
- 组合增长：未见（grep combinator/exponential 无命中）。样本效率：未见定量说法；只有"computationally efficient"。
- 证据：理论证明 + 图像观测下多种 agent indication 的超参扫描；无"同预算对比"。
- 阅读程度：FULL TEXT。
- 标签：M1 否；M2 弱（仅"computational cost"）；方法 是（共享参数+智能体指示，等价于我们的 P1 形式）；问题 否。

### 1.3 Christianos, Papoudakis, Rahman, Albrecht — Scaling MARL with Selective Parameter Sharing (SePS)
- arXiv:2102.07475；https://arxiv.org/abs/2102.07475；ICML 2021（PMLR 139，PDF 页脚）。
- 领域：MARL 可扩展性。
- 方法：用轨迹编码+聚类把智能体分组，组内共享参数。
- 动机（Abstract）原文："Sharing parameters in multi-agent deep reinforcement learning has played an essential role in allowing algorithms to scale to a large number of agents. Parameter sharing between agents significantly decreases the number of trainable parameters, shortening training times to tractable levels, and has been linked to more efficient learning."
- 挑战原文（Abstract）："However, having all agents share the same parameters can also have a detrimental effect on learning."（Intro）"naive parameter sharing can decrease training time, but we show that it can be detrimental to final convergence in many environments"；"agents tend to forget information needed by others when updating the parameters with their own objectives, actively interfering with other agents' learning."
- 样本效率原文（Intro）："agents belonging to the same group have to learn similar policies and therefore shared latent representations can significantly decrease learning requirements (i.e. there is no need for each cook to learn separately how to chop ingredients)."；"SePS is more sample efficient and executes considerably faster than not sharing parameters."（Abstract）"Our approach combines the increased sample efficiency of parameter sharing with the representational capacity of multiple independent networks".
- 组合增长：只有"scale to many agents"，未见组合数量说法。
- 证据：对比 不共享 / 全共享 / 加编号 / SePS，报告训练速度与收敛回报；最多 200 个智能体。
- 阅读程度：FULL TEXT（摘要、引言、结论读过；实验曲线未逐图核对）。
- 标签：M1 否；M2 是（"no need for each cook to learn separately how to chop ingredients"，与 M2"一条腿学到的其余腿直接可用"同构）；方法 是；问题 否。注意：该文同时给出共享的负面证据（异质智能体时全共享有害）。

### 1.4 Fu et al. — Revisiting Some Common Practices in Cooperative MARL
- arXiv:2206.07505；https://arxiv.org/abs/2206.07505；ICML 2022（出处未在文本中核实，arXiv v2 2022-08）。
- 方法/内容：论证价值分解与参数共享在多模态奖励地形下会出问题；个体策略的 PG 可证明收敛。
- 原文（Abstract）："A typical MARL algorithm of this fashion decomposes a centralized Q-function into local Q-networks with parameters shared across agents. Such an algorithmic paradigm enables centralized training and decentralized execution (CTDE) and leads to efficient learning in practice."；"we revisit these two principles and show that in certain scenarios, e.g., environments with a highly multi-modal reward landscape, value decomposition, and parameter sharing can be problematic and lead to undesired outcomes."
- 组合增长：§背景有"the dimension of joint action space ... grows exponentially w.r.t. agent number n"（作为价值分解动机，不是共享动机）。
- 阅读程度：FULL TEXT（grep + 摘要）。
- 标签：M1 否（联合动作空间指数增长只用来引出价值分解）；M2 部分（"leads to efficient learning in practice"，随后提出反例）；方法 是（讨论的对象）；问题 否。

### 1.5 Li et al. — Empirical Study on Robustness and Resilience in Cooperative MARL
- arXiv:2510.11824（v2 2025-10-23）；https://arxiv.org/abs/2510.11824；检索结果称 NeurIPS 2025（正文中未核实）。
- 内容：82,620 次实验，4 个环境，13 种不确定性，15 个超参。
- 原文（findings 第 5 条）："Parameter sharing does not improve overall performance. Although parameter sharing is highlighted by MAPPO as a key technique for its success [3], our findings show that it often reduces cooperation, robustness, and resilience (t(161) = 7.01, p < .001, paired t-test)."；"While parameter sharing improves sample efficiency, it hinders the learning of agent-specific features ... Additionally, parameter sharing assumes that all agents follow the same policy, making the shared policy more vulnerable to attacks when other agents are impacted by uncertainties."
- 事实：该文的"agent scope"不确定性指对单个/全部智能体施加扰动（观测/动作噪声等），不是执行器断电；"MPE, SMAC and Multi-Agent Mujoco"上"improvements from parameter sharing are limited to SMAC tasks"。
- 阅读程度：FULL TEXT（grep 到的段落；161k 字符，未通读）。
- 标签：M1 否；M2 部分（同时承认"improves sample efficiency"，并给出对鲁棒性的负面证据）；方法 是（评估对象）；问题 部分（智能体级扰动，非失效）。

---

## 2. MARL / 多机器人里的智能体失效

### 2.1 Fiscko, Kar, Sinopoli — Model-Free Learning and Optimal Policy Design in Multi-Agent MDPs Under Probabilistic Agent Dropout
- arXiv:2304.12458（v2 2024-09-22）；https://arxiv.org/abs/2304.12458；eess.SY；arXiv 预印本。
- 领域：多智能体 MDP，智能体掉线。
- 方法：在"转移独立+奖励可分"结构下，掉线后的期望系统可用一个"robust MDP"表示，用掉线前的样本做重要性采样评估；不用神经网络共享。
- 动机/挑战原文（Abstract）："this 'robust MDP' eliminates the need to evaluate all 2^N realizations of the system, where N denotes the number of agents."
- 组合增长原文（Intro）："A naive approach would estimate a policy's value for each system realization and then take the expectation; however, N agents leads to 2^N system realizations with values needing estimation. As each estimate needs a dataset of trajectories for IS, this approach quickly becomes untenable."；（相关工作）"it scales poorly in terms of the data required to find acceptable policies for all possible combinations of dropped agents. For a set of N agents, there are 2^N possible realizations of W ; therefore to fully solve the post-dropout system, the solution algorithm must be run 2^N times."
- 样本效率：以"一个 MDP 的样本代替 2^N 个"的方式出现，不是网络共享。
- 证据：理论（指数置信界）+ 数值例子。
- 阅读程度：FULL TEXT（grep 到的段落与摘要；未通读证明）。
- 标签：M1 是（明确点名"all possible combinations of dropped agents ... 2^N ... untenable"）；M2 部分；方法 否（不是共享网络；是结构假设下的值函数/重要性采样）；问题 是（智能体掉线；掉线发生在部署后，训练用掉线前数据）。

### 2.2 Zhao et al. — Exploiting Local Observations for Robust Robot Learning（原 "Less is More"）
- arXiv:2309.14792（v4 2025-07-31）；https://arxiv.org/abs/2309.14792；cs.RO；预印本。
- 领域：机器人（移动机械臂；MA-MuJoCo 等基准）。
- 方法：把一个机器人拆成多个智能体（如底盘+机械臂），比较 集中式单智能体全观测 / 去中心化全观测 / 去中心化局部观测；证明在全观测、因子化策略、共享奖励下 SARL 与 MARL 策略梯度等价。
- 动机原文（Abstract）："we show that in certain tasks, decentralized MARL can achieve performance comparable to centralized methods while exhibiting greater resilience to perturbations and agent failures."（Intro）"modeling a complex robot system as a collection of multiple agents and applying multi-agent reinforcement learning with local observations to learn decentralized controllers can not only achieve performance comparable to that of centralized controllers with full observations, but also enhance the robustness of the system against perturbations and agent failures."
- 等价命题原文（Remark 1）："This proposition establishes that under full observability, factorized policies, and shared rewards, SARL and MARL are mathematically equivalent in terms of their policy gradient updates. Therefore, the fundamental distinction between these two frameworks lies in their observability settings."
- 失效实验原文（Fig. 6 caption）："if one of the agents fails to move, as the manipulator in (b), the decentralized MARL approach that uses global observations for all agents fails. Finally, (c) shows that convergence is only accomplished with the partially observable MARL."
- 失效设置：三条件——正常；操作臂智能体失效；操作臂失效+初始位置扰动（两智能体系统中 1 个失效）。
- 组合增长/样本效率：grep 未见相关说法。
- 阅读程度：FULL TEXT（摘要、引言、命题 1、实验与图注；证明未读）。
- 标签：M1 否；M2 否；方法 部分（把机器人拆成多个智能体；是否参数共享、是否每个智能体看全局观测：该文的对比里"去中心化全观测"这一配置存在，但共享情形我没逐条核实）；问题 部分（智能体失效，但只有 2 智能体、1 个失效）。事实记录：该文的"全观测去中心化 MARL"在其失效实验中失败。

### 2.3 Mguni et al. — MARTA（Fault Tolerant Multi-Agent Learning with Adversarial Budget Constraints / Learning Robust Multi-Agent Policies via Selective Adversarial Fault Induction）
- arXiv:2508.08800（标题 v1/v2 不同）；https://arxiv.org/abs/2508.08800；预印本。
- 方法：切换器-对手机制在关键状态下让某智能体失灵，带失灵预算；底层 QMIX/VDN 等。
- 原文：（§2）"we study a setup with a budget constraint on the number of malfunctions Switcher can inflict."；评测环境 Traffic Junction、LBF、MPE、SMAC。
- 组合增长：grep 未命中 combinator/exponential；共享：仅用"same backbone"一类说法。
- 阅读程度：FULL TEXT（grep 与相关段，98k 字符未通读）。
- 标签：M1 否；M2 否；方法 否；问题 部分（智能体失灵，对抗式训练）。

### 2.4 Shi et al. — Towards Fault Tolerance in Multi-Agent Reinforcement Learning (AACFT)
- arXiv:2412.00534；https://arxiv.org/abs/2412.00534；预印本。
- 原文（Abstract）："Agent faults pose a significant threat to the performance of multi-agent reinforcement learning (MARL) algorithms, introducing two key challenges. First, agents often struggle to extract critical information from the chaotic state space created by unexpected faults. Second, transitions recorded before and after faults in the replay buffer affect training unevenly, leading to a sample imbalance problem."；"Experimental results demonstrate the effectiveness of our method in handling various types of faults, faults occurring in any agent, and faults arising at random times."
- 参数共享仅在实现里出现（"All critics are updated together ... due to parameter sharing"），不是动机。组合增长：未见。
- 阅读程度：FULL TEXT（摘要+grep）。
- 标签：M1 否；M2 否；方法 部分（critic 共享参数，注意力）；问题 部分（智能体故障，随机时刻、任意智能体）。

---

## 3. 失效控制：操作臂/多旋翼/模块化机器人（点名失效组合爆炸的）

### 3.1 DEFT — Moving On, Even When You're Broken (Briscoe-Martinez et al.)
- arXiv:2602.02895（v2 2026-03-11）；https://arxiv.org/abs/2602.02895；cs.RO；预印本。
- 领域：7 自由度机械臂，致动失效（关节范围/速度受限/锁死）。
- 方法：扩散模型生成轨迹，条件是关节级失效编码（4N 维向量）+ 任务约束；数据由 RRT/微分 IK 混合生成。不共享、不模块化。
- 挑战原文（§I）："since degradation can evolve over time [9] and the failure state is not known a priori, the space of failure modes is effectively unbounded. Moreover, each joint can fail independently in multiple ways, and this complexity scales combinatorially with the robot's degrees of freedom, making reliable performance across failures hard to engineer."
- 相关工作原文（§II）："Other works adapt control laws to handle specific joint failures [18], [19], [20], but are often limited in generality, scale poorly with the combinatorial space of failure types, and rely heavily on manual modeling."
- 答案：条件化生成模型；"we posit that each failure mode can be interpreted as a new embodiment"。
- 证据：数千种失效条件；未见失效条件的 ID/OOD 成功率接近（"Near-parity between ID and OOD success"）；无"同预算共享 vs 非共享"。
- 阅读程度：FULL TEXT。
- 标签：M1 是（"scales combinatorially with the robot's degrees of freedom"）；M2 否；方法 否；问题 是（任意关节组合失效，机械臂，任务层）。

### 3.2 CAPABLE (Khoshnazar et al.)
- arXiv:2610.11971（2026-10-08）；https://arxiv.org/abs/2610.11971；cs.RO；预印本。
- 领域：机械臂（Franka，LIBERO，冻结 OpenVLA-OFT）。
- 方法：一个时序编码器共享给 7 个关节，读取各关节"指令-响应历史"，结合实时雅可比列和跨关节注意力，输出"剩余能力"表示，条件化残差 SAC。
- 挑战原文（§I）："Moreover, the fault space--spanning the affected joint, failure type, and severity--is too large to cover during training, requiring recovery to generalize to previously unseen actuator failures."
- 共享的理由原文（§I）："Because capability is represented consistently across all joints, an estimator learned from failures of one joint can transfer to another."；"The shared map recognizes common command-response signatures across actuators rather than learning a separate encoder per joint"；（§II-D）"We share a module across actuators of one body to generalize over which actuator has failed"；"Because the encoder weights are shared, a command-response pattern learned on one joint can be recognized on any other joint, including one whose failure was never observed during training."
- 与共享文献的关系（§II-D 原文）："Sharing one module across the parts of a body is a well-established route to morphology-agnostic control. NerveNet propagates messages over the kinematic graph [41], shared modular policies apply a single policy to every limb [42], and transformer variants attend over limb tokens [43], [44]. That literature shares modules across morphologies to generalize over bodies."
- 样本效率：用 off-policy SAC "for sample-efficient residual policy learning"，那是算法选择，不是共享的理由。
- 证据：留一执行器测试；"success on an actuator excluded from fault training rises from 24.8% to 59.3%"（摘要）；与"parameter-matched Global-history SAC"对比；ablation：每关节独立编码器 45.8% vs 共享 59.3%；实机每次试验 "one persistent lock"。
- 失效数量：训练/测试均为单关节锁死（本文实验只有 1 个关节同时失效）；未见同时多关节。
- 阅读程度：FULL TEXT（摘要、引言、相关工作、方法、消融、结论读过；全部实验表未逐项核对）。
- 标签：M1 是（"fault space ... is too large to cover during training"，答案是共享编码器 + 留一泛化）；M2 部分（对未见执行器的零样本迁移，同预算与参数量匹配的非共享编码器对比；非"同训练量更好的学习曲线"）；方法 部分（逐关节共享编码器 + 跨关节注意力，非"共享策略"）；问题 是（执行器失效，但单关节）。

### 3.3 Joint-Health-Aware RL (Zhang, Wang, Zuo)
- arXiv:2610.41348（2026-10-30）；https://arxiv.org/abs/2610.41348；cs.RO；预印本。
- 方法：连续逐关节"健康度"向量 + HealthNet 估计 + 条件化策略；Walker、Go2、Cassie、Panda。HealthNet 用共享 MLP 编码历史，不是逐肢共享策略。
- 评估设置原文："Degradation masks with d = 1–8 degraded joints are evaluated using a fixed sampling grid: 48 one-joint degradation conditions and 256 conditions for each d = 2, . . . , 8, giving 1,840 health conditions per Go2 task."；"for each d, all joint masks are enumerated ... yielding 392 health conditions per manipulation task."
- 比较：同训练预算/网络大小/算法的"degradation-trained no-health"基线（§实验原文："uses the same degradation distribution, action degradation mechanism, optimizer, network size, reinforcement learning algorithm, and training budget as the proposed method"）。
- 组合增长：grep 未见点名。
- 阅读程度：FULL TEXT（grep 与摘要、实验设置）。
- 标签：M1 否；M2 否；方法 否；问题 是（Go2 最多 8 个关节同时退化，含"完全禁用"0.0）。

### 3.4 Whitman, Travers, Choset — Learning Modular Robot Control Policies
- arXiv:2105.10049（v2 2021-11-10）；https://arxiv.org/abs/2105.10049；cs.RO；出处：arXiv 预印本（期刊刊出信息未在文本中核实）。
- 领域：模块化可重构机器人（轮腿、六足、四足等设计）。
- 方法：设计图 → 策略图；每个节点一个 GNN 节点网络，"modules of the same type share knowledge via shared parameters (e.g., all legs on a hexapod share the same network parameters)"；多设计联合训练，基于模型的 RL（MBRL）。
- 动机原文（Abstract）："One could craft a policy from scratch for each new design, but such an approach is not scalable, especially given the large number of designs that can be generated from even a small set of modules. Instead, we create a modular policy framework ... and use just one training process to create a policy that controls a wide variety of designs."
- 组合增长原文（§1）："Even with a small set of modules, there is a combinatorial exponential explosion in the number of specialized robot designs that can be generated from that set (Chen 1994; Yim 1995; Seo et al. 2019). Each of these many designs needs a control policy to coordinate motion among its constituent modules."
- 共享/样本效率原文（§3 方法）："Each module type has the same parameters regardless of the design in which they are used, so the number of learned parameters scales with the number of module types, and not with the number of designs or number of total modules."；（Fig. 6）"The graph neural network (GNN) has a lower validation error than a multi-layer perceptron (MLP) with similar capacity and depth. It also is more data-efficient, achieving comparable validation error with 10 times less data."；（§6.1）"shared weights between modules of the same type helps prevent over-fitting in low-data regime ... Data from multiple modules of the same type contribute to the parameters of the corresponding graph node."
- 注意：10 倍少数据是动力学模型的验证误差实验（MLP vs GNN，同容量），不是策略学习曲线；策略层面的"同训练量对比"是否有，我未逐节核对（§5.8 有与"MLP weight sharing"的对比）。
- 与所有腿共享的同位性：文中同时强调"a leg should function differently when used as a front or rear limb"（§1）——即位置/角色靠上下文区分。
- 证据：12 个训练设计，泛化到更大的测试设计集（无额外学习）；实机。
- 阅读程度：FULL TEXT（grep 到的各段；未通读全文）。
- 标签：M1 是（"combinatorial exponential explosion in the number of specialized robot designs"；同类模块共享作为答案）；M2 是（同类模块数据汇聚 → "10 times less data"，仅动力学模型层面）；方法 是（逐类型共享网络，"all legs on a hexapod share the same network parameters"）；问题 否（设计组合，不是失效）。

### 3.5 MetaMorph — Learning Universal Controllers with Transformers (Gupta, Fan, Ganguli, Fei-Fei)
- arXiv:2203.11931；https://arxiv.org/abs/2203.11931；ICLR 2022（PDF 页眉）。
- 方法：Transformer，输入是每个模块（肢）的 token，形态作为条件；在 UNIMAL 设计空间训练一个通用控制器。
- 动机原文（Abstract）："However, given the exponentially large number of possible robot morphologies, training a controller for each new design is impractical."（§1）"this approach is not suitable for modular design spaces containing exponentially many robot morphologies. Indeed, Gupta et al. (2021) estimates that the UNIMAL design space contains more than 10^18 robots. Hence, learning a separate policy for each robot is infeasible. However, the modular nature of the design space implies that while each robot morphology is unique, it is still constructed from the same set of modules and potentially shares subgraphs of the kinematic tree with other morphologies."
- 样本效率原文（Abstract）："We further demonstrate that our pre-trained policy can be used for sample-efficient transfer to completely new robot morphologies and tasks."；（§实验）"MetaMorph is significantly more sample-efficient (5×) than training independent MLPs (5 × 10^6 iterations per robot)."
- 证据：100 个形态，三个环境；MetaMorph 与每形态 MLP 基线同回报（VT 略低）；GNN 基线低 2–3 倍。
- 阅读程度：FULL TEXT（摘要、引言、结果段；其余未读）。
- 标签：M1 是（"exponentially large number of possible robot morphologies"，原文）；M2 是（"5×"，对比的是"每形态独立训练"而非"同一机器人不同网络结构"）；方法 部分（按肢 token 共享的 Transformer，整机输出）；问题 否（形态泛化，不是失效）。

### 3.6 Huang, Mordatch, Pathak — One Policy to Control Them All: Shared Modular Policies (SMP)
- arXiv:2007.04976；https://arxiv.org/abs/2007.04976；出处：arXiv 预印本版本（会议刊出未在文本中核实）。
- 方法：一个模块网络在每个执行器处实例化，局部感知 + 邻居消息传递；对多个形态联合训练，零样本到未见形态。
- 动机原文（§1）："current RL policies are typically centralized and holistic objects that jointly output controls for all of the agent's actuators. A centralized and holistic artificial neural network policy misses an opportunity to exploit modularity and reuse advantages both at training and execution."；"At the evolutionary level, modularity allows sensorimotor design motifs to only be developed once and reused across the organism's body"。
- 挑战原文（§1）："This is a very hard task, as training a controller for only one of these morphologies is by itself a challenging task".
- 组合增长：grep 无命中；样本效率：除"reuse advantages ... at training"外，grep 无量化的同预算对比（我只读了引言与 §5 开头）。
- 证据：与"标准多任务 RL"对比；未见形态零样本。
- 阅读程度：FULL TEXT（引言与实验入口；未通读）。
- 标签：M1 否；M2 部分（"modularity and reuse advantages both at training and execution"，无定量）；方法 是（相同模块逐执行器共享，局部观测+消息）；问题 否。

### 3.7 Kurin et al. — My Body Is a Cage (AMORPHEUS)
- arXiv:2010.01856；https://arxiv.org/abs/2010.01856；ICLR 2021（PDF 页眉）。
- 原文（Abstract）："Multitask Reinforcement Learning is a promising way to obtain models with better performance, generalisation, data efficiency, and robustness."；（§1）"AMORPHEUS substantially outperforms GNN-based alternatives with fixed message-passing schemes in terms of sample efficiency and final performance."
- 组合增长：grep 无相关（"combinatorial"仅出现在组合优化引用里）。
- 阅读程度：FULL TEXT（摘要、引言）。
- 标签：M1 否；M2 部分（比较的是消息传递方案之间的样本效率）；方法 部分（Transformer 按肢）；问题 否。

### 3.8 Pathak et al. — Learning to Control Self-Assembling Morphologies
- arXiv:1902.05546；https://arxiv.org/abs/1902.05546；NeurIPS 2019（未在文本中核实）。
- 只核对了引言：所有肢体 "common policy network with shared parameters, i.e., a modular policy"，强调泛化到测试时环境与形态变化；未见组合/样本效率摘录。
- 阅读程度：ABSTRACT + 引言（grep）。
- 标签：M1 否（未查到）；M2 否（未查到）；方法 是（逐肢共享）；问题 否。

### 3.9 其它失效/多旋翼论文（已打开，没有 M1/M2 说法）
- Chen et al. 2503.02649 "Learning-Based Passive Fault-Tolerant Control of a Quadrotor with Rotor Failure"（FULL TEXT）：Abstract："capable of handling arbitrary single-rotor failures ... without requiring any rotor fault information or controller switching"；grep 无组合/共享动机；M1 否 M2 否 问题 是（单旋翼）。
- Habib et al. 2509.07707（DP+DDPG，单螺旋桨失效；结论把"two rotors"列为 future work）：M1 否 M2 否。
- Kim et al. 2505.08223（Transformer 在线适应，损失有效性故障）：摘要级（grep 无命中）M1 否 M2 否。
- Pham et al. 2409.14435（Franka，单个关节永久/间歇失效，POMDP）：FULL TEXT grep 无组合/共享说法；M1 否 M2 否 问题 是（单关节）。
- Verma et al. 1910.01240（DA-PPO，单策略 + LSTM 诊断，六足/四足损伤）：原文"In our experiments, we have limited the number of damages that can occur simultaneously to two and have taken the assumption that only one damage can occur on a limb at a time. The number of damage classes can thus be calculated as the sum of no damage case, single damage cases and multiple damage cases"；"Our work can also be easily scaled to a larger number of damage classes."；未称组合爆炸为挑战。M1 部分（计数类别，未称为挑战）M2 否 方法 否 问题 是（最多同时 2 处）。FULL TEXT（grep）。
- Rehberg et al. 2602.15533（RA-L 2026，多旋翼跨构型知识迁移）：Abstract："our initialization scheme saves on average up to 73.5% of environment interactions (compared to training a policy from scratch) across diverse quadrotor and hexarotor designs"；做法是库内相似策略初始化，不是共享/对称；非失效。M1 否 M2 是（跨构型复用的样本节省）方法 否 问题 否。FULL TEXT（摘要）。

---

## 4. 组合/置换/实体泛化

### 4.1 Hao et al. — Breaking the Curse of Dimensionality in Multiagent State Space: A Unified Agent Permutation Framework（ICLR 2023 题名 "Boosting MARL via Permutation Invariant and Permutation Equivariant Networks"）
- arXiv:2203.05285（v2 2022-10-19）；https://arxiv.org/abs/2203.05285；ICLR 2023（来自检索结果；打开的是 arXiv v2）。
- 方法：DPN/HPN：同一实体用同一输入模块（置换不变输入）、同一实体对应同一输出模块（置换等变输出），超网络生成模块权重。
- 动机原文（Abstract）："The state space in Multiagent Reinforcement Learning (MARL) grows exponentially with the agent number. Such a curse of dimensionality results in poor scalability and low sample efficiency, inhibiting MARL for decades. To break this curse, we propose a unified agent permutation framework that exploits the permutation invariance (PI) and permutation equivariance (PE) inductive biases to reduce the multiagent state space."
- 组合增长原文（§3 Concatenation）："As each entity's feature space size is |X|, the size of the joint feature space after concatenating will grow exponentially to |X|^m, thus these methods suffer sample i[nefficiency]"（该行末尾在文本中被换行截断，需回原 PDF 确认完整句）。
- 证据：SMAC、GRF、MPE；"HPN-QMIX surpasses the fine-tuned QMIX by a large margin and achieves 100% test win rates in almost all scenarios"。
- 阅读程度：FULL TEXT（摘要、引言、方法片段、SMAC 结果）。
- 标签：M1 是（组合/指数增长的是状态空间，非故障数；论证结构与 M1 同型："grows exponentially ... poor scalability and low sample efficiency"）；M2 是（"low sample efficiency"，答案是不变/等变 + 模块共享）；方法 部分（同实体共享模块，全局输入）；问题 否。

### 4.2 Zhou, Kumar, Finn, Rajeswaran — Policy Architectures for Compositional Generalization in Control
- arXiv:2203.05960；https://arxiv.org/abs/2203.05960；出处：arXiv 2022；检索结果称 RLJ 2024（未在打开的文本中核实）。
- 方法：实体分解 MDP（EFMDP）；Deep Sets / 自注意力策略。
- 动机原文（Abstract）："current approaches struggle to learn and generalize as task complexity increases, such as variations in number of environment entities or compositions of goals."；"these architectures achieve significantly higher success rates with less data."
- 原文（§1）："we can immediately recognize that the task is a composition of 32 sub-goals ... This understanding of compositional structure can allow us to focus on one object at a time, dramatically reducing the size of effective state space and help combat the cur[se of dimensionality]"（该行被换行截断）；"it can enable reusing shared skills like pick-and-place, enhancing learning efficiency."
- 证据（§5）："Once there is more than one entity, however, the Deep Set and Self Attention policies learn faster than the MLP. In harder environments like 3-Push or N-Switch + N-Push, only the Deep Set and Self Attention policies achieve non-trivial success rate".
- 阅读程度：FULL TEXT（摘要、引言、结果段）。
- 标签：M1 部分（任务/实体组合；"curse of dimensionality"）；M2 是（"learn faster than the MLP"，"reusing shared skills"）；方法 部分（对实体共享的置换不变聚合）；问题 否。

### 4.3 Tang & Ha — The Sensory Neuron as a Transformer: Permutation-Invariant Neural Networks for RL
- arXiv:2109.02869；https://arxiv.org/abs/2109.02869；出处：arXiv（NeurIPS 2021 未在文本中核实）。
- 原文（Abstract）："we build systems that feed each sensory input from the environment into distinct, but identical neural networks, each with no fixed relationship with one another. ... the system can still perform its task even if the ordering of its inputs is randomly permuted several times during an episode."；（Intro）"Permutation invariant systems ... leads to policies that are more robust and generalizes better to unseen situations."
- 动机：鲁棒性/泛化，未见"组合数量"或"样本效率"说法（grep 无命中）。
- 阅读程度：FULL TEXT（摘要、引言、grep）。
- 标签：M1 否；M2 否；方法 部分（逐输入相同网络 + 注意力聚合）；问题 否。

### 4.4 其它置换/多智能体论文（只读摘要或 grep）
- An et al. 2402.18345（置换不变网络解决多实体机器人问题，轮腿四足）：Abstract："Existing multi-agent control strategies face scalability limitations, struggling to handle arbitrary numbers of entities."；M1 否 M2 否 问题 否。FULL TEXT（摘要、grep）。
- Hüttenrauch et al. 1807.06613（JMLR 2019，群系统均值嵌入）：Abstract："concatenation scales poorly to swarm systems with a large number of homogeneous agents as it does not exploit the fundamental properties inherent to these systems: (i) the agents in the swarm are interchangeable and (ii) the exact number of agents in the swarm is irrelevant."；"Only by exploiting the system's inherent homogeneity we can escape the curse of dimensionality."；列举挑战"Changing size of the available information set, either due to addition or removal of agents"。M1 部分（观测维度的维数灾难，非故障）；M2 部分；问题 部分（智能体数量变化，非失效）。FULL TEXT（摘要、grep）。

---

## 5. 对称/等变：动机与增益大小

### 5.1 SGMA — Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning (Bao, Li, As, Krause, Hutter)
- arXiv:2502.01521（v4 2026-03-24）；https://arxiv.org/abs/2502.01521；cs.LG；预印本（版本很新）。
- 领域：ANYmal D 四足 + Unitree G1 人形，Isaac Lab；含实机四足。
- 方法：用机器人/任务的镜像对称生成增广经验（观测与动作按变换 g 同时变换），并把变换推广到策略的 RNN 记忆；单个策略。训练时只与"直接任务"交互，"增广任务"由对称变换生成。
- 动机原文（Abstract）："Training reinforcement learning (RL) policies for legged locomotion often requires extensive environment interactions, which are costly and time-consuming."
- 挑战原文（§I）："prevailing approaches still rely on exposing the agent to a wide range of explicitly randomized task variations--such as altered payloads, terrain properties, or joint failures--so that it can learn robust behaviors [8]. This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries and other structures of the robot and task."
- 失效相关原文（§III）："a quadruped robot with a failed left-front knee joint has a symmetric counterpart where the right-front knee fails, and the corresponding locomotion strategy can be obtained by reflecting the trajectory across the sagittal plane [9]."
- 实验设置（Table I）：ANYmal 关节失效：直接任务 = "Failure of a left front leg joint (HAA, HFE, or KFE)"，增广任务 = "Failures in other leg joints"；G1：直接 = 左髋关节（pitch/roll/yaw）失效，增广 = 右髋关节失效。Fig. 1："a condition not explicitly encountered during training"。
- 样本效率原文（§结果）："SGMA demonstrates markedly faster convergence, achieving stable performance substantially earlier than RandMemory, which requires considerably more training iterations to achieve comparable returns."（RandMemory = 把全部任务变体都暴露给训练的基线）
- 组合增长：未见"组合数量"表述；失效是"单个关节"，且只有一个关节失效。
- 阅读程度：FULL TEXT（摘要、引言、方法、Table I、主要结论段；其余图未逐项核对）。
- 标签：M1 部分（"wide range of ... joint failures"，只说变体多，未说组合爆炸）；M2 是（"avoid redundant interactions"、"markedly faster convergence ... than RandMemory"，同预算对比的基线是全暴露+记忆）；方法 否（数据增广+RNN，不是逐腿共享网络；左右腿的"共享"体现在经验层面）；问题 是（腿式四足的关节失效，但单关节；失效并非突然发生的 1–4 个组合，需核对）。

### 5.2 Su et al. — Leveraging Symmetry in RL-based Legged Locomotion Control
- arXiv:2403.17320（v3 2025-03）；https://arxiv.org/abs/2403.17320；IROS 2024（PDF 页眉）。
- 原文（Abstract）："We find that the strictly equivariant policy consistently outperforms other methods in sample efficiency and task performance in simulation."；（§实验）"PPOeqic shows consistent improvements in sample efficiency, notably with fewer samples in early stage of training."；"PPOaug achieves higher training returns but similar sample efficiency across three out of four tasks compared to vanilla PPO baseline."
- 动机原文（Abstract）："model-free reinforcement learning ... faces exploration difficulty without information about the robot's morphology. The under-exploration of multiple modalities with symmetric states leads to behaviors that are often unnatural and sub-optimal."
- 组合增长：无。阅读程度：FULL TEXT（摘要+结果段）。
- 标签：M1 否；M2 是；方法 否（等变网络，整机）；问题 否。

### 5.3 Mittal et al. — Symmetry Considerations for Learning Task Symmetric Robot Policies
- arXiv:2403.04359；https://arxiv.org/abs/2403.04359；ICRA 2024（由 SGMA 参考文献列表核实）。
- 原文（Abstract）："we show that the corresponding approach achieves faster convergence and improves the learned behaviors in various challenging robotic tasks, from climbing boxes with a quadruped to dexterous manipulation."
- 阅读程度：FULL TEXT（摘要+结论）。标签：M1 否；M2 是（"faster convergence"）；方法 否；问题 否。

### 5.4 van der Pol et al. — MDP Homomorphic Networks
- arXiv:2006.16908（v2 2021-01-20）；https://arxiv.org/abs/2006.16908；出处：arXiv（会议刊出未在文本中核实）。
- 动机原文（Abstract）："By building this prior knowledge into policy and value networks using an equivariance constraint, we can reduce the size of the solution space."；"We show that such networks converge faster than unstructured baselines on CartPole, a grid world and Pong."
- 动机原文（§1）："they are often used in problems with large state-action spaces, and thus require many samples before convergence. Many tasks exhibit symmetries ... Balancing a pole that falls to the right requires an equivalent, but mirrored, strategy to one that falls to the left."
- 结论原文："This weight-tying leads to fewer degrees-of-freedom and in our experiments we found that this translates into faster convergence."
- 增益大小：只有"converge faster"，我在文本中未找到"几倍"的数字（grep 无）。
- 阅读程度：FULL TEXT（摘要、引言、结论）。
- 标签：M1 否；M2 是（"mirrored strategy"同构于我们的 E1 镜像；"fewer degrees-of-freedom ... faster convergence"）；方法 否（等变网络，整体对称群）；问题 否。

### 5.5 Wang, Walters, Platt — SO(2)-Equivariant Reinforcement Learning
- arXiv:2203.04439；https://arxiv.org/abs/2203.04439；ICLR 2022（PDF 页眉）。
- 原文（Abstract）："Equivariant neural networks enforce symmetry within the structure of their convolutional layers, resulting in a substantial improvement in sample efficiency when learning an equivariant or invariant function."；（§1）"A key challenge in reinforcement learning is to improve sample efficiency".
- 增益大小：摘要只说"significantly more sample efficient"；具体倍数我没核对。
- 阅读程度：FULL TEXT（摘要+引言）。标签：M1 否；M2 是；方法 否；问题 否。

### 5.6 Mondal et al. — Group Equivariant Deep RL
- arXiv:2007.03437；https://arxiv.org/abs/2007.03437；出处未在文本中核实。
- 原文（Abstract）："equivariant architectures can dramatically enhance the performance and sample efficiency of RL agents in a highly symmetric environment while requiring fewer parameters."
- 阅读程度：FULL TEXT（摘要/结论 grep）。标签：M1 否；M2 是；方法 否；问题 否。

### 5.7 Yu & Lee — Equivariant RL Frameworks for Quadrotor Low-Level Control
- arXiv:2502.20500；https://arxiv.org/abs/2502.20500；预印本。
- 原文（Abstract）："by identifying the rotational and reflectional symmetries in quadrotor dynamics and encoding these symmetries into equivariant network models, we remove redundancies of learning in the state-action space. This approach enables the optimal control action learned in one configuration to automatically generalize into other configurations via symmetry, thereby enhancing data efficiency."
- 内容：正常动力学，无失效；单体与模块化两种框架。
- 阅读程度：FULL TEXT（摘要+引言）。标签：M1 否；M2 是（"learned in one configuration ... generalize into other configurations"，与 M2 括号内同构）；方法 部分（模块化等变框架，具体拆分我只读了摘要）；问题 否。

### 5.8 McClellan et al. — PEnGUiN (Partially Equivariant GNNs for Sample Efficient MARL)
- arXiv:2503.15615；https://arxiv.org/abs/2503.15615；预印本。
- 原文（Abstract）："Equivariant Graph Neural Networks (EGNNs) have emerged as a promising approach in Multi-Agent Reinforcement Learning (MARL), leveraging symmetry guarantees to greatly improve sample efficiency and generalization. However, real-world environments often exhibit inherent asymmetries..."
- 阅读程度：FULL TEXT（仅摘要+引言片段）。标签：M1 否；M2 是；方法 部分；问题 否（"asymmetries"指环境不对称，不是执行器失效）。

---

## 6. 没覆盖到的内容与限制

### 6.1 实际运行的检索
**WebSearch（standard 模式；检索词只用主题词）**
1. Cooperative multi-agent control using deep reinforcement learning Gupta Egorov Kochenderfer 2017 parameter sharing pdf
2. multi-agent reinforcement learning robustness agent failure malfunction dropout arXiv
3. fault-tolerant multi-agent reinforcement learning agent breakdown permutation invariant policy combinations of failures
4. reinforcement learning legged robot joint failure policy shared across legs number of failure combinations grows
5. modular reconfigurable robot learning policy exponentially many configurations shared module policy fault tolerance joint failure
6. hexapod robot leg damage reinforcement learning single policy any leg failure combinations
7. multirotor reinforcement learning arbitrary rotor failure combinations single policy symmetry
8. Boosting Multi-Agent Reinforcement Learning via Permutation Invariant and Permutation Equivariant Networks arXiv
9. Policy Architectures for Compositional Generalization in Control arXiv entity-centric
10. multi-agent reinforcement learning agent malfunction robustness "multi-agent mujoco" faulty agent joint failure arXiv
11. quadrotor multiple rotor failures reinforcement learning single policy covers all failure combinations arXiv
12. Franka joint failure reinforcement learning recurrent PPO POMDP drawer permanent intermittent failure arXiv
13. shared policy decentralized robots swarm robust to loss of robots agents failure zero-shot different numbers of agents reinforcement learning arXiv
14. legged robot locomotion multi-agent reinforcement learning each leg an agent shared policy joint failure robustness arXiv

**arXiv API（export.arxiv.org，https）**，有结果的：
- `abs:"equivariant" AND abs:"reinforcement learning" AND abs:"sample efficiency"`（8 条：含 2203.04439、2007.03437、2503.15615、2206.01233、2411.04225、2512.00915 等）
- `ti:"symmetry" AND abs:"legged locomotion" AND abs:"reinforcement"`（1 条：2502.01521）
- `abs:"rotor failure" AND abs:"reinforcement learning"`（含 2503.02649、2109.10488、2509.07707）
- `abs:"symmetry" AND abs:"locomotion" AND abs:"reinforcement learning" AND abs:"sample efficiency"`（含 2403.17320、2103.00928、2607.11624、2512.00915）
- `ti:"symmetry" AND ti:"robot" AND ti:"policies" AND abs:"reinforcement"`（含 2403.04359、2508.01247）
- 返回空（多半被 arXiv 限流或查询过窄，不能当作"没有此类论文"）：hexapod+damage；modular robot+fault+RL；actuator failure+all possible；joint locking+manipulator；multi-agent+drone+failure+swarm；compositional generalization+modular；entity+permutation+exponentially；joint failure+locomotion；motor failure+legged；modular robots+fault tolerant；agent failures+parameter sharing；exponentially many morphologies；symmetry+sample efficiency+quadruped；以及随后用标题查 permutation/UPDeT/REFIL/PIC 的几条。
- Semantic Scholar API 一次调用即返回 429（限流），未使用；未用 OpenAlex/Crossref。

### 6.2 未打开/未核实的论文（只在文献里被提到，或检索命中但没读）
- Foerster 2016、Chu & Ye 2017、MAPPO（Yu et al. 2021）、Tan 1993：只作为 Terry/Christianos 的引用出现，未打开。
- Wang et al. NerveNet（ICLR 2018）：未打开（OpenReview，非 arXiv）。
- Chen et al. 2018 Hardware Conditioned Policies：未打开（我尝试用一个猜的 arXiv 号下载，得到的是无关的量子加密论文，已丢弃，没有用它的任何内容）。
- UPDeT、REFIL、PIC（Liu 2019）、MeMo (2407.01567)、Multi-Modal Decentralized RL (2510.20347)、Hardware Fault Tolerance with RL policy gradient (2407.15283，已下载但未读)、Equivariant RL 的其它论文（2206.01233 四旋翼、2411.04225、2512.00915、2508.01247 人形）：只见标题/摘要级检索结果。
- "The surprising effectiveness of equivariant models in domains with latent symmetry"、"Multi-agent MDP homomorphic networks"（van der Pol 2021）、Ordoñez-Apraez 等 morphological symmetry：未检索到，未打开。
- AcL 2503.21401（下载并 grep：teacher-student，单个学生网络覆盖最多 4 个失效关节）、UMC 2502.03035、MoE-FT 2606.25965、Random Joint Masking 2403.00398、2210.00474：属于 S3 范围，这里没有逐篇建卡；AcL 的文本里我看到的与本任务相关的话："Training a single policy network to learn different gaits in a single stage of RL training can be extremely challenging, if not impossible. Because each fault case requires significantly different reward scales and even distinct reward types."（用它说明为什么该文用多教师；它没有点名组合数量）。
- MARL 失效：未找到把"智能体失效 + 参数共享 + 组合数量"放在一起的论文（检索范围内）；Robust MARL 方向（如对抗性智能体失灵）只打开了 MARTA、AACFT、Fiscko、Li、Zhao 五篇，其余（如 FT-Attn 1910.02240、SUB-PLAY 2402.03741）仅见检索结果标题，FT-Attn 已下载未读。
- 群机器人/无人机编队的容错（swarm drone fault tolerance）：只做了一次宽泛检索（上面第 13 条），未深入；未检索 Multi-agent MuJoCo 的"智能体失效"专门基准（Zhao 2309.14792 是唯一打开的相关文）。
- 六足/多足、模块化机器人 + 失效：只有 Whitman（无失效实验）和 Verma（DA-PPO）；"所有腿共享"在六足失效上的论文没有查到（检索范围内）。
- 灵巧手失效：未检索。
- 没有做的：引用追踪（属 S5）；中文文献；Google Scholar；OpenReview 站内检索；全文逐段通读（多数论文只读了摘要/引言/相关段和 grep 命中段，标注为 FULL TEXT 仅指我拿到了全文，并非逐字通读）。
- 引文核对：DEFT 与 CAPABLE 的 arXiv 号来自任务说明，已打开确认标题/作者/日期（DEFT 2026-02-02 v1，CAPABLE 2026-10-08）。HPN 与 Zhou 两篇的行末被截断的原文已在对应位置标注，需回 PDF 补全。
