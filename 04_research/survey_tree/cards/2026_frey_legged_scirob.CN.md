# 2026｜Advances, challenges, and opportunities for legged robots
- 作者与单位：Jonas Frey（ETH Zurich / Stanford / UC Berkeley）、Matías Mattamala（Univ. of Edinburgh 信息学院）、Hae-Won Park（KAIST）、Mayank Mittal（ETH Zurich / NVIDIA）、Georg Martius（Univ. of Tübingen / Max Planck 智能系统所）、Maike Osborne（Univ. of Oxford）、Robert Sparrow（Monash Univ. / ARC 自动决策与社会卓越中心）、Marco Hutter（ETH Zurich / RAI Institute）。单位来自正式版首页脚注。Frey、Hutter、Mittal 来自足式 RL 的头部实验室（ETH RSL），这是作者事实；评价由主编者另写。
- 出处与状态：**正式发表**。Science Robotics 11(116):eaee0787，Review；2025-11-21 投稿，2026-07-07 接收，2026-07-29 发表（正式版 p.16 与 p.17）；DOI 10.1126/scirobotics.aee0787。
- 链接：正式版 https://doi.org/10.1126/scirobotics.aee0787（页内印有 https://www.science.org/doi/10.1126/scirobotics.aee0787）；arXiv 作者版 https://arxiv.org/abs/2607.28952 （v1，2026-07-31，旧卡所读版本）。
- 全文获取：**已读正式排版版全文**（Science Robotics PDF，共 17 页：正文 p.1–12，参考文献 p.12–15，p.16 致谢/经费/作者贡献/收稿日期，p.17 AAAS 封底说明；页眉印 "n of 16"，本卡页码 = PDF 页码 = 页眉 n，p.17 无页眉数字）。页脚水印写明由 Shenzhen Technology University 于 2026-12-06 下载。
- 覆盖范围：覆盖足式机器人（四足+人形）的硬件、运动控制、自主导航与表征、数据与仿真、实际应用，另有伦理和政策经济两节。足式专门，但不是专讲自适应/鲁棒性/故障的综述：sim-to-real、安全、仿真缺陷只是几段话；执行器故障、跌倒恢复、不确定性估计几乎没有专节。
- 本卡读法：精读 Locomotion（p.3 末–p.5 首）、Data and Simulations（p.7–8）、Conclusion（p.11–12）；略读 Hardware、Autonomy and Representations、Real-World Applications；Ethics 与 Policy and Economics 只扫读（与我们领域无关）。正式版同样是双栏，个别段落被提取成"左右栏交错"，本卡引文都取自连续段落。本卡由旧卡（arXiv 作者版）升级而来，改动清单见文末"与旧卡的差别"。

