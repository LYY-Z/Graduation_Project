# 2026｜Neural Networks in the Loop: Learning with Stability and Robustness Guarantees
- 作者与单位：Ian R. Manchester、Ruigang Wang、Nicholas H. Barbara（Australian Centre for Robotics and School of Aerospace, Mechanical, and Mechatronic Engineering, University of Sydney，悉尼大学）。单位来自全文首页。
- 出处与状态：正式发表。PDF 首页写有 "Annu. Rev. Control Robot. Auton. Syst. 2026. 9:181–214"，"First published as a Review in Advance on January 21, 2026"，DOI https://doi.org/10.1146/annurev-control-022624-032459。CC BY-NC-ND 4.0 许可。
- 链接：DOI 见上（来自 PDF 首页）；arXiv 版本未核。
- 全文获取：已读全文（Annual Reviews 正式版 PDF，共 34 个 PDF 页；正文 PDF 第 1–27 页，其余是参考文献。每页顶部有下载横幅，已忽略）。本卡所有页码是 **PDF 页码**；期刊印刷页码 = PDF 页码 + 180（例如 PDF 第 26 页 = 印刷页 206）。
- 覆盖范围：专讲"怎样把神经网络本身造成带稳定性/鲁棒性证书的结构"：Lipschitz 有界网络、收缩（contraction）循环网络（REN）、稳定控制策略的参数化（Youla REN）、双 Lipschitz 网络与神经 Lyapunov 函数。**不是**安全滤波器、约束 RL 或 OOD 检测的综述。所有演示例子是 Atari Pong、一个偏微分方程观测器、线性化倒立摆小车、摆的甩起，**没有任何真实机器人实验**，没有足式、轮式或执行器故障例子。
- 本卡读法：精读摘要、§1、§2.3–2.4、§3.2–3.4、§4.1、§5 全部、§7；略读 §3.1 的公式、§4.2 的 PDE 例子、§6（数学细节）。

## 1. 这篇综述怎么给方法分类
这篇综述按"积木 → 搭起来的架构"组织（§1.1 末尾自述各节内容，PDF p.3）：
- §2 预备：稳定/鲁棒的基本概念（小增益、耗散性、**积分二次约束 IQC**）、NN 的认证（adversarial training vs 认证防御）、**直接参数化**（direct parameterization：把"满足约束的参数集合"换成一个"任意实数向量经过光滑映射得到的参数"，这样可以直接用普通梯度下降，不需要投影）。
- §3 Lipschitz 有界静态网络：谱范数法（SN）、基于 SDP 的认证（Fazlyab 等）、直接参数化（sandwich 层等，Table 1）；§3.4 例子：Atari Pong 上的鲁棒 RL。
- §4 收缩与 Lipschitz 循环模型：**循环平衡网络 REN**（recurrent equilibrium networks）；§4.2 例子：学习有收敛保证的状态观测器。
- §5 稳定控制策略的参数化：vanilla RL / residual RL / **Youla REN** 三种架构；§5.3 例子：不确定小车-倒立摆上带稳定性保证的 RL。
- §6 双 Lipschitz 网络（BiLipNet）与神经 Lyapunov / 价值函数、稳定的神经常微分方程。
- §7 展望与开放问题。

