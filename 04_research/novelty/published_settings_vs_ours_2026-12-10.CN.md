# 五个已发表方法的原文设置与我们实现的逐项对照（2026-12-10）

## 0. 这份文档怎么做的

- **目的**：把文献方法按原文设置重跑（"文献方法先按发表版本跑"）。先查清原文到底怎么设，再逐项列出和我们实现的差别。
- **读原文**：5 个 Sonnet 子代理分头下载原文 PDF 和官方代码，抽取原句和出处。原文副本存在本机临时目录（`scratchpad/dl_*`，会话结束可能被清掉，需要长期保存请搬到 `01_papers/`）：
  - Yu 2018：arXiv 1801.08093 PDF，加官方仓库 `VincentYu68/SymmetryCurriculumLocomotion` master 分支（commit b50478f）的代码文本。
  - Mittal 2024：arXiv 2403.04359v1 PDF，加 rsl_rl v3.1.2 / v6.1.0 的 `ppo.py` 与 `symmetry.py`。
  - ACDR：arXiv 2111.10005v1。
  - ADAPT：arXiv 2312.17606v1。
  - Parkour in the Wild：arXiv 2505.11164v1。
  - Kickstarting：arXiv 1803.03835v1。
  - ReLimb：arXiv 2612.08960v1。
  - Qin 等：Biomimetics 2026（PMC 全文 PDF）。
- **我本人核对过的**（打开原文文本或渲染页面图像逐字看过）：
  - Yu：式 (5)–(7)、"w = 4"；官方代码 `sym_loss` 一行、`training_utils.py` 的 PPO 参数、`mlp_mirror_policy.py` 的初始化和 logstd。
  - Mittal：式 6 后那段"arbitrarily small"、"treated as a label"；图 3 变换表、图 4 / 图 5 图例（看的是页面图像）；rsl_rl 3.1.2 `ppo.py` 第 243–256、326–344 行。
  - ACDR：算法 1、式 (4)–(10)、图 2（页面图像）、附录 A 式 (14)–(17)、表 I。
  - ADAPT / Parkour：关键句用 grep 在原文文本里逐句确认（"twelve distinct teacher"、"basic behavior cloning"、"MSE loss instead"、"10.4 %"、"policy weights are frozen"、"initial standard deviation"）。
  - Kickstarting：式 (2)(3)、§2.1 关于 T0 的一段、表 2 全部行、§5.1.1 结论句。
  - ReLimb：§IV 全部（式 2、式 3、训练段）、§II 相关工作段。
  - Qin：λ_T(k) 那一句、guidance-off 的结果数。
- **只来自子代理、我没逐字核对的**：
  - ADAPT 式 (9) 采样规则的具体形式（抽取的文字是乱的）。
  - Parkour 关于算法 1 的细节。
  - Foxmere 等（arXiv 2610.10601）的公式。
  - Kickstarting 的 DBLP 记录。
- **我们这边**：读的是 `05_experiments/capability_map/cause_analysis_2026-12-07.CN.md` 的 §7.21、7.23、7.24、7.26、7.27、7.28、7.29、7.31。服务器上的代码这次没有重新打开。
- **约定**：
  - 原文没写的写"原文未给出"，不凭记忆补。
  - "是否一致"一列：**一致** / **不一致** / **无法比较**（任务本身不同）。

**名词**

| 名词 | 意思 |
|---|---|
| M | 左右镜像（带符号的置换） |
| S | 前后对换 |
| 均值动作 | 高斯策略的均值 μ，不是采样出的动作 |
| detach | 目标一侧不传梯度 |
| PBT | Population Based Training，种群式自动调超参 |
| DAgger | 学生自己走、老师在学生走到的状态上给标签的模仿学习 |

---

## 1. 镜像对称损失（Yu, Turk, Liu 2018）

**出处**：ACM TOG 37(4)（SIGGRAPH 2018），**正式发表**。arXiv 版页脚写明是 TOG 的作者版。官方代码 github.com/VincentYu68/SymmetryCurriculumLocomotion（README 指向本文）。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法（§7.24 `go2w_mid64hpml_s1`） | 是否一致 |
|---|---|---|---|
| 约束对象是均值动作：π(s) = Ψa(π(Ψo(s)))，"We overload the notation π to represent the mean action of the stochastic policy." | §5 式 (5)，p.144:6 | 用均值动作 | 一致 |
| 论文写法：L_sym = Σ_{i=0}^{B} ‖π(s_i) − Ψa(π(Ψo(s_i)))‖²，对样本**求和**，B = 20000（"We use 20,000 samples in all of our examples"） | §5 式 (6) | 对样本和动作维都**取平均** | 与论文式不一致 |
| 官方代码写法：`sym_loss = sym_loss_weight * U.mean(tf.square(pi.mean - pi.mirrored_mean))`，`U.mean` = `tf.reduce_mean`，对小批量里所有样本和动作维取平均 | `baselines/ppo1/pposgd_mirror.py`（存档副本第 145 行）；`tf_util.py` | 平均 | **与官方代码一致** |
| 权重 w = 4："L_PPO(θ) + w·L_sym(θ) … (w = 4)" | §5 式 (7) | 4.0 | 一致 |
| 所有环境都用 4.0：`training_utils.py` 里写死 `sym_loss_weight=4.0`；`learn()` 的默认值是 0.0 | `baselines/siggraph/training_utils.py` 第 73 行 | 4.0 | 一致 |
| 两边都传梯度：`pi.mean` 和 `pi.mirrored_mean` 共用同一组参数，没有 stop_gradient | `mlp_mirror_policy.py` 第 70–76 行 | 目标一侧 `.detach()`（照 rsl_rl） | **不一致** |
| 损失加在 PPO 策略损失上，一个 Adam：`pol_surr = -mean(min(surr1,surr2)) + sym_loss` | `pposgd_mirror.py` 第 149 行 | 每个小批量加在总损失上 | 一致 |
| 镜像作用在**已归一化**的观测上：`mirrored_obz = tf.matmul(obz, obs_perm_mat)` | `mlp_mirror_policy.py` 第 71 行 | 反归一化 → 镜像 → 再归一化 | 不一致（我们的更严格；对称的统计量下两者相同） |
| 和课程一起用："虚拟助手"课程，即骨盆上的 PD 侧向平衡力和推进力，逐步减到 0。论文对所有例子都用环境中心课程 | §4，§6 | 没有对应的课程 | 无法比较 |
| 只加镜像损失、不用课程（MSL）的基线 "typically learns to either fall slowly or stand still" | §6.3 | 我们就是只加镜像损失 | 原文没证明"只加镜像损失"本身有效 |
| 网络：3 层隐藏层 × 64，tanh；隐藏层 normc(1.0) 初始化，输出层 normc(0.01) | §6；`mlp_mirror_policy.py` 第 41–52 行 | mid64hp 结构；输出层 xavier_normal、gain 1e-4 | 不一致（初始化都很小） |
| 标准差与状态无关，每维一个 logstd，初值 0（σ = 1），不做镜像绑定 | `mlp_mirror_policy.py` 第 55 行 | 每维独立，σ 初值约 1.0 | 一致 |
| PPO 参数：每次迭代 2500 步 × 8 个 MPI 进程 = 20000；10 个 epoch；小批量 64；学习率 3e-4 线性下降；clip 0.2；熵系数 0；γ 0.99；λ 0.95 | `training_utils.py` 第 66–80 行（论文只写了 20000） | 4096 环境 × 24 步；5 个 epoch × 4 个小批量；自适应 KL 学习率 | 不一致 |
| 动作是关节力矩 | §3 | GRAM 的动作（位置目标等） | 无法比较 |

### (b) 照原文重做需要改什么

1. **去掉 detach**：镜像损失改成 `coef × mean((μ(Mo,Mc) − M·μ(o,c))²)`，两边都传梯度。这是唯一会改变梯度方向的差别。建议加开关 `GRAM_MIRROR_LOSS_NODETACH=1`，默认关。
2. **系数不变**，仍为 4.0、对样本和维度取平均。官方代码就是平均写法下的 4.0，所以**不需要**按论文式 (6) 的"求和"放大 B×维数倍。论文式和代码不一致，以能跑出论文结果的代码为准。
3. 其他保持 mid64hp 配方。PPO 超参改成 Yu 的 10 epoch / 小批量 64 / 固定线性学习率，等于换了整个训练配方，会把差别混进来，**不建议改**。

### (c) 不能直接照搬的地方

- **课程无法照搬**：Yu 的结论建立在"镜像损失 + 助力课程"一起用上；他们只加镜像损失的那组没学会走。我们的任务从头训练就能走，不需要助力，所以最接近的做法就是不加课程。报告时写明："原文的镜像损失从来没有在不配课程的情况下被证明有效。"
- **对称性前提**：Yu 的角色是严格左右对称的模型。我们的故障列表（64 组合 × 7 + 192 空）对左右镜像不封闭，坏掉的机器人本身不对称。这一点任何对称方法都绕不过，只能记录，不改。

---

## 2. 对称数据增广（Mittal 等，ICRA 2024；rsl_rl）

**出处**：ICRA 2024，**正式发表**（rsl_rl README 和 `Symmetry` 的文档字符串都这样引用）。本次读的是 arXiv 2403.04359v1。代码为 rsl_rl v3.1.2（本地实现对照的版本），最新是 v6.1.0，逻辑相同。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法（§7.21 A / augstd，`go2w_mid64hpaugstd_s1`） | 是否一致 |
|---|---|---|---|
| 比率用原样本的旧概率作分母：π_θ(K_g a \| L_g s) / π_θk(a \| s)，即"Eq. 6 keeps the action probability of the original samples" | §III-B 式 6 | 镜像一半复制原样本旧对数概率 | 一致 |
| 复制、不重算：old log-prob、target values、advantages、returns 都 `.repeat(num_aug,1)` | `ppo.py` v3.1.2 第 243–246 行 | 同 | 一致 |
| KL / 熵只在原样本一半上算：`mu_batch = action_mean[:original_batch_size]` 等 | 第 254–256 行 | 同 | 一致 |
| 小批量个数不变，每个小批量变成 num_aug 倍大 | 第 230–246 行 | 5 epoch × 4 小批量，24576 → 49152 | 一致 |
| 只增广时镜像损失只记录、不加：`else: symmetry_loss = symmetry_loss.detach()` | 第 343–346 行；v6.1.0 默认 `mirror_loss_coeff = 0.0` | 只记录 | 一致 |
| **四足任务用 4 元群**：ANYmal-Climb / ANYmal-Push 的变换是 "Identity, reflect-x, reflect-y, ↻180°"（状态和动作都是） | 图 3 表（页面图像核对） | **只用左右（2 元群）** | **不一致** |
| 推荐用小初始权重："the probability ratio term can be ignored in the case of randomly initialized policies with sufficiently small weights and bounded updates" | §III-B 末 | 输出层 gain 1e-4，初始镜像指标 0.0002 | 一致 |
| 增广和镜像损失可以一起用，但 "does not necessarily improve the performance"；图 5 用 aug + loss-0.2 缓解大初始权重的问题，"does not improve the performance" | §IV-C，§IV-D，图 4、5 图例 | 没有一起用 | 原文没推荐一起用 |
| 镜像损失系数试过 0.2 / 1.0 / 4.0；组合时用 1.0（CartPole、ANYmal-Climb） | 图 4 图例（页面图像核对） | （见第 1 节） | 无法比较 |
| 训练超参（环境数、步数、PPO 参数） | 全文未给出 | mid64hp 配方 | 原文未给出 |
| 四足任务都配了课程（Climb：A/B/C 三阶段；Push：目标逐渐变远） | §IV-A | 没有 | 无法比较 |
| 关于不稳定：用增广样本真实概率作分母的写法，"can be arbitrarily small for not perfectly symmetric policies, leading to instabilities"；"symmetry augmentation assumes that the rolled-out policy is sufficiently symmetric" | §III-B，§IV-D | 我们的 ISFIX（B）正是这种写法，约第 59 次 NaN | ISFIX 不是文献方法（§7.21 已记录） |

