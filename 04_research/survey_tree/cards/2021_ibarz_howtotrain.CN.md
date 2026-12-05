# 2021｜How to Train Your Robot with Deep Reinforcement Learning: Lessons We Have Learned

- 作者与单位：Julian Ibarz, Jie Tan, Chelsea Finn, Mrinal Kalakrishnan, Peter Pastor, Sergey Levine（Robotics at Google；Everyday Robots / X；Stanford；UC Berkeley）
- 出处与状态：正式发表。The International Journal of Robotics Research (IJRR) 40(4-5):698-721, 2021（卷期页来自任务说明，全文 txt 里只有 "DOI: 10.1177/ToBeAssigned" 的占位）。
- 链接：arXiv:2102.02915（v1，2021-02-04）；正式版为 IJRR（DOI 未核）
- 全文获取：已读全文（arXiv PDF v1，共 22 页，正文 17 页 + 参考文献）
- 覆盖范围：不是系统性文献综述，而是作者团队自己三组案例（机械臂操作、QT-Opt 抓取、Minitaur 四足行走）+ 12 个"真机深度 RL 的老大难问题"及对策。只有一个足式案例（Minitaur 小型四足，§3.3），不涉及轮足、人形、大型电机腿；没有"自适应/鲁棒"专章，但 §4.3、§4.7.3、§4.11、§4.12 与我们领域直接相关。
- 本卡读法：精读 §3.3、§4.3、§4.6、§4.7.3、§4.8、§4.10、§4.11、§4.12、§5；略读 §3.1/3.2（操作/抓取）、§4.4、§4.9。

## 1. 这篇综述怎么给方法分类

它**不按方法族分类，而按"问题"分类**（教训式写法）：
- §3 案例：3.1 操作技能（引导策略搜索 GPS、无模型、视觉预见 visual foresight）；3.2 QT-Opt 抓取；3.3 足式运动（Minitaur）。
- §4 十二个挑战及对策：4.1 稳定可靠学习；4.2 样本效率；4.3 用仿真（部分观测、更好的仿真、域随机化、域适应）；4.4 绕开探索难题（示范、脚本策略、奖励塑形）；4.5 泛化；4.6 避免模型被利用；4.7 规模化运行（含非平稳）；4.8 异步控制（延迟）；4.9 目标与奖励；4.10 多任务与元学习；4.11 安全学习；4.12 机器人"持久性"（含复位）。
- 对应我们的节点：4.3.2→M2；4.3.3→M1；4.3.1/4.2.3→M4/M6；4.10/4.7.3→M5；3.3/4.7→M7；4.4.5/4.11.2→M8；4.11→M9；4.6/4.11.3→M10；4.11.3→M11；4.4→M13；4.6→M14；4.3.1 与 4.11.5 附带 M17 之外的感知内容基本不涉及。

