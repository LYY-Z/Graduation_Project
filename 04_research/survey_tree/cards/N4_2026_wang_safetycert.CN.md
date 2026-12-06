# 2026｜Unified Overview of Safety Certificate Functions: Techniques from Hamilton–Jacobi Reachability and Control Barrier Functions
- 作者与单位：Hao Wang（USC / Stanford）、Max Cohen（NC State）、Zeyuan Feng（Stanford）、Donggeon David Oh（Princeton）、Oswin So（MIT）、Songyuan Zhang（MIT）、Javier Borquez（Princeton / 圣地亚哥大学）、Chuchu Fan（MIT）、Jaime Fernández Fisac（Princeton）、Haimin Hu（Johns Hopkins）、Jason J. Choi（UCLA）、Somil Bansal（Stanford）。单位来自全文首页脚注（脚注里单位与人名的对应只按编号粗对，个别人的单位 未核）。
- 出处与状态：**预印本**。arXiv abs 页只列 v1（2026-11-05 提交），"Comments" 和 "Journal reference" 两栏均为空，DOI 为 arXiv 自动分配（页面注明 pending registration）；学科 cs.RO / eess.SY。摘要自称 "tutorial"（教程），不是系统性文献综述。是否已被期刊接收：abs 页未写，**未核**。
- 链接：arXiv https://arxiv.org/abs/2611.07537 （v1）；正式版：无。
- 全文获取：已读全文（arXiv PDF v1，共 31 页，其中正文 + 附录前 27 页，其余为参考文献）。页码 = pdftotext 的换页符计数；正文双栏，用 R_（阅读顺序）版逐字核对。
- 覆盖范围：只讲两族"安全证书"（safety certificate，一个函数，只要它存在就证明系统满足安全要求）：HJ 可达性 和 控制障碍函数 CBF；给出经典方法（数值 HJ、高阶 CBF、反步法 CBF、Backup CBF、降阶模型 CBF）与学习方法（DeepReach/PINN、神经 CBF、RL 可达性），配两个车辆基准（5 维运动学小车、F1Tenth 赛车）和选型建议（§VII）。**不是**专讲足式的综述；足式只在应用举例里出现（见 §6 计数）。**不涉及**执行器故障。
- 本卡读法：精读 §II-C–E、§IV-E–F、§V 全部、§VI-C、§VII、§VIII；略读 §III（离散时间）、§IV-C/D 的公式、附录。

## 1. 这篇综述怎么给方法分类
- 它的组织线索（Fig. 1, p2）：先问"有没有闭式动力学模型和完整状态"，再问"维度高不高"，据此选方法。
  - §II-D / §IV-B 数值 HJ 可达性（网格解 Hamilton–Jacobi 方程，得到"最大安全集"）→ **S3**
  - §II-E / §IV-C、IV-D 经典 CBF：高阶 CBF、CBF 反步法 → **S3**
  - §IV-E Backup CBF（先给一个保守的"备份安全集"和"备份控制器"，再在线向前推演扩大安全集）→ **S4**（并与 §II-F 的"隐式证书"、模型预测屏蔽同类）
  - §IV-F 降阶模型 CBF（在简化模型上设计证书，再用跟踪控制器让完整系统跟随）→ **S3**，与 M8（模型基分层控制）相邻
  - §V-A DeepReach / PINN 求 HJ（用神经网络表示价值函数）、§V-B 神经 CBF（含 PNCBF）、§V-C RL 可达性 / Q-CBF 安全滤波器 → **S3**（学习型证书）；§V-C 的"黑箱仿真器 + 学一个回退策略"同时是 **S4**
  - §V-E 验证（概率式：保形预测 / 场景优化；确定式：Lipschitz 检查、前向可达管）→ **S6**
  - §II-F 其他证书（形式化方法、有限时间、随机、鲁棒、隐式、集合法、reference governor）→ **S5/S6** 边缘，只做点名
  - §VI 两个案例 + §VII 选型 → **S6**（基准与评测）
