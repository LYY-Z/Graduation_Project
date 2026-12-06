# 2025｜Out-of-Distribution Detection for Safety Assurance of AI and Autonomous Systems
- 作者与单位：Victoria J. Hodge、Colin Paterson、Ibrahim Habli（University of York 计算机系，英国）。来自全文首页。
- 出处与状态：**预印本**（arXiv v1，cs.AI，2025-10-24；arXiv API 未给出期刊/会议注释，页脚仍是占位的 "Citation: Authors. Title. Pages.... DOI:000000/11111."，未见正式发表信息）。
- 链接：https://arxiv.org/abs/2510.21254 ；正式版 DOI 无。
- 本地 PDF：`D:/LYY/Graduation_Project/01_papers/survey_tree/2025_hodge_ood_safety_assurance.pdf`（约 0.86 MB，共 31 页含参考文献）。
- 全文获取：已读全文（arXiv PDF v1）。txt：`S_N5_2025_hodge_oodsafety.txt`（layout）、`R_N5_2025_hodge_oodsafety.txt`（raw）。
- 覆盖范围：综述"自主系统安全保证"语境下的 OOD 检测，按系统生命周期（系统规格 → 数据管理 → 模型学习与验证 → 运行时 → 其他）组织技术，并按学习范式（无监督 / 监督 / 半监督 / 强化学习）与"filter（嵌入模型）/ wrapper（包在模型外）"分类。**不是专讲 RL，也不专讲足式**；RL 只有 §3.7 一小节加 §4.3/4.4 里的几个点，强项是"安全保证怎么用 OOD 检测"的工程视角。2023–2026 年里我们找到的最新、最贴近"自主系统 + RL OOD"的综述型文献，但权威性不如 CSUR / Annual Reviews 类（预印本）。
- 本卡读法：精读 §3.1、§3.7、§4.3 末段、§4.4、§5、§6 全部；略读 §4.1–4.2、§4.5 与参考文献。

## 1. 这篇综述怎么给方法分类
- §3.1 分布偏移分类：covariate shift（输入分布变、标签条件分布不变）、semantic shift（标签/概念变，含 label shift 与 concept shift）、agent-centric / interaction-centric / contextual 偏移（p.5–7）。
- §3.2 技术形态：**filter**（检测器就是模型的一部分，高效但耦合）vs **wrapper**（另挂一个模型，独立、可定制，但要权衡性能）（p.7）。
- §3.3–3.7 按学习范式：无监督（聚类/密度）、监督、半监督（重建误差、边界）、**强化学习**（§3.7，p.9）。
- §4 按生命周期：4.1 系统规格；4.2 数据管理；4.3 模型学习与验证；**4.4 运行时（异常检测 / 数据偏移检测 / 新场景与 ODD 偏移检测，p.15–17）**；4.5 其他；Table 1 总表（p.18）。
- §5 讨论（p.19）；§6 挑战与未来工作：数据、基准、指标、时间尺度、任务特异性、计算复杂度、可解释性、基础模型（p.20–22）。
- 映射到我们的节点：整体 → **M10**；"OOD 触发回退/切换安全控制器" → **M9**；"学动力学模型比对转移" → **M14**（相邻 M10）；基础模型生成回退策略（FORTRESS、AESOP）→ **M15**。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M10 / M14（RL 运行时：动力学一致性检测） | 学训练环境的转移模型，运行时把策略实际观测到的转移与模型预测比较，偏差大即判 OOD（§4.3 末段，p.15） | Prashant et al.（CVAE 学转移动力学，综述条目 [119]）；Gardille & Ahmad（MLP 学转移 + 改进 t 检验，[41]，题目含 "OOD dynamics detection in autonomous driving"）；链接均未核 | 综述只描述做法，不给对比评价；RL 小节说"没有标签，OOD 是相对于智能体与环境的交互"（§3.7） |
| M10（RL 运行时：时序特征检测） | DEXTER：对状态时间序列提特征，孤立森林集成打分（§4.3，p.15） | Nasvytis et al., AAMAS 2024（[108]）；见卡 N5_2024_nasvytis_oodrl | 仅一句介绍 |
| M9（OOD 触发后的切换/回退） | 在深度 RL 控制器外包"切换逻辑 + 安全控制器"，用短时域实时可达性判断危险并切换（§4.4，p.17）；安全滤波器把学到的控制器当"不可信提示者"（§4.3，p.14） | Musau et al.（[107]）；Hsu et al.（[70]，即卡 N4_2024_hsu_safetyfilter）；链接均未核 | 作者强调告警后的动作是"请求人类介入或触发降性能的安全回退"（§4.4） |
| M15（基础模型生成回退） | FORTRESS 用基础模型在线生成回退以防移动机器人 OOD 失败；AESOP 比对当前与历史经验并选回退（§4.4，p.17） | FORTRESS（[40]）；Sinha et al. AESOP（[137]，即卡 N5_2022_sinha_systemood 同一作者的后续线）；链接未核 | 综述列为新兴方向，同时警告基础模型自身的 OOD 能力会因预训练泄漏、微调而下降（§6.8） |
| M10（通用：集成/不确定性/密度/距离） | Table 1 把"模型不确定性估计、集成预测、贝叶斯安全"列入运行时异常检测（p.18） | Table 1 引用 [7]、[88, 39, 132, 98] 等（具体题目未逐条核） | 综述自己点名一个陷阱：被判为 OOD 不等于不安全（§5） |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| M10, L3, **观测型 vs 动力学型** | "Determining what is ID and what is OOD for RL is challenging [50, 108]. Unlike OOD detection for the other paradigms where OOD relates to data, in RL OOD is with respect to the agent's interactions with its environment." | §3.7, p.9 | RL 里没有标签，"分布外"指的是智能体和环境的交互，而不是某张图。 |
| M10, L10 | "Nasvytis et al. [108] categorise sensory shifts which change the observation but not the environment dynamics" | §3.7, p.9 | 观测型（传感）偏移只改你看到的东西，不改环境动力学。 |
| M10, L10, NEW-dynood | "semantic shifts which change the environment dynamics (such as changing the coefficient of friction on the tyres) and represent a knowledge gap (epistemic uncertainty)." | §3.7, p.9 | 改动力学（如摩擦系数）的偏移叫语义偏移，作者把它对应到认知不确定性（知识缺口）。 |
| M10, M9 | "A semantic shift can be detected at run-time by OOD detection using a safety wrapper that analyses the consistency of the observed behaviour against the learned behaviour." | §3.7, p.9 | 动力学变了，要靠"外挂的安全 wrapper 检查实际行为与学到的行为是否一致"来发现，而不是看输入像不像。 |
| L10, M10 | "Most techniques described here do not consider temporal data and its implications for safety." | §4.3, p.11 | 大多数 OOD 技术不考虑时间序列数据。 |
| L10, L6 | "just because a sample is identified as being OOD, this does not mean that it is unsafe." | §5, p.19 | OOD ≠ 危险；用它直接触发保守回退会产生大量误报。 |
| L5, L10 | "Most OOD research focuses on OOD data's impact on the ML component rather than how its impacts propagate and impact the autonomous system." | §5, p.19 | OOD 研究多看模块层面，较少看偏移怎样沿闭环传到整个系统。 |
| L6 | "standard baseline models, methodologies or data sets to compare against are needed for other domains as algorithm performance depends heavily on the choice of OOD samples used for evaluation." | §6.2, p.20 | 图像之外缺标准基准，结果高度取决于用什么 OOD 样本测。 |
| L10, M10 | "an ideal OOD detector should distinguish consistent model errors or distribution shifts from sporadic errors caused by OOD instances." | §6.3, p.21（转述 Sinha et al.） | 好的检测器要能区分"持续的偏移"和"偶发的异常样本"。 |
| L10, L2 | "Generalised OOD detection across all data features is overly pessimistic as it is unaware of which data features are relevant to the robot's task or safety." | §6.5, p.21 | 对所有特征一视同仁地检测 OOD 太悲观，应该只关心与任务相关的特征。 |
| L4, L10 | "Very few papers in the literature provide run-time calculations and even fewer consider worst-case execution times." | §6.6, p.21 | 很少有论文给出检测器的运行耗时和最坏情况。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L10, M10 | "It needs to monitor the data over different time-frames from detecting rapid onset changes," | §4.4, p.15（句子后接 "for example, a lighting failure ... to subtle and slow data shifts"） | 运行时检测要同时覆盖突发变化和缓慢漂移。 |
| L6 | "the more complex the OOD algorithm, the higher the likelihood of decision latency [8]." | §6.4, p.21 | 实时机器人要求检测器快，复杂检测器会带来决策延迟。 |
| L6 | "standard baseline models, methodologies or data sets to compare against are needed for other domains" | §6.2, p.20 | 需要图像以外领域的标准基准和基线。 |
| L10, M9 | "Even performing correctly 99% of the time does not guarantee safety." | §5, p.19 | 评价检测器不能只看准确率或 AUROC，要用系统安全的视角。 |

