# 2024｜Learning-based legged locomotion; state of the art and future perspectives

- 作者与单位：Sehoon Ha（Georgia Institute of Technology）、Joonho Lee（Neuromeka）、Michiel van de Panne（University of British Columbia）、Zhaoming Xie（The AI Institute）、Wenhao Yu（Google DeepMind）、Majid Khadiv（TU Munich，通讯作者）。单位取自 PDF 首页脚注。
- 出处与状态：正式发表。The International Journal of Robotics Research (IJRR) 44(8):1396–1427，2025 年 7 月印刷版，2025-01-22 在线；DOI 10.1177/02783649241312698（卷期页与日期来自 Crossref API 查询；正式版标题用冒号 "Learning-based legged locomotion: State of the art and future perspectives"，arXiv 版用分号）。PDF 本身只印了 SAGE 模板占位 "DOI: 10.1177/ToBeAssigned"。
- 链接：arXiv https://arxiv.org/abs/2406.01152 ；正式版 https://doi.org/10.1177/02783649241312698
  - arXiv 摘要页原样信息（WebFetch 核对）：提交人 Majid Khadiv；"[v1] Mon, 3 Jun 2024 09:47:53 UTC (6,917 KB)"；"[v2] Fri, 22 Nov 2024 05:04:57 UTC (7,305 KB)"；页面上**没有** Journal reference 字段，也没有 Comments 字段；DOI 字段只有 arXiv 自身的 10.48550/arXiv.2406.01152。
- 全文获取：已读全文（arXiv PDF v2，2024-11-22，共 31 页：正文 p1–p18，参考文献 p18–p31）。
- 覆盖范围：专门讲**足式**机器人的学习型运动控制，以四足为主，§7 补充双足/人形。覆盖硬件与仿真器简史、RL/模仿学习基础、MDP 设计（观测/奖励/动作空间）、学习框架（端到端、课程、分层、特权学习）、sim-to-real（系统设计、系统辨识、域随机化、域适应）、控制与学习结合、开放问题（技能发现、可微仿真、困难地形、安全、轮足、移动操作、基础模型）和社会影响。**没有**专门讲执行器故障、损伤适应、跌倒恢复、不确定性/OOD 检测；也不做定量对比或基准表。
- 本卡读法：精读 §3.1.2（真机数据与安全）、§3.2.1（本体感觉历史）、§4.2、§4.4（特权学习）、§5 全部（sim-to-real）、§6（控制+学习）、§8 全部（开放问题，尤其 §8.4 安全、§8.5 轮足）；略读 §1（历史）、§2（RL 基础）、§3.3–3.4（奖励/动作空间）、§7（双足）、§9（社会影响）、§10。

## 1. 这篇综述怎么给方法分类

它按"做一个学习型运动控制器要经历的环节"来组织，而不是按"鲁棒性/适应"来组织：

- §2 理论背景：2.1 MDP 与 RL；2.2 深度 RL（图 3 / 表 1 给出算法分类：on-policy 的 PPO/TRPO 最常用，另有 off-policy SAC/DDPG、基于模型的 Dreamer、无梯度 ARS、模仿学习 BC/GAIL）；2.3 行为克隆与模仿学习。
- §3 MDP 的组成：3.1 动力学（3.1.1 仿真器；3.1.2 直接用真机）；3.2 观测（本体感觉、外感知、任务输入）；3.3 奖励（人工塑形、模仿奖励/AMP）；3.4 动作空间（关节 PD 目标、力矩、任务空间、残差、CPG 等结构化动作）。
- §4 学习框架：4.1 端到端；4.2 课程学习；4.3 分层学习；4.4 特权学习（教师-学生）；4.5 新手入门建议。
- §5 Sim-to-Real：5.1 好的系统设计（奖励、观测/动作设计、领域知识）；5.2 系统辨识（执行器模型、接触模型）；5.3 域随机化（动力学 + 视觉）；5.4 域适应（显式参数辨识 / 隐式潜变量 / 用真实数据修正仿真）。
- §6 控制与学习结合：6.1 学控制参数；6.2 学高层策略给模型基控制器下指令；6.3 用学习加速模型基控制；6.4 用模型基控制加速学习。
- §7 从四足到双足。
- §8 未解决问题与前沿：8.1 无监督技能发现；8.2 可微仿真；8.3 穿越困难环境；8.4 安全；8.5 轮足混合运动；8.6 移动操作；8.7 基础模型。
- §9 社会影响；§10 结论。

