# S5 原始材料：引用追踪 + 2025–2026 新文献 + 中文文献 + 补读上次打不开的论文（2026-12-14）

检索员：S5。只记事实，不给方向建议、不做新颖性判断。检索词只用主题词。
阅读程度标记：
- **全文（脚本取原文）**：用脚本下载 arXiv HTML / PDF 转成纯文本，摘录是我在文本里直接定位的原句。
- **全文（抓取工具摘录）**：用 WebFetch 打开全文页，摘录由抓取工具给出，**未逐字复核**。
- **只读摘要**：只拿到摘要（来源写明）。
- 引文中的 "[n]" 是原文的参考文献编号。

---

## 0. 结论速览（只限本次覆盖范围）

- 本次没有找到"逐腿共享网络 + 每条腿看全局观测 + 任意 1–4 个执行器组合失效 + 轮腿"同时具备的论文。
- **和我们动机最接近的是 ROLT（arXiv 2507.04039，本次新发现，全文已读）**：把每条腿当作一个 token、让腿之间共享知识，作者明写"一条腿学会的断关节应对经验可以迁移给其他腿"，并做了"只练右前腿跛、测其他腿跛"和"六足只练 3 个关节断电、测其余 9 个关节"的实验。它的动机写法是"泛化到训练外情形"，不是"组合太多练不够"或"同等训练量下更省样本"；故障只有单关节（测试时最多两条腿同时跛）；没有逐腿权重完全共享的 MLP，而是 Transformer。
- 其他按"方法与我们部分重合"排序：Sartoretti 等 T-RO 2019（六足每条腿一个 agent、共用同一策略；动机里写了"状态-动作空间组合爆炸""集中式训练不够快"；故障只做了"拆掉两条腿后静态站稳"）；Higher-Order Morphology Priors 2610.10934（全文本次已读：有"逐关节共享权重 MLP（MLP-D）"作为对照，2 个执行器同时退化，22 对没练过的组合）；JAT（IJCNN 2026，只读摘要，六足关节级 Transformer，三个执行器同时损坏）；DEMOS（RA-L 2023，去中心化电机组，单电机故障，明确说不能用参数共享）；Zhao 等 2309.14792（证明"全观测下 MARL 与单智能体策略梯度等价"，故障是移动机械臂的"机械臂 agent 失效"）。
- 上次打不开的 5 篇：Higher-Order Priors（本次读到全文）；Matsuura 2026（本次拿到摘要，全文仍付费）；FT-CPG、PMTRL-CPG（仍只有摘要，IEEE 付费）；Damage-Aware（OpenReview 本次连 API 也被人机验证拦截，仍只有上次的摘要）。

---

## 1. 引用追踪（前向引用 + 后向参考文献）

### 1.1 做法

- 前向引用：Semantic Scholar Graph API `/paper/{id}/citations`（fields=title, year, abstract, externalIds, venue），逐页取全。
- 机器初筛：标题+摘要同时命中 A 组词（multi-agent|decentralized|per-leg|per-limb|per-joint|modular|shared|parameter sharing|symmetr*|equivarian*|morpholog*|graph|token*|limb-level|leg-level|agent(s)）和 B 组词（fault*|failure*|failed|damag*|malfunction*|limb loss|leg loss|amputat*|broken|disabl*|degrad*|locked|lock(ing)|limp*|impair*|injur*）。
- 人工复筛：对通过初筛的全部读摘要；对没有摘要的记录读标题。
- **初筛漏检的已知案例**：JAT（引用了 ROLT）标题和摘要里没有命中 A 组词（用的是 "joint-level structure""Joint-Aware Transformer"），被机器初筛漏掉，是我人工看引用列表时补上的。所以"通过初筛数"只是下限参考。
- 后向参考文献：对 ReLimb、MoE-FT、Higher-Order Priors、ROLT 四篇，脚本提取 arXiv HTML 的参考文献表逐条看标题。

### 1.2 每篇种子论文的计数

| 种子 | Semantic Scholar 引用数（取回条数） | 无摘要条数 | 通过机器初筛 | 人工判为相关（标题/摘要层面含"结构/共享/多智能体"且含"故障"） |
|---|---|---|---|---|
| MASQ 2408.13759 | 10 | 2 | 1 | 0（Role-Based Reward Decomposition, IROS 2026：无故障，"degraded observability" 命中） |
| MASH 2508.10423 | 5 | 1 | 1 | 0（同上） |
| MS-PPO 2512.00727 | 5 | 0 | 2 | 1（ReLimb，已知） |
| SGMA 2502.01521 | 6 | 0 | 2 | 2（ReLimb 已知；LocoFormer 2509.23745：通用多形态策略，摘要提到 motor failures，不是逐腿共享） |
| UMC 2502.03035 | 4 | 0 | 0 | 0 |
| ReLimb 2612.08960 | 0 | 0 | 0 | 0（2026-12-05 才发布） |
| MoE-FT 2606.25965 | 4 | 0 | 1 | 1（CAPABLE 2610.11971，机械臂 VLA） |
| AcL 2503.21401 | 9 | 0 | 3 | 3（Joint-Health-Aware 2610.41348、CAPABLE、Higher-Order Priors） |
| Random Joint Masking 2403.00398 | 13 | 1 | 1 | 2（Joint-Health-Aware；无摘要的 Matsuura 2026 按标题人工纳入） |
| Saving the Limping 2210.00474 | 14 | 0 | 4 | 4（ReLimb、Joint-Health-Aware、CAPABLE、Hou 2024） |
| Okamoto 2111.10005 | 17 | 0 | 2 | 2（PMTRL-CPG、Hou 2024） |
| Hou 2402.08996 | 20 | 2 | 5 | 5（Joint-Health-Aware、ARER-MetaRL PLoS ONE 2026、Higher-Order Priors、PMTRL-CPG；VLA 关节故障 2606.10501 属机械臂 VLA）；无摘要 2 条按标题：Physics-Informed Ensemble Learning for Hierarchical Fault Diagnosis（只做诊断）、Matsuura 2026 |
| Findik 2407.19128 | 2 | 0 | 1 | 0（THMS 2026 LLM 任务规划，"failures" 命中） |
| Findik 2407.19144 | 2 | 0 | 0 | 0 |
| Schilling 2005.11164 | 31 | 4 | 1 | 1（Zhao 等 2309.14792）；无摘要 4 条按标题看均无故障词，其中 "Less Is More: Robust Robot Learning via Partially Observable MARL" 标题与 2309.14792 主题一致，是否为其后续版本未核实 |
| Shared Modular Policies 2007.04976 | 260 | 39 | 15 | 6（Higher-Order Priors、DEMOS 2306.17411、Fault-Aware Robust Control via Adversarial RL 2011.08728、Learning to Control Reconfigurable Multiagent Systems（AAMAS 2026）、CAPABLE、LocoFormer）；其余 9 条为关键词误命中（电网、轨迹优化、世界模型、模块化机器人能力预测等）；39 条无摘要只看了标题，未见故障词 |
| Su 等 2403.17320（symmetry legged） | 50 | 3 | 3 | 3（ReLimb、MS-PPO、SGMA，均已知） |
| Mittal 等 2403.04359（ICRA 2024 symmetry） | 76 | 7 | 4 | 3（ReLimb、MS-PPO、SGMA）；AGILE 人形为误命中 |
| Higher-Order Priors 2610.10934 | 0 | 0 | 0 | 0 |
| **本次追加的种子** | | | | |
| ROLT 2507.04039 | 1 | 0 | 0 | 1（JAT，初筛漏检、人工补入） |
| Sartoretti 1901.08537 | 69 | 11 | 3 | 0（多机器人搬运、对抗目标条件 RL、机械臂多智能体；均无腿故障） |
| DEMOS 2306.17411 | 14 | 4 | 3 | 1（Zhao 2309.14792） |
| JAT（DOI 10.1109/IJCNN69854.2026.11729603） | 0 | 0 | 0 | 0 |
| Whitman 2105.10049（模块化策略，ROLT 的参考文献） | 78 | 15 | 9 | 0 新（DEMOS、MS-PPO 等已列）；"Fault-Tolerant Phototaxis of a Modular System"（Symmetry 2024）为相位控制，非 RL 腿 |