### (b) 照原文重做需要改什么

1. **改用全组增广**（§7.28 原设计的 `GRAM_SYM_AUG_GROUP=4`，不开 ISFIX）：每个小批量接上 M、S、M·S 三份副本，共 ×4。旧对数概率、价值、优势、回报复制 4 份，KL / 熵只用原样本那份。代码和单元测试已经有（§7.28，`.bak_1209aug4`），只差按"不开 ISFIX"跑一次。
2. **先核对 Isaac Lab 自带 ANYmal 增广函数生成几份**（服务器上 grep `velocity/mdp/symmetry`），确认它是 4 份（与论文表一致）还是 2 份，再定"原文设置"以哪个为准。本次没有核对这一项。
3. 其他保持 augstd 不变（它已和 rsl_rl 3.1.2 逐项一致）。

### (c) 不能直接照搬的地方

- **前后对换只是近似对称**：ANYmal 前后基本对称，论文把 reflect-x 当严格对称。Go2-W 前后腿安装、膝弯向、质心不同（§7.28 已记录）。ml4（全组镜像损失）的跟踪掉到 0.53，提示强加 S 有害。
  - 最贴近原文的做法仍是 4 元群增广：这是原文对四足的设置。
  - 同时保留现有的左右增广结果作为"只用真对称"的对照。两者都报，不挑。
- **我们的故障破坏了对称**：论文任务里机器人是对称的，只是任务对称。我们故障后的机器人不对称，且故障列表对镜像不封闭。这正是论文"rolled-out policy is sufficiently symmetric"这个前提不成立的情形。只能记录，没有更忠实的改法。
- **没有超参可抄**：论文没给训练超参，所以 mid64hp 配方就是最合理的选择。

---

## 3. 由难到易的自适应故障课程（ACDR，Okamoto, Kera, Kawamoto）

**出处**："Reinforcement Learning with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control"，arXiv 2111.10005（2021-11-19），备注 "submitted to the IEEE"。**没有找到正式发表版**（子代理查了 Semantic Scholar、Crossref；本组 12-09 的引用核对结论相同）。没有官方代码。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法（§7.26 `GRAM_FF_H2E=1`，PHC50 / PPC50） | 是否一致 |
|---|---|---|---|
| 故障模型：故障执行器输出乘系数 k，o′ = k·o，"k = 0.0 means that the actuator cannot be controlled" | §III-B 式 (4) | 电机完全失效（kdead），没有连续的 k | **不一致** |
| 每回合随机选一条腿 l ~ Uni{0,1,2,3}，"The leg l is broken at the beginning of each training episode"；k ~ Uni(L,U) | §III-C 式 (5)(6)，算法 1 | 每回合按类别比例抽坏法（整腿 / 坏 1–4 个），一半回合第 0 步坏、一半在 1–750 步之间坏；约 28.5 % 回合不坏 | 不一致 |
| 一次只坏一条腿（Ant 每腿 2 个执行器）；同一条腿的两个执行器是否都乘 k，原文没有明说 | 式 (5)，算法 1 | 多电机组合，跨腿 | 无法比较 |
| **由难到易**：区间从 [0.0, 0.0] 开始，上下界一起加 ΔU = ΔL = 0.01：U ← U + ΔU，L ← L + ΔL（式中写成 V，是原文笔误） | §III-C 式 (10) | 从"只有坏 3 个、坏 4 个各 0.5"开始，线性过渡到标准比例 | **不一致**（见下） |
| 区间宽度始终为 0（上下界同步移动）：训练分布是一个逐步移动的 k 值，不是逐渐变宽的区间。图 2 中 ACDR_h2e 是一条从 0 升到约 1.5 的窄带 | 式 (10)，图 2（页面图像核对） | 我们是逐渐混入的类别比例 | 不一致 |
| **结束点是最容易的状态**：k 一直升到约 1.5（比正常的 1.0 还强），训练结束时练的是"比健康还强"的腿。图 2 约 1.4e7 步到 1.5 | 图 2；附录 A 中 k_max = 1.5 | 结束在标准混合比例（仍含坏 3、坏 4） | **不一致** |
| **自适应规则**：每回合累计回报 g 放进缓冲区 D；\|D\| ≥ m 时取平均 ḡ；ḡ ≥ g_th 就移动一步，并令 g_th ← ḡ；D 清空 | 算法 1 | 按迭代次数线性，不看回报 | **不一致** |
| m、g_th 初值、检查间隔 | 原文未给出 | — | 原文未给出 |
| 线性对照 LCDR：分 N = 11 段，每段移动 δ = k_max/(N−1) = 0.15，起点 [0,0]（h2e） | 附录 A 式 (14)–(17) | 我们的线性过渡更像 LCDR h2e，但对象不同 | 部分相似 |
| 总训练步数 T | 原文未给出（图 2 横轴约 1.6e7 步） | 5000 次 × 4096 × 24 ≈ 4.9e8 步 | 无法比较 |
| 环境 / 算法：Gym Ant-v2（MuJoCo），PPO；actor、critic 各 2 层 × 64、tanh；学习率 0.00022，horizon 128，小批量 4，epoch 4，clip 0.2，γ 0.99，GAE 0.95，VF 系数 0.5，熵系数 0.01 | §IV-A，表 I | Go2-W、Isaac、mid64hp / pphp 配方 | 无法比较 |
| 奖励改过：r = v_fwd − 1e-6‖u‖² − 1e-3‖f_impact‖² + s | §IV-D 式 (12)(13) | 我们的奖励 | 无法比较 |
| 对照与结论："ACDR h2e achieves the highest performance in all cases"；h2e 在 ACDR 和 LCDR 里都好过 e2h；"UDR is inferior to the Baseline"。没有数值表，只有柱状图，5 个种子 | §IV-B | 我们的对照是均匀混合（PHS50 / PHP50） | — |
| 原文的解释：e2h 训练末期停在 k ≈ 0 会让走路能力退化，"it is preferable to avoid training at k = 0.0" | §IV-D | — | — |

### (b) 照原文重做需要改什么

1. **课程变量改成连续的力矩系数 k**：被选中故障电机的输出（力矩或执行目标）乘 k，k = 0 即现在的"坏"，k = 1 即健康。
   - 需要在 `fault_family.py` 加一个部分失效模式。现在只有 kdead / sets，要在服务器上确认有没有现成的部分力矩缩放。
2. **每回合怎么选故障**：
   - 回合开始时，从我们的标准故障类别比例里抽一个坏法（保留多电机这一层）。
   - 坏法里所有电机共用一个 k ~ Uni(L, U)。
   - 坏的时刻：原文是"回合开始就坏"。我们要么设 `GRAM_FF_ONSET0=1`，要么保留现有的坏的时刻分布，作为一个明确记录的改动。
3. **区间**：从 [0, 0] 开始，每次触发时 L、U 同时加 0.01，上限 1.5。原文没写上限，1.5 来自附录 A 的 k_max 和图 2。
4. **触发规则**：
   - 每结束 m 个回合，取它们的平均回报 ḡ；ḡ ≥ g_th 就移动区间并令 g_th ← ḡ；然后清空缓冲区。
   - m 和 g_th 初值原文没给，需要我们定，并写明是自定的。建议 m = 4096（一批回合），g_th 初值 = −∞（第一次检查必移动，之后照棘轮规则）。
5. **"有没有不坏的回合"**：
   - 原文每回合都有一条腿受 k 影响，没有单独的健康回合；k ≥ 1 时等于健康或更强。
   - 忠实做法是去掉单独的"不坏"比例。如果要保持跟踪能力可比，就保留 28.5 % 的不坏回合，作为明确记录的改动。
6. 另跑一条 LCDR h2e（11 段线性，同样的 k 变量），作为原文自带的线性对照。

### (c) 不能直接照搬的地方

- **原文没有多执行器故障**：原文是一条腿、连续系数，我们是多电机、完全失效。
  - 最忠实的移植是"保留我们的故障类别，难度变量改成 k"。这样"由难到易"的含义和原文一样（从完全失效到正常甚至更强）。
  - 我们现在的"坏 3/4 个 → 标准比例"换的是另一个轴（坏的电机个数），并不是 ACDR。§7.26 的结果（共用 actor 没差别，普通 actor 有害）**不能**算作"ACDR 不适用于我们"的证据，只能算"一个由难到易的类别课程"的结果。
- **训练结束时练的是最容易的**：原文 h2e 的最后阶段 k 接近 1.5，评估却在 k ∈ [0, 0.5]，说明原文的好结果不依赖于训练末期见到难的故障。照搬这一点在我们这里有风险：最后阶段完全看不到坏 3、坏 4。但这是原文设置，应该照跑，再看结果。
- **规模差很多**：原文约 1.6e7 步，用 0.01 的步长走约 150 步到 1.5。我们约 4.9e8 步，按回报棘轮可能很快走完，也可能卡住。所以要记录 [L, U] 随迭代的轨迹（每 100 次打一行），这是判断课程是否真的起作用的唯一依据。

---

## 4. 专家老师 → 一个学生：ADAPT 与 Parkour in the Wild

**出处**：

| 论文 | 发表情况 |
|---|---|
| ADAPT：Wu, Dong, Lai, Yu, Wen，"Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios" | DAI '23（ACM），DOI 10.1145/3627676.3627686，**正式发表**；本次读 arXiv 2312.17606v1。代码 github.com/WentDong/Adapt（只看了仓库首页） |
| Parkour in the Wild：Rudin, He, Aurand, Hutter | 本次读 arXiv 2505.11164v1。12-09 本组用 Crossref 核对过：IJRR 网络首发 2026-06-03，DOI 10.1177/02783649261455067，即**正式发表**（卷期页未分配）。这次子代理没搜到，我没有重新查 Crossref |

**先说清楚**：我们 §7.27 / §7.29 的"老师指导"（PPO 微调时加 β × 平方差）**在结构上不是 ADAPT，也不是 Parkour**：

