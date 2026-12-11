# 文献调研：一个通才策略不如各任务专家时，已知的原因与缩小差距的办法

日期：2026-12-11
性质：只收集文献事实，不给"我们该怎么做"的建议。

**总问题**：强化学习里（重点是有很多任务、情境或条件的足式/人形运动控制和操作），**一个**通才策略（generalist）的表现不如各任务各自训练的专家（specialist）时，文献对"为什么"和"怎么缩小差距"知道多少？

## 0. 怎么查的，阅读深度怎么标

- 工具：网页搜索 + 抓取 arXiv/ar5iv 的 HTML 全文。抓取工具会先把页面转成文本，再按我给的问题抽取内容，所以"全文"指的是**方法和实验章节经工具抽取后由我核对**，不是我逐行通读原文。有几篇 HTML 超过 10 万字符，只读到了前 10 万字符（会单独注明）。
- 每篇论文标三种深度之一：
  - **【全文】**：读了方法和实验部分（经上面说的抽取方式），数字来自论文表格或正文；
  - **【摘要】**：只读了 arXiv 摘要页；
  - **【片段】**：只看到搜索结果摘要，没打开论文。
- 会议/期刊：页面上写明的直接写；页面没写、是我凭记忆补的，标"（未核实）"。
- 名词说明（首次出现时解释）：
  - **蒸馏（distillation）**：用监督学习让学生网络模仿老师网络的动作输出。
  - **DAgger**：一种在线模仿方法。由学生自己的动作驱动仿真，老师只给学生走到的状态打"正确动作"标签，这样学生学到的是自己实际会遇到的状态。
  - **等算力对照（equal-compute control）**：给对比方法同样的总样本量或总计算量，包括训练老师/专家花的那部分。
  - **梯度冲突（gradient interference/conflict）**：不同任务的梯度方向相反（余弦相似度为负），共享参数更新时会互相抵消。

---

## 1. 专家→通才的流水线

### 1.1 Policy Distillation【摘要】
- Rusu, Colmenarejo, Gulcehre, Desjardins, Kirkpatrick, Pascanu, Mnih, Kavukcuoglu, Hadsell，2016，ICLR 2016（arXiv 1511.06295，页面写"Submitted to ICLR 2016"）。https://arxiv.org/abs/1511.06295
- 做法：把 Atari 上多个单任务 DQN 老师蒸馏进一个学生网络。
- 和我们相关的发现：摘要说多任务蒸馏学生"超过了单任务老师，也超过了联合训练的 DQN"。摘要里没有具体数字。

### 1.2 Actor-Mimic【摘要】
- Parisotto, Ba, Salakhutdinov，2016，ICLR 2016。https://arxiv.org/abs/1511.06342
- 做法：多个 Atari 专家老师指导一个多任务策略网络。
- 发现：摘要说学到的表示可以迁移到没有专家指导的新游戏、加快学习。具体游戏数量和迁移幅度没看到。

### 1.3 Distral【摘要】
- Teh, Bapst, Czarnecki, Quan, Kirkpatrick, Hadsell, Heess, Pascanu，2017，arXiv 1707.04175（NeurIPS 2017，未核实）。https://arxiv.org/abs/1707.04175
- 做法：每个任务一个 worker 策略，用 KL 约束拉向一个共享的"蒸馏策略"；共享策略又通过蒸馏成为各任务策略的"中心"。
- 发现：作者给多任务 RL 不好的两个原因：①各任务梯度互相干扰，训练不稳定，有时数据效率还不如分开训练；②各任务奖励尺度不同，会让某个任务主导共享模型。摘要没有数字。

### 1.4 Divide-and-Conquer RL（DnC）【全文】★深读
- Ghosh, Singh, Rajeswaran, Kumar, Levine，2018，ICLR 2018。https://arxiv.org/abs/1711.09874
- 做法：对初始状态采样 1 万个，用 k-means 聚成 4 个"情境"；每个情境训练一个局部 TRPO 策略，局部策略之间加 α 加权的两两 KL 惩罚；每隔 R=100 次迭代（Ant 为 50）把局部策略蒸馏成一个全局策略，再把局部策略重置为全局策略，循环到收敛。
- **最终平均回报**（Picker / Lobber / Catcher / Ant / Stairs）：

| 方法 | Picker | Lobber | Catcher | Ant | Stairs |
|---|---|---|---|---|---|
| TRPO（单一全局策略） | 0.5 | 23.5 | 6.6 | 23.7 | 563.7 |
| Distral | 23.0 | 31.4 | 36.9 | 137.5 | 616.0 |
| 不加 KL 约束的 DnC | 16.9 | 32.3 | 40.2 | 138.8 | 1087.0 |
| 中心化 DnC（用真值知道情境） | 37.2 | 31.8 | 46.6 | 138.6 | 1018.1 |
| **DnC** | **55.3** | **41.3** | **48.9** | **146.3** | **1137.6** |

- **等算力**：有。TRPO 的批量等于所有局部策略批量之和；2 情境版本的每个局部策略拿到 2 倍样本，保证总样本量不变。
- **专家数量的影响**：Picker 上 2 个情境 14.7，4 个 55.3，8 个 51.0。手工划分的 4 个情境：Picker 44.5、Ant 81.7，都低于 k-means 自动划分。
- 去掉周期性蒸馏会掉分：Picker 30.2、Catcher 20.3、Ant 69.8。
- **对单一策略为什么失败的诊断**：初始状态随机性大，不同初始状态的最优行为差别也大，导致策略梯度估计方差太大、学不动。Stairs 上 TRPO 学会了适合矮台阶的大步幅，到高台阶就绊倒，因为矮台阶的奖励信号更强。作者给的是解释，没有拿受控实验把这个原因单独分离出来。
- Ant：TRPO 约需 4 亿样本，DnC 各变体约需其十分之一。

