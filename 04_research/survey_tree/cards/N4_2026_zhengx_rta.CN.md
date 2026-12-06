# 2026｜Assuring Learning-Enabled Cyber-Physical Systems with Foundation Models: A Neuro-Symbolic Agenda for Testing, Verification, and Runtime Assurance
- 作者与单位：Xi Zheng（Macquarie University）、Ivan Ruchkin（University of Florida）、Hong Jin Kang、Tevfik Bultan、Vijay Ganesh、Taylor T. Johnson（Vanderbilt）、Ziyang Li、Lei Ma、Aloysius K. Mok、Daniel Neider、Ruzica Piskac、Nalini Venkatasubramanian、Simon Thompson、Sanjoy Baruah 等 14 人（单位见 txt 首页）。内容来自 Shonan Seminar No. 235 的讨论。
- 出处与状态：预印本。arXiv v1，2026-10-29，cs.RO（交叉 eess.SY）。PDF 首页写 "Manuscript submitted to ACM"，会议名与 DOI 是 ACM 模板占位符（"XXXXXXX.XXXXXXX"），所以**尚无正式发表**。
- 链接：arXiv https://arxiv.org/abs/2610.39547 ；无正式版。
- 全文获取：已读全文（arXiv PDF v1，共 30 页）。PDF 存于 `D:/LYY/Graduation_Project/01_papers/survey_tree/2026_zhengx_la_assurance_agenda.pdf`（1 MB）。
- 覆盖范围：**议程/观点型综述（position + agenda paper），不是系统性文献综述**。提出"Foundation Model Assurance Stack"，三根支柱（神经符号架构、基于一致性的测试、组合验证与运行时保证）+ 一个基于 Simplex 的运行时保证层。重点是**基础模型、感知、符号世界模型**，不是低层控制器。控制层面只在 §5 以 Simplex 一笔带过。
- 选它的理由：2026 年唯一一篇把"高性能学习型控制器 + 运行时监控器 + 已验证安全控制器 + 屏蔽/切换"当作中心结构、并明确谈"不确定性触发切换"与"阈值标定"的新作；缺点是它不是低层控制的综述，也没有实验。
- 本卡读法：精读 §1、§3.4、§4.4、§5（全部）、§6（全部）、§7；略读 §2、§3.1–3.3、§4.1–4.3。