- ADAPT 是纯离线模仿，没有 RL。
- Parkour 是 DAgger 蒸馏之后再做纯 RL 微调，微调时没有老师项。
- 我们的做法最接近 Kickstarting（第 5 节）。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法（§7.27 h、§7.29 g、§7.31 i） | 是否一致 |
|---|---|---|---|
| **ADAPT** 老师数：12 个，"Each policy corresponds to one of the twelve scenarios that one joint actuator degrades to some extent"，每个关节一个 | §4.2 | 1–2 个老师（bFL：FL 膝 + 轮；aFL：FL 大腿 + 膝），镜像管右腿 | 不一致 |
| ADAPT 老师怎么训：从头 PPO + 域随机化，以 AMP 为基础（加风格奖励）；退化率 d ∈ [0,1] 作为特权输入；(512,256,128) MLP；3000 次；4096 环境 | §4.2，附录 A.2 | 从通用模型 model_9999 接着练 1500 次，单一固定坏法，第 0 步坏 | 不一致 |
| ADAPT 蒸馏：离线行为克隆，"We adopt an offline training approach similar to Gato … utilizing basic behavior cloning"；MSE："we adopt MSE loss instead because of the continuous action space"；数据由老师采集，每个老师 N = 20000 条轨迹 × T = 500 | §4.3，§4.4 式 (11) | 在线：学生自己 rollout，PPO 小批量上对选中样本加 MSE | **不一致** |
| ADAPT 蒸馏时有没有 RL / 之后有没有微调 | 没有 RL 阶段（§4.4，图 2） | PPO + 老师项同时 | **不一致** |
| ADAPT 学生：Decision-Transformer 式（上下文长 K = 20，6 个 block，1.2M 参数），输入含退化率 d | §3.3，§4.4，附录 A.2 | mid64 / pphp 的 MLP + 上下文编码器（上下文里有真实健康状态） | 不一致（"学生知道哪坏了"这一点相似） |
| ADAPT 蒸馏目标是均值还是采样动作 | 原文未给出 | 均值 | 原文未给出 |
| **Parkour** 专家数：9 个（walk、climb、climb down、jump、crouch + low wall、stepping stones、beams、boulders） | §2.1，表 4 | 1–2 个 | 不一致 |
| Parkour 专家训练：每个地形单独 RL，"specialized curriculum, reward-tuning, and training procedure"，带对称增广；可以从别的专家初始化（low wall 从 climb 初始化）；专家用高程图（相对学生的深度图是特权） | §2.1，表 3 | 从通用模型接着练 | 部分相似 |
| Parkour 蒸馏：在线，"similar to the DAgger algorithm"；**学生 100 % 自己走**："The student's actions are sent to the simulation while the student's observations and the expert actions are collected"；按地形指派专家 | §2.2，算法 1 | 学生 rollout（相似），按真实坏法指派老师（相似） | 部分一致 |
| Parkour 蒸馏损失：Σ_t (π_student(o) − a_expert)²，纯监督，**不含 RL**；rollout 时动作加零均值高斯噪声（σ 原文未给出） | §2.2 | MSE（16 维求和、对选中样本平均）**加在 PPO 损失上** | **不一致** |
| Parkour 覆盖面：所有机器人都有专家（每个地形一个），蒸馏阶段每个样本都有标签 | §2.2 | 只有老师坏法上的样本有标签，其余样本只有 PPO（e 加了锚） | **不一致** |
| Parkour 微调：纯 RL，"During this phase, there is no supervision from experts"；三件事：基础策略对动作噪声稳健、保守的 RL 超参、critic 预训练（"an initial phase of the RL training where the policy weights are frozen"）；"reducing the initial standard deviation" | 图 2/3 图注，§2.3 | 没有冻结 actor 的 critic 预热；β 常数或 500 次衰减 | **不一致** |
| Parkour 结果：蒸馏后平均成功率比专家低 10.4 %；微调后 "on average … 3.1% higher than the corresponding expert" | §3.1，表 4 | — | — |
| 蒸馏项权重的时间表 | ADAPT：没有 RL，不适用；Parkour：蒸馏和微调分两段，硬切换 | β = 1 常数，或 500 次线性降到 0 | 不一致 |

### (b) 照原文重做需要改什么

**ADAPT 式（离线行为克隆，无 RL）**

1. **老师**：给训练分布中的每一类故障配一个老师。至少按"腿 × 故障类型"分组，例如每条腿的整腿 / 膝 + 轮 / 大腿 + 膝……，加上健康时用的通用模型。每个老师用自己负责那一类的随机组合训练，退化程度要多样。ADAPT 的老师见 d ∈ [0,1]；我们是全坏，对应"只练这一类"。
2. **采集**：每个老师在自己的故障类别下 rollout，存 (观测, 上下文, 老师均值动作)。规模按 ADAPT 的"每老师 N 条 × T 步"等比缩小，并写明缩小倍数。
3. **学生**：用现有 actor 结构从头训练（或从通用模型初始化，二选一并写明）。损失只有 MSE(学生均值, 老师动作)，**不加 PPO**，学生始终能看到上下文（真实健康状态）。
4. 评估同 B2 / S3。

**Parkour 式（DAgger 蒸馏 → 纯 RL 微调）**

1. **专家**：覆盖整个训练分布，每个故障类别一个专家。至少要覆盖 B2 的各类，否则蒸馏阶段有样本没标签。健康 / 未覆盖的样本用通用模型 pphpshare model_9999 当"walk 专家"。
2. **蒸馏**：
   - 学生从头或从通用模型开始，100 % 由学生 rollout，动作加高斯噪声（σ 自定，建议取 PPO 当前 σ）。
   - 按每个环境的真实坏法查专家，存 (学生观测, 专家均值动作)。
   - 每轮只用 MSE 训练，**不加 PPO**，直到 MSE 平台。
3. **微调**：
   - 先冻结 actor，只训 critic N 次（N 自定，例如 200 次，直到价值损失平台）。
   - 然后放开 actor，用纯 PPO，**不留任何老师项**。初始 σ 调小（例如 0.5，原文未给值），学习率保守（例如固定 1e-4 或自适应 KL 的 desired_kl 减半，原文未给值）。
4. 所有"原文未给值"的地方都写明是自定。

### (c) 不能直接照搬的地方

- **ADAPT 的故障是单关节部分退化**（12 种场景），我们是多电机全坏的组合（数十种）。每类一个老师的成本很高。
  - 最忠实的做法：按"故障类别"而不是"具体组合"配老师。用 S3 的类别 a/b/e/f/g 加 B2 的坏 1–4 类，大约 8–12 个老师，数量与 ADAPT 同级。
  - 镜像侧用 M 复用，我们已有这个机制。
- **Parkour 的专家各管一个地形，地形之间不重叠**；我们的故障类别有包含关系（坏 3 个包含坏 2 个的子集）。指派规则要写死：按真实坏法的精确匹配找专家，找不到就用通用模型。
- **两者都没有"在已训练好的通用模型上用老师项微调"这一步**。我们 §7.27–7.31 的结果（常数 β 伤害没练过的坏法；逐渐减弱能去掉伤害）应归到 Kickstarting 一类（第 5 节），不能写成"ADAPT / Parkour 在我们这里的结果"。
- 已有的旁证（我们的数，不是原文）：常数 β 时没练过的情形 a 从 0.656 掉到 0.50 左右。这和 Parkour 说的"专家在相似状态给出不同动作使模仿病态"、以及 Kickstarting 说的"常数权重会停在老师附近"方向一致，但这只是我的类比，未验证。

---

## 5. 训练中逐渐减弱的老师模仿项（我们叫"引导渐弱"）

### 5.1 能找到的出处

| 来源 | 是否同行评审 | 机制 | 本次核对 |
|---|---|---|---|
| Schmitt 等，"Kickstarting Deep Reinforcement Learning"，arXiv 1803.03835（DeepMind） | **没有找到同行评审版**。DBLP 只有 CoRR（arXiv）条目；本组 12-09 的核对结论也是"无" | RL 损失 + λ_k × 老师与学生策略的交叉熵，λ_k 降到 0 | 我本人读了 §2、§4、§5 |
| Qin, Hu, Zhu，"Terrain-Height-Blind Quadrupedal Locomotion Through Privileged Teacher–Student Learning and a Shared Gait-Structured CPG"，Biomimetics 2026, 11(9), 677（MDPI） | **同行评审期刊** | L_actor = c_PPO(k)·L_PPO + λ_T(k)·E‖μ_θ − a_teach‖²/n_a；λ_T 线性**下降但不到 0**，PPO 权重同时上升；Go2，仿真 | 我核对了调度那一句和结果数 |
| Foxmere 等，arXiv 2610.10601 | 预印本（"submitted to the IEEE"） | L_PPO − λ L_BC，λ 两段常数（1.0 → 0.25），**刻意不降到 0** | 只来自子代理 |
| Parkour in the Wild | 正式发表（IJRR） | 微调时**没有**蒸馏项 | 我核对了 |
| ReLimb | 预印本 | 老师混进**执行的动作**，不是损失项（见第 6 节） | 我核对了 |

**结论**：

- "老师模仿项加在 RL 损失上、权重降到 0"的原始出处是 Kickstarting，**只有 arXiv 版**。
- 在腿足机器人上用"RL 损失 + 权重随训练下降的老师 MSE"、且经过同行评审的，本次只找到 Qin 等（Biomimetics 2026），而且它的权重不降到 0。
- 子代理另外提到 DAPG（演示项权重衰减，操作任务），我们没读原文，不作依据。

### 5.2 对照表（以 Kickstarting 为原文）

| 原文设置 | 出处 | 我们的做法（§7.29 f / g，§7.31 i） | 是否一致 |
|---|---|---|---|
| 损失：l_kick = l_RL + λ_k H(π_T(a\|x_t) ‖ π_S(a\|x_t;ω))，交叉熵（等价于 KL，差一个常数） | §2.1 式 (2)，§2.2 式 (3) | β × Σ_维(μ_S − μ_T)²，对选中样本平均，只比均值 | **不一致**（对高斯策略，KL 含 (μ_T−μ_S)²/(2σ_S²) 和 σ 的项；我们不管 σ，也不除以 σ²） |
| 轨迹由学生产生："x is a trajectory generated by following the student policy" | §2.1 | 学生 rollout（PPO 缓冲区） | 一致 |
| 每个样本都有老师（单老师时老师管全部任务；多老师时每个任务有自己的专家，任务已知） | §2.3，§4.2，§5.2 | 只有老师坏法（含镜像）上的样本有老师项，其余样本没有 | **不一致** |
| 学生从头训练（"large student from scratch"） | §5.1 | 从已训练好的通用模型 model_9999 微调 | **不一致** |
| 权重调度：主方法用 PBT 自动调；手工调度对照中**线性 1→0** 最好：1→0 在 1B 帧（共 10B）得 59.4，2B 得 60.8；常数 1 得 41.2，"constant schedules … plateau near the teacher's final performance"；"it is important to reduce this weight quickly" | §2.3，§5.1.1，表 2 | β 从 1 线性降到 0，用 500 次（共 1500 次微调） | 形式一致（线性 1→0）；比例不同：原文 10–20 %，我们 33 % |
| 多老师：每个老师一个 λ_k^i = λ_k·ν_k^i，由 PBT 调 | §4.2 | 所有老师共用一个 β | 不一致 |
| 熵正则保留在 l_RL 里 | §2.2 | PPO 熵项照旧 | 一致 |
| 算法：IMPALA（V-trace），DMLab-30 | §4 | PPO，Go2-W | 无法比较 |

### (b) 照原文重做需要改什么

