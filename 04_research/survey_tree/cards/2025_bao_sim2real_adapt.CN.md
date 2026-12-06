# 2025｜Sim-to-Real Transfer in Deep Reinforcement Learning for Bipedal Locomotion（"Sim-to-real for bipedal locomotion chapter"）
- 作者与单位：Lingfan Bao, Tianhu Peng, Chengxu Zhou；University College London（Department of Computer Science）。
- 出处与状态：**预印本（书章节稿）**。arXiv 摘要页（2026-12 抓取）Comments 栏只写 "Sim-to-real for bipedal locomotion chapter"，无 Journal reference，仅 v1（2025-11-09）。没有找到正式出版信息。权威性弱于 Annual Reviews / IJRR 类综述，但它是目前我找到的、**同时讲清"仿真对齐 / 域随机化 / 在线适应"三者关系**且面向腿式机器人的最新短综述。
- 链接：arXiv https://arxiv.org/abs/2511.06465 ；PDF 本地：`01_papers/survey_tree/2025_bao_bipedal_sim2real.pdf`
- 全文获取：已读全文（arXiv PDF v1，共 10 页，参考文献 31 条左右）。txt：`S_2025_bao_bipedal_sim2real.txt`（layout）、`R_2025_bao_bipedal_sim2real.txt`（raw），位于 scratchpad/r13/txt/。
- 覆盖范围：双足（bipedal）DRL 的 sim-to-real。**不是四足、不是轮足**；但把"缩小仿真差距（辨识）→ 训练期鲁棒（DR、教师-学生）→ 部署期适应（显式/隐式在线辨识）"当作三根杠杆，并明确点出每一根的代价，是 DR vs 适应 vs SysID 取舍的最清晰的一页纸式总结。
- 本卡读法：全文通读（短）。§III（PDF 4–8）与 §IV–V（PDF 8–9）精读；§II 控制架构（PDF 2–4）略读，与我们的问题无关。

> 白话背景：**域随机化（DR）**=训练时把质量、摩擦、延迟等参数随机抽样，让一个固定策略"见多识广"，部署时不再变；**在线适应**=部署时根据最近的观测/动作历史，改变策略的行为；**系统辨识（SysID）**=用真机数据把仿真器参数调准。三者的取舍是本卡关心的重点。

## 1. 这篇综述怎么给方法分类
作者在 §I 写出"三根杠杆"（PDF 1）：pre-training alignment（训练前对齐）、robustness training（鲁棒训练）、post-deployment adaptation（部署后适应）。章节对应：
- §III-B 仿真差距的来源（PDF 4–6）："curse of simulation"：机器人动力学与执行器、接触与地形、传感与状态估计、数值求解器。
- §III-C Pre-training Alignment（PDF 6）：a) Offline System Identification（惯量、执行器、接触、传感参数，Table I）；b) Residual Dynamics Learning（给仿真器加神经网络残差修正，或像 ASAP 那样学 delta-action）。
- §III-D Training for Robustness（PDF 6–7）：a) Domain Randomization（含课程学习）；b) Teacher-student（特权信息蒸馏）。
- §III-E Post-deployment Adaptation（PDF 7–8）：分两家——"系统辨识式适应"（a 显式：RLS、扰动观测器、EKF/UKF；b 隐式：从观测-动作历史推潜变量，又细分循环状态更新 / 滑窗编码 / 潜变量滤波三种）和"adaptive policy learning"（在线微调、残差 RL 等；文中只一句话点名，未展开）。
- §IV 讨论：局限（IV-A）、理论到实践（IV-B）、未来展望（IV-C，Stage 1→2→3 三阶段）。

