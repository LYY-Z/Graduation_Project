# 三篇最接近工作的全文事实核对（2026-12-11）

> 性质：只记事实，不含建议。所有内容均为 **作者陈述（预印本）**，未经我方复现或核实。
> 做法：用 curl 下载 arXiv HTML 全文（https://arxiv.org/html/<id>），转为纯文本后逐段阅读；另取 arXiv abs 页（版本、备注）、AcL 的 GitHub 仓库（GitHub API 列目录 + README）、EAGLE 项目主页。三篇 HTML 均一次成功获取，未用到备用地址。
> 每条答案后附英文原句与所在章节。原文没写的标"原文未写"。我自己的推断单独标"【推断】"。

术语说明：
- **teacher / specialist（教师 / 专家策略）**：针对某一种情况单独训练的策略，用来指导最终部署的那个策略（student / generalist）。
- **蒸馏（distillation）**：让学生策略模仿教师输出（或内部特征）的训练方式。
- **镜像平均（mirror averaging）**：把输入左右镜像后再过一遍网络，把结果镜像回来，和原输出取平均，使策略严格左右对称。
- **种子（seed）**：随机数起点；不同种子重复训练，看结果是否稳定。

---

## 1. ReLimb（arXiv 2612.08960）

基本信息：*ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot*，华中科技大学 + 哈工大。v1 于 2026-12-05 提交。abs 页备注："7 pages, 5 figures. Preliminary version; the complete paper will follow in a later revision"。文末 "Note on This Version" 声明这是早期版本，完整实验、消融、实现细节以后发布。

### A. 机器人、仿真器、电机数、发表状态

| 项 | 内容 |
|---|---|
| 机器人 | 四足轮腿机器人，每腿 thigh、calf、steering、wheel 4 个关节，共 16 个电机。论文正文未写机器人型号 |
| 仿真器 | MuJoCo Warp，PPO，privileged critic，23,000 次更新 |
| 动作 | 12 个关节位置目标（PD）+ 4 个轮速目标，50 Hz |
| 状态 | arXiv 预印本，初步版本，未写投稿或录用 |

- "The wheel-legged robot has four legs, front-left (FL), front-right (FR), rear-left (RL), and rear-right (RR), each with thigh, calf, steering, and wheel joints."（III Problem Setting）
- "Training runs in MuJoCo Warp with a privileged critic [14] for 23,000 updates."（IV Method – Training）
- "...at 50 Hz, writes twelve joint-position targets for PD control and four wheel-velocity targets into fixed slots"（IV – Feedback as the bus delivers it）
- "This preprint is an early version of ReLimb."（Note on This Version）

### B. 故障/损伤定义与覆盖范围

| 类型 | 物理含义 |
|---|---|
| 截断等级 1 | 失去轮子 |
| 截断等级 2 | 失去转向模块和轮子 |
| 截断等级 3 | 再失去小腿（只剩大腿残肢） |
| 截断等级 4 | 整条腿丢失 |
| limp（软瘫） | 电机不出力，编码器仍在上报 |
| unpowered（断电） | 不出力，也不再发数据包；因 4 个电机串在同一根电源+CAN 线上，拔线会让下游全部断电 |

- "A robot can lose a leg's wheel (truncation level 1), its steering module and wheel (level 2), its calf as well (level 3, a thigh stump), or the whole leg (level 4). A motor can also go limp, producing no torque while its encoder still reports, or become unpowered, producing no torque and sending no packets."（III）
- "The four motors of a leg are chained from thigh to wheel on one power-and-CAN cable, so unplugging the cable cuts power to everything downstream."（III）
- 同时坏几个、几条腿：训练含"多条腿截断"；评估 56 个损伤类（18 个单腿 + 38 个双腿）及其镜像；另有"四个轮子全丢"等四腿同等级截断（stepping 集合）。"Training episodes mix intact bodies, damage at reset or while moving, truncations on several legs, and sensor outages."（IV – Training）；"We evaluate all 56 trained damage classes that have a distinct mirror (18 single-leg and 38 two-leg classes), together with their mirrors"（V）；"stepping: all four legs at truncation level 1, 2, or 3"（Table I 注）
- 是否覆盖任意单电机组合：原文未写完整的损伤类清单，也未说覆盖任意电机组合；损伤以"类（class）"为单位，按截断等级 / limp / unpowered 组织。56 个类的具体组成原文未列出。
- 单腿损伤只在左侧训练："Every permanent single-leg damage class is trained on the left side only (FL or RL), and no mirror class is trained."（IV – Training）