## 1. 这篇综述怎么给方法分类
- Fig. 1 的"栈"（§1, p.3–5）：支柱 1 = 基础模型作为辅助部件（§2：结构化感知与世界模型、神经-符号接口与契约、符号推理/规划/控制）；支柱 2 = 测试与确认（§3：一致性测试、基础模型辅助的规约与测试合成、行为覆盖与失败模式、从反例到运行时阈值）；支柱 3 = 验证（§4：可验证目标、组合验证、验证式综合、**运行时监控器与安全约束综合** §4.4）；底层 = 运行时保证层（§5：Simplex 式运行保证 §5.1、运行时集成各类证据 §5.2）。§6 为研究议程（四个挑战 + 分阶段路径）。
- 映射到我们的节点：§5.1 Simplex（监控器 + 安全控制器 + 屏蔽/切换）→ **S4**；§4.4 监控器与安全约束综合、§5.2 不确定性触发 → **S4 + U5（运行时监控 + 回退）+ S6**；§4.1 的神经网络验证（NNV、α-CROWN、ARCH-COMP）→ **S6**；"校准阈值"→ **U4/U5**；§6.4 持续认证、分布漂移 → 主树 **L8、L3**。
- 与主树 M 节点的对应：运行时监控 + 回退整体 → **M9**；不确定性作为切换条件 → **M10**。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| S4 Simplex 切换与屏蔽 | 高性能学习控制器在运行时监控器之下运行；监控状态显示继续使用会违反安全条件时，把控制权转给已验证的安全控制器；屏蔽（shielding）则只拒绝或改写越界动作（§5.1, p.20） | Sha, "Using Simplicity to Control Complexity", IEEE Software 18(4), 2001（该文参考文献 [46]）；Bak et al., "The System-Level Simplex Architecture for Improved Real-Time Embedded System Safety", 2009（[4]）；Phan et al., "Neural Simplex Architecture", NASA Formal Methods 2020（[33]）；Ramakrishna et al., "Dynamic-weighted simplex strategy for learning enabled cyber physical systems", J. Systems Architecture 111, 2020（[39]） | 综述称"representative extensions and instantiations are discussed in [29, 33, 39]"，成熟度没有分级 | 要有一个能被分析的"简单"安全控制器；监控器要能观测到相关状态 |
| S4 实时可达性切换 | 实时可达性分析为 Simplex 切换决策提供具体依据（§5.1, p.20） | Bak/Johnson/Caccamo/Sha, "Real-Time Reachability for Verified Simplex Design"（[5]、[19]，ACM TECS 2016）；Potteiger et al., "Real-Time Reachability for Neurosymbolic Reinforcement Learning-based Safe Autonomous Navigation", 2025（[36]，PMLR 288） | 有实时演示，规模小 | 需要模型与有界不确定性 |
| S4 屏蔽（动作级） | 在 RL 过程中用时序逻辑规约过滤动作（§5.1, p.20） | Alshiekh et al., "Safe Reinforcement Learning via Shielding", AAAI 2018（[1]） | 综述只作引用 | 需要时序逻辑安全规约和抽象模型 |
| U5 / S4 运行时监控器综合 | 把已验证的性质翻成可执行观察者；"并非每条已验证性质都能在运行时监控"（§4.4, p.17） | 综述引用运行时验证基础文献（[24]） | 议程性质，没有成熟度评价 | 要求相关量可观测、有可接受的计算量 |
| U4/U5 阈值标定 | 测试在失败模式附近经验性地标定触发阈值（置信度、不确定性、到安全边界距离、时间裕量、与预期行为的偏差），但阈值不是形式保证（§3.4, §5.2） | 综述未给具体例子（以 Shonan 讨论 [57] 为依据） | 议程 | 需要足够多的失败模式测试 |
| S6 神经网络验证 | NNV/NNV 2.0（可达性）、ImageStars、α-CROWN、星集可达验证 RL 控制器（AEBS 案例）、ARCH-COMP AINNCS（§4.1, p.13） | Tran et al., "Verification of Deep Convolutional Neural Networks Using ImageStars", 2020（[47]）；综述 [26]、[50]、[53]（NNV、α-CROWN）题录未在本卡核对 | 小到中等规模网络可验证 | 输入集合与模型假设已指定 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S4, U5 | "Not every verified property, however, is directly monitorable at runtime." | §4.4, p.17 | 有些性质依赖看不见的物理状态或未来行为，运行时测不到；监控器能不能做，先要看观测量是否够。 |
| U4, U5, L10 | "Importantly, they remain empirical evidence: a threshold estimated from testing does not itself constitute a formal safety guarantee." | §5.2, p.21 | 切换阈值靠测试标定，只是经验证据，不是保证。 |
| U1, L10, L10a | "The purpose is not to treat uncertainty estimates themselves as safety guarantees, but to prevent the system from continuing to rely on a learning-enabled component after the evidence supporting its assumed competence has become insufficient." | §5.2, p.21 | 不确定性估计本身不是安全保证；它的作用是在"没依据再信任学习型部件"时撤回信任。 |
| S4, L8, L3 | "A distribution shift may not immediately imply unsafe operation, for example, but it may invalidate the empirical calibration supporting a runtime threshold." | §6.4, p.25 | 分布漂移不一定立刻不安全，但会让原来标定的切换阈值失效。 |
| S4, S6 | "downstream reasoning may be formally correct with respect to a world model that is wrong with respect to the physical world." | §6.2, p.23 | 监控和验证都建立在抽象之上，抽象错了，形式上"对"也没用（对应"备份控制器背后的模型出错"）。 |
| S6, L6 | "Benchmarks should therefore move beyond isolated model accuracy or neural robustness and measure end-to-end assurance properties" | §6.5, p.25 | 现有评测只量模型精度或鲁棒性，没量端到端的保证与"干预后是否仍安全"。 |
| S6, L5 | "Certification based solely on a pre-deployment snapshot is therefore poorly matched to the lifecycle of these systems." | §6.4, p.24 | 部署前一次性认证跟不上会更新、会漂移的学习系统。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S4, L5 | "The purpose of this layer is therefore not to make the learning-enabled controller itself fully verifiable, but to constrain its operational authority so that high-performance behaviour is permitted only while the assumptions and safety conditions supporting that behaviour continue to hold." | §5, p.19 | 路线：不去验证学习型控制器本身，而是限制它的"权限"，只有假设成立时才放行。 |
| S4 | "assurance does not require the advanced controller and safe controller to provide equivalent functionality." | §5.1, p.20 | 安全控制器可以牺牲性能，只要简单、可分析即可（安全-性能不对称）。 |
| S4, U5, L10 | "Increasing uncertainty may tighten admissible operating conditions, cause individual actions to be shielded, or ultimately trigger transfer to the safe controller." | §5.2, p.21 | 作者给出的**分级干预**：不确定性升高 → 先收紧运行条件 → 再屏蔽个别动作 → 最后整体切到安全控制器。 |
| S4, L8 | "Research is therefore needed on predictive handoff, interpretable process-level evidence, assurance-case evolution, auditability, tool qualification, and mappings between formal artefacts and standards" | §6.4, p.25 | 未来方向：可预测的交接（切换）、可解释的过程证据、认证随系统演化。 |
| L6 | "Extending such evaluations ... to the contracts, semantic transformations, and runtime interventions of foundation-model-enabled CPS remains a research objective." | §6.5, p.25–26 | 把 VNN-COMP、ARCH-COMP 这类评测扩展到"运行时干预"仍是目标。 |

