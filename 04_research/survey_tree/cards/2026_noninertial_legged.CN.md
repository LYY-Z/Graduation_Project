# 2026｜A Survey of Legged Robotics in Non-Inertial Environments: Past, Present, and Future
- 作者与单位：I-Chia Chang, Xinyan Huang, Tzu-Yuan Lin, Sangli Teng, Wenjing Li, Maani Ghaffari, Jingang Yi, Yan Gu。单位见全文首页脚注：Purdue University 机械工程学院（Chang、Li、Gu）；Rutgers University 机械与航空航天工程系（Huang、Yi）；University of Michigan 机器人系（Lin、Teng、Ghaffari）。通讯作者：Jingang Yi、Yan Gu。arXiv 摘要页本身不显示单位，单位来自全文脚注。
- 出处与状态：预印本。arXiv:2604.20990 [cs.RO]（另列 eess.SY），v1 提交于 2026-04-22。arXiv 页面未显示 journal ref 或 comments，无证据表明已正式发表。
- 链接：https://arxiv.org/abs/2604.20990 ；正式版：无（截至核查）。
- 全文获取：已读全文（arXiv PDF v1，txt 内 17 个换页符，即约 18 页含参考文献）
- 覆盖范围：专讲足式机器人在"非惯性环境"（脚下的地面本身在加速/摇晃/倾斜，如船、火车、飞机、卡车）中的建模、状态估计、控制。不覆盖：普通静止地面上的粗糙地形、水下、微重力。是足式专门综述，但绝大部分篇幅讲经典/优化控制，学习方法只占 §III-C4 一小节。
- 本卡读法：精读摘要、§I 引言、§III-A 到 §III-C 的 "Open problems" 小节、§IV 全部；略读 §II 应用域（只看了表格与分类）、参考文献只用来核对代表论文。

## 1. 这篇综述怎么给方法分类
- 按"问题环节"分：§II 应用场景（海上、地面、航空）→ §III-A 建模（全阶模型、降阶模型如 LIP、物理仿真器）→ §III-B 状态估计（相对/绝对/平台状态估计）→ §III-C 控制与规划（经典反馈、优化控制/MPC、强化学习）→ §IV 未来方向（自主性、系统设计、仿生、多功能、安全、测试）。
- 与我们 M 节点的对应：本综述的"强化学习"（§III-C4）对应 M1 域随机化、M8 学习+模型基控制（残差、先验）；"优化控制里的鲁棒/应急 MPC"不是 RL，但解决的是"未知扰动下保持可行"，我们归到新节点 NEW-NI（见下）；"状态估计"对应 M6；§IV-A3 的 world models/VLA 对应 M14/M15。
- 新节点 NEW-NI：非惯性/移动平台持续扰动。理由：推力（push）是短暂的冲击，而这里扰动是持续的、时变的，现有 M 节点（M3、M9）都没有覆盖这种"持续非平稳外部扰动"场景。