对应我们的节点：§5.3→M1；§5.2、§5.4 末段→M2；§4.4、§5.4 隐式部分→M4；§5.4（Yu 2020 MSO、Peng 2020 潜变量优化）、§6.3（Anne 2021）→M5（只是被归进"域适应"，没有元学习专节）；§3.2.1（Ji 2022a）、§5.4 显式部分→M6；§3.1.2→M7；§3.4.2 残差、§6 全部→M8；§3.1.2 末段、§8.4→M9；§3.1.2 一句、§4.3 一句→M11；§3.3.2→M13；表 1 / §2.2 / §6.3→M14；§8.7→M15；§8.5→M16；§3.2.2、§8.3→M17。M3、M10、M12 没有对应章节（见第 6 节）。另有三个无法归入固定节点的内容，见第 2 节末的 NEW 节点。

## 2. 方法族与代表论文

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价（优点/缺点） |
|---|---|---|---|
| M1 域随机化 | §5.3：训练时随机化系统参数（质量、摩擦系数、电机强度、延迟），类比鲁棒控制；后来扩展到随机化相机内外参和噪声模型，用于视觉运动。§1.3 也说加噪声训练可获得对多种不确定性的鲁棒性。 | Sim-to-real: Learning agile locomotion for quadruped robots (Tan et al., 2018, arXiv:1804.10332)；Sim-to-real transfer of robotic control with dynamics randomization (Peng et al., ICRA 2018, 链接未核)；Visual-locomotion: Learning to walk on complex terrains with vision (Yu et al., CoRL 2021, 链接未核)；Learning robust perceptive locomotion for quadrupedal robots in the wild (Miki et al., Science Robotics 7(62):eabk2822, 2022) | 优点：已被广泛采用，和多种结构组合。缺点（隐含）：基本假设是"真实世界大概落在训练分布里"；产出的策略常对环境"看不见"（blind）；视觉保真度越高不一定越好（Truong 2023，仿真变慢）。 |
| M2 系统辨识/执行器建模/real-to-sim | §5.2：执行器动力学是建模误差的主导来源；先有解析执行器模型（Tan 2018），后有黑箱神经网络执行器模型（Hwangbo 2019）。接触模型是另一大来源，Choi 2023 用柔顺接触模型模拟从沙滩到沥青的地形。§5.4 末段：用真实数据增强仿真的转移函数。§3.1.1：可微仿真可做"穿过接触的系统辨识"。 | Learning agile and dynamic motor skills for legged robots (Hwangbo et al., Science Robotics 4(26):eaau5872, 2019)；Tan et al. 2018（同上）；Learning quadrupedal locomotion on deformable terrain (Choi et al., Science Robotics 8(74):eade2256, 2023)；SimGAN: Hybrid simulator identification for domain adaptation via adversarial reinforcement learning (Jiang et al., ICRA 2021, 链接未核)；Closing the sim-to-real loop: Adapting simulation randomization with real world experience (Chebotar et al., ICRA 2019, 链接未核) | 优点：提高仿真保真度，训练出的策略在类似真实地形上更好。缺点：变形地形/复杂形状很难仿真，往往需要极其昂贵的有限元方法。 |
| M3 鲁棒/对抗 RL | 没有 min-max / 对抗扰动训练的内容。只在 §5.3 把域随机化类比为"鲁棒控制"，§4.2 提到课程学习可"逐渐增加扰动和随机性"来提高鲁棒性（引用 Akkaya 2019，操作领域）。"adversar" 在正文只出现在 GAIL/AMP（模仿学习）里。 | — | 未评价。 |
| M4 隐式适应：特权学习/教师-学生/历史编码 | §4.4：先用特权信息（无噪声状态、摩擦系数、地形）训练教师，再蒸馏到只看测量历史（RNN/TCN）的学生；§5.4：把高维环境参数压到低维潜变量，再训练"系统辨识模块"在部署时预测潜变量。§3.2.1：本体感觉历史几乎总是要用，用来应对延迟和部分可观测。 | Learning by cheating (Chen et al., CoRL 2020)；Learning quadrupedal locomotion over challenging terrain (Lee et al., Science Robotics 5(47):eabc5986, 2020)；RMA: Rapid motor adaptation for legged robots (Kumar et al., 2021, arXiv:2107.04034)；Learning robust perceptive locomotion for quadrupedal robots in the wild (Miki et al., 2022) | 评价最高的一类：能处理更多环境变化，"已成为近年最流行的方法类别之一"；Lee 2020 在崎岖地形上超过传统优化方法。缺点：从零用 RL 训练大输入空间的记忆网络"耗时且困难"（这正是引入教师-学生的原因）。 |
| M5 元学习与快速在线适应 | 正文没有"meta-learning"一词，也没有元学习专节。相关工作被归进 §5.4 域适应：Peng 2020 在适应时对潜变量做优化（以估计优势值为目标）；Yu 2020 被列为隐式潜变量方法；§6.3 把 Anne 2021 列为"学前向模型再给模型基模块用"。 | Learning fast adaptation with meta strategy optimization (Yu et al., IEEE RA-L 5(2):2950–2957, 2020)；Learning agile robotic locomotion skills by imitating animals (Peng et al., 2020, arXiv:2004.00784)；Meta-learning for fast adaptive locomotion with uncertainties in environments and robot dynamics (Anne et al., IROS 2021, 链接未核) | 没有单独评价；被当作域适应的一种实现。 |
| M6 显式状态/参数估计网络 | §5.4 第一类域适应：显式辨识环境参数，作为策略输入（Yu 2017 学模型、Chebotar 2019 优化轨迹匹配损失、Yu 2019 直接优化任务表现）。§3.2.1：Ji 2022a 用 RNN 状态估计器直接估计机身速度和接触状态。§5.1：Xie 2021 用状态估计器给出机身速度作为观测，可抵抗速度扰动。 | Preparing for the unknown: Learning a universal policy with online system identification (Yu et al., RSS 2017, doi:10.15607/RSS.2017.XIII.048)；Sim-to-real transfer for biped locomotion (Yu et al., IROS 2019, 链接未核)；Concurrent training of a control policy and a state estimator for dynamic and robust legged locomotion (Ji et al., IEEE RA-L 7(2):4630–4637, 2022) | 优点：适应过程可解释。缺点：参数一多（中等数量）就难以扩展——这是作者转向隐式潜变量（M4）的理由。 |
| M7 真机训练/微调/持续学习 | §3.1.2：直接用真机数据能保证真实环境表现、免建模，但数据贵、难扩展，且安全问题更突出（易摔、没有可靠复位），需要安全感知 RL、自动复位、失败恢复或仿真预训练。表 1 列出真机 SAC 与 Dreamer 类工作。没有"持续学习/终身学习"的讨论。 | Learning to walk via deep reinforcement learning (Haarnoja et al., RSS 2019)；Learning to walk in the real world with minimal human effort (Ha et al., 2020, arXiv:2002.08550)；A walk in the park: Learning to walk in 20 minutes with model-free reinforcement learning (Smith et al., 2022, arXiv:2208.07860)；Learning and adapting agile locomotion skills by transferring experience (Smith et al., 2023, arXiv:2304.09834) | 优点：数据保真。缺点：成本高、可扩展性差、安全风险。 |
| M8 学习+模型基控制 | §3.4.2 残差 RL；§6 分四类：学控制参数（含贝叶斯优化、安全 BO）、学高层策略（落脚点/接触规划交给 MPC/WBC，残差策略纠正模型误差）、用学习降低在线计算（学价值函数、热启动）、用模型基控制引导 RL（轨迹优化产生示范）。 | RLOC: Terrain-aware legged locomotion using reinforcement learning and optimal control (Gangapurwala et al., IEEE T-RO 38(5):2908–2927, 2022, 链接未核)；Robust predictive control for quadrupedal locomotion: Learning to close the gap between reduced- and full-order models (Pandala et al., IEEE RA-L 7(3):6622–6629, 2022, 链接未核)；Policies modulating trajectory generators (Iscen et al., CoRL 2018)；DTC: Deep tracking control (Jenelten et al., Science Robotics eadh5401, 2024, 链接未核) | 优点：模型基方法能显式处理约束、适合安全关键场景，并在任务间迁移知识；学习方法能随机化不确定的部分、在线计算小。缺点：引入参考轨迹会增加复杂度和工程量，所以很多动态运动工作宁可学单一策略。 |
| M9 安全与约束 | §8.4 专节：两条路——(1) 约束优化/安全 RL（CPO 等），已在腿式真机上演示安全学习；约束策略优化用于复杂环境中更安全精确的运动；(2) 部署时的安全滤波器（HJ 可达性、CBF、预测方法），但用于运动的很少。§3.1.2 列出真机训练中的安全机制；§4.2 课程学习可"先软约束后逐渐收紧"。§6.1 提到安全贝叶斯优化在真机调参。 | Safe reinforcement learning for legged locomotion (Yang et al., IROS 2022)；Not only rewards but also constraints: Applications on legged robot locomotion (Kim et al., 2023, arXiv:2308.12517)；Evaluation of constrained reinforcement learning algorithms for legged locomotion (Lee et al., 2023, arXiv:2309.15430)；Agile but safe: Learning collision-free high-speed legged locomotion (He et al., 2024, arXiv:2401.17583)；CaT: Constraints as terminations for legged locomotion reinforcement learning (Chane-Sane et al., 2024, arXiv:2403.18765) | 安全 RL 算法多偏理论、用合成任务；安全滤波器在运动中"应用有限"，是"欠探索领域"，未来可帮助认证。 |
| M10 不确定性与 OOD 检测 | 没有内容。"uncertain" 在正文只出现在：最优控制难以处理接触不确定性（§1.3）、加噪声训练获得鲁棒性（§1.3）、鲁棒控制类比（§5.3）、Pandala 2022 学不确定集边界做鲁棒 MPC（§6.1）、安全滤波器"for uncertain systems"（§8.4）。没有 epistemic 不确定性、集成、OOD 检测。 | — | 未评价。 |
| M11 跌倒恢复与恢复技能 | 只在两处一笔带过：§3.1.2 把 "failure recovery Smith et al. (2022)" 列为真机训练的安全机制之一；§4.3 "Ji et al. (2023) similarly learn task and recovery policies for soccer dribbling"。没有站起/抗推恢复专题。 | A walk in the park (Smith et al., 2022, arXiv:2208.07860)（综述把它挂在 failure recovery 名下）；DribbleBot: Dynamic legged manipulation in the wild (Ji et al., 2023, 链接未核) | 未评价。 |
| M12 执行器故障/损伤容错 | 没有内容（检索结果见第 6 节）。 | — | — |
| M13 运动先验/模仿学习 | §3.3.2：用动物动捕数据做模仿奖励；GAIL/AMP 把判别器当通用运动先验，替代复杂奖励项；§5.1 说动捕风格奖励、CPG 结构可带来更好的步态，有助 sim-to-real。 | Learning agile robotic locomotion skills by imitating animals (Peng et al., 2020)；Adversarial motion priors make good substitutes for complex reward functions (Escontrela et al., 2022, 链接未核)；Learning robust and agile legged locomotion using adversarial motion priors (Wu et al., IEEE RA-L 2023) | 优点：大幅减少奖励工程。 |
| M14 世界模型/基于模型的 RL | §2.2：基于模型 RL 有望样本效率最高，但无模型方法也已有竞争力；表 1 把 Dreamer 归入基于模型类（引 Wu 2023b）；§6.3 学前向模型用于模型基模块；§2.2 特别提醒"model-free"在机器人里名不副实（其实依赖仿真物理模型）。 | DayDreamer: World models for physical robot learning (Wu et al., CoRL 2023)；Data efficient reinforcement learning for legged robots (Yang et al., 2020, 链接未核) | 未展开评价。 |
| M15 基础模型/大模型 | §8.7：大模型多用于高层规划，难以直接控制底层步态；中间接口有足端接触模式（SayTap）和奖励函数（Language to Rewards）；也可用大量机器人数据微调大模型直接输出底层动作（RT-2 在操作中已有）。 | SayTap: Language to quadrupedal locomotion (Tang et al., 2023, 链接未核)；Language to rewards for robotic skill synthesis (Yu et al., CoRL 2023)；RT-2: Vision-language-action models transfer web knowledge to robotic control (Brohan et al., 2023, arXiv:2307.15818) | 用于运动"是有前景的想法"，可能得到通才运动控制器。 |
| M16 轮足混合运动 | §8.5 专节（原文见第 6 节）：轮足是为提高效率和续航的腿式变体；关键是行走/驱动模式切换；模型基方法靠操作员指令或启发式切换；自然界无此类系统，所以 CPG 等周期启发式不适用；端到端 DRL 已开始（Lee 2024 有自适应步态切换；Chamorro 2024、Cui 2021 的轮足双足无步态切换）。 | Learning robust autonomous navigation and locomotion for wheeled-legged robots (Lee et al., Science Robotics 9(89):eadi9641, 2024, doi:10.1126/scirobotics.adi9641)；Reinforcement learning for blind stair climbing with legged and wheeled-legged robots (Chamorro et al., 2024, arXiv:2402.06143)；Learning-based balance control of wheel-legged robots (Cui et al., IEEE RA-L 6(4):7667–7674, 2021)；Whole-body MPC and online gait sequence generation for wheeled-legged robots (Bjelonic et al., IROS 2021) | "研究领域还很年轻"，"值得更多研究"。没有提轮足的鲁棒性、适应或故障。 |
| M17 感知运动 | §3.2.2：从高程图到直接用深度图/点云，再到 RGB 语义；§4.4 特权学习支持图像/体素输入；§8.3 跑酷、踏石、狭窄空间。 | Miki et al. 2022（同上）；Legged locomotion in challenging terrains using egocentric vision (Agarwal et al., CoRL 2023)；Robot parkour learning (Zhuang et al., 2023, arXiv:2309.05665)；Extreme parkour with legged robots (Cheng et al., 2023, arXiv:2309.14341) | 优点：能处理高动态和高分辨率感知任务、减少建图误差。DRL 在高度受限环境中能否胜任仍有争议。 |