### C. 故障发生时刻

- 训练：复位时或运动中。"damage at reset or while moving"（IV – Training）。运动中的具体时刻分布原文未写。
- 评估：0 s（复位）或 5 s（运动中），每集 20 s；另报告"随机损伤时刻"对均值 J 影响 ≤0.4 点。"damage strikes at reset (0 s) or while moving (5 s)"（III – Recovery criterion）；"Yaw-rate commands, random damage times, wider randomization with sensor noise, and 0.5 m/s commands change mean J by at most 0.4 points."（V）

### D. 策略观测到的故障信息

- 观测：16 个电机的在线标志（online flags，来自电机总线），这是唯一的故障输入；外加 IMU、指令、关节状态、上一动作、efference（上次目标减缓存读数），读最近 5 帧 = 0.1 s。"Each observation frame holds ... and the sixteen online flags. The policy reads the last five frames (0.1 s)"（IV）；"with per-motor online flags as the only fault input"（Abstract）
- 真机来源：电机总线。断电/丢部件后电机包停止，策略继续收到最后一次有效读数，标志 0.2 s 后才变离线；limp 电机标志一直在线（即无故障信号）。"its motor's online flag goes offline only 0.2 s later; a limp motor's flag stays online."（IV）
- 训练中也模拟传感器掉线会丢标志："Simulated sensor outages in training also drop flags, so a dropped flag alone does not mean a part is missing."（IV）
- 网络内部还有两个线性头，用仿真真值监督，估计每条腿截断等级和每个电机是否失去力矩；部署时只看 5 帧。"The true damage state in simulation supervises these heads during training only"（IV – Exact left–right equivariance）
- 延迟/缺失敏感性实测：
  - 前小腿被切，标志离线前 0.2 s 内：384 集速度保持在指令 0.73 以上。（VI）
  - 四轮全丢时屏蔽标志：没有一集满足判据；正常运行 ≥190/192。"masking the flags leaves no episode meeting the criterion"（VI）
  - 单腿切到大腿残肢时屏蔽标志：每集仍通过。（VI）
  - 四轮全丢标志晚 2 s 上报：384 集中 377 集仍满足判据。"When the loss of all four wheels is reported 2 s late, 377 of 384 episodes still meet the criterion."（VI）
  - 评估时把保持读数换成零：前腿断电后速度谷值从指令的 0.93 降到 −0.27。（VI）
  - limp 无任何故障信号，但每集仍通过。"A limp joint ... gives no fault signal at all, yet every episode still passes."（VI）

### E. 教师 / 引导机制

| 项 | 内容 |
|---|---|
| 教师数量 | 1 个特权教师（guide），输入 = 学生输入 + 仿真状态，PPO 从零与学生同时训练 |
| 用在哪些情况 | 一组固定的"难例"（hard cases），每个难例 = 训练损伤类 × 指令方向，不含任何留出的镜像类 |
| 难例如何选 | 原文只写"fixed set of hard cases"，选取规则原文未写；评估用的 hard set 有 5 个最难引导条件（含四条大腿残肢倒退） |
| 作用方式 | 动作混合：执行动作 a = β·ā^T + (1−β)·a^S；只在难例的一半回合中用 |
| 损失 | 无模仿项；存储学生自己的采样动作和对数概率，PPO 损失不变 |
| β 调度 | 自适应：开始高，引导回合成功则降、失败则升；β 到 0 且学生在无引导测试回合也成功 → 该难例"移交"，之后学生单独跑。具体初值、步长、成功阈值原文未写 |
| 学生 vs 教师 | 原文未报告学生与教师成功率比较 |
| 对无教师情况的影响 | Table I 报告全部 448 条件的 mean J：引导版 97.3/95.2 vs β≡0 版 89.4/91.9（2 个种子）；未单独报告"非难例"子集 |

