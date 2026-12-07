# E｜2026｜Learning Fault-Tolerant Locomotion with Adaptive Gait Timing
- 作者与单位：Giovanbattista Gravina, Luca Rossini, Carlo Rizzardo, Arturo Laurenzi, Nikos Tsagarakis；意大利技术研究院 IIT（Humanoids and Human-Centered Mechatronics Research Line），欧盟 EuROBIN 项目资助（p.1 脚注）。平台 Kyon，68 kg 轮腿式四足的纯腿模式，12 个关节。
- 出处与状态：**已正式发表**。2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)，DOI 10.1109/IROS61738.2026.11777386（Crossref 查到，标题完全匹配，2026-09）；arXiv 2608.07328v1（2026-08-07），arXiv 页面 Comments 栏写 "Accepted at the 2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)"。PDF 本身无 venue 页眉。
- 篇幅与格式：IEEE 双栏，PDF 共 8 页：正文约 6.8 页（结论在 p.7），参考文献约 1.2 页（p.7 末–p.8），无附录；有项目网页（p.1 Fig.1 注），无补充材料/代码链接（未核到）。
- 全文获取与本卡读法：arXiv PDF 全文，已存 `01_papers/exemplars/2026_gravina_adaptivegaittiming.pdf`；文本 `.../txt/E_2026_gravina_adaptivegaittiming.CN.txt`（layout）+ `.raw.txt`（阅读顺序，核对引文用）。全文精读。
- 为什么选它：a 类（学习式容错足式，最新，IROS 2026），且作者自己是"大机器人 + 电机失能 + 非对称 AC"，和我们的重型平台、单阶段训练问题接近；同时它把 DreamFLEX（ICRA 2025）和 Hou（ICRA 2024）都列为相关工作，可以看"后来者怎么定位前人"。

## 1. 研究点（一句话 claim）
用"非对称 actor-critic + 潜变量对齐损失（latent-alignment）+ 可学习步频动作"，让 68 kg 四足在电机突然失能（power loss）后无需预设故障腿策略就能自适应步态；仿真在台阶地形，实机仅平地。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构：大背景（四足上路，故障概率高）→ 故障类型（锁死 / 失能）→ RL 已有进展但"两个开放问题"→ 本文 + 4 条贡献。相关工作单独成节（II-A RL 足式，II-B 容错）。
- 关键原文：
  - "Despite this progress, several open challenges remain." （§I, p.1）
  - "First, many prior approaches implicitly constrain locomotion under failure, either by relying on predefined gait generators for healthy legs or by discouraging the use of faulty legs." （§I, p.1）
  - "Second, most experimental validations have been conducted on small-size quadrupeds"（§I, p.1；原文此句后接"primarily on flat or mildly uneven terrain"）
  - "Increased mass and inertia amplify dynamic coupling effects, reduce feasible stepping frequencies, and tighten actuation margins" （§I, p.1）
- gap 证据：纯文献论证（并在 II-B 逐条点评 [28][29][30][32] 等，包括 DreamFLEX 的"惩罚故障腿接触"、"固定步态生成器"）。**没有预实验图或失败案例图**。第二个 gap（重型机器人）是"断言 + 物理直觉"，没有在同一平台上对比小机器人方法。
- 判断：定位清楚——不是"又一个容错 RL"，而是"不预设故障腿策略 + 重型平台 + 步频自适应"。但"重型更难"没有实证。

## 3. 问题形式化
- 部分可观察控制问题（§III-A, p.3），非对称 actor-critic [19] + PPO。actor（部署用）：本体观测 o_t 的历史 h_t=[o_t…o_{t-H+1}]；critic：特权观测 o^p_t=[o_t, e_t]，e_t 含关节速度、力矩、接触、**关节故障掩码 m_J,t** 等（Table I, p.3）；地形观测 o^z_t 为每脚 5×5 高度图（分辨率 5 cm），**训练与部署均假设可得**（"we assume access to the terrain height information during both training and deployment"，§III-B, p.4）。
- 动作 a_t=⟨a^q_t, a^ν_t⟩∈R^{nJ+1}：12 个关节角偏移 + 1 个步频标量（p.3）。q_ref=q_def+s_q a^q，PD 转力矩；步频 ν_ref=ν_def+s_ν a^ν；各腿相位 φ 按 ν_ref 递推并生成参考接触时序，只进入奖励，不是硬编码步态（p.3）。
- **故障模型**：
  - 掩码 m_J,t,j ∈{0,1}：1 健康、0 故障（式1，p.3）——只给 critic 看，是特权信息。
  - 失能电机：对 PD 输出力矩乘效率向量 k∈[0,1]^nJ：τ_j ← k_j·τ_j（§III-D, p.4）。原文 "Weakened motor faults are modeled by scaling the PD controller output torque using a torque efficiency vector" 且 "both during training and deployment"（p.4）。作用在**力矩**上；完全失能为 k_j=0。
  - 发生时刻：每 episode 在 t*~U(0,T) 随机选关节 j，从 t* 起到结束持续（p.4）。
  - 课程：k 初始 k_init=0.25，若跟踪奖励超过阈值（r_vxy=0.7，r_ωz=0.8）且无终止，则该关节 k←max(k−Δk,0)，Δk=0.0125（§III-D, p.4；§IV-A, p.5）。
  - 奖励里对故障腿的处理：参考接触奖励**排除故障腿**——"Faulty legs do not contribute to this reward term."（§III-C, p.4）。动机："prevents penalizing unavoidable contact mismatches under failure"（p.4）。

