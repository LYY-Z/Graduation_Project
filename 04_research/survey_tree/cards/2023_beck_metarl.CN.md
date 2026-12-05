# 2023｜A Survey of Meta-Reinforcement Learning（v4 改名为 A Tutorial on Meta-Reinforcement Learning）
- 作者与单位：Jacob Beck, Risto Vuorio（并列一作）, Evan Zheran Liu, Zheng Xiong, Luisa Zintgraf, Chelsea Finn, Shimon Whiteson；牛津大学（Oxford）与斯坦福大学（Stanford）。
- 出处与状态：**已正式发表**。arXiv 摘要页（2026-12 抓取）原文：Comments 栏写 "Published in Foundations and Trends in Machine Learning as "A Tutorial on Meta-Reinforcement Learning"." 以及 "For the earlier version titled "A Survey of Meta-Reinforcement Learning", see v3 in the submission history"；Journal reference 栏写 "Foundations and Trends in Machine Learning: Vol. 18, No. 2-3, pp 224-384 (2025)"。txt 首页另给 DOI: 10.1561/2200000080。版本：v1 2023-01-19，v2 2024-08-14，v3 2024-08-16，v4（当前）2025-05-29。
  - 注意：本卡读的 txt 是 **v4（教程版）**，标题已改为 Tutorial，不是 2023 年 v1 的原貌；后文所有页码都是这份 v4 PDF 的页码。卡片按综述原始年份归 2023，但引用内容以 v4 为准（含 2024–2025 年的少量新增，如 Team et al. 2023 的 Ada、Beck et al. 2025）。
- 链接：arXiv https://arxiv.org/abs/2301.08028 ；正式版 DOI 10.1561/2200000080（Foundations and Trends in Machine Learning）。
- 全文获取：已读全文相关部分（arXiv PDF v4，共 164 页；其中参考文献约 PDF 126–164）
- 覆盖范围：通用"元强化学习（meta-RL，让智能体学会'怎么学习'，从而面对新任务时少量数据就能适应）"综述。机器人只占 §5.1 约三页，足式（腿式机器人）只在一句话里点到名，不是足式专题；评估对象大多是 2D 导航、MuJoCo 之类的玩具/仿真基准。覆盖 2017–2022 年 NeurIPS/ICML/ICLR 等会议（附录 A），不覆盖神经科学里的 meta-RL。
- 本卡读法：精读 目录、§1 引言、§2.2/2.5/2.6、§3 开头与 3.1 的权衡段、3.2 的权衡段、3.3 的任务推断与权衡段、3.5（贝叶斯自适应）、3.7（基于模型）、§5.1 机器人、§6 开放问题全文；其余（§2.4 算法伪代码、§3.4 探索细节、§3.8 理论、§4 many-shot 方法细节、§5.2 多智能体）略读或只检索关键词。

> 白话背景：这篇的"任务"（task）指一个 MDP（马尔可夫决策过程，即一套具体的环境规则）。机器人领域里，"摩擦、质量、地形不一样"就相当于"不同的任务"。meta-RL 的目标是：在训练时见过一批这样的任务，部署时遇到新的一个，靠很少几次尝试就适应。

## 1. 这篇综述怎么给方法分类
先按"任务分布 + 每个任务给多少学习预算"分三类问题（§2.5, PDF 23）：
- few-shot 多任务（§3，PDF 28–88）：新任务只给几个回合（episode）去适应。**这是主体。**
- many-shot 多任务（§4.1）：新任务要成千上万回合，目标是学出比人工设计更好的通用 RL 算法。
- many-shot 单任务（§4.2）：只有一个任务，边训练边"元学习"来加速训练本身。（作者指出 few-shot 单任务"没有研究"。）

few-shot 内部按"内循环（inner-loop，部署时负责适应的那个过程）怎么参数化"分三族（§3 开头 PDF 29、Table 3.1 PDF 30）：
- §3.1 Parameterized Policy Gradient（PPG，参数化策略梯度，即 MAML 一类：学一个好初始化，部署时再做几步梯度）。
- §3.2 Black Box（黑箱，如 RL2：用循环网络/Transformer 把历史经验编码进隐状态，不做显式梯度）。
- §3.3 Task Inference（任务推断：显式推断"当前是哪个任务"，再把推断出的任务向量喂给策略）。它又分"有特权信息（privileged information，仿真里才知道的真值参数）"和"无特权信息"两种。
- 横切话题：§3.4 探索与元探索、§3.5 贝叶斯自适应最优（Bayes-adaptive，把"对任务的不确定性"当作状态一部分）、§3.6 监督信号（元模仿学习、in-context learning）、§3.7 基于模型的 meta-RL、§3.8 理论。
- §5.1 机器人单独成节，并给了 Table 5.1（按"仿真到真机 / 真机元训练 × 黑箱/任务推断/PPG × 无模型/有模型"分）。

