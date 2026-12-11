# 文献事实汇编：离散上下文如何塑造策略行为 / 真机故障信息 / 故障瞬间的训练（2026-12-11）

> 性质：只收集事实，不给推荐。所有数字均摘自论文原文或摘要，未复现。
> "阅读深度"含义：**全文** = 通过 arXiv HTML/ar5iv 读取了方法与结果章节（由网页抓取工具提取，非逐字精读）；**摘要** = 只读了 arXiv 摘要页；**片段** = 只见到搜索结果摘录，未打开论文。
> 名词：
> - **上下文（context）**：告诉策略"现在是哪种情况"的额外输入，例如哪个电机坏了、哪个任务、哪种身体。
> - **拼接（concatenation）**：把上下文向量直接接在观测向量后面，作为普通输入。
> - **FiLM（特征级线性调制）**：由上下文算出一组缩放 γ 和平移 β，对网络中间层特征做 γ·h+β。
> - **超网络（hypernetwork）**：一个网络以上下文为输入，**输出**另一个（策略）网络的权重。
> - **乘性交互（multiplicative interaction）**：上下文与状态以相乘方式结合（门控、FiLM、超网络都属于此类）。
> - **混合专家（MoE）/软模块化**：多个子网络，由路由/门控按上下文选择或加权组合。
> - **逐肢共享模块策略**：每条腿/每个关节用同一份小网络（或每个关节一个 token），通过图/注意力交换信息。
> - **等变（equivariant）**：输入做镜像变换时，输出按对应方式变换；"硬等变"=网络结构保证，"增广"=用镜像数据训练，"损失"=加镜像一致性惩罚。
> - **非对称 actor-critic**：critic（价值网络）训练时可看特权信息（如真实故障向量），actor（部署的策略）只看真机能得到的观测。
> - **教师-学生**：先用特权信息训练教师，再让只看历史观测的学生模仿/回归教师的潜变量。

---

## 问题 A：结构——让离散上下文真正改变行为

### A1. 直接拼接 vs FiLM vs 超网络（通用证据）