合计：原定 19 个种子取回 528 条引用记录；追加 5 个种子 162 条。

### 1.3 后向参考文献里值得记的条目

- ReLimb 参考文献（24 条）：与"结构/对称 + 故障"相关的只有 SGMA、MS-PPO、Su 2024、Mittal 2024、Abdolhosseini 2019、Yu 2018（对称），以及 LocoFormer、Gravina 2026、DreamFLEX、Saving the Limping；**没有引用任何多智能体或逐腿共享的工作**。
- MoE-FT 参考文献（22 条）：没有多智能体/逐腿共享/对称容错相关条目（引了 Ordoñez-Apraez 2025 "Morphological symmetries in robotics"）。
- Higher-Order Priors 参考文献（32 条）：结构类引了 NerveNet、Shared Modular Policies、DMAP、Body Transformer；容错类引了 Hou 2024、DreamFLEX、AcL、Gravina 2026、Cully 2015。**没有引用多智能体工作**。
- ROLT 参考文献（27 条）：结构类只引了 Whitman 等 "Learning modular robot control policies"（T-RO 2023）作为"把机器人看作肢体模块的组合"的出处。
- 从参考文献追出、本次补读的：DMAP（NeurIPS 2022，arXiv 2209.14218，只读摘要）——每个关节一个控制器 + 注意力，扰动是"身体部件长度、粗细变化"，**不是执行器故障**；Whitman 2105.10049（全文脚本扫描）——同类型模块共享参数，无故障实验（见卡片 C9）。

---

## 2. 卡片：与我们方法或动机有重合的论文

### C1. ROLT — Generalized Locomotion in Out-of-distribution Conditions with Robust Transformer（本次新发现）
- 标识：arXiv 2507.04039v1，2025-07-05，https://arxiv.org/abs/2507.04039 ；作者 Lingxiao Guo, Yue Gao（上海交通大学）。arXiv 页面无 comments/期刊信息；Semantic Scholar 无 venue。**未见正式发表信息，按预印本处理。**
- 阅读程度：**全文（脚本取原文）**，arXiv HTML。
- 平台：Unitree A1（仿真）、一台六足（仿真）、Go1（实机）。Isaac Gym，4096 并行环境，400M 步，PPO。
- 方法：Transformer。每条腿一个 token（"each leg token includes its past 10 steps of observation history"；腿 token 内容为该腿关节位置、速度、上一动作，**外加**速度指令和机身 IMU）；另有一个"动作 token"（上一步全部关节目标角的线性嵌入），用来代替可学习的位置编码；"a two layer MLP is utilized to project each token separately"（原文没说这个投影 MLP 在各腿之间是否共享；Transformer 层本身对所有 token 共用权重）。输出：更新后的腿 token 经线性层解码为动作。不是多智能体表述。
- 作者写明的动机（Abstract）："Body tokenization supports knowledge share across different limbs, which boosts generalization ability of the network."
- 作者写明的动机（§III-A Body Tokenization）："Considering that the legs of legged robots have similar structures, we treat each leg as a token. This supports efficient dynamic and control knowledge sharing across different body tokens. For example, once a leg has a calf joint broken, and the robot learns to walk in such failure, one could expect the fault-tolerant experience mastered by this leg could be transferred to other legs."
- 同节："these traditional methods of position embedding significantly hinder the ability to transfer knowledge between different body limbs, because the leg tokens will overfit the data-independent PE. Those position embedding ways make different limb controller heterogeneous, and the experience mastered by one leg is hard to transfer to other legs."
- 作者写明的问题与挑战（§I）："A key challenge for robots in the real world is the distribution shift between training and deployment." ；"Unlike these methods, we focus on solving tasks that are not covered by domain randomization. Since it's time-consuming to simulate all the situations that robot may encounter in the real world, it's important to develop a robust and generalized controller."
- 故障：(i) A1 "Stiffness test"："the front right leg limps during training and the other legs limp in the test. To simulate limping we simply lock the calf joint"；结果段："By training only in healthy conditions and FR limping situations, ROLT could still maintain walking in a fault-tolerant way when two new legs are limping."（测试里最多两条腿同时跛）。(ii) 六足 "damage test"："in training, we randomly disable one joint motor among the thigh joint on front right leg(FRT), the thigh joint on mid right leg(MRT), and the calf joint on mid left joint(MLC). For disabling, we simply set the torque output to zero. In test, we disable one joint from all the rest calf and thigh joints." 即训练 3 种单关节断电、测试 9 种没练过的单关节断电。故障在开局还是途中发生：原文未写明。
- 关于跨腿迁移的说法（§IV-A）："This proves that through proper design, even robot controllers can have the ability to raise one and infer three. In contrast, RMA quickly falls in two out of three failures. ... Locking one leg can't borrow experience for other legs, so they fail to generalize to other limping situations."；关于消融 Module PE："each leg policy receives a distinctly different signal, which prevent different limb modules for knowledge sharing."
- 样本效率 / 组合数量：没有找到关于样本效率或"组合数量"的说法。
- 与整体网络对比：基线有 MLP（"trains a naive MLP with PPO"）、Roll-Drop、RMA、ROAM；"The policy is trained with 400 million simulated time steps"（原文写在实验设置里，未逐个基线声明同预算）。Table II 和 Fig. 3 的数字在 HTML 文本里没有取到（表格单元为空），**数字未核对**。
- 代码：全文未提及代码。
- 标签：方法与 P1 重合 = **部分**（逐腿 token、共享 Transformer，"each leg's 观测=本腿+机身+指令"，不是重排后的全局观测，也不是 MLP 逐腿调用）；动机与 M1 = **部分**（"time-consuming to simulate all the situations"，说的是覆盖不了所有情形，不是组合爆炸）；动机与 M2 = **部分**（明确写了跨腿迁移故障经验，但落在"泛化"上，没有"同等训练量更省"的表述）；问题与 P2 = **部分**（单关节锁死/断电，测试最多两腿同时跛；四足非轮腿）。
- 同组关联：JAT（C2）引用了 ROLT，且 JAT 作者列表含 Yue Gao；CoRL 2025 的 Contrastive Forward Prediction（上次已列）也出自同一主页（gaoyue.sjtu.edu.cn，搜索结果所示，未打开）。

