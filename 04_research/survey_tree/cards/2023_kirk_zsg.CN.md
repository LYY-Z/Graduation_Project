# 2023｜A Survey of Zero-shot Generalisation in Deep Reinforcement Learning
- 作者与单位：Robert Kirk, Tim Rocktäschel, Edward Grefenstette（University College London）；Amy Zhang（UC Berkeley / Meta AI Research）。
- 出处与状态：**正式发表**。Journal of Artificial Intelligence Research (JAIR) 76 (2023) 201–264（txt 首页："Submitted 08/2022; published 01/2023"）。
- 链接：arXiv https://arxiv.org/abs/2111.09794 （v6，2023-01-19）；正式版为 JAIR 同卷期。
- 全文获取：已读全文相关部分（arXiv PDF v6，共 64 页；PDF 第 1 页 = 期刊第 201 页，即 PDF 页 = 期刊页 − 200）。PDF 存于 `01_papers/survey_tree/2023_kirk_zsg_generalisation.pdf`（6.7 MB）。
- 覆盖范围：通用深度 RL 的"零样本泛化（ZSG，zero-shot generalisation：训练时没见过的环境，部署时不再学习、直接上）"综述。给出统一形式化（上下文 MDP, CMDP）、基准分类、方法分类。**不是**足式/机器人专题；机器人只在 sim-to-real（仿真到真机）和动力学变化处出现；主体基准是游戏/Procgen/视觉任务。明确**不覆盖**需要测试环境数据的适应方法（few-shot meta-RL、迁移 RL、持续 RL）。
- 本卡读法：精读 摘要、§1、§2、§3.3–3.7、§4.3、§5.1.1、§5.1.3、§5.2.4、§5.4、§6 全文；§4.1–4.2（环境与评测协议列表）、§5.2.1–5.2.3、§5.3 略读。

> 白话背景：CMDP（上下文 MDP）把"一族环境"写成 MDP + 一个上下文变量 c（可以是摩擦、质量、关卡种子……）。训练只见一部分 c（训练上下文集），测试用另一部分。"零样本"= 部署后只能靠单个回合内的在线推断，不能再用新数据重新训练。

## 1. 这篇综述怎么给方法分类
先按"训练/测试上下文集的关系"分问题（§3.4、§4.2、Fig. 3）：IID（同分布）、插值、**组合插值（combinatorial interpolation，每个因素单独见过但组合没见过）**、外推（extrapolation，超出训练范围）。再按"变化类型"分（Table 1）：观测、状态、动力学、奖励。

方法（§5，Tables 2–3）按"解决思路"分三大类：
- §5.1 让训练与测试更相似：§5.1.1 数据增强与**域随机化**；§5.1.2 环境生成（课程/自动生成）；§5.1.3 改优化目标（含**鲁棒 RL，worst-case 优化**）。
- §5.2 处理训练—测试差异：§5.2.1 归纳偏置；§5.2.2 正则化与简化；§5.2.3 学习不变性；**§5.2.4 在线适应（Adapting Online）**。
- §5.3 RL 特有问题：§5.3.1 RL 特有问题；§5.3.2 不过拟合的更好优化。