## 1. 这篇综述怎么给方法分类
- 它的章节（无编号，按标题名引用；正式版为全大写标题）：INTRODUCTION（p.1）→ HARDWARE（p.1 末–p.3，图 1 在 p.2）→ LOCOMOTION（p.3 末–p.5 首；从经典模型控制到 RL；sim-to-real；安全；奖励与训练效率；"dexterous semantic locomotion"，图 2 在 p.5）→ AUTONOMY AND REPRESENTATIONS（p.5–7，图 3 在 p.6）→ DATA AND SIMULATIONS（p.7–8，图 4 在 p.7）→ REAL-WORLD APPLICATIONS（p.8–10，图 5 在 p.9）→ ETHICS（p.10）→ POLICY AND ECONOMICS（p.10–11）→ CONCLUSION（p.11–12）。
- 它不按"适应/鲁棒/恢复"组织，所以对应我们的 M 节点要自己拆：
  - Locomotion 里的 sim-to-real 段 → M1 域随机化、M2 执行器建模/系统辨识、M6 在线估计；
  - 同段的 student-teacher/privileged information → M4；
  - MPC 与 RL 的混合 → M8；
  - 安全验证段 → M9；
  - 参考动作模仿 → M13；
  - 地形与视觉/语义感知 → M17；
  - Autonomy 里的 VLA/大行为模型/导航基础模型 → M15；
  - 轮足、故障、不确定性估计在正文里没有对应章节（见第 6 节）。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表；括号里的数字是**正式版**的参考文献编号，与 arXiv 作者版的编号不同，对照见文末。）

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M2 执行器建模/系统辨识 | "System identification of the actuator models (11) enabled the learned policies to transfer zero-shot to real hardware."（Locomotion，p.4）。Data and Simulations（p.7）又把"learned residual models (11, 78)"与"accurate system identification (114)"列为缩小 sim-to-real 差距的有效手段 | Hwangbo et al., "Learning agile and dynamic motor skills for legged robots", Sci. Robot. 4(26), eaau5872, 2019，DOI 10.1126/scirobotics.aau5872 [综述引用，ref 11]；Miller et al., "High-Performance Reinforcement Learning on Spot: Optimizing Simulation Parameters with Distributional Measures", ICRA 2025（链接未核）[综述引用，ref 114]；He et al., "ASAP: Aligning Simulation and Real-World Physics for Learning Agile Humanoid Whole-Body Skills", RSS 2025（链接未核）[综述引用，ref 78] | 称它是 sim-to-real 的"key enablers"之一；没有单独讨论执行器模型的局限 |
| M1 域随机化 | "Domain randomization (12) yields policies that are resilient to variations, although at the cost of optimality, because the learned behavior is an average solution not tailored to the specific robot and environment (58)."（Locomotion，p.4） | Tan et al., "Sim-to-Real: Learning Agile Locomotion For Quadruped Robots", RSS 2018 [综述引用，ref 12]；Tobin et al., "Domain randomization for transferring deep neural networks from simulation to the real world", IROS 2017 [综述引用] | 优点：得到对参数变化稳健的策略；缺点：得到的是"平均解"，牺牲最优性（见第 3 节 L2） |
| M6 在线估计/域自适应 | "Domain adaptive policy learning (39, 40) addresses this shortcoming by continuously estimating system parameters online, allowing the robot to adapt to its environment and better cope with sensor noise and uncertainties in the real world."（Locomotion，p.4） | Kumar et al., "RMA: Rapid Motor Adaptation for Legged Robots", RSS 2021 [综述引用，ref 40]；Miki et al., "Learning robust perceptive locomotion for quadrupedal robots in the wild", Sci. Robot. 7(62), eabk2822, 2022，DOI 10.1126/scirobotics.abk2822 [综述引用，ref 39] | 只用一句话带过，作为对 DR"平均解"缺点的补救；没有展开估计是否可信（见 L10 说明） |
| M4 特权学习/教师-学生 | 用特权信息训练教师再蒸馏给学生，是为解决 PPO 样本效率低、探索难（Locomotion，p.4，参考文献 39, 58, 68, 69） | Lee et al., "Learning quadrupedal locomotion over challenging terrain", Sci. Robot. 5(47), eabc5986, 2020，DOI 10.1126/scirobotics.abc5986 [综述引用，ref 58]；Chen et al., "Learning by Cheating", CoRL 2019 [综述引用，ref 68]；Miki et al. 2022（同上） | 该段结尾说"学习样本少、真机适应"的挑战仍然存在（见第 3 节） |
| M8 学习+模型基 | MPC 受实时性限制，模型表达力不足，所以"MPC methods have motivated the development of hybrid systems"（Locomotion，p.4） | Jenelten et al., "DTC: Deep Tracking Control", Sci. Robot. 9(86), 2024，DOI 10.1126/scirobotics.adh5401 [综述引用，ref 54] | 把混合系统当作 RL 时代 MPC 的延续；没有展开对比 |
| M9 安全与约束 | 验证和认证安全策略仍是开放问题；常见路线有 HJ 可达性、控制障碍函数、Lyapunov 稳定性（Locomotion，p.4，综述见 ref 87）；约束 RL 在奖励设计里提到一句 | Brunke et al., "Safe Learning in Robotics: From Learning-Based Control to Safe Reinforcement Learning", Annu. Rev. Control Robot. Auton. Syst. 5, 2022 [综述引用，ref 87]；Hsu et al., "Sim-to-lab-to-real: Safe reinforcement learning with shielding and generalization guarantees", Artificial Intelligence 314, 2023 [综述引用]；Agrawal & Sreenath, "Discrete control barrier functions for safety-critical control of discrete systems with application to bipedal robot navigation", RSS 2017 [综述引用]；Chane-Sane et al., "CaT: Constraints as Terminations for Legged Locomotion Reinforcement Learning", IROS 2024 [综述引用] | 明确说形式化安全保证与实际可达行为之间"a substantial gap"（见第 3 节 L5）；安全一词在这里指"策略的形式化安全保证"，不涉及硬件故障 |
| M11 跌倒恢复 | 只出现一次：RL 仿真训练的策略"(55) and fall recovery strategies (56)"（Locomotion，p.4）；另有一句形态学说明"Adding legs increases coordination demands but expands the space of recovery maneuvers"（p.4） | Huang et al., "Learning Humanoid Standing-up Control across Diverse Postures", RSS 2025 [综述引用，ref 56]（唯一对应跌倒/起身的引用，是人形不是四足） | 只当作 RL 成功案例之一，没有评价 |
| M13 运动先验/模仿 | 用人/动物参考动作得到多样步态或敏捷动作，可简化奖励调参、增强自然度（Locomotion，p.4） | Li et al., "Learning Agile Skills via Adversarial Imitation of Rough Partial Demonstrations", CoRL 2023 [综述引用]；Peng et al., "DeepMimic: example-guided deep reinforcement learning of physics-based character skills", ACM TOG 37(4), 2018，DOI 10.1145/3197517.3201311 [综述引用] | 偏正面；重点在人形 |
| M17 感知运动 | 沿"盲走→几何感知→视觉/语义"发展；作者提出"dexterous semantic locomotion"作为新范式（Locomotion，p.4 末–p.5 首，图 2，p.5） | Miki et al. 2022（同上）；Hoeller et al., "ANYmal parkour: Learning agile navigation for quadrupedal robots", Sci. Robot. 2024 [综述引用]；He et al., "Attention-based map encoding for learning generalized legged locomotion", Sci. Robot. 10(105), eadv3604, 2025 [综述引用] | 把语义理解与灵巧落脚看作当前前沿与缺口 |
| M15 基础模型 | Autonomy 里的 VLA、大行为模型、导航基础模型，能从少量示教学会行为（p.7） | Kim et al., "OpenVLA: An Open-Source Vision-Language-Action Model", CoRL（年份核对：未核）[综述引用]；Gemini Robotics Team, "Gemini Robotics: Bringing AI into the Physical World", arXiv:2503.20020, 2025 [综述引用]；Bjorck et al., "GR00T N1: An open foundation model for generalist humanoid robots", arXiv:2503.14734, 2025 [综述引用] | 评价：模仿学习式导航在鲁棒性、可解释性上仍落后于经典方法（见第 3 节 L13） |
| M14 学习式动力学模型（弱） | 只在导航里提到：学一个前向动力学模型来编码可通行性，不做显式场景表示（Autonomy，p.6，ref 102）；以及神经增强物理引擎有望覆盖仿真里建模不好的长尾失效（Data and Simulations，p.8，ref 123） | Roth et al., "Learned Perceptive Forward Dynamics Model for Safe and Platform-aware Robotic Navigation", RSS 2025 [综述引用，ref 102] | 不是世界模型 RL，只是导航里的预测模型；证据弱 |
| M16 轮足混合 | 正文没有讨论。只在参考文献 103 出现，且是被放在"导航策略 RL"的引用串"(103–105)"里（Autonomy，p.6；参考文献表在 p.14） | Lee et al., "Learning robust autonomous navigation and locomotion for wheeled-legged robots", Sci. Robot. 9(89), 2024，DOI 10.1126/scirobotics.adi9641 [综述引用，ref 103] | 无评价（见第 6 节） |

