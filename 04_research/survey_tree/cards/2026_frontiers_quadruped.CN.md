# 2026｜AI-driven quadruped robots: from fundamental locomotion to advanced biomimetic behaviors
- 作者与单位：Likai Wu（Universiti Malaya 电气工程系；Shandong Huayu University of Technology 电气工程学院，德州）、Chee-Onn Chow（通讯作者，Universiti Malaya）、Wei Ru Wong、Joon Huang Chuah、Jeevan Kanesan（均 Universiti Malaya）、Meina Zhang（Pusan National University 造船与海洋工程系，釜山）。编辑 Luca Patane（University of Messina）。单位来自全文首页。
- 出处与状态：正式发表。Frontiers in Neurorobotics 20:1855550，类型 Review，2026-07-23 发表（2026-04-14 收稿，06-12 修改，07-08 接收），开放获取 CC BY。DOI 10.3389/fnbot.2026.1855550。基金：Dezhou Intelligent Equipment Research and Development Center（PT2025KJT004）。
- 链接：正式版 https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2026.1855550/full ；无 arXiv 版（未见）。
- 全文获取：已读全文（Frontiers 开放获取 PDF，pdftotext 提取，约 27 页含参考文献；按 PDF 页码引用）
- 覆盖范围：专讲四足机器人的 AI 方法，系统检索 287 篇（2000-2025 年），按"能力"组织：运动（强化学习、非 RL 的 ML、基于模型/混合）、跳跃、跌倒预防与恢复、物体操作、故障诊断、能耗、人机交互、挑战。不是专讲自适应/鲁棒性的综述，鲁棒性、sim-to-real 只作为运动一节中的子话题；轮足混合运动基本未讲。
- 本卡读法：精读摘要、§1、§2.3 证据分级框架、§3.1（尤其 §3.1.3）、§4.2（跌倒）、§5.2（故障诊断）、§6；略读 §4.1 跳跃、§4.3 操作、§5.1 人机交互、§5.3 能耗。

## 1. 这篇综述怎么给方法分类
- 总体按"机器人能力"分：§3 运动（§3.1 深度强化学习：奖励设计、课程/教师-学生/特权学习、约束与安全 RL、sim-to-real 与域随机化、系统辨识、动作空间设计、模型基增强、ES/随机搜索；§3.2 其他 AI 方法）→ §4 高级动作（跳跃、跌倒预防与恢复、操作）→ §5 系统级（HRI、故障诊断与恢复、能效）→ §6 挑战与方向。
- 它还为每项研究打"证据成熟度"标签（§2.3 Table 2）：验证成熟度 V0-V2（仿真/受控硬件/野外长期）、鲁棒性 B0-B2、可复现性 R0-R2 等。这个分级对我们有用：可用来判断一篇论文的结论是不是只来自仿真。
- 对应 M 节点：§3.1.2 教师-学生/特权学习→M4；§3.1.3 域随机化→M1，系统辨识与执行器网络→M2，在线系统辨识→M6；约束与安全 RL→M9；§3.1.4 模型基增强（centroidal、MPC、CPG 混合）→M8（注意：它的 "model-based DRL" 指"利用预设动力学模型"，不是学习世界模型，所以不算 M14）；模仿/运动参考→M13；§3.2 地形感知→M17；§4.2 跌倒→M11；§5.2 故障诊断→M12；VLA 只在引言和 §6.3 提到→M15。

## 2. 方法族与代表论文
（[综述引用] 表示论文取自该综述正文或参考文献表。）

| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M1 域随机化 | "Domain randomization is now standard practice"，随机化质量、摩擦、电机增益、延迟等，使策略对建模误差鲁棒 | Peng et al., "Sim-to-real transfer of robotic control with dynamics randomization", ICRA 2018（链接未核）；Hwangbo et al., "Learning agile and dynamic motor skills for legged robots", Sci. Robot. 4:eaau5872, 2019 | 优点：泛化面广；缺点：本节未明确讨论保守性，只与系统辨识对比 |
| M2 执行器建模/系统辨识 | 显式系统辨识缩小 sim-to-real 差距，样本效率高、物理上更有依据，但需要额外建模与辨识成本；Table 4 列出 Hwangbo 的学习执行器模型+RL 的实机数据 | Hwangbo et al. 2019（同上）；Zhu and Rosendo 2022（校准仿真模型，具体题目链接未核） | 优点：适合特定硬件；缺点：额外的辨识工作 |
| M4 特权学习/教师-学生 | 教师在仿真里看特权信息，蒸馏给只能用真实传感的学生 | Lee et al., "Learning quadrupedal locomotion over challenging terrain", Sci. Robot. 5:eabc5986, 2020；Miki et al., "Learning robust perceptive locomotion for quadrupedal robots in the wild", Sci. Robot. 7:eabk2822, 2022 | 表 3 称 PPO 在域随机化与特权学习下表现稳健，缺点是样本多、真机训练贵 |
| M6 显式估计/在线系统辨识 | 在线系统辨识+自适应控制，实时更新动力学模型以应对负载变化、机械磨损 | Margolis et al., "Rapid locomotion via reinforcement learning", IJRR 43:572-587, 2024（含在线系统辨识，零样本部署，Table 4）；Li et al. 2024b、Bharadhwaj et al. 2021（链接未核） | 只作简述，没有展开估计网络本身 |
| M8 学习+模型基 | 以 centroidal、MPC、CPG 等模型增强 RL，样本效率高、更可解释；性能依赖模型保真度 | Da et al., "Learning a contact-adaptive controller for robust, efficient legged locomotion", CoRL 2021；Gangapurwala et al. 2022（链接未核） | 称"a welcome and necessary correction"，缺点：对未建模接触、延迟、执行器饱和敏感（表 3） |
| M9 安全与约束 | 约束/安全 RL 把安全条件放进学习目标，称"几乎不可或缺" | Gangapurwala et al., "Guided constrained policy optimization for dynamic quadrupedal robot locomotion", IEEE RA-L 5:3642-3649, 2020 | 只有概述，没有深入比较 |
| M11 跌倒恢复 | 分三层：预测与主动平衡（§4.2.1）、安全摔倒与空中落地（§4.2.2）、摔后自立（§4.2.3）；RL 策略比脚本式更灵活 | Sun et al., "Fall prediction, control, and recovery of quadruped robots", ISA Trans. 151:86-102, 2024；Wang et al., "Guardians as you fall: Active mode transition for safe falling", IAVVC 2024；Ma, Farshidian, Hutter, "Learning arm-assisted fall damage reduction and recovery for legged mobile manipulators", ICRA 2023 | 优点：已从一次性演示走向报告冲击量、恢复时间、重复试验；缺点：重复摔倒统计、电机温度等仍报告不一致（见 §3） |
| M12 执行器故障/容错 | §5.2：传统 ML（SVM、RVM）做故障分类，深度学习（GAN、CNN+GRU+注意力）做执行器故障诊断；"DreamFLEX"为学习式故障感知运动控制器 | Lee et al., "DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains", 2025（链接未核）；Ma et al., "A noise-excitation generative adversarial network for actuator fault diagnosis of multi-legged robot", Unmanned Syst. 2023；Chen et al., "Fault-tolerant gait design for quadruped robots with two locked legs using the gf set theory", Mech. Mach. Theory 195:105592, 2024 | 综述评价：单点故障处理较好，多重故障与细微退化仍是活跃问题；该节很短（约一页的一小段） |
| M16 轮足混合 | 只在 Table 6/7 出现各一行；正文没有轮足运动的单独讨论 | Deng et al., "Learning to recover: Robust wheel-leg coordination for self-righting of wheeled-legged robots", arXiv:2506.05516（2025）；Jiang et al. 2024 轮式四足机械臂 6D 末端跟踪（链接未核） | 只列数据：表 6 报告轮腿协调使关节力矩降低 15.8% 与 26.2%、恢复成功率最高 99.1% 与 97.8%（表格排版错位，需对照原文确认归属） |
| M17 感知运动 | §3.2 地形参数/摩擦/刚度预测；§6.2 展望视觉与多模态融合 | Miki et al. 2022（见上） | "混合架构常优于纯数据驱动或纯模型" |
| M13 运动先验 | 模仿动物运动片段得到自然步态 | Peng et al. 2020（具体题目链接未核） | 一句带过 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L1, L8 | "While domain randomization and related techniques have enabled zero-shot sim-to-real transfers for basic locomotion, the gap widens when it comes to more complex behaviors and changing environments." | §6.1, p.22 | 基础步行已能零样本迁移，但复杂动作和环境变化时 sim-to-real 差距又变大。 |
| L6 | "Simulation-only studies can explore large terrain distributions, reward variants, and randomization ranges, but their reported metrics do not necessarily predict hardware reliability." | §3.1.3, p.9 | 只在仿真里的结果不一定能预测真机可靠性，评测证据强弱差异很大。 |
| L6 | "These differences make direct numerical comparison difficult unless studies report common metrics" | §3.1.1, p.8 | 各论文平台、指标不同，不能直接比数字。 |
| L9, M11 | "repeated-fall statistics, actuator temperature, motor-current history, and post-impact degradation are still reported less consistently than recovery success rate or recovery time" | §4.2.3, p.17 | 跌倒恢复论文常只报告恢复成功率，很少报告反复摔后的硬件损耗，真机试错成本被低估。 |
| M12, L10 | "While current systems can handle single-point failures quite well, handling multiple simultaneous faults or more subtle degradations remains an area of active research." | §5.2, p.21 | 单一故障已能处理，多重故障与细微退化尚未解决。 |
| L11 | "Many of today's controllers are specialized, one for walking, one for recovery, one for manipulation, etc." | §6.3, p.23 | 各技能分开做，缺乏整合；这对"恢复技能接回正常运动"是个提示。 |
| L4, L9 | "training sophisticated behaviors in simulation can still take billions of steps, and fine-tuning on real hardware is extremely limited by time and wear." | §6.4, p.23 | 仿真训练要海量步数，真机微调受时间和磨损限制。 |
| L3, L10 | "robust RL algorithms capable of generalizing to unseen physical dynamics and capable of long-horizon, risk-aware planning under severe uncertainty with minimal human intervention." | §6.5, p.23 | 点出需要"能外推到没见过的动力学"和"带风险意识"的 RL，这里只作为极端环境的需求，不是现有成果。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M5, L8 | "Meta-reinforcement learning frameworks that learn a prior over simulation dynamics or a set of adaptive policies for different environmental conditions are promising directions." | §6.1, p.22 | 用元 RL 学一个对仿真动力学的先验或一组适应性策略。 |
| M2, M7 | "dynamic domain adaptation algorithms that utilize real-world streaming data to iteratively refine the simulation parameters or the policy itself" | §6.1, p.22 | 用真机数据流持续修正仿真参数或策略本身。 |
| M12 | "moving from graceful degradation under a known failure to robust survival under compound, uncertain, and partial failures" | §5.2, p.21 | 下一个前沿：从已知单点故障的平缓降级，转向复合、不确定、部分故障下的生存。 |
| M9, M7 | "Ensuring safety during such real-world learning is a challenge, so techniques like constrained RL and safe exploration will be crucial." | §6.4, p.23 | 真机持续学习要靠约束 RL 与安全探索。 |
| M15, L11 | "investigating large-scale multi-task and foundation model training in simulation" | §6.3, p.23 | 在仿真里做大规模多任务/基础模型训练，得到预训练的运动"大脑"。 |

