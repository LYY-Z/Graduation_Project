# 动机与创新点定位：综合对照（synthesis v1，2026-12-14）

状态：**v1，待对抗式审稿**。本文由书记员按协调者的裁定（R0–R3）和目录里已落盘的核对结果编写。
没有新增检索，没有新增事实。裁定与核对结果冲突的地方没有悄悄改，全部列在 §11。
来源优先级：`verify_V1_*`、`verify_V2_*`（独立重开全文的核对）高于 `raw_S1..S5`、`raw_G1`（检索员原始卡片）。
只读摘要的论文一律标 U，不参与"没有人做过"的结论。

研究问题（不变）：一个控制策略，让轮腿机器狗在行驶中任意 1 到 4 个电机突然没力时，还能站住并继续走。

---

## 1. 一句话结论（协调者裁定 R0，对抗式审稿前为暂定）

**方法、方法的多智能体读法、"共享提高训练效率"这一动机、"一条腿上学到的容错经验迁移给其他腿"这一动机，都已有正式发表或预印本的先例。因此这四样单独都不能当作我们的贡献。**

具体先例：MASA（ICRA 2024）、MASQ、MASH、Sartoretti（T-RO 2019）、ROLT。

"故障组合数量爆炸、无法穷举"这个论点，在经典容错控制里很老，在损伤恢复里也有（Cully 2015、Allard 2022、CAPABLE、与 JAT 同名作者的专利）。

在已记录的检索范围内，没有找到的是：**按腿共享的策略，在多个执行器同时失效（16 个里任取 1–4 个，共 2516 种组合）、轮腿机器人、行驶中突发、并且与普通网络同预算对比的设定下被评测。**

文献对"共享到底有没有帮助"本身有分歧（有负面和持平的结果）。所以在多故障条件下做一次认真的同预算测量，是有信息量的。

可站住的贡献 = **问题设定 + 量化发现 + 分析**；按腿共享的网络写成"采用并引用的已有设计"。

这个结论还以两件事为条件：JAT 全文、Damage-Aware 全文没能打开（见 §10）。

### 本文用到的术语（第一次出现处的简短解释）

| 术语 | 含义 |
|---|---|
| 执行器 / 电机失效 | 这里指某个电机输出力矩变成 0（或被锁死）。我们的设定是力矩丢失。 |
| 参数共享 / 权重绑定 | 几个"部件"（这里是四条腿）用同一套网络权重。一条腿上训练学到的东西，改的是大家共用的权重。 |
| 腿坐标系重表达 | 把整机观测换成"从某条腿看过去"的样子：重排各腿的量，再对左右方向的量取反。 |
| PPO | 一种常用的强化学习训练算法。"单智能体 PPO"指一个网络、一个奖励。 |
| MARL（多智能体强化学习） | 多个智能体各自（或共用参数地）学习、协作。MAPPO 是 PPO 的多智能体版本；CTDE 指训练时用全局信息、执行时各自行动。 |
| 等变（equivariant） | 输入做某种变换（如左右镜像），输出也按对应方式变换。 |
| 数据增广（augmentation） | 把已有数据按对称变换复制出新的训练数据，不增加环境交互。 |
| 零样本 | 没在这个情形上训练过就直接测。 |
| 留出（held-out） | 训练时故意不练、只在测试时用的情形。 |
| 同预算 | 两个方法用同样多的环境步数或训练轮数。 |
| 种子 | 随机初始化的次数。单种子 = 只跑了 1 遍，结果可能是运气。 |
| token | Transformer 里一个输入单元；"每条腿一个 token"即每条腿被编码成一个单元。 |

---

## 2. 我们的主张，和自有证据能支持什么、不能支持什么

### 2.1 主张（主文档 §1）

| 编号 | 内容 |
|---|---|
| 方法 P1 | 一个"腿网络"每步调用 4 次；每次把**完整观测**换到该腿的视角（重排 + 左右取反），外加 1 位前/后标志；输出该腿 4 个电机的指令。四腿共用参数，单个 PPO 训练。等价于"参数共享、每个智能体都看全局观测"的多智能体写法。 |
| 问题 P2 | 轮腿四足（16 个电机），行驶途中任意 1–4 个电机突然失去力矩，共 16+120+560+1820 = 2516 种组合。 |
| 动机 M1 | 组合爆炸：组合太多，普通网络把每种组合当作互不相干的事，每种都练不够。 |
| 动机 M2 | 训练效率：同等训练量下效果更好（一条腿上学到的，其余腿直接可用）。 |
| 证据 E1 | 只练左前腿失效的策略：左前 0.98，右前 0.00；只做输入输出镜像、不重新训练，右前 0.96（单种子，较早条件）。 |
| 证据 E2 | 同等训练条件只换网络：坏 1/2/3/4 个 0.86/0.61/0.28/0.11 → 0.95/0.84/0.54/0.26（单种子）。 |

### 2.2 审稿必改项 2：我们声称什么，自家反面证据是什么

| 声称 | 自有证据现状 |
|---|---|
| C1 同等训练量下各类别成绩更高 | E2 支持"相同轮数下更高"，单种子。 |
| C2 一条腿学到的其余腿直接可用 | E1 只部分支持（见 2.3）。 |
| C3 缓解了组合爆炸 | **目前没有证据支持。** |

自家反面证据（主文档 §6.1 必改项 2）：

1. 共用腿网络里，多个组合一起练，量不出共享（S1 的 T8 / TG）。
2. 老师教过的组合，不向没教过的组合扩散。
3. 坏 4 个仍只有 0.26–0.28（数字与 E2 对不上，见 §11）。

所以 M1 最多写成"动机"，不能写成"已解决"。

### 2.3 审稿必改项 3：E1、E2 各自能支持什么

| 证据 | 能支持 | 不能支持 |
|---|---|---|
| E1 | 任务本身左右对称；普通网络学到的东西不会自动用到另一条腿（右前 0.00）。 | 它是对**整体（普通）网络**做输入输出镜像，不重新训练。不能说明"共用腿网络能跨腿迁移"。条件较早，单种子。 |
| E2 | "相同轮数下成绩更高"。 | 不等于"训练效率"。要说效率还缺：两条学习曲线和"达到同一成绩所需轮数"；普通网络多练是否追上（更快，还是上限更高）；参数量和每步计算量是否对等；种子数。 |

主文档 §6.1 必改项 3 还写：E2 用的是旧条件，已有更干净的对比（共用腿对普通网络，第 5000 轮坏 2、3 个各高约 0.26，单种子），应以它为准。本文件没有这份干净条件的数据，数字对不上的地方见 §11。

### 2.4 支撑动机还缺的自有证据（主文档 §8，由便宜到贵）

1. 成功率对"该组合被练过多少次"的关系，两种网络各一条（用已有训练日志和评测数据，可能不需要新训练）。
2. 只练一条腿的故障，零样本测另外三条腿（直接检验"一条腿学到的其余腿可用"）。
3. 留出一部分组合不练，测这些没练过的组合。
4. 在精确对称（只有左右镜像）下，2516 种组合有多少等价类（审稿人估计约一半，本目录没有算过）。

---

## 3. 逐篇对照表

类别（来自 `review_protocol_r1.md`）：

| 类别 | 含义 |
|---|---|
| A | 完全先于我们：方法同类 + 动机相同 + 故障设定相近 + 有实验 |
| B | 方法与动机先于我们，问题不同（例如为形态泛化或样本效率做按肢体共享） |
| C | 问题先于我们，方法不同（例如把"损伤无法穷举"当动机，用在线适应解决） |
| D | 方法相似，动机与问题都不同 |
| E | 仅相关 |
| U | 无法判定（只读了摘要，或拿不到全文） |

"协调者裁定"来自 R1；协调者没裁的，我提了类别并标 **待协调者确认**。"-partial" 表示只部分满足。
"阅读程度"：**V** = V1/V2 独立重开全文核对；**raw** = 只有检索员原始卡片，未经独立核对；**摘要** = 只读摘要。

### 3.1 方法近邻（V1 核对的 10 篇）