NEW 节点（固定词表放不下、但对我们领域有用）：
- **NEW-sysdesign 系统设计作为 sim-to-real 手段**：§5.1 整节把"好的系统设计"（奖励正则项、低 PD 增益、用估计的机身速度作观测、对称约束、CPG 结构）列为与 SysID/DR/适应并列的第一种 sim-to-real 方法，并举例 Xie 2021（Laikago）、Smith 2023（A1）、Xie 2020a（Cassie）在**不用**动力学随机化时也成功迁移。M1/M2/M8 都放不下这类"设计选择"。
- **NEW-curriculum 课程学习**：§4.2 课程学习可"逐步增加扰动和随机性"来提高鲁棒性、逐步收紧约束、自适应调整地形/指令采样分布（Rudin 2022b、Xie 2020b、Margolis 2024）。它是获得鲁棒性的训练手段，但不等于 M1 或 M3。
- **NEW-diffsim 可微仿真**：§8.2 作为提高样本效率的开放方向；§3.1.1 指出可微仿真可用于穿过接触的系统辨识。与 M2/M14 相关但不重合。

## 3. 局限与开放问题（原文引用）

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "It is not practical to construct a simulation model to accurately represent every aspect of the real world due to its complexity. For example, motors can heat up over time, showing a different behavior given the same command input" | §5, p12 | 仿真永远不可能完全像真机：电机会发热，同样的指令输出不同的力，这类变化仿真里没有。 |
| L1 / M2 | "A dominant source of modeling errors comes from the actuator dynamics." | §5.2, p12 | 仿真和真机对不上，最大来源是电机（执行器）本身的动态特性。 |
| L14 | "it is quite challenging to simulate deformable terrains or those with complicated shapes, which often involves prohibitively expensive finite-element methods." | §5.2, p12 | 软地面（沙、泥）和复杂形状的地形很难仿真，要算有限元，太贵。 |
| L2 / L3 | "the real world will hopefully fall into one of these environments, hence the policy will work in the real world." | §5.3, p13 | 域随机化的底层假设只是"希望"真实世界落在训练过的范围里；如果真实情况超出范围（OOD），就没有保证。 |
| L8 / M6 | "it is difficult to extend this idea to cases where a moderate number of environment parameters need to be adapted." | §5.4, p13 | 显式估计环境参数（摩擦、质量等）的方法，参数稍多就很难做，所以大家转向潜变量方法。 |
| L4 / L9 | "safety becomes a more important issue, especially for legged robots, because their underactuated base makes them vulnerable to falls and reliable mechanisms do not exist for resetting to a known initial state to begin every new episode." | §3.1.2, p7 | 在真机上训练时，腿式机器人机身没有直接驱动（欠驱动），很容易摔，而且没有可靠办法自动把它复位到初始状态。 |
| L5 | "While DRL has enabled many robust behaviors in the wild, they struggle in safety-critical situations such as stepping stones and confined environments (Sec. 8.3)." | §8, p15 | 深度 RL 在野外已经很鲁棒，但在"错一步就出事"的场景（踏石、狭窄空间）里表现不好。 |
| L7 / L11 | "One major issue of current DRL algorithms is their need for heavy reward shaping for each skill and the lack of transfer of knowledge between skills." | §8, p15 | 每个技能都要人工精调奖励，而且技能之间学到的东西不能互相迁移。 |

