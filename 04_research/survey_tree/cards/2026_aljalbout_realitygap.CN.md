# 2026｜The Reality Gap in Robotics: Challenges, Solutions, and Best Practices
- 作者与单位：Elie Aljalbout, Jiaxu Xing, Angel Romero（苏黎世大学 Robotics and Perception Group）；Iretiayo Akinola, Caelan Reed Garrett, Eric Heiden, Tucker Hermans, Yashraj Narang, Fabio Ramos（NVIDIA；Hermans 另挂犹他大学，Ramos 另挂悉尼大学）；Abhishek Gupta, Dieter Fox（华盛顿大学）；Davide Scaramuzza（苏黎世大学）。（单位取自 PDF 第 1 页）
- 出处与状态：arXiv 预印本首次公开于 2025 年 10 月（v1，2025-10-23）；录用于 Annual Review of Control, Robotics, and Autonomous Systems, Vol. 9, 2026（PDF 首页写 Preprint to appear in the 2026 Annual Review）。所以"首次公开 2025、期刊年份 2026"。卷期页码未在文中给出。
- 链接：arXiv:2510.20808（https://arxiv.org/abs/2510.20808）；项目网页 https://robotics-reality-gap.github.io/（PDF 第 2 页给出）；正式版 DOI 未核。
- 全文获取：已读全文（arXiv PDF v1，共 32 页，正文约 22 页，其余为参考文献）。
- 覆盖范围：覆盖所有机器人（操作、无人机、导航、足式）的 sim-to-real 问题：差距从哪来、怎么缩小/绕过、怎么评测、有哪些开放问题。不是专门讲足式的综述；足式只作为例子出现（四足、双足/人形），轮足只出现一次（"wheeled or legged"）。
- 本卡读法：§1–§3（成因分类）、§4（方法分类）、§5（评测指标）、§6（开放问题）精读；参考文献只用来查代表论文的出处。

## 1. 这篇综述怎么给方法分类
先说"差距"本身的分类（§3，成因，对应 L1/L14）：
- 差距形式化（§2.3）：dynamics gap（动力学差距，仿真与真实的状态转移不同）+ perception gap（感知差距，观测模型不同）；另外区分 reality gap（环境差异）和 performance gap（同一个策略在仿真与真机上的回报差）。
- 四大来源（Fig.1/Fig.2）：§3.1 动力学（建模：刚体假设、混沌、随机性、电池、接触；参数化；数值积分器；人机交互；未建模效应如磨损/发热；资产保真度）；§3.2 感知与传感（传感器模型、噪声、环境表示、机器人模型、碰撞检测）；§3.3 执行与控制（执行器模型、底层控制器、功率电子）；§3.4 系统设计（通信、安全机制、POMDP 设定、实现细节如控制频率）。

方法的分类（§4，Fig.3）分成两大类，这是它最核心的一刀：
- §4.1 Reducing the Gap（缩小差距：改仿真本身）：4.1.1 改进仿真（系统辨识 System Identification、学习残差模型、real-to-sim）；4.1.2 选择差距更小的模态/表示（传感器、状态表示、动作表示）；4.1.3 设计选择（底层控制器改进、软件栈对齐、硬件设计、限制系统动态）。
- §4.2 Overcoming the Gap（绕过差距：假设差距还在，让策略不怕它）：4.2.1 域泛化与适应（域随机化 DR、对抗训练、元学习/RMA、域适应）；4.2.2 数据选择与探索（加入真实数据/sim-real 联合训练 co-training、面向迁移的探索）；4.2.3 策略结构与正则（模块化、特权信息、表示学习、策略正则）。
- §5 评测指标分两类：评"差距本身"（5.1）与评"迁移效果"（5.2）。
- §6 开放问题：错误模型+好控制器、可微仿真、视频/世界模型、基于仿真的推断（SBI）、大型机器人模型与仿真。

