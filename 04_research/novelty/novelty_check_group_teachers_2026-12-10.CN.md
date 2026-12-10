# 查新："通才 → 弱项专家（按组）→ 渐弱模仿项反馈 → 循环 + 镜像复用"（2026-12-10）

## 0. 查的是什么、怎么查的

**被查的想法**（通用描述，不含项目细节）。任务有很多变体，这里是多种执行器失效组合。做法分六步：

1. 先训一个通才策略。
2. 测出它在哪些变体上弱。
3. 把通才复制几份，在弱变体上微调成专家。专家可以管单个变体，也可以管一**组**相关变体（如"坏 4 个电机的全部组合""前腿故障"）。
4. 把专家反馈回通才：在 RL 损失上加一项模仿项，**只作用于这些变体的样本**。权重早早降到 0；整个过程中 RL 继续在全部变体上跑。
5. 可以重复这个循环。
6. 利用机身左右对称：一个专家同时教它的镜像变体。

**名词**

| 名词 | 意思 |
|---|---|
| 通才 / 专家 | 一个策略管全部变体 / 一个策略只管少数变体 |
| 蒸馏 | 让学生网络模仿老师网络的动作 |
| DAgger | 学生自己走，老师在学生走到的状态上给动作标签 |
| BC | 行为克隆：用老师采集的数据做监督学习 |
| DAPG | 在策略梯度上加一项"演示数据的对数似然"，原文权重按 λ0·λ1^k 逐步变小 |
| Kickstarting | RL 损失 + λ·(老师与学生的交叉熵)，数据来自学生自己的轨迹，λ 降到 0 |
| 同行评审 / 预印本 | 正式会议或期刊发表 / 只在 arXiv 上 |

**做法**

- 4 个 Sonnet 子代理分头检索和读原文：
  - GSL 精读；
  - 经典蒸馏论文 6 篇；
  - 腿足、人形、多本体 2022–2026；
  - 对称复用。
- PDF 和抽出的文本都在会话临时目录，没有入库：`scratchpad/gsl`、`classic`、`legged`、`sym`、`udg`。会话结束后可能被清掉，要长期保存请搬到 `01_papers/`。
- 我本人做的核对：
  - 打开抽取的文本，用 grep 逐句核对了标 **[核]** 的引文；
  - 自己补查了 UniDexGrasp++（下载全文）和 SYMDEX（arXiv 摘要页、PMLR 链接）；
  - 自己做了 2 条对抗检索。
- 以前查过的，这次直接引用，不重读：ADAPT、Parkour in the Wild、Kickstarting 的设置、Qin 2026 的出处。见 [published_settings_vs_ours_2026-12-10](published_settings_vs_ours_2026-12-10.CN.md) 和 [multifault_prior_art_2026-12-07](multifault_prior_art_2026-12-07.CN.md)。
- 页码按 PDF 页；没写页码的，按章节号定位。

---

## 1. 最关键的一篇：GSL（Jia 等，ICML 2022）

**出处**：Jia, Li, Ling, Liu, Wu, Su，"Improving Policy Optimization with Generalist-Specialist Learning"。

- PMLR 162（ICML 2022），**同行评审**，arXiv 2206.12984。
- 页码 10104–10119 来自搜索结果，PMLR 页面我没有打开核对。
- 正式出版物没有 DOI；arXiv DOI 为 10.48550/arXiv.2206.12984。
- 代码：github.com/SeanJia/GSL，只是部分代码片段，不能直接跑。

