# 2024｜Robust Deep Reinforcement Learning Through Adversarial Attacks and Training: A Survey（v3 于 2026-06 大幅修订）
- 卡片类型：**综述**（对抗攻击 + 对抗训练视角的鲁棒 RL 综述）。配套的"基准论文"卡见 `2025_gu_robustgymnasium.CN.md`（基准论文，不是综述）。
- 作者与单位：Lucas Schott, Josephine Delas, Hatem Hajri, Elies Gherbi, Reda Yaich, Nora Boulahia-Cuppens, Frederic Cuppens, Sylvain Lamprier；IRT SystemX、Sorbonne Université（ISIR）、Polytechnique Montréal、Safran Tech、Université d'Angers。
- 出处与状态：**预印本**。arXiv 摘要页（2026-12 抓取）：v1 2024-03-01，v2 2024-12-11，v3（当前）2026-06-09；Comments 栏 "83 pages, 17 figues, 3 table, 15 algorithms"；Journal reference 栏**为空**（未见正式发表记录）。卡片按首次提交年 2024 归档，内容读的是 **v3（2026 版）**，比 v1/v2 多了混合攻击（ASA-PPO）、RRLS/Robust-Gymnasium 工具节等 2025–2026 新增内容（v1 页数约 61 页，v3 83 页）。
- 链接：arXiv https://arxiv.org/abs/2403.00420 （DOI 10.48550/arXiv.2403.00420）。
- 全文获取：已读全文相关部分（arXiv PDF v3，共 83 页，参考文献约 PDF 68–83）。PDF 保存：`01_papers/survey_tree/2024_schott_robustdrl_adv_survey.pdf`（2.4 MB）。txt：`S_2024_schott_robustdrl.txt`（layout）、`R_2024_schott_robustdrl.txt`（raw）。
- 覆盖范围：以"对抗者（adversary）"为统一视角，覆盖观测扰动与环境动力学扰动两类攻击及对抗训练；不讲机器人专题，也不讲足式；不讲奖励扰动和动作集合变化（作者明确排除）。
- 本卡读法：精读 §1、§2.3.1、§2.4 开头、§2.5 机器人段、§3、§4.1–4.2 开头、§5.3 起头、§6.1.4、§6.2、§6.3、§7、§8、§9；§2.1–2.2 基础、§4.3–4.5 与 §5 各攻击算法细节只略读或检索关键词。

> 白话背景："鲁棒 RL"这里指"策略在训练没见过的扰动下不崩"。"对抗训练"就是训练时放一个"捣乱者"（对手/adversary）去干扰智能体，让智能体学会扛干扰。

## 1. 这篇综述怎么给方法分类
**扰动来源分类（本任务最关心的"不确定性来源 taxonomy"）**
- §3.1（PDF 14–15）：把 POMDP（部分可观测马尔可夫决策过程）Ω = (S, A, T, R, X, O) 的每个分量都可以被"改动 ϕ"：状态集 S、动作集 A、转移 T（动力学）、奖励 R、观测支撑 X、观测函数 O。**作者只重点研究 ϕ_O（观测）与 ϕ_T（动力学）两类**，并明确把 ϕ_S、ϕ_A、ϕ_X（支撑变化，属分布外/OOD）与 ϕ_R（奖励）排除在外。
- §4.1（PDF 17）按"被扰动的元素"分五类：观测 x_t、动作 a_t、转移前当前状态 s_t、转移函数 T 本身、转移后下一状态 s_{t+1}。注意：动作扰动、状态扰动、转移扰动在综述里都归入"动力学改动 ϕ_T"（§4 开头 PDF 17 说明）。
- §4.2：改动哪个 POMDP 分量（4.2.1 观测；4.2.2 动力学，含 4.2.2.1 转移、4.2.2.2 当前状态、4.2.2.3 下一状态、4.2.2.4 动作）。
- §4.3 对抗目标（短期散度 vs 长期对抗奖励）；§4.4 知识要求（白盒/黑盒）；§4.5 方法类别（直接优化 vs 对抗策略）。
- §5 攻击方法：5.1 观测攻击，5.2 动力学攻击（5.2.1.3 Adversarial Domain Randomization，PDF 41）；§5.3 Table 1 汇总；§5.4 黑盒扩展、通用扰动、稀疏与时机；§5.5 计算成本。
- §6 对抗训练：6.1 策略（初始化、固定对手、共同训练、**6.1.4 对手混合**）；**6.2 "Which Perturbation for which Robustness?"（扰动类型对应什么鲁棒性，PDF 54–57）**；6.3 平衡鲁棒与性能（幅度、频率、正则）；Table 3 汇总（PDF 62）。
- §7 工具库（含 RRLS 与 Robust-Gymnasium，PDF 64）；§8 下一步（稳定性、可解释性、人在回路、LLM）。