1. **损失改成 KL**：对选中样本，KL(π_T ‖ π_S) = Σ_维 [log(σ_S/σ_T) + (σ_T² + (μ_T − μ_S)²)/(2σ_S²) − ½]，σ 用当前学生的 σ 和老师自己的 σ。这个式子是我从 Kickstarting 的交叉熵推到高斯情形的，原文是离散动作。
2. **每个样本都要有老师**：老师没覆盖的样本（健康、坏之前、其他坏法）用通用模型 model_9999 当老师。代码已有 `GRAM_TEACH_ANCHOR`，但现在锚和专家是两个 β。按 Kickstarting，二者应**共用一个 λ 并一起衰减**，即"锚 + 逐渐减弱"。e1 只用了常数锚、没有衰减。
3. **衰减长度**：按原文最好的比例，在总训练量的 10–20 % 内降到 0。1500 次微调对应 150–300 次。我们现在的 500 次可以保留作对照。
4. **从头训练的版本**（最贴近原文）：学生从随机初始化开始，用 pphpshare 配方，老师 = 通用模型 + 专家（每个样本一个老师），KL 项 λ 从 1 线性降到 0，用总迭代的 10–20 %（例如 10000 次里 1000–2000 次）。

### (c) 不能直接照搬的地方

- **原文是离散动作的交叉熵**，我们是连续高斯。KL 是最直接的推广；MSE 只等于"σ 固定且相等"时的 KL 乘一个常数。
- **原文是"老师加速从头训练"**，我们是"把专家的本事加进已训练好的通用模型"。用途不同，所以"从通用模型微调 + 逐渐减弱"是**我们自己的组合**，报告时不能写成"Kickstarting 的原设置"。上面第 4 条"从头训练"才是原设置。
- **PBT** 要多个种群成员并行，探索阶段不做（见探索阶段不做多种子的约定）。用原文表 2 里最好的手工线性调度代替，并写明原因。

---

## 6. 镜像平均的策略输出（ReLimb）

**出处**：Chen 等，"ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot"，arXiv 2612.08960v1（2026-12-05）。**预印本**，自述 "preliminary version"，完整版待后续修订。代码 github.com/Drgon-li/ReLimb（只在搜索结果里看到，没打开）。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法（§7.23 `GRAM_MIRROR_AVG=1`，MAV5k；§7.30 PAV） | 是否一致 |
|---|---|---|---|
| 平均公式：μ(o) = ½[g(o) + R_a g(R_o o)]，"With g the actor network, input normalization included" | §IV 式 (2) | actor 均值 = ½[π(o, enc(c)) + M π(Mo, enc(Mc))]，反归一化 → 镜像 → 再归一化 | 一致 |
| 只对 actor："we average the actor over the mirror group" | §II，§IV | 只对 actor | 一致 |
| critic 是否平均 | 原文未给出（只写 "a privileged critic"） | critic 不变 | 原文未给出 |
| critic 用特权信息 | §IV "Training" | critic 观测 = actor 观测 | **不一致** |
| **标准差左右绑定**："mirrored joint pairs share the standard deviation σ" | §IV | 每维独立的 σ，没有绑定 | **不一致** |
| 训练和部署都用平均后的策略（部署只运行学生网络） | 式 (2)，图 2 图注 ⑥ | 训练和 ca_eval 都用；训练中验证阶段（没有原始上下文时）退回普通均值 | 基本一致 |
| **只练左侧**："Every permanent single-leg damage class is trained on the left side only (FL or RL), and no mirror class is trained." | §IV "Training" | 两侧都练（故障列表对镜像不封闭） | **不一致** |
| **还有老师（动作混合，不是损失项）**：在一组固定的"难情形"中一半回合执行 a = β·ā_T + (1−β)·a_S；只存 a_S 和它的对数概率，"the PPO loss stays unchanged"；β "starts high, falls when guided episodes succeed, and rises when they fail"；老师是带模拟器状态的特权策略，"trained with PPO from scratch alongside the student" | §IV 式 (3)，§II "the student's loss has no imitation term" | 没有老师 | **不一致**（缺一个组件） |
| 还有故障估计头：两个线性头估计每条腿截断程度、每个电机是否失力，训练时用真实损伤监督 | §IV | 我们的 GRAM 上下文编码器 / 鲁棒分支（不同机制） | 不一致 |
| 输入：最近 5 帧（0.1 s）本体感受 + 16 个电机在线标志 | §IV | GRAM 历史 + 上下文 | 不一致 |
| 训练：从随机初始化开始，PPO，MuJoCo Warp，23000 次更新；域随机化：连杆质量 / 惯量 ×0.90–1.11，力矩上限 ×0.85–1.05 | §IV | 从头开始，5000 次（MAV）/ 10000 次（PAV） | 不一致 |
| 机器人：自制四足轮腿，每腿 大腿 / 小腿 / 转向 / 轮 4 个关节，16 个电机；故障是截肢（截断等级 1–4）、失力、断电 | §III | Go2-W，电机完全失效 | 无法比较 |

### (b) 照原文重做需要改什么

1. **绑定标准差**：σ_i 与 σ_{M(i)} 共用一个参数。实现上，log_std 参数只保留每一对的一份，按 M 展开。对 Go2-W 的 16 维：FL↔FR、RL↔RR 各对应关节共用。
2. **critic 加特权信息**：critic 观测加上真实健康状态，以及环境里已有的特权量（摩擦、外力等）。这是 ReLimb 写明的；这次我没有核对 GRAM 环境里有哪些特权量可用。
3. **只练左侧**（可选，作为与原文一致的版本）：训练故障列表只保留 FL / RL 侧的单腿故障类别，不练右侧，评估两侧。两腿故障怎么处理，原文没写清（只说单腿只练左侧），保持现有列表。
4. **老师（动作混合）**：这是 ReLimb 的另一个组件，**不属于"镜像平均"本身**。如果要复现"ReLimb 全方法"，需要：
   - 特权老师与学生同时从头训练。
   - 在固定的难情形（例如 B2 坏 3 / 坏 4 的若干类）中一半回合执行混合动作。
   - β 按成功率升降。β 的升降步长和"成功"的阈值原文未给出（初版论文），需要自定并写明。
5. 镜像平均本身的公式已经一致，不用改。

### (c) 不能直接照搬的地方

- **原文是预印本初版**：β 规则、critic 是否对称、超参都没给全。所以"照原文重做"只能做到 1–3 项；第 4 项有大量自定参数。
  - 建议把**"镜像平均"（1–2 项）作为对称基线**，"ReLimb 全方法"另列，并注明是按初版论文、缺参数时由我们定。
- **故障形式不同**（截肢 vs 电机失效），**输入不同**（在线标志 vs 我们的上下文）。镜像平均对这些不敏感，可以直接用。
- **"只练左侧"是 ReLimb 用来证明对称迁移的实验设计**。我们想比的是"同样训练分布下谁更好"，所以主对照仍应两侧都练；"只练左侧"作为附加检验。

---

## 7. 总表（一页）

| # | 方法（发表状态） | 我们和原文一致的地方 | 主要差别（按影响大小） | 照原文重做最少要改的 | 改完是否等于原文 |
|---|---|---|---|---|---|
| 1 | 镜像损失，Yu 2018（TOG，正式） | 均值动作；w = 4；对样本和维度取平均（与官方代码同） | ① 我们 detach 目标一侧，原文两边传梯度；② 原文始终和助力课程一起用，只加损失的那组没学会；③ PPO 超参不同 | 去掉 detach | 去掉课程这一项除外，基本等于；课程在我们任务里无对应 |
| 2 | 对称增广，Mittal 2024（ICRA，正式）+ rsl_rl | 比率分母、复制的量、KL / 熵只用原样本、系数 0、小初始化，与 rsl_rl 3.1.2 逐项一致 | ① 原文四足用 4 元群（恒等、左右、前后、180°），我们只用左右；② 原文假设机器人本身对称 | 跑 4 元群增广（不开 ISFIX）；先核对 Isaac Lab ANYmal 增广函数生成几份 | 等于原文设置；但前后对 Go2-W 只是近似对称 |
| 3 | ACDR（arXiv，未见正式版） | 都是"由难到易" | ① 原文变的是连续力矩系数 k，我们变的是坏电机个数；② 原文区间宽度为 0、从 k=0 一直移到 1.5（结束在比健康还容易），我们结束在标准混合；③ 原文按回报棘轮自适应，我们按迭代线性 | 新增部分力矩系数 k；k ~ Uni(L,U)，从 [0,0] 起每次 +0.01 到 1.5；每 m 回合按平均回报 ≥ g_th 触发 | m、g_th 初值、上限需自定；我们的 §7.26 **不是** ACDR |
| 4 | ADAPT（DAI'23，正式）/ Parkour in the Wild（IJRR，正式） | 学生知道真实坏法（像 ADAPT 的 d）；按坏法指派老师（像 Parkour 按地形）；学生 rollout（像 Parkour） | ① 两者都不在 PPO 损失里加老师项：ADAPT 纯离线行为克隆，Parkour DAgger 后纯 RL；② 老师覆盖整个训练分布（12 个 / 9 个），我们 1–2 个；③ Parkour 微调前冻结 actor 预热 critic、调小初始 σ | ADAPT 式：每类故障一个老师 → 老师采集数据 → 纯 MSE 训练学生；Parkour 式：全覆盖专家 → 纯 MSE 的 DAgger → 冻结 actor 预热 critic → 纯 PPO | 老师数可以做到同级；σ、学习率、预热长度原文未给 |
| 5 | Kickstarting（arXiv，未见正式版）；腿足上的同行评审例子：Qin 等 2026（Biomimetics，权重不降到 0） | 学生 rollout；权重线性 1→0；熵项保留 | ① 原文学生从头训练，我们从已训练好的通用模型微调；② 原文每个样本都有老师项，我们只给老师坏法的样本；③ 原文是交叉熵 / KL，我们是均值 MSE；④ 原文最好的衰减占总训练 10–20 %，我们 33 % | KL 损失；没老师的样本用通用模型当老师、共用 λ 一起衰减；衰减长度 10–20 %；另加"从头训练"版本 | 从头训练版本等于原文设置（PBT 用手工线性代替）；"微调 + 衰减"是我们的组合，不是原文 |
| 6 | ReLimb（arXiv 初版预印本） | 平均公式、只对 actor、输入归一化在内 | ① 原文左右成对关节共用 σ；② 原文 critic 用特权信息；③ 原文还有动作混合式的老师（β 按成功率升降），不是损失项；④ 原文只练左侧 | 绑定 σ；critic 加特权信息；（全方法）加动作混合老师 | 1–2 项可做到；老师部分原文参数不全，只能近似 |

**对已有结论的影响**（只说哪些说法要改口，不改数）：

- §7.26 的"由难到易课程"应改称"由难到易的类别课程（自设）"，不能写成"ACDR 在我们这里没用"。
- §7.27–7.31 的"老师指导 / 逐渐减弱"应归到"Kickstarting 式（有改动：从通用模型微调、只指导部分样本、MSE）"，不能写成"ADAPT / Parkour 的做法"。
- §7.21 augstd 和 rsl_rl 一致，但和论文的四足设置（4 元群）不一致。"标准增广崩了"这个结论只对"只用左右"成立。
- §7.24 镜像损失和官方代码的系数、平均写法一致，差 detach 和课程。

---

# 追加（12-10 协调者第二次要求）：不给故障信息的随机关节失效训练，以及按分数采样

## 0'. 这部分怎么做的

- **读原文**：两个 Sonnet 子代理下载原文和官方代码，原文副本在 `scratchpad/dl_rjm/` 和 `scratchpad/dl_plr/`。
  - CeIRL：PMLR v305 的 PDF。
  - Kim 等：arXiv 2403.00398v1。
  - PLR：arXiv 2010.03934，页眉是 ICML 2021 版；官方仓库 `facebookresearch/level-replay` 的 `level_sampler.py`、`arguments.py`、README。
  - LP-ACRL：arXiv 2601.17428。
  - Rudin 等 CoRL 2021。