对应我们的节点：
- M5（元学习与快速在线适应）：整篇的主题；黑箱 = 循环/历史适应，PPG = MAML。
- M4（隐式适应：特权学习/教师-学生/历史编码）：§3.3 的"带特权信息的任务推断"，作者在 §5.1 明确说它与 RMA 几乎相同（见下）。
- M6（显式参数估计）：§3.3 里预测任务参数的那一支（Humplik 等；机器人里的 Yu 2017 在线系统辨识）。
- M14（世界模型/基于模型）：§3.7 与 §5.1 的 model-based meta-RL。
- M7（真机训练/持续学习）：§5.1 "real-world meta-training" 一行与 §5 开头的 continual RL。
- M9、M10：只在动机和 §3.5/§6.3 里间接出现（见 §6 空白说明）。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M5（PPG / MAML 路线） | §3.1：学一个好初始，部署时用策略梯度微调；机器人里 PPG 方法"主要建立在 MAML 上"（§5.1, PDF 103）。 | ① Finn et al. 2017a，MAML（Table 3.1，ICML；链接未核）② Song et al. 2020b, Rapidly Adaptable Legged Robots via Evolutionary Meta-Learning, IROS（链接未核；足式，用进化策略做元学习）③ Arndt et al. 2020（机器人；标题此处未核）④ Ghadirzadeh et al. 2021（机器人；标题此处未核） | 优点：保证收敛到局部最优，对分布外任务较稳（Xiong et al. 2021 的实验，Figure 3.2）。缺点：梯度方差大、需要很多回合才能适应，不适合"很少几次尝试"；元训练同样耗样本；在稀疏奖励环境上反而更差（§3.1, PDF 38–39）。机器人里"通常比黑箱方法需要更多次 rollout"。 |
| M5（黑箱 / 循环适应） | §3.2：用 RNN/Transformer 读历史，隐状态里就是"当前任务是什么"。机器人里用 context 向量条件化策略（§5.1, PDF 102）。 | ① Duan et al. 2016b, RL2 与 Wang et al. 2016（Table 3.1；链接未核）② Akkaya et al. 2019, Solving Rubik's Cube with a Robot Hand, arXiv:1910.07113（仿真到真机，黑箱；非足式）③ Schwartzwald & Papanikolopoulos 2020, Sim-to-Real with Domain Randomization for Tumbling Robot Control, IROS（链接未核） | 优点：对新信息反应最快（"不会摸两次热炉子"）。缺点：分布外泛化差；元训练难（RNN 梯度消失/爆炸，Transformer 更难训，需要课程学习和蒸馏）（§3.2, PDF 45–46）。 |
| M4（任务推断+特权信息；RMA 类） | §3.3：训练时利用仿真里已知的任务参数当监督，推断出任务向量再喂给策略。§5.1 说 IMPORT 类算法"几乎完全相同"地被 RMA 用于仿真到真机。 | ① Humplik et al. 2019, IMPORT 一类（Table 3.1；链接未核）② Kumar, Fu, Pathak, Malik 2021a, RMA: Rapid Motor Adaptation for Legged Robots, RSS，arXiv:2107.04034（参考文献给出该编号）③ Kumar, Ha, Liu 2021b, Error-Aware Policy Learning（参考文献标题截断，链接未核）④ Yu et al. 2020b, Learning fast adaptation with meta strategy optimization, IEEE RA-L 5(2)（链接未核；足式） | 评价：任务推断样本效率高、可借特权信息稳定训练；缺点是遇到"训练时没学到的任务表示"就失败（Rimon et al. 2022，§3.3 权衡段, PDF 56）。作者借 RMA 说明 meta-RL 知识对机器人"大有用处"。注意：全文只出现 RMA 这一次，没有展开其结构。 |
| M6（显式参数/系统辨识） | §3.3：用监督损失让网络预测任务参数；§5.1 把 Yu 2017 归入任务推断。 | ① Yu, Tan, Liu, Turk 2017, Preparing for the Unknown: Learning a Universal Policy with Online System Identification, RSS, doi 10.15607/RSS.2017.XIII.048 ② Humplik et al. 2019（同上） | 优点：预测目标有物理含义。缺点：综述没有单独评价"显式估计 vs 隐式潜变量"的差别。 |
| M14（基于模型的 meta-RL） | §3.7、§5.1：适应动力学模型，再用 MPC（模型预测控制，往前规划几步再重规划）控制；作者认为对机器人更合适：样本效率高，且"适应动力学模型有时比适应策略更容易"。 | ① Nagabandi et al. 2019a/b, Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning, ICLR 2019（在真机上元训练）② Kaushik, Anne, Mouret 2020, Fast online adaptation in robotics through meta-learning embeddings of simulated priors, IROS ③ Belkhale et al. 2021, Model-based meta-reinforcement learning for flight with suspended payloads, IEEE RA-L 6(2)（均链接未核） | 优点：样本高效。缺点：综述在 §3.7 开头说"大多数 meta-RL 文献是无模型的"，所以此节很简略；渐近性能常低于无模型（§3.7, PDF 82 引 Clavera 2018 等）。 |
| M7（真机元训练 / 持续） | §5.1：真机元训练"相对少见"；多数在仿真训练再部署。§5：meta-RL 可作为 continual RL（任务在智能体一生中变化）的子程序。 | ① Nagabandi et al. 2019c, Deep Online Learning Via Meta-Learning: Continual Adaptation for Model-Based RL, ICLR 2019（链接未核）② Walke et al. 2022, Don't Start From Scratch: Leveraging Prior Data to Automate Robotic Reinforcement Learning, CoRL（学会自己复位任务）③ Zhao et al. 2021, MELD, CoRL | 评价：meta-RL 的适应很省数据，但"把元训练搬到真机"成本更高，所以大多数仍靠仿真（§5.1, PDF 102）。 |
| M1（域随机化） | 全文**没有把域随机化当成一个方法族来讨论**；只在参考文献标题（Schwartzwald）里出现，并在 §5.1 说"不同任务可通过改仿真器参数轻松创建"。 | Schwartzwald & Papanikolopoulos 2020（同上） | 综述把"改仿真参数造任务分布"视为 meta-RL 元训练的天然做法，却没有比较域随机化与 meta-RL 的优劣。 |
| M15（基础模型，仅 §3.6 一笔） | §3.6：in-context learning（在序列模型激活里学习）可视为元模仿学习；大语言模型的 few-shot prompting 暗示类似能力可用于 meta-RL（PDF 78–80）。 | Team et al. 2023, Ada / XLand 2.0（§3.2、§6.1 多次引用；Transformer + 课程 + 蒸馏）；Lee et al. 2024（in-context RL）（链接均未核） | 只是指出相似性，没有讨论机器人大模型/VLA。 |
| M3、M8、M9、M10、M11、M12、M13、M16、M17 | 全文没有作为主题出现，详见 §6。 | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1 | "Instead, the sim-to-real gap, induced by the simulator generally required for meta-raining, presents a significant hurdle." | §5.1, p104 | 机器人上最大的障碍不是探索，而是元训练必须用仿真带来的仿真—现实差距。（原文 "meta-raining" 为原文笔误。） |
| L4 | "However, while meta-RL enables efficient adaptation during deployment, it comes at the expense of sample-inefficient meta-training on multiple tasks" | §5.1, p102 | 部署时适应快，代价是元训练要在很多任务上消耗大量样本。 |
| L4 | "meta-RL is only applicable when upfront data collection is relatively cheap, or adaption during deployment is prohibitively expensive." | §6.4, p119 | 只有"前期数据便宜"（如有仿真器）或"部署时适应太贵"时，用 meta-RL 才划算。 |
| L3 / L2（分布窄） | "so far their success is mainly achieved on narrow task distributions, while the ultimate goal of meta-RL is to enable fast acquisition of entirely new behaviors." | §6.1, p109 | 目前的成功主要在窄任务分布上（例如只变几个参数），离"快速学会全新行为"还远。 |
| L3 | "Generalization to such out-of-distribution (OOD) tasks is important since a meta-RL agent is likely to encounter unexpected tasks in the real world." | §6.1, p110 | 真实部署一定会遇到训练分布以外的任务，所以分布外（OOD）泛化很重要。 |
| L3 | "if the meta-testing task distribution is sufficiently dissimilar to the meta-training task distribution, then any sort of meta-learning can be catastrophic" | §6.1, p114（§6.4 p121 重复） | 如果测试任务和训练任务差得太远，元学习学到的"归纳偏置（inductive bias，对任务结构的预设）"是错的，反而可能比从头学更糟。 |
| L3 | "they often struggle to generalize outside of p(M)" | §3.2, p46 | 黑箱（循环）适应方法对训练任务分布 p(M) 以外的任务泛化吃力。 |
| L3 | "In the case where a novel task cannot be represented using the task representations learned during meta-training, task inference methods fail" | §3.3, p56 | 任务推断类（含 RMA 类潜变量）遇到训练时表示不出来的新任务就失效。 |
| L8 | "Learning in a non-stationary problem is an open area of research extending beyond online meta-RL." | §6.2, p116 | 非平稳（环境/数据分布随时间变）下的学习是未解决的问题。注意：此处的非平稳指"单任务训练时策略在变导致数据分布变"，不是部署时环境漂移。 |
| L8 | "In continual RL, the task, or MDP, can change throughout the lifetime of an agent." | §5, p100 | 持续强化学习（continual RL）里任务会在智能体一生中变化；作者只给了一句话说明 meta-RL 可被当作子程序，没有深入评估。 |
| L10 | "Optimally handling uncertainty in the task distribution is difficult" | §3.3, p48 | 对"当前是哪个任务"的不确定性做到最优处理很难；综述的不确定性是"任务后验"，不是对自己估计可信度的校准。 |
| L6 | "Existing meta-RL methods cannot yet achieve satisfactory performance on many of these more challenging benchmarks" | §6.1, p112 | 在更宽、更真实的基准上，现有 meta-RL 效果还不令人满意。 |
| L6 | "there are no unified criteria on how to split the training and test tasks on the chosen domain(s)." | §6.2, p116 | many-shot 方法没有统一的训练/测试任务划分标准，难以互相比较。 |
| L13 | "Meta-RL replaces engineering effort and domain expertise with computation, and in doing so, trades-off interpretability for performance." | §6.4, p120 | 元学习用计算换工程经验，代价是可解释性差。 |
| L9（动机层面） | "particularly if every action the robot takes risks damaging the kitchen." | §3, p28 | 作者用"机器人在客户厨房里每个动作都可能弄坏东西"来说明为什么要在部署前（仿真或有人监督下）元训练。这是动机，不是对真机试错风险的研究。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L3 / L2 | "Consequently, future work should focus more on generalization of few-shot meta-RL methods to broader task distributions." | §6.1, p109 | 未来要在更宽的任务分布上元训练。 |
| L3（OOD 优雅失败） | "Ideally, OOD methods make use of their inductive bias where possible, and fail gracefully (e.g., defaulting to an engineered learning algorithm), where it is not possible." | §6.1, p114 | 理想的 OOD 方法：能用先验就用；不能用时"优雅失败"，退回人工设计的学习算法。这是全文最接近"检测到自己不行就回退"的一句，但没给任何检测手段。 |
| L3 | "more work remains to be done on how to adaptively handle larger distribution shifts between training and test tasks." | §6.1, p114 | 对较大的训练—测试分布偏移如何自适应处理，仍待研究。 |
| L6 | "Consequently, we need to design benchmarks that are diverse, in addition to having clear task structures." | §6.1, p112 | 需要既多样、结构又清晰的基准。 |
| L4 / L9 | "This is particularly suitable for scenarios where online exploration and data collection is costly and even dangerous, while offline logs of historical behaviors are abundant, such as in robotics and industrial control" | §6.3, p117 | 离线元训练+离线适应适合机器人这类"在线探索昂贵甚至危险"的场景；作者说其余三种在线/离线组合"尚未充分探索"。 |
| M9（安全，图注） | "allows for safe meta-learning and safe-adaptation by forgoing all exploration, but places additional demands on the data provided." | §6.3 图 6.2 图注, p117 | 完全离线（元训练和适应都用离线数据）可以免去探索而更安全，但对数据质量要求更高。 |

