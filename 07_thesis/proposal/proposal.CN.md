# 机器人自适应运动控制方法研究与实现

## 一、选题意义及国内外发展状况

### 1．选题背景与意义

轮足机器人在腿部末端安装驱动轮，在平坦路面上以轮式方式高效行驶，遇到台阶、障碍等复杂地形时又可借助腿部运动通过，兼具轮式机器人的速度、能效优势和足式机器人的地形适应能力，在巡检、物流、搜救等场景中具有广阔的应用前景。以宇树Go2-W轮足四足机器人为例，其每条腿包含3个关节电机和1个轮毂电机，全身共有16个驱动电机。电机数量多、工作环境复杂，在长时间户外运行中，电机过热保护、驱动器故障、线缆松动或机械卡滞等都可能使部分电机在行驶过程中突然失去输出力矩或被锁死。对于依赖全部电机协调工作的控制器而言，即使单个电机失效也可能导致机身失稳、摔倒乃至任务中断，严重时还会损坏设备。

自适应运动控制要求控制器在机器人自身状态或外部环境发生变化时，能够相应调整其行为以维持运动能力。在各类变化中，电机突发失效使机器人的驱动能力在瞬间发生改变，是变化最剧烈、后果最严重的情形之一。因此，研究轮足机器人在部分电机突发失效时仍能保持稳定、并尽可能继续完成行驶任务的自适应运动控制方法，对于提高机器人在实际应用中的可靠性和安全性具有重要意义。从学术角度看，腿部关节电机和轮子电机的失效可能以多种方式组合出现，失效时机也难以预知，如何使控制策略在大量故障情形之间保持良好的泛化能力，是深度强化学习在机器人控制领域中值得研究的问题。

### 2．国内外研究现状

（1）足式与轮足机器人的强化学习运动控制。近年来，深度强化学习已成为足式机器人运动控制的重要方法。Lee等利用特权信息训练教师策略，再指导仅依赖本体感知的学生策略，使四足机器人在野外复杂地形上实现了稳定行走[1]；随后，相关研究将强化学习扩展到轮足机器人，实现了轮足机器人的自主导航与运动[2]。Matsuzawa等在Go2-W轮足机器人上利用深度强化学习完成了长距离的实地导航[3]。国内学者也开展了相关研究，吴晓光等研究了基于深度强化学习的双足机器人斜坡步态控制[4]，朱晓庆等提出了基于深度仲裁策略的四足机器人步态学习方法[5]，陈词等在预训练—微调框架下研究了四足机器人结构与控制的协同设计[6]。上述工作为"仿真中训练、实物上部署"的运动控制策略奠定了基础，但大多假设执行器工作正常。

（2）电机与关节故障下的容错运动控制。针对执行器故障，较早的研究主要关注单个关节失效。Matsuura等针对单关节突然自由摆动的情形训练了统一的容错步态策略[7]；Wu等针对执行器性能退化问题，先为不同关节训练专门的教师策略，再将其蒸馏为一个学生策略[8]；Kim等在训练中随机屏蔽关节，使四足机器人在关节受损时仍能行走[9]。从故障形式看，现有研究涉及关节失力（输出力矩为零或自由摆动）、关节锁死以及关节部分失效等情形。Wu等利用元强化学习研究了关节故障下的四足鲁棒运动[10]；Zhang等结合中枢模式发生器研究了多关节失效下的四足容错运动[11]；Liu等研究了关节部分失效时的故障关节检测与自适应容错控制[12]。在轮足机器人方面，Liu等提出的长上下文自适应策略在训练中并未专门考虑故障，但在Go2-W实物上轮子被锁定后能够转为步行[13]，表明大规模训练得到的通用策略具有一定的故障适应潜力。

