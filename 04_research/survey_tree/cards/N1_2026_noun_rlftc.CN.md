# 2026｜Reinforcement learning in fault tolerance and diagnosis fields: A literature review
- 作者与单位：Ziad Noun、Majd Saied（通讯作者）、Hamze Muhieddine（Lebanese International University 电气与电子工程系，Bekaa，黎巴嫩）；Majd Saied 与 Hassan Shraim（Lebanese University 工程学院科研中心 CRSI，Hadath）；Clovis Francis（Arts et Métiers ParisTech，法国 Châlons en Champagne）；Hassan Noura（Aix Marseille University, CNRS, LIS，法国）。单位与作者顺序来自首页。
- 出处与状态：正式发表（Review Article）。Annual Reviews in Control 61:101055，2026（2026-02-03 收稿，03-31 修回，04-29 接收，05-05 在线）。DOI 10.1016/j.arcontrol.2026.101055（PDF 首页印有）。出版很新，引用数未查。
- 链接：https://doi.org/10.1016/j.arcontrol.2026.101055 ；无 arXiv 版（未见）。
- 全文获取：已读全文（Elsevier PDF，pdftotext 提取，共 24 页：正文 1–19 页，参考文献 19–24 页；页码 = PDF 页 = 期刊 "x of 24"，已核）。
- 覆盖范围：把强化学习（RL）用于"故障诊断（FD）"与"容错控制（FTC）"的文献综述，自称综合了 180 多篇研究（p.3）；检索数据库 Scopus、IEEE Xplore、ACM DL、Web of Science、arXiv（§2.1）；纳入条件要求有仿真、半实物（HIL）或硬件的实证评价（p.3）。覆盖十几个应用领域（电力、网络、云、工业过程、电机与电动车、机器人、无人机、自动驾驶、水下/水面、航空航天、旋转机械、多智能体等，Tables 3–5）。**机器人只是其中一行；足式只有两篇被点名（四足，p.7、p.10），没有轮足，没有人形。**
- 本卡读法：精读 §1、§2、§4（含 Table 1、Table 2 的表内文字）、§5 全部（含 Tables 3–7）与 §7；§6 两个教程示例略读（一个是表面缺陷/医学图像分类，一个是光伏 MPPT，都与机器人无关）；参考文献只用来核对被点名论文的题目与出处。

## 1. 这篇综述怎么给方法分类
综述自己的分类（§4，"采用 Zhang & Mo (2021) 的分类"）：
- §4.1 基于价值的 RL（4.1.1 蒙特卡洛，4.1.2 时序差分：Q-learning、SARSA）；
- §4.2 基于策略的 RL（4.2.1 Actor–Critic，4.2.2 PPO，4.2.3 确定性策略梯度 DPG/DDPG，4.2.4 随机策略梯度，4.2.5 其他）；
- §4.3 深度强化学习 DRL（4.3.1 价值型：DQN、Double DQN、Dueling DQN；4.3.2 策略型）；
- §4.4 基于模型的 RL（已知模型 / 学习模型 / 在学到的模型上规划；含自适应动态规划 ADP）；
- §4.5 元强化学习 meta-RL；
- §4.6 其他（逆强化学习 IRL；积分强化学习）。
第二套"分类"是按应用领域（Tables 3–5，共 14 行领域：电力与能源、网络与通信、云/边缘计算、工业与过程、电机与驱动（含电动车）、**机器人（机械臂、移动机器人、导航、足式机器人）**、无人机与飞行器、地面自动驾驶、水下与水面船舶、航空航天、旋转机械、分布式与多智能体、交通基础设施、基准与通用传感器故障恢复）。§5.1 另给"决策几何"视角（Table 6）：诊断多为离散序贯决策 → 多用价值型；FTC/重构多为连续控制 → 多用策略型/Actor–Critic。
映射：整体 → F6（学习型/RL 容错控制）；§4 中做诊断/分类的部分 → F4（学习型 FDI）；PPO 与 DPG 的"探测式诊断" → F9（主动故障诊断）；§4.5 → R5（元学习）、M5；§5.6、§5.7.1 安全 → S1–S4、M9；§5.7.4 基准与指标 → L6、S6；§5.4 奖励设计 → L7；§5.5 仿真到真实 → L1；复合故障（§5.4、§5.7.2）→ L15。