### C2. JAT — Reinforcement Learning with Joint-Aware Transformer for Hexapod Damage Locomotion（本次新发现）
- 标识：IEEE IJCNN 2026，DOI 10.1109/IJCNN69854.2026.11729603（OpenAlex 记录日期 2026-06-01）；作者 Jialei Li, Yang Yang, Weien Zhou, Wei Peng, Yue Gao, Wen Yao, Tingsong Jiang。
- 阅读程度：**只读摘要**（OpenAlex 摘要；OpenAlex 标为 closed，无 OA 版本；按摘要原句搜 arXiv 预印本未找到）。
- 平台：六足（仿真）+ JetHexa 实机。
- 方法（摘要）："models joint-level structure and damage context through cross-attention, allowing control to shift toward healthy joints. We further introduce a lightweight learning-free Damage Recognition Module (DRM) that infers damage online"。是否跨关节/跨腿共享参数：摘要未写。
- 作者写明的动机（Abstract 首句）："Universal control policies often fail under local actuator damage because failure changes the effective action space and weakens credit assignment."
- 故障："diverse lock/failure settings"；实机 "severe triple-actuator damage"（三个执行器同时损坏）。是否测没练过的组合：摘要未写。
- 对比："consistently outperforms MLP and Transformer baselines"；是否同预算：摘要未写。
- 代码：摘要未提及。
- 标签：方法 = 部分（关节级结构，是否共享未知）；M1 = 摘要中未见；M2 = 摘要中未见；问题 = 部分（多执行器同时损坏，六足）。

### C3. Sartoretti 等 — Distributed Learning of Decentralized Control Policies for Articulated Mobile Robots
- 标识：arXiv 1901.08537（v1 2019-01-24），关联 DOI 10.1109/TRO.2019.2922493（IEEE T-RO，DOI 来自 arXiv 页面）。作者 Sartoretti, Paivine, Shi, Wu, Choset。
- 阅读程度：**全文（脚本取原文）**，ar5iv HTML。
- 平台：蛇形机器人（离线训练）、六足（实机在线训练）。
- 方法：A3C 的每个 worker 对应机器人身体的一部分；六足 "whose legs are controlled by an agent each, with local parameters"；"each controlled by a trained agent learning – and ultimately implementing – a common policy in a decentralized manner"（所有腿共用一个策略）。每个 agent 看到的是本腿局部量（原文 "local parameters"），不是全局观测。
- 作者写明的动机/挑战（§II-B MARL）："The first and most important problem encountered when transitioning from the single- to multi-agent case is the curse of dimensionality: most joint approaches fail as the dimensions of the state-action spaces explode combinatorially, requiring an absurd amount of training data to converge [23]."
- 关于训练效率（§V Discussion）："In the centralized policy, the challenge of coordination between legs/agents is removed, as a single agent controls the entire robot. However, due to the inherent difficulty of the task, primarily as a result of the immense action space (729 actions), standard approaches using a centralized controller simply cannot train the agent fast enough. ... By breaking the state-action space into small regions in which each single agent of the shared environment can learn, we leverage the task homogeneity to distribute the learning, decreasing the total training time and increasing performance."
- 关于参数共享（§II-B）："When centrally learning a network output, parameter sharing can be used to let agents share the weights of some of the layers of the neural network and learn faster and in a more stable manner [24]."
- 故障：只有"拆腿"："the distributed policy is not limited to a specific number of limbs, and can scale/generalize to a different robot morphology, such as a quadruped or a hexapod where a leg has failed. ... The center limbs of each side of the robot body are removed when switching the hexapod to a quadruped. ... This results in static stabilization of the quadruped, but would not allow stable locomotion"。讨论段："more scalable and robust to failures (i.e. removing legs from the hexapod robot)"；"We envision that this natural scalability could benefit an autonomous legged robot experiencing joint/limb failures in the field"。没有执行器失力的实验，没有组合。
- 与整体网络对比：有集中式策略对比（Fig. 8，"even after 500 episodes ... the centralized policy had not shown any signs of improvement"）；任务为六足机身调平（离散 729 动作）。
- 代码：未见。
- 标签：方法 = 部分（逐腿共享策略，但只看局部观测，A3C）；M1 = **部分**（组合爆炸针对的是联合状态-动作空间，不是故障组合）；M2 = **是**（"decreasing the total training time and increasing performance"，集中式"cannot train the agent fast enough"）；问题 = 否（只有拆腿后静态站稳的展示）。

