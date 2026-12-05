# 2022｜A System-Level View on Out-of-Distribution Data in Robotics
- 作者与单位：Rohan Sinha、Apoorva Sharma、Somrita Banerjee、Thomas Lew、Rachel Luo、Spencer M. Richards、Yixiao Sun、Edward Schmerling、Marco Pavone。全文首页写明全部作者属于 Stanford University 的 Autonomous Systems Lab（ASL）；全文未写 NVIDIA 单位（主编者说明中提到的 NVIDIA 关系未在本文中出现）。资助：NASA University Leadership initiative、KACST。
- 出处与状态：预印本。arXiv 2212.14020，v1 2022-12-28，v2 2023-08-25（本卡所读版本）。arXiv 摘要页没有 journal-ref，也没有 comments 字段（2026-12 查看）。Semantic Scholar 引用约 55（主编者提供）。
- 链接：arXiv https://arxiv.org/abs/2212.14020 ；正式版：未见。
- 全文获取：已读全文（arXiv PDF v2，共 9 页：正文约 7 页 + 参考文献约 2 页；pdftotext 提取，按 PDF 页码引用）。
- 覆盖范围：一篇「观点 / 立场」型短文，不是全面综述。作者自己说明："this paper represents neither an algorithmic contribution nor a comprehensive survey"（§I, p.1）。内容：先讲 OOD（分布外数据，即测试时遇到和训练数据不一样的情况）的两种看法（分布偏移 vs 功能不确定性），再简述机器学习界的做法，最后提出机器人「系统级」视角下三个时间尺度的 6 个研究问题（RQ1–RQ6）。贯穿全文的两个例子是配送无人机和家用机械臂，没有足式机器人。
- 本卡读法：全文精读（§III、§IV.B、§V.A–D 为重点），参考文献只核对代表论文。