## 3. 局限与开放问题（原文引文）
该综述没有专门的"局限"章节，下列引文来自 Locomotion 与 Data and Simulations 两节的论述。

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L5, M9 | "In general, verifying and certifying the safety of control policies for legged robots remains an open problem." | Locomotion, p.4 | 学习得到的足式策略，目前还没有成熟办法去验证和认证它的安全。 |
| L2, M1 | "Domain randomization (12) yields policies that are resilient to variations, although at the cost of optimality, because the learned behavior is an average solution not tailored to the specific robot and environment (58)." | Locomotion, p.4 | 域随机化换来对参数变化的稳健，但代价是策略成了"平均解"，对具体的机器人和环境并不最优。 |
| L4, L8 | "yet the challenge of learning from limited data and real-world adaptation persists. Sample-efficient alternatives, such as off-policy (70, 71) or offline RL methods (72, 73), have not yet proven effective in this domain." | Locomotion, p.4 | 样本少、真机适应的难题没有解决；更省样本的 off-policy 与离线 RL 在足式上还没证明有效。 |
| L7 | "RL often requires extensive reward shaping to produce locomotion behaviors." | Locomotion, p.4 | 奖励函数仍要大量人工调整。 |
| L1 | "Approximations in physics modeling and visual rendering introduce a sim-to-real domain gap, limiting direct transfer of learned policies to hardware." | Data and Simulations, p.7 | 仿真里物理和渲染的近似造成 sim-to-real 差距，策略不能直接搬到真机。 |
| L2, L14 | "Designing environments and modeling system uncertainties that expose the robot to a sufficiently diverse range of scenarios remains a manual and brittle process." | Data and Simulations, p.8 | 设计仿真环境、建模系统不确定性靠人工，而且脆弱，所以随机化范围的覆盖没有保证。 |
| L14 | "Many situations are still beyond the reach of current simulators, for instance, entanglement of feet in vegetation, locomotion on deformable terrain, or the presence of semantically rich, cluttered environments." | Data and Simulations, p.8 | 脚被草缠住、软地形、杂乱语义环境等，现有仿真仍然做不出来。 |
| L6 | "a major bottleneck for researchers is the lack of standardized, shared benchmarks and practices. Most sim-to-real studies rely on customized hardware, making systematic comparison difficult" | Data and Simulations, p.8 | 缺统一基准；多数 sim-to-real 研究用各自定制的硬件，难以系统比较。 |
| L3, L10（弱） | "especially in the long tail of unpredictable edge cases where legged robots must operate robustly" | Data and Simulations, p.7 | 新增：作者把"长尾的不可预料边角情形"当作数据收集难点，这与分布外问题同构，但这里只是描述，没有给出方法或评测。 |
| L13, M15 | "current navigation methods based on the imitation learning paradigm still lag behind classical approaches in terms of robustness and interpretability" | Autonomy and Representations, p.7 | 基于模仿学习的导航，在鲁棒性和可解释性上还不如经典方法。 |