对应我们的节点：M1（DR）、M2（SysID/残差/real-to-sim）、M3（对抗训练）、M4（特权信息/RMA）、M5（元学习/RMA 被归在 meta learning 一类）、M7（co-training/真实数据）、M8（§6.1 与低层控制器）、M14（世界模型 §6.3）、M15（大型机器人模型 §6.5，只是数据角度）。M6、M9、M10、M11、M12、M13、M16、M17 基本没有独立章节（见第 6 节）。另建 NEW 节点：NEW-REG、NEW-SBI、NEW-DESIGN。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价（优点/缺点） |
|---|---|---|---|
| M1 域随机化 | §4.2.1：训练时给策略看大范围的动力学/视觉/噪声/延迟参数，称 DR 可以省去费力的系统辨识和仿真校准；列为最流行方法之一；并介绍自动化范围的做法。 | Akkaya et al. 2019, Solving Rubik's Cube with a Robot Hand（arXiv:1910.07113；自动 DR）；Tan et al. 2018, Sim-to-Real: Learning Agile Locomotion for Quadruped Robots（RSS 2018）；Hwangbo et al. 2019, Learning agile and dynamic motor skills for legged robots（Science Robotics 4(26)）；Tiboni et al. 2023, DROPO: Sim-to-real transfer with offline domain randomization（Robotics and Autonomous Systems） | 优点：能同时缓解动力学/感知/执行器各类差距（图中色块标注）。缺点：范围要人定，综述提到要靠自动 DR、用真实数据估范围（DROPO、Chebotar 2019）来改进；没有系统讨论"过于保守"。 |
| M2 系统辨识/执行器建模/real-to-sim | §4.1.1：系统辨识"repeatedly shown to be a crucial aspect"，近期趋势是在线、迭代辨识；除物理参数外还辨识延迟、控制频率、执行延迟；学习残差模型；real-to-sim 从真实数据重建几何/运动学/渲染。 | Hwangbo 2019（执行器网络，综述引于 locomotion 辨识）；Golemo et al. 2018, Sim-to-real transfer with neural-augmented robot simulation（CoRL 2018）；Chebotar et al. 2019, Closing the sim-to-real loop（ICRA 2019）；Torne et al. 2024, Reconciling reality through simulation: A real-to-sim-to-real approach for robust manipulation（arXiv:2403.03949） | 优点：直接消除差距来源。缺点：残差模型和 real-to-sim 例子大多是操作/飞行（无人机气动、气动软臂），足式只在辨识一句里被带到；综述承认"considerable gap with respect to the real world"（articulation 推断）。 |
| M3 鲁棒/对抗 RL | §4.2.1：对抗训练，Pinto 的 RARL：再训练一个对手去扰动主策略；DR 里"最低回报的动力学"也被当作对抗样本。 | Pinto et al. 2017, Robust Adversarial Reinforcement Learning（ICML 2017） | 只用两三句话带过，没有评价优缺点。 |
| M4 隐式适应：特权学习/教师-学生 | §4.2.3 "Privileged information"：训练时给仿真特权信息；RMA 用特权信息训练动力学潜变量编码器；非对称 actor-critic；人形教师-学生蒸馏。 | Kumar et al. 2021, RMA: Rapid motor adaptation for legged robots（RSS 2021）；Radosavovic et al. 2024, Real-world humanoid locomotion with reinforcement learning（Science Robotics 9(89)）；Pinto et al. 2018 非对称 actor-critic（作者名/文献在参考文献 [121]，标题链接未核） | 优点：提升训练效率、能大规模训练、可同时针对感知/动力学/执行器差距。缺点：综述没有深入讨论教师-学生不对称带来的问题（只提到 Radosavovic 用 RL+蒸馏联合损失来缓解）。 |
| M5 元学习/快速在线适应 | §4.2.1 Meta Learning：用元强化学习在大范围仿真参数上训练，让策略"internally recognize variations of parameters"；RMA 被放在"beyond explicit meta learning"的例子里；域适应（Domain Adaptation）侧重"观测适应"而非动力学适应。 | Arndt et al. 2020, Meta reinforcement learning for sim-to-real domain adaptation（ICRA 2020）；Kumar 2021（RMA） | 元学习被定位为受自适应控制启发、与 DR 互补；没有讨论部署后持续适应，也没有给评价。 |
| M7 真机训练/微调/持续学习 | §4.2.2：把有限真实数据与仿真混合（co-training）；仿真探索策略搬到真机去收集有用数据；real-to-sim-to-real。 | Niu et al. 2022, When to trust your simulator: Dynamics-aware hybrid offline-and-online RL（NeurIPS 2022）；Torne et al. 2024；Ankile et al. 2024（残差 RL 混合真实与仿真数据，参考文献 [108]，链接未核） | 例子几乎全是操作；没有讲足式真机微调，也没有讲持续学习。 |
| M8 学习+模型基控制 | §6.1："Wrong Models, Better Controllers"：MPC/基于模型的 RL 更省数据；学一个在高回报区域准确的模型比处处均匀准确的模型好；§4.1.3 提高底层控制器频率/带宽、软件栈对齐。 | Guzman et al.（用贝叶斯优化为 MPC 采样物理参数，参考文献 [150]，标题链接未核）；Zhang, Tomizuka, Li 2024（高频阻抗控制，操作，[93]，链接未核） | 综述把它写成开放问题而不是成熟方案；没有讨论足式 WBC/MPC 混合。 |
| M14 世界模型/基于模型 RL | §6.3：世界模型可能是白盒仿真器的替代，从真实数据学，"potentially creating a smaller reality gap"，但有累积误差、泛化差等；§6.1 学控制导向的动力学模型。 | 综述在 §6.3 只给总括性引用（[156–160]），没有点名具体足式世界模型论文 | 作者列出了问题（见第 3 节引用）；未给足式例子。 |
| M15 基础模型/大模型 | §6.5：用仿真合成大规模数据来训练大型机器人模型；也用仿真来评测真实策略；§4.2.2 提到 co-training 对机器人基础模型有帮助。 | 综述只给引用号（[173–176]，[110,111]），未点名足式 | 只从"数据"角度写，没有讲 VLA 做足式控制。 |
| NEW-REG 策略正则/平滑（动作幅度、动作变化、Lipschitz） | §4.2.3：惩罚动作幅度、相邻动作差、速度、加速度、功率；用 loss 做 Lipschitz 平滑比调奖励更好。（我们词表里没有这个节点，但足式部署很常用，所以新建） | Mysore et al. 2021, Regularizing action policies for smooth control with RL（ICRA 2021）；Chen et al. 2024, Learning smooth humanoid locomotion through Lipschitz-constrained policies（arXiv:2410.11825） | 综述认为 loss 式正则优于纯奖励工程（Mysore；Chen 对人形有"similar findings"）。 |
| NEW-SBI 基于仿真的推断 | §6.4：用神经后验估计得到仿真参数的后验分布，再当作 DR 的随机化分布；后验常常多峰（质量和摩擦无法区分）。 | 综述给了 [166–172]（含 BayesSim 系列，Ramos 为共同作者），未点名足式；Muratore et al. 2022, Robot learning from randomized simulations: A review（Frontiers in Robotics and AI 9）作为 DR 综述 | 作者看好，称"will continue to be a popular research topic"；这实际上是"参数不确定性"的一种，但综述没有把它连到不确定性量化或 OOD 检测。 |
| NEW-DESIGN 系统设计层面的缩差距（软件栈对齐、硬件设计、限制动态） | §4.1.3：对齐控制频率/滤波/安全检查；用低延迟、力矩一致的执行器；先低速、避免激进动作。 | Chen et al. 2024（准静态限制，操作，[95]，链接未核）；Zhang et al. 2024 | 实用建议性质，没有定量评价。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "there are no perfect simulators, and therefore there is always a difference from the real world, which we call reality gap." | §1, p.2 | 仿真永远不完美，差距永远存在；目标是让策略不怕差距，而不是消灭差距。 |
| L1 / L3 | "Successful transfer can still occur if the policy is robust against differences between the environments." | §2.3, p.5 | 只要策略足够鲁棒，不必把仿真做到完全真实；这是整篇综述的立场。 |
| L1（执行器） | "General robotics simulators do not simulate the lowest-level controllers, since they strongly depend on the manufacturer of the actuator itself." | §3.3.2, p.10 | 电机内部的底层控制环（滤波、限幅等）通常不在仿真里，也常被厂商锁住，成为执行器差距的主要原因之一。 |
| L1（系统层） | "Such mechanisms change the behavior of the robot and can further widen the reality gap." | §3.4.2, p.11 | 真机上有仿真里没有的安全机制（如虚拟墙），也会拉大差距。 |
| L9 | "can even be dangerous to the robot, its surroundings, and any human in its proximity." | §1, p.2 | 仿真里学到的策略可能利用仿真的漏洞，直接搬到真机可能伤到机器人和人；这是全文唯一一处正面讲真机风险的话。 |
| L6 | "for real-world deployment, it will be challenging to provide standardization across benchmarks, which can hinder fair comparison between methods." | §5.2, p.20 | 任务指标各做各的，很难统一比较。 |
| L6 | "two policies with the same success rate might differ significantly in robustness, and some of the failure modes can be critical in real-world deployment." | §5.2, p.20 | 成功率相同的两个策略，鲁棒性可能差很多；成功率不够用。 |
| L6 | "Importantly, a simulator with high average real-world performance but low SRCC is still problematic." | §5.1, p.18 | 仿真排名和真机排名不相关时，仿真里的改进不能指导真机，仿真的意义就丢了。 |
| L1 / L8 | "it is unclear whether simulation will remain a major tool for robotics development as many challenges persist." | §6, p.20 | 作者自己承认仿真是否仍是主工具并不确定。 |
| L14 | "However, they face problems such as compounding errors in long-term predictions, poor generalization to new environments, difficulty balancing abstraction with realism, and high data requirements." | §6.3, p.21 | 世界模型也有累积误差、泛化差、需要很多数据，不是容易的出路。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M8 / M14 | "an open question remains as to how a robot can most efficiently use a simulator with incorrect parametrization" | §6.1, p.20 | （原句后半为 "to learn either a policy or stochastic world model for use in generating robust, real-world performance"，跨页，未放进引号）仿真参数是错的，怎么还能学出真机上可靠的策略或世界模型，是第一个开放问题。 |
| M14 | "the paradigms of world modeling and simulation may not be so distinct, with simulators naturally providing data to bootstrap world models for deployment in reality." | §6.3, p.21 | 未来仿真器与世界模型可能合流：仿真器给世界模型提供启动数据。 |
| M2 / NEW-SBI | "We believe simulation-based inference methods will continue to be a popular research topic in robotics." | §6.4, p.22 | 看好用统计方法推断仿真参数分布。 |
| M2 | "an open question remains as to how to best leverage differentiable simulation and augment it with learning-based dynamics model." | §6.2, p.21 | 可微仿真怎么与学到的动力学结合还没解决。 |
| M15 / L6 | "an open question is how to overcome the reality gap for the specific downstream purpose of model evaluations" | §6.5, p.22 | 用仿真来评测真实策略时，怎么让"仿真里的成绩"和"真机成绩"对得上。 |

