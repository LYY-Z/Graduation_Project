# 2020｜Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey
- 作者与单位：Wenshuai Zhao, Jorge Peña Queralta, Tomi Westerlund；Turku Intelligent Embedded and Robotic Systems Lab, University of Turku, Finland
- 出处与状态：正式发表，IEEE Symposium Series on Computational Intelligence (SSCI) 2020（会议信息来自任务说明；txt 首页只印了 arXiv 标记 "arXiv:2009.13303v2 [cs.LG] 8 Jul 2021"，未印会议名）
- 链接：arXiv:2009.13303（https://arxiv.org/abs/2009.13303）；IEEE 正式版链接未核
- 全文获取：已读全文（arXiv PDF v2，共 8 页，其中第 7–8 页主要是结论与参考文献）
- 覆盖范围：综述"把仿真里训练的深度强化学习（DRL）策略搬到真机"的方法：域随机化、域适应、系统辨识、模仿学习、元学习、知识蒸馏。应用例子以机械臂操作和导航为主；足式机器人只出现一次（六足机器人，Qin 等人），不是专门讲足式。
- 本卡读法：精读 §II（背景）、§III（方法）、§V–VI（挑战与结论）；§IV 应用与 Table I 略读；参考文献只用来核对论文题目和 arXiv 号。

> 白话背景：这是整条链的第一篇，写得很早（2020），几乎没有"自适应/故障/跌倒恢复"的内容，但把 sim-to-real 的基本方法名词摆出来了，后面的综述都要在它的词汇上往前走。

## 1. 这篇综述怎么给方法分类
作者自己的分类（按章节）：
- §II 背景：A 深度强化学习、B sim-to-real、C 迁移学习与域适应、D 知识蒸馏、E 元强化学习、F 鲁棒 RL 与模仿学习
- §III 方法：A 零样本迁移（zero-shot，指"不在真机上再训练，直接用"）、B 系统辨识、C 域随机化（分视觉随机化和动力学随机化）、D 域适应（差异型 / 对抗型 / 重建型）、E 带扰动学习、F 仿真环境
- §IV 应用：灵巧操作、导航、其他
- 摘要里的五大类：domain randomization、domain adaptation、imitation learning、meta-learning、knowledge distillation