### 1.5 Kickstarting【全文】★深读
- Schmitt, Hudson, Zídek, Osindero, Doersch, Czarnecki, Leibo, Kuttler, Zisserman, Simonyan, Eslami，2018，arXiv 1803.03835（预印本）。https://arxiv.org/abs/1803.03835
- 做法：学生的损失 = RL 损失 + λ_k × 老师与学生动作分布的交叉熵；数据由学生自己产生（on-policy）。λ 用 Population Based Training 自动调，目标是逐渐减小；多老师时每个老师有各自的权重。
- 数字（DMLab-30）：
  - 单老师（小老师→大学生）：学生最终 56.9，老师 39.7（+43.4%），同规模从零训练 51.9；在约 1B 帧就达到老师 10B 帧的水平。
  - **λ 不退火**：固定 λ=1 或 2 时，学生停在老师水平附近（10B 帧约 41，老师 39.7），作者认为学生"太努力去模仿老师"。线性退火到 0（1B 或 2B 帧时）能到约 59–61。
  - 多老师（每个任务一个专家，按 DMLab-30 推断应为 30 个，页面没写明）：10B 帧时 73.8，从零训练的多任务智能体 51.9（+42.2%）。到 50 分所需帧数少 9.58 倍（0.85B 对 8.14B）。
  - 单任务例子：稀疏奖励的 laser-tag 任务上，从零训练和"1-bot"专家都失败，学生主要靠"3-bot"专家学会了，对 1-bot 专家的权重降到 0。这是**老师在自己没训练过的任务上起作用**的一个实例。
- **等算力**：没有。帧数只算学生的经验，没有说是否计入老师的训练帧。

### 1.6 Generalist-Specialist Learning（GSL）【全文】★深读
- Jia, Li, Ling, Liu, Wu, Su，2022，ICML 2022（PMLR 162）。https://arxiv.org/abs/2206.12984 ；代码 github.com/SeanJia/GSL
- 做法：①在所有环境变体上训练通才；②通才进入平台期后，从通才权重复制出若干专家，每个专家负责少量变体；③用专家的示范微调通才（PPO 下用 DAPG 损失，SAC 下用 GAIL 式判别器奖励）。
- **对通才平台期的诊断**：作者给了两个名字。
  - "catastrophic ignorance"：通才先学会各变体共有的前期阶段，早期上下文（比如目标）不太重要，于是倾向于忽略上下文，之后要很多样本才学会用它；
  - 灾难性遗忘：访问到的状态越来越多样，策略和价值网络很难在所有变体上都保持预测能力。
  - **没有**归因于网络容量。
- **什么时候启动专家**：用平滑后的回报判断平台期，窗口 W 为 Procgen 600、ManiSkill 2000、Meta-World 10；训练最开始和最后 15% 不判断。提前或推迟 5% 的预算启动，最终结果几乎一样；启动太早浪费通才前期的效率，太晚则通才难以再微调。
- **哪些变体给专家（按差距选，不是全选）**：
  - Procgen：1024 个训练关卡里选通才表现最差的 300 个，分给 75 个专家，每个 4 关；Plunder 例外，用 1024 个专家，因为通才在大部分关卡上都差；
  - Meta-World：成功率低于阈值的任务各给一个专家（MT-10 阈值 0.5，MT-50 阈值 0.2）；
  - **没有**和"随机选变体"做正面比较。
- 示范的用法：DAPG 权重 ω=0.5 固定；论文写**让 ω 衰减"会导致更差的结果"**；在其余变体上也收集通才自己的示范，用来稳定训练。
- 数字：

| | PPO 训练集 | GSL 训练集 | PPO 测试集 | GSL 测试集 |
|---|---|---|---|---|
| BigFish | 24.6 | 31.1 | 24.3 | 30.0 |
| StarPilot | 39.4 | 49.5 | 38.0 | 48.7 |
| Plunder | 10.5 | 13.4 | 9.7 | 13.1 |

  - Meta-World 成功率：MT-10 从 58.4% 到 77.5%，MT-50 从 31.1% 到 43.5%；ManiSkill PushChair 只有小幅提升。
  - 蒸馏方式消融（BigFish，75 个专家）：只用 BC（行为克隆）训练集 25.3 / 测试集 22.1，**不比单独 PPO 通才好**（24.6 / 24.3）；DAPG 31.1 / 30.0。DnC 因为代价随专家数平方增长没有跑。
  - 每个专家管多少变体（K=4/16/64/256，K=256 就是单一通才）：通才早期学得快，但管的变体越少的专家最终性能越高。只有曲线，没有表格数字。
- **等算力**：部分有。主结果说"做了必要的缩放来反映总样本复杂度（含专家样本）"；6.1 节的消融固定总预算 2 亿步。

### 1.7 Parkour in the Wild（ANYmal）【全文】★深读
- Rudin, He, Aurand, Hutter，2025，arXiv 2505.11164（预印本）。https://arxiv.org/abs/2505.11164
- 做法：
  - 9 种地形各训练一个用高程图的 RL 专家；
  - 用类 DAgger 的方式蒸馏成一个用 4 个深度相机的学生（CNN + 2 层 LSTM + MLP），损失是均方误差，执行动作时加高斯噪声；
  - 然后去掉专家监督，在 9 种地形 + "parkour line" + 15 个真实扫描的废墟网格上做 RL 微调。
- **防止 RL 微调退化的做法**：①蒸馏阶段就加噪声，让学生对噪声鲁棒；②调小初始动作标准差；③先冻结策略、只训练 critic（critic 热身）。论文说不这样做，直接微调时性能会"持续下降"。页面没提微调时是否保留模仿损失。
- 成功率（%）：