| 论文（标识、出处、是否正式发表） | 平台 | 方法（共享了什么；每个模块看到什么） | 作者写明的动机（原文摘录，章节） | 故障（训练/测试；同时几个；有无没练过的） | 与普通网络同预算对比及结果 | 阅读 | 类别 | 判定依据 |
|---|---|---|---|---|---|---|---|---|
| **MASA**，Yan 等，arXiv 2306.16316；ICRA 2024，DOI 10.1109/ICRA57147.2024.10610949；**正式发表** | Humanoid、A1、Ant、TriFinger（仿真；TriFinger 另有离线实验） | 智能体 = 对称部件（A1 和人形 2 个，TriFinger 3 个，Ant 4 个）；一套共享策略；每个智能体拿到**整机观测变换到自己坐标系**的版本 o_i = T_i(o)；多智能体 PPO；无前/后标志 | "Parameter Sharing" in MARL "drastically reduces the optimization space and speeds up the learning process"（Intro）；"observation and action space grows exponentially"（Intro，指自由度） | 无 | 有。单智能体基线 SA、不做变换的共享版 MA 等，同超参，5 个种子，只有曲线：MASA "significantly outperforms other baselines across all 5 tasks"；不做变换的 MA 失败 | V | **B**（R1） | 方法与 P1 同类（整机观测变换后喂共享策略）；动机是 M2 的一般形式；无故障。A1 上只分左右 2 个智能体，不是逐腿 |
| **MASQ**，Liu 等，arXiv 2408.13759v2；**预印本**，无出处 | Go2 | 智能体 = 每条腿；4 腿共用 1 个 actor（MAPPO）；每腿 35 维观测含腿编号和相位偏移；**无坐标变换**；全局 critic。文中对 actor 输入有两种不一致描述（4×35 拼接 vs 各自独立） | "improves training efficiency and robustness"（Intro）；"allows the robot to share experiences"（Intro） | 无（"鲁棒性"是外力推搡） | 对 "PPO student-teacher baseline" 画曲线，约 1e8 步，"five tests"；未明说同预算，无数字 | V | **B**（R1；方法部分，M2） | 逐腿共享 + 训练效率动机；但无变换、无故障 |
| **MASH**，Liu 等，arXiv 2508.10423v1；**预印本**，无出处 | 人形 BanXing | 每条肢体一个智能体；两腿共 1 个 actor，两臂共 1 个 actor；MAPPO；每腿 32 维观测 + one-hot 编号；**无变换** | "MASH accelerates training convergence and improves whole-body cooperation ability"（摘要） | 无 | 有。对单智能体 PPO，同 3000 回合；达到收敛的迭代数 1306 vs 1661、1017 vs 1238；种子数未写 | V | **B**（R1） | 同 MASQ：共享 + 效率，无故障 |
| **Sartoretti** 等，arXiv 1901.08537；IEEE T-RO 35(5) 2019；**正式发表** | 六足实机、蛇形（任务是靠 CPG 肩部偏移调平机体，不是直接力矩控制） | 每条腿一个 A3C 工作器，共用同一策略；**每个智能体只看本腿局部量** | "standard approaches using a centralized controller simply cannot train the agent fast enough"（Discussion）；"dimensions of the state-action spaces explode combinatorially"（II-B，指联合状态-动作空间，不是故障组合） | 没有故障实验；仅有六足拆成四足的定性演示（静态站稳），并"设想"可用于关节/肢体失效（Conclusion） | 有。集中式网络（文中称大一倍）500 回合无明显进步；分布式 176 回合收敛；单次运行，种子未写 | V | **B**（R1） | 逐腿共享 + 训练效率先例；观测是局部不是全局；无故障实验 |
| **ROLT**，Guo、Gao，arXiv 2507.04039v1；**预印本**，无出处 | A1 仿真；六足仿真；Go1 实机零样本 | 每条腿一个 token，共享 Transformer（2 层）；单智能体 PPO；token 含该腿 10 步历史、指令、IMU；用"动作 token"代替位置编码，无腿编号 | "once a leg has a calf joint broken, and the robot learns to walk in such failure, one could expect the fault-tolerant experience mastered by this leg could be transferred to other legs"（III-A） | 训练：健康 + 仅右前腿小腿锁死。测试：左前、右后、左后**各单独一条**腿、每次一个关节（不是同时两条腿）。六足：训练 3 个单关节失效，测 9 个没练过的单关节（力矩置零）。故障何时发生：未写 | **故障实验里没有普通 MLP 对照**（只比 RMA、ROAM、位置编码消融）；种子数未写；训练 4 亿步。六足 ROLT 9 例都不摔，RMA 摔倒情形见 V1 表 | V | **B**（R1，跨腿迁移动机，问题部分） | 机制和动机（一条腿的容错经验迁移给其他腿）已被明确提出并做了实验；问题只部分重合（单关节、仅测试时、无普通网络对照）。注意协议里 B 要求"确认没有执行器失效实验"，ROLT 有，见 §11 |
| **JAT**，Li 等，"JAT: Reinforcement Learning with Joint-Aware Transformer for Hexapod Damage Locomotion"，DOI 10.1109/IJCNN69854.2026.11729603；IJCNN 2026；**正式发表** | 六足（JetHexa 实机） | 仅摘要："models joint-level structure and damage context through cross-attention"；另有"免学习的损伤识别模块"。是否参数共享：未知 | 摘要："Universal control policies often fail under local actuator damage because failure changes the effective action space and weakens credit assignment." | 摘要：锁死/失效两种；实机三执行器同时损坏；有无没练过的：摘要未写 | 摘要："outperforms MLP and Transformer baselines"；预算、种子未知 | **摘要** | **U**（R1） | 全文打不开。协调者标注"可能最有杀伤力"；见 §4.4 的专利线索 |
| **Whitman** 等，"Learning Modular Robot Control Policies"，arXiv 2105.10049；IEEE T-RO 39(5) 2023，DOI 10.1109/TRO.2023.3284362；**正式发表** | 腿/轮模块化机器人（仿真） | 同类型模块共享一个网络（"all legs on a hexapod share the same network parameters"）；GNN 消息传递；每个节点只看本模块局部量；基于模型的 RL + 行为克隆，**不是 PPO** | "there is a combinatorial exponential explosion in the number of specialized robot designs"（Intro，指设计数）；"a leg should function differently when used as a front or rear limb"（Intro）；"sample efficient training"（Conclusion，**指学到的动力学模型，不是策略训练**） | 无；零样本迁移到 132 个没见过的构型 | 对"硬件条件 MLP"和"共享主干 MLP"；GNN 策略平均更高、方差更窄；预算和种子未写 | V | **E**（R1）；按协议更像 **B**，**待协调者确认** | R1 的理由是"组合论点针对设计数"。但它也是"按肢体共享 + 样本效率"，正是协议里 B 的例子；故障、问题不同。见 §11 |
| **Hakoda** 等，arXiv 无；Front. Robot. AI 13, 1816301，2026，DOI 10.3389/frobt.2026.1816301；**正式发表** | A1 等 10 个对称任务（含 Bi-DexHands） | 左右两侧：同一个网络对原状态和镜像状态各调用一次，动作再映射回来；PPO，耦合重要性比，批评了 MARL 写法的"分侧裁剪" | 摘要：训练不稳定（"DRL training is inherently unstable"）；贡献：减少有效动作维度并保持标准 MLP 结构。样本效率是测量结果，不是写明的动机 | 无 | 有。PPO、增广、EMLP、MARL、本文，5 个种子；10 个对称任务里 9 个最高回报；达到 100% 的步数 9/10（Sec 5.1）与 7/10（Sec 4.1.2）两处说法不一致 | V | **D**（我提议），**待协调者确认** | 方法与"左右各调用一次共享网络"相同；动机是稳定性；无故障 |
| **Wu** 等，PLoS ONE 21(8): e0356505，2026，DOI 10.1371/journal.pone.0356505；**正式发表** | 低成本舵机四足实机（8 个关节） | 每条腿一个智能体，4 腿共用 1 个 39,560 参数的 actor；23 维局部观测 + 广播协调信号；CPG 残差；CTDE + PPO；**无变换** | 动机是低成本平台的模块化与部署："reduces actor storage by 75%"（指部署存储，不是训练效率） | 无 | "RL-only" 集中式 PPO 基线同时去掉了 CPG 先验，不是干净对照；20 次独立评测；种子未写 | V | **D**（我提议），**待协调者确认** | 逐腿共享的写法，但动机是部署成本，无故障，无训练效率主张 |
| **Schilling** 等，arXiv 2005.11164；IROS 2020，DOI 10.1109/IROS45743.2020.9341754；**正式发表** | PhantomX 六足（Gazebo 仿真） | 每条腿一个控制器（"six such networks are used"）；**是否共享权重：原文未写**（卡片里的"不共享"是推断）；输入含本腿 + 相邻两腿 + 机体姿态（42 维）；PPO | "the simpler organization is learned faster compared to holistic approaches"（摘要） | 无（相关工作称单腿丢失是"singular event"） | 有。集中式（84 入 18 出），各 15 个种子，5000 轮：平均 546.70±131.23 vs 657.11±68.07；分散式在第 2187 轮达到集中式最终水平 | V | **B-partial**（我提议），**待协调者确认** | 逐腿控制器 + 学得更快的动机；是否共享未知；无故障 |

### 3.2 问题/动机近邻（V2 核对的 16 项）