## 1b. 本卡专门回答的问题（事实，均有页码；"未提及"也是结论）
1. **RL-FTC 在控制领域走到哪了？** 综述自己的判断：已有显著进展，但"a significant gap remains between research prototypes and dependable, industry-grade solutions"（§5.7，p.16）；多数工作在仿真（见 6b，没有逐篇仿真/硬件对照表）；综述的文献统计说 Actor–Critic 类（如 PPO/DDPG）在连续控制下的 FTC/重构工作中占主导（§2.2，p.3–4，此句因提取乱码未作逐字引用）。
2. **应用域有没有机器人/足式/轮式/车辆？** 有：机械臂（Zhu J-W 2023 Baxter、Yang 2025a、Zhao H 2023 等）、移动机器人（文中泛称）、四足两篇（Okamoto & Kawamoto 2020，Chen et al. 2023）、轮式机器人一篇（Skach & Punčochář 2017，主动故障检测）、四轮轮毂电机电动车转矩分配（Deng et al. 2023）。轮足：**未提及**。人形/双足：**未提及**（humanoid、biped 0 次）。
3. **是否处理"没见过的故障"？** 综述只给定性说法，没有汇总任何"留出故障类型"的实证结果：meta-RL 被说成能适应"new/unseen faults"，同时在 Table 6 承认有"overfitting to simulated fault families"风险；model-free 被说成在分布偏移时"can generalize poorly"（引文见 §3）。
4. **是否讨论误诊？** 没有"误诊 / misdiagnosis / 误报 / false alarm"一词（均 0 次）；最接近的是 p.3 的"delayed/incorrect fault estimates"、p.13 的"some diagnostic errors are far more critical than others"（代价敏感奖励）、p.19 的"diagnostic delays"。
5. **冗余执行器之间的分配？** 引言定义主动 FTC 时包含"control allocation"（p.2）；RL 部分只有一个点名例子：用 DDQN 在四个轮毂电机间分配转矩（Deng et al. 2023，p.9）。参考文献里另有 AUV 控制再分配（Lagattu 2025）与过驱动船舶（Tang 2025），正文未展开。
6. **真机验证？** 没有"每篇是仿真 / HIL / 硬件"的汇总（Tables 3–5 的列是 领域、任务、奖励目标、要点、引用）；摘要/引言声称"compares ... simulation vs. hardware validation"，正文未见这一对比（见 §7）。
7. **安全？** §5.6 把安全分成四类做法（安全探索、风险感知目标、约束 RL、故障感知策略设计）；§5.7.1 提出走向"可认证 RL"，并列出时间/可达性/可靠性指标（见 §3、§4 引文）。

## 2. 方法族与代表论文
（[综述引用]：取自本文正文与参考文献表；题目与出处来自本文参考文献表；链接只在参考文献表带 DOI 者写出，其余"链接未核"。）