对应我们的节点：M1（§5.1.1 DR）、M3（§5.1.3 鲁棒 RL / RARL）、M4 + M5（§5.2.4：UP-OSI、RMA、RL2/VariBAD 等在线上下文推断）、M14（§5.2.4 动力学模型集成/自适应；§6.6 称其"未充分研究"）、M7/L8（§6.1 持续 RL，作为"放宽零样本"的方向）。M2、M6 仅以 UP-OSI（在线系统辨识）一笔出现。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | §5.1.1：DR 本质是"造一个非单点的训练上下文集再随机采样"；机器人 sim-to-real 的起点。 | Tobin et al. 2017；Peng et al. 2018 (Sim-to-real transfer of robotic control with dynamics randomization)；OpenAI et al. 2019a (ADR, Automatic Domain Randomisation)；Ren et al. 2020 (Minimax DSAC，对抗式 DR)（链接均未核） | 优点：变化范围已知时最有效。缺点：范围外就失效；随机化越强优化越难、样本效率越低（原文见下面第 3 节前两行）。 |
| M3 鲁棒/对抗 RL | §5.1.3：鲁棒 RL 通过 worst-case 优化（最大化扰动集合里的最小性能）提升对未见动力学的 ZSG；RARL 视为"对抗式域随机化"。 | Pinto et al. 2017 (RARL)；Abdullah et al. 2019 (WR2L)；Mankowitz et al. 2020 (SRE-MPO)；Chen & Li 2020（鲁棒 RL 概述）（链接未核） | §2 认为鲁棒 RL 是 ZSG 的一个子问题，且之前综述"只简短概述"。没有给出鲁棒策略 vs 自适应策略的优劣比较。 |
| M4 + M5 + M6 在线适应（隐式/上下文推断） | §5.2.4：在单个回合内学一个上下文编码器/推断网络，条件化策略或动力学模型；这类方法"常配合 DR，但目标是上下文条件化的自适应策略，而不是对所有上下文都不变的策略"。 | Yu et al. 2017 (UP-OSI，在线系统辨识)；Kumar et al. 2021 (RMA)；Ball et al. 2021 (AugWM)；Duan et al. 2016 (RL2)；Zintgraf et al. 2020 (VariBAD)；Ni et al. 2021（简单循环方法与精调后可匹敌专门算法，含鲁棒 RL 和 meta-RL 设置）（链接未核） | 综述说它们"都在 ZSG 任务上有提升"，但承认这些方法的主要目标是更长时域的适应（§5.2.4 末）；全篇**没有**比较"适应 vs 固定鲁棒策略"的失败条件。 |
| M14 世界模型/MBRL | §5.2.4 与 §6.6：动力学模型集成/元学习后做 MPC；§6.6 认为 MBRL 对 ZSG"未充分研究"，大多数方法是无模型的。 | Seo et al. 2020 (TW-MCL)；Nagabandi et al. 2019b (MOLe)、2019a (GrBAL/ReBAL)；Ball et al. 2021；Anand et al. 2021（链接未核） | 优点：对新奖励、新观测可更强泛化（§6.6）。"能适应变化动力学的世界模型更难"（§6.6 原文）。 |
| M7 / L8 持续学习 | §6.1：放宽零样本假设的"最合理方式"是转向持续 RL；与 ZSG 互补，二者可能有权衡。 | Khetarpal et al. 2020（持续 RL 综述）；Powers et al. 2021 (CORA)（链接未核） | 作者要求更多持续 RL 基准；不评价具体机器人持续适应。 |
| M15 基础模型 | 仅 §6.4 提到"自然语言目标 + 预训练模型"可提升 ZSG（Hill 2020b; Lynch & Sermanet 2021）。 | 同左（链接未核） | 一笔带过，与机器人大模型无关。 |
| M9 | 只在动机（§3.7）：RL 在真实世界在线学习"不够安全或样本高效"，所以要离线/仿真训练再零样本转移。 | — | 动机层面，无方法。 |
| M2、M8、M10、M11、M12、M13、M16、M17 | 全文未作为方法族出现。 | — | 见 §6。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L2 / L3（DR 范围外失效） | "In practice there is only so far this approach can go, as stronger types of variation often cannot be captured by this simple method." | §5.1.1, p26 | 数据增强/域随机化只能覆盖"已知、简单"的变化；更强的变化捕捉不到。 |
| L2 / L4（DR 越强越难学） | "as the training environment instances are increasingly augmented or randomised, optimisation becomes increasingly difficult, which often makes these methods much less sample-efficient." | §5.1.1, p28 | 随机化范围越大越难优化、越费样本——这是"为什么不能无限加大随机化范围"的原因。 |
| L3（外推必败） | "In more difficult protocols which involve extrapolation of some form, zero-shot generalisation is unlikely to occur at all with standard RL methods, as there is no reason to expect a policy to generalise correctly to entirely unseen values." | §4.3, p25 | 一旦测试情形超出训练范围（外推），标准 RL 几乎不会自己泛化。 |
| L3 / L15（多因素同时变化更难） | "The more there are, the more difficult the evaluation protocol." （上文：外推或组合插值的变化因素数量） | §4.3, p25 | 同时有多个因素处在"没见过的组合/范围"里，难度单调上升。综述把这当作评测难度排序，不是方法结论。 |
| L3（没有万能方法） | "we need stronger inductive biases targeted towards specific types of extrapolation, as there is unlikely to be a general-purpose algorithm that can handle all types of extrapolation" | §5.4, p38 | 外推没有通用解，必须针对变化类型加归纳偏置；并要说明这个偏置何时会有害。 |
| L3（元学习假设违反零样本） | "Most work on Meta RL, which is traditionally concerned with fast adaptation, assumes access to multiple training episodes in the testing CMDP, violating the zero-shot assumption." | §5.2.4, p33 | 经典 meta-RL 在新环境里要多个回合，不是"部署即上"；单回合内适应的工作才与 ZSG 对口。 |
| L5 / L9（安全与零样本的关系） | "Even if the policy will continue learning during deployment, it still needs to be reasonably good at deployment time (i.e. zero-shot), otherwise it wouldn't be safe to deploy it." | §3.7, p14 | 即使部署后继续学，**一开始**就得足够好，否则不安全。这是整篇支持"零样本底线"的理由。 |
| L8（适应 vs 零样本的权衡） | "Note that there may be tradeoffs between good zero-shot performance and good continual learning performance" | §3.7, p14 | 好的零样本表现与好的持续学习表现之间可能有权衡，怎么选取决于具体问题——但综述没有量化。 |
| L5 / L13（适应后要重验证） | "it will be beneficial to have a single model which performs well zero-shot without having to be continually updated, as after each update these verification and auditing steps will likely have to be repeated." | §3.7, p14 | 高风险场景里，持续更新的策略每次更新都要重新验证，所以固定的零样本模型有吸引力。 |
| L6（基准） | "Measuring zero-shot generalisation along specific factors of variation is impossible without significant effort" （指纯程序化生成基准） | §4.3, p23 | 没有可控的变化因素，就无法单独测某一种泛化；作者推荐"程序化生成 + 可控因素"的混合基准。 |
| L1 | "it would be beneficial to have a fully simulated benchmark for testing sim-to-real methods" | §6.2, p40 | 仿真到真机缺一个纯仿真的快速基准，目前评测要真机。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L3 / L8 / M5 | "Enabling the policy to learn and adapt online, and learning this adaptation, would likely improve performance. These approaches would also be more suited to tackling stronger forms of variation (Section 6.4), as online adaptation may be necessary in these scenarios." | §6.6, p43 | 作者的方法方向：把 meta-RL 式的在线适应改成零样本场景用；变化越强越需要在线适应。 |
| L3（动力学变化） | "Investigating what these other forms of dynamics variation are and whether studying them would be useful is promising future work." | §6.4, p42 | 除 sim-to-real、多智能体外，还有哪些动力学变化类型值得研究，仍待发现。 |
| M12 边缘 | "More generally, work on robotics and continuous control tends to address some forms of dynamics variation either in how the robot itself is controlled (e.g. due to degrading parts) or in the environment (e.g. different terrain)." | §6.4, p42 | 全文**唯一**提到"部件退化"的地方，作为动力学变化的一个例子；没有展开，也没有提故障。 |
| L8 / M7 | "The most sensible way of relaxing the zero-shot assumption is to move into a continual RL" | §6.1, p38 | 想放宽零样本，最合理的做法是持续 RL（环境一直在变，系统需持续适应）。 |
| L6 | "Hence, we recommend work on building new CRL benchmarks, to make progress on CRL and ZSG together." | §6.1, p39 | 持续 RL 的基准不够，要做新基准，和 ZSG 一起推进。 |
| L3 / M14 | "Learning a world model and combining it with planning methods can enable stronger forms of generalisation, especially to novel reward functions (if the reward function is available during planning)." 紧接着："World models which can adapt to changing dynamics will be more challenging" | §6.6, p44 | 世界模型+规划是未充分探索的方向；但"随动力学变化而适应的世界模型"更难，综述只给了 Seo 2020 一个初步例子。 |

