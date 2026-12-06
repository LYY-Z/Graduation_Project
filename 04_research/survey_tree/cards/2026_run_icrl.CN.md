# 2026｜In-Context Reinforcement Learning under Non-Stationarity: A Survey
- 作者与单位：A Run（Independent Researcher）；Ziluo Ding（Beijing Innovation Center of Humanoid Robotics，通讯作者）。
- 出处与状态：**预印本**（arXiv:2607.11906v1 [cs.AI]，2026-07-01）。未见期刊/会议信息；作者为独立研究者 + 一家人形机器人中心，**权威性弱于 JAIR/FnT 类综述**，是目前能找到的最新、与"上下文适应 + 环境变化"最对口的综述。
- 链接：arXiv https://arxiv.org/abs/2607.11906 ；无正式版。
- 全文获取：已读全文相关部分（arXiv PDF v1，共 63 页）。PDF 存于 `01_papers/survey_tree/2026_run_icrl_nonstationary.pdf`（1.6 MB）。
- 覆盖范围："上下文强化学习（ICRL，in-context RL：模型参数部署后不变，只靠历史交互记录（上下文）推断任务并改进动作）"在**环境会变（非平稳）**时的综述。覆盖算法蒸馏、决策预训练 Transformer、长上下文 meta-RL、检索增强、价值/模型感知 ICRL，以及 LLM agent 作为"桥接案例"。**明确不覆盖**：部署期微调、"领域专用的机器人或多智能体综述"（§1，p2）。不是足式专题，机器人只在"人形机构的作者单位"和"VLM/世界模型 agent"一行里出现。
- 本卡读法：精读 摘要、§1、§3.4、§4.1/4.5、§5.1–5.3、§6.8、§6.12、§7.1–7.2、§8.1、§9.2、§10 全文；§6.1–6.7、§6.9–6.10、§8.2–8.9、§9.1/9.3 略读。同类综述 Moeini et al. 2025 (arXiv:2502.07978，A Survey of In-Context RL) 本卡**只读到摘要/检索摘要**，未建卡（见回复）。

> 白话背景：普通适应方法默认"任务是固定的，历史越多越准"。本综述指出：环境若中途变了，旧的历史会"过期"，反而误导策略（stale context）。这与"检测到自己的估计不可信时要退回稳妥策略"是同一类问题。

## 1. 这篇综述怎么给方法分类
- 三个问题（§4，Fig. 5/6，Tables 5–7）：**What changes（什么变了）**：奖励/偏好、动力学、观测、动作语义、指令/工具接口、任务分布、行为策略、时域/资源，共 8 类；**How the change unfolds（怎么变）**：突变、渐变、周期复现、支持集扩张、季节性、对抗最坏情形，共 6 种；**Visible（看得见吗）**：显式给出、部分可观测、潜变量/混淆、延迟、噪声/损坏，共 5 种（§4.1–4.3, p14–17）。作者要求这三个轴**独立报告**（§4，p14）。
- 方法族（§6）：§6.1 算法蒸馏与学习历史；§6.2 监督式 ICRL 与决策预训练 Transformer；§6.3 高效序列骨干（S4/Mamba）；§6.4 长上下文 meta-RL；§6.5 检索增强；§6.6 价值感知与贝叶斯；§6.7 动作空间/接口适应；§6.8 基于模型的上下文规划；§6.9 上下文压缩与世界模型；§6.10 LLM/基础模型 agent；§6.12 跨族教训（Table 9、方法族图）。
- 上下文生命周期（§5.3，p20–22）：write（写入）→ index → retrieve → compress → **trust（信任/影响力分配）** → forget/isolate。