（3）结构对称性与多任务策略学习。四足机器人在形态上具有左右对称、各腿结构相同等特点。Ordoñez Apraez等系统讨论了机器人形态对称性及其在学习中的利用[14]。在强化学习中，常见做法包括镜像数据增强、对称损失以及在网络结构上保证对称性，Mittal等讨论了这几类方法在学习对称策略时的特点[15]，Hakoda等提出了考虑形态对称性的通用策略网络[16]。另一方面，为使单一策略覆盖多种任务或工况，常采用先训练若干专项策略、再蒸馏或迁移到通用策略的思路，Rudin等将多个专项策略蒸馏为一个策略后再进行强化学习微调，得到了可扩展的通用敏捷运动策略[17]。此外，Li等研究了根据学习进度自动调整训练任务分布的课程学习方法[18]。在自适应运动控制方面，Kumar等提出的快速电机自适应方法利用历史信息在线估计环境与机器人自身的变化，使策略能够适应负载、摩擦等条件的改变[19]。这些方法为容错策略的训练提供了可借鉴的思路，但如何将其用于故障组合众多的容错控制问题，仍有待研究。

（4）现有研究的不足。综合来看，现有容错运动控制研究多以纯足式机器人为对象，且多集中于单个关节或单条腿上的故障[7,9,11]；涉及分布在多条腿上的多个电机同时失效的工作相对较少，而针对轮足机器人、同时考虑腿部关节电机与轮子电机失效的研究较少见[13]。此外，对于行驶过程中故障突然发生时机身的瞬时稳定以及失效后能否继续行驶，现有评价还不够系统。如何利用机器人结构对称性以及专项策略与通用策略之间的知识迁移，使单一策略在多种故障情形下保持良好表现，尚有进一步研究的空间。

## 二、研究内容

本课题拟以宇树Go2-W轮足四足机器人为研究对象，以深度强化学习为主要手段，研究机器人自适应运动控制方法，并在仿真和实物上加以实现。课题以执行器状态变化为主要的自适应场景，重点研究机器人在行驶过程中单个至多个电机（包括腿部关节电机和轮子电机）突然失效时的运动控制，目标是使机器人在故障发生后保持机身稳定，并在条件允许时继续跟踪运动指令。主要研究内容包括但不限于以下几个方面。

（1）故障建模与容错能力评价方法。研究电机失效的仿真建模方式，拟考虑失力、锁死等典型失效形式以及故障发生的时机；研究故障情形的分类与评测方案，建立包括故障发生瞬间的稳定性、失效后的持续行驶能力等在内的评价指标，用于系统比较不同方法在各类故障下的表现。

（2）故障情形的训练分布与课程设计。由于失效电机的位置、数量和类型组合众多，研究训练中故障情形的分布及采样方式，并研究随训练进程逐步调整故障难度的课程设计方法，以兼顾训练效率与对未见故障组合的泛化能力。

（3）利用机器人结构对称性的策略网络设计。研究利用机身左右对称、四条腿结构相同等特点的策略表示方法，可能采用镜像一致的网络结构或各腿共享参数等方式，使针对某一部位故障学到的能力能够迁移到结构对称的其他部位。

（4）通用策略与针对特定故障的专项策略之间的知识迁移方法。研究专项策略与覆盖多种故障的通用策略之间的知识迁移方式，可能采用策略蒸馏、教师引导的微调等方法，使通用策略在困难故障情形上的表现得到提升，同时不明显降低其在其他情形下的性能。

（5）仿真到实物的迁移与验证。研究缩小仿真与实物差异的方法，在实验条件允许时，在Go2-W实物上选取典型故障工况进行验证。

## 三、研究方法、手段及步骤

### 1．研究方法与技术路线

本课题计划采用"仿真训练—评测分析—方法改进—实物验证"的技术路线。

（1）仿真平台与基础训练框架。拟在NVIDIA Isaac Lab仿真平台中建立Go2-W整机模型，利用GPU大规模并行仿真进行策略训练。策略以本体感知信息和运动指令为输入，输出各电机的控制指令；训练算法可能采用近端策略优化等常用的策略梯度方法，奖励函数综合考虑指令跟踪、姿态保持、能耗与动作平滑等因素。