### C4. Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation（上次只读摘要，本次读全文）
- 标识：arXiv 2610.10934v1，2026-10-07，https://arxiv.org/html/2610.10934 ；作者 Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette。全文 HTML 中无会议/研讨会信息行（上次记录的 "IROS 2026 BLPC Workshop Spotlight" 本次在全文文本中未找到，未核实）。
- 阅读程度：**全文（脚本取原文 + 抓取工具摘录）**；下面引文和表中数字均已在脚本文本里逐条核对。
- 平台：Unitree Go1（MuJoCo Playground 类设置），PPO，单策略。
- 方法：Go1 表示为胞腔复形，"Each node (0-cell) corresponds to one of the twelve joints"；四个腿面 + 一个机身面；Hodge 消息传递；"the same two-layer decoder f_dec is applied independently to each final joint embedding"（逐关节共享解码器）。消息传递层是否跨关节共享：原文未写明。不是多智能体表述。
- 作者写明的动机（Abstract）："Actuator degradation turns quadruped locomotion into a coordination problem requiring joints to compensate for lost actuation. Prior work suggests that morphology-aware graph policies improve learning and generalization under body perturbations."
- 作者写明的动机（§I）："Existing fault-tolerant approaches address this challenge through explicit mechanisms for adapting to the fault [3,4,5,6,7]. This motivates the question: rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?"
- 故障：力矩上限缩放（健康 / 变弱 / 完全失效）；"We degrade two actuators at a time, giving (12 choose 2) unordered pairs, split into 44 training and 22 held-out pairs. During training, the pair is fixed per episode"。即同时 2 个、开局固定（未见途中发生）、测了 22 对没练过的组合。
- 样本效率 / 跨腿迁移 / 组合数量：没有样本效率的说法；没有跨腿迁移的说法；组合数量只有 "66 unordered pairs" 的划分。
- 与整体网络同预算对比：**有**。"All actor variants share the same critic, reward, domain randomization, optimization setup, and training budget. Each policy is trained for 400M environment steps"；"five parameter-matched actor architectures"，其中 "MLP-C: centralized MLP mapping the global 48-D observation directly to all joint outputs"、"**MLP-D: factorized per-joint MLP with shared weights and no inter-joint message passing**"。Table I（退化训练→退化测试，22 对没练过的组合）：MLP-C 回报 19.98±0.50、存活 0.88±0.02；MLP-D 18.15±1.09、0.83±0.06；GCN 15.35、0.73；Hodge-L 18.61、0.83；Hodge-F 22.40±0.63、0.94±0.01。健康训练→健康测试时 MLP-C 33.88 最高。
- 代码：未提及（只有 LaTeXML 构建日志链接）。
- 标签：方法 = 部分（逐关节共享权重的 MLP-D 作为对照，主方法是图/胞腔网络；每关节输入 20 维 = 本关节量 + 共享的机身量/指令 + 静态肢体/关节标识）；M1 = 未见；M2 = 未见；问题 = 部分（两执行器同时退化，含完全失效，测未练组合；非途中、非轮腿）。

### C5. DEMOS — Decentralized Motor Skill Learning for Complex Robotic Systems
- 标识：arXiv 2306.17411（2023-06-30）；Semantic Scholar 记为 IEEE Robotics and Automation Letters（2023），未在出版社页面核实。作者 Guo, Jiang, Wang, Gao, Chen（清华）。
- 阅读程度：**全文（脚本取原文）**。
- 平台：Isaac Gym 中的四足（12 电机）、人形（16 电机）、四足+机械臂。
- 方法：先按 URDF 分模块，训练中加去中心化目标弱化模块间连接，训练后切断弱连接。**明确不用参数共享**："since different modules are not homogeneous agents (i.e. agents have different observation spaces), some important technical designs such as policy parameter sharing [22, 23] can not be adopted."
- 作者写明的动机（§I）："Such an approach has some important drawbacks: 1) The policy lacks robustness. Since all motors are controlled in a centralized way, out-of-distribution local observations can impact global motors through the single coupled neural network policy ... 2) The converged policy is highly specific to the training task"；对多智能体的看法："De et al. manually partitioned the robot motors into multiple groups and treated each group as a single agent [9]. ... However, this manual partitioning could potentially disrupt the coordination between motor groups and sacrifice overall performance."
- 故障（§V-C）："Motor noise"、"Motor stuck"；"We assume that one motor on the quadruped left-forward leg and one motor on the humanoid left arm suffer these 2 types of motor malfunctions with different levels."（单电机，只在评测中注入）。
- 与整体网络对比：基线 PPO（集中式）和 MAPPO（"each module has its own actor that observes locally and acts locally"），5 个随机种子。
- 样本效率 / 组合：未见。
- 标签：方法 = 部分（按肢体分解，不共享参数）；M1 = 否；M2 = 否；问题 = 部分（单电机卡死/噪声）。

### C6. Zhao 等 — Exploiting Local Observations for Robust Robot Learning
- 标识：arXiv 2309.14792（v1 2023-09-26，v4 2025-07-31）；作者 Wenshuai Zhao, Rantala, Salimpour, Zhiyuan Li, Pajarinen, Peña Queralta。arXiv 页面无期刊信息。
- 阅读程度：**全文（脚本取原文）**，v4 PDF 转文本。
- 平台：多智能体基准（simple-spread、pursuit）+ Husky 移动机械臂（底盘 agent + 机械臂 agent），Isaac Sim 训练，实机与 Gazebo 测试。没有腿式机器人实验（局限段："could be extended to ... multiple-legged robots"）。
- 与我们方法的关系（§IV-A）："Proposition 1. Under the assumptions stated below, the policy gradient of single-agent reinforcement learning is mathematically equivalent to the sum of policy gradients in multi-agent reinforcement learning. Assumption 1. ... 1) All agents observe the full global state s; 2) The single-agent joint policy factorizes as ..."（即全局观测下 MARL 与单智能体等价；作者据此把"可观测性"作为两者的区别）。
- 作者写明的动机（Abstract）："clear criteria for choosing between these approaches remain underexplored."；结论："decentralized MARL can achieve performance comparable to centralized methods while exhibiting greater resilience to perturbations and agent failures."
- 故障："(ii) failure of the manipulation agent; and (iii) manipulation agent failure combined with a perturbation of its initial state"（整个 agent 失效，一种）。
- 参数共享 / 样本效率：未见。
- 标签：方法 = 部分（讨论的正是"全局观测的 MARL ≈ 单智能体"，但无参数共享、无腿）；M1 = 否；M2 = 否；问题 = 否。