- 对主树：整体落在 **M9**（安全滤波器 / 回退策略）；"证书在分布外失效"→ M10 / L10；"回退到恢复技能"→ M11F 的接口。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度 | 前提假设 |
|---|---|---|---|---|
| S3 数值 HJ 可达性 | 解 HJB 变分不等式得到最大安全集和最优安全控制器；"the closest practical approximation to the ground-truth maximal safe set"（§IV-B, p9） | Bansal, Chen, Herbert, Tomlin, "Hamilton-Jacobi reachability: A brief overview and recent advances", CDC 2017；Mitchell, Bayen, Tomlin, "A time-dependent Hamilton-Jacobi formulation of reachable sets for continuous dynamic games", IEEE TAC 2005；Borquez et al., "Hamilton-Jacobi Reachability Analysis for Hybrid Systems with Controlled and Forced Transitions", RSS 2024（用于四足步态序列）。链接未核 | 理论完备、工具成熟（MATLAB / Python / GPU 库），但只适用于低维 | 需要显式白盒动力学；网格法实际只到约 6 维（§IV-B；§VIII-C）；控制仿射时最优控制是 bang-bang |
| S3 经典 CBF（高阶 CBF / 反步法） | 每步解一个 QP，取最接近名义动作的安全动作；设计不通用，依赖关系度结构（§IV-C/D） | Nguyen & Sreenath, "Exponential control barrier functions for enforcing high relative-degree safety-critical constraints", ACC 2016；Taylor, Ong, Molnar, Ames, "Safe backstepping with control barrier functions", CDC 2022。链接未核 | 低维、特殊结构下"几乎零计算代价"；但案例 1 中安全率只有 68%（高阶 CBF）和 86%（反步法）（Table II, p19） | 控制仿射；输入无界（否则可能不可行）；已知相对阶 |
| S4 Backup CBF | 用一个"保证能到达的备份集 + 备份控制器"，在线推演得到隐式的、天然兼容输入界的安全集（§IV-E） | Gurriet et al., "A scalable safety critical control framework for nonlinear systems", IEEE Access 2020；Chen, Jankovic, Santillo, Ames, "Backup control barrier functions: Formulation and comparative study", CDC 2021。链接未核 | 有理论，但案例 1 中安全率仅 73%，作者怀疑是平滑近似的梯度误差（§VI-C，推测） | 需要已知的备份控制器和备份不变集；需要动力学做前向推演和流灵敏度；在线计算重 |
| S3 降阶模型 CBF + 跟踪 | 在简单模型（单积分器、独轮车）上做证书，让高维系统去跟踪（§IV-F）。"such layered control strategies are well established for practical systems, like drones [108], [109] and legged robots [110]"（§IV-F, p13） | Molnar, Cosner, Singletary, Ubellacker, Ames, "Model-free safety-critical control for robotic systems", IEEE R-AL 2022；Cohen, Molnar, Ames, "Safety-critical control for autonomous systems: Control barrier functions via reduced order models", Annual Reviews in Control 57, 2024。链接未核 | 已在四足、跳跃机器人、无人机上做过硬件（§VII-B, p23） | 要求"证书衰减率 < 跟踪误差的李雅普诺夫衰减率"；跟踪控制器是 NMPC 时该速率难以量化，只能靠调参保守（§VI-C） |
| S3 PINN 式 HJ（DeepReach） | 用神经网络表示安全价值函数，自监督地满足 HJ 方程；可与 MPC 样本联合训练（DRMPC），也有黑箱扩展（§V-A） | Bansal & Tomlin, "DeepReach: A deep learning approach to high-dimensional reachability", ICRA 2021；Feng, Qiu, Bansal, "Bridging model predictive control and deep learning for scalable reachability analysis", RSS 2025；Teoh et al., "MADR: Mpc-guided adversarial deepreach", arXiv:2510.18845, 2025 | 研究阶段，已有航天器对接 13 维、20 维双机博弈等演示（§VII-B） | 连续时间动力学（或可采样的黑箱）+ 约束集的连续函数；均匀采样状态空间 |
| S3 神经 CBF（含 PNCBF） | 用网络表示 CBF，借一个"名义/备份控制器"的策略评估得到证书；计算省但依赖该控制器（§V-B） | So et al., "How to train your neural control barrier function: Learning safety filters for complex input-constrained systems", ICRA 2024；Robey et al., "Learning control barrier functions from expert demonstrations", CDC 2020。链接未核 | 研究阶段；案例中 100% 安全率但最保守（案例 1 假不安全率 36.83%，Table II, p19） | 需要一个可用的备份/名义控制器；训练数据来自该控制器的 rollout |
| S3+S4 RL 可达性 / Q-CBF 安全滤波器 | 把安全写成"带折扣的安全 Bellman 方程"，用 SAC 学 Q 函数和一个"尽力而为的安全策略"；Q-CBF 滤波器的约束评估"不需要显式动力学"（§V-C）。适用于只有黑箱仿真器或真实系统的情形 | Fisac, Lugovoy, Rubies-Royo, Ghosh, Tomlin, "Bridging Hamilton-Jacobi safety analysis and reinforcement learning", ICRA 2019；Hsu, Nguyen, Fisac, "ISAACS: Iterative soft adversarial actor-critic for safety", L4DC 2023；Wang, Hu, Nguyen, Fisac, "MAGICS: Adversarial RL with Minimax Actors Guided by Implicit Critic Stackelberg for Convergent Neural Synthesis of Robot Safety", WAFR 2024。链接未核 | 研究阶段；案例中 Q-CBF 在 F1Tenth 上 100% 安全率（Table III） | 需要能大量交互的黑箱仿真器、一个失败集的"边界距离"函数 l(x)；折扣因子会改变价值函数几何（§V-D） |
| S6 验证 | 概率式：从证书内部采样 N 个初值，数不安全轨迹数，用保形预测给出"以 1-δ 置信度，违规率 ≤ ε"（Prop. 1）；确定式：Lipschitz 逐点检查、前向可达管、神经网络可达性（§V-E） | Lin & Bansal, "Verification of neural reachable tubes via scenario optimization and conformal prediction", L4DC 2024；Robey et al. (CDC 2020)；Hsu et al. (ISAACS)。链接未核 | 研究阶段，"滞后于合成"（§VIII-B） | 概率式要求验证时的分布 = 部署时的分布；确定式要已知动力学或正则条件 |
| S5 在线更新滤波器 | 把安全滤波器里依赖动力学的部分用新数据在线更新；或把证书"条件化"在观测上（§VIII-A, p25） | Lin, Peng, Bansal, "One filter to deploy them all: Robust safety for quadrupedal navigation in unknown environments", IEEE T-Ro 2026（预印/期刊状态 未核）。链接未核 | 研究阶段 | 在线估计出的扰动界/动力学本身要可靠 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S3 学习型证书, L5, L10 | "carry no guarantee due to neural approximation errors" | §V-E, p17 | 用神经网络学出来的证书和安全策略，本身没有保证，必须事后另行验证。 |
| S6, L3, L10 | "mismatches between the training and deployment distributions may lead to out-of-distribution failures in regions where the learned certificate has low confidence" | §VIII-B, p25 | 训练分布和部署分布不一致时，证书在它"没把握"的区域会失效。 |
| S6, L1 | "in simulation environments may suffer from distribution shifts arising from the sim-to-real gap, which can degrade their reliability when deployed on physical systems" | §VIII-B, p26（句首 "certificates trained" 在 p25 末） | 在仿真里学的证书到真机上可靠性会变差：把 sim-to-real 差距直接点名为证书的风险。 |
| S6, L5, L10 | "Probabilistic methods certify only a distribution-level violation rate and may overlook worst-case scenarios" | §VIII-B, p26 | 概率式验证只给出"平均违规率"，最坏情况可能被漏掉。 |
| S6, L10 | "the guarantees are void under distribution shift induced by changes in the environment or interaction mode" | §VIII-B, p26 | 环境或交互方式一变，概率保证作废（对"故障突然发生"这类分布变化尤其相关，但综述没有这么说，这是本卡的联想）。 |
| S6, L6 | "lags significantly behind and warrants further research effort" | §VIII-B, p26（主语是 "the development of scalable verification methods for safety certificates"） | 可扩展的验证方法远落后于证书的合成方法。 |
| S3 PINN, L4, L14 | "contact-rich systems such as humanoid locomotion, where uniform samples are largely non-physical, containing rigid-body penetrations or configurations far outside the viable task manifold" | §VIII-C, p26（该句前半部分说这使 DeepReach 类方法不适用于高维系统，因原文换行处连字不规范，此处从后半句起引） | 对接触丰富的人形/足式运动，在状态空间里均匀采样得到的大多是"物理上不可能的状态"，所以 DeepReach 类方法不合适。 |
| S4 Backup CBF | "backup CBFs (Sec. IVE) address input bounds but require knowledge of a backup policy and backup safe set" | §VIII-C, p26 | Backup CBF 解决了输入饱和问题，但前提是你已经有备份策略和备份安全集，而这"本身就是难题"。 |
| S3 降阶 CBF | "indicating a gap between the theoretical conditions required for safety and practical implementation of this reduced-order paradigm" | §VIII-C, p26 | 降阶模型方案在理论条件和实际调参之间有缺口，要靠调参才能安全。 |
| S3 神经 CBF | "the resulting safe set depends on the quality of that policy and may be small or empty" | §VIII-C, p26 | 如果备份控制器不好，得到的安全集可能很小甚至为空。 |
| S3 HJ | "this discontinuous policy can induce chattering and typically requires smoothing before hardware deployment" | §VIII-C, p26 | HJ 的最优安全控制是 bang-bang，上真机前要平滑，否则抖动（对步态尤其麻烦）。 |
| S3 HJ, L5 | "The standard formulation, and the mature toolboxes built on it, also require an explicit white-box dynamics model" | §VIII-C, p26 | 标准 HJ 工具要求完整的显式动力学模型。 |
| S5, L8, L10 | "the majority of these methods rely on certificates that are designed or computed offline prior to deployment" | §VIII-A, p25 | 大多数证书是部署前离线算好的，部署中约束或动力学变了就难以更新。 |
| S3 RL 可达性, L5 | "substituting learned approximations for the exact safety value functions does not automatically preserve the safety guarantees of the exact formulation" | §VIII-C, p27 | RL 学到的近似价值函数不继承精确公式的安全保证；案例里的 100% 是经验结果。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S3 PINN, L4 | "Future work therefore points toward adaptive sampling strategies for contact-rich domains and more scalable architectures for large-scale problems" | §VIII-C, p26 | 要在接触丰富的领域做自适应采样，并设计更能扩展的网络。 |
| S3 RL 可达性, L5 | "Future work should investigate scalable methods for certifying such filters" | §VIII-C, p27 | 需要能扩展的方法去认证 RL 学出来的安全滤波器。 |
| S3 RL 可达性, L4 | "Future work should therefore investigate how to obtain more accurate safety value approximations with fewer system interactions" | §VIII-C, p26 | 学安全价值函数时要减少与系统的交互次数（真机上很贵）。 |
| S3 神经 CBF, L1 | "Remaining challenges include improving the sampling efficiency and the robustness against model mismatch and disturbance" | §VIII-C, p26 | 神经 CBF 还需要提高采样效率，并对模型失配和扰动更鲁棒。 |
| S5, L8 | "several frameworks update the dynamics-dependent components of safety filters online using newly acquired data" | §VIII-A, p25（这是作者描述的"正在进行的工作"，不是明确的未来方向） | 一个趋势：边运行边用新数据更新滤波器里与动力学有关的部分。 |