对应我们的节点：M1（DR）、M2（离线 SysID/残差动力学/real-to-sim）、M3（仅"随机外力推"一句）、M4（教师-学生 + 隐式在线辨识）、M6（显式在线辨识）、M7（Stage 3 持续学习）、M14（"adaptive digital twin / generative world model"展望）、M15（"foundation models"展望一句）。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M2 离线 SysID | §III-C-a：用"excitation trajectories（激励轨迹）"采真机数据，最小化仿真与真机输出差，产出校准后的名义参数和"为 DR 提供原则性边界的不确定性估计"（PDF 6）。Table I 列出惯量/执行器/接触/传感四类参数。 | [23] Yu et al., Sim-to-real transfer for biped locomotion, IROS 2019；[24] Siekmann et al., Learning memory-based control for human-scale bipedal locomotion, RSS 2020；[19] Xie et al., Learning locomotion skills for Cassie, CoRL 2020（链接均未核） | 优点：减轻策略补偿建模误差的负担；缺点：费人力，抓不住复杂未建模动力学与慢速漂移（§IV-A，PDF 8）。 |
| M2 残差动力学 / real-to-sim | §III-C-b：f_real ≈ f_sim + g_φ；或学动作空间残差（ASAP）。 | [25] Sontakke et al., Residual physics learning and system identification for sim-to-real transfer of policies on buoyancy assisted legged robots, IROS 2023；[26] He et al., ASAP: Aligning simulation and real-world physics for learning agile humanoid whole-body skills, RSS 2025（链接未核；ASAP arXiv 号本卡未核） | 缺点：依赖真机数据（贵且受安全限制），修正范围窄，难以推广到训练包络外或新任务（§IV-A，PDF 8）。 |
| M1 域随机化 | §III-D-a：参数（质量、惯量、关节摩擦、电机强度、执行器延迟）与环境（外力、初始状态、传感噪声、延迟、地面摩擦）在每个 episode 开头随机；范围关键。 | [27] Lee et al., Learning quadrupedal locomotion over challenging terrain, Science Robotics 2020（"粗校准 + 重随机化摩擦"）；[28] Rodriguez & Behnke, DeepWalk, ICRA 2021（随机外推力）；[6] Xie et al., ALLSTEPS, CGF 2020（课程） | 优点：零样本迁移的基石；缺点：保守、范围靠启发式、需要更多训练数据（PDF 7、8）。 |
| M4 教师-学生 | §III-D-b：特权教师 + 非特权学生蒸馏。 | [15] Radosavovic et al., Real-world humanoid locomotion with RL, Science Robotics 2024；[4] van Marum et al. 2023 | 缺点：受教师上限限制，"不能单独解决物理动力学失配"（§IV-A，PDF 8）。 |
| M6 显式在线辨识 | §III-E-a：θ̂_t = E(h_t)，策略以 θ̂ 为条件；工具 RLS、扰动观测器、EKF/UKF。 | [29] Hwangbo et al., Learning agile and dynamic motor skills for legged robots, Sci. Robot. 2019（综述把它放在"Kalman 估计惯量与接触"的位置，我们对此归属存疑，见 §7）；[30] Foster et al., Physically consistent online inertial adaptation for humanoid loco-manipulation, IROS 2024 | 综述只给机制描述，没有给失败条件。 |
| M4 隐式在线辨识 | §III-E-b：z_t = g_φ(h_t)，把辨识"摊销"进编码器；三种取得 z 的方式（循环、滑窗、潜变量滤波）；z 常做指数滑动平均并加时间正则；**当预测残差或 ‖z‖ 超过阈值时触发重置**（PDF 8）。 | [31] Kumar et al., RMA, RSS 2021；[32] Kumar et al., Adapting rapid motor adaptation for bipedal robots (A-RMA), IROS 2022；[2] Siekmann et al., LSTM 零样本迁移 Cassie, ICRA 2021；[15] 同上（Transformer 上下文适应） | 优点：快、任务相关；缺点：见 §3（OOD 保守脆弱、验证难）。综述没有讨论隐式潜变量被估错时的后果。 |
| M7 持续学习 / Stage 3 | §IV-C：从"Zero-Shot Transfer"走向"Real-World Mastery"，持续学习环。 | 无具体论文 | 作者的愿景，无实验证据。 |
| M3/M8/M9/M10/M11/M12/M13/M16/M17 | 全文未作为主题出现（M3 仅 DR 里的"随机外推力"；M9 仅"provably safe"一句；M16 无）。 | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L2 / M1 | "This approach promotes robustness to variations but can also yield more conservative behaviors and requires significantly more training data." | §III-D-a, p7 | DR 让策略稳，但更保守、训练数据更多。 |
| L2 | "overly broad ranges can make the control problem intractable and lead to overly conservative or unstable policies." | §III-D-a, p7 | 随机化范围太宽，问题变得难解，策略保守甚至不稳。 |
| L2 | "selecting effective randomization ranges remains a poorly scaled, heuristic-driven process." | §IV-A, p8 | 选 DR 范围仍靠经验，扩展性差。 |
| L3 / L8 | "learned policies are typically robust only within the distribution of conditions encountered during training." | §III-E, p7 | 即使 DR+辨识做得好，策略也只在训练见过的条件范围内可靠；部署中的漂移（摩擦、电机发热、负载、磨损）是适应存在的理由。 |
| L3 | "the resulting policies are often conservative and brittle when faced with out-of-distribution conditions." | §IV-C, p9 | 当前主流（零样本迁移）策略遇到分布外条件时既保守又脆。 |
| L1 / M2 | "System identification is essential but labor-intensive, and it struggles to capture complex, unmodeled dynamics or slow nonstationary drift due to wear or recalibration." | §IV-A, p8 | 离线 SysID 费力，抓不住未建模动力学与慢漂移。 |
| L8 / L5 | "the agent must adapt without catastrophically forgetting prior knowledge." | §IV-A, p8 | 稳定性-可塑性困境：适应时不能把旧本领忘掉。 |
| L5 / L13 | "a continually adapting policy is inherently non-stationary and difficult to verify." | §IV-A, p8 | 一直在适应的策略本身非平稳，很难验证安全性。 |
| L1 / M4 | "does not, by itself, resolve mismatches in physical dynamics." | §IV-A, p8（指教师-学生） | 教师-学生解决的是"感知信息差"，解决不了物理动力学失配，需配合在线辨识。 |
| 总评 | "Each of these efforts carries inherent trade-offs: identification is laborious, broad randomization can yield conservative policies, and adaptation complicates verification." | §V, p9 | 三条路各有代价，没有哪个能单独胜任。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M2 → M1 | "This initial alignment allows for narrower and more targeted randomization, mitigating the policy conservatism often associated with DR." | §IV-B, p8 | 先辨识再随机：对齐后可以收窄 DR 范围，缓解保守。（这是作者给出的"DR 与 SysID 组合"的主要论据；文中没有给出对比实验。） |
| M4 | "which hardens the policy against sensor noise, with implicit online system identification" | §IV-B, p8（句首为 "combining the teacher-student framework"，连字符处原文为长破折号，故从中间截取） | 教师-学生（抗传感噪声）+ 隐式在线辨识（抗动力学变化）是作者所说当前最先进系统的共同配方。 |
| M7 / L8 | "online learning algorithms that are not only fast and data-efficient but also provably safe" | §IV-C, p9 | 未来的在线学习要快、省数据，还要"可证明安全"。 |
| M14 | "static simulators into adaptive digital twins that are continuously updated with real-world data" | §IV-C, p9 | 仿真器要从静态变成用真机数据持续更新的数字孪生。 |
| 总评 | "A disciplined blend is therefore more reliable than any single method." | §V, p9 | 有章法的组合比单一方法可靠。 |