## 5. 与上一篇综述相比
上一篇：Moos et al. 2022, Robust Reinforcement Learning: A Review of Foundations and Recent Advances（卡：2022_moos_robustRL.CN.md）。仅凭两篇文本可确认的差异：
- 立场不同：Moos 讲"最坏情况下也不垮"（对手/不确定集合，M3），Beck 讲"见过一批任务，部署时少量数据就适应"（M5）。Moos 的鲁棒是**不适应**（一个固定策略扛住变化），Beck 的是**适应**（策略随经验改变）。
- 机器人与足式：Moos 的实验几乎全是仿真基准；Beck 有专门的 §5.1，列出足式（Yu 2017、Yu 2020b、Song 2020b、Kumar 2021a RMA 等）、操作、飞行等真机/仿真到真机工作，并明确把 sim-to-real 差距列为机器人 meta-RL 的主要障碍。
- OOD：Moos 把"实验只变少量参数"视为局限；Beck 同样指出任务分布太窄（§6.1），并进一步给出"OOD 时可能灾难性"的判断和"优雅失败"的期望。两篇在"分布窄/多参数同时变化"上互相印证。
- 重叠很少：Beck 全文没有 min-max、对手、RARL、EPOpt 的内容（这些是 Moos 的核心）；Moos 没有 task inference/RMA 的内容。Beck 只在多智能体部分提到 "robust agent"（§5.2, PDF 107），与 Moos 的鲁棒不是一回事。
- 两篇的共同空白：都没有系统讲 M11 跌倒恢复、M12 执行器故障、M16 轮足、M17 感知运动。

