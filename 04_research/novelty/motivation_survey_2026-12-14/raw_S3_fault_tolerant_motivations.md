# S3 原始材料：学习式容错 / 损伤恢复运动控制的动机、故障组合处理、结构复用（2026-12-14）

只记事实，不判断创新性、不给方向建议。检索词只用主题词。

## 0. 做法与阅读程度说明

- 取全文方式：从 arxiv.org/pdf/<id> 下载 PDF，用 pdftotext 转文本，再在文本里读摘要+引言，并用关键词（combination / combinatorial / exponential / symmetr / mirror / sample efficien / training cost / unseen / shared / each leg / coverage 等）检索全文，读命中处上下文。Cully 2015、Chen T-ASE（作者主页 PDF）、CFP（PMLR 官方 PDF）同样取自可直接打开的 PDF。
- 下面"原文摘录"都是从转出的文本里复制的，转换可能丢连字符/特殊符号；未改词。章节名按我看到的位置标注（摘要 / 引言 / 相关工作 / 方法 / 实验 / 局限 / 结论）。
- "FULL TEXT" = 我打开了全文并读了摘要、引言、与故障设置/实验设置/局限相关的段落，加关键词全篇检索；**不等于逐字读完每一页**。"ABSTRACT ONLY" = 只看到摘要/题录。
- 摘录里的 `[n]` 是原文引用号。

## 1. 先看这里：与 M1 / M2 / 结构复用最相关的陈述（按"原文有没有这么说"排）

| 论文 | 原文说了什么（摘要，详见各卡片） | 属于 |
|---|---|---|
| SGMA, arXiv 2502.01521 | 把"关节失效"等任务变化的随机化称为样本低效，用对称变换从"左前腿某关节失效"的数据生成"其他腿关节失效 / 右髋失效"的训练经验，少用环境交互 | 对称复用 + 训练效率（M2 同向），关节失效，单关节，非轮足 |
| MoE-FT, arXiv 2606.25965 | "As the number of fault conditions increases ... representational interference and reduced learning efficiency"；用左右对称把评测的故障条件缩成 4 种；承认专家数增加时样本效率下降，"may require ... more sophisticated parameter-sharing strategies among experts" | 组合数增长（M1 沾边）+ 对称减评测量 + 样本效率 + 提到参数共享为未来方向 |
| ReLimb, arXiv 2612.08960 | 左右镜像等变（输出与镜像输入下输出取平均）；单腿损伤只在左侧训练，右侧不训练直接测；轮足 16 电机，1–2 腿，行驶中 | 对称复用（整体网络，非逐腿共享网络）；未写组合数/样本效率动机 |
| FT-WBC, arXiv 2606.24466 | 局限里写"concurrent multi-joint failures, where the possible fault combinations become high-dimensional" | 只在局限里提到组合数高维，未解决 |
| AcL, arXiv 2503.21401 | "Training all fault cases within a single model may result in gaits that do not correspond to specific faults..." 因此逐故障训教师再蒸馏 | 与"一个普通网络练所有组合"主张**方向相反**的陈述 |
| Hou ICRA 2024, 2402.08996 | 混训（mix）策略在 weak 环境"hardly learned anything"，原因归为"a single network struggled to master two significant skills within distant distributions" | 单网络混训失败的观察（不是组合数论证） |
| Saving the Limping, 2210.00474 | "The consideration of too many environment states can significantly slow down the training process, or even cause convergence failures." | 训练变慢的一般性陈述（环境状态多，非故障组合数） |
| Cully 2015 / Allard 2022 | "require a pre-programmed contingency plan for every type of potential damage, an impracticality"；Allard：多技能的多样性导致"intractable exponential growth of the number of required solutions"，用分层（底层是单腿控制器库）缓解 | 六足，行为库/质量多样性，非 RL 策略网络 |
| Joint-Health-Aware, 2610.41348 | 枚举评测全部退化组合：Walker 0–3 个关节 1,545 个条件/任务；Go2 1–8 个关节每个 d 取 256 种 | 只是评测枚举，未写动机性陈述 |

没有找到任何一篇同时满足"逐腿共享权重的网络 + 任意多电机失效 + 把组合数爆炸或训练效率作为动机"。（范围：本检索员读到的文本；见 §5。）

---

## 2. 逐篇卡片

### 2.1 Saving the Limping: Fault-tolerant Quadruped Locomotion via Reinforcement Learning
- 标识：arXiv 2210.00474（v3, 2023-09-07）；URL https://arxiv.org/abs/2210.00474；出处：作者 NVAITC / NTU，正式出版处本次未核（arXiv 版）；2022。
- 平台：Unitree A1，Isaac Gym。
- 方法：teacher-student RL；仿真里随机注入关节锁死（FailureEnv），学生用板载传感器；零样本迁移到真机。
- 作者动机（引言）："Quadrupeds are normally deployed in remote uncontrolled environments [4], where accidents could happen at any time to cause potential critical hardware failures to the physical device, e.g., joint locking, free swinging, broken brackets." / "Therefore, it is important for the onboard controller to be robust against the hardware failures and bring the quadrupeds back home safely."
- 作者挑战（引言）："How to cope with hardware failures at runtime without disruption to the system is still an unsolved problem. It is challenging to grant the quadrupeds the capability of handling hardware failures automatically." / "even different situations of the same failure type (e.g., joint locking) need to be modeled separately [13], making them more difficult to generalize and scale to different failure types and hardware configurations." / "First, it is impossible to simulate every possible environment state where hardware failures could occur, even with the domain randomization technique [15]. The consideration of too many environment states can significantly slow down the training process, or even cause convergence failures."
- 故障：关节锁死（限位覆盖）；训练时随机选关节；定量到单关节；"We further lock multiple joints for FailureEnv policy and the quadruped can still safely move forward even this situation is never seen during the training."（结论前一节，仅定性）。未写训练的组合总数。
- 组合数/覆盖/样本效率/对称：组合数增长——no statement found。覆盖——"The randomized failure in simulation helps to train a generalized agent that can handle various joint locking scenarios in the real world, instead of certain pre-definded cases."（贡献 (1)）。对称/镜像/逐腿复用——no statement found。样本效率：见上"too many environment states ... slow down the training"（环境状态而非故障组合）。
- 代码：全文检索 "github|code" 未见链接。阅读：FULL TEXT。
- 标签：方法重合 否（no statement of sharing/symmetry）；M1 部分（"too many environment states ... slow down the training"，对象是环境状态，不是故障组合）；M2 无陈述；问题重合 部分（四足、锁死、运行中、主要单关节；非轮足、非零力矩）。