## 5. 与上一篇综述相比
上一篇综述是 Aljalbout et al., "The Reality Gap in Robotics"（Annual Review of Control, Robotics, and Autonomous Systems 2026）。cards 目录中暂无该卡片，故此处由主编者补（已在 [逐轮迭代](../02_tree_iterations.CN.md) 对应轮次的变化表中完成对比）。可先写的差异（来自本综述自身）：本综述不是围绕"现实差距"本身，而是围绕"四足能力+部署成熟度"，所以 sim-to-real 只是 §3.1.3 一小节，但它新增了证据分级（V0-V2、B0-B2）和 Table 4、6、9 的实机数据汇总。

## 6. 对我们领域的空白说明
- M10 不确定性/OOD：几乎未提。只有 §4.2.2 一句说 Sun et al. 2024 的跌倒轨迹优化"By incorporating uncertainty in the dynamics and terrain models"（p.16），以及 §6.5 对"risk-aware planning under severe uncertainty"的展望（p.23）；没有认知不确定性、集成、OOD 检测的内容。
- M11 跌倒恢复：覆盖最充分（§4.2，Table 6），但偏重"预测-安全摔-自立"流程，对"恢复后接回正常步行"只说 GYF 的"promptly resume upright locomotion"，没有系统讨论技能切换（L11 只在 §6.3 泛泛提）。
- M12 故障容错：有 §5.2，但篇幅很短，且多为故障"诊断"（SVM/RVM/GAN/CNN-GRU）；真正"学习控制器在执行器失效后继续走"的只点名 DreamFLEX 与一篇锁腿容错步态，没有展开对比。
- M16 轮足混合：基本未讲（只有 Table 6 与 Table 7 各一行轮式四足/轮足条目，正文无专节）。
- L9 真机试错风险：有提及（§4.2.3 报告缺口，§6.4 磨损），但没有专门讨论复位/保护机制。
- M3 对抗/鲁棒 RL：未提及（正文无 min-max/adversarial 的专门讨论）。
- M14 学习式世界模型：未提及（"model-based" 指预设模型）。
- 评价：对我们领域的价值主要在 sim-to-real 现状汇总、跌倒恢复文献清单、故障诊断入口论文；不适合当作"自适应/OOD/不确定性"的权威来源。

## 7. 可信度标注
- 全部引文来自开放获取 PDF 的 pdftotext 输出（双栏版式，已按栏拼接；页码为 PDF 页）。PDF 中的破折号、乘号等特殊字符在提取时有乱码，故引文避开了这些位置。
- Table 6 的行与首列研究名在文本提取里错位，不能从表格直接确定每一行属于哪篇论文；轮足恢复数据只可信到"Table 6 里有一行 KYON + Go2-W 的轮足恢复结果"，归属 Deng et al. 2025 是根据参考文献推断。
- 作者单位判断见主编者的汇总说明：单位为 Universiti Malaya 等，并非足式机器人的头部实验室；本卡只陈述单位，评价写在回复里。
- 该综述的分类与评价较为"叙述式"，部分评价性语句（如"a welcome and necessary correction"）是作者观点，不是实验证据。