| 论文 | 平台 | 方法 | 作者写明的动机（原文摘录，章节） | 故障 | 与普通网络同预算对比及结果 | 阅读 | 类别 | 判定依据 |
|---|---|---|---|---|---|---|---|---|
| **SGMA**，Bao 等，arXiv 2502.01521（读的是 v4）；**预印本** | ANYmal D、G1 人形；有实机 | 整机 MLP/RNN + PPO；把对称变换用在**轨迹数据增广**上；没有按肢体共享的模块 | "This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries"（I）；"a quadruped robot with a failed left-front knee joint has a symmetric counterpart where the right-front knee fails"（III-B）；"rely on collecting costly data for every possible scenario"（VII） | **单个**关节；机制（置零还是锁死）未写；训练：ANYmal 左前腿 3 个关节，其余腿的关节靠增广；故障是否运动中发生未写；全文没有故障数量的计数 | 对 Rand（全部变体）和 NoAug，5 个种子，只有曲线；"comparable to Rand-Memory" | V | **B-partial**（R1） | 对称复用 + 训练效率 + 关节失效；做法是增广不是共享网络；单关节 |
| **ReLimb**，Chen 等，arXiv 2612.08960 v1；**预印本**，作者注明"Preliminary version" | 轮腿机器人，16 个电机（实机有动作） | **一个整机 MLP**，输出 = 对策略输出与其镜像输入输出取平均（左右镜像等变）；PPO；观测里有 16 个在线失效标志；无逐腿共享 | "A robot that has lost a left leg is no longer mirror-symmetric, but every left-leg loss has a right-side twin. ReLimb makes the policy exactly left-right equivariant by averaging it with its mirror image and trains single-leg damage on the left side alone."（I）。**没有**组合数或训练效率的句子（关键词核对） | 截肢等级 1–4（轮、转向模块、小腿、整条腿）+ 单电机"limp"（无力矩）和"unpowered"；单腿到最多 4 条腿（最多 12 个电机）；56 个类 × 镜像 × 方向 × 时刻 = 448 个测试条件；行驶中发生（0 秒或 5 秒；实机拉线 8 次）；单腿损伤的右侧镜像**从不训练** | 3 个对照臂，**全是整机网络**，8000 次更新，每臂 3 个种子：镜像平均 72.9%（两侧差 0.0），镜像增广差 1.7 点，不处理对称差 20.0 点。无逐腿共享网络对照 | V | **C**（R1） | 问题大体已被预见（轮腿、16 电机、多电机、行驶中、镜像等变）。区别：整机网络；损伤主要按"肢体截断等级"定义；无组合数或效率动机 |
| **MoE-FT**，Turrisi 等，arXiv 2606.25965 v2；**预印本** | 四足（IsaacLab），有实机 | 共享编码器 + K 个专家（每种故障条件一个）；整机输出；靠故障检测网络选专家 | "As the number of fault conditions increases, this can lead to representational interference and reduced learning efficiency."（II-A）；局限：扩展到更多故障条件"may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts"（IV） | 整腿失效；4 种条件（无故障、左前、后腿、左后+右后同时）；无留出；告知失效情况 | 对"同等大小"的整体 PPO，8192 个机器人/条件；种子未写 | V | **E**（R1） | 指出相关难处，但答案是分专家；提到参数共享只是未来工作 |
| **CAPABLE**，Khoshnazar 等，arXiv 2610.11971 v1；**预印本** | Franka 机械臂 + 冻结的 VLA（视觉-语言-动作模型） | 一个时序编码器在 7 个关节间共用权重；整臂残差策略（SAC）；不是逐肢策略 | "the fault space--spanning the affected joint, failure type, and severity--is too large to cover during training"（I）；"an estimator learned from failures of one joint can transfer to another"（I） | 单个关节锁死；训练 j0、j4、j5、j6，测 j2；留一法测 6 个关节；另有 5 种没见过的故障类型 | 对**参数量差不到 1%** 的全局历史 SAC，3 个种子：没见过的关节 59.3% vs 41.9%。去掉共享编码器的版本 45.8%（参数多 50%） | V | **B-partial**（R1） | 把"故障空间太大"与"跨关节共享编码器"放在一起；机械臂、单关节。关键词核对：combinat、exponential、enumerat 均 0 次 |
| **Higher-Order Morphology Priors**，You 等，arXiv 2610.10934 v1；**研讨会接收**（IROS 2026 BLPC Workshop），不是正式会议论文 | Go1（12 个关节），仿真 | 单元复形上的 Hodge 消息传递；同一个解码器逐关节使用；**逐关节共享权重的 MLP（MLP-D）只是基线** | "rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?"（I） | **恰好 2 个**执行器；66 对，练 44 对，**留出 22 对**；运动中发生：否（每回合固定） | 参数相同、同预算（4 亿步）、种子 11/12/13：留出对上 MLP-C（普通）19.98/存活 0.88；**MLP-D（逐关节共享）18.15/0.83**；Hodge-F 22.40/0.94。健康条件下 MLP-C 33.88 也高于 MLP-D 31.17 | V | **C-partial**（R1） | 多执行器 + 留出组合已有；逐关节共享 MLP 在同预算下不如普通 MLP（反面证据，见 §8） |
| **Zhao** 等，arXiv 2309.14792（v1 题 "Less Is More: Robust Robot Learning via Partially Observable Multi-Agent Reinforcement Learning"，v4 题 "Exploiting Local Observations for Robust Robot Learning"）；**预印本** | Husky 底盘 + Franka 机械臂（实机）；MPE、Pursuit 基准 | 两个智能体（底盘、机械臂，**不是关节**）；比较单智能体、全局观测 MARL、局部观测 MARL；命题"完全可观测 + 因子化策略 + 共享奖励"下策略梯度等价，各智能体**各有自己的参数**，没有参数共享实验 | "clear criteria for choosing between these approaches remain underexplored"（摘要） | 机械臂智能体整体失效，仅测试时，1 个；训练只有健康 | 三种配置同设置；机械臂失效时全局 MARL 三次都发散，单智能体相对稳定（v4）。v1 与 v4 对全局 MARL 的网络结构描述互相矛盾 | V | **E**（R1） | 只与"能否叫多智能体"这个讲法问题相关，没有腿、没有参数共享 |
| **COMPOSER**，Zhang、Niu、Liu、Zhao，arXiv 2310.00871；ICRA 2024，DOI 10.1109/ICRA57147.2024.10611040；**正式发表** | 蛇形机器人（仿真） | 每个关节一个智能体，策略共享；局部观测 + 自注意力通信；MAPPO；无坐标变换，无前/后标志 | "Training a centralized policy ... can be highly inefficient"（I，动作空间随自由度指数增长）；假设 1："the modular policy ... can improve learning efficiency"（IV） | 训练：无故障。测试：8 个智能体里 1 或 2 个动作置零（每回合开头随机选），或 1 个观测置零；成功率 0 / 1 / 2 个故障：PPO 0.51 / 0.28 / 0.17，MAPPO 0.76 / 0.52 / 0.28，COMPOSER 0.90 / 0.55 / 0.33 | 对整体 PPO（"zero-padding PPO"）、MAPPO 等，3 个种子；未明说同步数 | V | **B**（我提议，问题部分），**待协调者确认** | 关节级共享 + 效率动机 + 测试时 1–2 个故障；但蛇形，训练无故障。与 ROLT 同样不符合协议 B 的"无失效实验"，见 §11 |
| **UMC**，Qiu 等，arXiv 2502.03035；**预印本**（两处标题不同；"ICML"出处找不到） | A1、Solo8、H1、G1 | 每个关节一个 token + 损伤检测 token；Transformer 或 MLP 编码器；整机网络；两阶段训练；分词器权重是否跨关节共享：未写 | "these methods raise concerns about their complex maintenance, generalization to various damaged conditions"（I） | A1：训练 2–4 个关节，测试 4–5 个；关节组合随机选；推理时在回合中途发生；无组合总数 | 对不用 UMC 的 NM 基线（Transformer 和 MLP 各一个）；平均提升 36%（Transformer）和 39%（MLP）；种子、同预算未写 | V | **E**（R1）；核对显示多关节设定已有，建议 **C-partial**，**待协调者确认** | 没有按腿/关节共享作为答案；但"训练 2–4 个、测试 4–5 个关节"比我们的设定还多 |
| **DEFT**，Briscoe-Martinez 等，arXiv 2602.02895；ICRA 2026（"to be published"）；**接收** | Franka 机械臂（固定底座） | 一个扩散模型轨迹生成器，以"执行器可用性向量"为条件；无共享、无模块 | "each joint can fail independently in multiple ways, and this complexity scales combinatorially with the robot's degrees of freedom"（I）；"scale poorly with the combinatorial space of failure types"（II） | 每个条件随机 1–7 个关节（锁死/限位/限速）；共 4.7k 个条件，22% 域内、78% 域外；不是运动中发生；告知失效向量 | 对 RRT、微分逆运动学；ID 78.33 vs OOD 73.61；不是对普通策略的同预算对比 | V | **E**（R1）；核对显示它原文写了 M1 并测了多关节留出，建议 **C-partial**，**待协调者确认** | 直接写了"故障组合随自由度组合式增长"，答案不是共享；机械臂 |
| **ARER-MetaRL**，Wu 等，PLoS ONE，2026-10-16，DOI 10.1371/journal.pone.0361099；**正式发表** | Isaac Sim 12 自由度四足 | MLP，隐藏层分成并行子模块按任务门控 + 梯度正则；内循环 PPO；**无逐腿共享**；部署时需 5 步梯度更新（非零样本） | "Designing a separate recovery controller for every configuration is impractical."（1）；"gradients from tasks involving different legs, joint types, or combinations of locked joints can interfere with one another"（1） | 锁死关节；元训练 0–3 个，严重度测试最多 6 个同时；起始时刻方案未找到；不告知 | 对单任务 RL 基线：一个关节卡住 0.86/0.84 vs 0.21/0.18；六个 0.55/0.54 vs 0.05/0.03（MELV/MERP）；同预算未写 | V | **E**（R1）；核对显示多关节（最多 6 个）已有，建议 **C-partial**，**待协调者确认** | 动机是"为每种构型单独设计不现实"，答案是元学习 + 子模块，不是逐腿共享 |
| **MS-PPO**，Wei 等，arXiv 2512.00727 v3；**预印本** | Go2 | 图神经网络 actor，C2（左右反射）等变；"share parameters consistently across symmetry orbits"；critic 不变 | "Parameter sharing based on topology therefore does not guarantee that mirrored observations result in correspondingly transformed actions."（摘要）；用参数量 34.6%（摘要） | 单关节零力矩，从回合开头起，30% 的回合；12 个关节全部练过；不告知；局限句："do not establish robustness to simultaneous faults" | 5 个种子；MS-PPO 更早达到最高回报；参数 732,046 vs 2,113,945 | V | **B-partial**（我提议），**待协调者确认** | 结构共享 + 对称 + 关节失效 + 效率；单关节、无留出。V2 更正：说"四条腿当可互换"的是基线 MI-PPO，不是 MS-PPO 自己 |
| **Li** 等，"Empirical Study on Robustness and Resilience in Cooperative MARL"，arXiv 2510.11824；NeurIPS 2025；**正式发表** | DexHand、四旋翼群、交通、电网（主环境）；MPE/SMAC/MaMuJoCo 只在附加检查 | 经验研究，不是方法 | "While parameter sharing improves sample efficiency, it hinders the learning of agent-specific features"（Finding 5） | 无执行器失效（"鲁棒性"指观测/动作/环境扰动） | 8 万多组实验；参数共享"often reduces cooperation, robustness, and resilience" | V | **E**（R1） | 只是"共享不一定好"的一般性证据，不涉及腿和执行器失效 |
| **Abdolhosseini** 等，"On Learning Symmetric Locomotion"，ACM MIG 2019，DOI 10.1145/3359566.3360070；**正式发表** | Walker2D/3D、Stepper、Cassie（物理仿真） | NET：同一个策略模块用于状态和镜像状态各一次（左右）；另有 DUP、LOSS、PHASE | 假设："Naively, exploiting symmetry might be expected to yield a 2x learning speedup" | 无 | 5 次运行；"Regarding learning speed, the symmetry enforcement methods have no consistent and predictable impact, positive or negative"；BASE 在 Walker3D 最终回报最高 | V | **B-partial**（我提议），**待协调者确认** | 动机（学得更快）已有但被自己的实验否定；方法只有左右；无故障 |
| **Cully** 等，"Robots that can adapt like animals"，Nature 521:503–507, 2015；arXiv 1407.3501；**正式发表** | 六足、8 关节机械臂 | 离线生成约 13,000 个解的行为-性能地图，受损后在线贝叶斯试错；非 RL 策略 | "require a pre-programmed contingency plan for every type of potential damage, an impracticality for complex robots"（摘要/I）；"our robot does not have a predefined strategy for how to cope with every possible damage condition" | 六足 5 种预定义损伤；机械臂 14 种；都是单独的条件，不是组合枚举 | 不适用 | V（只核对动机句） | **C**（我提议），**待协调者确认** | "损伤无法穷举"的动机已有；解法是在线适应；原文没有 combinatorial 一词 |
| **Allard** 等，"Hierarchical Quality-Diversity for Online Damage Recovery"，GECCO 2022，DOI 10.1145/3512290.3528751；arXiv 2204.05726；**正式发表** | 六足 | 分层行为库；底层：每条腿一个开环控制器库；是否六腿共用同一张库：**原文未写** | "Finding a large behavioural diversity for these multiple skills often leads to an intractable exponential growth of the number of required solutions."（摘要，**指技能/行为的数量，不是故障组合**）；"It is impossible for a robot to have a pre-defined solution for each possible situation."（相关工作） | 7 个任务：每次卡住不同的一条腿，第 7 个同时卡住两条中腿 | 不适用 | V（只核对动机句） | **C-partial**（我提议），**待协调者确认** | 见 §11：R0 把它当作"故障组合爆炸"的先例，核对显示"指数增长"说的是技能库规模 |
| **Joint-Health-Aware RL**，Zhang、Wang、Zuo，arXiv 2610.41348 v1；**预印本** | Walker、Go2、Cassie、Panda | 整机策略，条件于估计出的逐关节"健康向量"；健康估计器 HealthNet 是共享 MLP（不是逐腿策略） | "few explicitly represent how much actuation capability remains at each individual joint"（I） | Go2 同时 1–8 个关节退化（固定采样网格：1 个关节 48 种，d=2..8 各 256 种）；Walker d=0..3 全枚举 1,545 个条件；回合内固定；不告知（估计） | 对"退化训练、无健康输入"基线，同网络大小、同算法、同预算；3 个种子 | V | **E**（R1）；核对显示多关节（最多 8 个）已有，建议 **C-partial**，**待协调者确认** | 没有逐腿共享；V2 更正：Go2 不是全枚举，是采样网格 |
| **FT-WBC**，Zhong 等，arXiv 2606.24466 v2；**预印本**（OpenReview 标 CoRL 2026 Poster，PDF 里无出处，未确认） | 四足 + 机械臂 | 上下肢分离策略 + 故障估计器 + 姿态自适应模块；整机腿策略；无共享 | 局限："it currently targets single-actuator failures and does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional"（6） | 训练：一条腿的 3 个关节同时受损（概率 0.95）；评测一次一个关节；运动中发生 | 对 Robo-Duet 和消融；种子未写 | V | **E**（R1） | 只在局限里提到组合数"高维"，没有解决 |