### 2.2 Okamoto et al., Reinforcement Learning with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control（ACDR）
- 标识：arXiv 2111.10005（2021-11-19）；URL https://arxiv.org/abs/2111.10005；出处：Chiba University（会议名本次未核）；2021。
- 平台：四足（仿真）。
- 方法：随机选一条腿 l，其故障执行器输出乘系数 k~Uni(L,U)；自适应课程（hard2easy）+ 动力学随机化，训练单一策略，不需故障检测与策略切换。
- 作者动机（引言）："fault-tolerant control is critical for robots working in remote or extreme environments such as disaster sites [7] because such robots can often not be repaired onsite."
- 作者挑战（引言）："these studies assume that the robots can detect internal failures and switch their policies according to the failures. Such robots require an additional module for diagnosing internal failures along with a module for control. In this context, robot systems designed for detecting all possible failures may be prohibitively complex [10]."
- 故障：执行器输出缩放（部分到完全）；引言写 "even if several actuators in the robot legs fail"，方法里是"一条腿的故障执行器"；具体训练/测试条件数我没有从文本里提到。
- 组合数/覆盖/样本效率/对称：no statement found（检索命中仅有 "combination of curriculum learning and dynamics randomization"、参考文献 "Learning locomotion: symmetry and torque limit considerations"，与本问题无关）。
- 代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 否；M1 无陈述；M2 无陈述；问题重合 部分（四足执行器失效；单腿）。

### 2.3 Random Joint Masking（Kim, Shin, Kim）
- 标识：arXiv 2403.00398；URL https://arxiv.org/abs/2403.00398；出处：ICRA 2024（按已有清单；本次仅核 arXiv 版）；2024。
- 平台：Unitree Go1（真机，室内外）。
- 方法：随机关节掩码（力矩与动作置零）模拟零力矩/锁死，关节状态估计器（教师-学生），渐进课程，"single network" 同时做正常步态和多种受损步态。
- 作者动机（引言）："the locomotion ability can be impaired by external accidents ... and internal hardware issues, such as joint malfunction and locking. ... Therefore, it is necessary to maintain robust locomotion ability even with impaired joints to ensure the safety of the robot itself and humans."
- 作者挑战（引言）："The main difficulty for fault-tolerant locomotion is that the locomotion strategies vary according to the damaged joint positions and status." / "Therefore, we need to cover the diverse malfunction scenarios of joint positions and status to achieve comprehensive locomotion ability with impaired joints."
- 故障：零力矩或锁死；每次一个受损关节（"joint mask value ... 0 is normal, 1 to 12 indicates each impaired joint condition"，方法脚注）；即 12 关节 × 若干状态；多关节同时失效——no statement found（脚注的 mask 值为单个标号）。
- 组合数/覆盖/样本效率/对称：覆盖见上"cover the diverse malfunction scenarios"；组合数增长、对称、逐腿复用、样本效率——no statement found（相关工作里只提 Rudin 等"缩短训练时间"，非本文论点）。
- 代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 否（单个共享网络但不按腿共享）；M1 无陈述；M2 无陈述；问题重合 部分（单关节零力矩，四足，非轮足）。

### 2.4 Hou et al., Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped robots
- 标识：arXiv 2402.08996；URL https://arxiv.org/abs/2402.08996；出处：ICRA 2024；2024。
- 平台：SOLO8（每腿 2 个关节），Isaac Gym，真机。
- 方法：同时训练 health / power loss / locking 三个任务策略（共享的分层结构，故障判别器切换），"symmetric reflection initialization"（把健康状态的对称反射成故障环境的初始状态，**不是左右腿镜像网络**）。
- 作者动机（引言）："Preemptively equipping robots with effective policies to autonomously handle unforeseen failures can significantly reduce labor-intensive maintenance costs and mitigate both direct and indirect economic losses."
- 作者挑战（摘要）："Typically, controllers lack the capability to actively sense the condition of their own joints and take proactive actions. Maintaining the original motion patterns could lead to disastrous consequences..."
- 故障：断电（weak）与锁死（limit）；同一条腿的两个关节同时（"a single leg experiences concurrent joint faults in two joints"）；3 个任务；没有未见组合的测试陈述。
- 组合/样本效率/对称：实验分析："The mixed strategy hardly learned anything in the weak environment. ... In our further investigation, we found that a single network struggled to master two significant skills within distant distributions."（实验 Analysis）。"reflection" 的作用：消融显示去掉后高速步态转换成功率下降（"the proposed reflection technique is indeed necessary during the first training stage"）。组合数增长、逐腿复用——no statement found。
- 代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 否；M1 无陈述（只有"混训单网络学不会"的观察）；M2 无陈述；问题重合 部分（SOLO8，单腿双关节）。

### 2.5 AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control（Xu, Cheng, Shen, Zhao…）
- 标识：arXiv 2503.21401；URL https://arxiv.org/abs/2503.21401；出处：预印本；2025。
- 平台：Unitree Go2（真机，单/双关节）。
- 方法：11 个故障情形各训一个教师；学生（RNN 编码器输出腿级故障码 + 解码器）用"风格奖励"跟随教师；训练中每 300 步切换故障。
- 作者动机（引言）："quadrupeds may encounter faults that cannot be immediately repaired, requiring them to continue their tasks despite the malfunction."
- 作者挑战（引言）："Most methods address only single-motor failures and lack scalability for more complex failure scenarios [13]." / "When a quadruped experiences multiple faults, it must adapt to different gaits tailored to each specific fault scenario. ... This necessitates fine-tuning each gait for natural, real-world performance. Training all fault cases within a single model may result in gaits that do not correspond to specific faults, potentially causing instability or erratic behaviors, especially when two legs fail simultaneously. Furthermore, training separate policies for each fault case and deploying them requires high-level coordination, either through an independent estimator or manual settings, limiting the generalization of the approach."
- 故障：零力矩；"up to four faulty joints across one or two legs"；11 类（"Quadruped with teacher policies deployed in Gazebo for all 11 cases"）；"For each leg, with one or two faulty joints, there are six possible fault scenarios."（图注）。未见组合测试的陈述。
- 组合/样本效率/对称：对"全部故障放进一个模型"的看法见上（反对）；样本效率——no statement found（有一句泛泛的"requiring relatively short training times"）；对称/镜像用于减少情形数——no statement found（只在谈运动时说"symmetric"）。
- 代码：README 页声明"code will be made available after the paper is accepted"。阅读：FULL TEXT。
- 标签：方法重合 否；M1 无陈述（反向陈述：单模型训所有故障可能得到不对应的步态）；M2 无陈述；问题重合 部分（四足，多关节零力矩，≤4 关节在 1–2 腿；非轮足）。

### 2.6 UMC: A Unified Approach for Resilient Control of Legged Robots Across Masked Malfunction Training（Qiu et al.）
- 标识：arXiv 2502.03035；URL https://arxiv.org/abs/2502.03035；出处：预印本；2025。
- 平台：A1、Solo8、H1、G1，仅仿真。
- 方法：每个关节一个 token 的 Transformer / MLP，损伤检测模块输出掩码，注意力里把坏关节屏蔽；两阶段训练（先正常再带掩码）。（tokenizer 的权重是否跨关节共享：我没有核对到明确陈述。）
- 作者动机（引言）："in disaster recovery scenarios, a search-and-rescue robot navigating through rubble may experience joint failures caused by debris, making external assistance unsafe or impractical. Therefore, enhancing the performance of legged robots in such failures is essential for their effective deployment in real-world applications."
- 作者挑战（引言）："However, these methods raise concerns about their complex maintenance, generalization to various damaged conditions, and adaptability as well as performance in situations where conditions differ from the training environment."
- 故障：8 类（传感器失效、可检测/不可检测关节损伤：活动范围、力矩上限、速度上限），**不是零力矩**；随机选若干关节（附录 "Random Damage Range denotes the number of randomly selected joints damaged in each environment"；具体数字我没提取，已有清单写训练 2–4、测试 4–5 个，我未在文本里亲自核到）；测试时用不同种子选不同关节组合，"different joint combinations are randomly selected using various seeds ... thereby preventing the model from relying on prior knowledge learned from the training set"（实验设置）。
- 组合/样本效率/对称：组合数爆炸、样本效率、对称——no statement found。
- 代码：摘要说"will be made available"。阅读：FULL TEXT（引言、方法、设置；其余关键词检索）。
- 标签：方法重合 部分（逐关节 token + 掩码，不是逐腿共享网络）；M1 无陈述；M2 无陈述；问题重合 部分（多关节，非零力矩，仅仿真，非轮足）。