- "Privileged guidance acts on a fixed set of hard cases, each a training damage class paired with a command direction, none of them involving a held-out mirror class. In half the episodes of a guided hard case, the robot executes the blended action a=β ā^T+(1−β) a^S"（IV – Privileged guidance and hand-over）
- "Each transition stores only a^S and its log-probability, so the guide's share becomes part of the student's environment and the PPO loss stays unchanged."（同上）
- "The guidance weight β starts high, falls when guided episodes succeed, and rises when they fail. Once β reaches zero and the student also succeeds in unguided test episodes, the hard case is handed over and the student runs it alone for the rest of training."（同上）
- "The guide is a privileged teacher that adds the simulator state to the student's inputs and is trained with PPO from scratch alongside the student."（同上）
- "Our guidance changes only the executed action during training; the student's loss has no imitation term."（II – Privileged guidance）
- "The hard set holds five of the hardest guided conditions, among them backing up on four thigh stumps"（VII）
- 计划中的对照（尚未做）："Guidance: five seeds against β≡0 and distillation from the same teacher"（IX）

### F. 网络结构：对称性 / 每腿共享

- 左右对称：精确镜像平均 μ(o)=½[g(o)+R_a g(R_o o)]，R_o/R_a 为有符号置换矩阵（交换 FL↔FR、RL↔RR，取反转向角及横向、横滚、偏航量），镜像关节对共享标准差 σ。"Mirroring the input only swaps the two forward passes, so μ(R_o o)=R_a μ(o) holds exactly for any weights, and mirrored joint pairs share the standard deviation σ."（IV – Exact left–right equivariance）
- 前后不对称处理："The rear legs are translated copies of the front legs, so left–right reflection is the body's only symmetry."（III）
- 每腿共享权重模块：原文未写（g 内部是"an MLP encodes the history"+两个线性头+动作网络，未提到每腿共享）。
- 对照实验：镜像平均 vs 无对称处理 vs 镜像增广，各 3 种子、8000 更新：镜像平均两侧差 0.0 点、成功率 72.9%；无对称处理留出侧落后 20.0 点；增广差 1.7 点。（V – Mirror averaging closes the gap）

### G. 评估

- 存活/跌倒定义："An episode survives unless the body stays on the ground for 1 s continuously or 2 s in total, or tilts beyond 85°."（III）；部分实验用更严的 no-contact 规则（任何机身接触即结束）。
- 是否测"继续跟随速度指令"：是。最低机动判据 J：存活且损伤后 2–7 s 与 7–12 s 两个窗口各沿指令方向行进 D ≥ 0.25 m；travel ratio = 损伤后 2–7 s 的 D ÷ 1.5 m（0.3 m/s 指令应走的距离）。"An episode meets the minimum-mobility criterion J if it survives and travels D≥0.25 m in each of the two post-damage windows 2–7 s and 7–12 s"（III）
- 条件数：448（56 类及镜像 × 2 方向 × 2 时刻），每条件 192 集（3 个评估种子），平地。（III、V）
- 留出：单腿损伤的右侧镜像从未训练；另有 6 种只改左腿的不对称机体，其中 5 种超出训练随机化范围。"On six bodies with altered left legs, five beyond the training randomization, the class-averaged gap between the trained and held-out sides stays within 0.3% points."（Abstract）
- 训练种子：主结果 5 个（95.8 ± 1.4%）；部署策略 97.3%；引导消融 2 个种子；对照臂各 3 个。
- 基线/消融：对称处理三臂；无平均但双侧训练+引导的网络；MLP 历史 0.2/0.5/1/2 s；1 s GRU；β≡0 无引导；标志屏蔽；读数置零。未与其他已发表容错方法（如 LocoFormer）做数值对比——原文未写此类对比。
- 等算力无教师对照：β≡0 为同种子、同 23,000 次更新的无引导对照（Table I），2 个种子。"We compare training with and without privileged guidance at matched training seeds and 23,000 updates (Table I)."（VII）
- 检查点选择规则："A rule fixed before training evaluates every run at the later of its last two checkpoints ..."（IV – Training）

### H. 真机实验

- 共 22 次，均用部署策略、无真机微调，未摔倒：8 次行驶中拔线（每腿 2 次）、8 次站立时拆前轮或前小腿（每部件每侧 2 次）、1 次更早的左前拔线、1 次砂轮切左后腿（两刀）、4 次缺 2 或 4 个轮子。"All 22 hardware trials run the deployed policy, without fine-tuning on the robot ... The robot fell in none and after each damage moved forward and backward when commanded."（VIII）
- 拔线结果：拔线后 0.5–3 s 中位速度为指令的 0.88–1.14 倍。（VI – Unplugged while driving）
- 留出右腿损伤真机也测了："including held-out right-leg damage"（Abstract）