### 3.3 协调者点名但没有 V 核对的论文

| 论文 | 平台 | 方法 | 动机（摘录） | 故障 | 同预算对比 | 阅读 | 类别 | 判定依据 |
|---|---|---|---|---|---|---|---|---|
| **Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL**，OpenReview JwpvRd730L；CoRL 2026 Poster（OpenReview 所示，未在出版方核对） | 四足（Isaac Gym + 实机） | 疼痛启发的奖励 + 暴露执行器健康线索的"本体感知模块" + 故障概率课程 | 摘要："Traditional fault-tolerant control methods typically rely on explicit fault detection or handcrafted recovery strategies, which limit their responsiveness and generalization." | 摘要："weakened-motor and locked-joint faults"，数字不在摘要里 | 未知 | **摘要**（OpenReview 的 PDF 返回 403） | **U**（R1） | 全文打不开，没有任何否定性结论可以建立在它上面 |
| **MetaMorph**，Gupta 等，arXiv 2203.11931；ICLR 2022；**正式发表** | UNIMAL 设计空间（MuJoCo），PPO | 每个模块一个 token，Transformer，跨 token 共享权重 | 摘要："given the exponentially large number of possible robot morphologies, training a controller for each new design is impractical."；"significantly more sample-efficient (5×) than training independent MLPs" | 无；只测动力学/运动学变化 | 对每个机器人单独训练的 MLP | raw（S2 全文，未经 V 核对） | **E**（R1）；按协议更像 **B**，**待协调者确认** | 与 Whitman 同类：共享 + 形态数量的组合论点 + 样本效率；对象是形态不是故障。未独立核对 |
| **Verhaegen** 等，"Fault Tolerant Flight Control - A Survey"，2010（EPFL 副本 `2010_Garteur.pdf`）；综述章节 | 飞机 | 无（综述） | 2.6.2.1："A severe limitation for larger systems is that the number of models required increases exponentially with the number of simultaneous failures considered." | 多个同时发生的执行器失效 | 不适用 | raw（G1 读了全文并检索）；**卷名/DOI/ISBN 未确认** | **E**（R1） | 经典容错控制里"枚举失效情形随同时失效数指数增长"的权威表述。引用细节未确认，不能直接进参考文献 |
| **Miguel-Blanco、Manoonpong** 2020，Front. Neural Circuits 14:46，DOI 10.3389/fncir.2020.00046；**正式发表** | 仿真 4、6、8、20 足 | 每条腿一套相同的 CPG 控制回路 + 前向模型 + 在线双速率学习；腿之间只通过负载感知耦合；**不是 RL，没有共享学习的权重** | 摘要："They can also quickly adapt their gait to deal with injury or damage." | 随机截肢任意腿，最多一半的腿（四足 2 条）；每台 500 次；无训练/测试划分（在线适应） | 不适用 | raw（G1 读全文） | **E**（我提议），**待协调者确认** | 多腿损失已有，但非 RL、无共享权重、腿级而非电机级。文中"large number of configurations"只是用来解释方差 |

### 3.4 其他在原始卡片里出现、未经 V 核对的条目（简表，不参与结论）

| 论文 | 要点 | 阅读 | 备注 |
|---|---|---|---|
| **AcL**，arXiv 2503.21401，预印本 | 11 个故障情形各训一个老师，学生靠风格奖励学；零力矩，"up to four faulty joints across one or two legs"（Go2 实机）；"Training all fault cases within a single model may result in gaits that do not correspond to specific faults" | raw（S3 全文） | R1 判 E。该文有 ≤4 个关节同时失效的设定，且观点与"一个普通网络练所有组合"相反。V 没核对 |
| **Findik** 等，arXiv 2407.19128、2407.19144（IEEE UR 2024、CDC 2024） | MaMuJoCo-Ant，每腿一个智能体；一条腿不能动，收敛后注入并继续训练恢复；假设已知哪条腿坏 | raw（S1 全文） | 只有单个故障；恢复靠再学习 |
| **Khan** 等，Machines 12(12):902, 2024 | Pegasus 轮腿四足，每腿一个智能体，各自专用 actor/critic（**不共享**）；MATD3；无故障 | raw（S1 全文） | 唯一检索到的"轮腿 + 腿为智能体"。无运动引导时，MA-RL 比 SA-RL 收敛更差（见 §8） |
| **DEMOS**，arXiv 2306.17411，RA-L 2023 | 电机分组去中心化，明确"policy parameter sharing can not be adopted"；单电机卡死，只测试 | raw（S1、S2 全文） | 反对共享 |
| **Body Transformer**，arXiv 2408.06316，CoRL 2024 | 附录 F.2："the use of tokenizers shared across different limbs for Transformer-based policies hinders efficient learning" | raw（S2 全文） | 反面证据，见 §8 |
| **NerveNet**，ICLR 2018 | "basically matches the performance of MLP in terms of sample efficiency"；有"残疾迁移" | **只有项目页**，PDF 被拦截 | 反面证据，只是持平，且没读到全文 |
| **Shared Modular Policies**，arXiv 2007.04976，ICML 2020 | 每个执行器一个相同模块；单形态训练时"at a disadvantage"，与整体网络持平 | raw（S2 全文） | 持平，见 §8 |
| **Matsuura、Sato**，Artif. Life Robot. 2026，DOI 10.1007/s10015-025-01110-5 | 任意单个关节在行走中突然自由摆动，一个模型管 12 个关节，失效状态作为输入 | **摘要** | U |
| **FT-CPG**，RA-L 2025；**PMTRL-CPG**，ICIA 2025 | 单腿任意数量关节失效；多任务提取跨"故障情形"的共享特征 | **摘要** | U；PMTRL 共享的是跨故障情形，不是跨腿 |
| **Fiscko** 等，arXiv 2304.12458 | MARL 智能体掉线："2^N realizations ... untenable" | raw（S4） | 智能体层面的组合论点，不是腿 |
| **Hybrid-MASAC**（Fu 等，CoRL 2024）；**Leottau** 等（Artif. Intell. 2018） | "numerous combinations of foothold points lead to an exponential growth of the action space"；"combinatorial explosion of complexity ... Centralized RL" | raw | "组合式增长"措辞只用于落脚点、动作空间，不用于故障 |

---

## 4. 最接近的工作

### 4.1 MASA（Yan 等，ICRA 2024）

**是什么**：把机器人分成对称部件，每个部件是一个"智能体"，共用一套策略参数；每个智能体拿到的是整机观测变换到自己坐标系后的版本；用多智能体 PPO 训练。

**与我们重合在哪里**：
- 方法上最接近我们的 P1。"整机观测换到该部件的坐标系，再喂共享策略"。
- 动机 M2 的一般形式。"Parameter Sharing ... drastically reduces the optimization space and speeds up the learning process"（Intro）；"Parameter Sharing has been considered as a crucial element in MARL for efficient training"（III-C）。
- 同预算对比单智能体网络，5 个种子，结论是它明显更好（只有曲线）。
- 它自己的对照"共享但不做变换"（MA）会失败，说明有效的是**坐标变换**，不是单纯的共享或多智能体写法。

**区别**：
- 没有故障（训练和测试都没有；关键词 fault/failure/damage/malfunction 全文 0 次）。没有组合数的说法（combinat 0 次）。
- A1 上只分左右 2 个智能体（每个智能体管 2 条腿），不是逐腿。Ant 才是 4 个部件。
- 没有前/后标志，没有 1–4 个执行器失效。

**原文**：
- "Drawing inspiration from cooperative multi-agent reinforcement learning, we introduce novel network structures for single-agent control learning that explicitly capture these symmetries."（摘要）
- "To bridge the research gap, we propose to reformulate the control problems using a Multi-Agent Reinforcement Learning (MARL) framework to better leverage the symmetry structures."（Intro）

两句并列，说明 MASA 自己在"单智能体控制的网络结构"和"改写成 MARL 框架"之间摆动，这对 §5 有用。

### 4.2 MASQ（Liu 等，预印本）

**是什么**：Go2 四条腿各为一个智能体，四腿共用一个 actor，MAPPO 训练，全局 critic。

**重合**：逐腿共享一个 actor；动机 "improves training efficiency and robustness"、"allows the robot to share experiences"（Intro）；"Using a shared-parameter network instead of four separate actor networks helps reduce computational load"（IV-C）。