| 地形 | 专家 | 蒸馏后 | RL 微调后 |
|---|---|---|---|
| Climb Down | 99.9 | 84.3 | 99.7 |
| Tables | 99.4 | 78.9 | 100.0 |
| Low wall | 84.8 | 77.0 | 99.9 |
| Stepping stones | 98.8 | 73.0 | 98.8 |
| 9 种地形平均 | ≈96.0 | ≈85.8 | ≈99.1 |
| 扫描网格（测试集，未见过） | – | 14.9 | 94.9 |
| Gap-climb（未见过） | – | 10.2 | 82.0 |
| Down-stones（未见过） | – | 11.3 | 54.4（再微调一轮后 92.4） |

  - 蒸馏后平均比专家低约 10 个百分点；RL 微调后平均比专家高约 3 个百分点。不过有两个地形（Climb Down、Jump）微调后仍略低于专家。
  - **从零训练做不到**：新地形"Climb down on stones"上，从零训练"找不到合适的解"；从蒸馏策略开始微调能得到非零成功率；从已经微调过的策略开始，收敛更快、最终更高（数字只在图里）。
  - 新地形只占样本的 3%，但在所有地形上一起微调，比只在新地形上微调好；旧地形几乎没退化（Walk 100.0→99.8）。
  - 和"在所有地形上从零训练标准 RL"的对比只有图：从零训练"很久学不到东西，也没能解决所有地形"。
- **等算力**：没有。没给从零训练基线或整个流水线的样本量/计算量。
- 说明：注意学生的观测（深度相机）和专家（高程图）不同，所以"蒸馏后掉 10 个点"里混着观测变化的影响，不能直接当作容量测试。

### 1.8 Robot Parkour Learning【全文】
- Zhuang, Fu, Wang, Atkeson, Schwertfeger, Finn, Zhao，2023，CoRL 2023（PMLR 229）。https://arxiv.org/abs/2309.05665
- 做法：5 个专家技能（climb、leap、crawl、tilt、run），各自用特权信息训练；用 DAgger 按当前所在的障碍类型指定老师，蒸馏成一个只用深度视觉的 GRU 策略。蒸馏阶段没有 RL 损失。
- 成功率（%，测试障碍比训练时更难）：

| | Climb | Leap | Crawl | Tilt | Run |
|---|---|---|---|---|---|
| 蒸馏后的学生 | 86 | 80 | 100 | 73 | 100 |
| 专家（oracle） | 95 | 82 | 100 | 100 | 100 |

- 不蒸馏、直接用视觉 RL 训练：climb/leap/tilt 都是 0%。原因是不用特权信息直接从视觉学太难；另外硬接触动力学会让机器人卡在局部极小，所以作者先用"软动力学"预训练。

### 1.9 Barkour【全文】
- Caluwaerts 等（Google），2023，arXiv 2305.14654（RSS 2023，未核实）。https://arxiv.org/abs/2305.14654
- 做法：3 个 PPO 专家（全向行走、爬坡、跳跃），各自有课程；用离线 BC（17,636 条仿真轨迹，没有 DAgger、没有 RL 微调）蒸馏成 Locomotion-Transformer。
- 真机结果：专家 + 导航切换器 Barkour 分 0.77±0.064（约 70 次试验）；蒸馏出的通才 0.73±0.062（19 次）。
- **在混合地形上直接训练的单一多任务 RL 策略**：能走路、绕杆，但**爬不上 A 字架、完成不了跳远**。
- 蒸馏消融：MLP 明显比 Transformer 差（只有图）。作者对差距的解释是：通才拿不到"当前是什么障碍"的信息，只能自己从观测推断。

### 1.10 ANYmal Parkour（Hoeller 等）【片段】
- Hoeller, Rudin, Sako, Hutter，2024，Science Robotics 9(88)。https://arxiv.org/abs/2306.14874
- 不是蒸馏：分别训练行走、跳、爬、蹲等技能，再由一个上层导航策略选择技能（分层结构）。这里只作为"不合并成一个策略"的对照方案列出。

### 1.11 HOVER【全文】★深读
- He, Xiao, Lin, Luo, Xu, Jiang, Kautz, Liu, Shi, Wang, Fan, Zhu，2025，ICRA 2025。https://arxiv.org/abs/2410.21229
- 做法：用 PPO 训练一个跟踪全身运动学的 oracle 老师（MLP 512-256-128）；用 DAgger + 随机命令掩码（每个 episode 按 Bernoulli(0.5) 采样）蒸馏成一个多模式学生，纯 L2 监督，没有 RL 损失。
- 发现：
  - 和每个命令模式各自用 RL 训练的专家（输入只有该模式相关的观测）相比，仿真里每个模式都至少赢 12 项指标中的 7 项；真机 20 个站立动作上赢 12 项中的 11 项。
  - **和同样用掩码、从零训练的多模式 RL 基线相比，32/32 项指标都更好**（只有雷达图，没有数字）。作者的解释是：学生继承了全身跟踪老师已经学会的运动技能。
- 注意：这里只有**一个**老师，而且老师任务（全身跟踪）比每个子模式都更"完整"，和"多个专家各管一块"的设定不同。
- **等算力**：没有。

### 1.12 BumbleBee（From Experts to a Generalist）【全文】
- Wang, Yang, Ding, Zhang, Zeng, Xu, Jiang, Lu，2025，arXiv 2506.12779（预印本）。https://arxiv.org/abs/2506.12779
- 做法：用运动+文本的自编码器得到动作的隐表示，k-means 聚成 6 类（肘部法选的 K）；从全数据训练的基础策略出发，对每类微调一个专家，并迭代修正 sim-to-real 的 delta 动作模型；最后用 DAgger（KL 损失）蒸馏成 Transformer-XL 通才，各类按 1/6 等比例采样。论文写"观察到三层 MLP 的容量有限"。
- 消融（成功率，IsaacGym / MuJoCo）：

| | IsaacGym | MuJoCo |
|---|---|---|
| 不用专家，通才直接训练 | 88.69% | 33.01% |
| 随机划分出的专家 | 86.25% | 35.36% |
| 按聚类划分的专家 | 89.58% | 66.84% |

- 说明：**怎么划分任务很关键**，随机划分没有好处。作者归因于不同数据分布带来的梯度冲突妨碍了探索，但没有直接测量。没有对其他 K 值做消融，也没有等算力对照。