### I. 局限与未来工作

- 计划的四项测试：(i) GRU/Transformer 1 s、5 s 历史 5 种子；(ii) 加大不对称直到两侧差超过 1 点，加左右成对真机试验；(iii) 引导 5 种子 vs β≡0 vs 同一教师蒸馏，加辅助头消融；(iv) 用置零读数+即时标志训练，在真实总线特征上测 0–2 s 标志延迟。（IX Conclusion）
- 自述适用范围："a known robot whose motor bus reports which motors have gone silent"（I）
- 明确的"局限"段落：原文未写（只有上面的计划测试和"初步版本"说明）。

### J. 代码

- 原文未写代码地址；abs 页也无代码链接。

---

## 2. AcL（arXiv 2503.21401）

基本信息：*AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control*，新加坡国立大学。v1 2025-03-27，v2 2025-03-28（读的是 v2）。

### A. 机器人、仿真器、电机数、发表状态

| 项 | 内容 |
|---|---|
| 机器人 | Unitree Go2，12 个关节 |
| 仿真器 | Isaac Gym 训练（PPO），教师另在 Gazebo 评估 |
| 状态 | arXiv 预印本；摘要称"code will be made available after the paper is accepted"，原文未写投稿/录用处 |

- "We adopt Isaac Gym[15] as the simulation platform for the RL training ... The learned policies are tested and deployed on a Unitree Go2 quadruped robot."（IV-A）
- "p_DoF ∈ R^12 is the position of each joint"（III-C）

### B. 故障定义与覆盖范围

- 物理含义：受影响关节输出力矩被置零（失去力矩，自由摆动），仿真与真机都这么做。"To simulate torque-losing faults, the motor output torque of the affected joints is manually set to zero in both simulation and real-world experiments."（IV-A）
- 数量：最多 4 个故障关节，分布在 1 或 2 条腿。"enables quadrupeds to walk with up to four faulty joints across one or two legs"（Abstract）
- 情况总数：11 个情况（Fig. 3 "all 11 cases"），图 3 子图分为正常、单腿故障、双腿故障。"Fig. 3: Quadruped with teacher policies deployed in Gazebo for all 11 cases."（III-A）
- 每腿：一或两个关节故障共 6 种。"For each leg, with one or two faulty joints, there are six possible fault scenarios."（Fig. 4 图注）
- 故障标签是"四位二进制码"。"Fault types are identified and encoded into a four-digit binary label"（I）
- 【推断】11 = 1 正常 + 4 单腿 + 6 双腿（GitHub README 中教师 Gazebo 动图：正常 1 个、单腿 4 个、双腿 6 个，与此吻合），且 4 位标签很可能是"每条腿是否故障"；即教师按"哪几条腿坏"划分，而非按具体关节组合。原文没有明确写出这一对应关系，也没有列出 11 个情况的完整清单。
- 是否覆盖任意单电机组合：原文未写完整清单。原文只说每腿 6 种单/双关节情形、最多 4 个关节、1–2 条腿；3 条及以上腿故障未涉及。
- 学生可处理教师未覆盖情况的说法（无数据）："...even if the teacher policies did not explicitly cover those situations."（I）

### C. 故障发生时刻

- 训练：每 300 仿真步随机更换故障关节，同时切换对应教师；时间步不作为输入。"fault joints are randomly changed every 300 simulation steps, and the corresponding teacher policy is simultaneously switched to provide style rewards."（IV-A）
- 教师训练：从静态姿态、固定故障关节开始。"teacher policies are trained without considering smooth transitions between different gaits, as they are initialized from static poses with fixed fault joints."（III-D）
- 评估（图 4、图 6）：第 300 步引入故障，第 600 步解除。"Faults are introduced at step 300 and removed at step 600."（Fig. 4 图注）
- 故障可解除（恢复正常步态）也是训练/评估内容。（I、IV-B）

### D. 策略观测到的故障信息

