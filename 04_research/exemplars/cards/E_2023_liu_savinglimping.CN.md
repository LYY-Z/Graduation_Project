# E｜2023｜Saving the Limping: Fault-tolerant Quadruped Locomotion via Reinforcement Learning

- 作者与单位：Dikai Liu（NVIDIA AI Technology Centre + Nanyang Technological University）、Tianwei Zhang（NTU）、Jianxiong Yin（NVAITC）、Simon See（NVAITC；Coventry Univ.；Mahindra Univ.）（p.1 脚注）。
- 出处与状态：**预印本**——arXiv 2210.00474v3（2023-09-07）。arXiv Comments 写 "This work has been submitted to IEEE RA-L for possible publication"（arXiv API 核到），说明是投稿稿，**未见 RA-L 录用记录**。Crossref 上有同作者（Liu, Yin, See）的 "Towards Fault-tolerant Quadruped Locomotion with Reinforcement Learning"，2024 IEEE Conference on Artificial Intelligence (CAI)，DOI 10.1109/CAI59869.2024.00257，**很可能是同一工作的后续发表版，但我没有读到它的全文，内容是否相同未能核实**。
- 篇幅与格式：IEEE 双栏（RA-L 投稿格式）；正文 7 页 + 参考文献 p.8；8 图、2 表；有项目网页与视频（arXiv 注释给出链接，未打开）。
- 全文获取与本卡读法：arXiv v3 PDF，已存 `01_papers/exemplars/2023_liu_savinglimping.pdf`；文本 `.../txt/E_2023_liu_savinglimping.CN.raw.txt`。全文精读。
- 为什么选它：作为 FT-Net（Luo 等，RA-L 2023，未获全文）的**替代**；类 a。它最大的看点是"**怎么在真实机器人上安全地模拟关节锁死**"和"联合训练的师生框架"。

## 1. 研究点（一句话 claim）
- 事实：提出训练与测试硬件容错控制器的方法，用师生强化学习框架在仿真里学"接近真实的关节锁死"，**零样本**迁移到实机（Abstract, p.1："can be zero-shot transferred to the physical robot without any fine-tuning"）。
- 判断：贡献是"仿真故障建模 + 实机锁死装置 + 联合师生训练"三件套，单关节锁死。

## 2. 他们怎么陈述 gap、怎么引出动机
- 引言结构（p.1）：背景（四足将做救援/巡逻/配送）→ 野外可能发生硬件故障（锁死、自由摆、支架断裂）→ 商用机只有"检测+关机"→ 传统 MPC/WBC 要手工建模、各种锁死情形要分别建模 → RL 是出路但 sim-to-real 在故障场景更严重（两条理由）→ 贡献。
- 关键原文：
  - "How to grant such ability to quadrupeds is rarely investigated." （Abstract, p.1）
  - "Recent works proposed several RL-based controllers to achieve fault-tolerance [18], [19], which are only tested in the simulation environment. Due to the huge sim-to-real gap, it is unclear how these methods will perform in the physical world." （§I, p.1）
- 相关工作 §II-C（p.2）把前人分两类并各指一条缺点：传统控制"generalization issue"；RL 方法"suffers from the sim-to-real gap"。并点名 Koos 等的（Cully 系）试错发现法"still needs to gather real-world data in the failure situation and requires a long time to discover new behaviors"（p.2，大意，原句见文）。
- gap 证据：**文献断言**，无预实验；后文用"BaseEnv 基线在锁死下存活率骤降"（Table II）间接证明问题存在。