**区别**：
- 没有坐标变换。每腿观测带腿编号（one-hot）和相位偏移。
- 文中对 actor 输入有两种不一致的描述：4×35 = 140 维拼接，或每个智能体独立观测 + 共享量。没有代码可核对。
- 没有故障。"鲁棒性"是外力推搡。没有组合数的说法。
- 预印本，无出处；与普通网络的对比只有曲线，没有数字，未明说同预算。

### 4.3 ROLT（Guo、Gao，预印本）

**是什么**：每条腿一个 token，共享 Transformer，单智能体 PPO。

**重合**：它明确提出并做了实验的就是"一条腿的容错经验迁移给其他腿"。

**区别**：
- 故障实验是单关节（A1：只练右前腿小腿锁死，测其他腿各单独一条）；六足练 3 个单关节、测 9 个没练过的单关节。V1 更正过：不是"同时两条腿"。
- 故障只出现在测试时的未见情形；是否运动中发生未写。
- 故障测试里**没有**普通 MLP 对照，种子数未写。
- 动机写法是"分布外泛化"，没有"组合数量"或"同等训练量更好"的说法（combinat 只命中 "combination of limb modules"）。
- 用"动作 token"代替位置编码来区分腿；没有腿编号，也没有把整机观测重表达到某条腿坐标系。

**原文**：
- "Considering that the legs of legged robots have similar structures, we treat each leg as a token. This supports efficient dynamic and control knowledge sharing across different body tokens. For example, once a leg has a calf joint broken, and the robot learns to walk in such failure, one could expect the fault-tolerant experience mastered by this leg could be transferred to other legs."（III-A）
- "By training only in healthy conditions and FR limping situations, ROLT could still maintain walking in a fault-tolerant way when two new legs are limping. This proves that through proper design, even robot controllers can have the ability to raise one and infer three."（IV-A）
- "Locking one leg can't borrow experience for other legs, so they fail to generalize to other limping situations."（IV-A，指基线）

### 4.4 JAT（只读摘要）与专利线索

**是什么**：六足损伤运动控制，关节级 Transformer，用交叉注意力把"损伤上下文"纳入，使控制转向健康关节；另有免学习的损伤识别模块（DRM）。IJCNN 2026。

**我们只拿到的**：Crossref/OpenAlex/Semantic Scholar 的元数据和摘要。IEEE 全文打不开，arXiv 上没有预印本。Semantic Scholar 把它列为 ROLT 唯一的引用者（只见到引用边，没见到 JAT 文本）。

**摘要原文**：
- "Universal control policies often fail under local actuator damage because failure changes the effective action space and weakens credit assignment."
- "In simulation, JAT consistently outperforms MLP and Transformer baselines in stability, velocity tracking, and robustness across diverse lock/failure settings. On a JetHexa robot with severe triple-actuator damage, JAT remains effective in both lock and failure modes."

**专利线索（必须明确标注：只凭姓名匹配，不是论文，不可当作论文引用）**：中国专利申请 CN122239752A（公开日 2026-06-19，申请人为军事科学院国防科技创新研究院）。5 位发明人与 JAT 的 7 位作者中 5 位同名，术语也相同（关节维度交叉注意力、"DRM"、锁死/失效两种模式、"at most three joints"）。专利不等于论文，论文文本可能不同。专利里写的内容（Google Patents 页面，V1 亲自读过）：

- 动机："The difficulty with robot damage control is that the damage condition is not fixed and the strategy variety grows exponentially as the number of joint damage increases. The conventional solution is to manually design the gait library for specific damage situations, however, this set of control strategies requires enumeration of all damage situations for one damage scene, and the time and labor costs are high."
- 效率："The method solves the problem of low strategy training efficiency caused by more joints of the six-foot robot by using a joint dimension attention mechanism ..."
- 对按腿分组的评价："zhan et al designs an independent control strategy for each leg, and multi-agent mode cooperative control is adopted at the upper layer ... per-leg grouping tend to converge the training to a locally optimal solution"（意译，见专利背景部分）。
- 训练中含损伤："The morphology set consists of robot samples of up to three drive failures"，且空间上局限在一条腿："multiple actuator failures are limited to a single leg"；5 种损伤 × 2 种模式 = 每条腿 10 种，共 60 种配置等概率采样。
- 没有留出情形，没有数字；是否参数共享、RL 算法：未写。

**含义**：如果论文与专利一致，则它把 M1（策略种类随损伤数指数增长、需要枚举）和训练效率一起当动机，且损伤在训练中。差别可能在：六足、同一条腿上最多 3 个关节、关节级注意力而非逐腿共享。这些都必须读到论文才能确认。

### 4.5 ReLimb（Chen 等，预印本 v1）

**是什么**：轮腿机器人（16 个电机）的单策略损伤恢复。一个整机 MLP，输出与其镜像平均，保证左右镜像等变；单腿损伤只在左侧训练，右侧不训练直接测。

**重合（问题大体已被预见）**：轮腿、16 电机、行驶中损伤（0 秒或 5 秒；实机拉线 8 次）、多电机丢失（单电机的 limp/unpowered，到最多 4 条腿）、448 个测试条件、镜像等变、留出镜像类。

**区别**：
- 整机网络，不是逐腿共享的网络；"rear legs are translated copies of the front legs, so left-right reflection is the body's only symmetry"。
- 损伤主要按"肢体截断等级"和成类的方式定义（56 个类 × 镜像）；**没有**把"任意 1–4 个单个电机、2516 种组合"作为单位。V2 指出："the paper does not use '1 to 4 motors' as a unit."（是否测过任意单电机子集，原文没有给出。）
- 观测里有 16 个在线失效标志，部分告知哪个电机坏。
- 没有组合数或训练效率动机（关键词核对：combinat 1 次，是测试条件的定义；exponential、enumerat、sample-efficien 均 0 次）。
- 对照臂全是整机网络，没有对逐腿共享网络的对照。
- 这是 "Preliminary version; the complete paper will follow in a later revision"，所有数字都来自 v1。

**原文**：
- "A robot that has lost a left leg is no longer mirror-symmetric, but every left-leg loss has a right-side twin. ReLimb makes the policy exactly left-right equivariant by averaging it with its mirror image and trains single-leg damage on the left side alone."（I）
- "Mirror classes, never trained, succeed as often as their trained twins, on asymmetric bodies as well; without symmetry handling the held-out side falls 20.0 points behind."（V 标题）

V2 更正（E4）：S3 卡片说"3 条腿以上未评测"是错的，四条腿都损伤的情形在评测里有。

### 4.6 SGMA（Bao 等，预印本）

**重合**：把"关节失效"等任务变体的随机化称为样本低效，用对称变换从"左前腿失效"生成其他腿的训练经验；动机是训练效率。

**区别**：做法是数据增广，不是共享网络；整机策略，没有逐肢模块；单个关节；故障机制原文未写；没有故障数量的计数。

**原文**：
- "prevailing approaches still rely on exposing the agent to a wide range of explicitly randomized task variations--such as altered payloads, terrain properties, or joint failures--so that it can learn robust behaviors [8]. This strategy is inherently sample-inefficient: the agent wastes interactions collecting data for variations whose outcomes could have been obtained by exploiting the inherent symmetries ..."（I）
- "a quadruped robot with a failed left-front knee joint has a symmetric counterpart where the right-front knee fails, and the corresponding locomotion strategy can be obtained by reflecting the trajectory across the sagittal plane"（III-B）
- 自家反面：增广让直接任务变差："applying augmentation leads to a performance drop on direct tasks, with SGA-MLP performing worse than NoAug-MLP"（V-B）。

### 4.7 CAPABLE（Khoshnazar 等，预印本）

**重合**：同时有"故障空间太大练不完"和"跨关节共享一个模块"；有参数量差不到 1% 的同预算对比（3 个种子）；做了"留一个关节不练"的零样本迁移。

**区别**：机械臂 + 冻结的 VLA；单个关节锁死；共享的是故障估计用的时序编码器，不是动作策略；不是腿式、没有行驶；训练只有持久锁死。

**原文**：
- "Moreover, the fault space--spanning the affected joint, failure type, and severity--is too large to cover during training, requiring recovery to generalize to previously unseen actuator failures."（I）
- "Because the encoder weights are shared, a command-response pattern learned on one joint can be recognized on any other joint, including one whose failure was never observed during training."（IV-B）
- 对"共享"文献的归类："Sharing one module across the parts of a body is a well-established route to morphology-agnostic control. ... That literature shares modules across morphologies to generalize over bodies."（II-D）

注意：关键词核对 combinat、exponential、enumerat 均 0 次。R0 说 CAPABLE 属于"组合式增长/无法穷举"一类，原文只有"too large to cover"（见 §11）。

### 4.8 Higher-Order Morphology Priors（You 等，研讨会论文）

**重合**：多执行器同时退化（恰好 2 个）；66 对里练 44 对、留出 22 对；有逐关节共享权重的 MLP（MLP-D）作基线，并且与参数相同的普通 MLP（MLP-C）同预算（4 亿步、3 个种子）比。

**区别**：
- 共享的是逐关节的 MLP，**没有**做腿坐标系重表达；逐关节输入里有"limb and joint type"的静态标志。
- Go1，不是轮腿；每回合固定，不是行驶中突发；仿真；平地。
- 主方法是 Hodge 消息传递的图结构，不是共享腿网络。

**数字**（留出对，D->D）：MLP-C 19.98±0.50 / 存活 0.88；MLP-D 18.15 / 0.83；Hodge-F 22.40 / 0.94。健康条件训练、健康测试（H->H）：MLP-C 33.88，MLP-D 31.17。**逐关节共享的 MLP 在同预算下低于普通 MLP。**

**原文**：
- "MLP-D achieves a lower return and a higher velocity error, indicating that factorization alone does not explain the gain."
- "MLP-C improves rapidly early in training under both curricula"
- "We degrade two actuators at a time, giving 66 unordered pairs, split into 44 training and 22 held-out pairs."（V-B）

---

## 5. 两种讲法的对照

协调者裁定 R2：我们的网络用**单智能体 PPO、一个奖励**训练，每次调用都看整机观测，所以"多智能体"是一种**解释**，不是训练的形式化。MASA 自己也把它描述成"network structures for single-agent control"，只是"inspired by"多智能体参数共享。