### 1.13 EAGLE【全文】
- Peng, Lin, Xue, Pang, Zhang，2026，arXiv 2602.02960（项目页写 ICRA 2026，未核实）。https://arxiv.org/abs/2602.02960
- 做法：5 种人形机器人一起训练一个 PPO 通才；每轮从通才复制出每台机器人的专家并微调；再把专家蒸馏回通才，损失 L = L_PPO + 0.02·动作匹配 + 1·特征对齐，**系数固定、不退火、保留 PPO 损失**；循环到收敛（论文没给轮数）。
- x 方向速度跟踪误差 Evx（m/s，越小越好）：

| 方法 | H1 | G1 | Adam | N1 | T1 |
|---|---|---|---|---|---|
| 所有机器人联合训练的 PPO | 0.108 | 0.092 | 0.328 | 0.124 | 0.147 |
| Kickstarting | 0.323 | 0.117 | 0.399 | 0.147 | 0.761 |
| EAGLE，迭代多轮 | 0.051 | 0.067 | 0.156 | 0.056 | 0.090 |

  - Kickstarting 在 G1、Adam、T1 上不稳定。
  - 只有 H1 给了专家和通才的对比：专家在 3 项指标上比通才好，通才在 1 项上更好。论文**不能**说明通才整体超过专家。
- 对联合 PPO 为什么差，只有一句"很快饱和在中等水平"，没有诊断。没有等算力对照。

### 1.14 X-Loco【全文，只读到前 10 万字符】
- Wang, Wang, Zhang, Shi, Zhao, Bai, Li，2026，arXiv 2603.03733（预印本）。https://arxiv.org/abs/2603.03733
- 做法：3 个人形专家（行走、摔倒恢复、全身协调）；学生是 MoE 结构，用监督回归训练；按头高和地形选由哪个专家给标签（CASS）；执行的动作按比例 ρ 在专家和学生之间混合，ρ 逐渐减小（SAR，相当于把"专家带着走"逐步撤掉）。没有 RL 微调，作者把它列为未来工作。
- 成功率：行走专家 0.990，学生 0.939；全身协调学生 0.871（专家 1.000）。消融：去掉 MoE 平均 0.749，去掉 CASS 0.783，完整方法 0.928。
- 没有从零 RL 基线，没有等算力，也没有直接测量技能之间的干扰。表 I 和表 III 里全身协调的数字（0.871 对 0.845）对不上，论文没解释。

### 1.15 Towards Embodiment Scaling Laws in Robot Locomotion【全文，前 10 万字符】
- Ai, Dai, Bohlinger, Li, Mu, Wu, Fay, Christensen, Peters, Su，2025，arXiv 2505.05753（CoRL 2025，来自搜索片段）。https://arxiv.org/abs/2505.05753
- 做法：约 1000 个程序生成的机器人构型，每个训练一个 RL 专家，再用 BC 蒸馏进一个能感知构型的 URMA 策略。
- 规模化结果：在同一类机器人内，训练构型从 5% 增加到 100%，留出构型上的累计奖励大约翻倍；四足和六足大约到 100 个构型饱和，人形还在继续提升。固定 5% 的构型、只增加每个构型的数据量，到 4 倍左右就饱和。作者结论是"构型数量的扩展是必要的"。
- 没有"直接多构型 RL"的基线；选蒸馏的理由是显存可控、训练稳定。专家训练约 5 天 × 160 张 GPU，总计超过 2 万亿仿真步。

### 1.16 Perpetual Humanoid Control（PHC / PMCP）【全文】★深读（按差距选专家）
- Luo, Cao, Winkler, Kitani, Xu，2023，ICCV 2023。https://arxiv.org/abs/2305.06456
- 做法：先在全部动作数据上训练第一个"原语"（primitive）；在全集上评估，把失败的序列作为下一个原语的训练集（Q_hard(k+1) ⊆ Q_hard(k)，即困难样本挖掘）；新原语从上一个原语热启动，上一个原语冻结；最后训练一个组合器（composer），把所有冻结的原语按权重组合输出。
- 消融（H36M-Test-Video 成功率）：

| 原语个数 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 成功率 | 59.4% | 65.6% | 80.9% | 88.7% | 87.5% |

  - 只加大容量（MCP，不做渐进训练）是 66.2%；渐进训练才是主要来源（86.9%）。作者原话是 MCP 的提升"来自更大的网络容量"，而 PMCP 更大的提升归功于渐进训练。
- 诊断：继续训练会进入平台期，因为模型"学新序列时会忘掉旧序列"；困难样本挖掘只能部分缓解。最难的动作（比如后空翻）作者推测是逐帧目标缺少序列级信息、不同序列的经验互相冲突，没有归因于容量。

### 1.17 GMT（General Motion Tracking）【全文】
- Chen, Ji, Cheng, Peng, Peng, Wang，2025，arXiv 2506.14770（预印本）。https://arxiv.org/abs/2506.14770
- 做法：特权老师（软 MoE）用 PPO 训练，学生用 DAgger。**自适应采样**：每段动作维护一个完成度 c_i，每完成一次乘 0.99；c_i 降到 1 以后，按关键点最大误差的 5 次方给采样权重。
- 消融（关键点平均位置误差，mm，越小越好）：

| | AMASS-Test | LAFAN1 |
|---|---|---|
| 完整 GMT | 42.07 | 45.16 |
| 去掉 MoE | 42.53 | 48.26 |
| 去掉自适应采样 | 43.54 | 49.61 |
| 两者都去掉 | 44.34 | 52.34 |

- 诊断：数据类别不平衡。AMASS 里大部分是走路或原地动作；长序列里简单片段占多数，难片段的有效采样率很低。

---

## 2. 规模化方面的证据