对应我们的节点：M5（整篇主体：黑箱/循环/上下文适应）；M4（§2、§9.2 的任务推断：Humplik et al. 2019、epistemic-POMDP）；M14（§6.8 基于模型的上下文规划）；M15（§6.10、Table 9：决策基础模型、通才序列 agent）；M9（§10.2 安全 ICRL：Moeini 2025a、Kwon 2026 Q-Barrier）；M10 仅在"uncertainty gate / 价值融合"处间接出现；M1 在 §3.4 被作为"不等于"的对照。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M5（算法蒸馏 / 监督式 ICRL / 决策 Transformer） | §6.1–6.2：把改进轨迹或任务示例喂给 Transformer，靠前向传播推断任务。 | Laskin et al. 2023 (Algorithm Distillation)；Lee et al. 2023（supervised ICRL）；Chen et al. 2021 (Decision Transformer)；Janner et al. 2021（链接均未核） | 风险：AD "over-trusts stationary histories"，监督式 ICRL 的 next-action 损失"rewards stale imitation"（方法族图，§6.12, p29）。 |
| M5（长上下文 meta-RL） | §6.4：循环/Transformer/外部记忆整合长历史与延迟反馈。 | Melo 2022；Grigsby et al. 2024a;b (AMAGO)；Elawady et al. 2024 (RELIC)；Bauer et al. 2023 (AdA)（链接未核） | "环境变了，更长的历史既增加证据也增加污染"（§6.4, p26）。 |
| M4（任务推断/潜变量） | §2 与 §9.2：把当前 regime 当隐变量、上下文当证据；引用 Humplik 2019、Killian 2017（HiP-MDP）、Ghosh 2021（epistemic-POMDP）。 | Humplik et al. 2019；Rakelly et al. 2019 (PEARL)；Zintgraf et al. 2020 (VariBAD)；Killian et al. 2017（链接未核） | 诊断："PEARL/VariBAD 需要评估 mode-conditioned 回报与混淆矩阵"（Table 8）；未涉及 RMA 类足式方法。 |
| M14 | §6.8：模型感知 ICRL，从上下文推断动力学再规划。 | Son et al. 2025；Xu et al. 2026c；Hafner et al. 2019 (PlaNet)（链接未核） | 关键风险：见 §3 引文 R3——从过期历史推断出错误动力学，然后自信地照着规划。 |
| M10（间接） | §5.3：trust 可由"reliability score, uncertainty gate, value-fusion weight, safety filter, or regime posterior"实现；§6.6 价值/贝叶斯融合。 | Berkes et al. 2026；Tarasov et al. 2025；Liu et al. 2026（链接未核） | 综述把"信任分配"作为独立设计问题，**没有**提供具体的 OOD 检测或校准方法。 |
| M9 | §10.2：安全 ICRL 扩展为带成本预算的受约束问题；Q-Barrier：冻结的安全 ICRL 策略可能需要"动作级潜变量预算和成本过滤器"。 | Moeini et al. 2025a (Safe in-context RL, arXiv:2509.25582)；Kwon et al. 2026 (Latent Q-barrier shielding)（后者链接未核） | 标为 "Seeded"（有起点）：约束漂移下的有效性仍需单独测试。 |
| M15 | §6.10、Table 9：决策基础模型、LLM reward-feedback agent、VLM/世界模型 agent；风险是"规模可能掩盖过期上下文失败"。 | Reed et al. 2022 (Gato)；Polubarov et al. 2025；2026（链接未核） | 把这些当"桥接案例"，不当核心。 |
| M1 | §3.4 "Non-Stationarity Is Not Domain Randomization"：DR/留出任务评测测的是任务条件化泛化，不测上下文失效。 | — | 见 §3 引文 R2。 |
| M3、M7、M8、M11、M12、M13、M16、M17、M2 | 未作为主题。M7 只以 continual ICRL（Wang et al. 2025d）、lifelong ICRL（Xu et al. 2024）出现。 | — | 见 §6。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L8（核心论点） | "Previously useful context can therefore become stale, misleading, or useful again when an old regime returns." | 摘要, p1 | 环境变了以后，旧历史可能过期、有误导性；旧环境回来时又变得有用。 |
| L3 / L8 | "A model can therefore generalize well to a new stationary task while still failing when the task changes halfway through an episode" | §3.4, p13 | 能泛化到"新的固定任务"，不等于能应付"任务中途变化"。适应评测必须区分这两种。 |
| L10a（自信地估错） | "A model-based in-context planner may infer the wrong latent dynamics from stale history and then plan confidently under that wrong model." | §6.8, p27 | 用过期历史推断出错误的动力学，然后很自信地按它规划——最贴近"原因误判/自信地估错"的一句。 |
| L10 / L8（任务本身） | "which context helps, when it helps, when it hurts, and how a frozen agent can know the difference." | §10.3, p47 | 作者把"上下文何时帮忙、何时有害、冻结的 agent 如何分辨"定为下一阶段的核心问题。 |
| L10 / M10（信任机制） | "In an explicit system, trust may be implemented by a reliability score, uncertainty gate, value-fusion weight, safety filter, or regime posterior." | §5.3, p21 | 信任（对证据的影响力分配）可以用不确定性门控等实现；综述只列举，不评价哪种好。 |
| L8（长上下文并非越多越好） | "Increasing the context window can improve adaptation by making more evidence available, but it can also increase the fraction of invalid evidence, make attention more diffuse, and amplify high-salience pre-shift trajectories." | §5.2, p19 | 历史越长不一定越好：无效证据比例也会上升。 |
| L8（规模解不了） | "If the answer is no, then robust non-stationary adaptation is unlikely to emerge reliably from scale alone." | §7.1, p31 | 若训练数据里没有"旧证据变错"的情形，只靠扩大规模不会自动学会应对非平稳。 |
| L6（评测） | "One agent can score well by performing strongly before a shift and failing afterward." | §8.1, p34 | 平均回报会掩盖变化后的失败；应报告"变化前—变化后—恢复"整条曲线。 |
| L6 | "the area still lacks a shared taxonomy and reporting standard" | §1, p3 | 领域缺少统一的分类和报告标准。 |
| L5 / M9 | "a context item may be reward-valid but safety-invalid after a constraint or cost shift." | §10.2, p47 | 一条历史证据可能"对奖励仍有效，但对安全已失效"——奖励有效性与安全有效性要分开测。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L8 / L6 | "Train on invalidation, not only adaptation." | §10.1, p45 | 训练历史里要包含"旧证据变错"的时刻，而不是只有平稳的越学越好。 |
| L10 / L8 | "A strong policy with a weak context manager can fail, while a modest policy with a good validity filter can recover quickly." | §10.3, p47 | 作者主张把"决策模型"和"上下文管理/有效性过滤"分开设计和评测；好的过滤器比更强的策略更管用。 |
| L6 | "a recent-only policy can excel on one-way drift, and an append-all policy can excel on stationary or recurring tasks, but neither by itself solves context validity." | §4.5, p18 | "只看最近"与"全都记着"各自只在特定变化模式下好用，都不是通解；评测需同时含"该丢旧的"和"该找回旧的"。 |
| L5 / M9 | "Truly open for non-stationary ICRL." （上下文毒化/对抗性过期记忆的现状栏）；同表 Constraint and Safety Shifts 为 "Seeded"（有起点） | §10.2 Table 18, p46 | 作者自己把"约束/安全漂移"归为已有起点但未解，把"上下文被污染"归为真正开放。 |
| L3 / L8（OOD 部署下的安全） | "that a frozen safe-ICRL policy may need an action-level latent budget and cost filter, not only a longer history, to preserve a useful reward-safety tradeoff." | §10.2, p47 | OOD 部署下，冻结策略可能需要动作层面的安全过滤器，而不只是更长的历史。 |