- **我本人核对过的**：
  - Kim 等：§III-B 掩码一段、式 (2)(3)、§III-D 课程一段、"H is set to 30"、表 II 全表（页面图像，子代理按乱序文字读出的数有几处是错的，下表以我读的图像为准）、§IV-A "publicly unavailable"。
  - CeIRL：表 1 全部 48 个数、§4.2 "41.7% and 61.5%"、"H_{t−1} = [O_{t−5}, …, O_{t−1}]"、§3.1 课程一句、§4.1 "Under the same random joint mask training processing"、附录 "no prior information … about leg damage"。
  - PLR：式 (1)–(4)、§3 回放决定一段、"Unless otherwise indicated, PLR refers to … L1 value loss"、附录 A.1 "most pronounced gains at β = 0.1 and ρ = 0.1"、图 9 图注；`arguments.py` 的默认值。
  - LP-ACRL：式 (5)–(7)。
- **只来自子代理的**：
  - CeIRL 图 7 里的网络尺寸和 critic 输入（子代理看的图像，我没看）。
  - CeIRL 表 3 的 PPO 参数（文字错位，对应关系不确定）。
  - PLR 代码的行号细节。
  - Rudin 2021 地形课程那句原文。
- **我们这边**：读的是 `cause_analysis_2026-12-07.CN.md` §5.0、§5.1（kdead 分布）、§6.2（P2）、§6.4（P4）、§7.31 (j)。

---

## 7. 不给故障信息的随机关节失效训练（"Random-Joint-Masking 类"）

### 7.1 出处

| 论文 | 发表 | 和"不给故障信息"的关系 |
|---|---|---|
| Kim, Shin, Kim，"Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking" | **ICRA 2024**（pp. 9751–9757，CeIRL 参考文献 [10] 这样写；我没有查 IEEE Xplore 或 Crossref）；Unitree Go1，Isaac Gym | 完整方法**给**策略一个估计的关节状态（关节状态估计器：老师看真实掩码，学生用历史蒸馏）。只有消融列 "+Masking"（在 Rudin 等的 legged_gym 策略上只加掩码）是"不给信息"。原文："the agent didn't know about the current joint conditions" |
| Fu, Zhang, Yang, Yan, Cao, Gao，"Contrastive Forward Prediction Reinforcement Learning for Adaptive Fault-Tolerant Legged Robots" | **CoRL 2025**，PMLR 305:3285–3303 | 策略输入不含掩码（只有观测历史 + 估计量）；critic 输入有掩码（图 7a，只来自子代理）；掩码还用作对比损失的标签。论文里没有出现 "CeIRL" 这个缩写，它只在课题组网页上出现 |

**"Random-Joint-Masking"这个名字的来源**：

- 名字来自 Kim 等。CeIRL 的唯一对照是 "DreamWaq with RJM"，原文："Under the same random joint mask training processing, the proposed training framework significantly outperforms DreamWaq"（§4.1）。
- CeIRL 没有定义 RJM 的具体做法，也没说它是不是照 Kim 等实现的。
- 所以"不给故障信息的 RJM 基线"在已发表文献里**只有两处**：Kim 等的 +Masking 消融列，和 CeIRL 的 DreamWaq + RJM 对照。两处的注入细节都不全。

### 7.2 (a) 对照表

| 项目 | Kim 等 ICRA 2024（原文） | CeIRL CoRL 2025（原文） | 我们 P2（§6.2，`domain_rand` + kdead） | 是否一致 |
|---|---|---|---|---|
| 失效形式 | 期望力矩置 0，**同时把该关节的动作也置 0**："randomly sets joint torque as zero … and also sets the predicted action value of masked joint position as zero"（§III-B 式 (2)(3)）。文中还说可以模拟 "zero torque and locking up"，但式子只定义了置零 | 训练用的形式原文未给出。测试了 Zero Torque 和 Lock Joint；§4.2 说从 Zero Torque 到 Lock Joint 是 "zero-transfer"，所以推断训练只用了零力矩（是推断，不是原文） | 坏电机实际力矩为 0（§5.1 冒烟确认）；**动作不置 0**（策略的输出照常送出，只是没效果） | 力矩置零一致；Kim 的"动作也置 0"我们没有 |
| 哪些关节 | 12 个腿关节（髋外展 HR、髋俯仰 HP、膝 KP）；Go1 没有轮 | 12 个腿关节（表 1）；训练用哪些，原文未给出 | 16 个电机（12 个腿关节 + 4 个轮）均匀挑 | 不一致（我们多了轮） |
| 同时坏几个 | **一个**：特权掩码是一个标量，"0 is normal, 1 to 12 indicates each impaired joint condition"（脚注 1） | 原文未给出；课程有 "Random Joint Damage" 和 "Random Leg Damage" 两个阶段（图 7b，只来自子代理），所以后期应该有整腿 | 30 % 不坏，坏 1 / 2 / 3 / 4 个各 25 / 25 / 10 / 10 %，另有 5 % 整腿（§5.1） | **不一致** |
| 每回合坏的概率 | 原文没直接给。课程最后阶段 "all joint conditions (i.e., normal and abnormal joints) are equally assigned"，按 13 种（正常 + 12 个关节）均分，不坏约 1/13（这是我的推算） | 原文未给出 | 70 % | 不一致 |
| 什么时候坏 | 原文没给分布。按算法 1，每个环境在每次迭代开始时分配一个场景，整段 rollout 不变；看起来是回合开始就坏（推断） | 原文未给出 | 50 % 第 0 步坏，50 % 在 0.02–15 s 内均匀随机 | 不一致（原文没写清） |
| 课程 | **有**：先只有正常；平均奖励 R_avg 超过阈值后依次加入膝俯仰、髋俯仰、髋外展（"ordered by disturbance"：髋外展最难）；阈值数值原文未给出（§III-D，算法 1） | **有**："begins with an intact robot model and incrementally introduces more complex conditions such as partial joint impairments and complete leg malfunctions"（§3.1）；阈值、时间表原文未给出 | **没有**（固定比例） | **不一致** |
| 策略看到的故障信息 | +Masking 列：没有。完整方法：估计的状态潜变量 | 没有（观测 + 估计速度 + 潜变量） | 没有（策略看不到上下文） | +Masking / CeIRL 一致 |
| 历史长度 | 学生估计器用 H = 30 步历史（完整方法；+Masking 列没有估计器） | 适应编码器用 5 步：H_{t−1} = [O_{t−5}, …, O_{t−1}]（§3.2）；另有前向模型、频域编码 | 我推断是单帧观测，没有历史（来自 §4 的记录，**未核对代码**） | 不一致（CeIRL 有 5 步历史） |
| critic | 原文未给出 | 有特权信息（含掩码；图 7a，只来自子代理） | critic 观测 = actor 观测 | 不一致 |
| 奖励 | 坏关节场景**去掉 3 个步态项**（摆动相跟踪 4.0、支撑相跟踪 4.0、足摆跟踪 −10.0），正常场景保留（§III-A，表 I） | 标准 legged_gym 类奖励（表 2），"no prior information … about leg damage" | 不改奖励 | Kim 不一致；CeIRL 一致 |
| 网络 / 训练量 | 原文未给出 | 策略 512-256-128，价值 512-256-128（图 7a，只来自子代理）；环境数、迭代数原文未给出 | 512-256-128，4096 只，10000 次 | 网络与 CeIRL 一致；其他原文未给出 |
| 域随机化 | 原文未给出数值 | 表 4：摩擦 [0.3, 3.0]，加质量 [−1, 2]，电机强度 [0.9, 1.1]，Kp / Kd ×[0.9, 1.1]，延迟 6 步（只来自子代理） | 电机强度 0.8–1.2 等 | 无法逐项比较 |
| 评估指标 | 前进指令 1.0 m/s，机身速度跟踪 RMSE；仿真里 FL、RR 两条腿 × HR / HP / KP，零力矩和锁死各一套；回合数、时长、坏的时刻原文未给出 | "velocity tracking error"（表 1），定义、回合数、时长、坏的时刻原文未给出 | 直立率（存活 × 直立），第 5 秒坏，4096 只；B2 各类 | **不一致**（原文都是跟踪误差，不是存活） |

**原文关键数字**

Kim 等表 II（仿真，RMSE，越小越好；我从页面图像读）：

| 情形 | Baseline [Rudin] | +Masking（不给信息） | +Masking + 状态估计 | 完整方法 |
|---|---|---|---|---|
| 正常 | 0.1469 | 0.2079 | 0.3009 | 0.1699 |
| 零力矩，FL 三关节平均 | 0.8696 | 0.4801 | 0.3308 | 0.2031 |
| 零力矩，RR 三关节平均 | 0.9109 | 0.2829 | 0.1997 | 0.1812 |
| 锁死，FL 平均 | 0.2596 | 0.5520 | 0.2614 | 0.2264 |
| 锁死，RR 平均 | 0.7063 | 0.3084 | 0.1718 | 0.1947 |
| 总平均 | 0.5787 | 0.3662 | 0.2529 | 0.1951 |

- 只加掩码：零力矩大幅变好；但正常时变差（0.147 → 0.208），FL 锁死也变差（0.260 → 0.552）。
- 原文自己的评价："the performance tendency was quite imbalanced according to each impaired joint scenario"，原因是 "the agent didn't know about the current joint conditions"。

CeIRL 表 1（速度跟踪误差，12 个关节）：

- 我按表算的 12 关节平均：

  | 情形 | DreamWaq + RJM | CeIRL |
  |---|---|---|
  | 零力矩 | 0.396 | 0.164（降 59 %） |
  | 锁死 | 0.457 | 0.177（降 61 %） |

- 原文写 "decreased by 41.7% and 61.5%"。锁死的数和表对得上，**零力矩的 41.7 % 和表对不上**（按表应约 59 %）。
- 抽取出的表里关节名一列错位，所以没有给逐关节对应。

### 7.3 (b) 照原文重做需要改什么

两个原文的注入细节都不全，"照原文重做"只能照它们写明的部分做。

**按 Kim 等 +Masking 列重做**（最完整的不给信息的已发表设置）：

1. **故障**：每个环境一次只坏 1 个**腿关节**（12 选 1，不含轮），力矩置 0，**并且把该关节的动作输出置 0**（新开关，例如 `GRAM_FF_MASK_ACTION=1`：送进 PD 之前把坏关节的动作设为 0）。
2. **课程**：先只有正常；用平均回报 R_avg 超阈值来触发，依次加入膝、髋俯仰、髋外展。Go2-W 对应 KP、HP、HR 三类，每类 4 个关节。最后阶段 13 种（正常 + 12）等概率。阈值原文没给，需要自定。建议：上一阶段 R_avg 达到无故障训练末期 R_avg 的 80 %，写明是自定。
3. **奖励**：坏关节回合去掉步态类奖励。我们的奖励里有没有对应 Kim 表 I 的三个步态项（摆动 / 支撑相跟踪、足摆跟踪）要在服务器上查；没有就不改，并写明。
4. **坏的时刻**：回合开始就坏（`GRAM_FF_ONSET0=1`），这是按算法 1 的推断。
5. 策略不看任何上下文，critic 也不看（Kim 没说 critic 是否不对称）。
6. **评估**：除了我们的直立率，**另加原文指标**：前进 1.0 m/s 指令下的机身速度 RMSE，在 FL、RR 两条腿 × 3 个关节、零力矩和锁死两种情况下各测一次。锁死需要新增一个"关节锁死"评估模式。