### 2.7 DreamFLEX（Lee et al., KAIST）
- 标识：arXiv 2502.05817；URL https://arxiv.org/abs/2502.05817；出处：ICRA 2025（按已有清单）；2025。
- 平台：Unitree Go1，崎岖地形。
- 方法：基于 DreamWaQ；FEMNet 显式估计关节故障向量并调制策略隐变量。
- 作者动机（引言）："hardware failures such as motor overheating or joint locking, often caused by sudden external impact, can occur. These issues cause the robot to fall, significantly damaging the platform or the surrounding environment, requiring human intervention."
- 作者挑战（引言）："However, these studies had a limited demonstration for overcoming various rough terrains. These environments, where the robot is particularly vulnerable to failure, present ongoing challenges for ensuring robust performance for fault-tolerant locomotion control."
- 故障：关节锁死（中心角±阈值）；每个 agent 随机分配正常或故障条件；同时失效数在摘录里未见（已有清单：单故障）。
- 组合/样本效率/对称/逐腿复用：no statement found。代码：no link found。阅读：FULL TEXT（引言/方法，关键词检索）。
- 标签：方法重合 否；M1 无；M2 无；问题重合 部分。

### 2.8 Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion（MoE-FT；Turrisi, Pali, Oneto, Semini，IIT）
- 标识：arXiv 2606.25965；URL https://arxiv.org/abs/2606.25965；出处：预印本；2026。
- 平台：Go2，Isaac Lab（代码里还有 PD 置零注入等）。
- 方法：共享编码器 + K 个专家，故障诊断网络（RMA 式监督）输出故障条件，一对一选专家；对比同等大小的单体 PPO。
- 作者动机（摘要/引言）："monolithic policies can struggle to efficiently represent the diverse control strategies required to compensate for different fault conditions." / "A conventional policy must encode all these behaviors within a single set of parameters. As the number of fault conditions increases, this can lead to representational interference and reduced learning efficiency."
- 作者挑战（引言）："As task complexity increases, these competing objectives may require the policy to represent heterogeneous behaviors associated with distinct failure conditions, potentially reducing control performances."；"such robots must be able to autonomously adapt their locomotion behavior and preserve functionality despite partial hardware failures."
- 故障：整条腿失效；评测 4 种："No Fail / LF Fail / LH Fail / LH+RH Fail (simultaneous failure of both hind legs)"。
- 关于对称减少情形数（实验设置，原文）："Furthermore, they capture the main classes of actuator failures while avoiding redundant evaluations arising from the inherent symmetries of quadrupedal locomotion. Under standard bilateral symmetry, failures affecting the right-front leg are expected to exhibit behaviors analogous to left-front failures, while right-hind failures are symmetric to left-hind failures [22]. Consequently, the selected fault conditions provide a representative subset of the full fault space while significantly reducing the experimental burden."（这是在**评测**里用对称，训练是否只练一侧本次未见陈述。）
- 关于样本效率与扩展（结论/局限，原文）："Since the expert networks do not share all parameters, the resulting policy-gradient estimates are noisier than those of a monolithic baseline. Intuitively, each expert is updated only using trajectories generated by the subset of agents associated with its corresponding fault condition, effectively reducing the number of samples available for policy optimization. ... all experiments were conducted using more than 16,384 parallel simulation environments, resulting in approximately 4,096 agents per fault condition. While this was sufficient for the fault scenarios considered in this work, the sample efficiency of the proposed approach is expected to decrease as the number of experts increases. Consequently, scaling the architecture to a larger number of fault conditions may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts."
- 其他：摘要："retains competitive performance even under significantly reduced network capacity, highlighting its suitability for compute-constrained robotic platforms"。
- 未见组合测试陈述；无逐故障专家 vs 通才对比（本检索员未见）。
- 代码：https://github.com/iit-DLSLab/fault-locomotion-isaaclab（摘要给出）。阅读：FULL TEXT。
- 标签：方法重合 否（专家按故障类别选择，不是逐腿共享）；M1 部分（"As the number of fault conditions increases ... representational interference and reduced learning efficiency"）；M2 部分（上面"sample efficiency ... expected to decrease as the number of experts increases ... parameter-sharing strategies among experts"，是他们方法的局限，不是动机）；问题重合 部分（四足，腿级失效，评测只有 4 条件）。

### 2.9 ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot
- 标识：arXiv 2612.08960（2026-12-05，作者标注"preliminary version"）；URL https://arxiv.org/abs/2612.08960；预印本；2026。
- 平台：轮足四足，16 电机（每腿 大腿/小腿/转向/轮），MuJoCo Warp 训练，真机 22 次试验。
- 方法：一个**整体** MLP（读最近 0.1 s 本体历史），输出与"镜像输入的输出"取平均，实现严格左右等变；单腿损伤只在左侧训练；特权教师引导逐步退出；每电机在线标志作为唯一故障输入。
- 作者动机（引言）："In real use, however, hardware wears, and damage can bend or break it, up to the loss of part of a limb or an actuator, often far from any repair. Losing a wheel, a calf, or a whole leg shifts the body's mass and inertia and changes its ground contacts completely."
- 作者挑战（引言）："Learned controllers keep legged robots moving after a joint locks or a motor fails [5, 10], and symmetry-based fault-tolerant policies handle joint faults [2, 22], but none of these faults changes the body itself." / "Some damage calls for a gait the intact robot never uses, such as stepping on four wheel-less legs, which a policy finds unreliably by exploring on its own (Table I)."
- 故障：截断等级 4 级（丢轮 / 转向+轮 / 小腿 / 整腿）、limp（无力矩但编码器回传）、unpowered；评测 56 类（单腿 18、双腿 38）× 镜像 × 方向 × 发生时刻 = 448 条件；训练还混有"truncations on several legs"；3 条腿以上未评测；开局或行驶中（5 s）；实机 8 次行驶中拔线。
- 对称与复用（摘要/引言/§V，原文）："we enforce exact left-right equivariance by averaging the policy output with its reflection under mirrored inputs, which transfers single-leg recovery trained only on the left directly to the unseen right side." / "The symmetry hypothesis. A robot that has lost a left leg is no longer mirror-symmetric, but every left-leg loss has a right-side twin. ReLimb makes the policy exactly left-right equivariant by averaging it with its mirror image and trains single-leg damage on the left side alone." / "Every permanent single-leg damage class is trained on the left side only (FL or RL), and no mirror class is trained." / §V 标题 "ONE SIDE TRAINED, BOTH SIDES COVERED"："Mirror classes, never trained, succeed as often as their trained twins, on asymmetric bodies as well; without symmetry handling the held-out side falls 20.0 points behind."；对比 "mirror augmentation or training both sides"。
- 组合数/样本效率：no statement found（未见"组合爆炸""训练量"类动机；搜索 "combinatorial|cost|budget|number of classes" 无相关命中）。
- 代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 部分（镜像等变减少需训练的损伤类别，但是整体网络而非逐腿共享、不重复调用）；M1 无陈述（用对称减少训练的类别，但动机陈述是"对称假设可检验"而不是"组合太多"）；M2 无陈述；问题重合 是/大部分（轮足 16 电机、行驶中失效、无力矩 limp/unpowered；范围 1–2 腿而非任意 1–4 电机）。