## 4. 作者点名的未来方向（原文引文）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L1, L14 | "Bridging the gap between simulation and real-world data will play a central role in advancing legged robotics." | Data and Simulations, p.8 | 把仿真数据与真实数据衔接起来，是下一步推进的核心。 |
| M14, L14 | "Neural-augmented physics engines (123) could better capture complex dynamics, extending coverage of long-tail failure modes that remain poorly modeled today." | Data and Simulations, p.8 | 用神经网络增强物理引擎，覆盖现在仿真里建不好的长尾失效情形。 |
| M9, L5 | "motivating ongoing research in hybrid systems, and providing statistical safety guarantees." | Locomotion, p.4 | 安全方面的方向：混合系统，以及给出"统计意义上的"安全保证。 |
| L1, M7 | "Meeting these challenges may require rethinking the sim-to-real paradigm, moving beyond rigid-body simulation, and developing new learning-based control algorithms." | Conclusion, p.11 | 结论把 sim-to-real 范式本身列为需要重新思考的对象；这里指的"挑战"是双足的精确落脚与环境理解，不是故障鲁棒性。 |
| M15, L3 | "a key unsolved challenge toward autonomy and general-purpose robots is learning from diverse data sources and integrating the right inductive biases to handle the complexity of the real world" | Conclusion, p.11 | 从多源数据学习并加入合适的归纳偏置，是通向通用机器人的关键未解难题。 |

## 5. 与上一篇综述相比
由主编者补。可先写的差异（来自本文自身）：本文不是围绕"适应/鲁棒性"，而是一篇覆盖硬件、控制、自主、数据、应用、伦理、政策的宽口径综述。对我们领域的新增价值在于：(1) 给出"sim-to-real 的 key enablers 就是执行器建模 + 域随机化 + 在线域自适应"的权威简述；(2) 指出形式化安全保证与实际行为之间仍有大缺口；(3) 指出仿真覆盖不全与缺乏统一基准，且主要论点是"缺共享基准"。对故障、跌倒恢复、不确定性、轮足几乎没有新信息。