## 2. 方法族与代表论文
（"[综述引用]"表示论文取自该综述正文/参考文献；链接只写参考文献里给出的 arXiv 号，其余"链接未核"。）

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | RL 已从仿真走向"通过域随机化的 sim-to-real"；在非惯性场景里，目前多半把平台运动当作随机化的扰动来训练 | LAS-MP：Yoon et al., "Learning-based adaptive control of quadruped robots for active stabilization on moving platforms", IROS 2024（链接未核）；DrEureka（Ma et al., RSS 2024，自动设计奖励与域随机化，用于在动态不稳定物体上平衡）（链接未核） | 优点：能内化时间上的扰动规律并通过经验适应；缺点：多数策略仍按惯性假设训练，难泛化到有结构的大幅非惯性运动 |
| M6 状态/参数估计 | 状态估计是独立一节：相对估计（机器人相对平台）、绝对估计、平台状态估计；LAS-MP 同时训练平衡策略与状态估计器 | 引用 [81] 的 InEKF 加平台 IMU 的相对位姿估计、[84] 可观测性分析、[94] right-InEKF；均为经典滤波，具体题目综述参考文献可查，此处链接未核 | 优点：有可观测性理论；缺点：仍以 EKF/InEKF 为主、依赖平台上额外 IMU 或已知平台 6-D 位姿，缺公开数据集与基准 |
| M8 学习+模型基控制 | 学习残差修正解析模型；运动先验加残差适应；估计的垂直加速度喂给 HT-LIP 做落脚优化 | Zhang, Li, Miki, Hutter, "Motion priors reimagined: adapting flat-terrain skills for complex quadruped mobility", arXiv:2505.16084（2025）；Iqbal et al., "HT-LIP model based robust control of quadrupedal robot locomotion under unknown vertical ground motion", arXiv:2403.16262（2024） | 综述认为"惯性策略当结构先验+残差学习平台效应"是有前景方向，但 RL 仍缺形式化保证 |
| M3 / NEW-NI 鲁棒控制（非 RL） | 把平台运动当有界扰动的鲁棒/应急 MPC；扰动集越大越保守 | Chen et al., "Contingency model predictive control for bipedal locomotion on moving surfaces with a linear inverted pendulum model", ACC 2024（链接未核）；Gu et al., signal-temporal-logic 引导 MPC，IEEE T-RO 2025（链接未核） | 缺点：可行性与鲁棒性强权衡；多数方法仍需部分已知运动、简化振荡模式 |
| M13 运动先验 | 惯性运动先验作为结构化先验 | 同上 Zhang et al. 2025 | 只在 §III-C5 提到一处 |
| M14/M15 世界模型/VLA | §IV-A3 指出 world models 与 VLA 可能帮助自主性 | 综述引用 DreamerV3 类工作（[127]）与 VLA（[128],[129]）；具体题目链接未核 | 纯展望，没有非惯性足式的实证 |
| M9 安全与约束 | CLF、CBF、约束优化、概率风险策略多为连续非线性系统设计 | 综述未给足式实例 | 缺点：足式动力学是混合、高维、时变的，现有安全方法难直接用 |
| M16 轮足混合 | 仅 §III-B2 提到把相对状态估计延伸到"轮式机器人"（[84]），没有轮足混合运动内容 | — | 未讨论 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| NEW-NI | "Unlike impulsive disturbances such as external pushes, non-inertial effects are persistent and continuously challenge balance." | §I-B, p.2 | 推一下是一次性冲击；船/车的运动是一直在持续的扰动，是另一类问题。 |
| L3, M1 | "most policies are still trained under inertial assumptions and treat platform motion as randomized disturbance. This limits generalization to structured, significant non-inertial motion." | §III-C5, p.10 | 多数学习策略假设地面静止，把平台运动当随机噪声训练，遇到有规律的大幅运动就不行。 |
| L5 | "Still, RL lacks formal guarantees and explicit treatment of robot-platform coupling." | §III-C5, p.10 | RL 没有稳定性证明，也没有显式建模机器人与平台的相互作用。 |
| L8 | "the unknown disturbances induced by ground motion remain challenging as the disturbances may change rapidly in magnitude." | §III-C5, p.10 | 地面运动造成的未知扰动强度会快速变化，难以在线应对。 |
| L2（类比） | "Larger disturbance sets increase robustness but are also too conservative, which narrows the feasible region and may render the optimization problem infeasible." | §III-C5, p.10 | 扰动范围设大了会过于保守甚至无解，和域随机化范围过大导致保守是同类问题。 |
| L6 | "evaluation in non-inertial environments is still largely based on author-defined and limited platform motions" | §IV-F, p.12 | 各论文自己定义测试运动，难以互相比较。 |
| L6 | "Standardized testing protocols and evaluation metrics for non-inertial locomotion therefore remain immature." | §IV-F, p.12 | 缺统一测试协议与指标。 |
| L6 | "Moreover, current evaluations are often restricted to controlled treadmill experiments." | §III-B5, p.8 | 多数真机验证只在可控的跑步机/平台上完成。 |
| L5 | "Extending them to legged locomotion in non-inertial environments is difficult because the dynamics are hybrid, high-dimensional, and time-varying, and the relevant safety constraints may also change with platform motion" | §IV-E, p.12 | 常见的安全控制工具（CLF/CBF）难以直接用于足式在移动平台上。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M10, M8（一笔带过） | "Promising directions include adaptive disturbance-set tuning based on estimator confidence, probabilistic MPC [122] that enforces constraints probabilistically rather than worst-case, and hybrid predictors that combine physics-based models and learned residuals to shrink uncertainty online." | §III-C5, p.10 | 让扰动范围随估计器的置信度调整、用概率约束，是全文唯一接近"不确定性"的地方，但只针对 MPC。 |
| M8, M13 | "inertial locomotion policies could provide structured priors, while residual learning captures platform-specific effects." | §III-C5, p.10 | 先学好普通地面的运动，再用残差学习补平台带来的差异。 |
| M1, M4 | "the main challenge is generalization across diverse platform motions. Promising directions include training under broad motion randomization, identifying platform motion from limited onboard sensing through adaptation or distillation [165]" | §IV-E, p.12 | 用大范围运动随机化训练，并用蒸馏/适应从机载传感器里反推平台运动。 |
| M5 | "meta-learning or adaptation frameworks that transfer stability and task skills across platforms with different dynamics." | §IV-D3, p.12 | 用元学习把技能迁移到动力学不同的平台。 |
| M14 | "could help capture platform motions that are difficult to model analytically, such as ship motion under varying sea states." | §IV-A3, p.11 | 世界模型用来预测难以解析建模的平台运动（船在不同海况下的运动）。 |
| M8, M2 | "Hybrid approaches that combine analytical structure with learned residual corrections have been effective for legged systems with soft legs [73] and complex actuators [74]" | §III-A5, p.6 | 解析模型加学习残差，已在软腿、复杂执行器上有效，可推广到平台动力学。 |