### 2.10 Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL（Sun et al.）
- 标识：OpenReview JwpvRd730L；URL https://openreview.net/forum?id=JwpvRd730L；CoRL 2026（Poster，按已有清单）；
- **没有打开**：OpenReview PDF 返回 HTTP 403（人机验证页）；WebSearch 也没有搜到。ABSTRACT ONLY（来自已有清单对 OpenReview API 的转述，我未再核）。所有字段：no data。标签全部"未知"。

### 2.11 Contrastive Forward Prediction RL for Adaptive Fault-Tolerant Legged Robots（Fu et al.）
- 标识：PMLR v305 fu25b（CoRL 2025，pp.3285–3303）；URL https://proceedings.mlr.press/v305/fu25b.html；2025。（OpenReview 版被拦，用 PMLR 官方 PDF。）
- 平台：四足（仿真+），六足（含实机）。
- 方法：前向模型 + 比较器，预测误差作为输入送策略；课程从完好机器人逐步加入损伤；对比学习改善隐空间对损伤的区分。
- 作者动机（引言）："legged robots remain susceptible to mechanical faults, particularly joint damage, which can severely degrade their locomotion capabilities [5, 6]." / "Ensuring stable and reliable locomotion in the presence of joint damage remains a critical and open challenge in the field of legged robotics [10, 11]."
- 作者挑战（引言）："Data-driven methods like deep reinforcement learning (DRL) enable adaptive learning [12], yet often lack generalization across diverse damage scenarios due to limited representational capacity. Imitation learning from injured agents [13] and behavior-performance mapping [14] offer alternative solutions, but face challenges in data diversity, scalability, and robustness to unseen or out-of-distribution faults."
- 故障：关节损伤，对"没训练过的锁死关节"零样本测试（摘要）；训练的故障组合数与同时失效数我没在读到的文本中核实。
- 组合/样本效率/对称/逐腿复用：no statement found（相关工作里一句泛泛 "Subsequent work has aimed at improving sample efficiency and policy generalization"）。
- 代码：no link found。阅读：FULL TEXT（引言、方法起始，关键词检索）。
- 标签：方法重合 否；M1 无（只有"diverse damage scenarios"泛化受限于表示能力）；M2 无；问题重合 部分。

### 2.12 FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation（Zhong et al.）
- 标识：arXiv 2606.24466；URL https://arxiv.org/abs/2606.24466；CoRL 2026（作者自述，已有清单）；2026。
- 平台：腿-臂机器人（四足带机械臂）。
- 方法：故障估计器（FE）从下肢本体历史预测故障关节 + 姿态调整模块（PAM）。
- 作者动机（引言）："they also introduce greater risks of actuator failures during real-world deployment." / "legged loco-manipulation systems intended for real-world deployment must be able to continue executing tasks safely under actuator failures."
- 作者挑战（引言）："Fault-tolerant loco-manipulation introduces a more demanding stability problem: the mounted arm raises the Center-of-Mass (CoM) and introduces additional dynamic disturbances, making balance harder to maintain when lower-limb actuators fail."
- 对已有工作的描述（引言，原文）："Yet, these methods often consider a limited set of fault conditions. To improve coverage, subsequent studies consider different faulty joints, fault severities, and failure modes, allowing robots to maintain locomotion under a broader range of predefined fault settings [27, 28, 6, 29, 30]. Since predefined robustness does not fully address failures outside the training distribution, more recent methods improve adaptation to unseen failures and reduce reliance on training-specific fault patterns [4, 31]"。
- 故障：训练用力矩弱化；零样本测锁死；单执行器。局限（§6）："First, it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional."
- 对称/逐腿复用/样本效率：no statement found。代码：本次未见仓库（已有清单：项目页）。阅读：FULL TEXT。
- 标签：方法重合 否；M1 部分（仅局限里一句"fault combinations become high-dimensional"）；M2 无；问题重合 部分（单执行器，腿-臂）。

### 2.13 SG-CPG: Severity-Gated CPGs for Adaptive Quadruped Locomotion under Continuous Actuator Degradation（Kosta, Roy）
- 标识：arXiv 2609.25687；URL https://arxiv.org/abs/2609.25687；预印本；2026。
- 平台：Unitree Go2（仿真+真机 29 次试验）。
- 方法：冻结健康 CPG 策略，加两个严重度门控（残差门 + 幅值门）；每条腿一个振幅控制的相位振荡器（CPG-RL 结构，策略协调各腿）。
- 作者动机（引言）：连续退化而非离散失效；"This capability is particularly relevant during long-duration deployment, where actuator strength can change with temperature, wear, and sustained loading [20], [21]."；"Most fault-tolerant locomotion methods instead consider discrete failures such as locked or masked joints [26], [27]."
- 故障：单个关节的连续严重度（最高 95% 力矩损失）；相关工作里写明："SG-CPG is evaluated with the severity of a single weakened joint provided as true or handset information."
- 组合/样本效率/对称/逐腿共享：no statement found。代码：no link found。阅读：FULL TEXT（摘要、引言、相关工作，关键词检索）。
- 标签：方法重合 否；M1 无；M2 无；问题重合 否/部分（单关节退化）。

### 2.14 Learning Fault-Tolerant Locomotion with Adaptive Gait Timing（Gravina et al.）
- 标识：arXiv 2608.07328；URL https://arxiv.org/abs/2608.07328；IROS 2026（已有清单）；2026。
- 平台：68 kg Kyon 四足（高保真仿真 + 平地实机）。
- 方法：非对称 actor-critic + 潜变量对齐损失 + 可学习步频。
- 作者动机（引言）："Ensuring that a robot can continue to operate, or at least reach a safe state, while experiencing such degraded conditions is therefore a critical challenge for practical deployment. This requires rapid adaptation to failures ... and the capacity to encode a wide repertoire of behaviors within a single controller, as different faults may demand different strategies."
- 作者挑战（引言）："First, many prior approaches implicitly constrain locomotion under failure, either by relying on predefined gait generators for healthy legs or by discouraging the use of faulty legs. ... Second, most experimental validations have been conducted on small-size quadrupeds and primarily on flat or mildly uneven terrain."
- 故障：断电；每个 agent 在 t=5 s 对"随机采样的一个关节"断电；相关工作里概括他人："even multiple simultaneous faults affecting one or two legs [30]"（指 AcL）。
- 组合/样本效率/对称/逐腿复用：no statement found。代码：项目页 https://gianni0907.github.io/fault_tolerant_locomotion/。阅读：FULL TEXT（引言、相关工作、实验设置）。
- 标签：方法重合 否；M1 无（"wide repertoire ... within a single controller"算多故障的共同挑战，但未讲数量增长）；M2 无；问题重合 部分（单关节断电）。