### C7. Findik 等 — RQF（2407.19128）与 CA（2407.19144）（上次未核实平台，本次已读全文）
- 标识：arXiv 2407.19128（IEEE UR 2024，按上次记录，未在本次核实 venue）；arXiv 2407.19144（cs.MA）。作者 Findik, Robinette/Hasenfus, Jerath, Azadeh（UMass Lowell）。
- 阅读程度：**全文（脚本取原文）**。
- 平台：**MaMuJoCo-Ant**（四条腿、每腿两关节，"an agent per leg"）；2407.19144 另有离散格子世界。
- 方法：CTDE 多智能体 + 关系网络（人为给定 agent 之间的重要性关系）；Q-Functionals / VDN 等。是否参数共享：未见相关说明。
- 作者写明的动机（2407.19128 Abstract）："current methods often struggle to quickly adapt to unforeseen failures, such as a malfunctioning robot leg, especially after the algorithm has converged to a strategy."；（§I）"The importance of such collaborative behaviors is particularly highlighted during unexpected robot malfunctions, like joint failures."
- 故障：训练到某一轮后让一条腿失效，然后继续学习、比较恢复速度（"Average team rewards before and after malfunction occurred at the ...th episode"）。一次一种、事后再学习，不是零样本。
- 标签：方法 = 部分（每腿一个 agent）；M1 = 否；M2 = 否（关注的是"失效后恢复快"）；问题 = 部分（腿失效，但为事后再训练）。

### C8. Wu 等 — A unified CPG-based and multi-agent control framework for low-cost quadruped robots（MASQ 的引用者，OpenAlex 检出）
- 标识：PLoS ONE 21(8): e0356505，2026-08-25，DOI 10.1371/journal.pone.0356505；作者（OpenAlex）Likai Wu, Chee-Onn Chow, Wei Ru Wong, Joon Huang Chuah, Jeevan Kanesan, Meina Zhang（期刊页抓取结果只列出三位，两处不一致，未核实）。
- 阅读程度：摘要（OpenAlex，原文）+ **全文（抓取工具摘录，未逐字复核）**。
- 方法（摘要原文）："models each leg as a coordinated agent with a shared-parameter residual policy"；"the four legs share a single 39,560-parameter actor"；集中式 critic。每个 agent 观测主要是本腿量 + 一个广播的"共享协调消息"（抓取工具摘录："This design intentionally avoids giving each decentralized actor the full 8-joint robot state at runtime."）。无镜像变换、无腿标识（据抓取工具）。
- 作者写明的参数共享理由（抓取工具摘录）："all four legs reuse one shared actor, avoiding four independently stored policies"，"reduces actor storage by 75%"。
- 故障：**无**任何电机/腿失效实验（地形实验）。
- 样本效率：无（据抓取工具）。
- 代码：数据可用性声明给出 github.com/likaiwu439-prog/plos-data（未打开）。
- 标签：方法 = 部分（逐腿共享参数的多智能体，但局部观测、CPG 残差）；M1 = 否；M2 = 否（理由是存储/部署成本）；问题 = 否。

### C9. Whitman, Travers, Choset — Learning Modular Robot Control Policies（ROLT 的参考文献）
- 标识：arXiv 2105.10049；ROLT 参考文献记为 IEEE T-RO 2023（未在出版社页面核实）。
- 阅读程度：**全文（脚本扫描关键词）**，未通读。
- 方法（Abstract）："modules of the same type share knowledge via shared parameters (e.g., all legs on a hexapod share the same network parameters)"；基于模型的 RL。
- 关于样本效率的原句（结论/讨论段）："We also showed that the additional inductive bias introduced by shared weights between limbs of the same type helps prevent over-fitting in the low-data regime, resulting in sample efficient training."
- 故障：全文无 damage/malfunction 词；"fail" 只出现在仿真器尝试失败一句。
- 标签：方法 = 部分（同类肢体共享参数）；M1 = 否；M2 = **是（针对无故障的多构型泛化）**；问题 = 否。

### C10. ARER-MetaRL — Meta reinforcement learning for robust quadruped locomotion under joint failures
- 标识：PLoS ONE，2026-10-16，DOI 10.1371/journal.pone.0361099；作者（OpenAlex）Likai Wu, Chee-Onn Chow, Wei Ru Wong, Joon Huang Chuah, Jeevan Kanesan, Meina Zhang。
- 阅读程度：摘要（OpenAlex 原文）+ **全文（抓取工具摘录，未逐字复核）**。
- 方法：上下文任务推断 + 按任务路由的模块化网络（"each hidden layer of the policy network is divided into M parallel submodules"，门控按任务，不按腿）。无逐腿共享、无对称、无多智能体（据抓取工具）。
- 作者写明的动机（§1，抓取工具摘录）："Designing a separate recovery controller for every configuration is impractical." ；"Conversely, training a single policy across all configurations can introduce conflicting task gradients and limit specialization."
- 故障（摘要原文）："joints remain locked at fixed angles"；"Tasks differ in the identities and locking angles of the faulty joints, the number of simultaneous faults ..."；"0-3 stuck joints during meta-training and severity tests involving up to 6 simultaneously stuck joints"。
- 对比（摘要原文）："ARER-MetaRL achieves MELV/MERP values of 0.86/0.84 with one stuck joint and 0.55/0.54 with six stuck joints, compared with 0.21/0.18 and 0.05/0.03, respectively, for the single-task baseline."；是否同预算：未写（据抓取工具）。
- 代码：无代码声明（据抓取工具）。
- 标签：方法 = 否；M1 = **部分**（"separate controller for every configuration is impractical"，未给组合数）；M2 = 否；问题 = 部分（0–3 个关节同时锁死）。