**按 CeIRL 的 RJM 对照重做**：原文只给了"随机关节 → 随机整腿的课程、零力矩、策略不看掩码、critic 看掩码、5 步历史"。最贴近的做法：

1. 策略输入加 5 步观测历史。
2. critic 输入加真实健康向量（非对称 critic）。
3. 两阶段课程：先单关节，再整腿。阶段切换点原文没给，需要自定。
4. 评估加速度跟踪误差。

### 7.4 (c) 不能直接照搬的地方

- **我们有轮，有多电机同时坏**；两篇原文都只有腿关节，Kim 是严格一次一个，CeIRL 有单关节和整腿。
  - 最忠实的做法是先按原文的故障范围（单个腿关节；CeIRL 再加整腿）训练和评估，得到"原文设置下的 RJM"。
  - 再用我们的 B2 多故障表评估它，作为"原文设置能推广多少"。
  - 我们现在的 P2（kdead 分布、无课程、不置动作）应改称"**我们故障分布下的不给信息基线**"，不能写成"Random-Joint-Masking（Kim 等）"。
- **指标不同**：原文都是速度跟踪误差，我们是直立率。两种都报，原文指标要按原文的指令（1.0 m/s 前进）重新测。
- **原文没给的东西**：概率、坏的时刻、阈值、训练量都没写。这些地方用我们现有的设定，并逐项写"原文未给出，沿用我们的设定"。
- **Kim 等原文说明**：Kim 等明确说 "fault-tolerant reinforcement learning methods [11], [12] are publicly unavailable"，其中 [12] 就是 ACDR，所以它没和 ACDR 比过。

---

## 8. 按分数自适应采样：Prioritized Level Replay（PLR）及其在腿足上的用法

### 8.1 出处

| 论文 | 发表 | 用途 |
|---|---|---|
| Jiang, Grefenstette, Rocktäschel，"Prioritized Level Replay" | **ICML 2021**，PMLR 139（PDF 页眉："Proceedings of the 38th International Conference on Machine Learning, PMLR 139, 2021"） | 原始方法；Procgen 和 MiniGrid |
| Li, Li, Hutter，"Scaling Rough Terrain Locomotion With Automatic Curriculum Reinforcement Learning"（LP-ACRL） | **IEEE RA-L 11(8), 9295–9302, 2026**，DOI 10.1109/LRA.2026.3703486（12-09 本组用 Crossref 核对过）；本次读 arXiv 2601.17428 | 腿足（ANYmal D，Isaac Lab）上按"学习进度"分数自适应采样任务；**PLR 是它的对照之一** |
| Rudin 等，"Learning to Walk in Minutes Using Massively Parallel Deep RL" | CoRL 2021（PMLR 164） | 地形课程是按每台机器人表现升降级，**不是按分数采样**，只作说明 |

没有找到以 PLR 为主方法、经过同行评审的腿足论文。腿足上同行评审过的按分数采样，本次只找到 LP-ACRL。

### 8.2 (a) 对照表

| 原文设置 | 出处 | 我们的做法（§6.4 P4；§7.31 (j) UPW 0.10） | 是否一致 |
|---|---|---|---|
| **PLR 分数**：S_i = (1/T) Σ_t \|Σ_{k=t}^{T} (γλ)^{k−t} δ_k\|，即 GAE 的绝对值平均 = L1 价值损失；"Unless otherwise indicated, PLR refers to the instantiation of our algorithm with L1 value loss as the scoring function" | §3.1 式 (2)，表 1 | 没有分数；固定比例 | **不一致** |
| **按排名的优先级**：P_S(l_i) = h(S_i)^{1/β} / Σ_j h(S_j)^{1/β}，h(S_i) = 1/rank(S_i)（按分数降序排名）；按比例、贪心两种 "tend to perform worse" | §3.1 式 (3) | 无 | 不一致 |
| **陈旧度**：P_C(l_i) = (c − C_i) / Σ_j (c − C_j)，c = 到目前为止的回合总数，C_i = 该关卡上次被抽到时的回合数 | §3.2 式 (4) | 无 | 不一致 |
| 混合：P_replay = (1 − ρ)·P_S + ρ·P_C | §3 式 (1) | 无 | 不一致 |
| **取值**：Procgen 用 rank、β = 0.1、ρ = 0.1；"most pronounced gains at β = 0.1 and ρ = 0.1 … also held for higher values (β = 0.5 and ρ = 0.3)"；MiniGrid 用 rank、β = 0.1、ρ = 0.3 | 附录 A.1，表 3，图 3 / 图 9 图注 | 无 | — |
| **回放还是新关卡**：每个回合开始时按 Bernoulli P_D 决定；有限关卡时 P_D(回放) = \|seen\|/\|train\|（"proportionate"），新关卡从没见过的里均匀抽；新关卡初始分数 0 | §3（算法 2） | 无 | 不一致 |
| 分数更新：回合结束后直接覆盖 S_i ← score；代码里有 EWA 平滑系数 α，默认 1.0（即覆盖）；T 步截断的 rollout 用部分回合分数按步数加权合并 | 算法 2；附录 C；`level_sampler.py` | 无 | — |
| 官方代码的默认值**不是**论文推荐值：`--level_replay_strategy` 默认 `random`，`--level_replay_score_transform` 默认 `softmax`，`--staleness_coef` 默认 0.0；README 示例才给 `value_l1 / rank / 0.1 / 0.1` | `arguments.py`；README | — | 重做要显式给参数 |
| PPO（Procgen）：γ 0.999，GAE λ 0.95，rollout 256，3 epoch，8 小批量，lr 5e-4，64 个 worker，200 个训练关卡，25M 步 | 表 3，附录 A.1 | 我们的 PPO 配方 | 无法比较 |
| **LP-ACRL 分数**：学习进度 LP(τ) = R_{c_j}(τ) − R_{c_{j−1}}(τ)，即两次相邻评估之间平均回合回报的变化（**带符号**） | LP-ACRL 式 (5)(6) | 无 | 不一致 |
| **LP-ACRL 采样**：c_{j+1}(τ) = exp(LP(τ)/τ_temp) / Σ exp(LP/τ_temp)，softmax；温度数值、评估间隔、陈旧度原文未给出（子代理 grep 全文没找到，我只核对了式子） | LP-ACRL 式 (7) | 无 | 原文未给出 |
| LP-ACRL 的任务空间：离散化的任务，如 8 个速度指令区间 × 6 种地形 × 地形难度 | LP-ACRL §III（只来自子代理） | 我们的"任务" = 故障类别 / 组合 | 无法比较 |
| 我们的 P4：不坏 10 %、坏 1 个 15 %、2 个 25 %、3 个 25 %、4 个 20 %、整腿 5 %，**固定不变**（EXP-P 是 30 / 25 / 25 / 10 / 10，整腿 5 %） | §6.4 | — | 是固定的手工重配权重，**不是**按分数 |
| 我们的 (j)：有故障的回合里以 0.10 的概率把坏法换成 4 组（8+12、9+13、4+8、5+9）之一，均匀；固定不变 | §7.31 | — | 同上，不是按分数 |

### 8.3 (b) 照原文重做需要改什么（PLR）

1. **定义"关卡"**：一个关卡 = 一个具体的故障组合（哪几个电机坏），加上"不坏"。
   - 关卡集合 = 训练分布能抽到的全部组合（kdead 下是 16 个电机里 0–4 个的组合，加 4 种整腿）。数量是有限的，可以列成表。
   - 坏的时刻是否也算关卡的一部分，原文没有可对应的东西。建议不算，保持"50 % 第 0 步，50 % 随机"，并写明。
2. **分数**：每个回合结束时，用该回合 T 步的 |GAE|（即 |回报目标 − 价值|）的平均当作该关卡的分数，直接覆盖。
   - 回合被 rollout 截断时，按官方代码累加部分回合分数（按步数加权），在每次 PPO 更新后合并。
   - 只用坏之后的步，还是全回合？原文是全回合，照原文用全回合。
3. **采样**：
   - 每个环境回合开始时，以 \|seen\|/\|train\| 的概率回放；否则从没见过的关卡里均匀抽。
   - 回放时按 P = 0.9·P_rank + 0.1·P_stale 抽，P_rank 的 β = 0.1，h = 1/rank。即 Procgen 推荐值 β = 0.1、ρ = 0.1。
   - c 是全部环境累计的回合数，C_i 是该关卡上次被抽到时的 c。
4. **"不坏"的比例**：PLR 本身不保留固定比例，"不坏"只是众多关卡之一。照原文就不设下限；如果担心跟踪能力，另跑一条"不坏固定 30 %，其余 70 % 用 PLR"，写明是改动。
5. 每 100 次打印各类（不坏 / 1 / 2 / 3 / 4 / 整腿）的实际采样比例，以及分数最高的前 10 个关卡。这是判断课程在做什么的依据。
6. 对照：EXP-P（固定比例）、P4（固定偏难）。三条同种子、同 10000 次。

**LP-ACRL 版本**（腿足上同行评审的做法）：

- 任务同上；每隔固定迭代数评估每类的平均回报，LP = 本次 − 上次，按 softmax(LP/τ) 采样。
- τ 和评估间隔原文没给，需要自定。建议按类别（而不是具体组合）算，否则每个组合的回报估计噪声太大。

### 8.4 (c) 不能直接照搬的地方

- **关卡数量和并行方式**：PLR 原文是 200 个 Procgen 关卡、64 个 worker，每回合一个关卡。我们 4096 个并行环境，组合有上千种，很多组合在一次 rollout 里只出现一两次，分数噪声大。
  - 最忠实的做法仍是按具体组合打分（这是原文的粒度）。
  - 另做一个"按故障类别打分"的版本作为明确的改动，两者都报。
- **分数和稀疏奖励的假设**：PLR 的"价值修正假设"是针对稀疏奖励写的："In sparse reward settings, prioritizing … greatest average absolute value loss"。我们的奖励是稠密的，|GAE| 未必对应"处在能力边界"。
  - 这是原文适用条件和我们任务的差别，只能照原文跑，再看结果。
  - 也是 LP-ACRL 改用"回报变化"作分数的理由之一（我的理解，原文没这样说）。
- **我们已有的两个结果不能算 PLR 的结果**：P4（偏难固定比例，坏 4 个 −0.05）和 (j)（四组坏法上调到 10 %）都是**固定**的手工重配权重，没有分数、没有排名、没有陈旧度。报告时应写成"固定重配权重"，不能写成"自适应采样 / PLR 没用"。

---

## 8. 通才-专家学习 GSL（Jia 等，ICML 2022）

**出处**：Jia, Li, Ling, Liu, Wu, Su，"Improving Policy Optimization with Generalist-Specialist Learning"，PMLR 162（ICML 2022），**正式发表**，arXiv 2206.12984v1。

**官方代码**：github.com/SeanJia/GSL（commit 3254f5b）。
- 仓库只有 `README.md`、`demo_mt10.py`、`fine_tune_mt10.py`，是在 garage 的 PPO 上改的 Meta-World MT-10 示例，不是完整可运行的仓库。
- README 写明 Procgen 用的是 PFRL / OpenAI-PPG，ManiSkill 用的是 ManiSkill-Learn，这些改动都**没有公开**。
- 副本在 `scratchpad/gslcode/`。