## 6. 对我们领域的空白说明
- M12 执行器故障/损伤容错、L16 足式单执行器故障后继续走、M12W 轮足执行器故障容错：未提及。正式版正文中 "fault" 0 次，"damage" 0 次，"malfunction" 0 次，参考文献标题中也没有；"failure" 仅 1 次且在仿真语境（Data and Simulations，p.8，"long-tail failure modes"，指仿真里建不好的长尾情形，不是硬件故障）。Hardware 一节（p.1 末–p.3）只谈执行器的转矩、背驱、成本、耐久性（如 p.3 液压的维护成本、触觉皮肤耐久性差），没有故障后的控制。专项检索计数见下方 6b。
- M11 跌倒恢复、L17 四足跌倒后起身：只一笔带过。Locomotion（p.4）把"fall recovery strategies (56)"列为 RL 能做的技能之一，唯一对应引用是人形站起（Huang et al., RSS 2025）；另一句说腿多会"expands the space of recovery maneuvers"。无四足起身、摔后评测、恢复后接回行走的讨论。（相关的 L11 多技能整合：Locomotion 有一句说把多技能蒸馏进单一策略仍是开放问题，原文意思是 "distilling multiple skills or policies into a single policy remains an open problem"，该句在正式版 p.4 是连续文字，本次已核到并可逐字引用，见文末"与旧卡的差别"第 5 条。）
- M10 不确定性/OOD 检测、L10 不知道自己估得是否可信、L10a 自信地估错/原因误判：未提及不确定性量化、集成、OOD 检测。"uncertain*" 正文共 3 次（p.4 两次：MPC 一段 "stochasticity and uncertainty of real-world interactions"、域自适应一段 "uncertainties in the real world"；p.8 一次："modeling system uncertainties"），三处都不是"策略给出自身不确定性"的意思。"out-of-distribution"/OOD/"epistemic"/"aleatoric"/"ensemble"/"confidence" 均 0 次。MPC 那段与域自适应那段都没有讨论估计错了怎么办。
- M16 轮足混合、L12 轮足研究不足、L12a 轮足鲁棒性系统评测：几乎未提及。正文中 "wheel*"（剔除 "flywheel"）共 3 次：引言 p.1 "Compared with wheels, legs allow stepping over obstacles ..."、Real-World Applications 开头 p.8 把足式描述为轮式机器人在崎岖地形运重物的替代方案、同一节 p.10 讲太空探索时 "quadruped platforms propose alternative strategies ... where wheeled rovers might be inappropriate, such as caves or craters"（旧卡漏记了这第三处）。"wheeled-legged" 正文 0 次，只在参考文献 103（Lee et al., Sci. Robot. 2024，参考文献表在 p.14）出现，且作为导航 RL 的引用之一，无评述；综述自己也没指出"轮足研究不足"。
- M9 安全与约束、L5 缺乏安全保证：有，但限于"形式化安全验证"（HJ 可达性、CBF、Lyapunov），明确说是开放问题（p.4）。没有 safe fallback、复位、保护机制、真机试错的内容。
- L9 真机试错风险：未提及（只在 Hardware 里涉及硬件耐久，没有"训练/微调损坏机器人"的讨论）。p.10 太空探索一句写 "reliability, remain major challenges"，指的是整机可靠性，没有展开。
- L6 评测与基准：有。p.8 明确说 "lack of standardized, shared benchmarks and practices"，且仿真比较不够，因为不能反映真机迁移；但这里是一般性的 sim-to-real 比较，并未涉及鲁棒性、故障或轮足的评测。
- L15 多因素同时变化/复合故障：未提及。
- M3 对抗/鲁棒 RL、M5 元学习、M7 真机微调/持续学习：未提及（"real-world adaptation persists"只作为挑战一句话，没有方法）。
- 评价：对我们领域的价值是：(1) 一份 ETH RSL 视角的 sim-to-real 现状总结（系统辨识 + DR + 在线适应）；(2) 对安全、仿真覆盖、基准缺失的权威表述。不是适应、故障、恢复、不确定性、轮足的来源。