## 5. 与上一篇相比
由主编者补。（本文自述补充的是 Hsu, Hu, Fisac 的 safety filter 综述等，见 §I；这一点对应本卡参考 N4_2024_hsu_safetyfilter 的内容，未再逐篇比对。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **RL 可达性 + Q-CBF 滤波器：只要黑箱仿真器就能学"证书 + 回退策略"**。原领域做法：定义失败集的边界距离 l(x)，用带折扣的安全 Bellman 方程和 SAC 学 Q，滤波约束不用显式动力学（§V-C）。→ 解决：高维、接触丰富、没有闭式模型的系统的安全证书。→ 搬到足式需要：仿真器足够可靠（接触、延迟）、有明确的失败集（摔倒、关节超限）、训练覆盖到部署时的故障范围。→ 对应 L5、L9、M11F、M12W。综述自己的足式例子："yielding safety filters that keep a 36-dimensional quadrupedal robot upright under strong human pulling forces"（§VII-B, p24；是仿真还是真机，本文 未核）。
- **事后概率验证 + "校准安全集体积"**。原领域做法：在证书内部采样 N 个初值，用滤波器闭环 rollout，数不安全轨迹，保形预测给出违规率上界；再报"校准后的安全集占可行域比例"作为证书质量指标（§V-E、§VI-B, Table III）。→ 解决：给学习型证书一个可复现的"有多可信、多保守"的数字（L6）。→ 搬到足式需要：定义"初值分布"=故障/负载/地形的范围，且部署分布与验证分布一致；作者自己指出分布一变保证作废（§VIII-B, p26）。→ L5、L6、L10。评测上还可借它区分"假安全"与"假不安全"两类错误："A false safe, in which a candidate certificate incorrectly classifies an unsafe state as safe, can directly compromise safety and is therefore detrimental"（§VI, p18）。
- **Backup CBF / 备份策略**。原领域做法：先给一个保守但肯定安全的"备份集 + 备份控制器"（例如 "a fail-safe maneuver (e.g., the set of all states with zero velocity and a controller that brings the system to rest)"，§IV-E, p12），在线推演扩大实际可用的安全集。→ 解决：输入有界下证书可行。→ 搬到足式需要：一个能从各种状态可靠收敛的备份控制器（如站立/蹲下/恢复技能）、可前向推演的模型、在线算力；综述承认备份策略本身是难题（§VIII-C）。→ M11F、L9、L5。
- **降阶模型证书 + 完整系统跟踪**。原领域做法：在单积分器/独轮车上设计证书，让高维机器人去跟踪（§IV-F），并已用于四足（§VII-B, p23）。→ 解决：高维证书无法直接合成。→ 搬到足式（尤其轮足的"底盘 = 独轮车/差速模型"）需要：跟踪误差有界且衰减够快；执行器故障下跟踪能力下降时，这个前提会被破坏（本条是本卡联想，综述没有讨论）。→ L12a、L5、M12W。
- **综述没有的内容（空白，供主编参考）**：actuator / damage 全文 0 次；故障只出现一处："Fault-tolerant formulations further address sensor faults and attacks in simulated mobile-robot navigation and spacecraft rendezvous"（§VII-B, p24，指传感器故障，且是仿真）。复合故障（L15）、轮足（M12W / L12a）、真机试错风险（L9）：**未提及**。
- **足式 / 运动相关词计数（R_ 版，全文含参考文献）**：legged 1（p13，"legged robots [110]"，该条参考文献是 Rudin 等 "Learning to walk in minutes ..."）；quadruped / quadrupedal 正文 9 次（p23 ×5：Fig. 8、Fig. 9 图注与正文；p24 ×3；p25 ×1：Fig. 12 图注）+ 参考文献 1 次（p29）；humanoid 1（p26）；locomotion 3（p24、p25、p26）；walking 正文 1（p23 "walking gaits"）+ 参考文献 1；biped / hexapod 0；wheel 0（轮足完全没有提及）。actuator 0，damage 0，fault 正文 2（p24，均指传感器故障）。

## 7. 可信度标注
- 引文全部来自 arXiv v1 PDF 的 pdftotext 阅读顺序版（R_），页码按换页符计数；写完后已逐条在 R_ 文本中检索核对（空白、大小写、连字符归一化）。
- 以下为转述、未加引号：§2 表格中各方法的"前提假设"列、案例结果数字（取自 Table II/III 与 §VI-C，数字已对照原表）、§VII-B 的应用描述。
- 不确定：作者单位与人名的逐一对应；该预印本是否已被期刊接收；Fig. 12 中四足 36 维例子是仿真还是真机；S_（layout）版对双栏正文行序混乱，未用于核对。
- 本卡未使用文中公式（提取时希腊字母丢失）。