## 2. 方法族与代表论文

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §4.3.3：随机采样仿真参数（动力学、纹理光照），像数据增广，使策略在真机更稳；§4.11.5 用域随机化 + 扰动力（随机或对抗）做"鲁棒控制"。 | Sim-to-real transfer of robotic control with dynamics randomization (Peng et al., ICRA 2018，arXiv 1710.06537)；Sim-to-Real: Learning Agile Locomotion For Quadruped Robots (Tan et al., RSS 2018，arXiv 1804.10332) | 优点：能提升真机表现。缺点：§4.5.1 指出"多样性越大，性能可能越低"，需更大网络补偿。 |
| M2 系统辨识/执行器建模 | §4.3.2：Minitaur 经验——执行器动力学和不建延迟是仿真误差主因，把这两项建好就能零真机数据迁移。 | Sim-to-Real: Learning Agile Locomotion For Quadruped Robots (Tan et al., RSS 2018) | 作者自己的经验结论；也承认"关于哪个误差源最重要，没有普遍共识"。 |
| M3 鲁棒/对抗 RL | 只在 §4.11.5 一句话：扰动力"随机或对抗地"施加，引用 Pinto et al. 2017（RARL）。 | Pinto et al. 2017（题目综述参考文献里有，本卡未展开核对） | 只一笔带过，无评价。 |
| M4 隐式适应/特权学习 | §4.3.1："Learning by cheating"——先用真值状态训"特权智能体"，再模仿它去掉特权信息；§4.2.3 "输入重映射"，并点名 Lee 2020b 的"从本体感觉历史做足式运动"。 | Learning by cheating (Chen et al., CoRL 2020)；Learning quadrupedal locomotion over challenging terrain (Lee et al., Science Robotics 5(47), 2020) | 把它当作提高样本效率和处理部分观测的"技巧"，尚未当作适应机制来谈。 |
| M5 元学习/快速适应 | §4.10 多任务与元学习可让机器人快速适应新物体、新地形、新环境；§4.7.3 提出"在线调整、为快速适应优化、终身学习"三条路。 | Learning to Adapt in Dynamic, Real-World Environments through Meta-RL (Clavera et al., ICLR 2019，arXiv 1803.11347)；Learning fast adaptation with meta strategy optimization (Yu et al., 2019，链接未核)；Preparing for the Unknown: Learning a Universal Policy with Online System Identification (Yu et al., RSS 2017，arXiv 1702.02453) | 有前景，但"任务集合怎么定、多任务优化冲突、奖励设计"三大难题没解（§4.10）。 |
| M6 显式状态/参数估计 | §4.3.1：真机只有带噪、有延迟的部分观测；对策包括去掉不可得状态、状态估计、加传感器（动捕）或学着推断缺失信息。 | Tan et al. 2018（去掉不可得状态）；Haarnoja et al. 2019 Learning to walk via deep RL（RSS 2019，用动捕） | 只当"工程选项"列出，无深入评价。 |
| M7 真机训练/持续学习 | §3.3：SAC 在真机上约 2 小时数据学会四足行走；基于模型的方法只用 5 分钟数据学会走和转；强调仿真预训练后应在真机"终身"继续学。 | Learning to walk via deep RL (Haarnoja et al., RSS 2019)；Data Efficient Reinforcement Learning for Legged Robots (Yang et al., CoRL 2020，arXiv 1907.03613) | 能做，但仍需动捕、人工复位、5 米工作区限制（§4.12.2）。 |
| M8 学习+模型基控制 | §4.4.5 残差 RL（final = scripted + learned）；§4.11.2 PMTG：开环周期轨迹发生器 + 神经网络反馈调制，策略"可安全部署或直接真机学习"。 | Policies Modulating Trajectory Generators (Iscen et al., CoRL 2018)；Tan et al. 2018（残差用法）；Johannink et al. 2019（残差 RL，题目综述参考文献有） | 优点：少调奖励、步态平滑、安全；缺点：依赖先验步态结构。 |
| M9 安全与约束 | §4.11 五条：限制动作空间、平滑动作、识别不安全情形并切换恢复策略、约束 MDP（对 roll/pitch 加不等式约束）、对未见观测的鲁棒性；§4.12 复位与"持久性"。 | Constrained Policy Optimization (Achiam et al., ICML 2017)；Value constrained model-free continuous control (Bohez et al., arXiv 1902.04623, 2019)；Leave no Trace (Eysenbach et al., ICLR 2018，arXiv 1711.06782)；Recovery RL (Thananjeyan et al., 2020) | 约束法"通常更好"但约束过严会拖慢学习；复位问题"mostly an open problem"。 |
| M10 不确定性/OOD | §4.6：用模型不确定性对抗"模型被利用"；§4.11.3：用集成模型估不确定性来判断不安全；承认神经网络不确定性估计"particularly challenging"。 | Deep Dynamics Models for Learning Dexterous Manipulation (Nagabandi et al., CoRL 2020)；PILCO (Deisenroth and Rasmussen, ICML 2011) | 明确说难，真机上只有零星成功。 |
| M11 跌倒恢复/恢复技能 | §4.11.3：任务策略（行走）+ 恢复策略（站起）+ 安全分类器同时学；Q 函数预测要摔时由恢复策略接管，显著减少训练中的摔倒次数。 | Leave no Trace (Eysenbach et al. 2018)；Recovery RL (Thananjeyan et al. 2020)；Learning to be Safe: Deep RL with a Safety Critic (Srinivasan et al. 2020) | 这里的"恢复"是为了**训练期少摔**，不是部署期的跌倒恢复技能；没有展开。 |
| M12 执行器故障/损伤 | 未作为方法出现。仅 §4.7.3 把"电池电量、磨损、硬件故障"列为动力学变化来源。 | — | 只提问题，没提对策。 |
| M13 运动先验/模仿 | §4.4.1-4.4.5：示范初始化、数据聚合、联合训练、脚本策略；§4.11.2 提到"模仿平滑参考轨迹"（DeepMimic）来平滑动作。 | DeepMimic (Peng et al., ACM TOG 37(4), 2018)；Hester et al. 2018；Johannink et al. 2019 | 示范可能让 RL "遗忘"或被次优示范束缚；残差法更能收敛到最优。 |
| M14 基于模型的 RL | §4.2.2、§4.6：样本效率高一个量级；风险是"模型被利用"和长时域误差累积，对策是数据聚合、不确定性、多步损失、短时域、重规划。 | Data Efficient RL for Legged Robots (Yang et al., CoRL 2020)；Learning image-conditioned dynamics models for control of underactuated legged millirobots (Nagabandi et al., IROS 2018) | 作者团队偏好；承认接触后预测与真实轨迹很快发散。 |
| M15 基础模型 | 未涉及（2021 年初之前）。 | — | 仅把 BERT 当"大数据才泛化"的类比（§4.2.4）。 |
| M16 轮足混合 | 未涉及。 | — | — |
| M17 感知运动 | 仅 §4.2.3 一句：Lee et al. 2020b 的"从本体感觉历史学运动"；足式案例不含外感知。 | Lee et al. (Science Robotics 2020) | 几乎未涉及。 |