### 6b. 专项检索（正式版 PDF；正文 = p.1–12 的 REFERENCES 之前，参考文献 = p.12–15）
| 关键词组 | 命中数与页码 | 原文说了什么 |
|---|---|---|
| redundan*、over-actuat*、functional redundancy | 0 | 未提及 |
| control allocation / reallocation / effectiveness matrix | 0（"allocation" 正文 1 次，p.10 伦理里 "allocation of responsibility"，无关） | 未提及 |
| actuator fault / failure / loss of effectiveness / lock / stuck / damage / malfunction | "fault" 0；"damage" 0；"malfunction" 0；"failure" 1（p.8）；"lock/stuck" 只命中 "unlock(s)"、"blocks" 等无关词；"breaks down" 1（p.10 伦理，机器人坏了会让用户情感受伤，非技术内容） | 唯一技术性命中：p.8 "extending coverage of long-tail failure modes that remain poorly modeled today"（仿真长尾失效）。"actuator" 本身在 p.1–5 出现约 18 次，全部是硬件设计与 sim-to-real 的执行器模型，没有故障 |
| wheel*、wheeled-legged、in-wheel、rover | wheel*（不含 flywheel）3：p.1、p.8、p.10；wheeled-legged 正文 0，参考文献 1（ref 103，p.14）；in-wheel 0；rover 2：p.9（图 5 说明 "JPL ATHLETE rover"）、p.10 | 见第 6 节 M16 一条。"flywheel" 2 次（p.7、p.8，指数据飞轮）与轮子无关 |
| legged / quadruped / hexapod / walking / locomotion | 全文高频（约 217 次含参考文献）；"hexapod" 仅引言里的历史机器人 | 综述主题本身，见第 1 节。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0；"detect*" 正文 3，全在 Hardware（p.3：LIDAR "light detection and ranging"、"can detect touchdown and liftoff events"、"slip detection"） | 只与传感器相关，无故障诊断 |
| false alarm / misdiagnos* / missed detection / detection delay / FDI | 0；"delays" 1（p.7，"system delays" 作为数据收集噪声） | 误诊代价：未提及 |
| learning-based / reinforcement learning FTC | RL 在全文大量出现，但 "RL + 容错/故障" 0 | 未提及 |
| uncertainty / OOD | "uncertain*" 正文 3（p.4×2、p.8×1），参考文献标题 1（p.12，"uncertain localization"）；OOD/"out-of-distribution" 0 | 见第 6 节 M10 一条 |

## 7. 可信度标注
- **版本**：本卡读的是**正式排版版**（Science Robotics 11(116):eaee0787，2026-07-29，PDF 17 页）。旧卡读的是 arXiv 2607.28952v1 作者版（20 页）。两版正文逐字一致（见"与旧卡的差别"中的核对方法），差别主要在参考文献编号与页码。
- 引文均为单个连续段落内的逐字复制，并与正式版提取文本（`R_P04.txt`）逐条做了归一化比对（大小写、空白、连字符断行、参考文献编号括号）；引文内的参考文献编号按**正式版**保留。
- 页码为正式版 PDF 页码（= 页眉 "n of 16"）；Hardware 小节从 p.1 末尾开始，正文在 p.3，图 1 单独占 p.2。
- 6b 的计数用脚本在提取文本上统计，连字符断行的词（如 "de- tection"）可能漏计，已对 "detect*" 手工补足；其余 0 命中的关键词再用了断行与大小写变体复查。
- 未核：Kim et al. OpenVLA 年份；ref 130（Barkour 基准）标题在文本中被排版打断，没有用作代表论文。正式版 p.16 声明写作中使用了生成式 AI 改善语法与润色（"Generative AI technology was used in the preparation of this document to improve grammar and refine text."），这是作者声明，不影响内容判断，仅记录。
- 综述里的 "key enablers" 等评价是作者观点，不是实验证据。

## 与旧卡的差别
旧卡所读为 arXiv 2607.28952v1 作者版（20 页，页眉为 preprint for Science Robotics 字样）；本次升级读正式排版版（17 页）。核对方式：把旧卡里全部英文引文逐条拿到正式版文本中比对；另对 fault/failure/damage、wheel*、uncertain*、redundan*、OOD 等关键词在两版文本上各计一次数。整本逐段 diff 在 arXiv 版文本上不可靠（双栏提取交错），所以"没有改动其他段落"只对旧卡实际用到的引文和关键词成立。

