# 2026｜No Free Checker: A Survey of Verifiers for Robot Policies
- 作者与单位：Yang Wan、Xihang Yue、Zhirui Liu、Ziyuan Chu、Shuxun Wang、Yuhan Chen、Xiaonan Jiang、Xukun Zhu、Yubo Dong、Linchao Zhu。首页：Zhejiang University（浙江大学），其中 Xiaonan Jiang 为 City University of Hong Kong。
- 出处与状态：预印本。arXiv 2609.09250，v1 2026-09-08，v2 2026-09-13（本卡所读版本）。arXiv 摘要页无 journal-ref；Comments 栏写 33 pages、5 figures、7 tables、202 references，并给出 GitHub 项目页 Awesome-Robot-Verifier。PDF 首页写 "Preprint"。
- 链接：arXiv https://arxiv.org/abs/2609.09250 ；正式版：未见。
- 全文获取：已读全文正文（arXiv PDF v2；正文 24 页，其后为参考文献）。
- 覆盖范围：综述"验证器（verifier）"——读一段机器人行为后打分的机制，包括人、规则 / 形式化方法、学习 / 预训练模型、模型自带信号四类，约 150 篇。服务对象主要是视觉-语言-动作（VLA）操作策略、世界模型、驾驶；明确把"运行时监控、安全滤波器、成功 / 失败检测"放在范围内。几乎不涉及足式 / 轮足运动。
- 本卡读法：精读 §1（定义）、§3（规则与形式化，含 §3.3 物理约束）、§5（模型自带验证器，含失败检测）、§6（验证器自身如何被验证）、§7 结论；§2 人类验证器（只重点读 §2.3 人工介入）、§4 学习型验证器（读 §4.1–4.3 框架与失败检测相关段）。该综述没有单列"开放问题"一节，开放问题分散在 §5.1、§5.3、§6 与 §7，本卡取自这些位置。