## 5. 与上一篇综述相比
由主编者补。（本卡与 N4_2023_hobbs_rta 互补：Hobbs 讲控制层的 Simplex/ASIF 机制；本文讲学习型系统如何把监控器、阈值标定、不确定性和证据组合起来，但没有控制层细节。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **分级干预而非二选一**：原领域做法：不确定性升高 → 收紧工作条件 → 屏蔽单个动作 → 整体切换（§5.2, p.21）。→ 解决什么：避免"全用/全不用"导致的抖振与保守。→ 搬到足式需要：能在线给出一个单调的"信任度"量，并有一个可分析的安全控制器。→ L10、L10a、M10。
- **阈值要用失败模式测试来标定，且承认只是经验证据**（§3.4, §5.2）：→ 解决什么：触发阈值不能凭空设；→ 搬到足式需要：一个覆盖多种故障/扰动的失败模式测试集，并报告阈值的敏感性。→ L6、L12a、L15。
- **监控器取决于观测量是否够**（§4.4）：→ 搬到足式需要：明确哪些关键状态（如接触状态、执行器效率）是不可观测的，监控应转而看可观测的代理量。→ L10a、M12W。
- **综述自身的足式提及统计**：在 R_ 版 txt 中 legged/quadruped/locomotion/walking/hexapod/wheel 共 **0** 次；只有"autonomous vehicles、UAVs、embodied robotic systems"（§1, p.3）。没有任何低层控制器的监控例子（例子是自动驾驶、无人机降落、AEBS）。

## 7. 可信度标注
- 引文取自 arXiv v1 PDF 的 pdftotext -raw 输出；页码以 -layout 版换页符计数为准。
- 这是 2026-10 的预印本，ACM 模板仍是占位符，**可能还会大改**；此卡只代表 v1。
- 它是议程文章，不含实验，也不系统比较方法；§5 对 Simplex 的论述较短，没有谈切换抖振、驻留时间、预测误差型监控器，也没有说"备份控制器自己的模型错了怎么办"（只有 §6.2 的抽象保真问题与此相近）。
- 第 2 节中 Bak 2009、Bak/Johnson 2016、Phan 2020 的题录取自该文参考文献；Tran 2020 与 [26][50][53] 未逐条核对；Sha 2001 只看到题录（IEEE Software, doi:10.1109/ms.2001.936213），未读正文，视为付费内容。
- 页码核对：§5 起始页为 p.19（txt 中 "5 Runtime Assurance through the Simplex Architecture" 位于 p.19），§4.4 起始于 p.16 末、正文引文在 p.17。