1. **页码全部重定位**（旧 arXiv 页 → 正式版页）：Locomotion 一节的 sim-to-real（系统辨识、域随机化、域自适应）、安全、RL 奖励、教师-学生、跌倒恢复、MPC 一段：旧 p.5 → 新 p.4；"dexterous semantic locomotion"：旧 p.4–5 → 新 p.4 末–p.5 首（图 2 在 p.5）；Autonomy 的 forward dynamics 与轮足引用串：旧 p.6 → 新 p.6（不变）；模仿学习导航落后经典方法：p.7 → p.7（不变）；Data and Simulations 的 "Approximations in physics modeling"：p.7 → p.7（不变）；"Designing environments"、"Many situations are still beyond the reach"、"Bridging the gap"、"Neural-augmented physics engines"、"lack of standardized, shared benchmarks"：旧 p.7 或 p.8 → 全部 p.8；Conclusion 两句：旧 p.12 → 新 p.11；Hardware：旧 p.2–3 → 新 p.1 末–p.3（图 1 在 p.2）；轮式机器人一句（Real-World Applications 开头）p.8 不变。
2. **章节名**：正文内容不变，但正式版小节标题为全大写（INTRODUCTION、HARDWARE、LOCOMOTION 等）；旧卡按小写标题名引用，仍可对应。
3. **英文引文逐条核对结果**：旧卡所有英文引文在正式版文本里的**措辞完全一致**（忽略连字符断行）；唯一差别是括号里的参考文献编号变了（正式版编号整体前移，旧 arXiv 版 → 正式版）：域随机化 (62) → (58)；域自适应 (43, 44) → (39, 40)；跌倒恢复 (59)(60) → (55)(56)；off-policy (74, 75) / 离线 RL (76, 77) → (70, 71) / (72, 73)；residual models (11, 82) → (11, 78)；system identification (118) → (114)；neural-augmented physics engines (127) → (123)；教师-学生引用 (72, 62, 43, 73) → (68, 58, 39, 69)；轮足导航论文 ref 107 → ref 103（正文 "(103–105)"，参考文献表 p.14）。第 2–4 节的引文已改为正式版编号。
4. **旧卡的一处不精确**：旧卡称轮子只出现在引言和应用段开头；实际还有第三处（p.10，太空探索 "wheeled rovers might be inappropriate, such as caves or craters"），已补入第 6 节与 6b。
5. **旧卡一处"未能逐字引用"现已核实**：旧卡写 Locomotion 里"多技能蒸馏进单一策略仍是开放问题"一句因双栏交错无法引用；正式版 p.4 该句连续可读：原文为 "Today, many approaches require procedurally complex multi-stage training (78, 82), and distilling multiple skills or policies into a single policy remains an open problem (82, 83)."（可映射到 L11；括号中的编号为正式版编号）。
6. **新增条目**：第 3 节增加一条 L3/L10 弱相关的 p.7 引文（"long tail of unpredictable edge cases"），旧卡未收；第 6 节新增 6b 专项检索表（旧卡只有散落的文字判断）。
7. **旧卡"故障 0、不确定性 0"的说法核对**：故障方面确认——正式版正文 fault、damage、malfunction 均为 0，"failure" 1 次且是仿真长尾失效，不是硬件故障。不确定性方面需要更正表述：旧卡的结论"未提及不确定性量化/OOD"成立（OOD、epistemic、aleatoric、ensemble、confidence 均 0），但字面上 "uncertain*" 并非 0，正文有 3 次（p.4×2、p.8×1）；旧卡第 6 节已引到其中两处，本卡补全第三处并给出页码。
8. **新增版本信息**：投稿 2025-11-21、接收 2026-07-07、发表 2026-07-29（p.16）；致谢中有生成式 AI 用于润色的声明；作者贡献分工（p.16：Hardware 由 Park 写，Data and Simulation 由 Mittal 写，Locomotion/Autonomy/Conclusions 主要由 Frey 与 Mattamala 写）。
9. **未变的结论**：第 1、5、6 节对"该综述不是适应/故障/恢复/不确定性/轮足的来源"的判断不变；方法族表中的代表论文列表不变，仅更新了编号。