## 4. 作者点名的未来方向（原文引用）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M9 / L5 | "This will require handling safety constraints which is an interesting area for future research (Sec. 8.4)." | §8, p15 | 要在危险场景中可靠，需要把安全约束显式纳入，这是未来方向。 |
| M9 | "However, their application to locomotion has been limited Kim et al. (2023b); He et al. (2024)." 以及 "can facilitate certification of this technology for the real-world safety-critical applications." | §8.4, p16 | 安全滤波器（CBF、HJ 可达性等，在控制器输出后再"把关"一次的模块）在腿式运动上用得很少；多做研究可帮助这项技术通过安全认证。 |
| M16 / L12 | "Exploring hybrid locomotion modalities is another interesting aspect that needs more research (Sec. 8.5)." | §8, p15 | 轮足等混合运动方式需要更多研究。 |
| M15 | "Applying this idea to robot locomotion is a promising idea to obtain generalist robot locomotion controllers." | §8.7, p17 | 像 RT-2 那样用大量机器人数据微调大模型、直接输出底层动作，用到运动控制上有希望得到"通才"控制器。 |
| NEW-diffsim / L14 | "the main problem with this approach is poor local minima due to contact." | §8.2, p16 | 可微仿真能提高样本效率，但接触会让梯度优化陷入很差的局部最优；随机平滑是一个对策。 |