映射到字段 id（邻域 N4，见 CARD_BRIEF_NEIGHBOR.md）：
- **S5**（学不确定动力学 + 鲁棒/自适应控制）：REN 观测器、Youla REN 策略、对不确定质量的鲁棒稳定（§4–5）；这是本文的主体。
- **S6**（认证、验证）：Lipschitz 证书、收缩证书、构造式认证（相对"训练后认证"）（§2.3, §3, §7.7）。
- **S3**（安全滤波器）：只一笔带过，作为"训练后"的对照（§2.3, p.6）；**S1、S2、S4 基本未涉及**（见 6b）。
- **U1–U7**（不确定性/OOD）：均未涉及（见 6b）；本文的"不确定"都指模型参数不确定或扰动，不是认知不确定性。
- 主树：M9（安全与约束：稳定性内建的策略）、L5（缺稳定性保证）。M15 基本不涉及。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| S6 Lipschitz 有界网络 | 给网络输出对输入的敏感度一个硬上界；"认证"与"训练"可以同时做（§3） | Fazlyab et al. 2019, "Efficient and accurate estimation of Lipschitz constants for deep neural networks", NeurIPS（参考文献 76）；Wang & Manchester 2023, "Direct parameterization of Lipschitz-bounded deep networks", ICML（参考文献 54）；Barbara, Wang, Manchester 2025, "On robust reinforcement learning with Lipschitz-bounded policy networks", SysDO 2024（参考文献 83） | 方法"还年轻"：作者写"have yet to be thoroughly experimentally validated, let alone deployed on real-world problems"（§7.7, p.26） | 需要选定一个 Lipschitz 界 γ；γ 取太小会限制表达力；SDP 法不可扩展到大模型（§3.2, p.8） |
| S5/S6 REN（收缩的循环网络） | 状态空间 + 平衡网络的模型族，可直接参数化为"收缩且 Lipschitz"（§4.1） | Revay, Wang, Manchester 2024, "Recurrent equilibrium networks: flexible dynamic models with guaranteed stability and robustness", IEEE TAC 69(5)（参考文献 96）；Wang, Barbara, Revay, Manchester 2022, "Learning over all stabilizing nonlinear controllers for a partially-observed linear system", IEEE L-CSS（参考文献 98） | 同上，主要在小系统（PDE、倒立摆）上演示 | 稳定性是对"模型/策略自己"的证书；闭环保证还需要对被控对象的增益/模型有已知上界 |
| S5 Youla REN（稳定策略参数化） | 已知一个稳定的基控制器 + 一个观测器；网络只处理"观测器的意外（innovations）"，所以整个闭环自动稳定（§5.1–5.2） | Barbara, Wang, Megretski, Manchester 2025, "React to surprises: stable-by-design neural feedback control and the Youla-REN", arXiv:2506.01226（预印本，参考文献 102）；Youla, Bongiorno, Jabr 1976（参考文献 107）；Anderson, Doyle, Low, Matni 2019, "System level synthesis"（参考文献 111） | 理论完备（线性）；非线性+部分观测+增量稳定同时出现时 Theorem 3 不再成立，只有 Theorem 4（管状界）（§5.2, p.18–19） | **需要一个已知的稳定基控制器与正确的观测器、被控对象的参数范围有限且已知**（倒立摆里"mp 有已知且有限的范围"，§5.3, p.19） |
| S3（对照） | "安全滤波器和 CBF 是训练后的边界工具，但不直接控制边界内的平滑度"（§2.3） | Hsu et al.（综述，参考文献 21，即本树已有的 N4_2024_hsu_safetyfilter 卡） | 只引用，不展开 | — |
| M9 / L5 | 把 Lipschitz 策略当作正则项，可以提升经验鲁棒性，但"不提供闭环保证"（§3.4） | Barbara et al.（参考文献 83） | 作者区分了"有保证"与"仅经验鲁棒" | 小增益定理要求策略 Lipschitz 界 < 1/被控对象增益 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L5, S6 | "The flexibility that black-box NNs offer can come with a price: It is extremely challenging at present to ensure the stability, safety, and robustness of the resulting control systems." | §1, p.2 | 开篇定调：黑箱网络灵活，但很难保证稳定、安全、鲁棒。 |
| S6（代价：规模） | "while LMIs are tractable at moderate scale, they are prohibitive for the kinds of large models used in machine learning applications." | §2.4, p.6 | 最不保守的 Lipschitz 条件写成线性矩阵不等式（LMI），但模型一大就算不动。 |
| S6（代价：规模） | "the SDP in Equation 14 is not scalable to models with more than a few thousand neurons and is difficult to apply directly to convolutional models." | §3.2, p.10（主编者核对改正：原写 p.8） | 基于 SDP 的精确认证只能处理几千个神经元以内的网络。 |
| S6（代价：保守性） | "small-gain-type bounds are often conservative for stability" | §3.4, p.11 | 用小增益定理给闭环稳定性，通常很保守。 |
| S5（代价：保守性） | "this approach would usually be very conservative since the system gain can be large, requiring the Lipschitz bound of the control policy to be small" | §5.1, p.18 | 被控对象增益大时，策略的 Lipschitz 界必须很小，策略几乎什么都做不了。 |
| M9, L5 | "This does not provide any closed-loop guarantees of stability and robustness, but it does provide a simple, intuitive, and plug-and-play framework for improving empirical robustness in deep RL" | §3.4, p.11 | 只把 Lipschitz 界当正则项用，并不等于闭环有保证。 |
| M9（residual RL） | "residual RL is typically used only to bootstrap the performance of the NN controller, not to provide any closed-loop guarantees." | §5.1, p.17 | 常见的"基控制器 + 残差网络"做法本身并不给稳定性保证（这是对主树 M8/M9 中残差 RL 的直接评价）。 |
| S5, L5（前提） | "if any two of these three difficulties (a, b, and/or c) are present, then Theorem 3 holds, but if all three are present, then it does not." | §5.2, p.18 | 非线性、部分观测、增量稳定三者同时出现时，"所有稳定策略都能这样表示"的完备性定理不再成立。 |
| S6（边界） | "The direct parameterization approach provides hard guarantees with little computational overhead but is currently limited to quite crude behavioral properties, such as Lipschitzness, which may not directly improve performance." | §7.6, p.26 | 保证是硬的，但只覆盖很粗的性质（Lipschitz），不一定提升任务性能。 |
| S6（成熟度） | "they have yet to be thoroughly experimentally validated, let alone deployed on real-world problems." | §7.7, p.26 | 作者自己说：还没有被充分实验验证，更没有部署到真实问题上。 |
| S6（规模） | "In large-scale applications, this is usually the computational bottleneck." | §7.1, p.24 | 指 Cayley 变换里要做矩阵求逆，大模型下是计算瓶颈。 |
| M1/L2（对 DR 的评价） | "domain randomization and adversarial training can encourage robust performance and are flexible in their representation of (parametric) uncertainty. However, they require significant computational overhead and offer no hard guarantees." | §7.6, p.26 | 作者对域随机化的评价：灵活，但计算量大且没有硬保证。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S6 | "There is ample scope for improving the building blocks of robust networks through more sophisticated constraints, structures with better scalability, and investigations into initialization and other hyperparameters." | Future Issues 1, p.26 | 改进积木：更精细的约束、更可扩展的结构、初始化。 |
| S5, M9 | "We have barely scratched the surface regarding architectural questions, i.e., how best to make use of these building blocks for practical purposes in learning-based control and other safety-critical applications." | Future Issues 2, p.26 | 怎么把这些积木搭成实用的学习控制架构，才刚开始。 |
| S6 | "The development of software packages for certified neural control is at an early stage, and thorough experimental evaluation and validation remain to be done." | Future Issues 4, p.27 | 软件工具早期，实验评估和验证都还没做。 |
| M1 + S6（组合） | "we believe that this approach can be used in concert with complementary tools such as domain randomization (152) and adversarial training (153)." | §7.6, p.26 | 作者提议把"有保证的参数化"与域随机化、对抗训练**配合**使用。 |
| M7, L8 | "The hope is that this can enable continual learning of NNs in the loop with real hardware, without compromising safety, stability, or robustness." | §7.7, p.26 | 希望做到在真机上持续学习而不牺牲安全稳定（这是展望，文中没有真机实验）。 |
| S5 | "it may be that the most exciting research directions will be in novel system architectures that make use of them to do more creative and interesting things." | §7.3, p.25 | 作者认为最有意思的方向在新架构而不是继续打磨积木。 |