## 3. 局限与开放问题（原文引用）

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "Unfortunately, deploying these policies can fail catastrophically due to the reality gap." | §4.3, p9 | 仿真里训好的策略放到真机上可能直接崩，这叫现实差距。 |
| L1 | "Developing accurate models for the actuator and latency significantly narrow the reality gap" | §4.3.2, p10 | 执行器模型和延迟建模是缩小差距最有效的两项（对应 M2）。 |
| L1 / L6 | "Thus, the scores which researchers optimize their algorithms for can be misleading: the learning algorithms that perform well in the Gym environments may not work well on real robots." | §4.3, p9 | 仿真基准上的高分不代表真机可用，所以评测不可比（L6）。 |
| L2 | "There is a tradeoff here as more environment diversity may cause the policies to have lower performance." | §4.5.1, p12 | 域随机化范围越大，策略越保守、性能越低。 |
| L4 | "Deep RL often needs tens of millions of data samples to learn meaningful locomotion gaits, which can take months of data collection on the robot." | §3.3, p6 | 真机学走路要数千万样本，数据太贵。 |
| L8 | "Traditional learning-based approaches, which have distinctive training and testing phases, assuming stationary distribution between phases, suffer from hardware degradation or environment changes not captured in the collection phase." | §4.7.3, p13 | 训练/测试分两段、默认环境不变，所以遇到硬件老化或环境变化就失效。 |
| L8 | "In extreme cases of locomotion, a learned policy can stop working after merely a few weeks due to significant robot dynamic changes." | §4.7.3, p13 | 足式机器人的动力学会漂移，策略几周后可能失效。 |
| L5 / L9 | "Occasionally, the robot, which is trained to be robust and passed all the safety checks in simulation, can still misbehave in the real world." | §4.11.5, p16 | 即使仿真里做了鲁棒训练和安全检查，真机仍会出错，最后靠规则式急停兜底，没有形式化保证。 |
| L9 | "Haarnoja et al. (2019) had to bring the legged robot back to its initial starting position every time the robot reached the end of the limited 5m workspace." | §4.12.2, p16 | 真机四足训练仍需人把机器人搬回起点，即人工复位。 |
| L9 | "Solving task persistence remains mostly an open problem." | §4.12.2, p16 | 自动复位、不让机器人把自己弄坏，基本没解决。 |
| L10 | "Acquiring accurate uncertainty estimates when using neural network models is particularly challenging, though there has been some success on physical robots" | §4.6, p12 | 神经网络的不确定性估计很难做准，真机上只有少量成功。 |
| L1（延迟） | "Latency violates the most fundamental assumption of MDP (Xiao et al. 2020), and thus can cause failure to some RL algorithms." | §4.8, p14 | 观测到动作之间有延迟，破坏马尔可夫假设；SAC、QT-Opt 在延迟增大时都学不好。 |