## 5. 与上一篇综述相比
由主编者补。综述自己引用的同一方向前作有 Sinha et al.（卡 N5_2022_sinha_systemood）和 Hsu et al.（卡 N4_2024_hsu_safetyfilter）。

## 6. 对我们领域的空白说明
- M10 在 RL / 控制回路中的细节：**只有 §3.7 一节（约一页）和 §4.3、§4.4 里几处点名**，无足式任何内容。legged / locomotion / quadruped 在全文检索为 0 次（grep 检索 "legged|locomotion" 无命中）。
- 观测型 vs 动力学型：**有明确区分**（§3.7，转述 Nasvytis），但综述没有讨论"输入层面的认知不确定性（如集成/epinet 的 sigma）能否检测动力学变化"；它只在 §3.1 的概念偏移定义里说概念偏移时 p(x) 不变（p.7，"a concept shift is when p(x) does not change but the labelling p(y|X) does."）。**判断：** 按这一定义，只看输入分布 p(x) 的检测器从原理上看不见纯动力学变化；这是我们的推论，综述没有直接说 RL 里的输入不确定性对动力学变化是否有效。
- 时序 / 闭环检测器：只在 §4.3 点到 DEXTER（时间序列特征）、CVAE / MLP 转移模型，§4.4 点到 ODDIT 前瞻检测；没有讨论"偏移经闭环放大"的机制。
- 基准：未提及任何 RL 的 OOD 基准名（只说其他领域缺基准，§6.2）。
- M12 执行器故障、M16 轮足、L15 复合扰动：**未提及**（仅有"传感器/平台硬件故障可造成 covariate shift"一句，§3.1 p.6；没有执行器故障）。
- 站立 / 姿态 / 转向：未提及。
- 自适应门控 vs 鲁棒回退：只有"告警后请求人类或触发降性能的安全回退"（§4.4），没有讨论"按不确定性连续混合适应与回退"。
- M11 恢复技能作为回退：未提及。

## 7. 可信度标注
- 全部引文来自 arXiv v1 的 pdftotext 输出（layout 版）；页码按 layout 版换页符计数；§3.7 的几条引文已用脚本检索核实位置。
- 预印本，未经同行评审；表 1 中大部分条目（如 [7]、[88]）题目没有逐条查核，不能当作代表论文清单。
- 对"概念偏移 ⇒ 输入检测器不可见"的说法属于我们的判断，已在 §6 标注。