| # | 论文 | 领域 | 比较对象 | 定量结果 | 深度 |
|---|---|---|---|---|---|
| 1 | Rezaei-Shoshtari, Morissette, Hogan, Dudek, Meger, *Hypernetworks for Zero-shot Transfer in RL* (HyperZero), AAAI 2023. [arXiv 2211.15457](https://arxiv.org/abs/2211.15457)，代码 [github](https://www.github.com/SAIC-MONTREAL/hyperzero) | DMC cheetah/walker/finger；奖励参数（目标速度）与动力学参数（躯干长度、手指长度）变化；85%/15% 任务划分，5 种子 | 超网络生成策略 vs 上下文条件策略（拼接，+UVFA/TD）、条件 MAML、PEARL | 文中称"在所有环境和迁移设定中显著优于基线"、零样本"接近完整性能"；**正文无数字，结果只在图 3–5、7**。作者把优势归因于"生成策略"而非"以上下文条件化动作预测"。消融：同时生成价值函数+TD 损失有小幅增益 | 全文（ar5iv） |
| 2 | Bauersfeld, Kaufmann, Scaramuzza, *User-Conditioned Neural Control Policies for Mobile Robotics*, ICRA 2023. [arXiv 2211.12181](https://arxiv.org/abs/2211.12181) | 四旋翼最短时间穿门，条件=最大推力/视向 | FiLM vs 多头网络 vs 朴素拼接 | 摘要称 FiLM 在性能与鲁棒性上优于多头与拼接；FiLM 单策略比"每个推重比单独训练的策略"慢 <0.6%（仿真）/2%（真机）；最高 60 km/h、4.5 g | 片段+摘要 |
| 3 | Jayakumar et al., *Multiplicative Interactions and Where to Find Them*, ICLR 2020. [OpenReview PDF (gwern 镜像)](https://gwern.net/docs/www/openreview.net/bedd2fc3533091dd885be551546da207c54f2700.pdf) | 理论+大规模 RL+序列建模 | 拼接 MLP vs 乘性层 | 论证门控/注意力/超网络/FiLM 都是乘性交互的特例，乘性层严格扩大可表示函数类；建议"融合多路信息或需要条件计算时"使用乘性操作 | 片段 |
| 4 | Benad, Banerjee, Röder, Ay, Butz, Eppe, *Dynamics-Aligned Shared Hypernetworks for Contextual RL under Discontinuous Shifts* (DMA*-SH), arXiv 2602.06550, 2026 | 自建"执行器反转基准"（执行器反转、执行器置换等**不连续**动力学变化） | 共享超网络（只用动力学预测训练，生成动力学模型/策略/Q 共享的适配器权重） vs 域随机化 vs "标准上下文感知基线" | 未见任务零样本：比域随机化高 58.1%，比上下文感知基线高 11.5%（平均；摘要未说明相对/绝对）。摘要页未提 FiLM/拼接具体对比 | 摘要 |
| 5 | Xiong et al., *Distilling Morphology-Conditioned Hypernetworks for Efficient Universal Morphology Control* (HyperDistill), ICML 2024. [arXiv 2402.06570](https://arxiv.org/abs/2402.06570) | UNIMAL 数百种形态 | 形态条件超网络生成小 MLP + 从 Transformer 教师蒸馏 vs Transformer 教师 | 训练/未见形态上与教师持平，推理模型与计算显著更小。2025-12 的后续工作（arXiv 2512.09796）称把 Transformer 压成 MLP 会损害对未见形态的泛化、结构灵活性受限 | 片段 |
| 6 | Benjamins et al., *Contextualize Me – The Case for Context in RL* (CARL), TMLR 2023. [arXiv 2202.04500](https://arxiv.org/abs/2202.04500) | 经典控制/物理参数上下文 | 有上下文 vs 无上下文；朴素把上下文放进观测 | 摘要：有上下文信息的智能体学得更好，但"朴素地把上下文加进观测并不可靠"；建议把表示学习与策略学习解耦 | 片段 |
| 7 | 其它 FiLM vs 拼接零散证据（均为搜索摘录，未核对原文）：人形适应论文 arXiv 2508.12252 中 FiLM ≈316 回报 vs 拼接 ≈210；SAINT（arXiv 2505.12109）FiLM 在 CityFlow 更好、在 CoNE 各方式相当；游戏 NPC 论文 arXiv 2605.23652 中拼接与 FiLM 相当、对未见类别泛化更好；目标条件 RL 研究 arXiv 2609.39901 指出 FiLM 参数量（1.47M）约为拼接（676k）两倍，存在容量混杂 | 各异 | — | 见左 | 片段 |

### A2. 软模块化 / 混合专家（多任务 RL）

| # | 论文 | 领域 | 比较 | 定量结果 | 深度 |
|---|---|---|---|---|---|
| 8 | Yang, Xu, Wu, Wang, *Multi-Task RL with Soft Modularization*, NeurIPS 2020. [arXiv 2003.13661](https://arxiv.org/abs/2003.13661) | Meta-World MT10/MT50 | 软路由 vs MT-SAC（任务 one-hot 拼接）、多头 SAC、Mix-Expert、硬路由 | 成功率 MT10-Fixed：MT-SAC 44.0%，多头 85.0%，Mix-Expert 42.8%，硬路由 20.8%，本文 87.0%；MT50-Fixed：MT-SAC 31.4%，多头 35.5%，本文 59.5–60.0%（领先最佳基线约 24 点）。去掉路由网络的观测输入或平衡训练"成功率大幅下降" | 全文（结果节） |
| 9 | Hendawy, Peters, D'Eramo, *Multi-Task RL with Mixture of Orthogonal Experts* (MOORE), ICLR 2024. [arXiv 2311.11385](https://arxiv.org/abs/2311.11385) | MiniGrid、MetaWorld | 专家表示经 Gram-Schmidt 正交化，再按任务 ID 选取 vs CARE 等 | 报告在 MT10-rand / MT50-rand 上达到新 SOTA（具体数未读） | 片段 |
| 10 | Turrisi, Pali, Oneto, Semini, *Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion*, arXiv 2606.25965, 2026 | Unitree Go2，IsaacLab；4 种故障条件（无故障、LF、LH、LH+RH） | 每种故障一个专家、由故障诊断网络输出 **one-hot 直接选专家**（无学习门控） vs 同规模单体 PPO 策略 | 正文无数字（小提琴图，8192 机器人）：MoE 在四种条件下均更高，无故障时相当，LH+RH 差距最大；**小 MoE（3×32）≈ 大单体（3×128）**。诊断网络用与状态估计相同的观测历史，交叉熵训练；诊断精度、延迟、误诊影响**未报告**。真机仅定性（运行中切换故障条件） | 全文（HTML） |

### A3. 逐肢共享模块策略与"缺失/失效肢体"的表示

| # | 论文 | 领域 | 比较 / 失效表示 | 定量结果 | 深度 |
|---|---|---|---|---|---|
| 11 | Wang, Liao, Ba, Fidler, *NerveNet*, ICLR 2018. [项目页](https://www.cs.toronto.edu/~tingwuwang/nervenet.html) | MuJoCo 多足 | GNN 沿身体结构传消息 vs MLP/TreeNet；"残疾迁移"：在完整体训练、部署到部分部件失效体，**失效部件的输入置零** | 称零样本迁移显著优于其他模型（具体数未取到） | 片段 |
| 12 | Huang, Mordatch, Pathak, *One Policy to Control Them All: Shared Modular Policies* (SMP), ICML 2020. [arXiv 2007.04976](https://arxiv.org/abs/2007.04976) | 平面多形态（hopper/四足/双足） | 每个执行器复用同一模块，消息传递 | 单策略同时控制多形态、性能接近逐形态专家，可泛化到未见变体（具体表格未读） | 片段 |
| 13 | Gupta, Fan, Ganguli, Fei-Fei, *MetaMorph*, ICLR 2022. [arXiv 2203.11931](https://arxiv.org/abs/2203.11931) | UNIMAL 形态 | 每肢一 token 的 Transformer，形态作为条件模态 | 零样本泛化到未见形态与动力学/运动学变化；二手摘要称迁移样本效率 2–3 倍 | 片段 |
| 14 | Sferrazza, Huang, Liu, Lee, Abbeel, *Body Transformer* (BoT), CoRL 2024 (PMLR 270). [arXiv 2408.06316](https://arxiv.org/abs/2408.06316) | MoCapAct 模仿；Isaac Gym 人形/A1 RL；A1 真机 | 每个身体部件一个节点/token，注意力**掩码=身体图邻接**（BoT-Hard 全掩码，BoT-Mix 掩码层与全注意力层交替）vs MLP、普通 Transformer | MoCapAct 验证集回报：MLP 0.534，Transformer 0.576，BoT-Hard 0.650；RL 中 BoT-Mix 在 Humanoid-Mod/Board/Hill、A1-Walk 上样本效率与最终性能均优于 MLP 和 Transformer；BoT-Hard 在 Board/Hill 上不如 Transformer；逐节点 tokenizer 优于共享 tokenizer；A1 真机 5/5 成功。**论文本身不研究失效节点** | 全文（HTML 结果节） |
| 15 | Bohlinger et al., *One Policy to Run Them All* (URMA), CoRL 2024. [arXiv 2409.06366](https://arxiv.org/abs/2409.06366) | 16 种具身（四足/六足/双足/人形） | 关节级/足级观测分别经注意力编码器聚合，处理不同关节数 | 单策略控制 16 种具身，零样本部署到 2 个已知+1 个未见真机四足 | 片段 |
| 16 | Ai, Dai, Bohlinger et al., *Towards Embodiment Scaling Laws in Robot Locomotion*, CoRL 2025. [arXiv 2505.05753](https://arxiv.org/abs/2505.05753) | ~1000 个程序生成具身 | 增加训练具身数量 vs 增加固定具身上的数据 | 训练具身越多、未见具身性能越好；用 817 个具身训练的 URMA 零样本迁移到 Go2 与 H1 真机 | 片段 |
| 17 | Qiu, Lin, Wang, Li, Qi, Yang, *UMC: Unified Malfunction Controller*, arXiv 2502.03035, 2025 | A1、Solo8、H1、G1（IsaacGym） | **失效表示三件套**：(i) 失效关节观测置零；(ii) 拼接一个 3 维 {−1,1} 标志序列（检测到故障时由全 −1 翻为全 1，用 3 位防单点错误）；(iii) Transformer 注意力掩码中失效关节项设为 −∞。MLP 版只有置零。critic 无掩码。基线：无掩码 Transformer/MLP、BodyTransformer、MT-FTC | 1 单位距离到达率 / 摔倒率：A1：Trf-NM 81%/7%，BodyTrf 84%/10%，MLP-UMC 93%/4%，Trf-UMC 97%/2%；G1：Trf-NM 44%/56%，BodyTrf 52%/48%，Trf-UMC 91%/9%；H1：Trf-NM 57%/43%，Trf-UMC 95%/5%；Solo8 vs MT-FTC：73% vs 39%，摔倒 12% vs 46%。**检测模块的算法、延迟、精度未描述**；"不可检测损伤"不给掩码 | 全文（HTML） |
| 18 | You, Shamsi, Wang, Allen-Blanchette, *Higher-Order Morphology Priors for Quadruped RL Under Actuator Degradation*, IROS 2026 BLPC Workshop. [arXiv 2610.10934](https://arxiv.org/abs/2610.10934) | Go1，执行器退化 | Go1 表示为胞腔复形（肢/体二阶胞腔），Hodge 消息传递 vs 普通图策略等 | 摘要：节点-边-面 Hodge actor 在**未见**退化上回报最高、存活更高、速度误差更低（无数字） | 摘要 |

### A4. 对称等变（腿足）

| # | 论文 | 领域 | 比较 | 定量结果 | 深度 |
|---|---|---|---|---|---|
| 19 | Su, Huang et al., *Leveraging Symmetry in RL-based Legged Locomotion Control*, IROS 2024（arXiv v3 页未写会议名，Berkeley 实验室页标 IROS2024）. [arXiv 2403.17320](https://arxiv.org/abs/2403.17320) | CyberDog2、Go1：推门、带球、双足站立转向、双足坡道 | PPO vs PPOaug（镜像数据增广）vs PPOeqic（硬等变 actor + 不变 critic，EMLP） | 推门（单侧训练）成功率：PPO 43.4%，aug 54.4±32.6%，eqic 65.7±23.2%；双侧训练：PPO 61.2%，aug 50.2±36.5%，eqic 59.9±17.4%；对称指数（越低越对称）单侧：PPO 200.0，aug 3.02，eqic 0.98；坡道 eqic 跟踪精度比 aug 高 20%；真机：eqic 只用右开门训练可开左右门，aug 站立转向 9/10。**缺点**：双足行走中 eqic 对分布偏移与机器人自身不对称更脆弱；等变策略在"中性状态"（对称点）困难，需加步态相位信号；eqic 训练均值稳定性不如 aug；需逐任务调参 | 全文（HTML） |
| 20 | Mittal, Rudin, Klemm, Allshire, Hutter, *Symmetry Considerations for Learning Task Symmetric Robot Policies*, ICRA 2024. [arXiv 2403.04359](https://arxiv.org/abs/2403.04359) | 四足爬箱、灵巧操作等 | 数据增广 vs 镜像损失 | 摘要：朴素增广效果差，提出稳定的在策略增广更新规则；结论是增广最有效（与早期偏好镜像损失的工作相反），收敛更快、行为更好（数字未读） | 片段 |
| 21 | MS-PPO, arXiv 2512.00727, 2025 | 多款四足 | 形态对称等变 GNN actor + 不变 critic | 摘要：训练稳定性、对称泛化、样本效率提升（数字未读） | 片段 |

### A5. 带特权上下文的 critic / 非对称 actor-critic

| # | 论文 | 要点 | 深度 |
|---|---|---|---|
| 22 | Nahrendra, Yu, Myung, *DreamWaQ*, ICRA 2023. [arXiv 2301.10602](https://arxiv.org/abs/2301.10602) | actor 只看时间历史部分观测，critic 看完整状态；A1 真机零样本过楼梯/野外 | 片段 |
| 23 | Gravina, Rossini, Rizzardo, Laurenzi, Tsagarakis, *Learning Fault-Tolerant Locomotion with Adaptive Gait Timing*, IROS 2026. [arXiv 2608.07328](https://arxiv.org/abs/2608.07328) | 执行器断电故障；非对称 actor-critic（critic 看特权信息）+ 潜变量对齐损失让 actor 从本体观测重建对应潜变量；动作空间含可学习步频；68 kg 四足真机平地验证。摘要无数字 | 摘要 |
| — | 通用权衡（来自搜索摘录，二手）：教师-学生蒸馏会继承教师的次优与分布失配；非对称 AC 在特权/非特权观测差距大时 actor 难以仅靠奖励学会复杂行为 | 片段 |

---

## 问题 B：真机上的故障信息

### B1. 常见四足低层接口文档对每个电机报告什么

- **Unitree Go2/B2（unitree_go 消息）**：官方 `unitree_ros2` 仓库中 [`MotorState.msg`](https://raw.githubusercontent.com/unitreerobotics/unitree_ros2/master/cyclonedds_ws/src/unitree/unitree_go/msg/MotorState.msg) 字段为：`uint8 mode`、`float32 q, dq, ddq, tau_est`、`float32 q_raw, dq_raw, ddq_raw`、`int8 temperature`、`uint32 lost`、`uint32[2] reserve`。仓库 [README](https://github.com/unitreerobotics/unitree_ros2) 对 `mode` 注释为"0x01 for control"，对 `tau_est` 注释为"Estimated torque"；**`temperature` 与 `lost` 无任何说明**（单位、含义、何时置位均未写）；LowState 中 `MotorState[20] motor_state`，话题 `lf/lowstate` 或 `lowstate`。README 指向官方文档 [support.unitree.com/home/en/developer/Basic_services](https://support.unitree.com/home/en/developer/Basic_services)，**该页为 JS 渲染，本次无法抓取正文，未能核对官方对 `lost`/错误位的定义**。
- **Unitree G1/H1 等（unitree_hg 消息）**：[`MotorState.msg`](https://raw.githubusercontent.com/unitreerobotics/unitree_ros2/master/cyclonedds_ws/src/unitree/unitree_hg/msg/MotorState.msg) 含 `mode`、`q, dq, ddq`、`tau_est`、`int16[2] temperature`、`float32 vol`、`uint32[2] sensor`、`uint32 motorstate`、`uint32[4] reserve`。第三方镜像的 G1 文档称温度为"表面与绕组"两个值；`motorstate` 位的含义本次未找到官方说明。
- 未找到：Unitree 公开文档中关于 `tau_est` 如何计算（是否由电流换算）、精度、以及"电机输出力矩为零但通信正常"时会不会置任何错误位的说明。**因此"驱动器错误标志能否发现力矩丧失"在公开文档层面无法确认。**

### B2. 检测方法与检测延迟

| # | 论文 | 检测方式 | 报告的延迟/精度 | 深度 |
|---|---|---|---|---|
| 24 | Kumar, Fu, Pathak, Malik, *RMA*, RSS 2021. [arXiv 2107.04034](https://arxiv.org/abs/2107.04034) | 50 步（0.5 s）状态-动作历史 → 外参潜变量，10 Hz；基策略 100 Hz | 适应"<1 s"；滑油面 90% 成功；运行中抛上 5 kg 负载，潜变量第 2、7 维跳变并保持。仿真成功率 RMA 73.5%，无适应 52.1%，鲁棒 DR 62.4%，专家 76.2% | 全文（ar5iv） |
| 25 | Li, Ai, Bohlinger, Peters, Su, Christensen, *Rapid Embodiment Adaptation for Quadrupedal Locomotion*, arXiv 2608.01506, 2026 | 短交互历史推断硬件参数（关节限位/躯干质量），策略以推断值为条件 | 摘要："半秒内识别物理变化"；Go2 真机整条腿锁死+5 kg 负载保持稳定；非自适应方法在严重情况下失败（摘要无数字） | 摘要（搜索摘录另称含"瞬时加 5 kg"测试，未核对） |
| 26 | Lee, Baek, Cha, Park, *TOLEBI*, arXiv 2602.05596, 2026 | 单层 GRU（128）从本体观测在线估计 13 维关节状态（总健康+12 关节 sigmoid，>0.7 判坏），BCE 训练，不区分锁死/断电；估计值进入状态并写入历史 | 精度、延迟**未报告**。仿真成功率：锁死 基线 8.3% → 全方法 81.3%；断电 22.3% → 52.7%；健康 98.9% → 96.2%。去掉关节状态观测后速度 RMSE 0.083→0.180 | 全文（HTML） |
| 27 | Lee, Nahrendra et al. (KAIST), *DreamFLEX*, arXiv 2502.05817, 2025 | FEMNet：6 帧观测历史 → 速度、关节故障向量（BCE）、潜变量；故障向量经 **FiLM 式调制** z̃=γ1·z+γ2 | 无数值延迟；Gazebo 图显示故障后对应关节故障分量上升。跟踪误差：Kim et al. 0.371，FT-Net 0.285，无故障向量 0.281，无调制（故障向量直接输入）0.243，**完整（调制）0.179** m/s | 全文（HTML） |
| 28 | Hou et al., *Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures*, arXiv 2402.08996, 2024 | GRU 编码关节状态 → MLP 故障判别器（健康/锁死/无力 三类概率）→ 切换三个低层子策略（共享前端） | 延迟未报告；第二阶段训练中故障在随机时刻发生，且可恢复健康；SOLO8 零样本真机（定性）；"混合训练"基线在无力故障下"几乎学不到" | 全文（HTML） |
| 29 | Zhong et al., *FT-WBC*, arXiv 2606.24466, 2026 | 下半身本体历史 → 故障关节估计器（FE）→ 姿态适配模块 | 摘要无延迟/数字 | 摘要 |
| 30 | Zhang, Wang, Zuo, *Joint-Health-Aware RL*, arXiv 2610.41348, 2026 | HealthNet 从近期观测与动作估计**连续**逐关节健康度（退化建模为动作乘性衰减），策略以其为条件 | 摘要：运动回报比名义基线最高 +250.1%；Cassie 高退化组 3.94→40.50；优于"退化训练但无健康信息"基线 | 摘要 |
| — | 离线本体感知单肢故障检测（arXiv 2604.03397）指出基于模型的方法需要精确腿模型；力矩残差（实测 vs 基线估计）属经典做法（专利 US7882394）；残差深度网络用于关节故障诊断（PMC9561173） | — | 片段 |

**延迟方面找到的唯一数值**：RMA "<1 s"、Rapid Embodiment Adaptation "0.5 s 内"。专门针对"电机力矩丧失"的检测延迟，本次检索的故障容错论文均未报告。

### B3. 延迟/错误的故障信息如何处理

- **不需要故障标志的策略**：Saving the Limping（下条）学生只看 50 步历史隐式推断；Kim et al.（2403.00398）学生估计器用 30 步历史回归教师潜变量。
- **训练时随机化"检测延迟"或"错误标志"**：**本次未找到**明确这么做的腿足论文（检索式见末尾）。UMC 用 3 位冗余标志防单点错误，并把"不可检测损伤"（无掩码）作为评测场景之一，这是找到的最接近的处理。
- **不确定性感知估计**：TOLEBI/DreamFLEX/Turrisi 的估计器输出概率（sigmoid/softmax），但均未报告用该不确定性做什么，也未报告误诊下的表现。连续健康度（2610.41348）是"非二值"表示的一个例子。

| # | 论文 | 要点 | 深度 |
|---|---|---|---|
| 31 | Liu, Zhang, Yin, See, *Saving the Limping*, arXiv 2210.00474 | 教师拿故障标志 f∈[0,12]（坏关节编号）；学生 50 步历史 1D-CNN、**无故障标志**；仿真中故障时刻在区间内均匀采样（即回合中途发生）。仿真全地形平均存活：无故障训练 44.7% vs 故障训练 56.5%；A1 真机 20 s 存活：故障训练 硬锁髋/大腿/小腿均 100%，无故障训练 20%/5%/35%，原厂控制器 0% | 全文（ar5iv） |
| 32 | Kim, Shin, Kim, *Learning Quadrupedal Locomotion with Impaired Joints*, arXiv 2403.00398 | 消融（1 m/s 前向跟踪 RMSE，所有故障平均）：基线 0.579；+掩码 0.366；+掩码+状态估计 0.253；+渐进课程 0.195（正常条件下 0.147→0.170，略降）。故障在每回合开始就存在。Go1 真机零样本 | 全文（HTML） |

---

## 问题 C：故障瞬间（回合中途的突变）

| # | 论文 | 技术 | 证据 | 深度 |
|---|---|---|---|---|
| — | Saving the Limping | 故障时刻在回合内随机 | 见上；真机软锁"任意时刻"发生，20 s 存活 100% | 全文 |
| — | Hou et al. (2402.08996) | 故障随机时刻发生且可恢复；**"反射初始化"**：故障环境在回合第一步从对称的健康环境复制状态（即从健康运动状态直接进入故障） | 锁腿足触地时间（越低越好，单位未注明）高速：Normal 5.76，Mix 6.99，无反射 5.54，本文 4.87；其余仅图示 | 全文 |
| — | RMA | 历史编码器（0.5 s） | 真机滑油面中途开始打滑 → 适应，90% 成功；中途加 5 kg | 全文 |
| — | Rapid Embodiment Adaptation (2608.01506) | 轻量适应模块+具身随机化 | 0.5 s 内识别；Go2 锁腿/5 kg | 摘要 |
| 33 | LocoFormer, arXiv 2509.23745, 2025 | 把上下文拉长到数秒（多数控制器只用几百 ms 历史），称出现回合内适应 | 片段 | 片段 |
| 34 | SeCBAD, arXiv 2212.12735 | 分段稳定上下文的信念推断（GRU），检测并适应突变 | gridworld 与 MuJoCo；非机器人真机 | 片段 |
| 35 | LCPO (Hamadanian et al., ICLR 2025, arXiv 2302.02182) | 指出变点检测在上下文难分离、边界不明显时很脆弱 | 片段 | 片段 |
| 36 | MULE, arXiv 2505.00488 | 名义策略 + 单独输出修正动作的自适应策略应对负载变化 | 片段 | 片段 |
| — | 反射式策略 | 找到的 REBot（arXiv 2508.06229）用有限状态机在规避/恢复策略间切换，但触发是障碍而非打滑；跌倒恢复文献（Lee, Hwangbo, Hutter 2019 >97%）针对已摔倒后起身 | 片段 |
| — | "在突变附近重置回合"（从故障前后状态开始训练） | 除 Hou et al. 的"反射初始化"外，**本次未找到**专门在突变时刻附近采样初始状态的腿足工作 | — |

---

## 重点 8 篇（与"16 个执行器失效组合 + 真机 Go2 类平台"最相关）

1. **UMC (2502.03035)** — 失效关节的三种表示（置零/冗余标志/注意力掩码）同时对比 MLP 与 Transformer，并含 BodyTransformer 基线；G1 上摔倒率 56%→9%。检测模块细节缺失。
2. **DreamFLEX (2502.05817)** — 同一篇里直接比较"故障向量直接输入" vs "故障向量 FiLM 式调制"：0.243 vs 0.179 m/s 跟踪误差。
3. **Turrisi MoE (2606.25965)** — 故障 one-hot 选专家 vs 单体；小 MoE≈大单体；只 4 种故障条件，无数字。
4. **TOLEBI (2602.05596)** — 在线 GRU 关节状态估计进入观测；锁死成功率 8%→81%；无延迟数据。
5. **Saving the Limping (2210.00474)** — 无故障标志的学生、故障时刻随机、A1 真机硬锁 100% 存活。
6. **Kim et al. (2403.00398)** — 掩码/状态估计/课程逐项消融，给出正常性能的代价。
7. **Su et al. 对称 (2403.17320)** — 硬等变 vs 增广的数字和明确缺点（对机器人自身不对称更脆弱）。
8. **Soft Modularization (2003.13661)** — 任务 one-hot 拼接（MT-SAC）在 50 任务时 31% vs 软路由 60% 的大样本证据（操作领域）。

---

## 汇总表：设计选项 → 找到的最强证据 → 已知缺点

| 设计选项 | 最强证据 | 已知缺点 / 证据缺口 |
|---|---|---|
| 上下文直接拼接到观测 | 作为基线普遍可用；MT10 上 44%（MT-SAC）；部分非机器人工作中与 FiLM 相当 | MT50 上 31% vs 软路由 60%（Yang 2020）；CARL："朴素放入观测不可靠"；Jayakumar：ReLU-MLP 只能分段近似状态×上下文交叉项 |
| FiLM / 特征调制 | DreamFLEX 同文对比：调制 0.179 vs 直接输入 0.243 m/s；Bauersfeld 四旋翼优于拼接与多头 | 参数量常更大（容量混杂，2609.39901）；腿足中仅一篇直接对比 |
| 超网络生成权重 | HyperZero 零样本接近全训练性能（DMC，图中）；DMA*-SH 在不连续执行器变化上比上下文基线 +11.5% | HyperZero 正文无数字、仅仿真；HyperDistill 后续称泛化受损、结构不灵活；未找到腿足真机超网络策略 |
| MoE / 软模块化 | Soft Mod MT50 60% vs 31–36%；Turrisi：故障 MoE 小网络≈大单体 | 硬路由差（MT10 21%）；Turrisi 只有 4 种故障，one-hot 选专家对上千组合不可直接枚举；误诊影响未报告 |
| 逐肢/逐关节 token + 掩码 | UMC：G1 摔倒 56%→9%，A1 7%→2%；BoT 优于 MLP/Transformer；NerveNet 置零输入的残疾迁移 | BoT-Hard 在部分任务差于 Transformer；UMC 依赖检测模块（未描述）；URMA/BoT 本身不研究失效 |
| 对称等变（硬） | Su：单侧训练推门 65.7% vs PPO 43.4%，对称指数 0.98 | 对机器人自身不对称/分布偏移更脆弱；中性状态困难；训练不如增广稳定；故障破坏左右对称的情形无文献 |
| 对称（增广 / 损失） | Mittal：增广最有效；Su：站立转向真机 9/10 | 朴素增广不稳定，需修正更新规则 |
| 非对称 AC / 教师-学生（特权故障信息） | Saving the Limping：A1 硬锁 100% vs 5–35%；Gravina 68 kg 四足真机 | 学生继承教师次优；特权与可观测差距大时 actor 难学 |
| 显式故障估计器（历史→故障向量） | TOLEBI 锁死 8%→81%；Kim：+估计器 RMSE 0.366→0.253 | 精度与延迟几乎都未报告；误诊/延迟鲁棒性训练未找到 |
| 隐式历史适应（RMA 类） | RMA <1 s、滑油 90%；Rapid Embodiment Adaptation 0.5 s | 历史窗口短（0.5 s）限制大扰动适应（LocoFormer 观点） |
| 回合中途突变训练 | Saving the Limping 随机故障时刻；Hou "反射初始化" | 专门的"突变附近重置"与反射策略证据很少 |

---

## 使用的检索式

1. HyperZero hypernetwork zero-shot policy generation reinforcement learning
2. hypernetwork policy morphology generalization HyperDistill
3. Multi-task reinforcement learning with soft modularization Yang 2020
4. FiLM conditioning reinforcement learning policy task context comparison concatenation
5. Body Transformer robot embodiment masked attention 2024 Sferrazza
6. quadruped locomotion motor failure fault-tolerant reinforcement learning joint locking
7. Unitree SDK2 LowState MotorState tau_est temperature lost reserve documentation
8. MorAL symmetry equivariant policy quadruped locomotion morphological symmetry equivariant network
9. Symmetry considerations for learning task symmetric robot policies augmentation loss Mittal 2024
10. MetaMorph transformer universal controller morphology Gupta 2022 ICLR zero-shot
11. Shared Modular Policies one policy to control them all Huang Mordatch 2020 results
12. mixture of experts multi-task reinforcement learning MOORE orthogonal experts CARE context-based representations
13. legged robot actuator fault detection torque residual motor failure detection latency learning
14. locomotion policy sudden payload change adaptation mid-episode abrupt dynamics change history encoder
15. hypernetwork locomotion policy dynamics parameters legged robot HyperPPO OR "hypernetwork" quadruped
16. modular policy disabled limb masking transformer locomotion joint failure token 2025
17. NerveNet graph neural network policy Wang 2018 ICLR transfer disabled leg
18. multiplicative interactions neural networks conditioning Jayakumar 2020 ICLR
19. support.unitree.com Go2 developer basic services LowState motor_state lost temperature
20. Unitree Go2 motor "lost" field lowstate motor communication loss tau_est accuracy
21. fault-tolerant locomotion policy trained with randomized fault detection delay noisy fault flag robustness
22. reinforcement learning legged robot recovery from sudden disturbance training initial state distribution near failure "reset" curriculum
23. RMA rapid motor adaptation legged robots adaptation module latency sudden payload Kumar 2021
24. non-stationary reinforcement learning change point detection context encoder abrupt task switch within episode robot
25. hypernetwork conditioned policy quadruped locomotion reward or dynamics context real robot 2025 2026
26. One Policy to Run Them All URMA Bohlinger 2024 end-to-end learning multi-embodiment locomotion joint tokens
27. CARL contextualize me case for context in reinforcement learning Benjamins TMLR concatenation context hidden visible results
28. Bauersfeld ICRA 2023 user-conditioned neural control policies mobile robotics FiLM quadrotor
29. asymmetric actor critic privileged critic Pinto 2018 legged locomotion privileged learning teacher student Lee 2020
30. quadruped slip recovery reflex policy learned sudden slip detection reinforcement learning
31. embodiment scaling laws locomotion cross-embodiment policy 2025 Ai Bohlinger unseen embodiments
32. DreamWaQ asymmetric actor-critic context-aided estimator quadruped Nahrendra ICRA 2023 results

另直接抓取：arXiv 摘要/HTML 页（2606.25965、2602.06550、2608.01506、2608.07328、2606.24466、2610.41348、2610.10934、2403.00398、2502.05817、2402.08996、2502.03035、2210.00474、2403.17320、2408.06316、2003.13661、2211.15457、2107.04034、2602.05596），unitree_ros2 的 MotorState.msg（go / hg）与 README，support.unitree.com Basic_services（失败：JS 渲染）。

## 未覆盖 / 局限
- 2026 年多篇预印本（2602–2610 编号）只读摘要或 HTML 自动提取，未逐字核对；ArXiv 编号与内容一致性已通过摘要页确认。
- Mittal 2024、MetaMorph、SMP、NerveNet、MOORE、HyperDistill 的具体数字未读到。
- Unitree 官方文档对 `lost`、`motorstate` 位与 `tau_est` 计算方式的定义未能获取。