## 3. 问题形式化
- 无完整 MDP 书写。观测 o_t=[x_t, a_{t−1}]∈R^42（30 维传感器：关节编码器、IMU、足端编码；12 维上一步动作），取 H=50 步历史（p.4）；动作 a_t=目标关节角∈R^12，PD 转力矩 τ=K_p(q̂−q)+K_d(q̂̇−q̇)，目标速度 0（p.4）；奖励"closely following [7], [9]"，目标速度 0.5 m/s（p.4）。
- **故障模型**（§III-A，p.3）：仿真中，每个虚拟智能体随机采样失效时刻 T_f~U(T_min,T_max)、失效关节 J_f~U{1,…,12}、容差 tol~N(0,σ_max²)；失效标志 f_t∈[0,12]（0=正常，=J_f 表示该关节失效）。失效时以当前关节角为中心 μ=q_{J_t}，把关节限位直接改写为 [μ−tol, μ+tol]（通过 Isaac Gym API）。原文："We model joint locking failure by restricting the joint movement with a limited range allowed" （§III-A, p.3）。
- 判断：与 Kim 的"力矩置零"相比，这里的锁死更接近真实（保持刚性支撑、可以有微小活动范围），并且**失效发生在回合中途**（随机时刻），符合"行走中突发故障"。

## 4. 方法结构与关键方程
- 框图 Fig.2（p.3）：教师网络 μ（特权信息 e_t→潜变量 z_t，D=8）、学生网络 φ（历史→ẑ_t，1D CNN）、策略网络 π，三者联合训练。
- 关键式：
  1. 教师编码 z_t=μ(e_t)，e_t 含 DR 参数、干净状态与地形高度图，**以及失效标志 f_t**（p.4；消融"w/o FF"检验其必要性）。
  2. 学生估计 ẑ_t=φ(o_{t−H:t})（p.4）。
  3. **融合式** z_t' = λ ẑ_t + (1−λ) z_t，a_t=π(z_t', o_t)；λ 随训练由 0 逐步升到 1（p.4；λ 的符号在抽取文本中丢失，按文意复原）。判断：这是与 RMA 两阶段"先训教师再监督蒸馏"的核心区别——单阶段联合。
  4. 总损失 L = L_RL + L_adaption（PPO 损失 + 潜变量均方误差，p.4）。
- 域随机化：另随机地面摩擦、PD 增益、负载、电机强度（p.4）。

## 5. 理论
- **无**。替代：直觉论证（"it is almost impossible to get an exact latent representation such that ẑ_t = z_t"，p.4，为何要联合训练）+ 训练曲线（Fig.4）。

## 6. 实验设计
- 无"we aim to answer"。分四块：特权信息的影响（§IV-B）、师生迁移（§IV-C）、虚拟部署（§IV-D）、实物验证（§IV-E）。
- 基线与变体（p.5）：教师侧 BaseEnv[T]、FailureEnv[T]、FailureEnv[T] w/o FF；学生侧 BaseEnv/FailureEnv × [SS]（RMA 式分离监督）/[JT]（本文联合训练）。实机还加 Unitree A1 **内置控制器**。
- 公平性：原文 "For fair comparisons, every student policy is trained with the same number of simulation steps. For [SS] policy, we equally divided the steps for the teacher and supervised training stages." （§IV-B, p.5）。
- 种子：教师侧写 "We train each agent multiple times with different seeds ... collect 600M simulated steps"（p.5），**具体种子数未核到**；Fig.4 为训练回报曲线。
- 仿真测试（p.5–6）：每种地形 1500 个实例，故障后最多跑 20 s，指标：故障前后平均前进速度、存活时间（平均/P25/P50，Table I，p.6）。以 FailureEnv 全地形为例，平均存活 56.5% vs BaseEnv 44.7%（表内数字，抽取顺序读出，请核）。**无置信区间或显著性检验**。
- **实机故障模拟（本文最有价值部分，p.3）**：
  - 硬锁：3D 打印外部锁具，装在大腿与小腿连杆之间限制关节（Fig.3）；原文："we design and 3D print an external locking mechanism (Fig. 3) to directly limit the motion of the joint." 只适用于露在外面的小腿关节。
  - 软锁：把控制器给的目标位置**截断到允许范围**再交给板载 PD，可在任意关节、任意时刻"发生故障"；代价：力矩偏低、有时关节冲出范围、不完全等同真实故障（p.3、p.6 已自述）。
  - 保护：安全绳，仅防损坏（Fig.7 图注）。