## 5. 与上一篇综述相比

上一篇是 Beck et al. 2023 "A Survey of Meta-Reinforcement Learning"，但卡片目录中尚无它的卡（2023_beck_metarl.CN.md 不存在），具体对比由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。仅就本篇自身可说的事实：本篇正文从未出现 "meta" 一词，元学习类工作（Yu 2020 MSO、Anne 2021）只作为"域适应"或"学前向模型"的例子出现，没有单独讨论。

## 6. 对我们领域的空白说明

检索方法：对正文（txt 第 1–1234 行，即 PDF p1–p18，不含参考文献）做大小写不敏感 grep，检索词：fault, failure, damage, broken, malfunction, recover, uncertain, wheel, out-of-distribution, OOD, ensemble, meta, adversar, fine-tun, lifelong, continual, benchmark, push, fall, stand, adapt, latency, delay, payload。

- **M12 执行器故障/损伤容错、L9 中的"硬件损坏/故障"：未提及。** "fault" 0 次（仅命中 "default"）；"broken" 0 次；"malfunction" 0 次。"damage" 只有 3 处：§1.1 力矩传感器会被冲击"damage"（硬件设计，p2）；§8.4 两处"do not damage themselves ... nor do they damage the environment"（安全目标，p16）。"failure" 4 处都不是执行器故障：§3.1.2 "failure recovery Smith et al. (2022)"、§3.2.2 "mapping failures"、§5 "direct failure upon direct deployment"、§6.1 Marco 2021 "learning the failure constraints"。全文没有关节失效、电机损坏、断腿、损伤适应的任何讨论。
- **M11 跌倒恢复：只提两句。** §3.1.2（p7）把 "failure recovery Smith et al. (2022)" 列为真机训练安全机制之一；§4.3（p11）"Ji et al. (2023) similarly learn task and recovery policies for soccer dribbling"。"fall" 只在 §3.1.2 "vulnerable to falls"（p7）出现一次作为问题；"push" 只出现在移动操作（用身体推物体）和伦理段落，没有抗推恢复；"stand" 没有站起技能相关命中。
- **M10 / L10 不确定性与 OOD：未提及。** "out-of-distribution"/"OOD"/"epistemic" 0 次；"ensemble" 只有 §5.3 一处"an ensemble of different environments"（指域随机化的环境集合，不是模型集成）。策略是否知道自己的估计可不可信，全文没有讨论。
- **M3 对抗 RL：未提及。** "adversar" 只出现在 GAIL / adversarial motion priors（模仿学习）。
- **L8 部署中在线适应/持续学习：基本未提及。** "lifelong"、"continual" 0 次；"fine-tun" 只出现在 §8.7 微调基础模型。§5.4 的域适应讲的是潜变量推断，不讲部署中长期非平稳变化（如电机老化）；电机发热只在 §5 作为 sim-to-real 差距的例子出现。
- **L6 评测基准：未讨论。** "benchmark" 在正文 0 次（只在参考文献 Barkour 的标题里出现）。
- **M16 / L12 轮足：有专节 §8.5，但很短（约 3 段），只讲模式切换与端到端 DRL 起步，不涉及轮足的鲁棒性、适应、故障或安全。** 全部原文：
  - "A wheeled-legged robot is a variation of legged robots designed to enhance efficiency and endurance."（§8.5, p16）
  - "Achieving both efficiency and stability requires a locomotion controller capable of transitioning between walking and driving locomotion modes."（§8.5, p16）
  - "gait generation for wheeled-legged robots is not straightforward, because there is no such systems in the nature. This makes heuristic approaches with periodic patterns such as CPG impractical."（§8.5, p16）
  - "While this research field is still very young, recent studies have explored training locomotion policies in an end-to-end manner using DRL."（§8.5, p16）
  - "This combined modality has a lot to offer and it seems to be an interesting direction for more research."（§8.5, p17）
