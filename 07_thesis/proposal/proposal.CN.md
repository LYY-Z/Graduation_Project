# 深圳技术大学本科毕业论文（设计）开题报告

题目：机器人自适应运动控制方法研究与实现

## 本选题的意义及国内外发展状况：

**选题意义**

足式和轮足机器人正在从实验室走向巡检、物流、应急救援等实际场景。这些场景的共同特点是环境多变、运行时间长，机器人自身的状态也会随时间变化：负载改变、地面条件改变、部件磨损，直至个别电机在运行中出现故障。一个只在标准工况下表现良好的控制器，在这些变化面前往往会失稳甚至摔倒。自适应运动控制研究的正是这一问题，即当机器人自身或外部条件发生变化时，控制器如何相应调整动作，使机器人仍能保持运动能力。

轮足四足机器人在腿部末端装有驱动轮，在平地上靠轮子高速行驶，遇到障碍时靠腿部运动通过，兼有轮式的效率和足式的通过性。以宇树Go2-W为例，每条腿有3个关节电机和1个轮毂电机，全身共16个电机。电机数量多，任何一个在行驶中因过热保护、驱动器故障或线缆松动而突然失去出力，都会立刻改变整机的受力状态。在各类自身变化中，电机突发失效发生得最突然、对平衡的破坏最大，也最能检验控制方法的自适应能力。研究机器人在这种情况下如何保持稳定并继续行驶，既能提高实际应用中的可靠性和安全性、减少设备损坏，也可为其他类型变化下的自适应控制提供参考。

**国内外发展状况**

在运动控制方法上，基于模型的方法（如模型预测控制、全身控制）依赖准确的动力学模型，当机器人自身特性发生未预先建模的变化时性能下降明显。近年来，深度强化学习逐渐成为足式机器人运动控制的主流方法：在仿真中大规模并行训练策略，再迁移到实物上，已经在复杂地形行走、高速奔跑和轮足机器人自主导航等任务上取得了良好效果，国内外高校和企业都有大量成果。

在自适应能力方面，现有工作主要有两种思路。一种是在训练时对质量、摩擦、电机特性等参数做大范围随机化，使策略对变化不敏感；另一种是让策略根据一段时间内的历史观测，在线推断当前的环境和自身状态，并据此调整动作。这些方法对负载、地面摩擦等连续变化的适应效果较好。

针对电机和关节故障，国内外已有不少研究。按故障形式分，有关节失去出力、关节锁死和关节出力下降等；按方法分，有在训练中随机屏蔽关节、为不同故障分别训练专门策略后再合并成一个策略、借助故障检测模块切换控制方式等。总体来看，这些研究多以纯足式四足机器人为对象，考虑的故障多为单个关节或同一条腿上的关节，故障多在运动开始前就已设定。

与本课题相关的还有两类方法。一是利用机器人结构的对称性：四足机器人左右对称、各腿结构相同，已有工作通过镜像数据、对称约束或对称的网络结构来提高学习效率。二是多任务学习中"专项"与"通用"策略的结合：先针对个别困难任务训练专项策略，再把其能力传递给一个覆盖全部任务的通用策略。

综合现有研究，以下几个方面仍有较大的研究空间：针对轮足构型、同时考虑腿部关节电机和轮子电机失效的研究较少；分布在不同腿上的多个电机同时失效的情形研究较少；对"行驶过程中突然发生故障"这一更接近实际的情形，还缺少系统的评价；当故障种类很多时，单一策略往往在部分故障上表现明显偏弱，如何提升这些薄弱环节而不影响其他情形，尚无成熟做法。

## 研究内容：

本课题拟以轮足四足机器人为研究对象，研究基于深度强化学习的自适应运动控制方法，并在仿真和实物平台上加以实现。课题以执行器状态的突然变化作为主要的自适应场景，重点考虑机器人在行驶过程中部分电机（包括腿部关节电机和轮子电机）突然失去出力的情形，希望得到一种统一的控制策略，使机器人在这类变化发生后能够保持机身稳定，并尽可能继续按照指令运动。围绕这一目标，拟开展以下几个方面的研究。

1．自适应场景的建模与仿真环境构建

拟在物理仿真平台中建立轮足四足机器人的整机模型和运动控制训练环境。在此基础上研究电机失效的建模方式，包括失效电机的类型、位置和数量，失效发生的时刻，以及失效后电机的被动特性等，使仿真中的失效情形尽量贴近实际。同时考虑质量、摩擦、电机特性等参数的不确定性，为后续的策略训练和向实物迁移打下基础。

2．自适应运动能力的评价方法

电机失效的情形种类繁多，不同情形的难度差别很大，仅用总体成功率难以反映控制策略的真实水平。拟研究一套较为系统的评价方法：一方面对失效情形进行合理的分类，另一方面从失效后能否保持稳定、能否继续跟踪运动指令、对正常行驶性能的影响等多个角度建立评价指标，用于分析控制策略在哪些情形下表现良好、在哪些情形下存在不足，并为不同方法之间的比较提供统一的依据。