## 5. 与上一篇综述相比
- 与已有卡 2020_zhao_sim2real（Zhao et al.，Sim-to-Real Transfer in Deep RL for Robotics: a Survey）相比：Zhao 把方法分成 domain randomization / domain adaptation / meta-learning / knowledge distillation 等；Bao 的分类是按"工作流阶段"（训练前对齐 → 训练中鲁棒 → 部署后适应）切分，并把"显式/隐式在线辨识"明确作为适应的主干。这反映 2020 到 2025 年间 RMA 类隐式适应成为主流叙述。
- 与 2026_aljalbout_realitygap（Annual Review）相比：Aljalbout 偏"差距的成因 + 解决方法分类 + 评测"，覆盖操作/导航/足式；Bao 篇幅短、只讲双足，但对"DR 与适应各自的失败方式"给出一页式的直接陈述。Aljalbout 的结论请以其卡为准（本卡未重读）。

## 6. 对我们领域的空白说明
- **适应何时反而比鲁棒策略更差**：**未提及**。全文没有"适应使性能变差""辨识估错导致事故"的讨论；只有"适应使验证复杂"（PDF 8–9）和稳定性-可塑性困境。
- **辨识/适应在训练分布之外失败**：只一句——策略"只在训练条件的分布内鲁棒"（PDF 7）和"OOD 下保守且脆"（PDF 9）。没有讨论隐式潜变量 z 在 OOD 下会怎样、是否能检测。仅在 §III-E-b 提到 z 的残差或范数超阈值触发重置（PDF 8），这是**唯一接近"检测估计失效并回退"的机制，只是一句实现细节，无实验、无引用**。对应 L10 / M10：基本空白。
- **激励 / 可观测性要求**：只在 §III-C-a 提"excitation trajectories"（PDF 6）一词，用于离线 SysID；**在线适应的可观测性/激励条件完全未提**（比如静止站立时摩擦、负载是否可辨）。
- **多个参数同时变化（L15）**：**未提及**。DR 部分列出多种参数同时随机，但没有分析组合效应；适应部分也不讨论多因素混淆。
- **执行器故障/损伤（M12）**：**未提及**。执行器只作为"理想力矩源 vs 电机带宽/饱和/延迟"的建模误差来讲（PDF 4–5）；没有故障、关节失效。
- **轮足（M16）**：**未提及**。双足专论。
- **跌倒恢复（M11）**：**未提及**。
- **适应 vs 鲁棒回退的门控**：**未提及**。作者只讲"组合"（先辨识再窄 DR；教师-学生 + 隐式辨识），没有"按不确定度在适应与鲁棒之间切换"的思路。
- **站立不动 / 零指令姿态、转向**：**未提及**。
- M3 对抗 / 最坏情况：仅"随机外推力"一句；M9 安全：仅"可证明安全"愿景一句。

## 7. 可信度标注
- 全部引用来自 raw txt 全文并核对了 PDF 页码（以换页符计）。引文通过去空白后的字符串比对在对应页找到（§IV-B 的组合句经核实在 p8）。
- 版本：arXiv v1 唯一版本，预印本，无同行评审记录；章节来自"bipedal locomotion"书籍，可能后续有修改。
- 拿不准：（1）[29] Hwangbo 2019 被综述放在"Kalman 估计惯量与接触"处——该论文的核心是执行器网络 + 训练，综述的归属有些牵强，我只原样转述；（2）§III-E 里"adaptive policy learning"一族综述只有一句话，没有代表论文，不应当作综述结论；（3）综述所有"优缺点"都是作者的定性陈述，没有对比实验。
- 判断（非作者原话）：这是一篇"组合论"综述，它对 DR vs 适应的取舍给出的是**定性互补**说法，没有给出适应反而更差或需要回退的条件。