| 问题 | 原文怎么做 | 引文 / 出处 |
|---|---|---|
| 通才怎么来 | 先在全部变体上训通才，表现到平台后才开专家；平台用平滑回报的二值判据 H 判断 | 摘要："we first train a generalist on all environment variations; when it fails to improve, we launch a large population of specialists with weights cloned from the generalist" **[核]**；§5.2 |
| 专家从哪来 | **从通才复制**：算法 1 第 10 行把专家初始化为通才（可选先在弱变体上微调通才 200 轮） | 摘要 "weights cloned from the generalist" **[核]**；算法 1 **[核]** |
| 只给弱项吗 | **是**："we launch specialist training only on the N_lenv lowest performing environment variations" | §5.2 **[核]** |
| 弱项怎么选 | Procgen：1024 关里取最差 300 关；Meta-World：按成功率阈值（MT-10 取 0.5，MT-50 取 0.2）；ManiSkill：8 把椅子全给 | 附录超参表 **[核]** |
| 分组 | Procgen 有 75 个专家，每个管 4 关（300/75）。分组是把上下文空间切开，消融里是"evenly and randomly"分。**不是按语义 / 结构分组** | §5.2，§6.1 |
| 怎么反馈回通才 | 专家生成演示（只留回报超过阈值的轨迹），其余变体由通才自己生成演示，然后**恢复通才的 RL 训练**，加上演示项。Procgen 和 Meta-World 用 PPO+DAPG，ManiSkill 用 SAC+GAIL | §5.3："we also collect demos T^g for the remaining training variations using the generalist. We then resume generalist training using a learning-from-demonstrations algorithm" **[核]** |
| 损失 | L = L_CLIP + ω·Â·L¹_D，其中 L¹_D = E_D[π(a\|s)]（平滑后的似然，不是交叉熵） | §5.3 公式 **[核]** |
| **权重衰减吗** | **不衰减，而且作者发现衰减更差**："We set ω=0.5 in all our experiments and find that decreasing it over time (as in the original DAPG paper) can lead to worse performance." | §5.3 **[核]** |
| 模仿项作用在哪些样本 | 作用在**演示数据**上（离线、固定的数据集），弱变体用专家演示，其余用通才演示。不是"学生在线样本上由老师打标签" | §5.3、算法 1 |
| RL 是否继续 | 是，在全部变体上 | 算法 1 第 15 行 "Continue training π^g on E with auxiliary rewards" **[核]** |
| 循环几轮 | **只有一轮**。UniDexGrasp++ 原文也写 "[29] only has one cycle"（[29] 即 GSL） | 我在 UniDexGrasp++ 全文里核过这句 **[核]** |
| 对称 | 全文没有提 | 子代理全文检索 |
| 主要结果 | Procgen 7 个游戏全部提升，例如 BigFish 测试 24.3 → 30.0；Meta-World MT-10 成功率 58.4 → 77.5，MT-50 31.1 → 43.5（5 次运行）；纯 BC 合并在 BigFish 上反而更差（测试 22.1） | 表 1–3（子代理抽取，我没逐数核对） |

**结论（判断）**：GSL 已经发表了想法中的 (1)(2)(3)，而且"只给最弱的变体开专家、专家从通才复制"与我们几乎一样。和我们不同的地方有：

- 分组方式：随机切分，我们按结构分组；
- 反馈方式：离线演示 + DAPG 常数权重，我们是在线样本上的模仿项、权重降到 0；
- 循环：GSL 只有一轮；
- 对称：GSL 没有用。

**GSL 原文明确报告"权重随时间降低会更差"。** 我们选"降到 0"，审稿人一定会拿这句来问。

---

## 2. 逐篇对照表