### 2.15 TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards
- 标识：arXiv 2602.05596；URL https://arxiv.org/abs/2602.05596；预印本；2026。
- 平台：双足人形 TOCABI（仿真+实机）。
- 方法：训练中随机注入锁死/断电（每次迭代 90% 环境随机分配故障，故障类型 50/50，关节索引 j∈{0..11} 均匀选一个并掩蔽其动作）；在线关节状态估计器。
- 动机（引言）："Sudden occurrences of faults on one leg can result in situations where the robot loses its balance and falls." / "One critical challenge here lies in retaining the benefits of reinforcement learning while ensuring that faults and their consequences can be mitigated despite the black-box character of learning algorithms."
- 故障：单个关节；结论："Future work will focus on handling multiple simultaneous failures and robust locomotion in unstructured environments"。
- 组合/样本效率/对称/逐腿复用：no statement found。代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 否；M1 无；M2 无；问题重合 部分（单关节，人形）。

### 2.16 Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation（You, Shamsi, Wang, Allen-Blanchette）
- 标识：arXiv 2610.10934；URL https://arxiv.org/abs/2610.10934；IROS 2026 BLPC Workshop（已有清单）；2026。
- 平台：Unitree Go1（MuJoCo Playground）。
- 方法：把 Go1 表示为胞腔复形（5 个二阶 cell：4 条腿 + 躯干），Hodge 消息传递 actor；与 MLP-C（整体）、MLP-D（分解）、GCN 等参数匹配对比。
- 动机（引言）："Actuator degradation instead directly reduces the control authority available at specific joints, requiring the remaining body to compensate. ... This motivates the question: rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?"
- 故障：同时退化 2 个执行器：$\binom{12}{2}=66$ 对，"split into 44 training and 22 held-out pairs"；训练时 30% 健康 / 50% 弱化 / 20% 死（0）；在留出的双故障对上评测。相关工作："Shared Modular Policies [9] showed that morphology-structured communication improves transfer across embodiments and disabilities"。
- 组合/样本效率/对称：留出组合有测；对称/镜像——no statement found；每腿共享——图结构，不确认是否共享权重；样本效率——no statement found（训练预算相同：400M 步，3 个种子）。
- 代码：no link found。阅读：FULL TEXT。
- 标签：方法重合 部分（结构先验网络，引用 Shared Modular Policies 等；不是逐腿共享权重）；M1 无；M2 无；问题重合 部分（同时双关节，留出组合，四足仿真）。

### 2.17 Joint-Health-Aware RL for Robust Robot Control Under Actuator Degradation（Zhang et al.）
- 标识：arXiv 2610.41348；URL https://arxiv.org/abs/2610.41348；预印本；2026。
- 平台：Walker、Go2、Cassie、Panda（仅仿真）。
- 方法：连续关节健康向量 h∈[0,1]^J，动作乘 h；HealthNet（共享 MLP）从观测-动作历史估计。
- 动机（引言）："When a joint degrades, the command issued by the policy may no longer be faithfully realized by the corresponding actuator ... especially harmful for locomotion and manipulation, where successful behavior depends on coordinated multi-joint control."
- 挑战（引言）："few explicitly represent how much actuation capability remains at each individual joint."
- 故障：动作缩放（h∈{0.7,0.5,0.3,0}）；Go2 评测"d=1–8 degraded joints ... a fixed sampling grid: 48 one-joint degradation conditions and 256 conditions for each d = 2, ..., 8, giving 1,840 health conditions per Go2 task"；Walker"All degradation combinations with d from 0 to 3 degraded joints are evaluated, yielding 1,545 health conditions per task"。
- 组合数增长作为动机、对称、逐腿复用、样本效率：no statement found（只做枚举评测）。
- 代码：no link found。阅读：FULL TEXT（摘要/引言/评测设置，关键词检索）。
- 标签：方法重合 否；M1 无陈述；M2 无陈述；问题重合 部分（同时 1–8 关节，动作缩放；Go2；仿真）。

### 2.18 ADAPT: Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios（Wu, Dong, Lai, Yu, Wen）
- 标识：arXiv 2312.17606；DOI 10.1145/3627676.3627686；URL https://arxiv.org/abs/2312.17606；DAI '23；2023。
- 平台：Unitree A1（真机）。
- 方法：12 个单关节教师分别训练，行为克隆蒸馏成一个 Transformer 学生；输入退化率向量 D∈R^12。
- 动机（摘要）："Once these faults occur, robots must be repaired before returning to the task, reducing their practical feasibility."
- 挑战（摘要）："Traditionally, addressing this problem has relied heavily on intricate fault-tolerant design, which demands deep domain expertise from developers and lacks generalizability."
- 故障：单关节退化训练；多关节仅零样本测试（已有清单：2、3、12 个）。
- 组合/样本效率/对称：no statement found（引言只泛泛说 DRL "present specific challenges, including sample efficiency"）。实机图注："Images have been mirrored for visual consistency"（仅排版）。
- 代码：https://github.com/WentDong/Adapt。阅读：FULL TEXT（摘要/引言/框架，关键词检索）。
- 标签：方法重合 否；M1 无；M2 无；问题重合 部分。

### 2.19 Meta Reinforcement Learning of Locomotion Policy for Quadruped Robots With Motor Stuck（Chen, Li, Lu, Wang, Xiong）
- 标识：DOI 10.1109/TASE.2024.3424328；URL（作者主页 PDF）https://chenci107.github.io/data/TASE_2024.pdf；IEEE T-ASE 2024。无 arXiv 版。
- 平台：Jueying Lite3（仿真+真机）。
- 方法：上下文 meta-RL（context encoder 推断潜变量）+ 参考动作生成器 RAG；识别网络输出各腿受损概率。
- 动机（Note to Practitioners）："The motivation of this article is to provide fault-tolerant policies for quadruped robots, specifically referring to the policies for joint-stuck situations."
- 挑战（Note to Practitioners，原文）："Previous fault-tolerant strategies either require individually designing control strategies for each joint stuck task, which brings a significant workload to designers, or adopting a unified strategy that cannot provide the optimal strategy for each task."
- 故障：关节卡死；有训练任务集与未见测试任务集（训练外的卡死关节）；Fig.11 研究卡死关节数量与性能关系；每个数量单独训模型的说法来自已有清单（p.12），我这次未再核。
- 组合/样本效率/对称：no statement found（RAG 目的写作"to expedite algorithm training"，与组合数无关）。
- 代码：https://github.com/chenci107/MetaRL_for_Quadruped。阅读：FULL TEXT（摘要、引言、实验设置，关键词检索）。
- 标签：方法重合 否；M1 部分（"individually designing control strategies for each joint stuck task ... significant workload"，是对设计工作量的陈述，不是对组合数增长）；M2 无；问题重合 部分。