对应我们的节点：M3 鲁棒/对抗 RL（全文主题）；M1 域随机化（§5.2.1.3 "Adversarial Domain Randomization"、§6.1.4 的 EPOpt 式最坏集选择）；M9 安全与约束（§2.4.1 只作背景）；机器人 sim-to-real 只在 §2.5 一段。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]；链接未核处已注明） | 综述对它的评价 |
|---|---|---|---|
| M3（观测对抗） | §5.1：梯度攻击/无导数攻击/对抗策略；训练时用对抗观测扰动提升抗传感器噪声 | Zhang et al. 2020 的 SA-MDP/StateAdvRL（见 §6.1.3 引用 "Zhang et al. 2020"）；ATLA（Zhang et al. 2021，§6.1.3）；WocaR-RL（Liang et al. 2022，§6.3.3）；均链接未核 | 优点：易实现，对传感器噪声有效；缺点：只改感知，**不改物理**。§6.2 说观测扰动"primarily targets robustness at the perception level"（PDF 55）。 |
| M3（动力学对抗 / RARL 系） | §5.2：转移、当前/下一状态、动作扰动；对抗策略（黑盒）与增强对抗策略（白盒） | Pinto et al. 2017（RARL，§6.1.3 引用）；Ma et al. 2018 SC-RARL、Abdullah et al. 2019 WR2L、Zouitine et al. 2024 TC-RMDP（§6.3.1.2，PDF 59）；链接未核 | 优点：能泛化到动力学变化、学恢复策略（§6.2, PDF 56）；缺点：共同训练不稳定、非平稳（§8.1, PDF 65）。 |
| M1（对手混合 / 最坏集选择） | §6.1.4：自混合（NFSP）、对手种群混合（PSRO/Double-Oracle）、事后最坏回合选择（EPOpt） | EPOpt: Rajeswaran et al. 2017（§6.1.4, PDF 54）；PSRO: Lanctot et al. 2017；链接未核 | 优点：避免"稳健过拟合"（对手单一导致只防一种威胁）；原文说混合"captures multiple threat modes"（PDF 54）。注意：这里"多种威胁"指**轮流/混合**使用多个对手，不等同于**同时叠加**多个扰动。 |
| M3（混合模态对抗） | §6.2 末（PDF 56–57）：单一扰动模态训练的策略对"多模态混合扰动"仍脆弱 | Erdem and Üre 2025（ASA-PPO，Action-and-State-Adversarial MDP）；链接未核 | 这是全文**唯一**讲"同时多种扰动"的段落，只有一段。 |
| M3（幅度与频率） | §6.3：扰动太弱学不到，太强任务不可解；用网格搜索或动态调节 | A2P-SAC（Liu et al. 2024）、Reward-Preserving attacks（Schott et al. 2026）；链接未核 | 评价：网格搜索"computationally expensive and inefficient"（PDF 58）；动态调节更好。 |
| M9（安全 RL，背景） | §2.4.1（PDF 9）：安全盾（shield）与带约束的损失（CMDP） | Brunke et al. 2022（Safe learning in robotics，Annual Review，§2.4.1 引用）；链接未核 | 评价：这类方法"require known uncertainties that can be easily measured"，只适用于受控环境（PDF 9–10）。 |
| M10、M11、M12、M16、M17 | 全文不作为主题出现 | — | 见 §6。 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L15 / L6 | "Beyond perturbing a single modality, recent work trains agents against mixed adversaries that perturb several modalities at once." | §6.2, p56 | 作者承认"同时多模态扰动"只是"近期工作"，且全文仅此一例（ASA-PPO）。 |
| L15 | "They show that agents trained against single-modality adversaries remain vulnerable to such mixed perturbations" | §6.2, p57 | 单一扰动训练出来的策略，遇到混合扰动仍会失效；即"各个扰动分别鲁棒"不等于"同时来也鲁棒"。 |
| L15（范围排除） | "In this work, we do not explicitly address variations of other components (S, A, R and X), as they usually pertain to different problem areas." | §3.1, p15 | 作者主动不处理状态集/动作集/奖励/观测支撑的变化；执行器故障若被建模为动作集变化就落在这个范围之外。 |
| M3 / L2 | "The shape of R has thus to be controlled to find an accurate trade-off between generalization and effectiveness" | §3.2, p16 | 不确定集合（R）太大策略会过于保守，需要权衡（保守性问题）。 |
| L5 / L8 | "Adversarial training often faces significant stability issues, especially when simultaneously training attackers and protagonist agents." | §8.1, p65 | 对手与策略共同训练不稳定（非平稳）。 |
| L6 | "This reflects the broader gap in tooling for adversarial training and robustness evaluation in RL, where standardized frameworks are still emerging." | §7, p65 | 鲁棒 RL 的评测工具和标准化框架还很不成熟。 |
| L3 / M3 | "Maintaining diversity in adversarial attacks helps avoid robust overfitting, where π specializes against a narrow threat model yet remains brittle to unseen perturbations." | §6.1.4, p54 | "鲁棒过拟合"：只对某一种威胁模型鲁棒，遇到没见过的扰动仍脆弱。 |
| L1 | "The discrepancy between simulated and real dynamics, variations in friction, mass, actuator response, or contact models, can be modeled as perturbations on the environment dynamics." | §2.5, p13 | 作者把摩擦/质量/执行器响应归为"动力学扰动"（参数偏差），**不是故障**。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M3 | "Future research should focus on refining adversarial training techniques, exploring new forms of attacks, and expanding the taxonomy as the field evolves." | §9, p68 | 改进对抗训练、探索新攻击类型、扩展分类。 |
| L2 | "there is a need to develop more sophisticated models that can balance the trade-off between robustness and performance efficiency." | §9, p68 | 要在鲁棒与性能之间做更好的折中。 |
| L5 / L8 | "challenges remain, such as balancing generalization and robustness and managing the computational demands of adversarial defenses." | §8, p65 | 泛化与鲁棒的平衡、对抗防御的计算量。 |
| L6 | "providing tailored benchmarks and experimental settings that could play a central role in advancing robust RL research." | §7, p65 | 作者认为 RRLS 和 Robust-Gymnasium 这类专用基准会是重点。 |
| §8 子节 | 稳定性（8.1）、可解释性（8.2）、人在回路（8.3）、大模型（8.4） | §8, p65–67 | 四个方向都是"泛论"，没有一个针对机器人或多扰动叠加；多扰动叠加没有被列为未来方向。 |