对应我们的 M 节点：域随机化→M1；系统辨识→M2；鲁棒 RL→M3；元强化学习→M5；持续学习/策略蒸馏→M7（弱对应）；模仿学习→M13（弱对应）；§IV 的六足例子→M17/足式一笔带过。
对不上现有 M 节点的：**域适应（把仿真与真实的特征空间对齐、图像翻译）**，建议新建 NEW-DA（见 §6）。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §III-C：与其精确建模真实世界，不如把仿真随机化到覆盖真实分布；分视觉随机化与动力学随机化（质量、摩擦系数、关节阻尼、执行器增益等）。结论称它是最广泛采用的方法。 | ① Tobin et al., Domain randomization for transferring deep neural networks from simulation to the real world, IROS 2017（链接未核）② OpenAI et al., Learning dexterous in-hand manipulation, IJRR 39(1), 2020（链接未核）③ Matas et al., Sim-to-real reinforcement learning for deformable object manipulation, arXiv:1806.07851, 2018 ④ Muratore et al., Data-efficient Bayesian Domain Randomization for sim-to-real transfer, arXiv:2003.02471, 2020 | 优点：最常用、效果有真机证据（灵巧手）。缺点：靠经验试出该随机化什么，解释不了为什么有效；随机化过多反而变差（Matas）。 |
| M2 系统辨识 / real-to-sim | §III-B：用系统辨识（SysID，即测量真实系统参数把仿真校准得更像）得到精确模型；与 DR 一起归入"零样本迁移"。 | ① Kaspar et al., Sim2real transfer for reinforcement learning without dynamics randomization, arXiv:2002.11635, 2020 ② Jeong et al., Modelling generalized forces with reinforcement learning for sim-to-real transfer, arXiv:1910.09471, 2019 | 缺点：真机参数会随温度、湿度、磨损变化，使辨识更难（见 §3）。 |
| M3 鲁棒/对抗 RL | §II-F：Robust RL 显式考虑输入扰动和建模误差，设想一个"坏的甚至对抗的模型"并最大化其下的回报；§III-E 把"扰动"扩展到噪声奖励、多智能体扰动。 | ① Morimoto & Doya, Robust reinforcement learning, Neural Computation 17(2), 2005 ② Tessler et al., Action robust reinforcement learning and applications in continuous control, arXiv:1901.09184, 2019 ③ Mankowitz et al., Robust reinforcement learning for continuous control with model misspecification, arXiv:1906.07516, 2019 | 只用一小节介绍，没有评价优缺点，也没有做足式例子。 |
| M5 元学习与快速在线适应 | §II-E：元学习"学会学习"，用 LSTM 策略并把上一步奖励和动作放进观测，隐状态当记忆；§III 表里有 Arndt 等把 MAML + 域随机化用于 sim2real。 | ① Arndt et al., Meta reinforcement learning for sim-to-real domain adaptation, arXiv:1909.12906, 2019 ② Wang et al., Learning to reinforcement learn, arXiv:1611.05763, 2016 | 结论里说元学习"allow for wider variability of tasks"；没有展开缺点。 |
| M7 真机训练/持续学习（弱） | §II-D 与 §IV-B：用策略蒸馏做持续学习（DisCoRL），多个教师的知识压进一个学生网络；§V 把"持续学习"列为有前景方向。 | ① Traore et al., Continual reinforcement learning deployed in real-life using policy distillation and sim2real transfer, arXiv:1906.04452, 2019 ② Chaffre et al., Sim-to-real transfer with incremental environment complexity for reinforcement learning of depth-based robot navigation, arXiv:2004.14684, 2020 | 注意：这里的"蒸馏"是多任务压缩，不是 RMA 式的特权信息教师-学生，不要映射到 M4。 |
| M13 模仿学习（弱） | §II-F：用专家示范代替手写奖励；可以得到鲁棒 RL 或 sim2real（行为克隆、逆强化学习两类）。 | ① Rajeswaran et al., Learning complex dexterous manipulation with deep reinforcement learning and demonstrations, arXiv:1709.10087, 2017 ② Yan et al., Sim-to-real transfer of accurate grasping with eye-in-hand observations and continuous control, arXiv:1712.03303, 2017 | 只有一小段，不涉及运动先验（AMP 一类）。 |
| NEW-DA 域适应（视觉/特征对齐） | §III-D：差异型、对抗型、重建型三种；多用在视觉任务，也可用于控制任务。 | ① James et al., Sim-to-real via sim-to-sim: Data-efficient robotic grasping via randomized-to-canonical adaptation networks, CVPR 2019（链接未核）② Bousmalis et al., Using simulation and domain adaptation to improve efficiency of deep robotic grasping, ICRA 2018（链接未核）③ Ganin et al., Domain-adversarial training of neural networks, JMLR 17(1), 2016（链接未核） | 缺点：多数算法假设两个域的特征空间相同（"同质"域适应），实际未必成立。 |
| M17 感知（视觉 sim2real） | 视觉随机化用于目标定位、检测、位姿估计、语义分割（§III-C）。 | Tobin 2017（同上）；Tremblay et al., Training deep networks with synthetic data: Bridging the reality gap by domain randomization, CVPR Workshops 2018（链接未核） | 讲的是相机图像，不是足式地形感知。 |
| 足式（一笔带过） | §IV-B 只在导航里提到六足机器人。 | Qin, Gao, Bai, Sim-to-real: Six-legged robot control with deep reinforcement learning and curriculum learning, ICRAE 2019（链接未核） | 只列举，没有分析（见 §6）。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L2 | "researchers tend to study empirically examining which randomization to add, but it is hard to explain formally how and why it works, which thereby brings the difficulty of designing efficiently simulations and randomization distributions." | §V, p6 | 域随机化加什么、加多大，靠人试；没有理论说明为什么有效，也就没法有原则地设计随机化范围。 |
| L2 | "a relevant conclusion from this work is that excessive domain randomization can be detrimental." | §IV-A, p6 | 随机化不是越多越好（Matas 在颜色随机化过多时真机变差）。 |
| L1 / L8 | "many physical parameters of the same robot might vary significantly due to temperature, humidity, positioning or its wear-and-tear in time, which brings more difficulty for system identification." | §III-B, p3 | 同一台机器人的参数会随温度、磨损变化，一次辨识好的模型会过期。 |
| L14 | "the inability to properly simulate the degree of deformability of the objects, with the real robot being unable to grasp stiffer objects." | §IV-A, p6 | 仿真本身模拟不准（此处是可变形物体），真机就抓不了更硬的物体；对应"仿真局限"。 |
| L3 | "an agent deployed in the real world will potentially be exposed to novel experiences that were not present in the simulations" | §I, p1 | 真机会遇到仿真里没见过的情况；作者只是点出，并提到元学习、持续学习是一类对策。 |
| L4 / L9 | "Moreover, learning with real robots requires the consideration of potentially dangerous or unexpected behaviors in safety-critical applications" | §I, p1 | 真机学习有危险；这是为什么要先在仿真里训练的理由。 |
| L5 | "Safety is one of the main challenges towards achieving online training of complex agents in the real-world, from robot arms to self-driving cars" | §I, p2 | 在线真机训练的最大难题之一是安全；本综述明确说不覆盖这一块。 |
| L6 | "the literature focusing on sim-to-real transfer methods is sparse. The first difference with respect to more-established research in learning manipulation is perhaps the lack of standard simulation environments." | §IV-B, p6 | 导航方向缺标准仿真环境，各家用自定义仿真，难以比较。注意这句只针对导航。 |
| L6 | "generalization of existing results with a more comprehensive analysis is also lacking in the literature." | §VI, p7 | 已有结果缺少系统的泛化性分析。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M1+NEW-DA | "(i) integration of different existing methods for more efficient transfer (e.g., domain randomization and domain adaptation)" | §V, p6 | 把域随机化和域适应结合起来用。 |
| M7 / L11 | "(ii) incremental complexity learning, continual learning, and reward shaping for complex or multi-step tasks." | §V, p6 | 从简单到复杂逐步训练、持续学习、奖励塑形，用于复杂或多步任务。 |
| NEW-DA | "most existing algorithms focus on homogeneous deep domain adaptation, which assumes that the feature spaces between the source and target domains are the same." | §V, p6 | 现有域适应假设两个域的特征空间一样，作者希望突破这个限制。 |
| L2 / L6 | "wider theoretical and empirical studies are required to better understand the effect of these techniques in the learning process." | §VI, p7 | 需要更多理论与实验研究，来弄清这些技术到底起了什么作用。 |