## 5. 与上一篇综述相比（上一篇：Gu et al. 2025 humanoid survey）
我手里没有 Gu 2025 的卡片（cards 目录里当前没有），所以不做逐项对比，由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。就这篇自身可以说明的定位：它不是足式/人形专门综述，而是跨机器人（操作、无人机、导航、足式）的 sim-to-real 总论，价值在于提供一套"差距成因 → 缩小/绕过 → 评测"的框架，而不是足式方法列表。

## 6. 对我们领域的空白说明
- M16 轮足混合运动：只一句话。§3.1.1 Stochasticity（p.7）写地面机器人（轮式或足式）会遇到随机的地面/摩擦变化和杂物，造成不可预测的扰动（该处右栏有边注，故不放进引用表）。没有任何轮足方法、例子或开放问题。L12 在这篇里没有被提及。
- M10 不确定性与 OOD 检测：基本未提及作为方法。只有：§3.2.2 讲传感器噪声有 "range-dependent uncertainty"（p.9）；§4.1.1 提到学随机 RNN 来捕捉接触不确定性（p.13）；§6.4 基于仿真的推断给出参数后验（p.22），这是参数不确定性但没连到"策略是否可信"。L10（不知道自己的估计是否可信）没有被讨论。
- M11 跌倒恢复与恢复技能：未提及（全文无 recover/fall recovery）。
- M12 执行器故障/损伤容错：未提及（全文无 fault/damage adaptation）。最接近的是 §3.1.5 讲磨损、发热使特性随时间漂移（p.8），但没有故障或损伤适应方法。
- M9 安全与约束：只把"安全机制"当作差距来源（§3.4.2，p.11）和"通信丢包时让机器人安全停下"（p.10–11，该处也有边注）；没有安全 RL、约束、安全过滤器、回退策略或免复位训练。L5 只在引言和 §5.1 offline replay 处以"安全/成本限制"一笔带过。
- M17 感知运动：感知差距讲得细（RGB/深度/LiDAR 的仿真缺陷，§3.2，p.7–9；用深度/点云比图像差距小，§4.1.2，p.12–13），但没有专门讲足式地形感知。
- M6 显式状态/参数估计网络：没有单独成类；RMA 的编码器被当作"系统辨识模块"（§4.2.3，p.17）。
- M13 运动先验/模仿：未提及（模仿学习只出现在 co-training 和机器人基础模型语境）。
- L8 部署中的在线适应、持续学习：没有成为主题。"online"只出现在在线系统辨识（§4.1.1）、在线训练（§4.2.1）、RMA 的在线推断；没有 continual/lifelong。
- L9：只有 §1 那一句（见第 3 节）。
- L2：DR 范围靠人工只被轻描淡写，列出自动 DR 作为改进，没有明确称为局限。
- L11 多技能整合：未提及。
- 足式例子位置：四足 Lee 2020 与双足/人形 Radosavovic 2024 在引言（p.3）；Tan 2018、Hwangbo 2019 作为 DR/辨识例子（p.12、p.15）；动作表示 Kim 2023 双足力矩控制（p.14）；人形教师-学生（p.17）；Chen 2024 人形平滑（p.18）；成功率指标引用足式（RMA、Hwangbo，p.19）。