## 5. 与上一篇相比
由主编者补。（本文 §2.1 自述的相关综述：Garcia & Fernandez 的 safe RL 综述、Gu et al. 的 safe RL 综述、Brunke et al.、Hsu et al. 的安全滤波器、Dawson et al. 的神经证书，见 §2.1, p.3。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **足式提及统计**：正文（PDF p.1–27）中 legged、walking、hexapod、wheel、biped、humanoid、actuator、fault 均为 0 次；quadruped/locomotion 只在参考文献里各出现：参考文献 106（Shi et al. 2024, "Rethinking robustness assessment: adversarial attacks on learning-based quadrupedal locomotion controllers", RSS，PDF p.32）和参考文献 120（Luo et al. 2025, "Residual policy learning for perceptive quadruped control using differentiable simulation", ICRA，PDF p.32）。正文 §5 只在"susceptible to failure in response to noise, disturbances, and model uncertainty"一句里引用了 106（§5, p.17）。**没有任何足式、轮足或执行器故障的例子。**
- **Youla / residual 结构：基控制器 + 观测器的"意外"信号**：原领域做法：已知稳定基控制器，学习部分只看"预测输出与测量输出的差（innovations）"，整体闭环自动稳定（§5.1–5.2）。→ 解决：学习策略训练中不稳定、长时域发散的问题（倒立摆例子里残差 LSTM 在训练中出现不稳定尖峰、测试时长约 5–6 倍训练时长后发散，§5.3, p.20–21）。→ 搬到足式需要：一个对被控对象已知稳定的基控制器、一个正确的观测器、被控对象增益或参数范围有已知界；足式是接触丰富的混合系统，这些前提文中没有讨论是否成立。→ 对应 L5、M9；若把"创新量（innovations）"当作"模型失配/故障信号"用，则与 L10a 有间接关系，但这是我们的联想，文中没有这样说。
- **Lipschitz 有界策略作为输入扰动鲁棒性的构造式手段**：原领域做法：给策略网络硬 Lipschitz 界，对观测噪声/对抗扰动的敏感度可控（§3.4, Atari Pong）。→ 解决：对传感器噪声的敏感度。→ 前提：只给"输入扰动敏感度"保证，**不覆盖执行器故障（输出端/动力学变化）**；闭环稳定性要求策略 Lipschitz 界小于 1/被控对象增益，保守（§3.4, p.11；§5.1, p.18）。→ L5。
- **构造式保证 vs 训练后认证**：作者强调直接参数化能"guarantee stability and robustness during training, as opposed to after training certification"（§7.7, p.26），对应 T13/T14（运行时保证、CBF/HJ 滤波器）的互补路线（保证在网络内部，而不是外挂监控器）。前提：被控对象有可用的增益界或基控制器。→ L5、M9。
- **与 DR 的配合**（§7.6）：作者建议把硬保证的参数化与域随机化配合，作为互补。→ 前提：保证只针对粗性质（Lipschitz），其余靠 DR 的经验覆盖。→ L5。