- 部署时策略只看本体感受（角速度、重力、12 关节位置、12 关节速度）+ 指令 + 上一动作，10 帧历史；不直接给故障标志。"The observation space ... only consist of the proprioceptive observations of the quadruped"（III-C）；Table I：输入序列长度 S = 10。
- 故障识别：编码器（RNN）从历史估计 4 位故障标签，与观测拼接后进解码器。编码器用教师采集的数据监督预训练，再在线联合训练时以真实故障类型监督。"We pre-train the encoder using supervised learning to map observations to manually assigned fault case labels."（III-B）
- 解码器预训练时用真值标签："the ground truth fault case label (a four-digit binary code ...) is concatenated with the original observation input"（III-B）
- 检测延迟：原文未写数值；只有图 4 风格奖励曲线定性说明"promptly"。
- 对延迟/缺失信号的敏感性：只有"去掉编码器"消融（定性："cannot identify different fault cases, which leads to a failure"，IV-C3）；无定量延迟测试——原文未写。

### E. 教师机制

| 项 | 内容 |
|---|---|
| 教师数量 | 每个故障情况一个教师，共 11 个情况（含正常）【教师数 = 11 为推断，原文写 "multiple teacher policies, each corresponding to a different fault condition"，图 3 为 "teacher policies ... for all 11 cases"】 |
| 教师训练 | 各自 PPO，三层 MLP，每种情况单独设计奖励类型与权重（惩罚故障腿触地、鼓励故障腿抬起、基座高度、健康腿触地），独立微调 |
| 如何选教师 | 覆盖全部情况（非只选难例）；当前故障情况对应的教师提供参考动作 |
| 作用方式 | 奖励项（style reward），不是模仿损失、也不混合动作：r_scale = exp(−‖a−a*‖)，r_direction = exp(a·a*/(‖a‖‖a*‖))；总奖励 r = c1·r_scale + c2·r_direction + c3·r_regularization |
| 系数 | c1 = 100，c2 = 5（附录表 I），c3 原文未写；常数，未写衰减 |
| 用于哪些样本 | 所有训练步，用当前故障情况对应教师 |
| 学生 vs 教师 | 无定量比较；结论称学生"achieves optimal performance"但无数字 |
| 无教师情况效果 | 原文未测量（只有定性一句"even if the teacher policies did not explicitly cover those situations"） |

- "We train multiple teacher policies, each corresponding to a different fault condition, and subsequently distill them into a single student policy with an encoder-decoder architecture."（Abstract）
- "the teacher policies provide reference actions that are used to generate style rewards, shaping a portion of the reinforcement learning objective."（III-A）
- "The reference actions for both style rewards are dynamically generated by the corresponding teacher policy. When the fault case changes, the appropriate teacher policy is selected to provide new reference actions."（III-D）
- "r = c1 r_scale + c2 r_direction + c3 r_regularization, ... c_i, i=1,2,3 are weighting hyperparameters."（III-D 式 5）
- "Reward scale c1 100; Reward scale c2 5"（Appendix A Table I）

### F. 网络结构：对称性 / 每腿共享

- 学生：编码器 RNN（[512,512,512]，输入 [1,10,45]，输出 4 维）+ 解码器 MLP（[512,256,128]，输入 49 维）。（Appendix A Table I）
- 左右对称、镜像平均/增广、等变网络、每腿共享模块：原文均未写。

### G. 评估

- 定量指标：原文正文未给出成功率、跌倒率或速度跟踪误差数值。结果以图示为主：图 4 风格奖励随时间变化、图 6 角速度与线速度曲线（"stable evolution"）、图 7 消融（图片，HTML 中无数值文本，我未能读出数值）。
- 是否测"继续跟随速度指令"：原文未写定量指标。
- 测试条件数、随机种子数、留出（从未训练）故障情况：原文未写。
- 基线：未与其他已发表方法对比——原文未写任何外部基线。
- 消融（3 项，"all other training settings were kept identical"）：去掉风格奖励（换成教师奖励）→ 步态与教师不像、"not feasible to transfer"；去掉正则奖励 → 故障开启时学不会运动；去掉编码器 → 识别不出故障、失败。（IV-C）
- 等算力无教师对照：IV-C1 "w/o style rewards" 用相同检查点和相同设置，奖励换成教师训练用的奖励，可视为无教师对照；结果只有定性描述与图 7。"The policy is trained without the style rewards using the same checkpoint as the AcL."（IV-C1）

### H. 真机实验

- Unitree Go2，单关节和双关节故障；故障通过软件把力矩置零引入。"We validate AcL on a real Go2 quadruped robot under single- and double-joint faults"（Abstract）
- 展示：正常↔跛行步态切换、不同跛行步态之间切换、不平地面、恢复正常步态、抗踢推、背 1.1 kg 未固定包裹（README）。（IV-B、Fig. 1）
- 试验次数、成功率：原文未写。