## 5. 与上一篇综述相比
上一篇（按本树）：卡 `2023_kirk_zsg.CN.md`（零样本泛化）与 `2023_beck_metarl.CN.md`（meta-RL）。
- 本篇把前两篇的"适应"问题从"新任务"推进到"任务中途会变"。它自己说：ICRL 综述（Moeini 2025b）"mainly organize the field around pretraining objectives, architectures, context formats, evaluation protocols, and theoretical mechanisms"，非平稳设置"remains comparatively underexamined"（摘要, p1）。
- 与 Kirk 一致：Kirk 说外推时标准 RL 难泛化、零样本是安全底线；本篇补充"上下文适应在漂移下的特有失败模式"（stale imitation、context inertia 等，Table 8, p20）。
- 与 Beck 一致：Beck 说"OOD 时元学习可能灾难性"，本篇给出了具体机制（旧证据锚定）。
- 本篇引用 Kirk et al. 2023 与 Beck et al. 2023，把它们放在"相邻综述"表中（Table 2, p4）。

## 6. 对我们领域的空白说明
- M10 / L10 / L10a：**有概念、无方法**。有"信任/不确定性门控"的位置（§5.3）和"自信地估错"的风险句（§6.8），但没有 epistemic uncertainty（认知不确定性）估计、集成、OOD 检测的具体方法或比较。
- "适应何时不如鲁棒/零样本策略"：**间接**。§4.5 指出"只看最近"与"全记着"都不是通解；§10.3 要求"有效性过滤"；但全文**无 fallback（回退到鲁棒策略）**的讨论（全文检索 fallback 零次），也没有给出"适应 vs 固定鲁棒策略"的失败边界。
- M11 跌倒恢复：**未提及**。
- M12 执行器故障/损伤：**未提及**（全文无 actuator/fault）。最近的是 §4.1 的"动力学漂移"与"one-way degradation（单向退化）"作为时间模式，仅引 Khetarpal 2022、Abel 2023，无机器人例子。
- M16 轮足、M17 感知运动：**未提及**（全文无 wheel/legged/locomotion/quadruped）。
- L9 真机风险、L1 sim-to-real：**未提及**；§1 明确排除"领域专用的机器人综述"。
- L15 多因素同时变化/复合故障：**只有分类层面**：§4（p14）说三个轴可以"同时"描述一个设置，但要求"独立报告"；没有"多个变化同时发生"的方法或评测。
- L5 / M9 安全：有一小节（§10.2）与 Q-Barrier 一例，对象是约束 RL 环境，不是机器人硬件。
- 站立/静止、转弯：**未提及**。
- 权威性提示：**单一预印本、独立作者**；表格中"Seeded/Partly seeded/Truly open"的分级是作者自己的判断，不是社区共识。

## 7. 可信度标注
- 全部引文来自 arXiv v1 的 `pdftotext -layout` txt（`S_2026_run_icrl.txt`），页码为 PDF 页，已用脚本核对引文在文中存在并取页。
- "代表论文"来自综述正文引用，未逐一核对 arXiv 号；Moeini 2025a 的 arXiv 号 2509.25582 来自综述参考文献条目。
- §3 表中"Table 8"诊断说明与 §6.12 方法族图的风险句（"over-trusts stationary histories" 等）是我从版面文字整理的转述，未作为引号引用；原文表格在 p20、p29。
- 拿不准：（1）我把"信任/不确定性门控"映射到 M10，是节点映射，综述自己没用 M10 的语言；（2）提议新节点见回复（NEW-ctxvalid）。
- 略读章节：§6.1–6.7、§6.9–6.10、§8.2–8.9、§9.1/9.3，其中的细节不要当作我已核对的结论。