3．面向多种失效情形的统一控制策略

拟研究如何训练一个能够同时应对多种失效情形的统一控制策略，而不是为每种情形分别设计控制器。研究内容包括：策略的输入信息与网络结构的设计，训练过程中各类失效情形的安排方式，以及奖励函数和回合终止条件的设计等。考虑到四足机器人在结构上具有左右对称、各条腿构造相同的特点，拟进一步研究在策略中利用这种结构特点的方式，使策略在某一部位上学到的能力能够用于结构相同的其他部位，从而提高学习效率和泛化能力。

4．困难情形下控制性能的提升方法

统一的控制策略需要兼顾大量不同的情形，在部分较为困难的情形上往往表现偏弱。拟针对这一问题研究相应的改进方法，例如研究如何借助针对特定情形训练得到的策略所具有的能力来改善统一策略，以及如何在提升困难情形表现的同时不损害策略在其他情形下的性能。具体采用的方法将在前期研究的基础上，结合对策略薄弱环节的分析加以确定。

5．执行器状态信息的获取与利用

控制策略要对执行器状态的变化做出恰当的反应，需要及时获得相关信息。拟研究机器人如何利用自身传感器的测量来判断执行器状态，分析状态信息的准确程度和获取的及时程度对控制效果的影响，并研究使控制策略在信息不够准确或存在延迟时仍能可靠工作的方法。

6．方法的实现与实验验证

拟在仿真中完整实现所研究的方法，与具有代表性的现有方法进行对比，并通过消融实验分析方法各组成部分的作用。在实验条件允许的情况下，将控制策略部署到实物机器人上，选取典型的失效情形进行验证，考察方法在实际系统中的可行性。

## 研究方法、手段及步骤：

本课题拟采用文献研究、仿真训练、实验分析和实物验证相结合的方式开展，各项工作按照由基础到深入的顺序依次推进，具体如下。

1．文献调研与平台搭建。首先系统查阅国内外在足式与轮足机器人运动控制、深度强化学习、自适应控制和容错控制等方面的研究成果，梳理各类方法的基本思想、适用条件和局限，明确本课题的研究切入点，并为后续的方法设计和对比实验的选取提供依据。在此基础上熟悉机器人平台和强化学习训练框架，采用支持GPU大规模并行的机器人仿真平台搭建轮足四足机器人的训练环境，实现正常工况下的基本运动控制，作为后续研究的基础。

2．失效建模与评测流程的建立。在仿真环境中实现电机失效的注入：在训练和测试过程中，于随机时刻使选定的电机失去出力，模拟运动过程中的突发情况。随后对失效情形进行分类，建立包括失效后的稳定性、运动指令跟踪情况和正常行驶性能在内的评价指标，形成一套可以重复使用的评测流程。测试时按失效情形的类别分别统计各项指标，并记录失效发生前后机器人的运动状态，用于分析策略成功或失败的原因。

3．统一控制策略的训练与分析。利用深度强化学习算法训练面向多种失效情形的统一控制策略。策略以机身姿态、关节状态、运动指令等信息为输入，输出各电机的控制指令；奖励函数拟综合考虑指令跟踪、姿态稳定、能量消耗和动作平滑等因素；训练中对机器人的动力学参数进行随机化，以提高策略对模型误差的适应能力。训练完成后，利用所建立的评测流程分析策略在各类失效情形下的表现，找出其薄弱环节并分析原因。

4．控制方法的改进。针对分析中发现的问题，从两个方面对方法进行改进：一是结合四足机器人左右对称、各条腿构造相同的结构特点，研究策略输入和网络结构的设计方式；二是针对表现偏弱的困难情形，研究提升统一策略性能的训练方法。每项改进均通过仿真实验检验其效果，并根据实验结果不断调整和完善。

5．执行器状态信息的获取及其影响分析。研究利用机器人自身传感器的测量判断执行器状态的方式，通过仿真实验分析状态信息的准确程度和获取的及时程度对控制效果的影响，并据此完善训练方法，提高控制策略在实际使用条件下的可靠性。

6．对比实验与消融实验。在相同的任务设置和评测条件下，将所研究的方法与现有的代表性方法进行比较；通过逐一去除或替换方法中的组成部分，考察各部分对最终性能的贡献。为保证结论可靠，拟对主要结果进行多次重复实验，并统计结果的波动范围。

7．实物验证与论文撰写。在条件允许的情况下，通过参数随机化、执行器特性建模等手段缩小仿真与实物之间的差异，将仿真中训练得到的策略部署到实物机器人上。实物实验中拟通过软件方式切断选定电机的输出来模拟失效，并采取必要的保护措施保证实验安全。最后整理全部研究结果，撰写毕业论文。

## 参考文献：