### C11. 其他只做事实登记的（方法不重合或仅部分沾边）

| 论文 | 标识 / 阅读程度 | 要点（原文摘录） | 标签（方法/M1/M2/问题） |
|---|---|---|---|
| Joint-Health-Aware RL（Zhang, Wang, Zuo，天津大学） | arXiv 2610.41348，2026-10-30；全文（脚本） | "encodes actuator condition in a continuous joint-health vector"；HealthNet 中 "encoded by a shared multilayer perceptron"（共享的是估计器 MLP，不是逐腿策略）；Walker 上 "All degradation combinations with from ... to ... degraded joints are evaluated"（具体数字在公式里，未取到）；平台 Walker、Go2、Cassie、Panda | 否 / 未见 / 未见 / 部分 |
| Matsuura & Sato，Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures | Artificial Life and Robotics 2026，DOI 10.1007/s10015-025-01110-5；**只读摘要**（本次从 Springer 页面取到，上次连摘要都没有） | "we focus on the scenario in which "any single joint suddenly fails" in a quadruped robot"；"we incorporate the failure state as an input parameter and train a single model capable of handling FSJFs across all 12 joints"；"even when FSJFs occurred at random timings during walking"；动机："most previous studies have primarily focused on locking failures, leaving FSJFs insufficiently addressed" | 否 / 未见 / 未见 / 部分（单关节零力矩、行走途中） |
| FT-CPG（Zhang, Hua, Qiu, Ding） | RA-L 2025，DOI 10.1109/LRA.2025.3572772；**只读摘要**（OpenAlex；OA 状态 closed，无仓储全文） | 动机："Traditional controllers lack fault-tolerant control capabilities in the case of multi-joint concurrent faults"；"a single leg experiences failures across any number of joints, with each joint randomly encountering locking or power loss faults"；"section-wise training" | 否 / 未见 / 未见 / 部分（单腿任意关节数） |
| PMTRL-CPG（Huang, Zheng, Peng） | IEEE ICIA 2025，DOI 10.1109/ICIA64617.2025.11277920；**只读摘要**（OpenAlex） | "a multi-task extraction network to extract shared features across different leg failure cases"；"arbitrary single-leg failure"；"faster convergence rate compared with different baselines" | 否（共享特征跨"故障情形"，不是跨腿） / 未见 / 部分（"faster convergence"，未说明与共享的关系） / 部分（六足单腿） |
| Damage-Aware Quadruped Locomotion（CoRL 2026 poster，OpenReview JwpvRd730L） | **仍只有上次的摘要**；本次 openreview.net 网页与 api2.openreview.net API 均返回 "Challenge verification required"（403）；按标题检索 Web 与 Semantic Scholar 未找到 arXiv 版本（S2 本次 429 限流） | — | ? |
| GRUFD-FTC：Fault Joint Detection and Adaptive FT Control of Legged Robots Under Joint Partial Failures | RA-L 2025，DOI 10.1109/LRA.2025.3598620；只读摘要（OpenAlex） | MPC + WBC 框架；"simultaneously detect multiple joints partial failure during robot movement"；A1；开源了数据集 | 否 / 未见 / 未见 / 部分（多关节部分失效，非 RL 策略） |
| Hierarchical Learning Control ... Inspired by Central Nervous System | IEEE/ASME T-Mech 2026，DOI 10.1109/TMECH.2026.3752479；只读摘要 | CPG + 技能单元 + 决策网络；"resilience under partial limb damage"；六足 | 否 / 未见 / 未见 / 部分 |
| Insect-Inspired Resilient Machines | Advanced Intelligent Systems 2025，DOI 10.1002/aisy.202500270；只读摘要 | "A decentralized adaptive resilient neural control system"；"Unlike model-based or machine learning-based approaches"；"various leg loss cases" | 部分（去中心化，但非 RL） / 未见 / 未见 / 部分（腿丢失） |
| Learning to Control Reconfigurable Multiagent Systems（AAMAS 2026） | DOI 10.65109/UPSM9650；只读摘要（S2） | 樽海鞘式推进单元串联；"graph-based neuro-controllers whose structures directly map onto salp chains of arbitrary length"；"robustness to salp-unit failures" | 部分（图控制器、按单元结构） / 未见 / 未见 / 否（非腿） |
| Fault-Aware Robust Control via Adversarial RL | arXiv 2011.08728（2020）；只读摘要（S2） | "The agent is trained iteratively under the joint damage cases where it has poor performance"；三指手 + 四足；"arbitrary joint damage cases" | 否 / 部分（按困难故障迭代选，未说组合数） / 未见 / 部分 |
| CAPABLE | arXiv 2610.11971；只读摘要（S2） | 机械臂 VLA；"a temporal encoder shared across joints"；"Leave-one-actuator-out experiments across six joints show that this transfer is not specific to one actuator" | 部分（跨关节共享编码器，机械臂） / 未见 / 未见 / 否 |
| LocoFormer | arXiv 2509.23745；只读摘要（S2） | 通用多形态长上下文策略；"robust control even with large disturbances such as weight change and motor failures" | 否 / 未见 / 未见 / 部分 |
| NTU 学位论文 Towards robust and generalized quadruped locomotion in the physical world | DR-NTU 2026，DOI 10.32657/10356/214815；只读摘要 | 其中 FTL 框架："particularly joint locking scenarios"；教师-学生；A1（与 Saving the Limping 内容一致，未核实是否同一工作） | 否 / 未见 / 未见 / 部分 |
| DMAP（NeurIPS 2022） | arXiv 2209.14218；只读摘要 | "a distributed policy with individual controllers for each joint"；扰动为 "the length and the thickness of different body parts vary" | 部分 / 否 / 否 / 否（非执行器故障） |

---

## 3. 2025-01 至 2026-12 新文献扫描