## 4. 作者点名的未来方向（原文引用）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M5 / L8 | "To address these challenges, learning algorithms need to adjust online (Yu et al. 2017), optimize for quick adaptation (Finn et al. 2017a; Yang et al. 2019), or learn in a lifelong fashion." | §4.7.3, p13 | 应对环境/硬件漂移要靠在线调整、面向快速适应的训练或终身学习。 |
| M7 | "it is important that the robots can continue their learning process in the real-world in a life-long fashion to adapt their policies to the changing dynamics and operation conditions." | §3.3, p6 | 仿真预训练之后，真机应继续终身学习以适应变化的动力学。 |
| M5 | "a number of challenges remain in order to make them practical for learning across many different robotic control tasks in the real world." | §4.10, p14 | 元学习/多任务想在真机上实用，还有任务集合、优化冲突、奖励等一堆难题。 |
| M9 / M11 | "When the robot is about to fall, which is predicted by the learned Q function, the recovering policy (stand up) takes over." | §4.11.3, p15 | 作者给出的"预测将摔倒→切换恢复策略"思路，既是已有做法也是可继续扩展的方向。 |
| M9 | "However, too stringent constraints will limit exploration and can lead to slow learning." | §4.11.4, p16 | 约束式安全 RL 的核心张力：越安全越学得慢。 |
| M10 / M14 | "Acquiring accurate uncertainty estimates when using neural network models is particularly challenging, though there has been some success on physical robots" | §4.6, p12 | （同上）作者把可靠的不确定性估计视为待攻克问题。 |

（综述结尾 §5 没有针对足式适应/鲁棒的单独未来方向，只说"这些挑战是有益的研究课题"并强调效率、稳定性、奖励、持久性。）

## 5. 与上一篇综述相比

上一篇综述应为 Zhao et al. 2020（Sim-to-Real Transfer in Deep RL for Robotics: a Survey，IEEE SSCI 2020），但其卡片 .../cards/2020_zhao_sim2real.CN.md 在我写卡时尚不存在，故这一节：**由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）**。

可供主编者对比的、来自本篇全文的要点：本篇不是 sim-to-real 专题综述，把 sim-to-real 只作为 §4.3 一小节；它独有的贡献是把"安全、复位/持久性、延迟/异步、非平稳、奖励"等**真机工程问题**当作一等公民（§4.7-§4.12），并给出了足式案例中"执行器与延迟是现实差距主因"的经验结论。

## 6. 对我们领域的空白说明

- M10（不确定性/OOD）：只在 §4.6 和 §4.11.3 各一笔，说不确定性估计难（§4.6，p12）、可用集成模型估不确定性来判断不安全（§4.11.3，p15）；没有 OOD 检测方法。
- M11（跌倒恢复）：§4.11.3（p15）只有"预测要摔→站起恢复策略接管"，目的是减少训练期摔倒；没有部署期跌倒恢复/被推后恢复的系统讨论，也没有"恢复技能接回正常行走"的整合方法。
- M12（执行器故障/损伤）：未提及对策。仅 §4.7.3（p13）把"电池、磨损、硬件故障"列为动力学变化来源。
- M16（轮足混合）：未提及（全文无 wheel）。L12 同。
- M3（对抗/鲁棒 RL）：只在 §4.11.5（p16）提一句"随机或对抗施加扰动力"。
- M17（感知运动）：基本未提及。M15（基础模型）：未提及（时间早于该方向）。
- 推力/负载/摩擦/地形变化：全文未专门讨论；地形只出现在"元学习可适应新地形"（§4.10，p14）与 Lee 2020 引用中。
- L3（OOD 外推）：作者观点是泛化主要靠数据多样性（§4.5.1），并说"we do not believe that this issue is any more pronounced than in any other machine learning field"（§5, p17，未作为局限引用）；没有外推方法。
- L11（多技能整合）：只在 §4.10 谈多任务优化冲突，未涉及足式技能衔接。
- L13（可解释性）、L14（仿真自身局限）：未专门讨论；仿真的局限只体现为现实差距（§4.3）。
- L7（奖励/课程靠人工）：§4.9、§5 明确强调（"the efforts in defining those reward functions will continue to increase"，未作为表中引用）。

## 7. 可信度标注

- 表中所有引文来自全文 txt 的逐字抄录（跨栏处已手工拼接；括号内引用年份保留原样）。页码为 PDF 页（以 form feed 计，正文第 1 页为封面+引言）。
- 代表论文的题目、年份、会议均取自综述参考文献列表；arXiv 号仅对我确认把握的几篇给出，其余写"链接未核"。Pinto et al. 2017、Johannink 2019、Hester 2018、Finn 2017a 等只在正文引用，本卡没有逐一核对其参考文献条目细节。
- IJRR 卷期页（40(4-5):698-721）来自任务说明，txt 内未出现。
- 综述作者团队自己的工作占主导（Minitaur、QT-Opt、SAC 真机行走），结论带明显"团队经验"偏向。
- §4.3.2 "actuator dynamics 与 latency 是主因"一句起于 p9 末、结于 p10，表中只引 p10 的后半句以便核对。