- **M9 / L5 安全：有专节 §8.4（约 2 段）。** 关键原文：
  - "safety becomes a critical topic as we want to make sure the robots do not damage themselves during deployment nor do they damage the environment or any human being nearby."（§8.4, p16）
  - "to what extent DRL approaches can handle safety-critical situations?"（§8.3 末, p16）
  - "additional mechanisms are required to mitigate the safety issues, such as safety-aware RL Ha et al. (2020); Yang et al. (2022b), automatic resetting Luck et al. (2017); Ha et al. (2018), failure recovery Smith et al. (2022), or simulation-based pre-training Smith et al. (2023)."（§3.1.2, p7）
  - 安全讨论只覆盖"约束优化/安全 RL"和"安全滤波器"，没有回退（fallback）策略、故障检测、不确定性感知的安全。
- **M4 / M6 对 payload/摩擦的说法：只有动机性一句。** "accurately measuring or estimating factors like payload weight or friction coefficient is nearly impossible, but crucial for the policy to be robust or adaptive."（§4.4, p11）

## 7. 可信度标注

- 所有方法描述、引用和第 6 节检索结论来自 arXiv v2 全文 txt（pdftotext -layout，两栏版式）。引文跨行处已合并；未截取跨栏/跨页的句子。
- 出版信息：arXiv 版本与日期来自 arXiv 摘要页（WebFetch）；IJRR 卷期页（44(8):1396–1427）和在线/印刷日期来自 Crossref API 对 DOI 10.1177/02783649241312698 的查询；PDF 正文中只有模板占位 DOI。正式版与 arXiv v2 是否有内容差异未核。
- 代表论文：题名与出处来自综述参考文献表；只有参考文献表给出 arXiv 号或 DOI 的才写链接，其余标"链接未核"。RLOC、Pandala 2022、Jenelten 2024、SayTap（arXiv:2306.07580）、Escontrela 2022（IROS 2022）的题名/出处已在参考文献表中核对，但未上网核对链接。
- 一处值得注意的引用归属：综述把 "failure recovery" 挂在 Smith et al. (2022) 名下，而参考文献表中的 Smith 2022 是 "A walk in the park"（真机 20 分钟学走路）；这是综述作者的归类，本卡照录，未判断其准确性。
- 第 6 节的"未提及"是基于关键词检索 + 通读得出；同义表达（如 "hardware wear"）若用了检索词以外的说法，有极小可能漏检，但通读中未见。