- 实机结果（Table II，p.7，存活率，最长 20 s）：FailureEnv 在髋/大腿/小腿软锁与小腿硬锁均 100%；BaseEnv 大腿软锁 20%、小腿 5%、硬锁 35%，髋 100%；内置控制器硬锁 0%。**每格试验次数未写（未核到）**。另做了锁多个关节的演示（训练中未见过）。
- 展示的失败：Fig.5/6 对"最脆弱实例"做案例分析——FailureEnv 最易败于大腿关节，BaseEnv 最易败于小腿；观察到锁死时指令越界会产生大力矩，是致命原因之一（p.6）。

## 7. 图表
- 图 8：Fig.1 实机与仿真对照（p.2）；Fig.2 方法框图（p.3）；Fig.3 锁具照片（p.4）；Fig.4 教师/学生训练回报曲线（p.5）；Fig.5 最脆弱实例的失效关节分布（p.6）；Fig.6 该关节运动/力矩曲线（p.6）；Fig.7 实机部署快照（三个控制器对比，p.7）；Fig.8 软锁/硬锁关节轨迹（p.7）。
- 表 2：Table I 仿真下前进速度与存活时间（p.6）；Table II 实机存活率（p.7）。

## 8. 论文骨架与篇幅分配（双栏）
- Abstract+Intro 约 1.5 栏；Related Work 约 1.7 栏（四小节）；方法 III 约 2.5 栏（失效建模 1.3、RL 架构 1.2）；评价 IV 约 4.5 栏（含 6 张图 2 表）；结论 0.5 栏；参考 1 页。
- 判断：实验占一半以上，且"故障如何在真机上造"占了方法章节的近一半，体现重点。

## 9. 作者承认的局限与未来工作
- "Due to safety concerns, currently we only conduct experiments with forward movement" （§V, p.7）。
- 只研究单关节锁死（§III-A, p.3："we mainly focus on the single joint locking failure"）；软锁与真实故障存在差异（p.6）；自由摆动、支架断裂等故障类型未做。
- 未来："develop a unified and transferable solution for a variety of quadrupedal robotic platforms"（p.7，大意）。

## 10. 审稿人可能想要什么（判断）
- 无公开评审（RA-L 不公开；该预印本投稿后去向见"出处与状态"）。判断：①实机试验次数、种子数、统计检验缺失；②只有前进，没有指令跟踪；③基线仅为"不带故障训练"的同族策略，没有与其他容错方法对比；④速度只有 0.5 m/s；⑤软锁的有效性只做了定性验证。

## 11. 写作上值得学的 2–4 点（判断）
1. **把"实机怎么安全造故障"写成独立贡献**（贡献 (1) 同时含仿真模拟与实机锁具，p.1），这是容错论文最容易被追问的点，写出来就是亮点。
2. 变体命名一目了然：BaseEnv/FailureEnv × [T]/[S] × [SS]/[JT]，读者可直接对照 Fig.4。
3. 用"最脆弱实例"做失败案例分析，并把结果回扣到关节类型（p.6）。

## 12. 核对清单（协调者抽查）
1. "we design and 3D print an external locking mechanism (Fig. 3) to directly limit the motion of the joint." — §III-A, p.3。
2. "For fair comparisons, every student policy is trained with the same number of simulation steps." — §IV-B, p.5。
3. "The result averaged over 1500 instances per terrain is shown in Table I." — §IV-D, p.5–6。
4. Table II（p.7）：BaseEnv 小腿软锁 5%，硬锁 35%；内置控制器硬锁 0%；FailureEnv 全部 100%。
5. "Due to safety concerns, currently we only conduct experiments with forward movement" — §V, p.7；arXiv v3 Comments："submitted to IEEE RA-L"（arXiv API）。