[1] LEE J, HWANGBO J, WELLHAUSEN L, et al. Learning quadrupedal locomotion over challenging terrain[J]. Science Robotics, 2020, 5(47): eabc5986. DOI: 10.1126/scirobotics.abc5986.

[2] LEE J, BJELONIC M, RESKE A, et al. Learning robust autonomous navigation and locomotion for wheeled-legged robots[J]. Science Robotics, 2024, 9(89): eadi9641. DOI: 10.1126/scirobotics.adi9641.

[3] MATSUZAWA T, IRIE K, YOSHIDA T, et al. Long-distance real-world navigation of the legged-wheeled robot Go2-W using deep reinforcement learning[J]. ROBOMECH Journal, 2026, 13(1): 31. DOI: 10.1186/s40648-026-00363-4.

[4] 吴晓光, 刘绍维, 杨磊, 等. 基于深度强化学习的双足机器人斜坡步态控制方法[J]. 自动化学报, 2021, 47(8): 1976-1987. DOI: 10.16383/j.aas.c190547.

[5] 朱晓庆, 陈江涛, 张思远, 等. 基于深度仲裁策略的四足机器人步态学习[J]. 北京理工大学学报, 2023, 43(11): 1197-1204. DOI: 10.15918/j.tbit1001-0645.2022.213.

[6] 陈词, 余纪宇, 李超, 等. 基于预训练—微调框架的四足机器人结构—控制协同设计[J]. 机器人, 2025, 47(5): 625-635. DOI: 10.13973/j.cnki.robot.240239.

[7] MATSUURA K, SATO N. Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures[J]. Artificial Life and Robotics, 2026, 31(2): 405-417. DOI: 10.1007/s10015-025-01110-5.

[8] WU X, DONG W, LAI H, et al. Adaptive control strategy for quadruped robots in actuator degradation scenarios[C]//DAI '23: The Fifth International Conference on Distributed Artificial Intelligence. [S.l.]: ACM, 2023: 1-13. DOI: 10.1145/3627676.3627686.

[9] KIM M, SHIN U, KIM J Y. Learning quadrupedal locomotion with impaired joints using random joint masking[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2024: 9751-9757. DOI: 10.1109/ICRA57147.2024.10610088.

[10] WU L, CHOW C O, WONG W R, et al. Meta reinforcement learning for robust quadruped locomotion under joint failures[J]. PLOS One, 2026, 21(10): e0361099. DOI: 10.1371/journal.pone.0361099.

[11] ZHANG P, HUA Z, QIU Q, et al. FT-CPG: learning central pattern generators for fault-tolerant quadruped locomotion under multi-joint failures[J]. IEEE Robotics and Automation Letters, 2025, 10(7): 6936-6943. DOI: 10.1109/LRA.2025.3572772.

[12] LIU K, WANG Z, LI B, et al. Fault joint detection and adaptive fault-tolerant control of legged robots under joint partial failures[J]. IEEE Robotics and Automation Letters, 2025, 10(10): 10234-10241. DOI: 10.1109/LRA.2025.3598620.

[13] LIU M, PATHAK D, AGARWAL A. LocoFormer: generalist locomotion via long-context adaptation[C]//Proceedings of Machine Learning Research: Vol 305 Conference on Robot Learning. [S.l.]: PMLR, 2025: 532-546.

[14] ORDOÑEZ APRAEZ D, TURRISI G, KOSTIC V, et al. Morphological symmetries in robotics[J]. The International Journal of Robotics Research, 2025, 44(10-11): 1743-1766. DOI: 10.1177/02783649241282422.

[15] MITTAL M, RUDIN N, KLEMM V, et al. Symmetry considerations for learning task symmetric robot policies[C]//2024 IEEE International Conference on Robotics and Automation (ICRA). [S.l.]: IEEE, 2024: 7433-7439. DOI: 10.1109/ICRA57147.2024.10611493.

[16] HAKODA R, LIU Y, HWANG M, et al. Morphological symmetry-aware generalized policy network for deep reinforcement learning[J]. Frontiers in Robotics and AI, 2026, 13: 1816301. DOI: 10.3389/frobt.2026.1816301.

[17] RUDIN N, HE J, AURAND J, et al. Parkour in the wild: learning a general and extensible agile locomotion policy using multi-expert distillation and RL fine-tuning[J/OL]. The International Journal of Robotics Research, 2026[2026-12-09]. DOI: 10.1177/02783649261455067.

[18] LI Z, LI C, HUTTER M. Scaling rough terrain locomotion with automatic curriculum reinforcement learning[J]. IEEE Robotics and Automation Letters, 2026, 11(8): 9295-9302. DOI: 10.1109/LRA.2026.3703486.

[19] KUMAR A, FU Z, PATHAK D, et al. RMA: rapid motor adaptation for legged robots[C]//Robotics: Science and Systems XVII. [S.l.]: Robotics: Science and Systems Foundation, 2021. DOI: 10.15607/RSS.2021.XVII.011.