**推荐表述**：按腿共享的（权重绑定、腿坐标系重表达的）策略；可以读作"参数共享、每个智能体都看全局观测"的多智能体写法；这个读法引 MASA/MASQ/MASH 来支持。

| | 多智能体讲法 | 结构化/等变策略讲法 |
|---|---|---|
| 已经这样讲的论文 | MASA（也用 MARL 框架 + 多智能体 PPO）、MASQ、MASH、Sartoretti、COMPOSER、Wu（PLoS）；Schilling（去中心化，是否共享未知） | MASA（摘要的"单智能体控制的网络结构"）、Hakoda（对称辅助策略网络，批评 MARL 写法）、Abdolhosseini（NET）、MS-PPO、SGMA、ReLimb；形态/图方向：Whitman、SMP、MetaMorph（经 raw 卡片，未核对） |
| 审稿人会提的反对 | 1. 我们是单个奖励、单个 PPO，每个"智能体"都看全局观测，是多智能体里最退化的情形（审稿必改项 1）。<br>2. Zhao 等：完全可观测 + 因子化策略 + 共享奖励下 MARL 与单智能体策略梯度等价。但注意 V2 更正：他们的智能体是底盘和机械臂，各有自己的参数，不涉及参数共享，所以这个结论**不能直接**套到我们头上。<br>3. MASA 自己的"共享但不变换"对照（MA）失败：起作用的是坐标变换，不是多智能体写法。<br>4. MASQ、MASH 没有坐标变换，观测描述还互相不一致；预印本。<br>5. Hakoda 指出 MARL 写法的"分侧裁剪"会让更新不一致；Li 等的大规模研究显示参数共享常常降低鲁棒性（但那里的"鲁棒性"是扰动，不是执行器失效）。 | 1. 我们的网络严格保证的对称只有左右镜像；前后靠 1 位标志区分，不是严格对称（审稿必改项 1）。<br>2. ReLimb 写明后腿只是前腿的平移拷贝，所以左右镜像是唯一对称；Whitman 说"a leg should function differently when used as a front or rear limb"；MS-PPO 批评把四条腿当可互换的基线忽视了"distinct spatial roles and the coordinate sign changes"。<br>3. 按肢体共享在多篇论文里同预算下不占优：Body Transformer、Higher-Order、Abdolhosseini、SMP（见 §8）。<br>4. 严格等变只能把 2516 种压成约一半等价类，其余"共享"是软的，要靠实验证明。 |
| 对我们的含义 | 可以说"可读作"，不要说"我们用了多智能体强化学习"。 | 可以说"权重绑定的、左右镜像等变的腿网络"；前后是软区分，要如实写。 |

---

## 6. 候选表述（协调者 R3 的 C1–C4，只评估，不背书）

证据强弱分三档：**强**（多种子、同预算、干净条件）、**弱**（单种子或旧条件或只有间接证据）、**缺**（没有数据）。

### C1 问题

> 轮腿四足行驶中任意 1–4 个（共 16 个）执行器突然失去力矩；给出一张"能力地图"，显示普通策略在这种分布上训练后，随失效数量增加如何退化。

- **文献依据（界定它的论文）**：
  - 设定上最近：ReLimb（轮腿、16 电机、行驶中、多电机、448 个条件）。
  - 多执行器同时失效已有：UMC（训练 2–4、测试 4–5 个关节）、JHA（Go2 同时 1–8 个）、ARER-MetaRL（最多 6 个）、AcL（最多 4 个关节、1–2 条腿，raw）、DEFT（1–7 个，机械臂）、Higher-Order（恰好 2 个）、JAT 摘要（实机三个）。
  - 所以"多执行器同时"本身不新；新的是组合：**任意单个电机子集（1–4 个/16 个，2516 种）+ 轮腿 + 行驶中突发 + 同预算对比**。这只是"在已记录的检索范围内没有找到"。
- **自有证据现状**：**弱**。E2 给出普通网络的退化曲线（0.86/0.61/0.28/0.11），但单种子；"成功"的定义、突发时刻的分布、按组合的细分，本目录里没有。
- **还需要补**：种子数；成功率的定义和各组合类型的细分；按失效数量的逐组合明细；与 ReLimb 设定差别的清楚对照（ReLimb 是否测过任意单电机子集，原文没给）。

### C2 发现

> 同样训练下，把策略在腿之间共享并做腿坐标系重表达，使坏 1/2/3/4 个时的成功率从 0.86/0.61/0.28/0.11 升到 0.95/0.84/0.54/0.26（单种子，待复现），没有故障时不下降。

- **文献依据**：
  - 支持"共享可以更好"：MASA（同预算，5 个种子，曲线）、Sartoretti（集中式不收敛）、Schilling（15 个种子）、MASH、CAPABLE（参数量对等，3 个种子，机械臂）。
  - 反对或持平：Abdolhosseini（"no consistent and predictable impact"）、Body Transformer（共享分词器"hinders efficient learning"）、Higher-Order（逐关节共享 MLP 低于普通 MLP）、SMP（持平）、NerveNet（持平，项目页）、MASA 自己的 MA（不变换会失败）、Khan（无引导时 MA-RL 收敛更差）。
  - 所以文献本身有分歧，在多故障条件下做认真的同预算测量是有信息量的（R0）。
- **自有证据现状**：**弱**。单种子；数字的条件有疑问（主文档 §6.1 说这组是旧条件，应以更干净的对比为准，见 §11）；"没有故障时不下降"这句话在本目录没有数据支持。
- **还需要补**：
  - 学习曲线和"达到某个成功率所需的迭代数"；
  - 普通网络训得更久是否追上（是更快还是上限更高）；
  - 参数量和每步计算量是否对等；
  - 多种子（探索阶段不做多种子，定型后先问用户）；
  - 无故障条件下的成功率；
  - 用单个腿故障、留出组合来看效果是否来自跨腿共享（见 C3）。

### C3 分析

> 为什么：普通网络不会把学到的东西跨腿迁移（镜像测试）；共享能走多远：坏 4 个仍然很低，不同组合之间量不出共享。

- **文献依据**：
  - 跨腿迁移已被提出：ROLT（单关节，测试时，无普通网络对照）、SGMA（增广）、ReLimb（整机镜像平均，右侧镜像类零训练达到 97.3%）。
  - 共享的边界：Higher-Order（共享逐关节 MLP 不如普通）、Body Transformer。
- **自有证据现状**：
  - "普通网络不跨腿迁移"：E1（左前 0.98，右前 0.00）。**弱**：较早条件、单种子；而且它是对普通网络做镜像，只说明任务对称（审稿必改项 3）。
  - "共享的上限"：坏 4 个仍低（0.26，E2）；组合之间量不出共享（S1 的 T8/TG，原始数据不在本目录）。**弱**。
- **还需要补**（主文档 §8）：
  - 用**共用腿网络**做"只练一条腿的故障，零样本测其余三条腿"（直接检验 C2 的机制；E1 不是这个）；
  - 留出组合；
  - 成功率对"该组合被练过多少次"的关系，两种网络各一条；
  - 精确对称下 2516 种的等价类个数。

### C4 动机措辞

> 故障组合数随数量组合式增长（引经典容错和损伤恢复文献），所以每个组合的练习很少；结构共享是已知的样本效率办法（引 MASA 等），它在多执行器故障下的价值**没有被测量过、且有争议**。

- **文献依据**：
  - 组合/无法穷举的论点：Verhaegen（"the number of models required increases exponentially with the number of simultaneous failures considered"，飞机，经典）；Cully 2015（"contingency plan for every type of potential damage"）；DEFT（"scales combinatorially"）；ARER-MetaRL（"impractical"）；与 JAT 同名作者的专利（名字匹配，不可引）。
  - 不能引的：Allard 2022 的"exponential growth"说的是技能库规模（见 §11）；CAPABLE 只说"too large to cover"。
  - 共享提高样本效率：MASA、Sartoretti、MASQ、MASH、Schilling 等；有争议：见 C2。
  - "没有被测量过"这一句要收紧：Higher-Order 已在 2 个执行器、留出组合、同预算下测过逐关节共享 MLP（结果不占优）；CAPABLE 在单关节下测过共享编码器。准确说法只能是"在已记录检索范围内未见按腿共享策略在 1–4 个执行器、轮腿、行驶中突发条件下的同预算测量"。
- **自有证据现状**：
  - 组合数本身是算术：16+120+560+1820 = 2516，**强**（但是算术，不是实验）。
  - "每个组合练得少"：**缺**。要靠"成功率对被练过次数"的关系（§8 第 1 条）。
  - "共享能缓解"：**缺**，反而有反面证据（审稿必改项 2）。
- **还需要补**：被练过次数的统计；等价类个数；留出组合；上面所有 C2 的缺项。

---

## 7. 不能写的说法

来自 `review_protocol_r1.md` 与主文档 §6：

1. "第一个提出跨腿共享参数"或"第一个把多智能体方法用于足式运动"。
2. 把"提高样本效率"当作新的动机。对称与参数共享文献里它早有完整表述。
3. "解决了组合爆炸"。自家证据不支持。
4. "没有相关工作"。只能写"在所列检索范围内、截至某日未检索到"。
5. 建立在单种子、旧条件证据上的结论性句子（现在的 E1、E2）。
6. "对没练过的组合有效"，除非做了留出组合的实验。

核对后新增（来自 V1、V2，避免把检索员的错误带进正文）：

7. 不要写"ROLT 测试时最多两条腿同时跛"。V1：ROLT 的故障案例都是单个关节、每次一条腿。
8. 不要写"ROLT 与普通 MLP 对比"。它的故障实验里没有 MLP 对照。
9. 不要说 Zhao 等证明了"关节级多智能体等价于单智能体"。它的智能体是底盘和机械臂，命题不涉及参数共享。
10. 不要把 Allard 2022 的"指数增长"说成针对故障组合；它说的是技能库规模。
11. 不要把 JAT 的专利当作 JAT 论文引用；专利只是姓名匹配的线索。
12. 不要说 MASQ/MASH 做了坐标变换；它们用腿编号，没有变换。
13. 不要说 Schilling 的逐腿网络"不共享"（原文未写）。
14. 不要说 ReLimb 没评测 3 条腿以上（V2 E4 更正）；也不要说它是"损伤只有 1–2 条腿"。
15. 不要把 Whitman 的"少用 10 倍数据"写成策略训练的样本效率；它指学到的动力学模型。
16. 不要说 MS-PPO 把四条腿当作可互换；这是它的基线 MI-PPO。
17. 不要说"多智能体强化学习训练了我们的网络"；训练是单智能体 PPO。