## 5. 与上一篇综述相比
上一篇（按本树）：卡 `2023_beck_metarl.CN.md`（Beck et al., meta-RL）。
- 立场：Beck 讲"见过一批任务，部署时少量数据适应"；Kirk 讲"部署时不再学习，单回合内推断也算"，并把 meta-RL 的多回合适应排除在外（§5.2.4）。两篇**互补**：Beck 的 §6.1 说"测试任务离训练任务太远时元学习可能灾难性"，Kirk §4.3 说"外推时标准 RL 几乎不会泛化"，结论一致。
- Kirk 给出了 Beck 没有的东西：CMDP 形式化、"插值/组合插值/外推"的难度分级（§3.4、§4.3）、变化类型（观测/状态/动力学/奖励）的分类，以及 RARL、鲁棒 RL、DR 都放进同一张表（Tables 2–3）。
- 两篇的共同空白：都没有 M10 的 OOD 检测、没有 M11/M12/M16。

## 6. 对我们领域的空白说明
- M10 不确定性与 OOD 检测 / L10 / L10a：**未提及**作为方法。全文无"不确定性估计、集成检测 OOD"；§6.6 要求的是更强的归纳偏置与在线适应，而不是"检测自己不行再回退"。
- "适应何时比鲁棒/零样本策略更差"：**未给出条件**。只有两处相关：§3.7 "好的零样本与好的持续学习之间可能有权衡"；§6.1 零样本是持续学习的前提。没有 gating（门控）或回退到鲁棒策略的讨论（全文无 fallback）。
- M11 跌倒恢复：**未提及**。
- M12 执行器故障/损伤：**只一笔带过**：§6.4, p42 "degrading parts" 作为例子，无方法、无评测。
- M16 轮足、M17 感知运动：**未提及**（足式/轮式零次；M17 只有视觉泛化基准，非地形感知）。
- L15 多因素同时变化/复合故障：**只作评测难度概念**：§4.3 认为外推/组合插值的因素越多越难；没有机器人上多种扰动同时发生的方法或实验。
- L5 / M9 安全：**只有动机**（§3.7 零样本才安全；§6.2 Dulac-Arnold 的 9 条真实世界属性中含"reasoning about constraints"，p39 脚注 6）。没有适应期间的安全保证。
- 站立/静止、转弯：**未提及**。
- 机器人范围：仅 sim-to-real（§6.2、§6.4）与 DR 起源（Tobin/Peng/OpenAI）。

## 7. 可信度标注
- 全部引文来自 arXiv v6 的 `pdftotext -layout` txt（`S_2023_kirk_zsg.txt`），页码按换页符计 PDF 页，已用脚本核对引文存在。
- "代表论文"全部取自综述正文；未核对 arXiv 号，故标"链接未核"。
- 拿不准：把 UP-OSI 归 M6 与 RMA 归 M4 是我的节点映射，综述自己都放在"在线适应"一类。§4.1–4.2（基准清单）与 §5.2.1–5.2.3、§5.3 只略读。