### 2.20 FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots（Luo, Xiao, Lu）
- 标识：DOI 10.1109/LRA.2023.3329766；IEEE RA-L 8(12), 8414–8421, 2023。URL（题录）https://www.aminer.cn/pub/654dfdb2939a5f4082f939d8/ft-net-learning-failure-recovery-and-fault-tolerant-locomotion-for-quadruped-robots。
- 只看到摘要/题录（WebSearch 的转述）：部分与完全电机失效；神经网络适配器隐式辨识故障，不必定位坏电机；完全失效后可由四足切换为三足。**全文未打开**（IEEE 付费）。所有动机/组合数/对称字段：no data。ABSTRACT ONLY。标签：未知。

### 2.21 FT-CPG: Learning CPGs for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures（Zhang, Hua, Qiu, Ding）
- 标识：DOI 10.1109/LRA.2025.3572772；IEEE RA-L 10(7), 6936–6943, 2025。
- **未打开**（IEEE 付费；WebSearch 只找到他文的参考文献条目）。摘要信息来自已有清单（OpenAlex）：单腿任意数量关节失效，神经网络推断故障，CPG 生成步态，Go1 零样本到实机。另：SG-CPG 的相关工作写"FT-CPG, which detects concurrent faults within one leg online"。ABSTRACT ONLY（经转述）。标签：未知。

### 2.22 Liu et al., RA-L 2025（检测 + MPC，GRUFD-FTC）
- 标识：IEEE RA-L 10(10) 2025；数据集仓库 github.com/zhongrenjiexing/GRUFD-FTC（来自已有清单）。
- **未打开**：WebSearch 没有找到该文；非 RL（MPC+WBC）。标签：未知。

### 2.23 LocoFormer: Generalist Locomotion via Long-context Adaptation（Liu, Pathak, Agarwal）
- 标识：arXiv 2509.23745；URL https://arxiv.org/abs/2509.23745；CoRL 2025（PMLR v305 liu25a）；2025。
- 平台：程序生成的双足/四足/轮式变体，真机含 Go2（轮式与腿式）、G1、H1。
- 方法：长上下文 Transformer 在程序化生成机器人上做大规模 RL；故障（锁死/受损肢体）是未训练的分布外情形。
- 摘录（引言）："It can also adapt to large changes such as locked or damaged limbs even without training on them." / "To train a policy shared across different legged robots, we use a simple unified joint space ..."（共享的是跨机器人的统一关节空间，不是跨腿）。
- 组合/样本效率/对称：no statement found。代码：本次未核。阅读：FULL TEXT（摘要、引言，关键词检索）。
- 标签：方法重合 否；M1 无；M2 无；问题重合 部分（含 Go2-W 轮足，但损伤只是定性分布外演示；已有清单："只有视频，没有数字"，我未核到该处）。

### 2.24 Cully et al., Robots that can adapt like animals（Intelligent Trial and Error）
- 标识：arXiv 1407.3501；Nature 521, 503–507 (2015)；URL https://arxiv.org/abs/1407.3501。
- 平台：六足、8 关节机械臂。
- 方法：离线在仿真里生成行为-性能地图（约 13,000 个解），受损后用贝叶斯优化在线试错，不做自诊断。
- 摘要/引言原文："they are limited to their pre-specified self-sensing abilities, can diagnose only anticipated failure modes, and require a pre-programmed contingency plan for every type of potential damage, an impracticality for complex robots" / "robot engineers cannot foresee every possible situation: this approach often fails either because the diagnosis is incorrect or because an appropriate contingency plan is not provided" / "our robot does not have a predefined strategy for how to cope with every possible damage condition"。
- 故障：六足 5 种损伤（受损/断/缺腿等）+ 1 个修复；机械臂 14 种；全是单独的预定义条件（C1–C6），非组合枚举。
- 对称/逐腿复用/样本效率：论文称"data-efficient"式表述围绕在线试错次数；逐腿复用——no statement found。
- 阅读：FULL TEXT（摘要、引言、实验）。
- 标签：方法重合 否；M1 部分（"every type of potential damage"需预置方案，是不可行的——对象是预编程应急方案，不是训练覆盖）；M2 无；问题重合 部分（六足损伤，非 RL 策略，非轮足）。

### 2.25 Allard et al., Hierarchical Quality-Diversity for Online Damage Recovery（及期刊扩展）
- 标识：arXiv 2204.05726（GECCO '22，DOI 10.1145/3512290.3528751）；扩展版 arXiv 2210.09918（Online Damage Recovery for Physical Robots with Hierarchical Quality-Diversity）。2022。
- 平台：六足。
- 方法：三层行为库；底层 "A solution in that repertoire is an open-loop controller for one single leg"；上层调用各腿控制器；上层只做主行为描述子。
- 摘要原文："Finding a large behavioural diversity for these multiple skills often leads to an intractable exponential growth of the number of required solutions." / "the hierarchical decomposition of skills enables the robot to learn more complex behaviours while keeping the learning of the repertoire tractable."（引言）"lower layers in hierarchical repertoires can store fewer and simpler solutions to cover an equivalent behavioural space than a traditional single-layered, or 'flat', repertoire."；相关工作："Usually, real-world scenarios define intractable state and solution spaces. It is impossible for a robot to have a pre-defined solution for each possible situation."
- 故障：7 个任务，每条腿各被卡在空中一次 + 两条中腿同时；组合数增长的陈述针对**技能/行为库规模**，不是故障组合数。
- 底层单腿库是否被六条腿共用：文本显示"fetches each leg controller ... individually"、bottom descriptor "for each leg"，我没有读到"同一张库六腿共用"的明确句子——no statement found。
- 阅读：2204.05726 FULL TEXT（摘要、引言、方法片段）；2210.09918 只读开头和关键词命中（PARTIAL）。
- 标签：方法重合 部分/弱（逐腿底层控制器库；进化算法不是 RL 网络）；M1 部分（"intractable exponential growth of the number of required solutions"，对象是行为库规模）；M2 部分（用分层减少存储/搜索复杂度）；问题重合 部分（六足被卡腿）。

### 2.26 Kaushik et al., APROL（Adaptive prior selection for repertoire-based online adaptation）
- 标识：arXiv 1907.07029；Frontiers in Robotics and AI 6:151 (2020)。六足 + 机械臂。
- 摘要原文："we relax the assumption of previous works that a single repertoire is enough for adaptation. Instead, we generate repertoires for many different situations (e.g., with a missing leg, on different floors, etc.) and let our algorithm selects the most useful prior."（"data-efficient adaptation" 指在线交互时间）。
- 组合/对称/逐腿复用：no statement found。阅读：ABSTRACT + 引言开头。标签：方法重合 否；M1 无；M2 部分（数据效率指在线适应，不是训练效率）；问题重合 部分。