（2）故障注入与评测。在训练和测试过程中，于随机时刻对选定的一个或多个电机施加失效，模拟行驶中的突发故障。评测时按失效电机的类型、位置、数量以及故障发生时的运动状态进行分类统计，并与具有代表性的现有方法进行对比。

（3）方法研究与消融实验。在上述框架基础上，研究训练分布与课程设计、结构对称性利用以及专项—通用策略知识迁移等方法，并通过消融实验分析各部分的作用。具体方案将根据仿真实验结果进行调整。

（4）仿真到实物迁移。拟采用对摩擦、质量、电机特性、通信延迟等参数进行域随机化以及建立执行器模型等手段，缩小仿真与实物之间的差距。实物实验中拟通过软件方式屏蔽选定电机的输出以模拟失效，并采取保护绳等安全措施。

目前已完成仿真环境的初步搭建和可行性检查。

### 2．预期成果

（1）得到一种面向轮足四足机器人、能够适应电机突发失效的自适应运动控制策略，并在仿真中完成验证；

（2）与具有代表性的现有方法进行对比分析；

（3）在条件允许时完成Go2-W实物验证；

（4）完成毕业论文一篇，争取撰写学术论文一篇。

### 3．创新点

（1）拟面向轮足四足机器人构型，研究同时涵盖腿部关节电机与轮子电机、在行驶过程中突然发生的单个至多个电机失效问题，并建立相应的评价方法。

（2）拟结合机器人结构对称性与专项策略向通用策略的知识迁移，探索提升容错策略在多种故障情形下表现的训练方法。

（3）拟完成从仿真到实物的迁移验证，检验所提方法在真实轮足机器人上的可行性。

### 4．进度安排

（1）2026年12月：文献调研，熟悉Isaac Lab仿真平台，完成仿真环境搭建与开题报告。

（2）2027年1月—2月：研究故障建模、评价方法与训练分布设计，开展方法研究与仿真实验。

（3）2027年3月：研究结构对称性利用与知识迁移方法，继续开展仿真实验。

（4）2027年4月：完成与现有方法的对比实验和消融实验。

（5）2027年5月：开展仿真到实物迁移与实物验证，同时开始撰写论文。

（6）2027年6月：完成毕业论文撰写、修改与答辩。

## 四、参考文献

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

---

## 给作者的备注（不放进正式稿）

1. 参考文献共19篇：期刊14篇（其中中文3篇），会议论文5篇（[8][9][13][15][19]）；英文16篇。全部取自旧草稿参考文献表或 verified_references_2026-12-09.CN.md，题录逐字照抄，未改动。

2. 以下条目只按核实表核对了题名、作者、刊名/会议、卷期页和DOI（Crossref或出版方页面），没有通读全文，正文中的描述依据题名或旧草稿的概括，定稿前建议翻一下摘要确认：[9] Kim等（随机屏蔽关节，新增条目，正文只按题名概括为"关节受损时仍能行走"）、[11] Zhang等（核实表注明：DOI按题名检索得到，与IEEE Xplore文档号的对应未核实）、[13] Liu等（"轮子被锁定后转为步行"出自旧草稿）、[15] Mittal等、[16] Hakoda等（出版方页面列有一条勘误，未打开）、[18] Li等。中文文献[4]–[6]的题录核实自期刊官网元数据，未经知网核对；[6]与本课题只是间接相关。

3. [17] Rudin等为网络首发，卷期页码尚未分配，引用格式中的"[2026-12-09]"为引用日期；如学校要求更新为提交当天的日期，可改为实际引用日期。

4. 需要自行填写或确认：学生姓名、学号、学院/专业、指导教师姓名与职称、日期，以及学校模板中的其他栏目（如"指导教师意见""开题小组意见"、文献综述字数要求等）。如果学校模板的章节名称与本文不同，按模板调整标题即可，正文内容不受影响。

5. 进度安排中的月份划分是通用安排，可按学校的中期检查和论文提交时间调整。