**本节怎么核的**：
- 我本人逐字看过：§5.1–5.3 原文、算法 1、§6.3、附录 A.2–A.4、附录 B；附录表 6–10 看的是页面图像（第 13、14 页）。
- 代码看了 README 第 82–191 行（DAPG 损失）和 `fine_tune_mt10.py` 第 27–40、108–119 行。
- 表 11、12（ManiSkill）抽取出来的文字错位，**没有逐项核对**。

**哪个实验最接近我们**：原文三套实验里，只有 Meta-World 是"PPO + 连续高斯动作"，与我们相同；官方代码也正是 Meta-World 这一套。所以"照原文重做"以 **Meta-World 设置为准**，Procgen 的数只作对照。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法 | 是否一致 |
|---|---|---|---|
| **通才何时停**：用平台判据 H。回报先做一维高斯平滑，H(t) = 1(R_t + ε ≥ R_t′，对所有 t′ ∈ {t+1,…,t+W})，即"平滑回报比未来 W 轮都高出不到 ε 时，视为到平台" | §5.2 公式 | 固定训到 10000 次（model_9999）再开专家 | **不一致** |
| 平滑核大小：§5.2 写 400；§6.3 写 "200 epochs for Procgen & ManiSkill and 10 for Meta-World"，两处自相矛盾 | §5.2，§6.3 | — | 原文自相矛盾 |
| 窗口和余量：Procgen W = 600、ε = 0.03；Meta-World W = 10、ε = 0.01；ManiSkill W = 2000、ε = 0.05k | §6.3；表 8、10 | — | 无法比较 |
| 判据只在训练的中段生效："we do not consider the first 15% … We also do not consider the last 15%" | 附录 B | — | 无法比较 |
| 敏感度："starting specialist learning at a time 5% of the total training budget earlier or later than the one suggested by H achieves very similar final results" | §6.3 | — | — |
| **哪些变体开专家**：只给最差的 N_lenv 个，"we launch specialist training only on the N_lenv lowest performing environment variations" | §5.2；算法 1 第 6 行 | 按选定的故障集（含镜像）开专家，不是按"最差 N 个"自动选 | **不一致** |
| 弱项的数量：Procgen 1024 关里取 300 个；Meta-World 按成功率阈值选，MT-10 < 0.5、MT-50 < 0.2，"N_lenv (which varies across different runs)"；Plunder 和 ManiSkill 全部变体都开 | 表 8；附录 A.3；附录 A.2 | — | — |
| **分组**：把 E_low 按上下文空间切成 N_s 个互不相交的子集（"by splitting the context space C"）。Procgen 每组 K = 4（300/75）；Meta-World 和 ManiSkill 每组 K = 1。分组规则只在 §6.1 的消融里写了 "evenly and randomly distribute" | 算法 1 第 7 行；表 8、10；§6.1 | 每个专家管 1 个故障集（另加它的镜像） | 与 Meta-World 的 K = 1 接近；按结构定义的组，原文没有对应 |
| 可选步骤：克隆专家之前，先在 E_low 上把通才微调 200 轮（200×16384 个样本），只在 Procgen + PPO 上说有帮助 | §5.2；算法 1 第 8 行 | 没有 | 原文自己写的是"可选" |
| **专家初始化**：从通才复制（"initiated from the checkpoint of generalist"）；如果做了可选微调，就从微调后的通才复制 | §5.1；算法 1 第 10 行 | 从 model_9999 复制 | **一致** |
| **专家训练多久**：固定样本数 N_sample。Procgen：16×256×64 ≈ 26 万个样本 / 专家（PPO）；Meta-World：3000×700 = 210 万 / 专家，每轮样本从 10⁵ 改成 3×10³；ManiSkill：1.5×10⁶（抽取错位，未核） | §5.2 "we set a fixed number of samples"；表 8、10 | 1500 次 × 4096 环境 × 24 步 ≈ 1.47 亿 / 专家 | **不一致**（量级差 70 倍以上） |
| 专家训练的超参：Procgen 并行线程数从 64 降到 16；Meta-World 每轮样本数降到 3×10³ | 附录 A.2、A.3 | 与通才同一套配方 | 不一致 |
| **演示由谁采、怎么采**：每个专家用自己**最好的检查点**，在自己的变体上 rollout："we use the best performing model checkpoint stored of each specialist" | §5.3 | 不采演示，训练中在线查询专家 | **不一致** |
| 成功过滤：Procgen 要求归一化分数 > 0.15；Meta-World 只留成功的（τ = 1.0）。代码：`if d.env_infos['success'].any()` | 表 8、10；README 第 95–97 行 | 不过滤（只要样本属于该故障集就加模仿项） | **不一致** |
| 演示条数：Procgen 专家 256×32×75 步、通才 256×8×724 步；Meta-World 每个弱变体 10⁵ 步、每个其余变体 10⁵ 步 | 表 8、10 | — | 不一致 |
| **其余变体用通才自己的演示**："To ensure training stability, we also collect demos T^g for the remaining training variations using the generalist"（算法 1 第 14 行，E \ E_low） | §5.3 | 其余故障上**没有**模仿项，只有 PPO | **不一致** |
| **合并损失**：L = L_CLIP + ω·Â·L¹_D，L¹_D = E_(s,a)∼D[π_θ(a\|s)]，Â 为每个 PPO 轮次的最大优势。用的是**概率本身**（"smoothed loss"），不是对数似然 | §5.3 公式 | β·Σ_维(μ_S − μ_T)²，对选中样本取平均 | **不一致** |
| 代码写法：`loss -= torch.exp(self.policy(demo_obs)[0].log_prob(demo_actions)).mean() * demo_coeff * max_adv`；`max_adv = advs.max().detach()`；每 `demo_freq = 4` 个小批量插一个演示小批量，演示小批量大小 `demo_bs = 64` | README 第 152–158、187 行；`fine_tune_mt10.py` 第 36–40 行 | — | — |
| **ω 的值和调度**：ω = 0.5 常数，"We set ω=0.5 in all our experiments and find that decreasing it over time (as in the original DAPG paper) can lead to worse performance."。这句**没有说是哪个实验**，也没有给数字或图 | §5.3；代码默认 `demo_coeff = 0.5` | β = 1，在前 500 次内线性降到 0 | **不一致**（方向相反） |
| 演示阶段的熵系数：Procgen PPO 从 0.01 提到 0.05（PPG 从 0 提到 0.01；Plunder 提到 0.1）；Meta-World 没写改动 | 表 6、7；附录 A.2 | 不变 | 不一致（只对 Procgen） |
| **RL 是否继续、在哪些变体上**：在全部变体上继续，"Continue training π^g on E"；"we also let the generalist interact with the environment to obtain online samples" | 算法 1 第 15 行；§5.3 | PPO 在全部故障上继续 | **一致** |
| **通才重新初始化还是接着练**：接着练，"resume generalist training"。代码先 `trainer.restore(...)` 再 `trainer.resume(..., dapg=..., demo_args=...)` | §5.1；`fine_tune_mt10.py` 第 114–119 行 | 从 model_9999 接着练 | **一致** |
| 合并阶段的长度：Procgen 50×256×64 ≈ 82 万（PPO）、800×256×64（PPG）；Meta-World MT-10 2×10⁶、MT-50 6×10⁶ | 表 8、10 | 1500 次 ≈ 1.47 亿 | 不一致 |
| 合并阶段之后是否再接纯 RL | 原文未给出 | — | 原文未给出 |
| **总样本怎么算**：把专家的样本也算进去，"we perform necessary scaling to reflect the actual total sample complexity of our framework" | §6 | 我们目前只报通才自己的迭代数 | **不一致** |
| 总预算：Procgen 10⁸；Meta-World MT-10 2×10⁷、MT-50 4×10⁷ | 表 6、9 | 通才 10000 次 ≈ 9.8 亿，加上专家和微调 | 无法比较 |
| 只做一轮（算法 1 没有外层循环） | 算法 1 | 一轮 | 一致 |
| 对称：没有 | 全文 | 有镜像 | 不一致（我们多一个组件） |
| 运行次数：Procgen、Meta-World 各 5 次；ManiSkill 3 次 | 附录 C | 探索阶段 1 次 | 不一致（按本组约定） |

### (b) 照原文重做需要改什么（以 Meta-World 设置为准）

1. **通才何时停**：
   - 在通才训练曲线（每次迭代的平均回报）上实现 H：高斯平滑 → 找第一个满足"比未来 W 次都高出不到 ε"的点；忽略前后各 15 %。
   - 平滑核、W、ε 要换算到我们的迭代单位，原文没有给换算规则，自定并写明。建议照 Meta-World 的思路：核 10、W 10，ε 取回报量程的 1 %。
   - 如果 H 给出的点早于 10000 次，就从那个检查点开始；晚于 10000 次，就照原文训到那个点。
2. **选弱项**：
   - 用通才在每个故障组合上的成功率，按 Meta-World 的阈值规则选：成功率低于阈值的全部开专家。
   - 原文阈值是 0.5 / 0.2，是按任务难度定的，我们要自定阈值并写明。
   - 每组 K = 1，与 Meta-World 一致：一个专家管一个组合。如果组合太多，就按 Procgen 的做法随机分成 K 个一组。
3. **专家**：
   - 从通才复制，在自己的组合上用 PPO 训固定样本数。
   - 原文没有给按比例换算的规则：Meta-World 每个专家的样本约是通才总预算的 10 %（2.1×10⁶ / 2×10⁷）。照这个比例，每个专家约 1000 次迭代，并写明是自定。
   - 保存每个检查点，取成功率最高的那个。
4. **采演示**：
   - 每个专家用最好的检查点，在自己的组合上 rollout，只留成功的回合，每个组合约 10⁵ 步。
   - 通才在其余所有组合（包括健康状态）上 rollout，每个组合也约 10⁵ 步，同样只留成功的回合。
   - 存 (观测, 上下文, 执行的动作)。原文存的是执行的动作，不是均值。
5. **合并**：
   - 从通才检查点接着练。每个 PPO 轮次先算 Â = 本轮优势的最大值（detach）。
   - 每 4 个 PPO 小批量，插一个大小为 64 的演示小批量，损失减去 ω·Â·mean(exp(log π(a_demo \| s_demo)))，**ω = 0.5 常数，不衰减**。
   - PPO 在全部组合上继续，总共 2×10⁶ 个样本的量级（约为通才预算的 10 %）。按比例换算到我们的规模，写明换算方式。
6. **样本账**：报告时，横轴用"通才 + 所有专家 + 合并阶段"的总样本数。
7. **对照**：同样总样本数下，PPO 继续训（GSL 没写这个对照的名字，但它按总样本数比，基线就是同预算的 PPO）。

### (c) 不能直接照搬的地方（原因与最忠实的套用）

- **概率项在 16 维连续动作上的量级问题**：
  - 原文 L¹_D 用的是概率密度本身。Meta-World 是 4 维动作，最小标准差 0.5（表 9 的 min_std），所以密度有界。
  - 我们是 16 维，σ 可以降到很小，密度可能大到 10 的好几次方，或者小到接近 0。
  - **最忠实的做法**：照代码用 exp(log_prob)，加上 Meta-World 的 σ 下限 0.5（这是原文设置，不是我们加的）。我们的策略 σ 通常远小于 0.5，强加下限会改变策略本身，所以要另跑一个"不加下限"的版本。两个都记录，不挑。