## 5. 与上一篇综述相比
上一篇综述是 Aljalbout et al., "The Reality Gap in Robotics"（Annual Review of Control, Robotics, and Autonomous Systems 2026）。我所在的 cards 目录里没有它的卡片（只有 2021_ibarz_howtotrain），故此处由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。可先写的一点差异（来自本综述自身）：本文不泛谈 sim-to-real，而是把"环境本身在动"作为一个单独的差距来源；本文的引言说此前足式综述（[8]-[11]，其中 [10] 为 Ha et al. 的学习足式综述，IJRR 2025）主要面向静止、惯性环境。

## 6. 对我们领域的空白说明
- M10 不确定性/OOD：只一笔带过（§III-C5 p.10，"adaptive disturbance-set tuning based on estimator confidence" 与 probabilistic MPC，且针对 MPC，不是学习策略的 OOD 检测）。
- M11 跌倒恢复：未提及（正文无 fall recovery、stand-up 内容；"fall" 只出现在人名 Fallon）。
- M12 执行器故障/损伤容错：未提及（无 actuator failure、damage、fault 内容）。
- M16 轮足混合：未提及轮足混合运动。只有 §III-B2 把相对估计方法延伸到"轮式机器人"，§II 表格里列了两/三轮机动车作为平台，与我们的轮足机器人无关。
- L9 真机试错风险/硬件损坏：未提及。
- L10 估计是否可信：只一笔带过，见 M10。
- L1 sim-to-real：仅在 RL 小节简述（DrEureka 自动设计域随机化），没有系统讨论；§III-A4 讲仿真器局限不多，只说需要在通用物理引擎上加环境专用的运动模型（§III-A4，如 VRX 海浪仿真）。
- L14 仿真局限：见上，一句带过；未讲接触/软地形。
- 本综述主要对我们价值：给出"持续非平稳外部扰动"这一新场景和它的评测空白，不提供自适应/故障/恢复方面的方法图谱。

## 7. 可信度标注
- 所有表格里的引文均来自全文 txt（双栏版式，已手工按栏拼接）；页码按 txt 换页符计数（PDF 页）。
- 作者单位来自全文首页脚注；"预印本、无 journal ref"来自 arXiv 摘要页，未去 Google Scholar 等处确认是否已被期刊接收。
- 代表论文只写综述参考文献里给出的信息；"链接未核"的条目未回查。
- 方法族分类中 M3/NEW-NI、M6 的归并是编卡者的归类，不是综述原话。