### 3.1 arXiv API
- **第一轮作废**：用 `http://export.arxiv.org` + 多层括号 OR 的 12 条查询，返回结果明显异常（多条不同查询都只返回同一篇 MoE-FT，"wheel-legged" + fault 只返回 1 条却不含 ReLimb）；随后发现该端点返回 301/429。第一轮结果**不采用**。
- **第二轮**（https，单一 AND，间隔 5 s），15 条查询，按提交时间倒序取前 100 条、保留 2025-01-01 之后的：

| 查询 | 总数 | ≥2025 |
|---|---|---|
| abs:"multi-agent" AND abs:quadruped | 25 | 13 |
| abs:"multi-agent" AND abs:legged | 30 | 15 |
| abs:hexapod AND abs:failure | 8 | 2 |
| abs:quadruped AND abs:failure | 67 | 46 |
| abs:quadruped AND abs:fault | 13 | 9 |
| abs:legged AND abs:fault | 28 | 15 |
| abs:"wheel-legged" AND abs:failure | 6 | 6 |
| abs:"wheeled-legged" AND abs:failure | 6 | 6 |
| abs:legged AND abs:damage | 32 | 13 |
| abs:quadruped AND abs:"limb loss" | 0 | 0 |
| abs:equivariant AND abs:locomotion | 15 | 8 |
| abs:symmetry AND abs:locomotion AND abs:failure | 3 | 3 |
| abs:decentralized AND abs:locomotion | 36 | 14 |
| abs:"actuator degradation" | 19 | 15 |
| abs:"joint failures" AND abs:robot | 6 | 4 |

  去重后 139 条，逐条看标题，对可能相关的读摘要。**没有新的"逐腿/多智能体 + 执行器故障"论文**。读过摘要、判为不重合的：2503.12406（Hebbian 可塑网络，"morphological damage"，蜣螂/壁虎机器人）、2506.19984 与 2506.19968（多足损伤自建模 / 演化步态重构，非 RL）、2610.20838（重置自由的损伤后步态选择，MuJoCo，行为库类）、2609.12400（六足逐腿独立演化，无故障）、2612.03677（C-PHAST，组合式世界模型）、2512.00915（部分等变 RL，无故障）。
  说明：这些"总数"远小于直觉预期（例如 quadruped AND failure 只有 67），arXiv API 的计数是否完整本次无法核实。

### 3.2 OpenAlex（title_and_abstract.search，发表日期 ≥ 2025-01-01）
18 条布尔查询（见 §6），去重 116 条。人工按标题筛后读摘要，相关条目已并入 §2（JAT、ARER-MetaRL、Wu PLoS、GRUFD-FTC、T-Mech 六足、Insect-Inspired、NTU 学位论文、Matsuura、FT-CPG、PMTRL-CPG）。另检出两条**无摘要、只有标题**：
- Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward（LNCS 2025，DOI 10.1007/978-981-96-0783-9_10）——Web 搜索摘要称是教师-学生 + "可靠性奖励"，**未打开原文**。
- Active Self-Diagnosis and Diagnosis-Gated Heterogeneous Recovery for Quadruped Locomotion under Actuator Faults（SSRN 2026，DOI 10.2139/ssrn.7345456）——**未打开**。

### 3.3 OpenReview（CoRL / ICLR / NeurIPS / RSS 2025–2026）
- 本次 **完全无法访问**：`openreview.net/forum`、`openreview.net/pdf`、`api2.openreview.net/notes`、`api2.openreview.net/pdf` 均返回 403 "ChallengeRequiredError / Challenge verification required"。上次能用的全文检索 API 本次也被拦截。所以本次没有做 OpenReview 会议检索。

### 3.4 Web 检索（英文主题词）
做过的查询见 §6。新发现只有 ROLT（经 JAT 引用和 Web 搜索两条路径）、Sartoretti 2019、DEMOS、Joint-Health-Aware、DMAP、Whitman。

---

## 4. 中文文献

- Web 搜索（中文主题词，见 §6）：命中的都是英文论文的中文镜像页（alphaxiv 中文摘要页、arXivDaily 对 ReLimb 的中文报道）、知乎/CSDN 科普、以及两条学位论文题录：
  - 山东大学硕士论文《基于深度强化学习的四足机器人运动控制方法研究》（万方 Y4114389，搜索摘要称是 DDPG + 虚拟模型控制，未见容错/对称）——**未打开**。
  - 中国科学院沈阳自动化研究所 2024 学位论文《基于深度强化学习的四足机器人运动规划与控制方法》（么庆丰，las.ac.cn 题录）——只有题录，**未打开**。
  - 万方 D03116429《基于强化学习的四足机器人运动控制研究》——只看到标题，**未打开**。
- 没有检索到中文的"多智能体/腿智能体 + 参数共享 + 四足/轮腿 + 故障"论文。
- 能否访问：
  - 百度学术 `xueshu.baidu.com/s?...`：HTTP 403。
  - 万方 `s.wanfangdata.com.cn/paper?q=...`：页面只渲染导航和登录提示，无结果（需 JavaScript 或登录）。
  - CNKI `kns.cnki.net/kns8s/search?...`：TLS 证书主机名不匹配，无法连接。
  - OpenAlex 中文关键词检索：返回的都是无关条目（分词不适用中文），不可用。
- 结论：中文库本次**实质上没有覆盖**；上次留下的 CNKI / 万方检索式（novelty_check_shared_leg_2026-12-08.CN.md §6）仍需有校园账号的人执行。

---

## 5. 上次打不开的论文：本次结果

| 论文 | 上次 | 本次 |
|---|---|---|
| Damage-Aware Quadruped Locomotion（CoRL 2026） | 只读摘要（OpenReview 人机验证） | 仍拿不到；网页和 API 都被拦截；未找到 arXiv 版 |
| FT-CPG（RA-L 2025） | 只读摘要 | 仍只有摘要（OpenAlex：closed，无仓储全文）；未找到 arXiv 版 |
| Higher-Order Morphology Priors 2610.10934 | 只读摘要 | **已读全文**（卡片 C4） |
| Matsuura & Sato 2026 | 连摘要都没有 | **拿到摘要**（Springer 页面），全文仍付费 |
| PMTRL-CPG（ICIA 2025） | 只读摘要 | 仍只有摘要（OpenAlex：closed） |
| 上次未核实的 Findik 平台 | 未核实 | **已核实**：MaMuJoCo-Ant，每腿一个 agent（卡片 C7） |
| 上次未核实的 Schilling 是否共享权重 | 未核实 | 本次未处理（Schilling 只做了前向引用追踪，31 条） |