- **"最差 N 个"的规模**：Procgen 的 300/1024 和 Meta-World 的阈值规则都不能直接换算到几十种故障组合，要自定阈值并写明。
- **演示只留成功的回合**：
  - 有些弱组合上专家也做不到 100 % 成功，那么能留下的演示很少。
  - 原文假设 "a specialist can always solve the environment with a few variations"。如果这个假设不成立，就照实记录每个组合留下了多少条演示，不放宽过滤。
- **其余组合的通才演示**：
  - 这一步把"模仿通才自己"也加进了损失。效果类似我们 `GRAM_TEACH_ANCHOR` 的锚，但用的是离线演示，权重是同一个 ω。
  - 照原文做，就要把这个"锚"打开。这是与我们设计最大的结构差别。
- **ω 不衰减**：
  - 原文明确说衰减更差，但没有给是哪个实验、多少差距。
  - 照原文就用常数 0.5。我们的"线性降到 0"只能作为对 GSL 的一个改动来报告，不能写成 GSL 的设置。
- **平台判据**：在我们 10000 次的训练曲线上，H 给出的点可能早于 10000 次，那么原来的 model_9999 并不在原文的流程里。照原文应从 H 给出的点开始。如果为了与其他实验共用检查点仍用 model_9999，要写明这是偏离。
- **Procgen 的"可选微调"**：原文只在 Procgen + PPO 上说有用。Meta-World 设置下不做。

---

## 9. EAGLE（Peng 等，2026）

**出处**：Peng, Lin, Xue, Pang, Zhang，"Embodiment-Aware Generalist Specialist Distillation for Unified Humanoid Whole-Body Control"，arXiv 2602.02960v2（2026-02-27）。
- 项目页 eagle-wbc.github.io 写 "ICRA 2026"。这是作者自述，我没有在 ICRA 论文集里核到，所以记为**作者自述录用**。
- arXiv 元数据没有 comment 和 journal_ref。
- **没有公开代码**：项目页只有论文、arXiv、视频、推特的链接，搜索也没找到仓库。

**本节怎么核的**：我本人逐字看了抽取的文本：算法 1、§IV-D、式 (7)–(9)、§V 的对照方法列表、§V-A 和 §V-B 的结果段、图 3 图注。

### (a) 对照表

| 原文设置 | 出处 | 我们的做法 | 是否一致 |
|---|---|---|---|
| **通才**：PPO 在 5 种人形上一起训，每种机器人等概率（Isaac Gym，4096 个环境）；它的表现 "soon saturates at a mediocre level" | §IV-B，§IV-D，§V 实验设置 | 通才 10000 次 | 形式一致 |
| 通才何时停（判据） | 原文未给出 | 固定 10000 次 | 原文未给出 |
| **专家**：每一轮把当前通才复制 N 份，**每个本体一份**（全覆盖），只在自己的机器人上微调："Copy the current generalist to N robot-specific specialists {s_i} and fine-tune each on its own robot only" | §IV-D；算法 1 第 3–4 行 | 从通才复制，只给选定的故障集（+镜像），**不是全覆盖** | **不一致** |
| 专家微调多长 | 原文未给出 | 1500 次 | 原文未给出 |
| **重新标注的动作怎么来**：通才 rollout（"Collect trajectories of different robots by running the g"），再用对应本体的专家对这些状态给出动作（"Then relabel actions proposed by the corresponding specialists"），即 DAgger 式在线标注 | §IV-D；算法 1 第 6–7 行 | 学生 rollout，在线查询专家的均值动作 | **一致**（都是在线、学生走、专家打标签） |
| 标签取均值还是采样动作 | 原文未给出（式 (7) 写的是 π_g(o_t) − π_s(o_t)） | 均值 | 原文未给出 |
| **损失**：L = L_PPO + λ·L_a + μ·L_e。L_a = E‖π_g(o_t) − π_s(o_t)‖²（动作）；L_e = E‖e_g(s_t) − e_s(s_t)‖²（actor 隐层特征，前提是两个网络结构相同） | §IV-D 式 (7)–(9) | PPO + β·动作平方差，没有特征对齐项 | **不一致**（少 L_e） |
| **λ、μ**：λ = 0.02，μ = 1，"constant coefficients" | 式 (9) 后一句 | β = 1，在前 500 次内线性降到 0 | **不一致**（大小和调度都不同） |
| 模仿项作用在哪些样本：所有本体都有专家，所以**每个样本**都有模仿项 | §IV-D（由"每个本体一个专家"推出） | 只在专家负责的故障集（+镜像）的样本上 | **不一致** |
| 保留 PPO 的理由："we want to maintain the critic updated while also preserving the generalist model's exploration ability, instead of simply mimicking specialists' behavior" | §IV-D | PPO 在全部故障上继续 | 一致 |
| 每轮的合并长度 T（epochs） | 原文未给出（算法 1 只写 "for k = 1 to T epochs"） | 1500 次 | 原文未给出 |
| **轮数**："while g doesn't converge"，"repeating the cycle until the generalist policy converges"。收敛判据和实际轮数原文未给出；图 3 画了多轮，正文没写几轮 | 算法 1 第 2 行；§I；图 3 图注 | 一轮 | **不一致** |
| 单轮版本："EAGLE (ours): our framework after a single round of distillation"；多轮版本 "EAGLE w/ ID"。多轮在多数任务指令上误差更低，"a few behavior-command errors increase slightly" | §V 对照列表；§V-B | 相当于单轮 | 与单轮版一致 |
| **原文的 Kickstarting 对照**：L = L_PPO + β_t·KL(π_g, π_s)，"the coefficient β_t = exp(−t) decays exponentially"。t 的单位原文未给出 | §V 对照列表 | — | — |
| **原文说衰减版不稳**："our single-round EAGLE already wins on 80% robot–metric pairs and is never catastrophic, whereas Kickstarting can become unstable on certain embodiment like G1, Adam and T1 (e.g. E_vx = 0.761 on T1 is five times higher than PPO)" | §V-A | 我们用线性衰减到 0 | 与"衰减"同类 |
| critic 用特权信息（不对称 actor-critic，critic 看本体相关的特权观测） | §IV-A | critic 观测 = actor 观测 | 不一致 |
| 运行次数 / 种子数 | 原文未给出 | 1 次 | 原文未给出 |

### (b) 照原文重做需要改什么

1. **专家全覆盖**：
   - 训练分布里的每一类都要有专家，否则有样本没有标签。
   - 按"故障类别"分（S3 的 a/b/e/f/g 类加 B2 的坏 1–4 类，约 8–12 个，同第 4 节），再加一个"健康"专家（通才的副本，只在不坏的回合上微调）。
   - 每个专家都从**当前通才**复制。
2. **专家微调长度**：原文未给出。沿用我们的 1500 次，并写明是自定。
3. **合并**：
   - 学生 rollout；对每个样本，按它的真实坏法找到对应的专家，取专家输出。
   - 损失 = PPO + 0.02·‖μ_g − μ_s‖²（对动作维求和、对样本取平均）+ 1·‖e_g − e_s‖²。e 取 actor 某一层的隐层输出，原文没说哪一层，我们取最后一个隐层，并写明。
   - λ、μ **都是常数，不衰减**。
4. **循环**：合并 T 次后，从新通才再复制一批专家，重复，直到"收敛"。
   - 原文没给 T 和收敛判据，要自定：建议 T = 1500 次；收敛判据为 B2 / S3 的平均成功率连续两轮提升 < 1 个百分点，最多 5 轮。
   - 每轮都报告专家和通才的成功率，对应原文图 3。
5. **critic 加特权信息**（与第 6 节 ReLimb 那一项相同）：critic 观测加上真实健康状态等。
6. **对照**：
   - 原文自带"单轮 EAGLE""EAGLE w/ ID"和"Kickstarting（β_t = exp(−t)）"三个版本，三个都跑。
   - Kickstarting 版的 t 单位原文没给，我们按迭代数归一化，例如 t = 迭代数/100，自定并写明。

### (c) 不能直接照搬的地方（原因与最忠实的套用）

- **变体的结构不同**：
  - 原文的变体是 5 种互不重叠的本体，一个样本只属于一个本体，所以"对应的专家"总是唯一的。
  - 我们的故障类别有包含关系（坏 3 个的组合里有坏 2 个的子集）。指派规则要写死：按真实坏法**精确匹配**故障类别找专家；不属于任何类别的样本，用"健康 / 通才"专家。
- **特征对齐 L_e 的前提**是专家和通才结构相同。我们的专家是通才的副本，满足这个前提，可以直接做。
- **λ = 0.02 的量级**：
  - 原文是人形 19–29 维动作；‖·‖² 对维度是求和还是平均，原文没写。
  - 照字面用 λ = 0.02 + 对维度求和。
  - 这与我们 β = 1 差 50 倍。照原文就用 0.02，不按我们的经验调大。
- **衰减**：
  - EAGLE 的主方法不衰减，而且报告指数衰减的 Kickstarting 在部分本体上不稳。
  - 我们的"线性降到 0"不是 EAGLE 的设置，只能作为一个改动和它对比。
- **轮数和收敛判据**完全是自定的（原文未给出），所以"EAGLE w/ ID"只能做到"按原文结构、参数自定"，报告时要写明。
- **原文没有公开代码**，以上全部按论文文字实现，没有代码可以对照。

---

## 10. 补充：第 7 节总表的两行

| # | 方法（发表状态） | 我们和原文一致的地方 | 主要差别（按影响大小） | 照原文重做最少要改的 | 改完是否等于原文 |
|---|---|---|---|---|---|
| 7 | GSL（ICML 2022，正式；代码只有 Meta-World 示例） | 专家从通才复制；RL 在全部变体上继续；通才接着练；一轮 | ① 原文 ω = 0.5 常数，并说衰减更差，我们 1 → 0；② 原文用离线演示（专家最好检查点、只留成功回合），其余变体也有通才演示，我们是在线查询、其余样本没有模仿项；③ 原文的项是 ω·Â·π(a\|s)（概率本身），我们是均值平方差；④ 弱项按"最差 N 个 / 成功率阈值"自动选，通才停在平台判据给出的点；⑤ 专家样本量小得多，而且计入总样本 | 平台判据 + 阈值选弱项 → 复制 → 固定样本训专家 → 最好检查点采成功演示 + 通才演示 → PPO + 0.5·Â·exp(logπ)（每 4 个小批量插 1 个大小 64 的演示批）→ 按总样本数报告 | 阈值、样本量换算、平台判据参数需自定；16 维密度项可能需要 σ 下限 0.5（这是原文 Meta-World 的设置） |
| 8 | EAGLE（arXiv；项目页自述 ICRA 2026；无代码） | 学生 rollout、专家在线打标签；PPO 继续；专家从通才复制 | ① 原文 λ = 0.02、μ = 1 常数，我们 1 → 0；② 原文专家全覆盖、每个样本都有模仿项；③ 原文有特征对齐项 L_e；④ 原文多轮直到收敛；⑤ critic 特权 | 全覆盖专家（含健康）→ PPO + 0.02·动作 MSE + 1·特征 MSE → 循环（单轮、多轮、Kickstarting exp(−t) 三版） | T、轮数、收敛判据、专家微调长度、L_e 取哪一层，原文都未给出，需自定 |