| 论文 | 做了什么 | 与该想法相同之处 | 不同之处 | 出处 |
|---|---|---|---|---|
| **GSL**，Jia 等 | 通才到平台 → 从通才复制专家，只给最弱的 N 个变体 → 专家演示 + 通才演示，用 DAPG/GAIL 恢复通才 RL | (1)(2)(3) 基本相同；RL 继续在全部变体上跑 | 随机分组；离线演示；ω = 0.5 常数，衰减更差；只一轮；无对称；不是机器人运动任务 | ICML 2022，PMLR 162，**同行评审**；arXiv 2206.12984 |
| **UniDexGrasp++（GiGSL）**，Wan 等 | 多轮"从通才分出专家 → 各自微调 → DAgger 蒸馏回通才"，直到饱和。专家按物体几何的 K-means 聚类分组。蒸馏损失 = 动作 MSE + critic 的价值 MSE（为了之后还能继续做 RL） | (3) 从通才分出、按相似性**分组**；(5) **循环** | 对整个任务空间分组，**不是只选弱项**；蒸馏是纯监督，不在 RL 损失上加项；没有渐弱；无对称。领域是灵巧抓取 | ICCV 2023，pp. 3891–3902（CVF 开放获取页），**同行评审**；arXiv 2304.00464。**[核]** 文中 "iteratively ... distilling back"、"[29] only has one cycle"、式 (1) |
| **GSL-PCD**，Xiu Yuan 等 | 改进 GSL 的分组：用物体点云特征做平衡聚类，取代随机分组；ManiSkill 上比原分组高 9.4 % | (3) 按相似性分组 | 其余同 GSL | arXiv 2411.06733，**预印本**；只读了摘要 |
| **EAGLE**，Peng 等 | 多本体人形：每轮把当前通才复制成 N 个专家（每个本体一个），各自微调；然后通才自己 rollout，专家重新标注动作，用 L = L_PPO + λ·L_a + μ·L_e 更新，"while g doesn't converge"一直循环。对照组里有 Kickstarting（系数 exp(−t) 衰减），在部分本体上不稳定 | (1)(3)(5)；模仿项**加在 PPO 损失上**，在通才自己的样本上由专家打标签，RL 继续——与我们第 4 步的形式最像 | **所有本体都开专家，不选弱项**；λ = 0.02、μ = 1 **常数**；模仿项作用于所有样本；无对称。论文里"衰减"的 Kickstarting 反而不稳 | arXiv 2602.02960，**预印本**。**[核]** "forked from the current generalist"、"we keep the PPO loss"、"λ = 0.02 and μ = 1 are constant"、Kickstarting 用 exp(−t) |
| **Kickstarting**，Schmitt 等 | l = l_RL + λ_k·H(π_T‖π_S)，数据来自学生自己的轨迹；多老师时每个任务一个专家老师，**学生只在该任务的样本上学该老师**；每个老师一个 λ_k^i，由 PBT 调，降到 0 | (4) 几乎完全相同：在线、按任务只对相应样本模仿、权重降到 0、RL 继续 | 老师是**单独从头训**的，不是通才的副本；每个任务都有老师，不按弱项选；无循环；无对称；离散动作 | arXiv 1803.03835，**预印本**（OpenAlex 记为 preprint；DBLP 和 Semantic Scholar 这次没打开）。**[核]** 图 1c "For each task, observations are sent to a task-specific expert teacher"；"(its λ_k^i quickly goes to 0)" |
| **DAPG**，Rajeswaran 等 | 策略梯度 + 演示项，权重 w = λ0·λ1^k·max A，λ0 = 0.1、λ1 = 0.95，"asymptotically decay" | (4) 中"模仿项加在 RL 上、权重衰减、RL 继续" | 演示来自人类，不是专家策略；没有分变体；无循环 | RSS 2018，**同行评审**；arXiv 1709.10087。**[核]** "asymptotically decay"、λ0 = 0.1、λ1 = 0.95 |
| **Divide-and-Conquer RL（DnC）**，Ghosh 等 | 用 K-means 把初始状态空间**全部**切成几块，每块一个局部策略；局部策略之间加 KL 约束；周期性把局部策略蒸馏到中心策略（最大似然）。不够好就"initializing the local policies to start at π_c"，**交替循环** | (3) 局部策略从中心策略开始（第二轮起）；分组；(5) 循环；RL 继续 | 每块都练，不选弱项；首轮从随机初始化开始；蒸馏是单独的监督步骤，不是加在通才 RL 损失上的项；KL 权重 α 常数；无对称 | ICLR 2018，**同行评审**；arXiv 1711.09874。**[核]** k-means、"We alternately optimize the local policies and the global policy" |
| **Distral**，Teh 等 | 每个任务一个策略，用 KL 拉向共享的蒸馏策略；共享策略又"fed back in"；交替优化 | 任务策略与共享策略双向耦合，RL 一直在跑 | 不从通才开始；全部任务都有；c_KL 常数，**永久耦合，不降到 0**；无对称 | NeurIPS 2017，**同行评审**；arXiv 1707.04175 |
| **Policy Distillation**（Rusu 等）/ **Actor-Mimic**（Parisotto 等） | 每个游戏一个单独训好的专家；学生用纯监督学习蒸馏（Actor-Mimic 用学生自己采样的数据） | 一个任务对应一个老师 | 蒸馏时没有 RL 项；不选弱项；老师不是通才副本；无循环、无对称 | 都是 ICLR 2016；arXiv 1511.06295 / 1511.06342。Actor-Mimic 头注是 "Published as a conference paper"；Policy Distillation 的 arXiv 头注是 "Under review"，最终收录记录没核 |
| **PHC（PMCP）**，Luo 等 | 运动模仿。先训 P(1)，到收敛后找出它失败的序列 Q_hard；新开一个原语 P(k) 专门学这些难序列，逐轮缩小（"smaller and smaller hard subset"）。变体做法是 P(k+1) 用上一层权重初始化，相当于"在更难序列上微调"；最后用一个组合器把冻结的各原语合成 | (2) **难例挖掘**，只针对失败样本；(3) 从上一个策略复制并微调；(5) 多轮 | 不把专家反馈回通才（旧原语冻结，用门控组合，相当于 MoE）；无模仿项、无渐弱；无对称 | ICCV 2023（发表信息我没打开出版页核对）；arXiv 2305.06456。**[核]** "choosing sequences that our policy fails to imitate"、"smaller and smaller hard subset"、"initialized from the weights of the prior layer" |
| **Parkour in the Wild**，Rudin 等 | 9 个地形专家（各自从头训，覆盖全部地形）→ DAgger 蒸馏 → 纯 RL 微调（微调时没有老师项）；微调后平均比专家高 3.1 % | 专家 → 通才，之后继续 RL | 专家不从通才来；覆盖全部地形；两阶段硬切换，不是渐弱项；无循环；专家训练用了对称增广，但不用来复用专家 | IJRR 2026 网络首发，DOI 10.1177/02783649261455067，**同行评审**（12-09 本组用 Crossref 核过）；arXiv 2505.11164 |
| **ADAPT**，Wu 等 | 12 个单关节退化老师（从头训）→ 离线 BC 蒸馏到 Transformer 学生，没有 RL | 故障场景下"多老师 → 一个学生" | 纯离线；老师覆盖全部单故障；无 RL、无渐弱、无循环、无对称；多故障只做零样本测试 | DAI '23（ACM），DOI 10.1145/3627676.3627686，**同行评审**；arXiv 2312.17606 |
| **AcL**，Xu 等 | 11 个故障情形，每个一个老师（从头训）；学生按当前故障选老师，老师动作变成"风格奖励"放进学生的 RL | 故障 → 选相应老师；RL 继续 | 模仿通过奖励实现，不是损失项；无渐弱；老师全覆盖、不从通才来；无循环 | arXiv 2503.21401，**预印本** |
| **ReLimb**，Chen 等 | 轮腿机器人截肢 / 失力。在一组固定的"难情形"上，一半回合执行 a = α·a_T + (1−α)·a_S。α 在成功时降、失败时升，降到 0 且无引导也成功时就"交接"。原文明说 "the student's loss has no imitation term"。另外用镜像平均让策略严格左右等变，只练左侧 | **只对难情形给老师**、引导降到 0；(6) 用对称覆盖另一侧；平台相近 | 老师是混进执行的动作，不是损失项；老师是与学生**同时从头训**的特权策略，不是通才副本；难情形是事先固定的，不是测出来的；无循环；对称用在学生结构上，不是复用专家 | arXiv 2612.08960，**预印本初版** |
| **X-Loco**，Wang 等 | 人形：3 个技能专家；CASS 按状态挑哪个专家来教；专家 rollout 的混合比例在蒸馏损失足够小时以 1e-4 / 次降低（有滞回） | 有选择的老师；老师作用逐步撤掉 | 专家按技能分，不是弱项；衰减的是 rollout 混合比例，不是损失权重；没看到 RL 项；无循环 | arXiv 2603.03733，**预印本**。**[核]** SAR 的衰减规则 |
| **BumbleBee / Any2Track / ExBody2** | 人形动作跟踪。BumbleBee：按动作类型聚类，专家"derived from the base model"，DAgger 合并。Any2Track：按动作聚类出专家，DAgger 合并。ExBody2：在小组动作上微调通才，提升但"at the expense of the others"，不合并回去 | 专家从基础模型来；按组 | 都是对全部类别分组，不选弱项；合并时无 RL / 无渐弱；无循环 | 均为 arXiv 预印本：2506.12779 / 2509.13833 / 2412.13196；只看了关键词（GREP） |
| **Embodiment Scaling Laws**，Ai 等 | 1000 个程序生成的本体，各训一个专家，再用 BC 蒸馏到 URMA | 多专家 → 通才 | 离线 BC，之后没有 RL；全覆盖；无选择 | arXiv 2505.05753，**预印本**（GREP） |
| **GMT** | 难片段自适应采样 + 运动 MoE | 关注难例 | 没有专家，只改采样 | arXiv 2506.14770，**预印本**（GREP） |
| **HORIZON** | 反方向证据："offline distillation of isolated experts cannot substitute for the joint interaction generated by on-policy curriculum" | 支持"RL 要一直跑" | — | arXiv 2606.05143，预印本（12-07 本组读过） |
| **Qin 等** | 腿足：L = c_PPO(k)·L_PPO + λ_T(k)·MSE(μ, a_teach)，λ_T 线性下降**但不降到 0** | 腿足上"RL + 渐弱 MSE 模仿项"的同行评审例子 | 单老师（特权老师 → 学生），不分变体 | Biomimetics 2026, 11(9), 677，**同行评审**（12-10 已核） |
| **SYMDEX**，Li 等 | 双手操作：任务拆成每只手的子任务，子任务策略做成镜像等变网络，"experience from one arm is inherently leveraged by the opposite arm"；然后把子任务策略**蒸馏**成一个全局等变策略 | (6) 最接近：一个（等变的）子策略同时管左右两侧，再蒸馏 | 对称靠网络结构实现，不是"把一个训好的专家镜像后当另一侧的老师"；不选弱项；是操作任务 | CoRL 2025，PMLR 305（搜索结果中的 proceedings.mlr.press/v305 链接），**同行评审**；arXiv 2505.05287。**[核]** 两句引文（arXiv 摘要页） |
| **SGMA** | 故障四足的对称：左前膝坏的镜像是右前膝坏，"the corresponding locomotion strategy can be obtained by reflecting the trajectory across the sagittal plane"；用来增广记忆和经验 | (6) 中"故障的镜像变体可以由镜像得到" | 镜像的是经验数据，不是专家 / 老师；无蒸馏 | arXiv 2502.01521，**预印本**（只读了关键段落） |
| **MoE-FT**，Turrisi 等 | 每个故障类别一个小专家；用左右对称只**减少评估**的故障种类 | 对称减负 | 对称没有用来减少专家数 | arXiv 2606.25965（发表情况未核） |
| **Hou 等（SOLO8）** | 健康、断电、锁死三个任务；"symmetric reflection initialization"是把健康环境的状态复制给故障环境当初始状态，**不是左右镜像** | — | 与 (6) 无关 | arXiv 2402.08996；ICRA 2024 未核到 |
| **Yu 2018 / Mittal 2024 / Su 2024** | 镜像损失 / 对称数据增广 / 等变网络 | 对称 | 都用在单个策略上，不涉及专家或老师 | 已在 12-10 对照文档里讨论 |