## 6b. 专项检索（对正文 PDF p.1–27，不含参考文献，用 R_P18.txt 检索）
| 关键词组 | 命中数 | 文中说了什么 |
|---|---|---|
| redundan* / over-actuat* / functional redundancy | redundan* 1 次，over-actuat* 0 | 唯一一次是"redundant parameterization of G"（§4.1, p.14），指**模型参数的冗余写法**，与执行器冗余无关。执行器冗余：**未提及**。 |
| control allocation / reallocation / effectiveness matrix | 0 | **未提及**。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator 0；fault 0；failure 1 | failure 只出现一次："susceptible to failure in response to noise, disturbances, and model uncertainty (105, 106)"（§5, p.17），泛指控制器失败，不是执行器故障。执行器故障：**未提及**。 |
| wheel* / wheeled-legged / in-wheel / rover | 0 | **未提及**。 |
| legged / quadruped / hexapod / walking / locomotion | 正文 0；quadruped/locomotion 仅出现在参考文献 106、120（PDF p.32） | 正文没有足式例子；引用 105、106 的位置是上面那句"susceptible to failure"（105 = Huang et al. 2017, Adversarial attacks on neural network policies）。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0 | **未提及**（也没有 diagnos* 一词）。 |
| false alarm / misdiagn* / missed detection / detection delay / FDI error | 0 | **未提及**；故障检测与诊断不是本文主题。 |
| learning-based / RL 容错控制 | reinforcement learning 约 21 次（正文+参考文献），均不涉及容错 | RL 出现在三处用法：Atari Pong 的 Lipschitz 策略（§3.4）、vanilla/residual/Youla REN 三种 RL 策略架构（§5.1）、小车-倒立摆 RL（§5.3）。**没有容错 RL**。 |
| 与"我们领域"相邻但有的内容 | uncertain* 约 20 次；safety filter 2 次；barrier 5 次；domain randomization 2 次；out-of-distribution/epistemic/ensemble/monitor/Simplex/backup/fallback 均 0 | uncertain* 指模型参数或扰动的不确定（如 pole mass 在已知范围内变化，§5.3, p.19）；safety filter / barrier 只在 §2.3（p.6）作为"训练后工具"对照出现；domain randomization 在 §7.6（p.26）作为互补工具。OOD 与认知不确定性（U1–U7）、Simplex 式备份（S4）：**未提及**。 |
| 机器人应用的具体程度 | robot* 约 47 次（多数在 robotics 一词、参考文献） | §1 列举"collaborative robots, medical robotics, autonomous vehicles, and flight control"为担忧场景（p.2）；方法演示全部是仿真小例子。 |

## 7. 可信度标注
- 读的是 Annual Reviews 正式版 PDF（34 页）。全部页码为 PDF 页码，印刷页码 = PDF 页 + 180；作者名单、DOI、"First published ... January 21, 2026"来自首页。arXiv 版本未核对。
- 引文来自 R_P18.txt（原始阅读顺序提取）。公式、希腊字母在提取时丢失，故所有引文避开含公式的句子；§2 的 IQC、直接参数化等描述是概括，不是引文。参考文献编号（如 76、83、96、102）是文中编号；第 2 节表中的论文题目与年份取自参考文献列表。
- 精读：§1、§2.3–2.4、§3.2–3.4、§4.1、§5、§7；§3.1、§4.2、§6 只读了文字描述，未核对数学细节。
- 本文没有机器人实验，因此"代价"一栏的"保守性"和"规模"来自作者对方法的文字评价，不是实验数字。
- 6b 中命中数来自正文（PDF p.1–27）的关键词计数，个别词形变化可能有 ±1 的出入。