---

## 8. 对我们不利的证据

### 8.1 文献里的

| 来源 | 内容（核对过的） | 对我们意味着什么 |
|---|---|---|
| **Higher-Order Morphology Priors** | 同预算（4 亿步）、参数相同、3 个种子：逐关节共享权重的 MLP（MLP-D）在 2 个执行器退化的留出对上 18.15（存活 0.83），**低于**普通整体 MLP（MLP-C）19.98（0.88）；健康条件也是 MLP-C 更高。"factorization alone does not explain the gain" | 最直接的反面证据：共享的结构在多执行器退化下并没有赢过普通网络。注意它共享的是逐关节 MLP，没有腿坐标系重表达，所以不能直接说我们的网络也输；但审稿人会这么问 |
| **Body Transformer**（CoRL 2024，raw 全文） | 附录 F.2："the use of tokenizers shared across different limbs for Transformer-based policies hinders efficient learning" | 跨肢体共享输入输出层妨碍高效学习（Isaac Gym，A1 行走等，无故障） |
| **Abdolhosseini 2019**（V 核对） | 左右镜像共享，原以为 2 倍加速，实际"no consistent and predictable impact, positive or negative"；BASE 最终回报最高 | M2 的最早实证之一，结论是持平或更差 |
| **Li 等，arXiv 2510.11824**（V 核对） | 参数共享"often reduces cooperation, robustness, and resilience (t(161) = 7.01, p < .001)"，同时承认"improves sample efficiency"；"鲁棒性"是观测/动作/环境扰动，不是执行器失效 | 说明共享对鲁棒性有风险；但场景是 MARL 基准，不是腿 |
| **Zhao 2309.14792**（V 更正后） | 机械臂智能体失效时，全局观测的 MARL 三次都发散，单智能体相对稳定（v4 的解释："MARL (global) involves two policy networks operating over full state dimensions, likely requiring more training data"）。v1 与 v4 对网络结构的描述互相矛盾；智能体是底盘和机械臂，不是关节，没有参数共享 | 只能说明"全局观测的多智能体写法在智能体失效时不一定更稳"，不能说成关节级多智能体与单智能体等价 |
| **Khan 2024**（raw） | 唯一的轮腿 + 腿为智能体：每腿各自 actor/critic（不共享）；没有运动引导时 MA-RL 与 SA-RL 都在 100 左右，"MA-RL convergence is significantly worse" | 多智能体写法在轮腿上并没有收敛得更好（无故障、不共享） |
| **MASA 自己的 MA 对照** | 共享但不做坐标变换的版本失败："multi-agent structure itself (MA) cannot guarantee meaningful results" | 如果把"共享"当成原因就会被问；起作用的是变换 |
| **SMP**（raw） | 单形态上"at a disadvantage"，与整体网络持平 | 持平 |
| **NerveNet**（只有项目页） | "basically matches the performance of MLP in terms of sample efficiency" | 持平；没读到全文 |
| **SGMA** | 增广使直接任务变差："SGA-MLP performing worse than NoAug-MLP" | 复用经验有代价 |
| **Allard 2022 / JAT 专利** | 专利批评按腿分组的做法"tend to converge the training to a locally optimal solution" | 同作者线索的批评，名字匹配，不可引 |

### 8.2 我们自己的反面结果（主文档 §6.1 必改项 2）

1. 共用腿网络里，多个组合一起练，量不出共享（S1 的 T8 / TG）。数据不在本目录。
2. 老师教过的组合，不向没教过的组合扩散。
3. 坏 4 个仍然很低（E2 里是 0.26，普通网络 0.11；审稿意见写的是 0.26–0.28，见 §11）。
4. E1 只是对整体网络做镜像，说明任务对称，不说明共用网络跨腿迁移。

---

## 9. 检索日志汇总

所有检索日期均为 **2026-12-14**。每组只用主题词。arXiv 接口是精确字符串检索：零命中不等于没有这类论文。

### 9.1 按组

| 组 | 库和做法 | 检索式/调用次数 | 命中与筛选 | 缺口 |
|---|---|---|---|---|
| **S1** 单机器人当多智能体 | arXiv API（按相关度，max 40–80）；OpenAlex 全文检索；Semantic Scholar 前向引用；Web 搜索；后向追踪 | arXiv 18 条跑完，之后 5 条被 429 限流未执行；OpenAlex 约 8 条（前 12 条）；Semantic Scholar 引用 11 篇种子；Web 8 条（含 1 条中文） | 22 张完整卡片 + 约 12 条短条目。各检索式的命中数没有逐条记录 | arXiv 后半被限流，2026 年 11–12 月新论文可能漏；Google Scholar、IEEE Xplore、CNKI/万方没查；Schilling NN 2021 等 6 篇没拿到全文 |
| **S2** 结构共享与对称 | 按 arXiv 号直接取 HTML（24 个）；arXiv API 与 Semantic Scholar（4 条标题检索）均 429；OpenAlex；Web 搜索；出版方页面；参考文献追踪 | OpenAlex 10 条；Web 4 条；出版方 3 个 | 25 张卡片（22 篇全文） | NerveNet 全文被拦截；前向引用没做；Rudin 2021、GET-Zero、Hong 2022 等没覆盖 |
| **S3** 容错文献的动机 | 下载并读 30 份左右 PDF（arXiv 号 29 个 + PMLR + 作者主页）；Web 搜索；Semantic Scholar 搜索接口 | Web 16 条；Semantic Scholar 4 条（2 条 429，2 条有结果）；arXiv API 全部 429/空，**关键词检索没有成功执行** | 32 张卡片；约 26 篇读了全文 | Damage-Aware、FT-Net、FT-CPG、GRUFD-FTC、PMTRL-CPG、Matsuura 等没拿到全文；前向引用没做 |
| **S4** 其他领域的相同动机 | Web 搜索；arXiv API（5 条有结果、十几条空）；未使用 Semantic Scholar（429）、OpenAlex | Web 14 条 | 约 35 张卡片，只读摘要、引言和命中段 | 空返回不能当"没有"；群机器人/无人机、灵巧手失效只做了很浅的检索 |
| **S5** 引用追踪 + 新文献 + 中文 | Semantic Scholar 引用（19 个种子 + 5 个追加种子）；arXiv API 第二轮；OpenAlex（2025 年起）；OpenReview（403）；Web 英文约 12 条、中文 6 条 | 引用：528 + 162 = **690 条**记录；arXiv 15 条 → 去重 **139 篇**；OpenAlex 18 条（日志里列了 15 条，含中文一组）→ 去重 **116 篇** | 新发现：ROLT、JAT、ARER-MetaRL；机器初筛漏过 JAT，所以筛选计数只是下界 | arXiv 第一轮结果作废（301/429，不采用）；OpenReview 被拦；中文库基本没覆盖 |
| **G1** 补搜 | arXiv API **38 条**（A1–A38，间隔 4 秒，无 429）；引用追踪 8 个种子（OpenAlex + Semantic Scholar）；OpenAlex 17 条（O1–O17，其中 7 条中文）；OpenReview 搜索接口 **37 条**；Web 16 次尝试（W1–W16） | arXiv 命中数从 0 到 96（如 A1 轮腿 + 故障 8 条；A8 多智能体 + 故障 96 条）；引用追踪筛了约 120 条引用记录 + 约 320 条参考文献标题；OpenAlex 中文 7 条共 175 个标题无相关 | 新找到：Miguel-Blanco 2020、Verhaegen 综述；其余全是外围（HAFT、Fault-Aware Policy Reuse 等，摘要级） | OpenReview 的 PDF 与 forum 返回 403；百度学术 403、CNKI 超时/验证、万方只有外壳、Google 被拦 |

### 9.2 G1 的 arXiv 检索式摘要（命中为 API 的 totalResults）

- 轮腿 + 故障（A1）：8 条，ReLimb 是唯一对口。扩展式 A5：9 条；A30（含 Go2-W）：5 条。无新对口论文。
- 腿式 + 容错/关节失效（A2、A6、A7）：15、17、21 条；全是已知集合。
- 多智能体 + 故障（A8）：96 条，筛标题 64 条，无新对口。
- 对称/等变 + 故障（A9、A33）：8、13 条；只有 MS-PPO 对口。
- 参数共享 + 故障（A10、A32）：12 条（均与腿/关节无关）、0 条。
- "fault combinations"、"failure combinations"、"exponentially many" + 故障（A4、A12、A13、A27、A28）：1、0、0、0、0 条（A4 的 1 条是活塞泵标定，无关）。
- 同时多失效（A34、A38）：0、7 条，无新项。
- 前向引用：ROLT 2 条（JAT 是唯一真正的引用者）、JAT 0 条、MASA 9–10 条、MASQ 11–12 条、MASH 5–7 条、SGMA 6–8 条、CAPABLE 2 条、Sartoretti 69–72 条；没有任何引用论文把"按肢体共享"加到执行器/关节/腿故障上。

---

## 10. 没查到 / 拿不到