### I. 局限与未来工作

- 自述扩展方向：可通过 "recovery training" 加入爬楼梯、斜坡、踏石等教师；教师可为任何位置控制下的控制器（含模型控制器）。（V Conclusions）
- 明确局限：论文正文未写。README 提醒冰雪等极滑表面未评估。

### J. 代码

- 摘要："Videos on https://github.com/ACT-legmotion/ACL-ActionLearner and code will be made available after the paper is accepted in this repository."（Abstract）
- 仓库实际内容（2026-12-11 用 GitHub API 查看）：只有 `README.md` 和 `video&pics` 文件夹（框架图、GIF 视频），无代码；最后推送 2025-03-11。README 的 TODO："After acceptance we will release all the following code!"（教师配置、编码器/解码器预训练代码、基于 legged_gym/rsl_rl 的训练代码、检查点、基于 rl_sar 的 sim2real）。

---

## 3. EAGLE（arXiv 2602.02960）

基本信息：*Embodiment-Aware Generalist Specialist Distillation for Unified Humanoid Whole-Body Control*，上海交大 + 上海 AI Lab。v1 2026-02-03，v2 2026-02-27（读的是 v2）。注意：EAGLE 不是容错/故障论文，而是"跨机器人本体"的通用-专家蒸馏；B、C、D、H 中的故障问题对其不适用。

### A. 机器人、仿真器、电机数、发表状态

| 项 | 内容 |
|---|---|
| 机器人 | 仿真 5 种人形：Unitree H1（19 DoF）、G1（29）、Booster T1（23）、Fourier N1（23）、PNDbotics Adam（25）；真机 4 种（H1、G1、T1、N1） |
| 动作空间 | 统一到 32 维（零填充 + 固定索引映射） |
| 仿真器 | Isaac Gym，4096 并行环境，各机器人等概率采样 |
| 状态 | arXiv 预印本（abs 页无录用备注）；项目主页 eagle-wbc.github.io 标注 "ICRA 2026"（项目主页陈述，非 arXiv 论文正文） |

- "we test on five humanoid models: Unitree H1, Unitree G1, Booster T1, Fourier N1, and PNDbotics Adam, whose DoFs are 19, 29, 23, 23, 25, respectively. The simulation training is done in Isaac Gym [39] with 4096 parallel environments"（V Experiments – Experiment Setup）
- "we choose a unified action length D_a=32"（IV-B）

### B. 故障定义

- 不适用：论文无执行器故障/损伤内容。"不同机器人"取代了"不同故障"的位置。

### C. 故障发生时刻

- 不适用。

### D. 策略观测

- 无故障观测。相关的是"本体感知观测"o_ea（躯干和双脚的质量、质心、惯量，m=3 × 10 维），作为 critic 的特权信息，并要求 actor 估计它。"we additionally provide embodiment-aware observation o_ea ∈ R^{m×10} as privileged information for the critic and task the actor to estimate it."（IV-A2）
- actor 输入：5 帧本体感受 + 步态时钟 sin(2πφ) + 5 维指令（vx, vy, ω, 高度, 俯仰）。（IV-A）

### E. 专家（specialist）机制

| 项 | 内容 |
|---|---|
| 专家数量 | 每轮 N 个，每个机器人一个（N = 5） |
| 专家来源 | 从当前通才（generalist）复制权重，在自己的机器人上单独微调 |
| 如何选 | 所有机器人都有专家，不按差距挑选 |
| 作用方式 | DAgger 式：用通才 π_g 采集轨迹，再用对应专家重新标注动作；损失 L = L_PPO + α·L_a + β·L_e，其中 L_a 为动作均方差，L_e 为 actor 隐藏特征均方差（表征对齐） |
| 系数 | α = 0.02，β = 1，**常数** |
| 轮次 | 循环直到通才收敛（"EAGLE" = 1 轮；"EAGLE w/ ID" = 迭代至收敛）；每轮蒸馏 T 个 epoch，T 原文未给数值；轮数原文未给具体数字 |
| 对比的衰减方案 | 基线 Kickstarting 用指数衰减系数 β_t = α·exp(−λt)；EAGLE 本身不衰减 |
| 学生 vs 专家 | H1 上：EAGLE 通才 ≈ 单机 PPO，EAGLE 专家优于单机 PPO（表 IV）；每轮后专家和通才误差都下降（图 3） |
| 无专家情况 | 不适用；论文说明没有在未见本体上系统评估 |