---

## 6. 精确查询记录

**Semantic Scholar Graph API**（`https://api.semanticscholar.org/graph/v1/paper/{ID}/citations?fields=title,year,abstract,externalIds,venue&limit=100&offset=…`）：
arXiv:2408.13759, 2508.10423, 2512.00727, 2502.01521, 2502.03035, 2612.08960, 2606.25965, 2503.21401, 2403.00398, 2210.00474, 2111.10005, 2402.08996, 2407.19128, 2407.19144, 2005.11164, 2007.04976（Shared Modular Policies）, 2403.17320（Su 等）, 2403.04359（Mittal 等）, 2610.10934；追加 2507.04039, 1901.08537, 2306.17411, 2105.10049, DOI:10.1109/IJCNN69854.2026.11729603。

**arXiv API 第二轮**：见 §3.1 表（`https://export.arxiv.org/api/query?search_query=…&sortBy=submittedDate&sortOrder=descending&max_results=100`）。

**OpenAlex**（`/works?filter=from_publication_date:2025-01-01,title_and_abstract.search:…`）：
1. "multi-agent" AND (quadruped OR legged OR hexapod) AND (fault OR failure OR damage OR malfunction) — 3
2. (decentralized OR decentralised OR distributed) AND (legged OR quadruped OR hexapod) AND (fault OR failure OR damage) AND reinforcement — 2
3. "shared policy" AND (leg OR legs OR limb OR joint) AND (failure OR fault OR damage) — 6
4. (equivariant OR symmetry) AND (legged OR quadruped) AND (fault OR failure OR damage OR "fault-tolerant") — 9
5. modular AND policy AND (legged OR quadruped OR hexapod) AND (damage OR fault OR failure) — 4
6. ("wheel-legged" OR "wheeled-legged" OR "wheeled legged") AND (fault OR failure OR damage OR "limb loss") AND (learning OR reinforcement) — 3
7. combinatorial AND (fault OR failure) AND (locomotion OR legged OR quadruped) — 2
8. ("per-leg" OR "leg-level" OR "limb-level") AND policy AND reinforcement — 10
9. "parameter sharing" AND (legged OR quadruped OR hexapod OR locomotion OR morphology) — 27
10. ("actuator failure" OR "actuator failures" OR "motor failure" OR "motor failures" OR "joint failure" OR "joint failures" OR "actuator degradation") AND (quadruped OR legged OR hexapod) — 17
11. ("limb loss" OR "leg loss" OR "missing leg" OR "leg damage" OR "limb damage") AND robot AND (learning OR reinforcement) — 18
12. ("graph neural network" OR morphology OR transformer) AND (legged OR quadruped OR hexapod) AND (fault OR failure OR damage OR degradation) AND reinforcement — 12
13. "fault-tolerant" AND (quadruped OR legged OR hexapod) AND "reinforcement learning" — 14
14. "multi-agent reinforcement learning" AND (quadruped OR legged OR hexapod OR "single robot") AND locomotion — 4
15. 中文：四足机器人 容错 / 四足 故障 强化学习 / 轮腿 故障 / 多智能体 四足（返回均无关，§4）
另：按 DOI 取 FT-CPG、Matsuura、PMTRL-CPG、JAT、ARER-MetaRL 的元数据与摘要。

**Web 搜索（英文）**："Damage-Aware Quadruped Locomotion" pain-inspired …；"FT-CPG" fault-tolerant quadruped …；"Unified fault-tolerant gait policy" …；"Joint-Aware Transformer" hexapod damage …；"failure changes the effective action space" hexapod …；shared leg policy knowledge transfer across legs joint failure quadruped 2026；decentralized multi-agent RL legged robot leg failure zero-shot parameter sharing；equivariant policy fault-tolerant legged locomotion …；combinatorial number of fault combinations actuator failures legged robot …；"Distributed Learning of Decentralized Control Policies for Articulated Mobile Robots"；DMAP …；Whitman "Learning Modular Robot Control Policies"。

**Web 搜索（中文）**：多智能体强化学习 四足机器人 容错 腿 故障；轮腿机器人 电机失效 强化学习 容错运动控制；腿 智能体 参数共享 四足机器人 运动控制 强化学习 论文；对称性 强化学习 四足机器人 关节故障 容错 学位论文；六足机器人 断腿 多智能体 强化学习 分布式 容错步态；CNKI 四足机器人 腿部故障 强化学习 容错 2025。

**直接打开的全文**（脚本）：arXiv HTML 2507.04039、2610.41348、2306.17411、2407.19128、2407.19144、2612.08960、2606.25965、2610.10934、2105.10049；ar5iv 1901.08537；PDF 2309.14792v4。

---

## 7. 打不开 / 没覆盖

- 打不开：Damage-Aware（OpenReview 网页与 API 全部人机验证）；FT-CPG、PMTRL-CPG、JAT、GRUFD-FTC、T-Mech 六足（IEEE 付费）；Matsuura（Springer 付费，仅摘要）；Reliability Reward（LNCS，无摘要）；Active Self-Diagnosis（SSRN，未打开）；中文学位论文三条（只有题录）。
- 没覆盖：OpenReview 会议检索（被拦截）；Google Scholar（无 API，未做"被引用"列表）；IEEE Xplore、Scopus/WoS 站内检索；CNKI/万方/百度学术（403、需登录或证书错误）。
- 本次脚本读到的 ROLT 表格数字为空（Table II、Fig. 3），**ROLT 的定量结果未核对**。
- Semantic Scholar 的引用索引对 2026 年 10–12 月的论文可能不全（ReLimb、Higher-Order Priors、JAT 引用数为 0）。
- 机器初筛的关键词表已知会漏（JAT 案例），无摘要的 70 余条记录只按标题判断。
- Schilling 2005.11164 的逐腿控制器是否共享权重，本次仍未核实。
- PLoS ONE 两篇（C8、C10）的全文细节来自抓取工具摘录，未逐字复核；两处作者列表不一致未核实。