### 2.27 Metamachines: Agile legged locomotion in reconfigurable modular robots（Yu, Matthews, Wang, Sheikh, et al.）
- 标识：arXiv 2505.00784；URL https://arxiv.org/abs/2505.00784；2025。
- 平台：模块化腿（单自由度模块，每个模块自带处理/驱动），最多 5 个模块。
- 与故障相关部分：专家策略（各损伤情形）蒸馏成"amputation-agnostic policy"，对未见的截肢仍有效；摘要："Because each module is itself a complete agent, the bodies that contain them can sustain deep structural damage that would completely disable other legged robots."；Methods："When multiple modules are merged into a single body, control is likewise merged into a single policy."（即不是每模块独立策略）。
- 组合数相关："one limb removed ..."；体型组合 "hundreds of billions of different body shapes"（5 模块设计空间，被压到 8 维隐空间）——这是体型设计空间，不是故障空间。
- 阅读：FULL TEXT（摘要、引言、损伤实验段，关键词检索）。标签：方法重合 否；M1 无（组合爆炸针对体型设计空间）；M2 无；问题重合 部分（截肢，非电机失效，非轮足）。

### 2.28 HORIZON: Recoverability-Governed Curriculum for Physical-Domain Scaling（Go2 等）
- 标识：arXiv 2606.05143；URL https://arxiv.org/abs/2606.05143；预印本；2026。非故障专论，故障（"Motors may lose torque or bandwidth"）只是 7 个物理轴之一。
- 摘要原文："domain composition is non-monotonic, and adding more domains beyond a compact core can dilute recoverable joint samples and reduce overall robustness. Third, offline distillation of isolated experts cannot substitute for the joint interaction generated by on-policy curriculum."（Table 1：多专家蒸馏 vs 全域课程）。
- 阅读：摘要+引言+相关片段（PARTIAL）。标签：方法重合 否；M1 部分（"adding more domains ... dilute recoverable joint samples"：多扰动轴联合训练的样本被稀释，不是故障组合）；M2 无；问题重合 否（物理域缩放，非多电机失效）。

### 2.29 SGMA: Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning（Bao, Li, As, Krause, Hutter；ETH）
- 标识：arXiv 2502.01521；URL https://arxiv.org/abs/2502.01521；2025（会议名本次未核）。
- 平台：ANYmal（四足）、Unitree G1（人形），仿真；真机四足。
- 方法：用机器人/任务的对称群（四足：左右、前后反射，K4）对采集到的轨迹做对称变换生成"增强任务"的训练数据，并把变换扩展到记忆（循环）状态；只在"直接任务"上交互。
- 作者动机（引言，原文）："prevailing approaches still rely on exposing the agent to a wide range of explicitly randomized task variations--such as altered payloads, terrain properties, or joint failures--so that it can learn robust behaviors [8]. This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries and other structures of the robot and task. By not leveraging these inductive biases, much of the learning effort is spent on redundant experiences that could instead be simulated without additional environment interaction [9]."
- 作者挑战（引言）："achieving such performance typically requires millions of interactions with the environment [6], [7]."
- 故障设置（实验 Table I 原文）：ANYmal "Failure of a left front leg joint (HAA, HFE, or KFE)" 为直接任务；增强任务 "Failures in other leg joints"；G1 直接任务 "Failure of a left hip joint (pitch, roll, or yaw)"，增强 "Failures in right hip joints"；Fig.1："Unseen joint failure ... a condition not explicitly encountered during training"。即单关节失效；对比 Rand（所有任务变体都暴露）、NoAug；5 个随机种子。
- 样本效率（实验，原文）："SGMA demonstrates markedly faster convergence, achieving stable performance substantially earlier than Rand-Memory, which requires considerably more training i[terations]"；摘要："our method achieves efficient policy training ... a practical route toward data-efficient RL for legged robots"。
- 组合数爆炸：未使用该词；动机是"随机化任务变体 → 样本低效、冗余经验"。逐腿共享权重网络——no statement found（用数据增广，不是共享网络）。
- 代码：摘要页写 "supplementary videos and implementation" 链接（未核仓库）。阅读：FULL TEXT。
- 标签：方法重合 部分（对称变换复用"一侧腿的失效经验"到其他腿；通过数据增广实现，不是逐腿共享参数网络）；M1 部分（"wide range of explicitly randomized task variations ... joint failures"→样本低效，没有说组合数）；M2 **是**（"improves training efficiency by avoiding redundant interactions"）；问题重合 部分（单关节失效，四足/人形，非轮足，非多电机）。

### 2.30 MS-PPO / Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning（Wei, Chen, Katz, Xie, Gan, Gan）
- 标识：arXiv 2512.00727；URL https://arxiv.org/abs/2512.00727；2025-12。
- 平台：Go2（含不对称关节失效任务）、G1 人形。
- 方法：图 actor（按镜像群等变）+ 不变 critic；"Graph-based policies use this structure to share parameters across repeated limbs"。
- 摘要原文："the highest mean simulation returns across all three joint-failure types on Go2 among the evaluated baselines. On Go2, MS-PPO uses only 34.6% of the parameters of the PPO baseline."；相关工作："Topology-informed policies encode the robot's kinematic structure in the policy architecture or training process, improving sample efficiency [10], control stability and adaptability [20], and cross-embodiment generalization [11]."（引用他人结论）。
- 故障：单关节（"Go2 single-joint-failure comparison trains all seven methods using five common seeds"），3 种失效类型。
- 组合数/样本效率实验：no statement found（样本效率是引用他人的）。
- 阅读：FULL TEXT（摘要、引言、相关工作、评测协议）。标签：方法重合 部分（图上按腿共享参数 + 镜像等变；是否每腿调用同一子网络未核）；M1 无；M2 部分（仅引用他人"improving sample efficiency"）；问题重合 部分（单关节失效，Go2）。

### 2.31 Findik et al., Relational Q-Functionals / Collaborative Adaptation（多智能体，关节/腿为智能体，故障后恢复）
- 标识：arXiv 2407.19128（IEEE UR 2024）；arXiv 2407.19144（IEEE CDC 2024）。
- 平台：Ant 机器人环境（腿为智能体）等。
- 摘要/引言原文："each joint of a robot manipulator can be considered as an individual agent within a team of agents"；"In these situations, agents must collaborate and adapt their strategies to overcome these challenges"；摘要："existing approaches in Multi-Agent Reinforcement Learning (MARL) often recover slowly -- if at all -- from such malfunctions."
- 做法是故障发生后继续学习（recovery speed），不是预训练的零样本策略。关于参数共享/组合数：no statement found（引言有"computational challenges and intractability issues ... as the number of agents ... grow"，是集中式学习的一般性陈述）。
- 阅读：摘要、引言、关键词检索（PARTIAL）。标签：方法重合 部分（把腿当智能体；是否参数共享 no statement found）；M1 无；M2 部分（"accelerating the recovery"=故障后恢复速度，不是训练效率）；问题重合 部分。