## 5. 与上一篇综述相比
链条第一篇，无上一篇。

## 6. 对我们领域的空白说明
- M4（特权学习/教师-学生/历史编码）：未提及。只有 §II-D 的多任务策略蒸馏，不是 RMA 式。
- M6（显式参数估计网络）：未提及。
- M8（学习+模型基控制）：未提及。
- M9（安全与约束）：只一句话点出安全是主要挑战（§I，p2），并明说"we do not cover ... techniques for direct learning in real-world settings"（§I，p2）；没有安全 RL 方法内容。
- M10（不确定性/OOD 检测）：只在 §I（p1）引了 Ramakrishnan et al., Blind spot detection for safe sim-to-real transfer, JAIR 67, 2020（链接未核）这一条引用，没有展开。
- M11（跌倒恢复）：未提及。
- M12（执行器故障/损伤）：未提及；最接近的是 §III-B 里"wear-and-tear"（磨损）一句，但这是参数漂移，不是故障。
- M14（世界模型）：未提及。
- M15（基础模型）：未提及（2020 年之前）。
- M16（轮足混合）：未提及。
- M17（感知运动）：只有视觉域随机化/域适应，没有地形感知。
- 足式：只在 §IV-B 一句 "from six-legged robots [37] to depth-based mapless navigation [39]"（p6），Table I（p4）列了 Qin 的六足例子（课程学习 + 逆运动学），无分析。本文的动力学随机化例子（质量、摩擦、执行器增益）来自机械手（OpenAI），不是足式。
- L9（真机试错风险）：见 §3，只在引言一句；L10（不知道估计是否可信）：未提及；L12（轮足研究不足）：未提及。
- 执行器：只说"需要仿真更准确并考虑动力学变化"（§II-B，p2，"Closing the gap between simulation and reality gap in terms of actuation requires simulators to be more accurate, and to account for variability in agent dynamics."），没有执行器网络之类的具体做法。

## 7. 可信度标注
- 全文（8 页）已读，引文均来自 txt，位置页码按换页符计数。
- 双栏版面：txt 里左右两栏的行是交错的，引文是我按栏顺序拼接的；跨栏的一句（L6 那条）已拼接，建议检查脚本按分段核对。
- "SSCI 2020"这一出处来自任务说明，不是 txt 正文；arXiv v2 日期为 2021 年 7 月。
- 代表论文的题目、arXiv 号取自参考文献列表；Tobin、OpenAI 灵巧手的 arXiv 号参考文献没给，标"链接未核"。
- 把"策略蒸馏"归入 M7、"模仿学习"归入 M13 是弱对应，是我的归类，综述本身没有用我们的节点体系。