## 4. 方法结构与关键方程
- 框图 Fig. 2（p.3）：critic 编码器吃特权观测→潜变量 r_t；actor 编码器吃观测历史→r̂_t；两者各接 head；MSE 损失连接 r̂_t 和 r_t，另有 PPO 损失。
- 关键式：
  1. L_PPO = L_π + λ1 L_V + λ2 L_H（PPO 总损失，p.4）。
  2. L_MSE(r̂,r)=E[(r̂−r)²]（潜变量对齐损失，p.4）；总损失 L=L_PPO+λ3 L_MSE，λ3=1。白话：让 actor 仅凭历史"猜出" critic 看到真值后编码出的内部表示。**单阶段、无需师生蒸馏**。
  3. 步频与相位更新 ν_ref=ν_def+s_ν a^ν；φ_{t+1,l}=mod(φ_{t,l}+2π ν_ref Δt, 2π)（p.3）。
  4. 式(2) 参考接触 c^ref：相位在 (−π,0] 为 0，(0,π] 为 1（p.4）。
  5. 奖励（Table II）：速度跟踪、力矩/能耗/平滑、终止、非期望接触、脚滑、脚相位、站姿；脚相位奖励排除故障腿，站姿只在全健康且零指令时启用（p.4）。
- 判断：潜变量对齐是已有思路（引 [20][21] CTS 等），新意在于组合 + 可学习步频；作者自己把它们列为贡献。

## 5. 理论
无。没有定理或证明；以消融实验和步态时序图（Fig. 9）作为"机理证据"。

## 6. 实验设计
- 研究问题：没有显式列"RQ"；§IV-B 性能评估，§IV-C 消融（观测历史长度、可学习步频）。
- **基线**：**没有外部方法作对比**（没有 DreamFLEX、Kim、FT-Net 等）。比较对象全部是自己的变体：Oracle（actor+critic 全特权）、w/o latent alignment（λ3=0，H=3）、w/o observation history（H=1，λ3=1）、Ours（H=3，λ3=1）（§IV-B, p.5）。判断：对接收有风险，作者的理由可能是各方法平台/观测/奖励不可比，但文中未解释。
- 公平性："For a fair comparison, we performed five independent training runs for each variant."（§IV-B, p.5）；评测时每次训练选总奖励最高的 policy（best-of-run，p.5）——判断：这种选择对结果有轻微乐观偏差。
- 训练设置：MuJoCo XLA（MJX）+ MJWarp，RTX 5090，8192 个并行 agent，台阶金字塔 4/8/12 cm，T=20 s，50 Hz；域随机化见 Table V（p.5）。
- 指标：线/角速度跟踪误差（故障后）、存活时间（最长 20 s）；按故障位置（前/后腿 × hip roll/hip pitch/knee）和总体汇总（Fig. 5, p.6）。
- **统计**：训练曲线 5 次独立运行，阴影为 95% 置信区间（Fig. 4 注，p.5）；评测每策略 1024 agent，随机指令，25 s，每个 agent 在 t=5 s 对随机关节施加失能（p.5）。Fig. 5 的误差棒/显著性检验：未核到。Fig. 10 用箱线图。
- 消融：历史长度 H∈{1,2,3,5,7}（Fig. 8，指标：总奖励与潜变量余弦相似度）——"largest performance improvement"在 H=1→2，选 H=3 为折中（p.6）；可学习步频 vs "free-gait"（把脚相位奖励换成腾空时间奖励，其他不变，p.6）——在平地 0.7 m/s、前左膝故障，比较接触时序（Fig. 9）和关节加速度/动作变化（Fig. 10）。
- sim-to-sim：MuJoCo + XBot2 中间件 1 kHz，与策略异步，模拟真实部署；泛化到训练外的 10 cm × 0.7 m 台阶和最大 13° 斜坡（p.6，Fig. 6）。
- **sim-to-real**：Kyon，零样本，仅平地，"Without a perception module, we demonstrate zero-shot sim-to-real transfer on flat terrain"，把地形观测置零（p.6）。故障如何在实机施加：论文只说"sudden power-loss fault at the rear-left knee pitch joint"（Fig. 7, p.7），结合 §III-D "scaling ... both during training and deployment"（p.4）可推断是软件缩放力矩，但**没有写安全措施（吊架/保护绳）、试验次数或成功率，均未核到**；只有一组快照序列。
- 失败/观察：Fig. 5 显示膝关节故障最难；膝故障常切到三足步态，髋故障时故障腿仍能参与（"Interestingly, faults at the knee often cause the robot to switch to a tripodal locomotion pattern"，p.6）。