### 2.32 Persistent Profile-Guided Reset-Free Recovery after Irreversible Leg Damage（PGRR；Kim et al.）
- 标识：arXiv 2610.20838；URL https://arxiv.org/abs/2610.20838；2026。六足（仿真）。
- 方法：24 个候选步态 + 离线剖面库（1,944 条，来自 81 个条件）+ 保守不确定性的在线探测，不用 RL 策略。
- 原文（方法）："A damage-centered encoding maps the affected leg to a canonical index and reflects the phase relationships across sides."（把受损腿映射到规范索引、左右反射）。
- 组合/样本效率：81 个条件（三种损伤类型 × 腿 × ...，我未核全式）；"The 24-candidate pool and ten-trial limit are development-stage budget choices" ；未见组合爆炸陈述。
- 阅读：摘要 + 方法片段（PARTIAL）。标签：方法重合 部分/弱（规范化到"受损腿"索引、跨侧反射，用于六足步态选择，不是 RL 网络）；M1 无；M2 无；问题重合 部分。

---

## 3. 指定范围里没打开的

| 项目 | 状态 |
|---|---|
| Damage-Aware（CoRL 2026） | OpenReview PDF 403；无全文 |
| FT-Net（RA-L 2023） | 只见摘要/题录 |
| FT-CPG（RA-L 2025） | 付费墙，未见摘要原文，只见他文引用 |
| Liu 等 RA-L 2025（检测+MPC） | WebSearch 未找到 |
| PMTRL-CPG（IEEE ICIA 2025） | WebSearch 未找到；付费 |
| Matsuura & Sato（Artif. Life Robot. 2026） | 未打开 |
| ICIRA 2025 "Unknown Motor Failure Using Reliability Reward" | 未打开 |
| Anne 等 IROS 2021（meta-RL）、Chen ICUS 2023 | 未打开 |
| TOLEBI 之外的 Kim 等"unified FT gait policy"、TOCABI 后续 | 未找 |
| TOLEBI/HORIZON/Metamachines | 已打开但与问题相关性低，仅简记 |

## 4. 事实小结（不含评价）

- 在我读到的约 30 份文本中：
  1. 明确把"故障条件数增多"当作策略学习问题的：MoE-FT（单体网络 "As the number of fault conditions increases ... representational interference and reduced learning efficiency"）；Hou（混训单网络学不会两类技能）；AcL（单模型训全部故障可能得到与故障不对应的步态）。这三篇的结论是**拆分**（专家/教师/多任务），方向与"共用一套网络练所有组合"不同。
  2. 把"随机化任务变体（含关节失效）→ 样本低效"当动机、用对称复用经验的：SGMA（数据增广，单关节失效，非轮足）。
  3. 用对称减少故障类别的：ReLimb（训练只练左侧单腿损伤，镜像等变平均，轮足）；MoE-FT（评测里用对称减少条件，训练是否复用未写）；SGMA（增广）；PGRR（六足，受损腿规范索引）。
  4. 只有 FT-WBC 的局限一句和 MoE-FT 的扩展性一句提到"故障组合/故障数目增长"对方法的影响。
  5. 没有找到文本把"逐腿共享同一网络、每腿重表达观测"用于故障问题。MS-PPO（图 actor 的重复肢体参数共享 + 镜像等变，单关节失效）与 Higher-Order（胞腔图，双关节留出组合）是最接近的结构类，但都不是该写法，也没写组合爆炸动机。

## 5. 检索记录与未覆盖

已执行的检索（均为主题词）：
- 下载并读全文的 arXiv 编号：2210.00474, 2111.10005, 2403.00398, 2402.08996, 2503.21401, 2502.03035, 2502.05817, 2606.25965, 2612.08960, 2606.24466, 2609.25687, 2608.07328, 2602.05596, 2610.10934, 2610.41348, 2312.17606, 2505.00784, 2606.05143, 2204.05726, 2210.09918（部分）, 1907.07029（部分）, 2407.19128, 2407.19144, 1407.3501, 2509.23745, 2502.01521, 2512.00727, 2610.20838, 2408.13759（MASQ，下载未精读）；PMLR fu25b；chenci107.github.io/data/TASE_2024.pdf。
- WebSearch（standard，美国端）：
  1. "fault-tolerant legged locomotion reinforcement learning multiple simultaneous joint failures number of fault combinations"
  2. "wheel-legged quadruped actuator failure reinforcement learning single policy"
  3. "FT-Net fault-tolerant quadruped locomotion implicit identification motor failure RA-L 2023"
  4. "Contrastive Forward Prediction Reinforcement Learning for Adaptive Fault-Tolerant Legged Robots"
  5. "FT-CPG Learning Central Pattern Generators for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures"
  6. "Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired Reinforcement Learning"
  7. "LocoFormer generalist locomotion via long-context adaptation arXiv Go2-W wheeled locked leg"
  8. "legged robot joint failure policy shared across legs per-leg policy symmetry reduce fault cases reinforcement learning 2026"
  9. "hexapod leg failure reinforcement learning shared leg controller fault tolerant locomotion"
  10. "humanoid robot joint failure fault-tolerant locomotion reinforcement learning 2026 arXiv"
  11. "Chen Ci meta-reinforcement learning quadruped robot motor stuck failure context-based IEEE Transactions on Automation Science and Engineering arXiv"
  12. "Zhong fault-tolerant control legged robot joint torque loss GRU fault diagnosis MPC whole body control RA-L 2025 GRUFD-FTC"
  13. "hexapod fault-tolerant multi-task reinforcement learning CPG any single leg failure shared features PMTRL-CPG"
  14. "wheel-legged robot leg loss damage recovery learning-based 2026"
  15. "graph neural network shared weights across joints legged robot joint failure robust locomotion policy unseen failure combinations"
  16. "multi-agent reinforcement learning each leg agent parameter sharing quadruped fault tolerance leg failure robustness"
- Semantic Scholar 搜索接口（graph/v1/paper/search，year≥2022）：查询 "fault tolerant quadruped reinforcement learning"、"wheel-legged robot motor failure reinforcement learning"（二者 HTTP 429 无结果）；"quadruped multiple joint failures policy"（有结果，噪声大，新出现的相关项只有 FT-CPG、Matsuura 2026、PolyMorph 2610.19615——后者未打开）；"legged robot actuator failure single policy any combination"（3 条，无新项）。
- arXiv API（export.arxiv.org）连续返回 HTTP 429/空结果，**arXiv 关键词检索没有成功执行**；`abs:"wheel-legged" AND (fault OR failure OR damage)` 这条已有清单推荐的每月检索我没能跑成。
- 引用追踪（forward citations）没做。

没覆盖：
- Google Scholar、IEEE Xplore、知网、万方、Scopus 均未查；2026-11 之后的 arXiv 新稿因 arXiv API 限流可能漏。
- 未精读的相邻条目：PolyMorph（2610.19615）、arXiv 2506.19968（进化式步态重构，六足，非 RL）、arXiv 2508.13531（带执行器故障的扰动抑制，非本问题）、MASQ 2408.13759（S1 范围）。
- 各论文的"训练预算 / 同训练量对比"：只在已读段落里记了（SGMA、MoE-FT、Higher-Order、JHA 有相同训练预算的对比；其余未专门核）。
- "FULL TEXT" 的 UMC、JHA、CFP 等没有逐页核对附录；其具体数字（如 UMC 训练/测试损伤关节数）我没亲自核对，已在卡片里标明。