## 6. 对我们领域的空白说明
- M10 不确定性与 OOD 检测：**只有任务后验层面的不确定性**。§3.5 把"对动力学和奖励的不确定性"放进状态（Bayes-adaptive MDP，信念 = 后验），并说"最优探索只减少会提高未来回报的不确定性"（PDF 66）。没有提到集成（ensemble）、认知不确定性（epistemic uncertainty）或 OOD 检测器。§6.1 只说"希望 OOD 时优雅失败"（PDF 114），没给方法。这是对 L10 的实质空白：不知道自己的适应是否可信，综述没有回答。
- M11 跌倒恢复/恢复技能：**未提及**（全文没有 fall / stand-up / recovery 作为技能；"recover" 只在算法含义里出现）。
- M12 执行器故障/损伤容错：**未提及**。"damage" 只出现在"厨房被弄坏"的比喻里（PDF 28、73）。§5.1 提到"电机电压（motor voltages）"不同，是参数变化而非故障。
- M16 轮足混合运动：**未提及**（"wheel" 零次）。L12 同样空白。
- M17 感知运动：**只一句话**：引言里作为深度 RL 成功例子提到 Miki et al. 2022（Learning robust perceptive locomotion for quadrupedal robots in the wild, Science Robotics）（PDF 6）；没有讨论。
- M1 域随机化：**未作为方法族讨论**；只有一篇题目含域随机化的论文被引用（PDF 102 与参考文献）。L2（域随机化过保守）没有涉及。
- M3 鲁棒/对抗：基本**未提及**（只在多智能体里"worst case performance... robust agent"，§5.2, PDF 107）。
- M9 安全与约束：**只有动机和图注**，没有安全 RL、约束、安全滤波器、复位免除（reset-free）。仅 Walke et al. 2022 被一笔提到"学会自己复位任务"（§5.1, PDF 102）。L5 完全空白。
- M13 运动先验/模仿：meta-模仿学习在 §3.6，但没有讲 AMP/参考动作。
- M2 执行器建模/SysID：未单独讨论；只有 Yu 2017 的在线系统辨识被归入任务推断。
- L8 部署中的非平稳与持续适应：**只一笔带过**。§5 开头一句话把 continual RL 当作 meta-RL 的应用（PDF 100），列了 Al-Shedivat 2018b、Nagabandi 2019c 等；§6.2 的"非平稳"指训练期的非平稳。综述自己没有评价这条线在机器人上成不成熟。
- L9 真机试错风险：只作动机；没有讲硬件损坏、复位。
- 机器人适应中的"探索"：作者明确判断"探索不是机器人 meta-RL 最难的障碍"（§5.1, PDF 104），原因是机器人要泛化的平台/地形一开始就能被观察到。这一判断与我们关心的"适应期间的探索与不确定性"有张力，值得注意：综述的探索理论（§3.4–3.5）主要为"任务需要主动探测才能辨识"的场景（找厨房里的物品、稀疏奖励）而设计。

## 7. 可信度标注
- 出版状态来自 arXiv 摘要页原文（Comments 与 Journal reference 栏），已逐字写入；"v1–v4 日期"来自同一页。DOI 来自 txt 首页。
- 全文引用均来自 v4 txt 并标注了 PDF 页（以 \f 计页）。方法族评价与表格内容来自 §3.1–3.3、§5.1、§6；§3.4、§3.8、§4、§5.2 只略读，未写入卡片的细节不要当作综述结论。
- 代表论文只抄录了综述 §5.1 与表格中的归属和参考文献条目；Arndt 2020、Ghadirzadeh 2021 的标题我没有在参考文献里核对到；其余标"链接未核"的条目没有查 arXiv。RMA 的 arXiv 编号 2107.04034 直接来自参考文献条目 "abs/2107.04034"。
- 拿不准：（1）把 Yu 2017 归 M6、Humplik/IMPORT 归 M4 是我的节点映射，综述自己都归"任务推断"；（2）"M4≈RMA 类"依据的只有 §5.1 一句话，综述没有解释 RMA 的两阶段结构。
- 注意版本差异：v1（2023）可能没有 Ada、Beck 2025、"Tutorial"措辞等 v4 新增内容，我无法在这份 txt 里区分。