## 1. 这篇综述怎么给方法分类
- 按"谁给出判断"分四类（Fig.1 / Table 1）：§2 Human Verifiers（§2.1 比较轨迹、§2.2 打分、§2.3 执行中介入、§2.4 验证生成回放）；§3 Rule-Based and Formal Verifiers（§3.1 全轨迹：时序逻辑 STL 打分 + 保形预测、几何打分、模型写规则；§3.2 终态判断；§3.3 物理约束：不变性证书 / 控制屏障函数 CBF、可达性检查、符号可行性）；§4 Learned and Pretrained Verifiers（§4.1 评估行为与策略、§4.2 推理时验证、§4.3 反馈进策略学习）；§5 Model-Intrinsic Verifiers（§5.1 策略自验证 / 失败检测、§5.2 基于预测的结果验证、§5.3 任务选择）；§6 Validating the Verifier（§6.1–6.4）。
- 综述的两条总坐标：Availability（可得性：一次判断多贵、多早、多频繁）与 Credibility（可信度：高分到底说明多少任务完成了）。结论是"可得性升高、可信度下降"，即 no free checker。
- 映射到领域方法族 id：§5.1 失败检测、§3.1.1 保形预测运行时验证、§4.2 Foresight 监控 → **U5**（运行时监控 + 回退）与 **U4**（系统级 / 任务相关的失败预测）；§5.1 里 OOD 嵌入信号（FIPER）→ **U3**；§5.2 模型不确定性（集成分歧、MOPO）→ **U2**（U1 认知 / 偶然的区分本综述没有展开）；§3.3 CBF、HJ 可达性、安全层 → 与 N4 的 **S3**（安全滤波器）、**S4**（备份策略 / 回退）相邻；§4.3 数据筛选与自我改进 → **U6**；§5.3 用价值损失 / 遗憾选环境 → **U7**（探索，类比）；§6 → **S6** 与新建 **N5-NEW-validate**（验证器自身的验证：一致性、过优化后的误差、可被利用性；这是本综述独有的主题，U 系列没有对应项，所以单列）。
- 对应主树 id：M10（不确定性与 OOD 检测）、M9（安全与约束，运行时门控）、M15（VLA / 基础模型，综述的主要对象）；L5、L6、L10、L10a。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| U5 / U4 策略自验证（失败检测） | 读策略自己的内部表征或动作不一致性，运行中报警；也可在执行前选候选 | Gu et al., "SAFE: Multitask Failure Detection for Vision-Language-Action Models", NeurIPS 2025；Agia et al., "Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress", CoRL 2025；Xu et al., "Can We Detect Failures Without Failure Data? Uncertainty-Aware Runtime Failure Detection for Imitation Learning Policies", RSS 2025 [综述引用] | 研究阶段，主要在操作任务；综述指出只在冻结策略上有保证（§6.3） | 需要策略内部表征 / 动作分布；保形校准需要校准回合与测试回合"同一池子"（可交换） |
| U5 / U4 世界模型预测式失败监控 | 用动作条件世界模型的潜变量监控"策略已决定的动作块"，并用轨迹级标签做保形校准 | Zhang et al., "Foresight: Failure Detection for Long-Horizon Robotic Manipulation with Action-Conditioned World Model Latents", arXiv:2606.23085, 2026（该编号来自综述参考文献）；Ward et al.（综述 [160]，题目未核）[综述引用] | 研究阶段 | 需要训练好的世界模型；失败标签 |
| S3 / S4 安全滤波器与回退（§3.3、§5.2） | CBF 证书对"所有轨迹"成立；可达性检查对每条候选轨迹成立；潜空间 HJ 可达性滤波器可在失败前换成"保安全"的动作；Gameplay Filters 用虚拟对手 + 回退策略做前向推演 | So et al., "How to Train Your Neural Control Barrier Function: Learning Safety Filters for Complex Input-Constrained Systems", ICRA 2024；Nakamura, Peters, Bajcsy, "Generalizing Safety Beyond Collision-Avoidance via Latent-Space Reachability Analysis", RSS 2025；Nguyen, Hsu, Yu, Tan, Fisac, "Gameplay Filters: Robust Zero-Shot Safety through Adversarial Imagination", CoRL 2025 [综述引用] | 理论较完备，学习型近似的认证仍有缺口 | 需要动力学模型（或世界模型）与失败 / 安全集的定义；神经近似需要额外验证步骤（见 §3） |
| S4 运行时保证里的"一定能停"思路 | RTD：每条候选轨迹最后都能刹停，没有候选通过时执行上一条已验证的计划并停下 | RTD（reachability-based trajectory design，综述 [50]，作者与题目未核）；Fail-safe motion planning（综述 [125]，题目未核）[综述引用] | 车辆 / 机械臂上有应用 | 需要对跟踪误差有界的模型；计算集合偏保守 |
| U5 机器人门控的人工介入 | 由学习到的判据决定何时请人接管，并受人力预算约束；"必须足够早又不能太频繁" | Hoque et al., "ThriftyDAgger: Budget-Aware Novelty and Risk Gating for Interactive Imitation Learning", CoRL 2022；Kelly et al., "HG-DAgger: Interactive Imitation Learning with Human Experts", ICRA 2019 [综述引用] | 研究阶段，操作与驾驶仿真 | 需要有人在环 / 可随时接管 |
| N5-NEW-validate 验证器自身的验证 | 三个度量：与人标签的一致率、验证器训练出的策略的收益、优化压力下的行为（奖励黑客）；给出九条检查清单（Table 7） | Lee et al., "RoboReward: General-Purpose Vision-Language Reward Models for Robotics", arXiv:2601.00675, 2026（编号来自综述参考文献）；"OpenGVL"（综述 [169]，题目未核）[综述引用] | 综述称机器人侧"largely undeveloped"（§6.3） | 需要独立的验证器小组、两种训练设置对比；多数需要仿真 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L9, U5 | "Third, verification often has to happen before the task is finished, because a single incorrect action is enough to cause task failure or hardware damage" | §1, p.3 | 验证不能等任务做完，因为一个错误动作就可能失败甚至损坏硬件，所以要"边做边检查"。 |
| L10a, U5（自信地估错） | "The central limitation of policy-based self-verification is that these scores measure whether a behavior looks reliable or familiar to the policy itself, not whether the task succeeded. A familiar-looking failure may therefore still receive a high score." | §5.1, p.18 | 用策略自己的信号做失败检测，只能说明"看起来熟悉 / 可靠"，一个看起来熟悉的失败仍然会得高分，这就是"自信地错"。 |
| L10a | "it also means the model gives a high score to a failure the model does not recognize" | §5.3, p.19 | 分数来自模型自身，最便宜，也意味着模型认不出的失败会被打高分。 |
| U5, L10 | "When calibration and test rollouts follow the same data distribution, this calibration bounds the probability of falsely flagging a successful rollout; however, the guarantee can fail under cross-task distribution shift" | §5.1, p.18 | SAFE 的保形校准只在校准集与测试集分布相同时有保证；换到没见过的任务，保证可能失效。 |
| U5 | "Conformal failure detection therefore holds for a frozen policy (85) and weakens for a policy trained against the detector (26)" | §6.3, p.23 | 失败检测的统计保证对"不再变化的策略"成立，一旦策略被拿来对着检测器训练，保证变弱。 |
| U2 / U4 | "A limitation of likelihood-based verification is that high generative likelihood does not necessarily correspond to semantically correct behavior under distribution shift." | §5.2, p.18 | 用视频模型的似然当验证信号，在分布偏移下，高似然不一定是正确行为。 |
| S3, L5 | "A neural network approximating that function carries the same guarantee only when a separate verification step checks the descent condition" | §3.3, p.12 | 用神经网络近似的屏障 / 价值函数，只有额外做过验证才继承理论保证。 |
| S3 | "The computed set is conservative, so a candidate that is in fact safe can be rejected." | §3.3, p.12 | 可达集算得偏保守，会把其实安全的方案也拒掉。 |
| S3 | "Follow-up work studies the behavior of this type of verification under partial observability, identifying errors from both state estimation and future prediction and proposing more conservative mitigation strategies" | §5.2, p.19 | 潜空间可达性滤波器在部分可观测下会因状态估计和预测两方面出错，需要更保守的缓解措施。 |
| L6, N5-NEW-validate | "A person is almost always the reference, and the error rate of that person is reported far less often than the agreement rate itself." | §6.1, p.21 | 验证器常拿人当标准答案，但人的错误率很少被报告。 |
| L6 | "A verifier's error rate therefore depends on the kind of input as much as on the verifier itself" | §6.1, p.21 | 同一个验证器在世界模型生成的回放和真实录像上的准确率不同，不说输入类型的准确率不完整。 |
| L10a, N5-NEW-validate | "A training reward and a runtime gate are applied to candidates produced by a search for the inputs where the score is wrong, and one rare wrong-scoring region is then enough to make the score unusable." | §6, p.20 | 用作训练奖励或运行时闸门的验证器会被"搜索出错区域"，只要有一小块区域稳定出错，分数就不可用。 |
| U5, L10 | "The margin provides its stated coverage as long as the rollouts judged later come from the same pool as the held-out set." | §6.3, p.23 | 保形边际的覆盖率保证要求后续回合与校准集同分布；按验证器分数筛选回合会破坏这一点。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| N5-NEW-validate, L10a | "In robotics the same question, how far a policy can be optimized against a learned verifier before its score stops tracking the task, is largely undeveloped." | §6.3, p.22 | 机器人里"对着学到的验证器优化到什么程度分数就不再代表任务"这个问题基本没人研究。 |
| L6 | "The lower block requires running a search against the verifier, which robotics has yet to do for a learned verifier." | Table 7 说明, p.24 | 九条检查清单的下半部分要求"主动搜索验证器会误判的输入"，机器人领域对学习型验证器还没做过。 |
| L6 | "Every agreement rate and every downstream gain that this survey collected was measured on non-adversarial candidates" | §7, p.24 | 综述收集到的所有一致率与收益都是在"没被对抗搜索"的候选上测的。 |
| U5, L5 | "Reaching high availability and high credibility together is the main future work in verification for robot learning." | §7, p.24 | 既便宜又可信的验证器是主要的未来工作。 |
| U5 | "An intervention verifier must request help early enough to avoid failure but selectively enough to limit human effort." | §2.3, p.7 | 请人接管的判据要早到来得及，又要选择性强以节省人力。 |