| 领域方法族 id | 综述里的说法 | 代表论文（2–4，[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F6 学习型 / RL 容错控制（总体） | "faults can be treated as part of the environment and healthy performance as the objective"（p.3）；FTC 用连续动作，多为 Actor–Critic / PPO / DDPG | Ahmed, Khorasgani, Biswas, "Comparison of model predictive and reinforcement learning methods for fault tolerant control", IFAC-PapersOnLine 51(24):233–240, 2018（飞机燃油转移系统，RL 对故障更鲁棒，p.5）；Ahmed, Quiñones-Grueiro, Biswas, "Fault-tolerant control of degrading systems with on-policy reinforcement learning", IFAC-PapersOnLine 53(2):13733–13738, 2020（PPO，性能下降更平缓，p.7）| 综述语：已有进展，但与工业级方案间"a significant gap remains"（p.16）；多为仿真 | 要有故障仿真环境与奖励设计；训练需大量交互；综述写 "RL ... offers a practical method for learning in unfamiliar environments without requiring extensive prior data"（p.3） |
| F6/R5 元-RL 故障适应（足式） | meta-RL 训练一次、在新故障上少量数据快速适应 | Chen, Li, Xiong, Gao, Wang, "A residual meta-reinforcement learning method for training fault-tolerant policies for quadruped robots", 2023 IEEE Int. Conf. Unmanned Systems pp.919–924（电机锁死，p.10）；Li & Zhou 等 PEM 燃料电池 Meta-DPG（p.10） | 综述语：需要足够多样的训练任务，否则对仿真故障族过拟合（Table 6） | 事先能生成多样的故障任务族 |
| F6（足式随机化） | PPO + 随机化物理参数来模拟故障 | Okamoto & Kawamoto, "Reinforcement learning with randomized physical parameters for fault-tolerant robots", 2020 SCIS&ISIS pp.1–4（p.7）；Luo, Xiao, Lu, "FT-Net: Learning failure recovery and fault-tolerant locomotion for quadruped robots", IEEE RA-L 8(12):8414–8421, 2023, doi 10.1109/LRA.2023.3329766（**正文 p.6 只把它列在"mobile robots"一类里，未当作足式讨论**）| 仅一句话介绍，未评价 | 仿真中随机化物理参数代替真实故障模型 |
| A4/A8 学习型分配 | DDQN 在四个轮毂电机间分配转矩，外加预测控制 | Deng, Zhao, Nguyen, Huang, "Fault-tolerant predictive control with deep-reinforcement-learning-based torque distribution for four in-wheel motor drive electric vehicles", IEEE/ASME TMECH 28(2):668–680, 2023, doi 10.1109/TMECH.2022.3233705（p.9）；Lagattu et al., "Control reallocation using deep reinforcement learning for actuator fault recovery of an autonomous underwater vehicle", ICRA 2025 pp.2291–2297, doi 10.1109/ICRA55743.2025.11128023（只在引用与参考文献中出现，p.9、p.13 一笔带过）| 综述不单独评价 | 需要上层预测控制/模型；执行器故障类型需已知（本文未明说，属判断）|
| F9 主动故障诊断（RL 探测） | RL 学"探测性输入"来区分故障假设 | Skach & Punčochář, "Input design for fault detection using extended Kalman filter and reinforcement learning", IFAC-PapersOnLine 50(1):7302–7307, 2017（轮式机器人，p.5）；PPO 熵项鼓励探索以区分故障假设（p.7） | 综述未评价成熟度 | 可以安全地施加探测输入 |
| F4 学习型 FDI（RL 作分类器/决策） | RL 把分类当序贯决策；处理类别不平衡 | Qian & Li, "A novel adaptive undersampling framework for class-imbalance fault detection", IEEE Trans. Reliability 72(3):1003–1017, 2023；Saied et al. 2025（UAV 执行器故障检测与分类，PPO 准确率超过 99%，p.7）| 工业诊断中已有大量应用（Table 5） | 需有标注的故障数据；类别不平衡 |
| F8 / S4 混合与集成（RL + 经典方法） | RL 与 SMC/MPC、观测器、模糊逻辑、监督学习结合 | Jiang et al. 2023（RL 产生补偿信号 + MPC 跟踪，UAV，p.11）；Qian et al. 2023（Actor–Critic 设计带残差生成器的观测器控制，p.6–7）| 综述称观测器与 RL 是互补而非竞争关系（p.11） | 需要模型信息来做观测器/MPC |
| S3/S1 安全 RL（RL-FTC 的安全） | 安全探索、受限动作空间、屏蔽（shielding）/运行时监控、CBF、HJ 可达性、约束 RL、CVaR | Ahmed et al. 2020（对不稳定事件加大负奖励）；Ames et al., "Control barrier function based quadratic programs for safety critical systems", IEEE TAC 62(8):3861–3876, 2017；Ganai et al. 2024 / Wang & Zhu 2024（HJ 可达性，题目未核）| 综述称当前文献多停在"安全探索"，工业采用要"formal guarantees"（p.16） | 需要安全集或模型；屏蔽层需预测不安全状态 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F8, L10a | "active FTC depends strongly on the accuracy of the FDI results: noise, modeling errors, or delayed/incorrect fault estimates can lead to poor reconfiguration and may even destabilize the system, especially in nonlinear and uncertain settings." | §1, p.3 | 主动容错对诊断精度非常敏感：噪声、模型误差、延迟或错误的故障估计都会让重构变差甚至失稳。 |
| F1, L3 | "it is typically designed to handle only a predefined set of anticipated faults and does not exploit explicit information about fault type or location." | §1, p.3 | 被动容错只处理预设故障集，也不利用故障类型/位置信息。 |
| F3, F4, L3 | "Once a fault occurs that was not anticipated in the design phase, they may not be capable of effectively diagnosing or mitigating it" | §1, p.3 | 传统方法面对设计时没预料的故障可能诊断和补偿都失败（作者指传统方法，也是推 RL 的理由）。 |
| F6, L3 | "Can generalize poorly under distribution shift unless training includes robustness measures (noise, unseen fault modes)." | §5.1 Table 6（model-free RL 一行）, p.15 | 无模型 RL 在分布偏移时泛化可能很差，除非训练里包含噪声与没见过的故障模式。 |
| F6, R5, L3 | "Requires sufficiently diverse training tasks; risk of overfitting to simulated fault families if not validated carefully." | §5.1 Table 6（Meta RL 一行）, p.15 | 元 RL 需要足够多样的训练任务，否则会对仿真里的故障族过拟合。 |
| F6, L15, L10a | "Simple reward schemes may be insufficient, particularly in the presence of class imbalance or compound faults, where some diagnostic errors are far more critical than others" | §5.4, p.13 | 简单奖励不够：遇到类别不平衡或复合故障时，有些诊断错误的代价远大于其他——这是综述里最接近"误诊代价"的一句。 |
| F6, L1 | "Another key practical challenge is the reliability of RL policies when moving from simulation to real-world systems." | §5.5, p.14 | 从仿真到真实系统时 RL 策略是否可靠，是实际部署的关键难题。 |
| F6, L1, L14 | "Effects that are missing in simulation, such as sensor drift, temperature changes, and mechanical wear, can cause large performance drops in practice." | §5.5, p.14 | 仿真中缺失的传感器漂移、温度变化、机械磨损会在真机上造成大幅性能下降。 |
| F6, L4, L9 | "In addition, real fault data is limited, so it is hard to test rare failures." | §5.5, p.14 | 真实故障数据很少，很难测试罕见故障。 |
| F6, L6 | "Notably, only a few works explicitly addressed real-time constraints or on-board deployment, suggesting a gap between simulation environments and industrial deployment requirements." | §5.5, p.14 | 只有少数工作明确处理实时约束或机载部署，仿真与工业部署之间有差距。 |
| F6, L5, L9 | "safety is typically handled during the system design and the learning process since a single unsafe action could cause irreversible damage or loss of service." | §5.6, p.14 | 一次不安全动作就可能造成不可逆损害，所以安全主要在设计与学习阶段处理。 |
| F6, R5, L8 | "Traditional RL methods often require extensive retraining to handle new fault scenarios, which can be impractical in real-time or safety-critical environments." | §5.6, p.15 | 传统 RL 遇到新故障要大量重新训练，在实时或安全关键场景不现实。 |
| F6, L5 | "challenges remain in ensuring stability, safety, and interpretability during learning, especially under stochastic conditions and diagnostic delays." | §7, p.19 | 结论：学习过程中的稳定性、安全性、可解释性仍是难题，尤其在随机条件与诊断延迟下。 |
| F6, L6 | "a significant gap remains between research prototypes and dependable, industry-grade solutions." | §5.7, p.16 | 研究原型与可靠的工业级方案之间仍有很大差距。 |

## 4. 作者点名的未来方向（原文引用）
（§5.7 的四个方向：5.7.1 从安全约束到可认证 RL；5.7.2 用生成式 AI 合成罕见故障；5.7.3 用高保真数字孪生做仿真到真实泛化；5.7.4 标准化路线图。）

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F6, L5, S3 | "Future work should prioritize certifiable RL, moving beyond soft penalties toward formal verification" | §5.7.1, p.16 | 要从"用惩罚项软约束"走向可形式验证的 RL。 |
| F6, S3 | "The integration of Control Barrier Functions directly into the RL objective via Quadratic Programming filters or runtime shielding layers provides the necessary forward-invariance of safe sets" | §5.7.1, p.16 | 用控制障碍函数（CBF）+ QP 滤波器或运行时屏蔽层，让策略永远不选越界动作。 |
| F6, F8, L6 | "the time to recovery that corresponds to the elapsed time from fault detection to the moment the system returns to a predefined safe set or setpoint" | §5.7.1, p.16 | 建议报告的指标之一：从检出故障到系统回到预定义安全集/设定点的恢复时间。 |
| F6, F8, L6 | "the fault detection latency that corresponds to the time interval between the physical occurrence of a fault and its identification by the RL agent." | §5.7.1, p.16 | 另一个建议指标：故障物理发生到被 RL 智能体识别之间的检测延迟。 |
| F6, L15 | "Data scarcity for rare or compound faults remains a persistent bottleneck in achieving dependable fault-tolerant control." | §5.7.2, p.16 | 罕见或复合故障的数据稀缺是容错控制的长期瓶颈；作者建议用生成式模型合成。 |
| F6, L1 | "Future efforts must leverage high-fidelity Digital Twins and Hardware-in-the-Loop (HIL) pipelines that explicitly model non-ideal factors such as sensor noise, communication jitter, and computation latency." | §5.7.3, p.16 | 用高保真数字孪生和半实物仿真，显式建模噪声、通信抖动、计算延迟，缩小仿真到真实的差距。 |
| F6, L6 | "Advancing RL-based FD/FTC beyond isolated case studies requires standardized benchmarks designed specifically for learning-based control." | §5.7.4, p.16 | 要摆脱孤立案例，需要专为学习型控制设计的标准基准。 |
| F6, L6 | "RL-based FD/FTC methods should be benchmarked against established alternatives such as robust model predictive control, gain-scheduled controllers, and observer/residual-based FDI" | §5.7.4, p.16 | RL 方法应与鲁棒 MPC、增益调度、观测器/残差 FDI 等成熟方法在相同条件下比较。 |
| F6, M12 | "Hybrid methods, combining RL with redundancy management, robust estimation, and domain knowledge represent a promising pathway toward reliable, fault-resilient systems." | §7, p.19 | 结论：RL 与冗余管理、鲁棒估计、领域知识结合是有前途的路径。 |

## 5. 与上一篇综述相比
由主编者补。（提示：作者自称"no comprehensive review particularly addressing reinforcement learning techniques for fault tolerance and fault diagnosis"，p.3；与 Abbaspour 2020、Zhang & Jiang 2003/2008、Yu & Jiang 2015 不同，本文以"RL 算法族"而非"FTC/FDI 方法族"来组织。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：legged 1 次（Table 4 机器人一行，p.13）；quadruped 3 次（p.7、p.10、p.13）；walking 1 次（Table 4，"maximize walking performance under faults"，p.13）；locomotion 1 次（Table 4）；hexapod、humanoid、biped 均 0 次；轮足 0 次。被点名的足式 RL-FTC 论文只有两篇（Okamoto & Kawamoto 2020；Chen et al. 2023）；FT-Net（Luo et al. 2023）只出现在引用列表里，并被正文归为 "mobile robots"（p.6）。
- 想法 1｜按"决策几何"选算法（§5.1）：诊断/测试选择用离散价值型，重构/容错控制用连续策略型 → 帮助区分"诊断模块"与"控制模块"各用什么学习方式 → 搬到学习型足式需要：把诊断与控制拆成两个模块，而不是一个黑箱策略 → 对应 L10a、M12W。
- 想法 2｜故障敏感/代价敏感奖励（§5.4：cost-sensitive reward、fault-criticality weighting、curriculum reward shaping）→ 解决"有些诊断错误远比其他严重" → 需要：给故障类型排序严重程度、做按代价加权的评测 → 对应 L10a、L15、L6。
- 想法 3｜RL 策略外挂的运行时安全层（§5.6 屏蔽/运行时监控、§5.7.1 CBF-QP、HJ 可达性）+ 指标（恢复时间、检测延迟、安全裕度、安全违规次数）→ 解决"学习型 FTC 没有安全保证" → 需要：定义安全集、有可用的（近似）模型、故障下仍可计算 → 对应 L5、L9、L12a、M9。
- 想法 4｜学习型转矩分配 + 预测控制外壳（Deng et al. 2023：DDQN 在四个轮毂电机之间分配转矩）→ 解决"电机故障后重新分配驱动"→ 需要：上层预测控制或模型、已知哪个电机故障 → 对应 M12W、A8、A9（异类冗余的类比，仅属借鉴想法）。
- 想法 5｜RL 探测式主动诊断（PPO 熵项、Skach & Punčochář 轮式机器人）→ 解决"被动观测区分不开故障假设" → 需要：允许施加探测动作而不危及稳定 → 对应 F9、L10a。

## 6b. 专项检索
（对 R_P21.txt 正文（PDF 第 1–19 页，不含参考文献）做关键词统计；参考文献中的命中单列。）

| 关键词组 | 命中 | 文本怎么说 |
|---|---|---|
| redundancy / over-actuated / functional redundancy | redundan* 3 次（p.2 两次，p.19 一次）；over-actuat* 正文 0（仅参考文献 Tang 2025 "over-actuated ships"）；functional redundancy 0 | p.2："Such strategies often leverage inherent system redundancy through constrained control allocation to preserve operational stability."；p.2 早期 FTC 靠冗余与物理设计修改、"often results in an oversized system in normal operating mode"；结论 p.19 提到"Hybrid methods, combining RL with redundancy management ..."。没有讨论异类执行器互相顶替。 |
| control allocation / reallocation / effectiveness matrix | allocat* 正文 2 次（p.2 的 "control allocation" 与 p.9 的 "allocating torque"）；参考文献中还有 Argha 2019 "Control allocation-based fault tolerant control"、Lagattu 2025 "Control reallocation using deep reinforcement learning ..."；effectiveness 3 次（p.10 "partial loss of control effectiveness"，p.17）；effectiveness matrix 0 | p.2 把"control allocation and constraint handling"列为主动 FTC 恢复环的第三步（引文见 §1 之外，原文："(iii) control allocation and constraint handling, where the remaining healthy actuators are coordinated to deliver the required forces or moments while respecting actuator limits, rate constraints, and safety envelopes"）；RL 侧唯一展开的例子是 p.9 的 Deng 2023："The FTC approach focuses on allocating torque among the four wheels using the DDQN algorithm."；p.10 ADP/StaF 核方法用于"partial loss of control effectiveness"（Deptula 2018b, 2020b）。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator 约 20 次；"actuator fault" 5、"actuator failure" 2；lock 2 次（均 "motor locking / motor lock faults"，p.10）；stuck 0 | 执行器故障多作为被控对象类型出现（UAV、机械臂、水下航行器、电机）；锁死只有 Chen et al. 2023 的四足电机锁死（p.10：quickly adapt to various motor lock faults ... latent variable integrated into a soft actor–critic framework）。没有区分卡死/失效/效率下降等故障类型的分析。 |
| wheel* / wheeled-legged / in-wheel / rover | wheel 3 次（p.5 "wheeled robot"，p.9 "in-wheel motor"、"four wheels"）；wheeled-legged 0；rover 0 | p.5：Skach & Punčochář 2017 的 on-policy TD 用于轮式机器人的主动故障检测器；p.9：Deng 2023 四轮轮毂电机电动车的 DDQN 转矩分配。无轮足内容。 |
| legged / quadruped / hexapod / walking / locomotion | legged 1、quadruped 3、walking 1、locomotion 1、hexapod 0（humanoid/biped 0） | p.7："the PPO is proposed to optimize quadruped robots policy by allowing them to adapt to varying fault conditions, learning how to maintain performance even when physical parameters are randomized to simulate failures."（Okamoto & Kawamoto 2020）；p.10："a residual Meta-RL method consisting of a trajectory generator and a Meta-RL corrector is proposed for the fault tolerance of quadruped robots in the presence of motor locking fault."（Chen et al. 2023）；Table 4（p.13）机器人一行写 "quadruped locomotion under motor faults and damage"，"policy-gradient methods enable adaptive compensation without accurate models; robust policies trained in simulation can generalize to sensor failures and physical damage."（引文取自该行 "Key insights" 单元格，开头的 "Actor–critic and" 因提取乱码省略；该表行为多篇论文的概括，未指明哪篇）。 |
| diagnosab* / isolab* / detectab* / identifiab* | 全为 0；isolat* 6 次（"fault isolation" 作检索词、FDI 定义） | 未提及可诊断性/可隔离性/可检测性/可辨识性这些概念。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI error | false alarm 0；misdiagn* 0；missed 1 次（p.3，指检索漏掉的文献，不是漏检）；delay 6 次；latency 4 次 | p.3："delayed/incorrect fault estimates can lead to poor reconfiguration and may even destabilize the system"；p.13 "some diagnostic errors are far more critical than others"；p.16 把 "fault detection latency" 与 "time to recovery" 列为应报告的指标；p.19 "diagnostic delays"。**没有任何一处量化 RL-FTC 方法对误诊或延迟的敏感度。** |
| learning-based / RL FTC | 全篇主题；meta-RL 约 21 次；safe RL / SafeRL 5 次；interpretab* 5 次；explainab* 1 次（仅摘要） | 见 §1b、§2。注：摘要说挑战部分覆盖"interpretability and explainability"，但 §5 的目录里没有这一小节，正文只在 p.11、p.19 零散出现。 |

## 7. 可信度标注
- 版本：Elsevier 正式版（Annu. Rev. Control 61:101055，在线 2026-05-05）；文本层干净，仅个别符号（如 en dash）在提取时变成乱码，引文避开了这些位置；全部引文已用脚本对照 R_P21.txt 核对（页码以脚本结果为准）。
- 精读范围：PDF 第 1–19 页全文，含 Tables 1–7；§6 教程示例略读；参考文献只用于核对题名。
- 综述写作质量有几处需要提醒：摘要与 p.3 称"compares ... simulation vs. hardware validation"，但 Tables 3–5 没有仿真/硬件这一列，Table 7 只是各研究的计算硬件；摘要称挑战包含"interpretability and explainability"，§5 没有专节；p.3 的文字有小错（"since the late 2016s"）；同一篇论文（Yang et al. 2025a/2025b）在参考文献中重复。FT-Net（Luo et al. 2023，参考文献题名为"Learning failure recovery and fault-tolerant locomotion for quadruped robots"）在 p.6 被归入"mobile robots"，我们认为是归类不准确（判断，主编者可改）。
- 综述自称 "over 180 studies"，本卡未逐篇计数。
- 综述对每篇 RL-FTC 论文的"是否仿真/真机、是否见过的故障类型"没有汇总，本卡的"未提及"只指这篇综述的文字，不代表原论文没有做。