| 问题 | 证据 | 出处 |
|---|---|---|
| 专家/划分数量 vs 性能 | 2→4 个情境明显提升，4→8 略降（Picker：14.7 / 55.3 / 51.0） | DnC |
| | 每个专家管的变体越少，最终性能越高（只有曲线） | GSL 6.1 |
| | 原语 1→4 个：59.4→88.7%，第 5 个没有帮助 | PHC |
| | 训练构型越多，留出构型上越好；四足约 100 个饱和 | Embodiment Scaling |
| 学生能否超过老师 | 能。多任务学生超过单任务老师（摘要） | Policy Distillation |
| | 能，前提是 λ 要退火；不退火就停在老师水平 | Kickstarting |
| | 蒸馏 + RL 微调后，9 种地形平均比专家高约 3 个百分点 | Parkour in the Wild |
| | 蒸馏学生超过各模式的 RL 专家 | HOVER |
| | 只有在 λ 衰减时才超过老师（75% 的运行） | QDagger |
| | 纯蒸馏、不加 RL 时低于专家 | Robot Parkour Learning、Barkour、X-Loco、Parkour in the Wild 蒸馏阶段 |
| 老师能否帮到自己没训练过的任务 | Kickstarting 的 laser-tag 例子；Actor-Mimic 迁移到新游戏（摘要）；Parkour in the Wild 未见过地形上 RL 微调后 82–95%（但 Down-stones 只有 54%） | 见对应条目 |
| 选哪些任务给专家 | 按表现差距选：GSL（最差 300/1024 关；成功率低于阈值的任务）、PHC（失败序列）。按聚类选：DnC（k-means）、BumbleBee（聚类明显优于随机划分）、MTRL-CG / PolicyGradEx（按任务亲和度聚类）。**按 regret 或学习进度选专家**：没有找到 | |

补充（按亲和度分组）【片段】：
- MTRL-CG（AAAI 2026）：用"一个任务的更新对其他任务的影响"构造亲和度矩阵，谱聚类分组，每组一个 SAC 策略，在 Meta-World 上评测。
- PolicyGradEx（arXiv 2511.12779）：估计 n×n 任务亲和度后分成 k 组，报告比随机分组好 23%、比按梯度相似度分组好 16%。

两篇都只看了搜索摘要，没读原文。

---

## 3. 通才为什么不如专家：诊断

### 3.1 PCGrad（梯度手术）【全文】
- Yu, Kumar, Gupta, Levine, Hausman, Finn，2020，NeurIPS 2020。https://arxiv.org/abs/2001.06782
- 诊断"悲剧三要素"（tragic triad）：①梯度冲突（余弦为负）；②梯度大小差别大，某些任务主导；③曲率高。
- Meta-World：普通多任务 SAC 和多头 SAC 在 MT10、MT50 上都学不会一半技能；PCGrad+SAC 解决 MT10 全部任务、MT50 约 70%；独立的单任务 SAC **最终也能到同样水平**，但 MT10 多用约 200 万样本、MT50 多用约 1500 万样本。

### 3.2 CAGrad【摘要】
- Liu, Liu, Jin, Stone, Liu，2021，NeurIPS 2021。https://arxiv.org/abs/2110.14048
- 摘要把梯度冲突列为多任务学习不如分开训练的主要原因之一；方法是在最小化平均损失的同时，用"最差任务的局部改进量"约束更新方向；声称在多任务 RL 上也有提升，没看到数字。

### 3.3 In Defense of the Unitary Scalarization【全文，前 10 万字符】★深读
- Kurin, De Palma, Kostrikov, Whiteson, Kumar，2022，NeurIPS 2022。https://arxiv.org/abs/2201.04122
- Meta-World MT10/MT50 上（SAC，10 次重复）：把训练稳定下来之后（加大回放缓冲区、actor 加 ℓ2 正则、改奖励归一化），直接对各任务损失求和（unitary scalarization）在 MT10 上和 PCGrad、MGDA、GradDrop 持平；MT50 上没有一种专门的多任务优化器显著更好，PCGrad 只略高一点。
- 运行时间：普通求和约 15 小时，PCGrad/MGDA/GradDrop 超过一周。
- 解释：Yu 等人基线分数偏低，可能是没做奖励归一化；PCGrad 在 MT50 上的一点优势可能来自它附带缩小了各任务回报尺度的差异。
- **对诊断的意义**：至少在 Meta-World 上，"梯度冲突"带来的差距很大一部分可以用训练稳定化和奖励尺度处理掉。

### 3.4 Multi-Task RL Enables Parameter Scaling【全文】
- McLean, Chatzaroulas, Terry, Woungang, Farsad, Castro，2025，arXiv 2503.05126（预印本）。https://arxiv.org/abs/2503.05126
- Meta-World MT10/MT50，10 个种子：把简单的多任务 SAC 放大到和复杂架构（Soft Modularization、PaCo、MOORE）参数量相同，就能持平或超过它们（数字只在图 1）。
- 放大 critic 比放大 actor 重要得多。
- 任务越多，可塑性损失（休眠神经元比例）越低。
- 没有和单任务专家比，也没有测梯度冲突。

### 3.5 BRC（Bigger, Regularized, Categorical）【摘要】
- Nauman, Cygan, Sferrazza, Kumar, Abbeel，2025，NeurIPS 2025（搜索片段显示有 neurips.cc 页面）。https://arxiv.org/abs/2505.23150
- 观点：多任务 RL 的困难主要是 TD 优化脆弱（稀疏奖励 + 梯度冲突）；用大容量、交叉熵训练、带可学习任务嵌入的 critic 来解决。覆盖 280 多个任务、7 个基准。摘要没有和单任务专家的数字对比。

### 3.6 Ray Interference【摘要】
- Schaul, Borsa, Modayil, Pascanu，2019，arXiv 1904.11455（RLDM 摘要的完整版）。https://arxiv.org/abs/1904.11455
- 机理：RL 的数据由策略自己产生，加上函数近似，会出现"射线干扰"（ray interference）——学习依次经过多个平台期，一次只能学会一个部分，即使并行学会更好；和鞍点有关。
- 这是"通才平台期 = 学习动力学/探索问题"的理论支持，不是容量问题。