## 7. 图表
- Fig.1 teaser（实机失能）；Fig.2 方法框图；Fig.3 并行训练场景；Fig.4 训练曲线（4 个变体，5 种子 95% CI）；Fig.5 仿真评测（跟踪误差 + 存活时间，按故障位置）；Fig.6 sim-to-sim 快照；Fig.7 实机快照；Fig.8 历史长度消融（奖励 + 余弦相似度）；Fig.9 步频动作与接触时序；Fig.10 步态平滑度箱线图。
- Table I 观测项（含噪声）；Table II 奖励项；Table III 网络尺寸；Table IV PPO 超参；Table V 域随机化。
- 总数：图 10、表 5（表多为复现细节）。

## 8. 论文骨架与篇幅分配（双栏，粗估，正文约 13.5 栏）
- I 引言 ≈ 2 栏；II 相关工作 ≈ 1.8 栏；III 方法 ≈ 4 栏（含 Table I/II）；IV 实验 ≈ 4.5 栏（设置 0.7、评估 1、sim-to-sim/real 1.3、消融 1.5）；V 结论 ≈ 0.4 栏；参考文献 ≈ 2.4 栏。

## 9. 作者承认的局限与未来工作
- "Future work includes integrating onboard perception for terrain reconstruction, learning unified fault-tolerant locomotion and fall-recovery policies, and exploring fault tolerance in hybrid wheeled-legged systems."（§V, p.7）
- 方法依赖地形高度（"we assume access to the terrain height information"，p.4）；实机只在平地、无感知。
- 判断：局限承认得相当坦率（地形感知、实机平地），但没有承认"无外部基线"和"实机试验数不详"。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（IROS）。我的判断：最可能的批评是缺外部对比（至少在同一平台复现 DreamFLEX/FT-Net 之类）、实机仅平地且次数不明、只测失能一种故障（没有锁死）、地形高度是"作弊"式假设、"重型更难"没实证。
- 能被录用可能因为：平台特殊（68 kg）、方法清晰、消融干净（历史长度 + 步频）、实机零样本。

## 11. 写作上值得学的 2–4 点（判断）
- 贡献列表四条，每条前面有粗体式小标题（"Fault-aware locomotion from fault-unaware sensing / Adaptive gait timing / Fault inference / Sim-to-real validation"，p.1–2），读者扫一眼就知道每条对应哪组实验。
- 相关工作按"前人做法 → 其限制 → 本文不同"逐条写，把"ad-hoc reward terms""predefined gait generators"点名为反面，直接对应方法里的两个设计（排除故障腿奖励、可学习步频）。
- 消融回答"为什么选 H=3"：给出曲线并写明折中理由（参数量增加）。
- 实验设计时先用"控制变量的自家变体"，缺点是没有外部基线；写作上可以借鉴它的"每个变体一句话定义 + 超参写明"（p.5 的项目符号）。

## 12. 核对清单
1. "For a fair comparison, we performed five independent training runs for each variant."（§IV-B, p.5）。
2. "Each selected policy is then tested using 1024 agents"；"every agent experiences a power-loss fault on a randomly sampled joint at t = 5 s."（§IV-B, p.5）。
3. "Faulty legs do not contribute to this reward term."（§III-C, p.4）。
4. "Weakened motor faults are modeled by scaling the PD controller output torque using a torque efficiency vector"（§III-D, p.4）；k_init=0.25，Δk=0.0125（§IV-A, p.5）。
5. 实机："Without a perception module, we demonstrate zero-shot sim-to-real transfer on flat terrain"（§IV-B.2, p.6）；Fig. 7 仅快照（p.7）。