## 1. 这篇综述怎么给方法分类
- §III 什么让数据成为 OOD：分布偏移（Distributional Shifts：协变量偏移、标签偏移、概念偏移 / 漂移）与功能不确定性（Functional Uncertainty：某个模型 f 在哪里「能胜任」，与 f 怎么被使用有关）。
- §IV 机器学习界的做法（Fig. 2）：§IV.A 应对分布偏移（域泛化：分布鲁棒优化、因果 / 不变性、大模型与数据增强、基础模型；域适应：重加权、特征对齐、持续学习、元学习）；§IV.B 评估功能不确定性（异常输入检测；预测不确定性：校准、保形预测 conformal、贝叶斯近似 / 集成 / MC-dropout）；§IV.C 评测数据集。
- §V 机器人中的开放挑战，按三个时间尺度（Fig. 3）：§V.A 实时决策（RQ1 运行时监控避免 OOD 失败；RQ2 OOD 感知的决策与回退）；§V.B 一个回合内的闭环交互（RQ3 时间相关的 OOD 事件；RQ4 通过决策减小分布偏移）；§V.C 数据生命周期（RQ5 利用运行数据再训练；RQ6 高效选择数据）；§V.D 评测。
- 对应领域 id：§III 功能不确定性、§V.A RQ1、§V.B RQ3 → U4（系统级 / 任务相关 OOD）；§IV.B 异常检测 → U3；§IV.B 预测不确定性 → U2，其中「贝叶斯方法量化认知不确定性」→ U1（只一笔）；RQ2 → U5（运行时监控 + 回退），与 N4 的 S3 / S4 相邻；RQ5、RQ6 → U6（数据闭环）；RQ4「用决策让自己留在分布内」→ 新建 **N5-NEW-stayID**（主动保持在分布内：不是检测 OOD，而是规划时避开数据少的区域，与 U7「去不确定处探索」方向相反，所以单列）。
- 主树对应：§IV.A 域泛化 / 适应 → M1、M5、M7（L3、L8）；§IV.B → M10；RQ2 与安全滤波器 → M9（L5）；§V.D 评测 → L6；§IV.A 基础模型 → M15。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| U3 输入层 OOD / 异常检测 | 判断单个输入是否与训练集不相似：距离、学到的密度模型，常在特征空间里做 | Salehi et al., "A unified survey on anomaly, novelty, open-set, and out-of-distribution detection", arXiv 2110.14051, 2021；Sharma, Azizan, Pavone, "Sketching curvature for efficient out-of-distribution detection for deep neural networks", UAI 2021（PMLR 161）；Richter & Roy, "Safe visual navigation via deep learning and novelty detection", RSS 2017 [综述引用] | ML 中"lively field"，有专门综述和 OpenOOD 基准；但综述指出这类方法一般只适用于协变量偏移 | 训练分布可以建模或可度量距离；高维输入要先降到特征空间 |
| U2 预测不确定性 / 校准 / 保形预测 | 让模型直接输出置信度：校准（置信度与错误率一致）、保形预测（以高概率包含真值的区间）、集成与 MC-dropout 近似贝叶斯 | Guo et al., "On calibration of modern neural networks", ICML 2017；Ovadia et al., "Can you trust your model's uncertainty? evaluating predictive uncertainty under dataset shift", NeurIPS 2019；Lakshminarayanan et al., "Simple and scalable predictive uncertainty estimation using deep ensembles", NeurIPS 2017 [综述引用] | 方法多、实现成熟；但分布偏移下校准难以保持（见 §3 第 1 条） | 校准与保形预测通常需要与测试同分布的校准数据；贝叶斯方法计算昂贵 |
| U4 系统级 / 任务相关 OOD、失败预测 | 不只问「输入少不少见」，而问「这个误差会不会让整个系统失败」；用全栈传感器在失败发生前预测 | Farid, Veer, Majumdar, *Task-driven out-of-distribution detection with statistical guarantees for robot learning*, CoRL 2021（PMLR 164）；Farid et al., "Failure prediction with statistical guarantees for vision-based robot control", arXiv 2202.05894, 2022；Luo et al., *Sample-efficient safety assurances using conformal prediction*, WAFR XV, 2023 [综述引用] | 早期研究：综述说这些方法"show promise"但常常不面向目标、靠经验、偏移下不可验证 | 需要定义下游性能度量（如着陆表现、是否失败）；统计保证通常要求可交换 / 同分布的校准回合 |
| U4 时间相关 OOD / 偏移跟踪 | 一个回合内输入时间相关，违反 i.i.d. 假设；需要在执行中检测「影响性能的偏移」；已有工作多在任务之间而不是长期部署中检测 | Podkopaev & Ramdas, "Tracking the risk of a deployed model and detecting harmful distribution shifts", ICLR 2022；Farid, Veer, Majumdar 2021（同上） [综述引用] | 大部分仍开放 | 需要能在线观察到损失或风险信号 |
| U5 运行时监控 + 回退 | 监控器、不确定性感知决策、回退策略要联合设计；回退本身不能引入新危险；控制理论的安全滤波器在动力学和状态已知时可纠正黑箱策略 | Fisac et al., "A general safety framework for learning-based control in uncertain robotic systems", IEEE TAC 64(7), 2019；Leung et al., "On infusing reachability-based safety assurance within planning frameworks for human-robot vehicle interactions", IJRR 39, 2020；Rahman, Corke, Dayoub, "Run-time monitoring of machine learning for robotic perception: A survey of emerging trends", IEEE Access 9, 2021 [综述引用] | 单个安全滤波器理论较成熟；「可认证地把监控和回退接成闭环」在复杂系统中被称为 broadly understudied | 安全滤波器需要已知系统动力学与状态（综述原话 "where system dynamics and state are known"）；回退常依赖冗余或替代信息源 |
| N5-NEW-stayID 主动保持在分布内 | 机器人可以通过决策减少分布偏移，如无人机在数据少的区域避免激进机动；也包括由数据采集策略与测试策略不同引起的偏移（模仿学习、离线 RL） | Ross, Gordon, Bagnell, "A reduction of imitation learning and structured prediction to no-regret online learning", AISTATS 2011；Levine et al., "Offline reinforcement learning: Tutorial, review, and perspectives on open problems", arXiv 2005.01643, 2020 [综述引用] | 作为框架在模仿学习、离线 RL 中常用；在规划层面量化「胜任域」仍是开放问题 | 需要一个可用于规划的「胜任域」度量 |
| U6 数据闭环 / 再训练 | 运行数据再训练、按回合分组做分布鲁棒 / 多任务 / 元学习 / 因果学习；选哪些数据存储和标注（主动学习） | Richards et al., *Adaptive-control-oriented meta-learning for nonlinear systems*, RSS 2021；Nagabandi et al., "Learning to adapt in dynamic, real-world environments through meta-reinforcement learning", ICLR 2019；Lesort et al., "Continual learning for robotics", Information Fusion 58, 2020 [综述引用] | 已有初步工作；主动学习"need to be tailored to robotics" | 需要存储与标注预算；失败数据极少 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| U2, L10a | "it is generally challenging to ensure that the confidence measures we use to assess functional uncertainty remain calibrated under distributional shift. For example, the softmax output distribution of classification networks is often confidently wrong on OOD data" | §IV.B, p.4 | 置信度在训练分布内也许是准的，一旦分布变了就不再可靠；分类网络在 OOD 数据上常常「很自信地错」。 |
| U3, U4, L10 | "Assessing the functional uncertainty on the model's inputs is an important first step towards this goal, but is not sufficient to monitor the performance of the overall robotics stack." | §V.A, p.5 | 只检查模型输入是否异常不够，要看误差传到整个系统后会造成什么后果。 |
| U3 | "However, such methods generally only apply to covariate shifts." | §V.A, p.5 | 现有 OOD 检测与不确定性方法大多只处理「输入分布变了、输入到输出的关系没变」的情况；关系本身变了（概念偏移）就管不了。 |
| U5, U4 | "these early approaches are often not goal-oriented, heuristic, or unverifiable under distribution shift." | §V.A, p.6 | 机器人领域早期的监控和失败预测方法常不针对任务目标、靠经验规则、在分布偏移下无法验证。 |
| U5, L5 | "certifiably closing the loop on runtime monitors and fallbacks in complex systems like our drone delivery example is a broadly understudied problem." | §V.A, p.6 | 在复杂系统里，把监控器和回退策略接成闭环并给出可证明的保证，研究很少。 |
| L5 | "provable safety guarantees are virtually unattainable for autonomous systems without making restrictive assumptions" | §V.A, p.5 | 不做很强的假设，自主系统几乎不可能有可证明的安全保证，所以要靠运行时监控。 |
| U4, L8 | "the learned model's inputs will be correlated over time, violating the standard ML assumption that test samples are i.i.d." | §V.B, p.6 | 机器人在一个回合里连续看到的输入是相关的，不满足「测试样本相互独立」的常见假设，很多 OOD 统计方法的前提因此不成立。 |
| U4, L10 | "we consider developing methods that certifiably detect performance-impacting shifts during execution without i.i.d. assumptions as a largely open problem." | §V.B, p.6 | 在执行过程中、不依赖独立同分布假设、并且有保证地检测「会影响性能的偏移」，基本还没解决。 |
| L8, L15 | "slowly degrading actuators can make the predictions of a learned dynamics model dangerously inaccurate." | §III, p.2 | 执行器慢慢退化属于「概念漂移」，会让学到的动力学模型的预测变得危险地不准。这是全文唯一提到执行器的地方。 |
| U6, L9 | "it is insufficient to keep a buffer and upload it when an incident or failure occurs because reliability requirements make system failures extremely rare, even when learning-enabled subcomponents often make errors." | §V.C, p.7 | 只在出事时保存数据不够：系统级失败极少，但子模块其实经常犯错，失败数据太少，学不出来。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| U4, U5 | "Can we leverage full-stack sensory information at runtime to detect if a decision system relying on a learned model f will perform poorly, before a failure occurs?" | §V.A RQ1, p.5 | 能否用整套传感器信息，在失败发生之前预测「依赖学习模型的决策系统要表现不好了」。 |
| U4 | "we need to reason about how functional uncertainty propagates through the decision-making system and devise goal-oriented measures of uncertainty on f that capture system-level performance." | §V.A, p.5 | 要研究不确定性如何沿决策系统传播，并设计以任务目标为准的不确定性度量。 |
| U5 | "This entails the joint design of real-time runtime monitors, uncertainty-aware decision ... and fallback strategies." | §V.A RQ2, p.5 | 监控器、不确定性感知的决策算法、回退策略要一起设计，不能各做各的。 |
| U4 | "RQ 3 asks how we can distinguish consistent model errors induced by OOD conditions from sporadic errors, which may be tolerable." | §V.B, p.6 | 要区分 OOD 引起的持续性误差与可以容忍的偶发误差。 |
| N5-NEW-stayID | "a drone can avoid aggressive maneuvers in regions where it has limited data to mitigate the consequences of potential errors in a learned dynamics model" | §V.B RQ4, p.6 | 机器人可以主动避开自己数据少的区域，减小学习模型出错的后果。 |
| L6 | "an essential task is developing community benchmarks with held-out OOD scenarios that more closely reflect the organic failure modes a mature system may experience throughout varied real-world deployments." | §V.D, p.7 | 需要社区基准：预留的 OOD 场景要接近真实部署中自然出现的失败模式。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（-layout 版全文）：「legged」 0、「quadruped」 0、「walking」 0、「hexapod」 0、「locomotion」 0。「robot」 95 次、「drone」 30 次、「actuator」 1 次（§III p.2，退化执行器）、「calibrat」 4 次、「fallback」 5 次。即：完全没提足式机器人；控制层面只以无人机的学习动力学模型、风扰元学习为例。
- 可借鉴点 1（看后果的 OOD，即任务相关的失败预测）：原领域做法是定义下游性能（如着陆表现、是否失败），用全栈信号预测「系统要失败了」，并用保形预测给统计保证（Farid 2021/2022、Luo 2023） → 解决「输入看起来正常但后果在变坏」或「输入少见但无害」两类误判 → 搬到学习型足式的前提：要有可在线计算的性能 / 失败信号（如跟踪误差、跌倒），以及一批可作校准的回合数据；保证依赖回合之间的同分布假设 → 对应 L10、L10a、L6。
- 可借鉴点 2（监控器与回退联合设计，并检查回退本身是否安全）：综述以「无人机降落不能落在繁忙道路上」说明回退也要被认证；安全滤波器在动力学和状态已知时可纠正黑箱策略 → 解决「检测到异常之后怎么办」 → 前提：要有一个在 OOD 情况下仍可信的回退控制器或模型；安全滤波器需要已知动力学与状态，这正是 OOD 时难满足的 → 对应 L5、L9、M11F。
- 可借鉴点 3（回合内的时间序列检测，区分持续误差与偶发误差）：原领域引用 Podkopaev & Ramdas 的部署风险跟踪 → 解决单步检测器对噪声过敏或反应慢的问题，也能处理「慢慢退化」的执行器 → 前提：每一步能观察到某种误差或损失信号；需要不依赖 i.i.d. 的统计工具（综述称仍开放） → 对应 L8、L10、L15。
- 可借鉴点 4（用额外传感器 / 经典方法交叉核对学习模块）：综述建议把机械臂策略的抓取与经典方法算出的抓取比较、用额外传感模态判断能否成功；并引用 Rahman 2021 的「模块间一致性检查」 → 解决「学习模块自信地出错、自身不确定性又不升高」的问题，因为核对信号独立于该模块 → 前提：要有一个独立的模型或传感器能给出同一量的估计；两者分歧时还需判断谁错 → 对应 L10a 自信地估错。
- 可借鉴点 5（主动留在分布内）：RQ4 主张规划时避开数据少的区域，例如数据少时不做激进机动 → 解决 OOD 外推（检测之前先少进入 OOD） → 前提：要能量化「胜任域」并接入决策 / 规划 → 对应 L3、L5。
- 本综述没有的内容：没有讨论认知 / 偶然不确定性如何分离及其失效方式（只有 §IV.B 一句"Bayesian methods allow us to quantify epistemic uncertainty"）；没有执行器故障诊断或故障与环境变化如何区分；没有足式 / 轮足平台。

## 7. 可信度标注
- 引文全部来自 arXiv v2 PDF 的 pdftotext 输出（raw 版 R_A_2212.14020.txt，并对照 -layout 版）。页码按换页符计数：p.1 摘要与 §I–II，p.2 Fig.1 与 §III，p.3 §IV.A，p.4 §IV.B–C 与 §V 开头，p.5 RQ1–RQ2，p.6 §V.A 末尾、§V.B、RQ5 开头，p.7 §V.C 余下、§V.D、§VI，p.8–9 参考文献。
- §4 RQ2 那条引文中用省略号省去了 PDF 跨行断开的 decision-making algorithms 一词，以避免断字差异。
- 状态：arXiv 摘要页无 journal-ref 与 comments，按预印本处理；作者单位只写 Stanford ASL，NVIDIA 未在全文中出现，本卡不写。引用数为主编者提供，未核。
- 这是立场文章，6 个 RQ 和"Recent Trends"段是作者观点与简短举例，不是系统综述；代表论文多来自作者本组（Stanford ASL、Princeton Majumdar 组），选取可能偏向自家工作。