### 3.7 MoE-Loco【全文】
- Huang, Zhu, Du, Zhao，2025，arXiv 2503.08564（预印本）。https://arxiv.org/abs/2503.08564
- 9 个任务：5 个四足地形 + 4 个双足模式。MLP 基线的参数量控制得和 MoE 相同（文中写了，但没给具体参数数）。
- 梯度余弦相似度（MoE / MLP）：四足 bar 对双足上坡 0.278 / −0.132；四足之间 Baffle–Stair 0.369 / 0.384（没有改善）。也就是说，**冲突主要发生在四足和双足之间，四足任务之间基本没有冲突**。
- 成功率：混合任务 MoE 0.879，MLP 0.571；Baffle 0.924 对 0.264；双足 Stair 0.964 对 0.453。
- 没有单任务专家基线，没有等算力，没报告种子数。

### 3.8 容量、探索、干扰、数据不平衡：有没有论文把它们分开测
**没有找到**用受控实验同时分离这四个因素的论文。找到的都是间接证据：

| 疑似原因 | 支持的证据 | 反对或削弱的证据 |
|---|---|---|
| 表示容量不够 | Barkour（BC 时 MLP 明显不如 Transformer）；BumbleBee（"三层 MLP 容量有限"）；McLean（放大参数就有提升）；PHC（MCP 容量 59.4→66.2%） | HOVER：同样的学生网络，从零 RL 失败、蒸馏成功 → 网络能**表示**这个策略；Parkour in the Wild：蒸馏后 RL 微调反而超过专家；PHC：渐进训练的贡献远大于单纯加容量 |
| 探索 / 局部最优 / 学习动力学 | HOVER；Robot Parkour Learning（不蒸馏时 0%，局部极小）；Barkour（单一 RL 学不会跳和爬）；Parkour in the Wild（新地形从零学不出）；Ray interference；GSL 的"catastrophic ignorance" | — |
| 任务间梯度干扰 | MoE-Loco（形态差异大的任务之间余弦为负）；PCGrad；Distral；BumbleBee（只是作者解释） | Kurin 2022：稳定化之后普通求和就能持平 |
| 数据不平衡 / 难任务采样不足 / 早终止 | GMT（自适应采样带来提升）；Distral/Kurin（奖励尺度不一）；DnC Stairs（矮台阶信号主导） | — |
| 遗忘 | GSL、PHC | — |

"用监督蒸馏当容量测试"这个思路，HOVER 和 Parkour in the Wild 的结果**符合**"网络能表示、但 RL 优化找不到"的解释，但两篇都**不是**为了检验这一点而设计的：HOVER 只有一个老师；Parkour in the Wild 的学生和专家观测不同。

---

## 4. RL 过程中是否该退火模仿引导；纯蒸馏后接 RL 微调会不会退化

### 4.1 DAPG【全文】
- Rajeswaran, Kumar, Gupta, Vezzani, Schulman, Todorov, Levine，2018，RSS 2018。https://arxiv.org/abs/1709.10087
- 示范项的权重 w = λ0·λ1^k·max A，其中 λ0=0.1、λ1=0.95，k 是迭代次数，所以**按几何级数退火**；作者说对超参数不敏感。
- 达到 90% 成功所需迭代数：Relocation 52（自然策略梯度 NPG 用塑形奖励需要 880，稀疏奖励时学不会）。

### 4.2 JSRL【摘要】
- Uchendu, Xiao, Lu, Zhu, Yan, Simon, Bennice, Fu, Ma, Jiao, Levine, Hausman，2022，arXiv 2204.02372（ICML 2023，未核实）。https://arxiv.org/abs/2204.02372
- 引导策略先执行前 h 步，再交给探索策略，h 逐步缩短，相当于起始状态的课程。摘要说"直接用预训练策略初始化 RL 往往效果差，尤其是基于价值的方法"。

### 4.3 QDagger / Reincarnating RL【全文】★深读
- Agarwal, Schwarzer, Castro, Courville, Bellemare，2022，NeurIPS 2022。https://arxiv.org/abs/2206.01626
- 损失 = TD 损失 + λ_t·蒸馏项；λ_t = max(1 − 学生回报/老师回报, 0)，即学生越接近老师，权重越小，到一定时刻后关掉；论文也说线性衰减效果不错。
- 不退火的消融：只蒸馏 → 和老师持平；固定系数 → 超过老师但很快饱和；衰减 → 持续提升。
- 其他方法（10 个 Atari 游戏，学生 1000 万帧，老师 4 亿帧）：
  - Kickstarting 撤掉老师后**退化**，从没超过老师；
  - DQfD 撤掉老师时**严重崩溃**；
  - JSRL 没有比从零训练好（作者归因于状态分布不匹配）；
  - QDagger 是唯一在 1000 万帧内超过老师的方法（75% 的运行）。
- **等算力**：没有。老师的计算单独报告（约 210 GPU 天），没有折算进对比。

### 4.4 PIRLNav【全文】★深读
- Ramrakhya, Batra, Wijmans, Das，2023，arXiv 2301.07302（CVPR 2023，未核实）。https://arxiv.org/abs/2301.07302
- 直接拿 BC 策略做 RL 微调：性能一开始就"立刻下降"，之后恢复，最终只略高。作者归因于随机初始化的 critic 价值估计差。
- 解决办法：①先冻结策略、只训练 critic 约 800 万步（critic 最后一层初始化接近 0）；②再在 800 万到 1200 万步之间把 actor 学习率从 0 热身上去，同时让 critic 学习率衰减。
- 消融（HM3D 验证集成功率）：

| 方法 | 成功率 |
|---|---|
| BC | 52.0 |
| 直接 RL 微调 | 53.6 |
| + 先训练 critic | 56.7 |
| + critic 学习率衰减 | 59.4 |
| 完整方法 | 61.9 |

- 另一个发现：BC 数据越多、BC 越好，RL 微调的增益越小。