## 5. 与上一篇相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关词计数（-layout 全文）：legged 1（p.10，Video2Reward："derives rewards for legged robot behavior from video"，另有参考文献 [84] 标题一次）；quadruped、humanoid、biped、walking、hexapod、locomotion、gait、wheeled、actuator、fault 均为 0。DrEureka（p.10）是综述引用的、"adds safety instructions and automatic domain-randomization ranges so the learned reward transfers to real hardware"，但综述没有说它做什么平台。可见：运行时监控部分完全没有足式案例，几乎都是操作任务与驾驶。
- 可借鉴点 1（验证器要用"独立小组 + 比例"检验）：原领域做法 = 用训练时没见过的一组验证器给同一批回合重新打分，报告 panel/proxy 比例，检测"只讨好训练用验证器"（§6.4 "Proxy gain that transfers"，§6.3 "Verifiers held out from training"） → 解决"监控器 / 奖励在优化后失灵"的问题 → 搬到学习型足式需要：有多个相互独立的失效判据（如摔倒、能耗、跟踪误差、学习到的监控器）、训练检查点、仿真里可同时算出两个增益 → 对应 L10a、L6。
- 可借鉴点 2（不用失败数据的保形失败检测）：FAILDetect、FIPER 只用成功回合校准时变阈值，给出误报率保证（§5.1）；SAFE 用保形预测校准失败分数 → 解决"没有故障样本也要报警" → 前提：校准回合与测试回合可交换，综述明说换任务或策略被对着检测器训练后保证会失效，所以对"没见过的故障类型"或"复合故障"不能直接承诺保证 → 对应 L10、L15。
- 可借鉴点 3（带回退策略的安全滤波器 / 门控）：Nakamura 等用潜空间 HJ 可达性在失败前换动作；Gameplay Filters 用虚拟对手 + 回退策略做前向推演；RTD 的"所有候选都以刹停结尾"（§3.3、§5.2） → 解决"检测到危险后怎么办" → 前提：要有失败 / 安全集的定义、可用的动力学或世界模型、一个可信的回退策略，部分可观测下估计与预测都会出错（p.19） → 对应 L5、L9、M11F。
- 可借鉴点 4（运行时闸门的验收标准）：Table 5 写明运行时闸门要求"no exploitable region, plus latency"，错误代价是 hardware damage；并要求对验证器做"搜索式"误判检验（False positives under search） → 解决"监控器在对抗性 / 极端输入下才暴露的盲区" → 前提：能在仿真里自动搜索会让监控器误放行的输入（如故障组合与扰动组合） → 对应 L6、L12a（轮足鲁棒评测）、L15。
- 本综述没有的内容：没有足式 / 轮足、没有执行器故障、没有"故障与环境变化如何区分"、没有认知与偶然不确定性的分离（只在 §5.2 提到集成分歧）。

## 7. 可信度标注
- 所有引文来自 arXiv v2 PDF 的 pdftotext -layout 输出，页码按换页符计数（PDF 页码与页脚页码一致）。
- 代表论文的题目、年份、刊物来自综述参考文献页；arXiv 编号只给了综述参考文献中明写的两个（Foresight 2606.23085、RoboReward 2601.00675）；其余链接未核。RTD、Fail-safe planning、OpenGVL、Ward et al. 在参考文献中的完整题目没有逐条核对，只写综述编号。
- 综述正文页数：正文 24 页，arXiv 摘要页标 33 页（含参考文献）。
- §2、§4 只读了与监控、介入、失败检测相关的部分；§4.1 的奖励模型细节、§3.2 终态判断、§5.3 之外的基准细节仅略读。
- 综述自己把一部分描述写成"在某任务上的结果"（如 SAFE、Foresight），本卡未复核这些结果。