---

## 3. 结论：每个要素是否已经发表

| 要素 | 是否已有 | 谁做过（最接近的） | 备注 |
|---|---|---|---|
| (1) 先训一个通才 | **已有** | GSL、EAGLE、GiGSL、PHC | 标准做法 |
| (2) 测出弱项，只针对弱项 | **已有** | GSL（最差 N 个变体 / 成功率阈值）；PHC（失败序列，逐轮缩小）；ReLimb（固定的难情形） | GSL 和我们几乎一样 |
| (3a) 从通才复制出专家再微调 | **已有** | GSL、EAGLE、GiGSL、BumbleBee、ExBody2、PHC 变体 | — |
| (3b) 一个专家管一组变体 | **已有** | GSL（随机分组，每组 4 个）、GiGSL / GSL-PCD（按特征聚类）、DnC（K-means） | **按故障结构定义组**（"坏 4 个""前腿"）没见到，但这是分组规则的具体化，不足以单独成为贡献 |
| (4a) 模仿项加在 RL 损失上，RL 继续 | **已有** | Kickstarting、DAPG、EAGLE、GSL（DAPG 形式）、Qin 2026 | — |
| (4b) 只作用于对应变体的样本 | **已有（多老师形式）** | Kickstarting 多老师：每个任务只学自己的老师；GSL：专家演示只覆盖弱变体（其余由通才演示补上） | 和我们的区别：Kickstarting 每个任务都有老师；GSL 其余变体也有模仿项（通才自己的演示） |
| (4c) 权重早早降到 0 | **已有** | Kickstarting（线性 / PBT 降到 0，"reduce this weight quickly"）；DAPG（几何衰减）；ReLimb（引导降到 0 后交接） | **反面证据**：GSL 说衰减更差；EAGLE 报告 Kickstarting（exp 衰减）在部分本体上不稳 |
| (5) 循环 | **已有** | DnC、GiGSL、EAGLE、PHC | EAGLE 有单轮 vs 多轮的消融 |
| (6) 用对称让一个专家教镜像变体 | **概念上已有** | SYMDEX（等变子策略管两侧再蒸馏）；ReLimb（只练左侧，镜像平均）；SGMA（故障经验镜像） | "把训好的专家做镜像变换，在蒸馏 / 模仿项里当镜像变体的老师"这个具体操作**没查到**；但它是"最优策略对对称群等变"（SGMA 写明）的直接推论，新意很低 |