### 4.5 Fine-tuning RL Models is Secretly a Forgetting Mitigation Problem【全文，前 10 万字符】★深读
- Wołczyk, Cupiał, Ostaszewski, Bortkiewicz, Zając, Pascanu, Kuciński, Miłoś，2024，ICML 2024（Spotlight）。https://arxiv.org/abs/2402.02868
- 机理：微调初期智能体只访问"近处"的状态，于是在"远处"状态（预训练时会、但微调早期还没走到的状态）上的能力被遗忘。
- 比较了 4 种保留知识的方法：
  - BC 回放：在预训练的状态上保持模仿；
  - Kickstarting：在当前访问到的状态上做 KL；
  - EWC：惩罚重要参数的改动；
  - 情节记忆：把预训练样本放进回放缓冲区。
- 结果：NetHack 上 KS 最好、BC 次之，EWC 后期会退化；Montezuma 上 BC 最好；RoboticSequence（Meta-World 四阶段串联）上 BC 最好（80% 的运行四个阶段全部完成），其次是 EM 和 EWC，直接微调和从零训练差不多。
- 在"状态覆盖缺口"的情形下 KS 表现不好——因为它只在当前访问到的状态上约束，管不到还没走到的状态。
- NetHack 数字：摘要写的是 Human Monk 上把最好成绩从约 5K 提高到 1 万以上；抓取工具给出的正文数字和这个对不上，这里以摘要为准。

### 4.6 小结（只列事实）
- **主张退火的**：Kickstarting（不退火就卡在老师水平）、QDagger（同上）、DAPG（几何退火）、JSRL（缩短引导步数）、X-Loco（SAR 逐步减小专家执行比例）。
- **主张不退火或固定的**：GSL（衰减 ω 更差）、EAGLE（固定系数 + 保留 PPO 损失）。
- **纯蒸馏后接 RL 微调会退化**：Parkour in the Wild（"持续下降"）、PIRLNav（"立刻下降"）、QDagger 里的 Kickstarting/DQfD（撤掉老师时退化或崩溃）、Wołczyk（遗忘没访问到的状态）。
- **防退化的办法**：critic 热身并冻结 actor（PIRLNav、Parkour in the Wild）；减小初始动作噪声 + 蒸馏时加噪声（Parkour in the Wild）；actor 学习率热身（PIRLNav）；BC 回放或 KS 正则（Wołczyk）；按"学生/老师回报比"衰减蒸馏权重（QDagger）。

---

## 5. 等算力对照

| 论文 | 有没有等算力 | 结论 |
|---|---|---|
| DnC | **有**（TRPO 批量 = 各局部批量之和） | DnC 大幅领先（Picker 55.3 对 0.5） |
| GSL | 部分（主结果按总样本缩放；消融固定 2 亿步） | GSL 仍然更好 |
| PCGrad | 报告了独立单任务 SAC 需要的额外样本 | 最终成功率相同，PCGrad 用的样本更少 |
| Embodiment Scaling | 只控制了"数据量 vs 构型数" | 构型数比数据量更重要 |
| Kickstarting | 没有（只算学生帧） | — |
| QDagger | 没有（老师计算单独列出） | — |
| Parkour in the Wild、EAGLE、HOVER、BumbleBee、X-Loco、MoE-Loco、Barkour、Robot Parkour | 没有 | — |

**没有找到**一篇足式/人形论文，把"训练专家 + 蒸馏 + 微调"的总样本量折算后，和一个用同样总样本训练的通才做对比。

---

## 6. 不用专家的课程与任务采样方法，及其失败模式

### 6.1 Prioritized Level Replay（PLR）【摘要】
- Jiang, Grefenstette, Rocktäschel，2021，arXiv 2010.03934（ICML 2021，未核实）。https://arxiv.org/abs/2010.03934
- 用 TD 误差估计每个关卡的学习潜力，按此优先重放；在 Procgen 上和此前最好方法结合后，测试回报比标准基线高 76% 以上。

### 6.2 No Regrets / SFL【全文，前 10 万字符】★深读
- Rutherford, Beukman, Willi, Lacerda, Hawes, Foerster，2024，arXiv 2408.15099（NeurIPS 2024，未核实）。https://arxiv.org/abs/2408.15099
- **失败模式**：PLR/ACCEL 用的近似 regret 分数（PVL、MaxMC）和真正的 regret 不相关，反而和成功率相关。PLR 缓冲区里关卡的平均成功率是 0.84–0.85（中位数 0.96–0.98），平均可学性只有 0.01–0.02，也就是**大部分时间在练已经会的关卡**。
- SFL 方法：按可学性 p(1−p) 选关卡，选中关卡的平均可学性 0.22、成功率约 0.59。
- 在 JaxNav、Minigrid、XLand-Minigrid 上 SFL 比 PLR/ACCEL 更稳健；多智能体 JaxNav 上最新的 UED 方法都没赢过简单的领域随机化（DR）。

### 6.3 ALP-GMM【摘要】
- Portelas, Colas, Hofmann, Oudeyer，2019，CoRL 2019。https://arxiv.org/abs/1910.07224
- 把"绝对学习进度"当成连续 bandit 来最大化，用高斯混合模型建模；在参数化的 BipedalWalker 上测试了对"不可学习环境比例"的鲁棒性。

### 6.4 Teacher-Student Curriculum Learning（TSCL）【摘要】
- Matiisen, Oliver, Cohen, Schulman，2017，arXiv 1707.00183（IEEE TNNLS 2019，未核实）。https://arxiv.org/abs/1707.00183
- 老师挑学生学习曲线最陡的子任务；也会挑表现下降的子任务来对抗遗忘。在 Minecraft 上比均匀采样快约一个数量级。

### 6.5 MAGELLAN【片段】
- Gaven, Carta, Romac, Colas, Lamprier, Sigaud, Oudeyer，2025，ICML 2025。https://arxiv.org/abs/2502.07709
- 失败模式：目标空间很大时，逐个目标估计学习进度需要大量采样；按专家手工分组又很脆弱。他们的办法是学一个能在语义相近的目标之间泛化的进度预测器。

### 6.6 OMNI【摘要】
- Zhang, Lehman, Stanley, Clune，2023，arXiv 2306.01711（ICLR 2024，未核实）。https://arxiv.org/abs/2306.01711
- 失败模式：任务空间巨大时，只按"可学习"筛选是不够的，会被大量可学但只是已会任务的小变体分散注意力。

