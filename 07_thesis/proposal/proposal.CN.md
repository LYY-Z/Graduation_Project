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

本课题以宇树Go2-W轮足四足机器人为对象，研究基于深度强化学习的自适应运动控制方法并加以实现。课题以电机突发失效作为主要的自适应场景，目标是用一个控制策略，使机器人在行驶中部分电机（包括腿部关节电机和轮子电机）突然失效后，仍能保持机身稳定并尽可能继续按指令行驶。主要研究内容如下：

1．电机失效的仿真建模与评价方法。在仿真中建立电机失效模型，研究失效电机的位置、数量、类型以及失效发生时刻的设置方式；建立评价方案，从失效后能否保持站立、能否继续行驶等方面，分类统计策略在各种故障情形下的表现，找出薄弱环节。

2．适应多种电机失效的通用控制策略。研究如何训练一个能够应对多种失效情形的通用策略，包括训练时故障情形的选取与分配方式、策略获取电机状态信息的方式，以及奖励与终止条件的设计。

3．利用机器人结构对称性的策略设计。研究利用左右对称、各腿结构相同等特点的策略网络结构，使在某一部位故障上学到的能力能够用于结构相同的其他部位，提高学习效率和各部位表现的一致性。

4．针对薄弱故障情形的能力提升方法。对通用策略表现偏弱的故障情形，研究借助专项策略等方式加以提升的方法，使通用策略在这些情形上得到改善，同时不降低其在其他情形下的表现。

5．控制方法的实现与验证。在仿真中完成方法的实现，与有代表性的现有方法进行对比；在条件允许时，将策略部署到Go2-W实物上，对典型故障情形进行验证。

## 研究方法、手段及步骤：

**研究方法与手段**

1．文献研究。查阅国内外关于足式和轮足机器人强化学习运动控制、自适应控制、故障容错控制的文献，梳理现有方法及其适用范围。

2．仿真训练。以NVIDIA Isaac Lab为仿真平台，建立Go2-W整机模型，利用GPU并行仿真训练控制策略。策略以机身姿态、关节状态、运动指令等信息为输入，输出各电机的控制指令；采用近端策略优化等强化学习算法进行训练。

3．故障注入与分类评测。在仿真中于随机时刻使选定的电机失效，模拟行驶中的突发故障；按失效电机的类型、位置和数量分类，统计失效后保持站立和继续行驶的比例，用于比较不同方法并分析原因。

4．对比与消融实验。在相同的任务和评测条件下，与现有的代表性方法进行对比；通过逐项去除所提方法的组成部分，分析各部分的作用。

5．实物验证。通过对摩擦、质量、电机特性等参数进行随机化来缩小仿真与实物的差距；实物实验中以软件方式切断选定电机的输出来模拟失效，并采取保护措施保证安全。

**研究步骤**

1．2026年12月：查阅文献，熟悉仿真平台与机器人，搭建仿真环境，完成开题。

2．2027年1月至2月：完成电机失效建模与评价方案，训练通用控制策略，分析其在各类故障下的表现。

3．2027年3月：研究利用结构对称性的策略设计和薄弱故障情形的提升方法，完成仿真实验。

4．2027年4月：完成与现有方法的对比实验和消融实验，整理结果。

5．2027年5月：开展实物部署与验证，撰写毕业论文。

6．2027年6月：修改完善论文，准备并完成答辩。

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