**没查到的组合**（只限于下面列出的检索范围）：

- 对腿足 / 轮腿的**执行器失效组合**这个变体族，同时做到以下几点的工作，没有查到：
  1. 从通才复制、**只在测出的弱组**上微调专家；
  2. 用**学生在线样本、只限这些组的样本**上的模仿项反馈回通才；
  3. 权重**早早降到 0**、RL 在全部变体上继续；
  4. 用镜像让一个专家同时管镜像组。
- 最接近的拼合是"GSL（选弱项、复制）+ Kickstarting 多老师（在线、按任务、降到 0）+ EAGLE（循环、PPO + 专家重标注）"，再加 ReLimb / SYMDEX 的对称。
- **判断**：每个部件都有出处，组合也很顺。审稿人很可能认为这是"GSL 换成 Kickstarting 式反馈后用在故障组合上"，方法新意弱。

**可以安全使用的说法**：

- 可以写："据我们检索（检索范围见第 4 节），未见将 generalist–specialist learning 用于腿足 / 轮腿多执行器失效组合的工作。"
- 可以写："我们在 GSL（Jia et al., 2022）框架上做了两处改动：(i) 反馈改为 Kickstarting 式在线模仿项，只作用于弱组样本、早期降到 0；(ii) 用左右镜像复用专家。我们在故障组合上对比了这些改动。"
- 贡献要定位为**在一个新的困难变体族上的实证研究 + 现有部件的适配**，不写"提出了一种新的通才-专家框架"。
- **不能写**的说法：
  - "首次用专家反馈改进通才的弱项"（GSL 已做）；
  - "首次迭代通才-专家"（DnC / GiGSL / EAGLE 已做）；
  - "首次用渐弱模仿项"（Kickstarting / DAPG 已做）；
  - "首次用对称复用专家"（SYMDEX 概念上已做）。