### 6.7 组合式任务空间下的失败模式（文献里写到的）
- 近似分数会偏向已经掌握的任务（No Regrets）；
- 逐任务估计学习进度在任务数很大时太贵（MAGELLAN）；
- 可学但没有新意的变体太多（OMNI）；
- 简单的领域随机化在某些设置下同样强（No Regrets）；
- 难样本采样有帮助，但不能消除遗忘（PHC：困难样本挖掘"只能部分缓解"）。
- 足式/人形里有自适应采样的例子（GMT），但**没有找到**拿课程方法和专家蒸馏在同一任务集上正面比较的论文。

---

## 7. 证据强度汇总

| 主张 | 证据强度 | 来源 |
|---|---|---|
| 单一 RL 通才在多样任务上会进入平台期或学不会一部分任务 | **证据充分**（多篇独立论文） | DnC、GSL、Barkour、Robot Parkour、HOVER、EAGLE、PCGrad、BumbleBee |
| 专家→蒸馏→（RL 微调）能得到比直接训练的通才更好的单一策略 | **证据充分**，但几乎都**没有等算力对照** | DnC、GSL、Kickstarting、HOVER、EAGLE、Parkour in the Wild、BumbleBee |
| 纯监督蒸馏后的学生通常略低于专家 | **证据充分** | Parkour in the Wild（约 −10 个点）、Robot Parkour、Barkour、X-Loco |
| 蒸馏后接 RL 微调能达到或超过专家 | 支持的论文较少：Parkour in the Wild（足式）；Kickstarting / QDagger（Atari / DMLab） | |
| 直接 RL 微调会先退化，需要 critic 热身 / 小动作噪声 / 学习率热身 | **两篇以上**：PIRLNav、Parkour in the Wild；QDagger 里的 Kickstarting/DQfD 崩溃 | |
| 模仿项要退火，否则学生卡在老师水平 | Kickstarting、QDagger 支持；**GSL（衰减更差）、EAGLE（固定）结论相反**，说法不一致 | |
| RL 微调时遗忘的是没访问到的状态，BC 回放可防 | 只有一篇（Wołczyk） | |
| 按聚类/亲和度划分任务比随机划分好 | 一篇直接对照（BumbleBee）；DnC 自动划分优于手工划分 | |
| 按表现差距挑任务给专家 | 做法有（GSL、PHC），**但没有和"随机挑"或"全部给专家"的正面对比** | |
| 专家数量存在最佳值，太多也没用 | DnC（8 比 4 略差）、PHC（第 5 个没用）；各只有一篇，且是不同设定 | |
| 梯度冲突是主要原因 | 有争议：PCGrad / CAGrad / MoE-Loco 支持；Kurin 2022 表示稳定化后普通求和就能持平 | |
| 放大容量（尤其 critic）能缩小多任务差距 | 一篇（McLean 2025）+ BRC 摘要 | |
| 难任务采样不足 / 数据不平衡是原因之一 | GMT（消融）；GSL、PHC 间接 | |
| 学习动力学造成"一次只学会一个"的平台期 | 理论一篇（Ray interference） | |
| 通才在 RL 微调后能泛化到未见过的任务 | 一篇（Parkour in the Wild：82–95%，Down-stones 54%） | |
| 用监督蒸馏当容量测试，分离"容量 vs 优化/探索" | **没找到**专门为此设计的实验；HOVER、Parkour in the Wild 只是间接相符 | |
| 足式/人形里"专家流水线 vs 同样总样本的通才"的等算力对比 | **没找到** | |
| 按 regret 或学习进度挑哪些任务给专家 | **没找到**（regret/学习进度只用于课程采样） | |
| 课程方法和专家蒸馏在同一任务集上的正面比较 | **没找到** | |
| 专家数量的系统规模化曲线（足式运动） | **没找到**；只有构型数量的规模化（Embodiment Scaling） | |

---

## 8. 用过的检索式

1. multi-expert distillation RL fine-tuning legged locomotion generalist policy specialists
2. Generalist-Specialist Learning GSL Jia 2022 ICML procgen
3. EAGLE humanoid expert generalist distillation 2025
4. MoE-Loco mixture of experts multitask locomotion gradient conflict
5. multi-task reinforcement learning capacity vs optimization distillation shows single network can represent all tasks interference is optimization problem
6. MAGELLAN metacognitive learning progress large goal spaces LLM agents 2025
7. Perpetual Humanoid Control progressive multiplicative control policy hard negative mining primitives failed sequences
8. Robot Parkour Learning Zhuang 2023 specialized skills distillation DAgger single vision policy
9. Barkour specialist policies distilled locomotion transformer generalist performance
10. GMT general motion tracking humanoid adaptive sampling mixture of experts 2025 arxiv
11. Bohlinger multi-embodiment locomotion distillation scaling number of embodiments generalization held-out robots
12. task grouping multi-task reinforcement learning which tasks to train together affinity clustering specialists
13. Hoeller ANYmal parkour Science Robotics 2024 perception locomotion navigation modules skill selection

另外直接打开了以下 arXiv 编号的摘要页或全文：1511.06295、1511.06342、1707.04175、1711.09874、1803.03835、2206.12984、2505.11164、2309.05665、2305.14654、2410.21229、2506.12779、2602.02960、2603.03733、2505.05753、2305.06456、2506.14770、2503.08564、2001.06782、2110.14048、2201.04122、2503.05126、2505.23150、1904.11455、1709.10087、2204.02372、2206.01626、2301.07302、2402.02868、2010.03934、2408.15099、1910.07224、1707.00183、2306.01711。

**已知的覆盖缺口**：
- 没查 Google Scholar 和付费库，也没查 2026 年 12 月新上的 arXiv；
- "humanoid expert-to-generalist 2024–2026" 只覆盖了 HOVER、BumbleBee、EAGLE、X-Loco、GMT，可能有遗漏；
- PCGrad、CAGrad 在 Meta-World 上的具体百分比只在图里，没有读到。