| 项目 | 状态与原因 |
|---|---|
| **JAT 全文** | IEEE 付费页面打不开；arXiv 没有预印本；OpenAlex 标 closed；Semantic Scholar 未收录；只有摘要和一份姓名匹配的专利。这是 R0 结论的条件之一 |
| **Damage-Aware 全文** | OpenReview 的 PDF、forum 返回 403 人机验证，附件 404；只拿到摘要；没有 arXiv 版。这是 R0 结论的另一个条件 |
| 中文库 | CNKI、万方、百度学术、百度网页都没拿到可用结果（403、验证码、TLS 证书不符、JS 外壳）；OpenAlex 中文检索结果全是无关条目。中文文献**实质上没有覆盖**；之前留下的检索式需要有校园账号的人执行。三条学位论文只有题录 |
| Google Scholar | 被拦或无接口，没有做"被引用"列表 |
| IEEE Xplore、Scopus、Web of Science 站内检索 | 未做 |
| **两篇经典容错综述** | Zhang & Jiang 2008（Annu. Rev. Control 32(2):229-252）、Johansen & Fossen 2013（Automatica，控制分配综述）：没找到合法全文，没打开 |
| Verhaegen 综述的引用细节 | 全文读了，但卷名、DOI、ISBN 没有在文本里找到 |
| **NerveNet 全文** | OpenReview 的 PDF 被机器人验证拦截，只读了作者项目页 |
| 出版方付费或封闭 | FT-Net（RA-L 2023）、FT-CPG（RA-L 2025）、GRUFD-FTC（RA-L 2025）、PMTRL-CPG（ICIA 2025）、Matsuura 全文、T-Mech 六足、BioRob 2020 六足、WRC SARA 2024 六足 QPLEX、IJCAS 2025（连摘要都没有）、Schilling Neural Networks 2021 全文、LNCS "Reliability Reward"、两篇 SSRN |
| 只在引用里出现、没打开 | Rudin 2021、GET-Zero、Hong 2022、Sonmez 2024、Chen 2018 Hardware Conditioned Policies、Foerster 2016 / Chu & Ye 2017 / MAPPO / Tan 1993、van der Pol 的多智能体 MDP 同态网络 |
| 代码仓库 | 除 MoE-FT 的 README 外，一律没有打开；论文中"有代码"一类的陈述没有核对 |
| 检索接口的局限 | arXiv 接口是精确字符串检索，同义说法匹配不到；S1–S4 期间多次 429 限流，2026 年 11–12 月新论文可能漏；Semantic Scholar 对 2026 年 10–12 月的论文引用计数可能不全（ReLimb、Higher-Order、JAT 计数为 0）；S5 的机器初筛关键词会漏（JAT 案例）；无摘要的 70 余条只按标题判断 |
| 读到的深度 | 多数"全文"是读摘要、引言、实验设置、局限，再加关键词检索，不是逐字通读；"没找到"只表示"在读过的部分和关键词检索里没有" |
| MetaMorph、Body Transformer、SMP、NerveNet、AcL、Findik、Khan 等 | 只有检索员卡片，没有独立核对 |

---

## 11. 与核对结果不一致之处

### 11.1 协调者裁定 vs 已核对的事实

| # | 裁定 | 核对结果 | 建议 |
|---|---|---|---|
| 1 | R0：Allard 2022 属于"故障数量组合式增长/无法穷举"的先例 | V2 §15：Allard 摘要的 "intractable exponential growth of the number of required solutions" 指**技能/行为的数量**，不是故障情形。其相关工作有"impossible for a robot to have a pre-defined solution for each possible situation"（泛指） | 只引后一句，或只引 Cully 2015 |
| 2 | R0：CAPABLE 属于"组合式增长/无法穷举"一类 | V2：CAPABLE 的 combinat、exponential、enumerat 均 0 次；只有 "too large to cover during training" | 措辞改为"故障空间太大练不完"，不写"组合式" |
| 3 | R0：JAT 相关专利作为 M1 证据 | 专利只靠姓名与术语匹配，不是论文（V1 明说）。其"策略种类随关节损伤数指数增长，需要枚举"是专利的话 | 在文本里一律标"线索"，不进参考文献 |
| 4 | R1：ROLT = B，且协议里 B 要求"确认没有执行器失效实验" | ROLT 有执行器失效实验（单关节，测试时）。V1 更正：不是同时两条腿；没有普通 MLP 对照 | 类别可以保留 B，但协议的 B 定义要改成"问题部分重合"，否则与协议文字冲突。同样适用于 COMPOSER |
| 5 | R1：Whitman、MetaMorph = E（组合论点针对设计数） | 两者都是"按肢体/模块共享 + 样本效率"，正是协议 B 的例子（"为形态泛化或样本效率做按肢体共享"）。Whitman 的"样本效率"指动力学模型（V1），MetaMorph 未独立核对 | 建议至少 Whitman 升 B（问题不同），**待协调者确认** |
| 6 | R1：UMC、ARER-MetaRL、Joint-Health-Aware、DEFT = E，除非核对显示更多 | 核对显示更多：UMC 训练 2–4 个、测试 4–5 个关节（A1），推理时回合中途发生；JHA 在 Go2 上同时 1–8 个关节退化，3 个种子，同预算基线；ARER 元训练 0–3 个、测试最多 6 个；DEFT 1–7 个关节、4.7k 个条件、78% 域外，且原文写了"complexity scales combinatorially" | 多执行器同时失效这一半的问题设定并不新，建议升 **C-partial**，**待协调者确认**。R0 里"在这一规模上没有找到"仍成立（它们都不是逐腿共享） |
| 7 | R1：ReLimb "damage defined as limb truncation levels rather than arbitrary subsets of individual actuators" | V2：ReLimb 也有逐电机的 "limp"（无力矩）和 "unpowered"，一台电机到整条腿，最多四条腿；原文没有把"1 到 4 个电机"当单位，也没有给出是否测过任意单电机子集 | 区别点可以保留，但措辞改为"原文以截断等级和成类的损伤为单位，未见任意单电机子集的评测"，不要写成"没有逐电机" |
| 8 | R1：Higher-Order = C-partial，"shared per-joint MLP baseline loses to plain MLP" | 一致。补充：它共享的是逐关节 MLP，不是逐腿 + 腿坐标系；逐关节输入含 "limb and joint type" 的静态标志；论文是研讨会论文，作者是中学生加一位教师 | 引用时标"研讨会" |
| 9 | R2：MASA "itself describes 'network structures for single-agent control'" | 摘要里确有此句。但同一篇 Intro 还写 "we propose to reformulate the control problems using a Multi-Agent Reinforcement Learning (MARL) framework"，算法是多智能体 PPO | 两句都引，说明 MASA 本身两头摆动，不要只引一句 |
| 10 | R3 C2：数字 0.86/0.61/0.28/0.11 → 0.95/0.84/0.54/0.26 | 主文档 §6.1 必改项 3 称这组是旧条件，应以第 5000 轮的干净对比为准（"坏 2、3 个各高约 0.26"）；而这组数字坏 2 个差 0.23，坏 3 个差 0.26。本目录没有干净条件的数据 | C2 写进正文前要换数字 |
| 11 | R3 C2："没有故障时不下降" | 本目录没有任何数据支持 | 补数据，或删掉这半句 |
| 12 | R3 C4："没有被测量过" | Higher-Order 已测过逐关节共享 MLP 在 2 个执行器、留出对、同预算下的表现；CAPABLE 测过跨关节共享编码器（机械臂）；UMC、JHA 有同预算或基线对比 | 改成"在已记录检索范围内未见按腿共享在 1–4 个执行器、轮腿、行驶中突发条件下的同预算测量" |
| 13 | R0："Sartoretti"的先例可以支持 M2 | 一致。补充：Sartoretti 的智能体只看本腿局部量，不是全局观测；"explode combinatorially" 指联合状态-动作空间，不是故障组合；任务是调平，不是力矩控制 | 保持 B，注明局部观测 |
| 14 | R1：MASQ、MASH、Sartoretti = B"（method partial, M2）" | 一致。补充：MASQ、MASH 都没有坐标变换；MASQ 对 actor 输入有两种不一致描述；两篇都是预印本 | 一致 |

### 11.2 主文档里的旧说法已被 V1/V2 更正（本文件已采用更正后的版本）

| 位置 | 旧说法 | 更正 |
|---|---|---|
| 主文档 §3（ROLT 行） | "测试时最多两条腿同时跛" | 三个单腿情形各一条腿、每次一个关节；故障测试里无普通 MLP 对照 |
| 主文档 §3 line 66、S4 摘要（Zhao） | "全局观测下关节级多智能体等价于单智能体" | 智能体是底盘和机械臂；命题不含参数共享（V2 E8） |
| 主文档 §3 line 68（MS-PPO） | "把四条腿当作可互换、不做取反会变差" | 这是基线 MI-PPO，不是 MS-PPO（V2 E10） |
| raw_S1 1.8（Schilling） | "逐腿独立网络（不共享）" | 原文没写是否共享（V1） |
| raw_S3 2.9（ReLimb） | "3 条腿以上未评测" | 评测里有四条腿损伤（V2 E4） |
| raw_S3 摘要（Joint-Health-Aware） | "枚举评测全部退化组合" | Go2 是固定采样网格，Walker、Panda 才是全枚举（V2 E11） |
| raw_S3 2.12（FT-WBC） | "训练用力矩弱化、单执行器；CoRL 2026" | 训练时一条腿 3 个关节同时受损；出处未核实（V2 E5、E6） |
| S5 C8（Wu） | 作者名单六位 | 三位：Likai Wu、Meina Zhang、Wenzhe Wang（V1） |
| raw_S2 B7（UMC） | "keywords 行写 ICML；权重只在注意力编码器内共享" | 都找不到（V2 E2、E3） |
| raw_S1 1.5（COMPOSER） | 作者"Ji, ..." | Yuyou Zhang、Yaru Niu、Xingyu Liu、Ding Zhao（V2 E1） |
| Whitman 卡片之间 | S1 说 M2"弱"、S2 说"无"、S5 说"有" | "10 倍少数据"与"sample efficient"都指学到的动力学模型，不是策略训练（V1） |

### 11.3 目录文件之间的小矛盾（供协调者知道）

| 项 | 情况 |
|---|---|
| 坏 4 个的数字 | 审稿意见写"坏 4 个仍只有 0.26–0.28"；E2 里共用腿 0.26、普通 0.11；0.28 是普通网络坏 3 个的数字。原始数据不在本目录，无法判断是哪个条件 |
| OpenReview 能否访问 | S5 说搜索接口也被拦；G1 发现搜索接口可用（返回标题、摘要），forum 与 pdf 仍 403。结论：可拿摘要，拿不到全文 |
| arXiv 接口 | S1–S4 多次 429；G1 的 38 条没有 429 |
| FT-WBC、MoE-FT 的出处 | V2 说 PDF 与 arXiv 页都没写出处；G1 在 OpenReview 看到 FT-WBC 标为 CoRL 2026 Poster，MoE-FT 标为 CoRR。出处以 V2 为准，OpenReview 的标注未在出版方核对 |
| Hakoda | 同一篇文章对"达到 100% 所需步数"的说法前后不一致（9/10 与 7/10）。引用时只能用有明确图表支撑的那一个 |
| ReLimb | 预印本 v1，作者声明后续修订；所有数字可能改 |