## 5. 与上一篇综述相比
上一篇：Moos et al. 2022（卡：`2022_moos_robustRL.CN.md`）。可确认的差异：
- 立场相同（最坏情况/对手），但 Moos 偏理论（鲁棒 MDP、不确定集合），Schott 偏"攻击 + 对抗训练的工程分类"，并把扰动落在**观测 O 与动力学 T**两个分量上。
- Schott 在 §1（PDF 2）与 §2.4.2 引用 Moos 2022，并在 §3.2 用同一类"不确定集合 + 矩形性（SA-rectangular）"概念（PDF 15）。Moos 在局限里提到的"实验只变少量参数/多参数同时变化"，Schott 只在 §6.2 末用一段回应（混合攻击）。
- 新增：6.1.4 对手混合、6.3 幅度调节、§7 把 RRLS 与 Robust-Gymnasium 当作基准推荐。
- 两篇共同空白：机器人专题、执行器故障、轮足、恢复。

## 6. 对我们领域的空白说明
- **多因素同时扰动（L15）**：只有 §6.2 末一段（ASA-PPO，观测+动作共享预算）。没有讨论"多个物理参数同时偏移"、"扰动之间的交互/叠加是否线性"、"联合扰动 vs 逐个扰动的评测方法"。**未提及交互量化。**
- **扰动的形式化**：扰动是"对手动作"或"参数变化"，**动作维度的故障（某个电机失效/力矩衰减）不是一个单独类别**；§4.2.2.4 的动作扰动在 §4.1 被写成对动作向量的加噪/替换（PDF 17），§6.2 说它"strengthens robustness to imprecise control ... but does not directly improve robustness to environmental variability"（PDF 56）。**M12 执行器故障：未提及**；"actuator" 只出现在 §2.5 的 sim-to-real 段（PDF 13）和控制系统攻击的一句（"adversarial perturbations on actuator commands represent a realistic and critical threat"，§2.5）。
- **M10 不确定性/OOD 检测**：未作主题；§3.1 把支撑变化（ϕ_S、ϕ_A、ϕ_X）称为 "static Out-Of-Domain issues" 并明确排除（PDF 15）。**L10（不知道自己的估计可信否）：未提及。**
- **自适应 vs 鲁棒兜底（M4/M5 对 M3）**：综述全文是"一个鲁棒策略"的框架，只在 §3.1 用一句话提到"suggests meta-RL"（PDF 14）并说明本文设定里分布 Φ 在训练时未知；没有讨论"根据在线不确定性在适应和鲁棒后备之间切换"。
- **M11 恢复技能**：只以"agent 学恢复策略"措辞出现（§6.2 PDF 56："encourages the agent to develop recovery strategies"），没有跌倒恢复技能的内容。
- **M16 轮足/L12**：未提及（无 wheel / legged / locomotion 作为主题）。**足式/站立不动/转向**：全文未提。
- **评测协议**：综述未规定统一的随机种子数、统计量、报告格式；§7 只列工具。种子问题只出现在集成方法的一句话（PDF 10 附近，与评测无关）。
- **M9 安全**：只有 §2.4.1 背景（安全盾与 CMDP），没有安全滤波器或回退策略的讨论。

## 7. 可信度标注
- 全部引文来自 v3 txt（`S_2024_schott_robustdrl.txt`），页码 = 换页符数 + 1，已对照目录（Intro 在 p2，§3 在 p14，§8 在 p65，§9 在 p68）。
- 状态判断（预印本）来自 arXiv 摘要页（Journal reference 栏为空）；我没有在 Crossref 或会议站点查到正式发表记录，可能是尚未发表，也可能是检索覆盖不足。
- 方法族评价只来自 §3、§4.1–4.2 开头、§6、§7、§8；§5 各攻击算法的细节未精读，代表论文的"链接未核"。
- 文中"v1 约 61 页"来自网络搜索结果摘要，不是我读到的 v1 全文。
- 备选综述（未制卡）：Wu et al. 2025, "Enhancing Security in Deep Reinforcement Learning: A Comprehensive Survey on Adversarial Attacks and Defenses", arXiv:2510.20314（cs.CR，2025-10-23，v1，Comments/Journal 栏空；**仅读摘要**）。其摘要称分类为"攻击状态、动作、奖励、模型"，更贴近 state/action/reward/dynamics 四分，但偏安全攻防、预印本且无期刊记录，故未选。