---

## 4. 审稿人大概率会要的对照

| # | 对照 | 为什么一定会被要 |
|---|---|---|
| B1 | **同样总样本数下继续训通才**（PPO 接着跑，把专家用掉的样本也算进去） | GSL 自己就按总样本数换算；不做的话，提升可能只来自"多训了一会儿" |
| B2 | **GSL 原版**：最差 N 个变体随机分组，DAPG 常数 ω = 0.5，离线演示 + 通才演示 | 最直接的前作；它的结论是"衰减更差"，和我们的设计正面冲突 |
| B3 | **Kickstarting 全覆盖版**：没有专家的样本用通才（或冻结的旧通才）当老师，共用一个 λ 一起衰减 | 用来区分"只在弱组上模仿"是否真的有必要 |
| B4 | **EAGLE 式**：常数小 λ（如 0.02）的 PPO + 专家重标注 MSE，单轮和多轮各一个 | 最接近的"RL 损失 + 专家项 + 循环"；用来回答"降到 0 好还是常数好" |
| B5 | **不训专家，只给难例加权 / 重采样**（PLR、GMT 式自适应采样，或按弱组提高采样比例） | 用来证明专家这一步是必要的，不只是"多练难的"就够 |
| B6 | **离线蒸馏**：ADAPT 式 BC，或 Parkour 式"DAgger → 纯 RL 微调" | 腿足故障上已发表的专家 → 学生做法 |
| B7 | **ReLimb 式引导**：只在难组上把老师动作混进执行的动作，α 按成功率升降 | 同平台类型（轮腿）、同样是"只对难情形给老师、降到 0" |
| B8 | **对称的消融**：镜像专家 vs 两侧各训一个专家 vs 只用对称增广 / 镜像平均（ReLimb、Mittal） | 要说明镜像复用的价值，以及故障让机器人不对称时它是否还成立 |
| B9 | **分组的消融**：按结构分组 vs 随机分组（GSL）vs 按特征聚类（GSL-PCD 思路）vs 每个变体一个专家 | 分组是我们和 GSL 唯一的结构性差别 |
| B10 | **衰减的消融**：降到 0（不同长度）vs 常数 | 直接回应 GSL 和 EAGLE 的相反结论 |
| B11 | **遗忘检查**：非弱组变体的成功率前后对比 | ExBody2 报告专家化 "at the expense of the others"；PHC 讨论了遗忘 |