## 7. 可信度标注
- 以上全部内容来自对全文（32 页）的直接阅读；引用表中的原文引用已用脚本与 txt 逐条比对并确认存在，页码为 PDF 页码（按分页符计数，首页为第 1 页，不是期刊印刷页码）。
- 因第 3 节多处文字旁有"Symptom"侧边注，pdftotext 把侧边注与正文穿插，我只选了无侧边注污染的完整句子作引用，所以没有直接引用 §3 中关于电池、接触、通信延迟的句子，只在上文用白话转述（转述来自 §3.1.1、§3.3.1、§3.4.1，p.7、p.10）。
- 作者名单与单位取自 PDF 首页；Ramos 与 Hermans 的双重单位按首页的上标判断，可能略有出入。
- 引用的论文链接：只有参考文献中直接给了 arXiv 编号的（Akkaya 1910.07113、Torne 2403.03949、Chen 2410.11825）写了链接，其余均为"出处取自参考文献，链接未核"。Pinto 2018 非对称 actor-critic、Ankile、Guzman、Zhang/Tomizuka 等条目的标题我没有逐条核对。
- 不确定：§4.2.1 中把 RMA 归入"元学习"一类是综述的归类，不是我的判断；我们词表里 RMA 更接近 M4，所以 M4 与 M5 都标了。
- 发表年份：首次公开 2025-10，期刊 2026（Vol. 9），卡片标题用 2026 对应正式年。