- "Copy the current generalist to N robot-specific specialists {π_si} and fine-tune each on its own robot only."（IV-D）
- "Collect trajectories of different robots by running the π_g. Then relabel actions proposed by the corresponding specialists, and distill π_g with it."（IV-D）
- "L = L_PPO + α·L_a + β·L_e, where α=0.02 and β=1 are constant coefficients."（IV-D 式 9）
- "since the generalist and specialist share the same model architectures, our framework introduces an additional representation-level alignment loss"（IV-D）
- "Kickstarting [36]: ... β_t = α exp(−λt) decays exponentially."（V – Comparison Method）
- "after each distillation cycle, both the specialists ... and the generalists improve in most cases."（V-B）

### F. 网络结构：对称性 / 共享

- 跨机器人共享同一网络，靠零填充和置换矩阵把各机器人关节映射到固定全局索引（如 Right-Hip-Pitch → 0，Left-Hip-Pitch → 1）。（IV-B 式 4、5）
- 左右对称（镜像平均/增广/等变）、每腿共享模块：原文未写。

### G. 评估

- 指标：每个指令维度的平均跟踪误差 E_d = E[|ĉ_t^d − c_t^d|]，d ∈ {vx, vy, ω, h, p}；每项在 2048 环境 × 1000 步上平均。（V-A 式 10、表 II 图注）
- 跌倒/成功率：原文未写此类指标。
- "继续跟随速度指令"：以 vx/vy/ω 跟踪误差衡量。
- 测试条件：5 种机器人 × 5 个误差；指令范围见表 III。
- 留出本体：无。"In this work, we do not exhaustively evaluate on unseen humanoid embodiments at test time."（VI Discussion）
- 种子数：原文未写。
- 基线：PPO（全机器人联合）、PPO w/o EO、COMPASS（复现）、Kickstarting；"We also use the same model architecture and reward functions for fair comparison."（V）
- 结果要点：单轮 EAGLE 对 Kickstarting 在 80% 的机器人-指标对上占优；Kickstarting 在 T1 上 E_vx = 0.761；迭代版在多数任务指令上误差更低，少数行为指令略升。（V-A、V-B）
- 等算力对照：原文未写是否等算力。

### H. 真机实验

- 4 种人形零样本部署（H1、G1、T1、N1），用 UniCon 统一控制接口，执行行走、前倾、下蹲；无故障实验；试验次数与成功率原文未写。（V-D）

### I. 局限与未来工作

- "we do not exhaustively evaluate on unseen humanoid embodiments at test time. A promising direction is to combine our distillation framework with explicit URDF randomization or morphology randomization during training"（VI）
- "our embodiment-aware observation is still coarse; future work could enrich it with finer-grained morphology descriptors such as limb lengths, joint topology, and kinematic tree structure"（VI）

### J. 代码

- 论文正文未写代码地址。arXiv abs 页链接项目主页 https://eagle-wbc.github.io/ ；主页上有论文 PDF、arXiv、视频、Twitter 链接，未见代码仓库链接（2026-12-11 查看）。

---

## 4. 读取情况说明

| 论文 | 已读 | 未能读到 / 注意 |
|---|---|---|
| ReLimb 2612.08960 v1 | arXiv HTML 全文（摘要至结论、表 I、参考文献）、abs 页 | 图 1–5 为图片，只读了图注；作者声明这是初步版本，完整实验、实现细节（如 β 的具体更新数值、难例选择规则、56 类清单、网络尺寸）未发布 |
| AcL 2503.21401 v2 | arXiv HTML 全文（含附录表 I、II）、abs 页、GitHub 仓库目录与 README | 图 3、4、5、6、7 为图片，只读了图注；图 5（教师奖励权重）和图 7（消融结果）中的数值无法从 HTML 读出；未下载 PDF 核对图中数字 |
| EAGLE 2602.02960 v2 | arXiv HTML 全文（表 I–IV、算法 1、讨论）、abs 页、项目主页 | 图 3 曲线（每轮误差）、图 4–6 为图片，只读图注；迭代轮数、每轮 epoch 数 T、专家微调步数原文未给 |

所有 HTML 页面均直接获取成功，未需要备用 URL（abs/pdf/export/ar5iv）。