---

## 5. 检索记录与没能查到的地方

**用过的库和工具**：

- WebSearch（子代理约 30 条，我本人 3 条）、arXiv API（约 20 条，按题名和关键词组合）、arXiv PDF 全文下载；
- OpenAlex（Kickstarting 的类型）、CVF 开放获取页（UniDexGrasp++，经搜索结果）、PMLR 链接（SYMDEX，经搜索结果）。

**主要查询**（只用方法名和通用词）：

- "Improving Policy Optimization with Generalist-Specialist Learning"、"Divide-and-Conquer Reinforcement Learning"、"Distral"、"Policy Distillation"、"Actor-Mimic"、"DAPG"、"Kickstarting"（按题名）
- "specialist fine-tuned from generalist policy, distilled back into generalist with auxiliary imitation loss decaying weight, reinforcement learning robot"
- "humanoid motion tracking hard motions specialist policies fine-tuned then distilled into generalist"
- "iterative specialist generalist distillation multi-task reinforcement learning DAgger PPO locomotion terrain"
- "fine-tune generalist policy into specialists on hardest tasks then distill back with decaying KL regularization reinforcement learning multi-task"（我本人）
- "fault-tolerant legged robot multiple joint failures generalist specialist distillation imitation loss PPO weak fault combinations"（我本人）
- "mirror expert policy reuse symmetric leg failure quadruped distillation one expert both sides"（我本人）
- "symmetric teacher policy distillation mirrored task reuse expert reflection legged locomotion"
- "multi-expert distillation symmetry augmentation mirrored experts reduce number of experts humanoid"
- "SYMDEX symmetric bimanual ..."、"UniDexGrasp++ ... ICCV 2023"（我本人）
- 没有返回相关结果的查询：arXiv 摘要检索 "multi-embodiment specialist distill"、"hard motion expert distill humanoid tracking"、"policy distillation actuator failure"。

**没能访问或没做的**：

- **库**：
  - Google Scholar、IEEE Xplore、知网都没查；
  - Semantic Scholar 返回 429（限流），DBLP 被人机验证拦住；
  - 所以 Kickstarting 的"没有同行评审版"只核到 OpenAlex 和 arXiv 元数据。
- **引用链**：没有沿 GSL 的被引列表逐篇查，只看到 UniDexGrasp++、GSL-PCD、RLDG、AutoMate、EAGLE。RLDG（2412.09858）和 AutoMate（2407.08028）没读。
- **没读到全文或只读了摘要 / 关键词的**：
  - GSL-PCD、SGMA（部分）、MoE-Loco、URMA、GET-Zero、BumbleBee / Any2Track / ExBody2 / GMT（只 grep）；
  - Mix & Match（Czarnecki 2018）、COMPASS、UHC；
  - ManyQuadrupeds、CrossLoco、MetaMorph、MaskedMimic、PULSE、KungfuBot、SONIC、UniTracker 都没有查。
- **未核的发表信息**：
  - GSL 的 PMLR 页码；
  - PHC 的 ICCV 出版页；
  - Hou 等的 ICRA 2024；
  - MoE-FT、AcL 的录用状态；
  - Policy Distillation 的最终收录记录。
- **未核的数字**：ReLimb 表 I（去掉引导的消融数字）、GSL 表 1–3 的逐个数字（子代理抽取）。
- **时间盲区**：最近几周（2026-11 下旬以后）的 arXiv 新文可能没有收全；在审稿件（OpenReview）没查。
- **请学生补做**：
  1. 在 Google Scholar 查谁引用了 arXiv 2206.12984（GSL）和 2602.02960（EAGLE），重点找"腿足 / 故障 + 专家只给弱项"的工作；
  2. Scholar / Xplore 检索式：`"generalist-specialist" legged OR quadruped`、`"specialist" "fault-tolerant" quadruped distillation`、`kickstarting locomotion fault`；
  3. 读 RLDG、AutoMate 两篇的方法部分。
