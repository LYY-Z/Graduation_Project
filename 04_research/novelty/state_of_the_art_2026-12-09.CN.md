# 研究现状：学习式行走控制应对电机失效（截至 2026-12-09，两轮检索合并）

> **这份文件是什么**：给开题报告"国内外研究现状"一节直接用的底稿。只写输入资料里有的事实；我们自己的判断都标成【我们的评价】。同一主题只维护这一份；同目录的单点核查笔记保留作细节参考，不删。
>
> **怎么查的（两轮）**
>
> - **第一轮（12-09 白天到傍晚）**：三路并行检索。① 学习到的行走策略应对电机/关节失效：48 次检索加引用链，约 45 篇，其中 23 篇读了全文；② 利用机器人结构/对称的策略及其在失效下的用法：43 次检索；③ 保命姿势、多任务互相干扰、评测指标：30 次检索，约 45 篇页面。另外单独读了 3 篇最接近的。细节在 [passive_survival](passive_survival_prior_art_2026-12-09.CN.md)、[step_starvation](step_starvation_prior_art_2026-12-09.CN.md)、[coverage_and_curriculum](coverage_and_curriculum_prior_art_2026-12-08.CN.md)、[structure_sharing_fault](structure_sharing_fault_prior_art_2026-12-09.CN.md)。
> - **第二轮 A：方法大全（12-09 晚）**：8 个 Sonnet 子代理并行，每个方法族（7 族）一个，另一个专查"对称增强与 PPO 稳定性"。共列出约 105 条（含与第一轮重复的）。证据分四级：读了全文或 HTML、只读摘要、只看到检索片段、主编复开原文确认。主编复开原文核了 9 条关键说法，全部属实。原始记录：[raw_round2_methods](raw_round2_methods_2026-12-09.md)。
> - **第二轮 B：新近论文、引用链、中文、学位论文与研讨会（12-09 晚）**：6 个 Sonnet 子代理。arXiv 按时间倒序检索约 14 组关键词；对 13 篇种子论文查了 Semantic Scholar 和 OpenAlex 的"被谁引用"；中文网页检索 11 次；OpenReview 接口检索约 14 次；OpenAlex 学位论文检索 3 次。新增 16 篇相关论文和 13 篇边缘论文。其中 5 篇读了全文或部分全文（N1 CeIRL、N4、N14 Argus、N15、N16），9 篇只读摘要，1 篇只看到标题（N11，SSRN 打不开）。原始记录：[raw_round2_recency](raw_round2_recency_2026-12-09.md)。
>
> **读取方式**：都是子代理检索并摘录，网页抓取工具返回的是小模型摘要。引文是转述的短句，数字也可能被摘要改动。**正式引用前必须对照 PDF 原文**。我没有逐篇亲自核对；主编复核过的条目在文中标"已复核"。
>
> **参考文献核对**：本文件中的题目、出处、年份、发表状态和 DOI 已于 2026-12-09 对照 [verified_references_2026-12-09.CN.md](verified_references_2026-12-09.CN.md) 核对；核实表没有覆盖的条目保持原样；核实表中查不到的条目标为「出处未核实，不得作为参考文献引用」。
>
> **查不到的地方**：知网（TLS 错误，跳转海外版后一直加载）、百度学术（403）、万方（只有空页面）、百度（验证码）都打不开，所以**中文文献实际没有查成**；谷歌学术没有使用；IEEE Xplore、Springer、ScienceDirect 全文打不开，只有摘要；SSRN 打不开；OpenReview 论坛页被浏览器验证挡住，只能用接口；ETH、EPFL、TU Delft 学位论文库只有空壳。ReLimb（2026-12）和两篇 2026-10 的论文太新，还没有被引记录，它们的"后续引用"没法查。这些都需要用学生账号补（第 7 节）。

## 0. 先认识几个词

| 词 | 一句话解释 |
|---|---|
| 策略（policy） | 控制机器人的神经网络：输入传感器读数，输出每个电机的目标动作 |
| 强化学习（RL） | 让策略在仿真里反复试、按得分（回报）自己改进的训练方法；本领域最常用的算法叫 PPO |
| 仿真 / 真机 | 在电脑物理引擎里跑 / 在真实机器人上跑 |
| 零力矩、锁死、衰减 | 三种常见的模拟电机故障：电机完全不出力 / 关节卡在一个角度 / 出力按比例变小 |
| 通用模型（generalist） / 专项模型（specialist） | 一个网络覆盖所有故障 / 每种故障单独练一个网络 |
| 蒸馏（distillation） | 让一个"学生"网络去模仿一个或多个"老师"网络的输出 |
| 留出组合（held-out） | 训练时故意不给、只在测试时出现的故障组合，用来测泛化 |
| 回报、存活率 | 训练得分的累计值 / 一个回合里没有摔倒或没被提前结束的比例 |
| 早终止（termination） | 训练中一旦出现某种情况（比如机身碰地）就提前结束这一回合 |
| 预印本 | 挂在 arXiv 等网站上、还没有经过同行评审正式发表的论文 |

## 1. 一页结论

| 问题 | 查到的情况（作者事实；出处见第 2、3 节） | 第二轮有没有改变 |
|---|---|---|
| 任意多个关节同时失效，有人做过吗 | **有，大多只在仿真里。** 1 到 6 个锁死（ARER-MetaRL，期刊 2026）；2 到 5 个受限（UMC，2025）；1 到 8 个衰减（关节健康感知，2026-10）；ADAPT（2023）只练单个，测了 2、3、12 个 | **有补充**：真机上已有多关节例子：CeIRL（CoRL 2025）六足真机 2 个大腿关节零力矩；Rapid Embodiment Adaptation（2026-08 预印本）Go2 真机一条腿 3 个关节锁住；Argus（Science Robotics 2026）真机随机 1 到 3 条直线腿失效 |
| 3 个以上任意电机零力矩，且上真机 | 第一轮：没有查到 | **范围要收窄**：Argus 在一个特殊球形机器人上真机随机失效 1 到 3 条腿（每条腿是一个直线电机，失效方式只写"disabled"）。在普通足式/轮足机器人上"任意挑 3 个以上电机零力矩并上真机"仍没有查到 |
| 轮足机器人的电机失效 | ReLimb（2026-12，按腿分级的损伤，56 类，有真机）；LocoFormer（2025，没练过失效，在 Go2-W 真机上直接试了锁轮子）。任意电机组合：没有查到 | 没有改变：第二轮专门查了 wheel-legged fault，没有新论文 |
| 通用模型对专项模型 | ADAPT 用 12 个单关节老师作对照；多电机失效的逐一对比：没有查到 | 没有改变。非故障领域有很多（Barkour、Parkour in the Wild、UniLegs，见 2.5.1） |
| 机器人"停着不动保命" | 多篇报告过：ADAPT、ACDR、SG-CPG、UMC、TOLEBI、REACH（「出处未核实，不得作为参考文献引用」）、MoE-FT（双腿失效时拖着身体走） | 没有改变 |
| 只看存活会掩盖它 | SG-CPG（2026）明说了；ReLimb、UMC、FT-WBC 已把"在走"和"存活"分开报告 | 没有改变 |
| 一个模型练多种情况时牺牲难的 | **已知现象**，多篇有数字。常见解法有 7 族（2.5 节） | **大幅补充**：每族都有代表论文和数字；有一篇按族横向比较的综述性结果吗？**没有**，只有两两比较 |
| 表现随"练的失效种类数量"怎么变 | 没有查到。最近的只是固定的训练/留出划分（44/22） | 没有改变。非故障的近邻：Embodiment Scaling Laws（练的形态数量）、HORIZON（加域太多反而变差，只读摘要） |
| 用结构/对称应对失效 | 约 10 篇。最多做到恰好 2 个同时失效（高阶结构那篇）；MS-PPO 只做 1 个 | 第二轮补了 Hou 2024（对称初始化）、IIT MoE（用左右对称合并故障类别）、Argus（硬件对称） |
| 四条腿共用一个网络 | MASQ 结构相同，没做失效 | 没有改变 |
| 专项老师 + 共享权重/对称策略，用于失效 | 第一轮没有专门查 | 第二轮 4 个子代理都**没有查到**；但 ReLimb（第一轮已读）有"特权老师引导 + 左右镜像输出取平均"，是最近的（见第 4 节第 6 条） |
| 镜像增强会让训练不稳 | 第一轮没有查 | **已有人写过并给了修法**（Mittal 2024、Su 2024、Abdolhosseini 2019 等，2.6 节）；各家对"该怎么算比值"说法相反 |
| 标准测试集 / 枚举全部组合 | 第一轮写"没有查到" | **要更正**：DA-PPO（2019）在小空间里枚举了全部损伤类（Ant 33 类、六足 73 类，最多 2 处）；一篇六足元学习（IEEE）据检索片段练了全部 1 到 3 条腿失效配置。多电机大空间的标准测试集仍没有 |
| 中文文献 | 第一轮没查 | 查了但数据库都打不开；只有一条未核实线索（《装备制造技术》2025 年第 3 期，TD3 四足关节故障步态；「出处未核实，不得作为参考文献引用」） |

## 2. 按主题的现状

### 2.1 多关节同时失效

**作者事实**

- **UMC**（arXiv 2502.03035，预印本，全文已读）：一个控制器覆盖 8 类损伤；四足 A1 训练时随机 2 到 4 个关节、测试 4 到 5 个。故障是活动范围、力矩上限、速度上限受限，不是零力矩。每个关节一个"词元"（token，即网络的一个输入单元），坏关节在注意力里被遮掉。只有仿真。
- **关节健康感知 RL**（arXiv 2610.41348，预印本）：Go2 上 1 到 8 个关节同时"衰减"，用一个网络从历史估计每个关节的健康值。只有仿真，只报回报。【待核】第一轮主文档写"衰减到零"；仓库里另一份笔记（multifault_prior_art，不在本次合并的输入里）写 Go2 上健康值为 0 时关节被拉回默认位置，更像锁在站姿，不是零力矩。引用前查原文第 5 页。
- **ARER-MetaRL**（PLoS One 2026，doi 10.1371/journal.pone.0361099，已发表）：12 关节四足，只有锁死；训练 0 到 3 个，测试到 6 个。只有仿真。
- **ADAPT**（DAI'23，arXiv 2312.17606，已发表，全文已读）：每个关节一个老师（共 12 个），蒸馏成一个 Transformer 学生；只练单关节，测了 2、3、12 个。有 A1 真机。
- **AcL**（arXiv 2503.21401，预印本，全文已读）：Go2，零力矩，最多 4 个关节，但限于一到两条腿的大腿和膝，人工列出 11 种情况，每种一个老师。有真机，但没有给数字，也没有单一策略的对照。【资料不一致】论文里"11 种"和"每腿 6 种"两种说法互相矛盾（coverage 笔记记录）。
- **CeIRL**（CoRL 2025，PMLR v305，已发表，第二轮全文已读，主编确认）：四足和六足；零力矩与锁死；训练时随机遮掉关节；**六足真机 2 个大腿关节零力矩，仿真 3 个**；从零力矩训练直接推广到锁死。速度跟踪误差降低 41.7% 和 61.5%。
- **Rapid Embodiment Adaptation**（arXiv 2608.01506，预印本，第二轮全文已读，主编确认）：Go2 真机上把右前腿 3 个关节的活动范围收窄到"完全锁住的腿"，同时加 5 kg 负载。【资料不一致】摘要写"fully locked leg"；子代理转述项目页说范围只缩到 0.3，主编没有核。
- **Argus**（Science Robotics 2026，arXiv 2605.29254，已发表，第二轮读了约六成全文）：球形机器人，20 条径向直线腿；训练时每条腿 10% 概率失效；仿真 2 和 4 条，**真机 1 到 3 条随机腿**；仿真保留速度 95%（2 条）和 85%（4 条）。腿数来自子代理读 HTML，主编只核了摘要里的"resilience to partial actuator failures"。
- 其他只读摘要的（第二轮 B）：Meta Reinforcement Learning of Locomotion Policy for Quadruped Robots With Motor Stuck（Motor Stuck；IEEE T-ASE 2025，2024 是网络首发年份；锁死，仿真加实物）；Bio-Inspired Plastic Neural Networks for Zero-Shot Out-of-Distribution Generalization in Complex Animal-Inspired Robots（Plastic Neural Networks；IROS 2025，arXiv 2503.12406，2 条腿 8 个关节锁住，三种情况都没练过）；Learning Latent Prior for Rapid Adaptation of Legged Robots to Unexpected Amputation（Unexpected Amputation；论文集书名 Pattern Recognition and Computer Vision，2025，具体会议未核实，原记 ACPR 2025；模块化六足最多少 3 条腿）；FT-CPG（RA-L 2025，摘要称同一条腿"任意数量关节"）；六足多腿失效元学习（Meta-Reinforcement Learning of Hierarchical Fault-Tolerant Controller for Multiple Leg Failures in Hexapod robots，IEEE CIS-RAM 2024，IEEE 文档 10673134，检索片段称练了全部 1 到 3 条腿配置）。
- **只做单个执行器的**（对照用）：Saving the Limping、Random Joint Masking、DreamFLEX、TOLEBI、FT-WBC、Adaptive Gait Timing、SG-CPG、MS-PPO、SGMA，以及第二轮的 Reliability Reward（ICIRA 2024）、单关节自由摆动（Artificial Life and Robotics 2026）、Efficient and Progressive Multi-Task Reinforcement Learning for Fault-Tolerant Hexapod Locomotion（原记作 PMTRL-CPG，核实表 B39：正式题目无此前缀；六足单腿，ICIA 2025）。FT-WBC 原文局限里写"尚未处理多关节同时失效"，TOLEBI 写"未来工作处理多个同时失效"。

**【我们的评价】** "多个关节同时失效"这个问题本身已经有人做，而且第二轮显示真机上也已有 2 到 3 个的例子。我们能说的只是规模和组合方式：16 个执行器、任意 1 到 4 个、包括轮子。

### 2.2 轮足机器人

**作者事实**

- **ReLimb**（arXiv 2612.08960，2026-12 预印本，HTML v1 全文已读）：未具名的四腿轮足机器人，每腿大腿、小腿、转向、轮 4 个电机，共 16 个。损伤按腿分 4 级截断（丢轮、丢转向加轮、丢小腿、丢整腿），电机还可以"软瘫"或"断电"。56 类 = 18 个单腿类 + 38 个双腿类。单腿类只在左侧训练，右侧靠"输出和镜像输出取平均"迁移。有一个特权老师，引导权重针对固定难例、随学生变好而下降。16 个电机的在线标志作为输入。真机 22 次。正文没有提到推广到任意电机组合。没有代码。
- **LocoFormer**（arXiv 2509.23745，全文已读，主编确认）：跨形态长上下文 Transformer，**没有练过失效**；在 Go2 真机上锁膝，"2 到 3 秒适应后能走"；在 Go2-W 真机上锁轮子会切到步行。没有存活率或速度数字。计算量约为一个专项模型的 500 倍。
- 第二轮专门查了"wheel-legged fault"和中文"轮足机器人 故障 容错"，没有新论文。

**【我们的评价】** 轮足上已有"按腿分级"的工作（ReLimb），没有"任意电机组合"的。ReLimb 是最需要讲清区别的一篇。

### 2.3 用机器人结构 / 对称

**作者事实（与失效有关的）**

| 论文 | 怎么用结构 | 失效设置 | 结果 |
|---|---|---|---|
| 高阶结构先验（arXiv 2610.10934，预印本） | 把机器人表示成关节、连杆、肢体三层做消息传递；关节共用输出头 | Go1，减弱或零力矩，**恰好 2 个**，66 种组合，44 练 / 22 留出 | 留出组合回报 22.40 对普通网络 19.98（存活 0.94 对 0.88）。**只用健康数据训练、直接测失效时，普通网络反而更好**（回报 16.89 对 15.59） |
| MS-PPO（arXiv 2512.00727，预印本，主编确认） | 按运动学树建图，严格左右对称的图网络 | Go2，单关节零力矩，失效抽样概率 0.3 | 三类关节下回报最高，参数只有普通网络的 35%（详表见 2.5.8）。原文写"近似对称尚未探索"，没验证多个同时失效 |
| Hou 等 2024（arXiv 2402.08996，ICRA 2024，主编确认） | 三个任务策略（健康、断电、锁死）并行训练，用"对称反射初始化" | SOLO8，同一条腿两关节 | 高速时锁死腿触地时间 4.87 对混合训练 6.99（越低越好） |
| IIT MoE（arXiv 2606.25965，预印本，主编确认） | 用左右对称**合并故障类别**，再每类一个专家头 | Go2，4 个工况 | 只有图（2.5.2） |
| SGMA（arXiv 2502.01521，预印本，只读摘要） | 对称加记忆增强 | 单关节 | 正文无数值；实机应对了一个没练过的关节失效 |
| DEMOS（Decentralized Motor Skill Learning for Complex Robotic Systems，RA-L 2023 已正式发表，arXiv 2306.17411，只读摘要） | 按电机组分散控制 | 声称对局部电机故障鲁棒 | 无数字 |
| Argus（Science Robotics 2026） | 对称是**硬件**的性质，策略是普通 PPO | 1 到 4 条腿 | 见 2.1 |
| Persistent Profile-Guided（arXiv 2610.20838，预印本，全文） | 把坏腿映射到标准编号、相位镜像 | 六足 1 条腿 | **不是学习策略**，是从 24 种步态里挑 |
| ReLimb | 左右镜像输出取平均 | 见 2.2 | 只用左右，不用前后 |

**作者事实（与失效无关、但结构相同的）**：MASQ（arXiv 2408.13759）四条腿共用一个 actor（MAPPO 训练，全局评价器），只测外力扰动，没有失效，没有公开代码。NerveNet、SMP（每个执行器一个共享模块）、Amorpheus、MetaMorph、Body Transformer、URMA 是跨形态的结构化网络；Body Transformer 在 MS-PPO 的失效测试里得分最低。

**【我们的评价】** "用结构帮助应对失效、并测没练过的组合"已有人做。最多 2 个同时失效；没人处理前后腿不对称。高阶结构那篇"只练健康就直接测时结构帮不上"，说明结构不能代替带失效的训练，但没有回答"练了失效、结构什么时候才起作用"。

### 2.4 保命姿势与评测指标

**作者事实：机器人学会"停着不动保命"**

| 论文 | 原文说了什么 | 读取 |
|---|---|---|
| ADAPT | 退化到一定程度后"robot gives up its movement ability and prioritizes maintaining its standing state"，只用来解释存活时间波动 | 全文 |
| UMC | A1 受损后"remain upright and stable despite finding it difficult to move forward" | 全文 |
| ACDR（arXiv 2111.10005） | 常数 +1 存活奖励"even when the robot falls or remains stationary … likely to lead to a conservative policy"，因此改了奖励 | 全文【资料不一致：step_starvation 笔记说这篇 PDF 解析失败、只读到摘要】 |
| Saving the Limping | 大腿/小腿锁死时"the robot stalls or falls directly to the ground"；存活时间均值会被活到结束的个体拉高 | 全文 |
| MoE-FT（2606.25965） | 双腿失效"often forcing the robot to rely on dragging motions while its body remains in contact with the ground"，并在双腿失效时关掉机身高度/姿态奖励 | 全文 |
| Hou 2024 | 普通策略在仿真里"有一定生存率"，但锁死腿频繁触地滑动，真机不可用 | 全文 |
| SG-CPG（arXiv 2609.25687，预印本） | 第一轮记为报告了保命行为，并明说只看存活会掩盖问题 | 第一轮读取，级别未记录 |
| TOLEBI（ICRA 2026） | 第一轮记为"蹲着走"；passive_survival 笔记记为"未提原地不动"。两者不完全矛盾（蹲走不是不动），引用前要核 | 全文 |
| REACH（「出处未核实，不得作为参考文献引用」） | 第一轮记为"跪着"，并说规则收紧会"大幅减少有用的训练数据" | **输入里没有链接和出处，需补查** |
| Reda 等 2020（MIG） | 存活奖励太大时"a character that balances but never steps forward"（非故障） | 全文 |
| SHOES（arXiv 2610.16457） | 保留塑形奖励会"collapses the policy into a 'stand-still / walk conservatively' local optimum"（非故障） | 全文 |

**作者事实：早终止和"难任务拿不到数据"**

- CaT（arXiv 2403.18765）：硬终止"might be overly conservative"；高维约束下一开始就违约会导致"terminates and the agent does not learn anything"；改成随违约量增大的随机终止。CaT 与执行器失效结合：没有查到（第二轮筛了 58 篇引用 CaT 的论文标题）。
- MetaMorph（ICLR 2022，arXiv 2203.11931，全文）第 4.3 节：站不稳的形态"will keep falling"，回合短、数据少，"rich gets richer"；按回合长度的倒数抽形态；不平衡时 10% 到 15% 的形态学不出来。这是"现象加解法"都对上的先例，但对象是形态，不是故障。
- MS-PPO：机身异常接触触发提前终止；如果某个种子 16 个环境都在首回合就终止，这个种子被剔除。

**作者事实：评测指标**

| 论文 | 成功怎么算 |
|---|---|
| UMC | 未摔 **且** 离起点超过 1 到 5 个半径单位；摔倒单列 |
| ReLimb | 存活且走出距离 |
| FT-WBC（arXiv 2606.24466） | 存活率、工作空间、速度误差分开报 |
| Adaptive Gait Timing | 存活时间与跟踪误差并列 |
| TOLEBI | 撑过 20 秒即成功（纯存活，反例） |
| MoE-FT | 只报累计回报 |
| 关节健康感知 | 只报回报 |
| CeIRL、Pain-inspired（「出处未核实，不得作为参考文献引用」） | 速度跟踪误差 |

专门论证"容错评测只看存活会掩盖丢失的行走能力"的论文：除 SG-CPG 的一句话外，没有查到。

**【我们的评价】** 保命现象和"存活不够"都已有人说过，不能作为创新点。能做的是把它和训练机制联系起来讲清楚原因。

### 2.5 多任务互相干扰与对策（方法大全）

**现象（作者事实）**：一个网络练多种情况时，难的情况被牺牲。

- ADAPT：直接用一个策略练全部故障，退化程度超过约 0.9 时"suffer a severe performance deterioration"（已复核）。
- AcL：称单阶段直接练多故障单网络"极难"。
- MoE-FT：称单一策略存在"representational interference"（表示互相干扰）。
- 第一轮记录有论文写"各关节失效的表现很不均衡"（第一轮主文档没有注明是哪篇，需补出处）。Random Joint Masking 原文称其方法"resolved the imbalanced performance issue"，但加了全部模块后，正常情况的误差从 0.1469 变差到 0.1699（已复核）。
- MoE-Loco（非故障）：两个任务的梯度方向余弦（衡量两个任务想把网络往哪推，负数表示互相拉扯）在普通网络里是 −0.132，用多专家后是 0.278（已复核）。
- TOPPO（非故障）：评价器（critic，估计"这个状态还能得多少分"的网络）的梯度大小在不同任务间相差 497 倍。

下面按"解法族"列。每族 2 到 3 篇代表作，完整清单见 [raw_round2_methods](raw_round2_methods_2026-12-09.md)。

#### 2.5.1 专项模型蒸馏成通用模型 / 老师引导

做法：先给每种情况练一个专项老师，再让一个学生模仿老师，或在强化学习里加一项"向老师靠拢"。

| 论文 | 状态 | 做了什么、显示了什么 | 代码 | 用于失效？ |
|---|---|---|---|---|
| ADAPT（2312.17606） | 已发表 DAI'23 | 12 个单关节老师 → Transformer 学生（离线模仿）；学生"closely matches the Teacher Policy"，只有热力图 | 有，github.com/WentDong/Adapt | 是 |
| Parkour in the Wild（2505.11164） | IJRR 2026（网络首发，卷期页未分配） | 9 个地形专家蒸馏后再用 RL 微调：只蒸馏时比专家低约 10.4%，微调后平均高 3.1%；直接 RL"failed to solve all terrains" | 没找到 | 否 |
| Barkour（2305.14654） | 预印本 | 通用 0.73 对专项 0.77；直接练的单一策略爬不上 A 字架、做不了跳远 | 没有 | 否 |
| Robot Parkour Learning（2309.05665） | CoRL 2023 | 蒸馏 86/80/100/73/100 对不蒸馏 0/0/73/0/100（对照是视觉策略，不完全公平） | 有 | 否 |
| AcL（2503.21401） | 预印本 | 每种故障一个老师，老师动作当"风格奖励"参考，不是直接复制输出；无数字 | 声称录用后公开 | 是 |
| TGRL（2307.03186） | ICML 2023 | 自动调"奖励 vs 模仿老师"的权重：Shadow Hand 成功率 73%，纯 RL 47%，师生 54%，老师 78% | 只有项目页 | 否 |

"PPO 加老师动作辅助损失"专门用于多情况足式控制的论文：没有查到。最近的是 Kickstarting 和 TGRL。

#### 2.5.2 改网络结构：多专家、条件调制、超网络

做法：网络里放多个"专家"子网络，由门控按情况选；或把故障信息用乘法方式注入网络。

| 论文 | 状态 | 做了什么、显示了什么 | 代码 | 用于失效？ |
|---|---|---|---|---|
| IIT MoE-FT（2606.25965） | 预印本 | 共享编码器 + 每类故障一个专家头，用并行训练的故障分类器硬选；"consistently outperform monolithic policies of comparable size"；小 MoE 与大 MLP 相当。只有图 | **有**，github.com/iit-DLSLab/fault-locomotion-isaaclab | 是 |
| MoE-Loco（2503.08564） | IROS 2025 | 混合任务成功率：MoE 0.879，参数相同的 MLP 0.571，RMA 0.000；但斜坡上 MLP 更好（0.988 对 0.956） | 没有 | 否 |
| Hypernetwork 固定翼（2604.03392） | 预印本 | 按执行器故障向量生成网络参数，对比"把故障拼进输入"的 MLP：方向舵颤振下最大位置误差平均 18.70 m 对 79.41 m | 没有 | 执行器故障，但是飞机 |
| DreamFLEX（2502.05817） | ICRA 2025 | 估计出的关节故障向量调制策略的隐变量 | 只有项目页 | 是 |

#### 2.5.3 优化层面：梯度手术、多评价器、按任务归一化

做法：不改网络，改"怎么把多个任务的梯度合起来"。

| 论文 | 状态 | 做了什么、显示了什么 | 代码 | 用于失效？ |
|---|---|---|---|---|
| PCGrad（2001.06782） | NeurIPS 2020 | 两个任务梯度冲突时，把冲突部分投影掉 | 有 | 否 |
| TOPPO（2605.11473） | NeurIPS 2026（已录用，论文集尚未上线） | 在 PPO 里加按任务的回报归一化、评价器 LayerNorm、梯度合并：MT50 上 90.9% 对普通多任务 PPO 78.5%；最差 10 个任务 56.5% 对 6.6% | 有，github.com/NAIVlab/TOPPO | 否 |
| GCR-PPO（2509.14816） | ICRA 2026 | 多头评价器 + 冲突处理：13 个 Isaac Lab 任务平均 +4.6%；**Go2 崎岖地形上 −1.37%** | 有，github.com/humphreymunn/GCR-PPO | 否 |
| Kurin 等（2201.04122） | NeurIPS 2022 | 反面证据：调好的简单求和损失与专门方法持平（MT10 持平，MT50 上 PCGrad 略高但不显著） | 有 | 否 |

#### 2.5.4 抽样与课程

做法：不再均匀抽情况，按学习进度、难度或失败率多抽某些情况；或从易到难（也可以从难到易）安排。

| 论文 | 状态 | 做了什么、显示了什么 | 代码 | 用于失效？ |
|---|---|---|---|---|
| LP-ACRL（2601.17428） | RA-L 2026 | 按学习进度在线抽地形和指令：1500 轮内 600 个任务 80% 成功，"大多数基线 3000 轮也达不到"（对照：均匀、ALP、PLR、手工） | 没有官方代码 | 否 |
| ACDR（2111.10005） | 预印本 | 对执行器失效系数做课程；均匀随机"performed worse than the baseline"；从难到易最好（只有图） | 没有 | 是（Ant 仿真） |
| Random Joint Masking（2403.00398） | ICRA 2024 | 关节遮挡 + 状态估计 + 渐进课程：总误差 0.5787 → 0.3662 → 0.2529 → 0.1951（已复核） | 没有 | 是 |
| TOLEBI（2602.05596） | ICRA 2026 | 关节状态模块 + 失效课程 + "易摔"奖励：锁死成功率 0.0832 → 0.5060 → 0.8127；健康情况 0.9893 → 0.9624 | 没有 | 是 |
| Fault-Aware 对抗（2011.08728） | CYBER 2021 | 交替挑当前最差的关节损伤来练：D'Claw 真机噪声测试 76.67% 对 SAC 10.00%；没有均匀抽样对照 | 没有 | 是 |
| MetaMorph（2203.11931） | ICLR 2022 | 按回合长度倒数抽形态（见 2.4） | — | 否 |

另外两条：足式故障论文里没有一篇按"每种故障组合的当前成功率"重分配抽样；按故障类别成功率加权在灵巧手上出现过（arXiv 2609.17404，6 种故障模式、单关节，混合故障成功率只从 90.55% 提到 91.26%）。HORIZON（arXiv 2606.05143，只读摘要）称在紧凑核心之外继续加域"can reduce robustness"，且离线专家蒸馏不能代替在线联合训练。

#### 2.5.5 利用结构

见 2.3。第二轮方法组的结论是：在同一失效测试上把结构、增强、图网络、Transformer 放在一起比的只有 MS-PPO 一篇（2.5.8）。

#### 2.5.6 不用一个固定策略，改为在线适应

| 论文 | 状态 | 做了什么、显示了什么 | 代码 | 用于失效？ |
|---|---|---|---|---|
| LocoFormer（2509.23745） | 见 2.2 | 没见过的机器人上归一化位移：0.96 对条件输入 0.78 对 GRU 0.37 对专家 0.99（已复核） | 无官方代码 | 是 |
| IT&E（1407.3501） | Nature 2015 | 预先算行为地图，损伤后用贝叶斯优化试几次，"in under two minutes"恢复 | 有（检索片段） | 是 |
| Nagabandi 等（1803.11347） | ICLR 2019 | 元学习动力学模型，在线适应；仿真断腿、真机小机器人少一条腿 | 只有项目页 | 是 |

#### 2.5.7 终止、奖励与约束设计

| 论文 | 状态 | 做了什么 | 用于失效？ |
|---|---|---|---|
| CaT（2403.18765） | IROS 2024 | 约束违反变成随机终止，只需对 PPO 做很小改动；Solo-12 真机 | 否 |
| TOLEBI | ICRA 2026 | "易摔"奖励，是查到的唯一一个专门针对失效的奖励设计 | 是 |
| Kim 等（2308.12517） | T-RO 2024 | 把"不希望的身体接触"等写成约束 | 否 |

#### 2.5.8 有没有人把各族放在一起比？

**没有**一篇在同一个执行器失效测试上比较全部族。现有的两两比较：

- MS-PPO（Go2 单关节零力矩，5 个种子，回报，已复核）：

  | 方法 | 髋 | 大腿 | 小腿 |
  |---|---|---|---|
  | PPO | 4.797±2.158 | 10.244±1.634 | 2.217±1.884 |
  | PPO + 镜像增强 | 7.913±2.150 | 11.869±1.741 | 2.907±2.428 |
  | MI-PPO（图网络） | 5.93±2.82 | 10.80±2.09 | 2.29±1.98 |
  | Body Transformer | 0.74 | 1.83 | 1.05 |
  | MS-PPO | 9.418±1.606 | 12.719±1.456 | 4.023±3.045 |

  小腿上 MS-PPO 比增强的优势在一个标准差以内。图网络加增强在部分种子上崩了。
- MoE-Loco：多专家 > MLP > RMA。IIT MoE-FT：失效下多专家胜，无失效时相当。
- ADAPT、Robot Parkour Learning、Barkour：蒸馏胜过直接练。
- 高阶结构：带失效训练时结构胜；只练健康时 MLP 胜；GCN 两种情况都差于 MLP。
- LocoFormer：上下文适应 > 条件输入 > GRU。
- ACDR：从难到易 > 均匀随机（且均匀随机比不随机还差）。
- 非足式多任务：TOPPO 胜普通 PPO；Kurin 显示简单求和 ≈ PCGrad；GCR-PPO 在 Go2 上略差。

**【我们的评价】** 每族都有成功例子，但证据分散在不同机器人和任务上，不能直接说哪族最好。蒸馏/老师引导在足式上证据最多；梯度手术在足式上证据最弱（GCR-PPO 在 Go2 上是负的）。

### 2.6 镜像增强不稳定：已知问题与修法

先解释：**镜像增强**是把一条采到的数据（左腿做了什么）左右翻转后当成另一条数据（右腿做了同样的事）一起训练。PPO 训练时要算"新策略和旧策略选这个动作的概率之比"（**重要性比值**）。翻转出来的数据不是旧策略真的采到的，这个比值该怎么算就成了问题。

**作者事实**

| 来源 | 说了什么问题 | 给的修法 |
|---|---|---|
| Mittal 等 2024（arXiv 2403.04359，ICRA 2024） | 策略不完全对称时，翻转动作的概率"can be arbitrarily small … leading to instabilities in the training"；"symmetry augmentation assumes that the rolled-out policy is sufficiently symmetric"；初始权重大时增强"struggles" | 比值分母用原样本的旧概率（式 6）；小权重初始化；可选加一个小的镜像损失 |
| Su 等 2024（arXiv 2403.17320，IROS 2024） | 增强样本"creates an off-policy scenario"（相当于用别的策略采的数据） | 初始化成零均值小方差；更推荐硬等变网络（结构上保证对称），后者"more stable"；开门任务成功率方差 ±23.16 对增强 ±32.56 |
| Abdolhosseini 等 2019（MIG） | 翻转数据"not strictly on-policy … could be problematic when used with methods such as PPO"，但"not necessarily a critical issue in practice"；"enforcing symmetry constraints can in fact sometimes be harmful"；不加课程的镜像损失在人形上反而有害 | 更推荐镜像损失或相位约束，而不是复制翻转数据 |
| rsl_rl `extensions/symmetry.py`（主编逐字核过） | 翻转样本直接复用原样本的旧对数概率、价值、优势和回报，没有任何稳定性保护 | （实现的就是 Mittal 式 6） |
| DrAC（arXiv 2006.12862，图像增强，非对称） | 两种比值写法都"incorrect"；不加约束"can lead to drastically worse performance than vanilla RL" | PPO 只用真实样本；增强样本只进正则损失 |
| ESP（arXiv 2307.16186，ECAI 2023，多智能体） | Mittal 那种比值"can result in an arbitrarily large ratio"，"severely unstable" | 用对称一致性损失代替增强 |
| Hakoda 等（Frontiers in Robotics and AI 2026，已正式发表） | 增强"suffer[s] from substantial performance drops on specific tasks"，不保证对非对称样本稳定 | 两侧共用基础策略 + 按完整对称策略算的耦合比值 |

**资料之间的冲突**：Mittal 和 rsl_rl 用原样本旧概率作分母；ESP 和 DrAC 说这样会无界或不正确。没有一篇把两种写法正面比较过。另外，Mittal、Su、Abdolhosseini 的原文引句是子代理从 PDF 转文本抄的，有乱码行，主编没有复核；Mittal 和 Su 的表格数字来自 HTML 摘要。

**【我们的评价】** 我们用的 rsl_rl 内置对称工具属于 Mittal 一派。如果训练中看到不稳，这是已知问题，可以直接引用上面几篇，并按其修法逐一试。

## 3. 最接近的工作对比（按与我们的距离）

| 论文 | 状态 | 机器人 | 失效 | 同时几个 | 测没练过的 | 结构/对称 | 专项老师 | 指标 | 真机 | 代码 |
|---|---|---|---|---|---|---|---|---|---|---|
| ReLimb（2612.08960） | 预印本 | 轮足，16 电机 | 按腿四级损伤，软瘫/断电 | 一到两条腿 | 只练左侧，测右侧 | 左右镜像输出平均 | 一个特权老师，引导权重递减 | 存活且走出距离 | 有，22 次 | 只有项目页 |
| 高阶结构（2610.10934） | 预印本 | Go1 | 减弱或零力矩 | 恰好 2 个 | 44 练 / 22 留出 | 三层结构消息传递 | 无 | 回报、存活、速度误差 | 无 | 说法不一（见第 5 节） |
| IIT MoE-FT（2606.25965） | 预印本 | Go2 | 按腿 | 最多两条腿 | 未说明 | 左右对称合并类别 | 每类一个专家头（非蒸馏） | 只有回报 | 定性 | 有，含训练好的模型 |
| AcL（2503.21401） | 预印本 | Go2 | 零力矩 | 最多 4 个，限一到两条腿，11 种 | 声称但没留出 | 无（对称写在未来工作） | 每类一个老师 | 无明确标准 | 有 | 声称录用后公开 |
| CeIRL（CoRL 2025） | 已发表 | 四足、六足 | 零力矩、锁死 | 真机 2 个，仿真 3 个，任意 | 零力矩练、锁死测 | 无 | 无 | 速度误差 | 有（六足） | 只有补充材料 |
| 关节健康感知（2610.41348） | 预印本 | Go2 等 | 衰减，含 0（0 的含义待核，见第 8 节） | 1 到 8 个任意 | 没有划分 | 无 | 无 | 只有回报 | 无 | 没提 |
| ARER-MetaRL（PLoS One 2026） | 已发表 | 12 关节四足 | 锁死 | 练 0 到 3，测到 6 | 4 到 6 个没练 | 无 | 无 | 跟随得分 | 无 | 无 |
| UMC（2502.03035） | 预印本 | A1 等 | 受限、减力 | 练 2 到 4，测 4 到 5 | 随机组合 | 每关节一个词元 | 无 | 走出距离 + 摔倒率 | 无 | 说法不一 |
| ADAPT（2312.17606） | 已发表 | A1 | 衰减到零 | 练 1，测 2、3、12 | 是 | 无 | 12 个单关节老师 | 回报、存活时间 | 有 | 有 |
| MS-PPO（2512.00727） | 预印本 | Go2 | 零力矩 | 1 | 否 | 严格左右对称图网络 | 无 | 回报 | 有，定性 | "即将公开" |
| Hou 2024（2402.08996） | ICRA 2024 | SOLO8 | 断电、锁死 | 同腿 2 个 | 未说明 | 对称反射初始化 | 三个任务策略并行 | 生存率、触地时间 | 有（零样本） | 无 |
| Rapid Embodiment（2608.01506） | 预印本 | Go2 | 活动范围收窄到锁住 + 负载 | 真机一条腿 3 个 | 负载插值；组合未说明 | 每关节词元 | 无（通用基座 + 适应模块） | 归一化分数、成功率 | 有 | 没找到 |
| Argus（2605.29254） | Science Robotics 2026 | 球形，20 条直线腿 | 整腿失效 | 仿真 2、4；真机 1 到 3 | 未说明 | 硬件对称 | 无 | 保留速度 | 有 | 只有项目页 |
| LocoFormer（2509.23745） | CoRL 2025 | 含 Go2-W | 锁关节、锁轮子，未训练 | 一到两条腿 | 全部没练过 | 无 | 无 | 定性 | 有 | 无官方代码 |
| MASQ（2408.13759） | 预印本（ICML 2025 的说法不成立） | Go2 | 无 | — | — | 四腿共用 actor | — | — | 有 | 没找到 |

## 4. 我们的工作里，哪些已有人做、哪些没查到

**已有人做，不能作为创新点**（第二轮后不变，并有补充）：

1. 多个任意关节同时失效这个问题本身。第二轮补充：真机上也已有 2 到 3 个的例子（CeIRL、Rapid Embodiment、Argus）。
2. 机器人停着不动保命，以及只看存活不够。
3. 通用模型牺牲难情况这个现象，以及 7 族常见对策（蒸馏、多专家、梯度手术、抽样课程、结构、在线适应、终止/奖励设计）。
4. 用结构或对称帮助应对失效、并测没练过的组合。
5. 头着地扣分（只是修正遗漏）。
6. （第二轮新增）在小空间里枚举全部损伤类并逐类报告（DA-PPO，最多 2 处）。
7. （第二轮新增）镜像增强在 PPO 里不稳及其修法。

**第一轮"没有查到重复"的条目，第二轮逐条复查**（"我们的"内容是我们自己的研究设想或已有结果，不是文献事实）：

| # | 条目 | 第二轮怎么查的 | 结论 |
|---|---|---|---|
| 1 | **表现随"练的失效种类数量"的变化**，以及对称共享怎样改变这条曲线（我们已有 8 / 64 / 全部三个点，共享只有 64 和全部） | 方法组 7 族和新近组 16 篇都没有这种曲线 | **不变，仍没查到**。要引用的近邻：Embodiment Scaling Laws（练的形态数 5% 到 100%，约 100 个后饱和，非故障）；HORIZON（摘要称加域太多会降低鲁棒，非故障，只读摘要）；高阶结构的固定 44/22 划分 |
| 2 | **结构起作用的前提**：练了失效，但难的情况学成保命姿势时，共享没有东西可传；补上后才有效 | 对称组专门查了"结构/对称什么时候不起作用" | **不变，仍没查到这个说法**。但第二轮多了几句相关的话要引用并讲清区别：Mittal"增强假设策略已足够对称"、Abdolhosseini"强加对称有时有害"、高阶结构"只练健康时结构帮不上"。它们讲的是对称本身或没练失效，不是"难情况学不出来时结构无从传递" |
| 3 | **前后腿部分共用**（按对称程度决定共享多少） | 对称组和新近组 | **不变，仍没查到**。MS-PPO 写"近似对称尚未探索"；ReLimb 只用左右；Hakoda 的"两侧共用基础策略"仍是左右 |
| 4 | **轮足上任意电机组合失效**（16 个执行器含轮子），以及**多电机失效下与每个组合的专项模型逐一对比** | 新近组专查轮足故障、引用链查 ReLimb（0 引用） | **不变，仍没查到**。专项对通用的比较在非故障领域很多（Barkour 0.73 对 0.77 等），故障领域只有 ADAPT（单关节）和 IIT MoE（4 个工况、专家在网络内部） |
| 5 | **3 个以上任意电机零力矩的真机演示** | 新近组 | **有变化，措辞要收窄**。Argus 真机随机失效 1 到 3 条腿（球形机器人，每条腿一个直线电机，失效方式未写明是否零力矩，腿数未经主编核实）；Rapid Embodiment 真机一条腿 3 个关节锁住（固定一条腿、锁住而非零力矩）；CeIRL 真机 2 个零力矩。建议写成"在 16 执行器轮足机器人上、任意挑选 3 个以上电机同时零力矩的真机演示"，并引用这三篇说明区别。AcL 最多 4 个零力矩是否上了真机：输入里没有写清，需核 |
| 6 | **专项老师引导 + 权重共享/对称策略，用于失效** | 方法组 4 个子代理专门查（蒸馏、结构、对称、适应各一） | **新核查，没查到**。最近的：ADAPT、AcL（老师 → 无结构学生；AcL 把对称写成未来工作）；IIT MoE（对称只用来合并类别，无蒸馏）；MS-PPO（对称，无老师，主编确认）；Hou（对称初始化，无蒸馏）。**注意**：第二轮子代理漏了 ReLimb——它有一个特权老师（不是按失效种类的专项老师）加左右镜像输出平均（不是跨腿共享权重），写论文时必须作为最接近的一篇讲清区别。CAPABLE（2610.11971）被方法组记为"跨执行器共享模块"，但只是检索片段，且新近组和 coverage 笔记都确认它是 Franka 机械臂 |

**【我们的评价】** 单看每一条都不算大。合起来能撑一篇论文的条件是：第 1、3 条做扎实，第 5 条做出来；第 6 条如果实验成立，可以作为方法部分。方法新意中等。本科毕设足够；RA-L 有风险，IROS 更现实（这是第一轮的判断，第二轮没有改变它）。

## 5. 公开代码

| 工作 | 有训练代码吗 | 仿真平台 | 机器人 | 备注 |
|---|---|---|---|---|
| ADAPT | 有（MIT 许可），github.com/WentDong/Adapt | Isaac Gym 旧版 | A1 | 单关节力矩衰减；需要动作捕捉数据 |
| IIT 多专家容错 | 有，且有训练好的模型，github.com/iit-DLSLab/fault-locomotion-isaaclab | Isaac Lab | Go2 等 | 仓库有 34 种失效（单关节、关节对、整腿、两腿）；12 关节布局写死在多处；自带左右镜像增强。【注意】论文只用了 4 个工况 |
| 高阶结构 | 【说法不一】第一轮代码核查：原仓库依赖一个私有库，另一个扩展仓库可用；structure_sharing 笔记与第二轮方法组：论文没提代码 | MuJoCo MJX | Go1、Go2 等 | 关系图按 12 关节定义 |
| ReLimb | **没有**，只有项目页和网页演示 | — | 轮足 16 电机 | 只能照论文重做 |
| MS-PPO | **没有**，写着"即将公开"，仓库 404 | — | — | |
| MASQ | 没找到 | — | — | |
| UMC | 【说法不一】第一轮代码核查：有一个仓库，是否官方未确认；第一轮对比表：作者承诺公开，未见 | Isaac Gym 旧版 | A1 等 | |
| AcL | 仓库 github.com/ACT-legmotion/ACL-ActionLearner 写"录用后公开"，第二轮没有打开 | — | Go2 | |
| CeIRL | PMLR 页面没有；OpenReview 有补充材料 | Isaac Gym、MuJoCo | 四足、六足 | |
| HAFT（ICLR 2027 投稿；「出处未核实，不得作为参考文献引用」） | 匿名仓库 anonymous.4open.science/r/HAFT--1B35 | — | 四足 | 未打开 |
| 对称工具（Mittal） | **有，内置于 rsl_rl**：`extensions/symmetry.py`，Isaac Lab 配置 `RslRlSymmetryCfg`，选项 `use_data_augmentation`、`use_mirror_loss` | Isaac Lab | — | 最标准的现成对称做法，应作为四腿共用的对照；问题见 2.6 |
| SymmetricRL（Abdolhosseini） | github.com/UBCMOCCA/SymmetricRL（检索片段，未打开） | — | — | |
| MS-HGNN | github.com/lunarlab-gatech/MorphSym-HGNN | — | A1 | 监督学习，非控制 |
| Robot Parkour Learning | github.com/ZiwenZhuang/parkour | Isaac Gym | A1 | 蒸馏流程参考 |
| TOPPO | github.com/NAIVlab/TOPPO | — | — | 多任务 PPO 修法 |
| GCR-PPO | github.com/humphreymunn/GCR-PPO | Isaac Lab | — | Go2 上略差 |
| PCGrad | github.com/tianheyu927/PCGrad | — | — | |
| ALP-GMM | github.com/flowersteam/teachDeepRL | — | — | 课程抽样 |
| ACCEL / Robust PLR | github.com/facebookresearch/dcd（检索片段） | — | — | |
| legged_gym | github.com/leggedrobotics/legged_gym | Isaac Gym | ANYmal 等 | 地形课程 |
| IT&E | github.com/resibots/ITE（检索片段） | — | 六足 | |
| LP-ACRL、LocoFormer、MoE-Loco、Barkour、Parkour in the Wild、X-Loco、UniLegs、TOLEBI、Random Joint Masking | 没找到官方代码 | — | — | |

## 6. 应当作为基线或必须引用的

- 基线：ADAPT（有代码）、IIT 多专家（有代码）、rsl_rl 对称工具、MS-PPO（代码未公开）、高阶结构那篇（代码说法不一）、ReLimb 的做法（照论文重做）、普通通用模型、专项模型。
- 必须引用并讲清区别：
  - 多关节：UMC、关节健康感知、ARER-MetaRL、CeIRL、AcL；
  - 真机多执行器：Argus、Rapid Embodiment Adaptation；
  - 轮足：ReLimb、LocoFormer；
  - 保命与指标：SG-CPG、ADAPT、ACDR、REACH（「出处未核实，不得作为参考文献引用」，待补出处）、MoE-FT、UMC；
  - 结构：MASQ、MS-PPO、高阶结构、Hou 2024；
  - 训练规则与抽样：CaT、MetaMorph、LP-ACRL、TOPPO；
  - 镜像增强：Mittal、Su、Abdolhosseini。

## 7. 给学生账号的补查清单

**第一轮留下的**

- IEEE Xplore 全文：FT-Net（RA-L 2023）、FT-CPG（RA-L 2025）、六足多腿失效元学习（IEEE CIS-RAM 2024，文档 10673134）、T-ASE 电机卡死元学习（2025 卷）。
- 谷歌学术：对 ReLimb、UMC、ADAPT、MS-PPO、Saving the Limping 各看一遍"被引用"。
- 知网：`四足机器人 容错 强化学习`、`轮足 机器人 故障`、`关节故障 对称 强化学习`。
- arXiv cs.RO 2026 年 11、12 月：`fault`、`failure`、`damage`、`degradation`。

**第二轮新增**

- 知网、万方、百度学术：第二轮都打不开，中文实际没查。另找《装备制造技术》2025 年第 3 期那篇 TD3 四足关节故障步态（「出处未核实，不得作为参考文献引用」；cbpt.cnki 页面被验证码挡住）。
- SSRN：N11"Active Self-Diagnosis and Diagnosis-Gated Heterogeneous Recovery"（doi 10.2139/ssrn.7345456），只看到标题，要看它是否用了多个恢复模块。
- Springer / IEEE 全文：第二轮 N5 到 N13 全部只读了摘要，重点看 N5（CAI 2024，师生，真机零样本）和 N7（ICIRA 2024）的失效个数与指标。
- OpenReview 论坛页：Pain-inspired（「出处未核实，不得作为参考文献引用」）、HAFT（「出处未核实，不得作为参考文献引用」）的正文和审稿意见。
- Argus 剩余约四成正文：核实"真机 1 到 3 条腿""失效是否等于不出力"。
- Rapid Embodiment Adaptation 项目页：核实关节范围是"完全锁住"还是"缩到 0.3"。
- AcL：核实 4 个零力矩的情况是否上了真机；"11 种"与"每腿 6 种"哪个对。
- REACH（「出处未核实，不得作为参考文献引用」）：找到出处和链接。
- CAPABLE（2610.11971）：确认是机械臂，从"结构共享"讨论里去掉或注明。
- 会议出处待核：LocoFormer（CoRL 2025，已核实）、Random Joint Masking（ICRA 2024，已核实）、MASQ（预印本，ICML 2025 的说法不成立，已核实）、DreamFLEX（ICRA 2025，已核实）；Distral、PLR 等核实表未覆盖，仍待核。
- 引用链：ReLimb、高阶结构、关节健康感知目前 0 引用，3 到 6 个月后重查。
- 第二轮方法组没有跑的检索：`data augmentation policy gradient off-policy correction`、`equivariant vs augmentation PPO legged`；超网络用于形态、Lagrangian PPO 用于行走也没有单独查。

## 8. 资料之间不一致或存疑的地方

1. 高阶结构的代码：第一轮代码核查说"原仓库依赖私有库，另一扩展仓库可用"；structure_sharing 笔记说"没提"；第二轮方法组说"none"。
2. UMC 的代码：第一轮代码核查说"有一个仓库，是否官方未确认"；第一轮对比表写"承诺未见"。
3. 关节健康感知：第一轮写"衰减到零"；仓库里另一份笔记（multifault_prior_art，非本次输入）说 Go2 上健康值 0 是拉回默认位，不是零力矩。
4. AcL："11 种"与"每腿 6 种"原文自相矛盾。
5. ACDR：passive_survival 笔记和第二轮说读了全文；step_starvation 笔记说 PDF 解析失败、只读到摘要。
6. MS-PPO：第一轮表和第二轮记指标为"回报"；passive_survival 笔记记为"跟踪误差"。版本记为 v2（structure 笔记）和 v3（第二轮）。
7. LocoFormer 出处：passive_survival 笔记写 CoRL 2025（PMLR 305）；第二轮写 arXiv 页面没有写出处，未核实。核实表 B4 已确认：CoRL 2025，PMLR 305: 532-546。
8. MASQ 出处：第二轮写预印本 2024；仓库里另一份笔记（guidance_and_leg_encoding_facts，非本次输入）写 ICML 2025。核实表：PMLR 267（ICML 2025）目录里没有这篇，ICML 2025 的说法不成立，按预印本引用。
9. TOLEBI：第一轮写"蹲着走"；passive_survival 笔记写"未提原地不动"。
10. Rapid Embodiment Adaptation：摘要"fully locked leg"对项目页"缩到 0.3"。
11. 高阶结构的状态：structure 笔记说只读到全文前四成；第二轮标为读了全文。几个数字（22.40 对 19.98、16.89 对 15.59、存活 0.94 对 0.88）来自不同读取，引用前统一对 PDF。
12. 第二轮方法组漏了 ReLimb 的"老师引导 + 镜像平均"（见第 4 节第 6 条）。
13. CAPABLE：方法组把它当成跨执行器共享模块（只有片段）；新近组和 coverage 笔记确认是 Franka 机械臂、单关节，已排除。
14. IIT MoE：论文只用 4 个工况；代码仓库里有 34 种失效。两者不矛盾，但引用时不能说"论文做了 34 种"。
15. HORIZON（离线蒸馏不能代替在线联合训练）与 ADAPT、Parkour 系列（蒸馏胜过直接练）结论方向相反；HORIZON 只读了摘要。
16. 镜像增强的比值分母：Mittal / rsl_rl 与 ESP / DrAC 相反（2.6 节）。
17. REACH（「出处未核实，不得作为参考文献引用」）在输入里没有任何链接或出处。

## 9. 参考文献

阅读级别：**全文**＝读了全文或 HTML 全文（部分全文另注）；**摘要**＝只读摘要页；**仅标题**＝只看到标题或检索片段。"状态"区分已发表/录用、投稿中和预印本；"未核"表示出处只来自检索结果或常见引用，论文页面上没看到。

题目、状态、DOI 已于 2026-12-09 对照 [verified_references_2026-12-09.CN.md](verified_references_2026-12-09.CN.md) 更正；"核实表"列给出该条在核实表中的位置（A 期刊、B 会议、C 只有预印本、D 核不到或有问题；编号同核实表）。核实表没有 DOI 的条目 DOI 列写"—"。标"出处未核实，不得作为参考文献引用"的条目只保留提及，不得写进开题报告的参考文献。

### 9.1 执行器失效下的足式 / 轮足行走

| 简称 | 题目（核实后） | 状态 | DOI | 链接 | 阅读级别 | 核实表 |
|---|---|---|---|---|---|---|
| ReLimb | ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot | 预印本 2026-12 | — | https://arxiv.org/abs/2612.08960 | 全文（HTML v1） | C |
| LocoFormer | LocoFormer: Generalist Locomotion via Long-context Adaptation | CoRL 2025（PMLR 305，532-546） | — | https://arxiv.org/abs/2509.23745 | 全文（已复核） | B4 |
| ADAPT | Adaptive Control Strategy for Quadruped Robots in Actuator Degradation Scenarios（正式版和 arXiv 版题目都没有"ADAPT:"前缀） | DAI '23 已发表（ACM，1-13） | 10.1145/3627676.3627686 | https://arxiv.org/abs/2312.17606 | 全文（已复核） | B27 |
| AcL | AcL: Action Learner for Fault-Tolerant Quadruped Locomotion Control | 预印本 | — | https://arxiv.org/abs/2503.21401 | 全文 | C |
| Saving the Limping | Saving the Limping: Fault-tolerant Quadruped Locomotion via Reinforcement Learning | 预印本（arXiv 备注写 submitted to RA-L，没有录用记录，不得写成 RA-L） | — | https://arxiv.org/abs/2210.00474 | 全文 | C；D |
| UMC | UMC: Unified Resilient Controller for Legged Robots with Joint Malfunctions（原记题目 "A Unified Approach for Resilient Control … Masked Malfunction Training" 查不到，按 arXiv 现题目） | 预印本 | — | https://arxiv.org/abs/2502.03035 | 全文 | C；D |
| 关节健康感知 | Joint-Health-Aware Reinforcement Learning for Robust Robot Control Under Actuator Degradation | 预印本 2026-10 | — | https://arxiv.org/abs/2610.41348 | 第一轮读取，级别未逐篇记录 | C |
| ARER-MetaRL | Meta reinforcement learning for robust quadruped locomotion under joint failures | PLoS One 2026 已发表（21(10): e0361099） | 10.1371/journal.pone.0361099 | https://doi.org/10.1371/journal.pone.0361099 | 第一轮读取，级别未逐篇记录 | A14 |
| 高阶结构 | Higher-Order Morphology Priors for Quadruped Reinforcement Learning Under Actuator Degradation（Hodge） | 预印本 2026-10（arXiv 备注：已录用 IROS Workshop BLPC 2026，研讨会不算正式论文集） | — | https://arxiv.org/abs/2610.10934 | 全文（structure 笔记称只读到前四成） | C |
| MS-PPO | Beyond Topology: A Morphological Symmetry Graph Representation for Locomotion Policy Learning | 预印本 | — | https://arxiv.org/abs/2512.00727 | 全文（已复核） | C |
| IIT MoE-FT | Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | 预印本 2026-06 | — | https://arxiv.org/abs/2606.25965 | 全文（已复核） | C |
| FT-WBC | FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation | 预印本 2026-06 | — | https://arxiv.org/abs/2606.24466 | 全文 | C |
| Adaptive Gait Timing | Learning Fault-Tolerant Locomotion with Adaptive Gait Timing | IROS 2026（1037-1044） | 10.1109/IROS61738.2026.11777386 | https://arxiv.org/abs/2608.07328 | 全文 | B32 |
| Hou 2024 | Multi-Task Learning of Active Fault-Tolerant Controller for Leg Failures in Quadruped robots | ICRA 2024（9758-9764；主编确认 arXiv 备注） | 10.1109/ICRA57147.2024.10610151 | https://arxiv.org/abs/2402.08996 | 全文 | B28 |
| Random Joint Masking | Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking | ICRA 2024（9751-9757） | 10.1109/ICRA57147.2024.10610088 | https://arxiv.org/abs/2403.00398 | 全文（已复核） | B29 |
| ACDR | Reinforcement Learning with Adaptive Curriculum Dynamics Randomization for Fault-Tolerant Robot Control | 预印本（arXiv 备注 submitted to the IEEE，没有找到正式版） | — | https://arxiv.org/abs/2111.10005 | 全文（说法不一，见第 8 节） | C |
| TOLEBI | TOLEBI: Learning Fault-Tolerant Bipedal Locomotion via Online Status Estimation and Fallibility Rewards | ICRA 2026（15924-15931） | 10.1109/ICRA57385.2026.11696600 | https://arxiv.org/abs/2602.05596 | 全文 | B31 |
| DreamFLEX | DreamFLEX: Learning Fault-Aware Quadrupedal Locomotion Controller for Anomaly Situation in Rough Terrains | ICRA 2025（16001-16007；正式版 7 位作者，arXiv 版 6 位，以正式版为准） | 10.1109/ICRA55743.2025.11127805 | https://arxiv.org/abs/2502.05817 | 全文（passive 笔记） | B30；D |
| SG-CPG | SG-CPG: Severity-Gated Central Pattern Generators for Adaptive Quadruped Locomotion under Continuous Actuator Degradation（Kosta, Roy） | 预印本 | — | https://arxiv.org/abs/2609.25687 （链接取自仓库笔记 novelty_check_shared_leg） | 第一轮读取，级别未逐篇记录 | C |
| REACH | — | 出处未核实，不得作为参考文献引用 | — | **输入里没有链接** | 第一轮读取，需补查 | D |
| Fault-Aware 对抗 | Fault-Aware Robust Control via Adversarial Reinforcement Learning | CYBER 2021 已正式发表（109-115；原记预印本 2020） | 10.1109/CYBER53097.2021.9588329 | https://arxiv.org/abs/2011.08728 | 全文 | B34 |
| DA-PPO | Deep Reinforcement Learning for Single-Shot Diagnosis and Adaptation in Damaged Robots | CoDS-COMAD 2020 已正式发表（ACM，82-89；原记预印本 2019） | 10.1145/3371158.3371168 | https://arxiv.org/abs/1910.01240 | 全文（PDF） | B35 |
| SGMA | Symmetry-Guided Memory Augmentation for Efficient Locomotion Learning | 预印本 | — | https://arxiv.org/abs/2502.01521 | 摘要 | C |
| DEMOS | Decentralized Motor Skill Learning for Complex Robotic Systems（DEMOS） | RA-L 2023 已正式发表（8(9): 5791-5798；原记预印本） | 10.1109/LRA.2023.3301274 | https://arxiv.org/abs/2306.17411 | 摘要 | A17 |
| CeIRL（N1） | Contrastive Forward Prediction Reinforcement Learning for Adaptive Fault-Tolerant Legged Robots | CoRL 2025 已发表（PMLR 305，3285-3303） | — | https://proceedings.mlr.press/v305/fu25b.html | 全文（主编确认页面） | B5 |
| Pain-inspired（N2） | Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL（题目、作者均未核实） | 出处未核实，不得作为参考文献引用（原记 CoRL 2026 海报，未核实） | — | https://openreview.net/forum?id=JwpvRd730L | 摘要 | D |
| HAFT（N3） | HAFT: History-Aware Flow Policy for Torque-Degraded Quadrupedal Locomotion（题目未核实） | 出处未核实，不得作为参考文献引用（ICLR 2027 投稿中，本身也不是正式发表） | — | https://openreview.net/forum?id=0v4s00VQIr | 摘要 | D |
| Rapid Embodiment（N4） | Rapid Embodiment Adaptation for Quadrupedal Locomotion | 预印本 2026-08 | — | https://arxiv.org/abs/2608.01506 | 全文（主编确认摘要） | C |
| N5 | Towards Fault-tolerant Quadruped Locomotion with Reinforcement Learning | IEEE CAI 2024 已发表（1438-1441；作者与 Saving the Limping 有重叠，是否同一工作未核实） | 10.1109/CAI59869.2024.00257 | https://doi.org/10.1109/cai59869.2024.00257 | 摘要 | B36 |
| N6 | Meta Reinforcement Learning of Locomotion Policy for Quadruped Robots With Motor Stuck | IEEE T-ASE 2025 已发表（卷 22，5551-5565；2024 是网络首发年份） | 10.1109/TASE.2024.3424328 | https://doi.org/10.1109/TASE.2024.3424328 | 摘要 | A13 |
| N7 | Learning Fault-Tolerant Quadruped Locomotion with Unknown Motor Failure Using Reliability Reward | ICIRA 2024 已发表（LNCS，129-143，出版年 2025；LNCS 卷号未核实） | 10.1007/978-981-96-0783-9_10 | https://doi.org/10.1007/978-981-96-0783-9_10 | 摘要 | B40 |
| N8 | Learning a unified fault-tolerant gait policy for quadruped robots under single-joint sudden free-swinging failures | Artificial Life and Robotics 2026 已发表（31(2): 405-417） | 10.1007/s10015-025-01110-5 | https://doi.org/10.1007/s10015-025-01110-5 | 摘要 | A15 |
| N9 | Learning Latent Prior for Rapid Adaptation of Legged Robots to Unexpected Amputation | 论文集书名 Pattern Recognition and Computer Vision（LNCS，78-92，2025）；具体会议未核实（原记 ACPR 2025，不要写会议缩写；LNCS 卷号未核实） | 10.1007/978-981-95-4398-4_6 | https://doi.org/10.1007/978-981-95-4398-4_6 | 摘要 | B41；D |
| N10 | Efficient and Progressive Multi-Task Reinforcement Learning for Fault-Tolerant Hexapod Locomotion（原记题目 "PMTRL-CPG: …" 与正式题目不符） | IEEE ICIA 2025 已发表（319-324） | 10.1109/ICIA64617.2025.11277920 | https://doi.org/10.1109/ICIA64617.2025.11277920 | 摘要 | B39；D |
| N11 | Active Self-Diagnosis and Diagnosis-Gated Heterogeneous Recovery for Quadruped Locomotion under Actuator Faults | SSRN 预印本 2026（Crossref 类型 posted-content） | 10.2139/ssrn.7345456 | https://doi.org/10.2139/ssrn.7345456 | 仅标题 | C |
| N12 | A Residual Meta-Reinforcement Learning Method for Training Fault-Tolerant Policies for Quadruped Robots | IEEE ICUS 2023 已发表（919-924） | 10.1109/ICUS58632.2023.10318421 | https://doi.org/10.1109/ICUS58632.2023.10318421 | 摘要 | B37 |
| N13 | Fault-tolerant control of a mole cricket-inspired quadruped robot with functional arms under single-leg loss | Advanced Bionics 2026 已发表（2(1): 33-46） | 10.1016/j.abs.2026.02.001 | https://doi.org/10.1016/j.abs.2026.02.001 | 摘要 | A16 |
| Argus（N14） | Extreme dynamic symmetry enables omnidirectional and multifunctional robots | Science Robotics 2026 已发表（11(114): eaec1725） | 10.1126/scirobotics.aec1725 | https://arxiv.org/abs/2605.29254 | 部分全文（约六成） | A6 |
| Plastic NN（N15） | Bio-Inspired Plastic Neural Networks for Zero-Shot Out-of-Distribution Generalization in Complex Animal-Inspired Robots | IROS 2025 已正式发表（13384-13391；原记预印本） | 10.1109/IROS60139.2025.11247433 | https://arxiv.org/abs/2503.12406 | 全文 | B33 |
| Persistent Profile-Guided（N16） | Persistent Profile-Guided Reset-Free Recovery Improves Final Gait Selection after Irreversible Leg Damage | 预印本 2026-10 | — | https://arxiv.org/abs/2610.20838 | 全文 | C |
| FT-Net | FT-Net: Learning Failure Recovery and Fault-Tolerant Locomotion for Quadruped Robots | RA-L 2023 已发表（8(12): 8414-8421） | 10.1109/LRA.2023.3329766 | https://doi.org/10.1109/LRA.2023.3329766 （链接取自仓库笔记 fault_tolerance_check） | 打不开全文；仅标题 | A10 |
| FT-CPG | FT-CPG: Learning Central Pattern Generators for Fault-Tolerant Quadruped Locomotion Under Multi-Joint Failures | RA-L 2025 已发表（10(7): 6936-6943） | 10.1109/LRA.2025.3572772（按题名检索得到；与下列 Xplore 文档号的对应关系未核实） | IEEE Xplore 文档 11012730（取自仓库笔记 fault_tolerance_base） | 摘要（二手） | A11；D |
| 六足多腿元学习 | Meta-Reinforcement Learning of Hierarchical Fault-Tolerant Controller for Multiple Leg Failures in Hexapod robots | IEEE CIS-RAM 2024 已发表（297-302；原记"IEEE（出处未核）"） | 10.1109/CIS-RAM61939.2024.10673134 | IEEE Xplore 文档 10673134 | 仅标题（检索片段） | B38 |
| Liu RA-L 2025 | Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures（原记缩写 "FTC"） | RA-L 2025 已发表（10(10): 10234-10241） | 10.1109/LRA.2025.3598620 | https://doi.org/10.1109/LRA.2025.3598620 | 摘要（子代理）；主编只见题录 | A12 |
| 装备制造技术 2025 | TD3 四足关节故障容错步态（题目、作者、出处均未核实） | 出处未核实，不得作为参考文献引用 | — | https://gxjx.cbpt.cnki.net/WKI/WebPublication/wkTextContent.aspx?colType=4&yt=2025&st=03 | 未读（验证码） | D |

第二轮 B 的其他边缘论文（2603.07775、2602.07227、2611.27939、2611.27061、2412.18781、TIE 2025、Sci. Reports 2026、八足进化步态、Robotica 2026、Carleton 学位论文）正文没有用到，链接和阅读级别见 [raw_round2_recency](raw_round2_recency_2026-12-09.md) 第 2 节。核实表未覆盖这些条目。

### 9.2 机械臂 / 飞行器上的执行器故障（对照）

| 简称 | 状态 | DOI | 链接 | 阅读级别 | 核实表 |
|---|---|---|---|---|---|
| CAPABLE（Franka 关节卡死） | 预印本 2026-10 | — | https://arxiv.org/abs/2610.11971 | 全文（coverage 笔记）；方法组只见片段 | C；D（核实表：是机械臂，与主题无关，不引用） |
| Residual Fault Adaptation（LEAP 灵巧手） | 预印本 2026-09 | — | https://arxiv.org/abs/2609.17404 | 全文 | C |
| Hypernetwork 固定翼执行器故障 | 预印本 2026 | — | https://arxiv.org/abs/2604.03392 | 全文 | C |

### 9.3 一个模型覆盖多种情况的方法

| 简称 | 状态 | DOI | 链接 | 阅读级别 | 核实表 |
|---|---|---|---|---|---|
| Kickstarting（Kickstarting Deep Reinforcement Learning） | 预印本 2018 | — | https://arxiv.org/abs/1803.03835 | 摘要 | C |
| TGRL（TGRL: An Algorithm for Teacher Guided Reinforcement Learning） | ICML 2023（PMLR 202，31077-31093） | — | https://arxiv.org/abs/2307.03186 | 全文 | B10 |
| Barkour（Barkour: Benchmarking Animal-level Agility with Quadruped Robots） | 预印本 2023 | — | https://arxiv.org/abs/2305.14654 | 全文 | C |
| Robot Parkour Learning | CoRL 2023（PMLR 229，73-92） | — | https://arxiv.org/abs/2309.05665 | 全文 | B6 |
| Parkour in the Wild（Parkour in the wild: Learning a general and extensible agile locomotion policy using multi-expert distillation and RL fine-tuning） | IJRR 2026 已正式发表（网络首发 2026-06-03，卷期页未分配；原记预印本 2025） | 10.1177/02783649261455067 | https://arxiv.org/abs/2505.11164 | 全文 | A8 |
| MoE-Loco（MoE-Loco: Mixture of Experts for Multitask Locomotion） | IROS 2025 已正式发表（14218-14225；原记预印本 2025） | 10.1109/IROS60139.2025.11246585 | https://arxiv.org/abs/2503.08564 | 全文（已复核） | B26 |
| PCGrad（Gradient Surgery for Multi-Task Learning） | NeurIPS 2020（NeurIPS 33，5824-5836） | — | https://arxiv.org/abs/2001.06782 | 摘要 | B13 |
| TOPPO（TOPPO: Rethinking PPO for Multi-Task Reinforcement Learning with Critic Balancing） | NeurIPS 2026（已录用，论文集尚未上线，页码未核实） | — | https://arxiv.org/abs/2605.11473 | 全文 | C |
| GCR-PPO（Scalable Multi-Objective Robot Reinforcement Learning through Gradient Conflict Resolution） | ICRA 2026 已正式发表（9154-9161；原记预印本 2025） | 10.1109/ICRA57385.2026.11695973 | https://arxiv.org/abs/2509.14816 | 全文 | B25 |
| Kurin 等（In Defense of the Unitary Scalarization for Deep Multi-Task Learning） | NeurIPS 2022（NeurIPS 35，12169-12183） | 10.52202/068431-0884 | https://arxiv.org/abs/2201.04122 | 全文 | B15 |
| LP-ACRL（Scaling Rough Terrain Locomotion With Automatic Curriculum Reinforcement Learning） | RA-L 2026 已正式发表（11(8): 9295-9302；原记预印本 2026） | 10.1109/LRA.2026.3703486 | https://arxiv.org/abs/2601.17428 | 全文 | A20 |
| HORIZON（HORIZON: Recoverability-Governed Curriculum for Physical-Domain Scaling） | 预印本 2026 | — | https://arxiv.org/abs/2606.05143 | 摘要 | C |
| MetaMorph（MetaMorph: Learning Universal Controllers with Transformers） | ICLR 2022 | — | https://arxiv.org/abs/2203.11931 | 全文（ar5iv） | B16 |
| Embodiment Scaling Laws（Towards Embodiment Scaling Laws in Robot Locomotion） | CoRL 2025（PMLR 305，3483-3515） | — | https://arxiv.org/abs/2505.05753 | 全文（前 10 万字） | B7 |
| IT&E（Robots that can adapt like animals） | Nature 2015（521(7553): 503-507） | 10.1038/nature14422 | https://arxiv.org/abs/1407.3501 | 摘要 | A5 |
| Nagabandi 等（Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning） | ICLR 2019 | — | https://arxiv.org/abs/1803.11347 | 摘要 | B18 |
| CaT（CaT: Constraints as Terminations for Legged Locomotion Reinforcement Learning） | IROS 2024 已正式发表（13303-13310；原记"预印本 2024（IROS 未核）"，现已核实） | 10.1109/IROS58592.2024.10802334 | https://arxiv.org/abs/2403.18765 | 全文 | B24 |
| Kim 等（Not Only Rewards but Also Constraints: Applications on Legged Robot Locomotion） | T-RO 2024（40: 2984-3003） | 10.1109/TRO.2024.3400935 | https://arxiv.org/abs/2308.12517 | 全文 | A9 |
| Reda 等（Learning to Locomote: Understanding How Environment Design Matters for Deep Reinforcement Learning） | MIG 2020 | 10.1145/3424636.3426907 | https://arxiv.org/abs/2010.04304 | 全文 | B23 |
| SHOES（SHOES: Sim-to-real Hardware-adaptation via On-policy Expansion of Skills for Legged Robots） | 预印本 2026（作者自称已录用 CoRL 2026；论文集未找到） | — | https://arxiv.org/abs/2610.16457 | 全文 | C |
| legged_gym（Rudin 等，Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning） | CoRL 2021（PMLR 164，91-100） | — | https://arxiv.org/abs/2109.11978 | 全文 | B1 |

### 9.4 结构、对称与镜像增强

| 简称 | 状态 | DOI | 链接 | 阅读级别 | 核实表 |
|---|---|---|---|---|---|
| Mittal 等（Symmetry Considerations for Learning Task Symmetric Robot Policies） | ICRA 2024（7433-7439） | 10.1109/ICRA57147.2024.10611493 | https://arxiv.org/abs/2403.04359 | 全文（PDF 转文本，引句未经主编复核） | B19 |
| Su 等（Leveraging Symmetry in RL-based Legged Locomotion Control） | IROS 2024（6899-6906） | 10.1109/IROS58592.2024.10802439 | https://arxiv.org/abs/2403.17320 | 全文（同上） | B20 |
| Abdolhosseini 等（On Learning Symmetric Locomotion） | MIG 2019 | 10.1145/3359566.3360070 | https://www.cs.ubc.ca/~van/papers/2019-MIG-symmetry/2019-MIG-symmetry.pdf | 全文（同上） | B21 |
| DrAC（Automatic Data Augmentation for Generalization in Reinforcement Learning） | NeurIPS 2021 已正式发表（NeurIPS 34，5402-5415；原记预印本 2020；正式版题目无 "Deep"） | — | https://arxiv.org/abs/2006.12862 | 全文 | B14 |
| ESP（ESP: Exploiting Symmetry Prior for Multi-Agent Reinforcement Learning） | ECAI 2023（卷号、页码未核实） | 10.3233/FAIA230609 | https://arxiv.org/abs/2307.16186 | 全文（主编确认题目与出处） | B22 |
| Hakoda 等（Morphological symmetry-aware generalized policy network for deep reinforcement learning） | Frontiers in Robotics and AI 2026 已正式发表（13: 1816301；原记 Frontiers 预印本；Frontiers 页面列有一条勘误，核实表未打开） | 10.3389/frobt.2026.1816301 | https://www.cvl.iis.u-tokyo.ac.jp/data/uploads/papers/Frontiers_Symmetry_Hakoda.pdf | 全文 | A22 |
| rsl_rl 对称扩展 | 开源代码 | — | rsl_rl 仓库 `extensions/symmetry.py` | 代码逐字核对 | D（代码，不是文献，不进参考文献表） |
| MASQ（MASQ: Multi-Agent Reinforcement Learning for Single Quadruped Robot Locomotion） | 预印本（ICML 2025 的说法不成立：PMLR 267 目录里没有这篇） | — | https://arxiv.org/abs/2408.13759 | 全文（第一轮） | C；D |
| MS-HGNN（Morphological-Symmetry-Equivariant Heterogeneous Graph Neural Network for Robotic Dynamics Learning） | L4DC 2025（PMLR 283，1392-1405） | — | https://arxiv.org/abs/2412.01297 | 仅标题（片段） | B12 |
| NerveNet | 出处未核实，不得作为参考文献引用（核实表只有 OpenAlex 记录：ICLR 2018，openreview S1sqHMZCb，没有一手页面） | — | https://iclr.cc/virtual/2018/poster/66 | 未读 | D |
| SMP（One Policy to Control Them All: Shared Modular Policies for Agent-Agnostic Control） | ICML 2020（PMLR 119，4455-4464） | — | https://arxiv.org/abs/2007.04976 | 未读 | B11 |
| Amorpheus（My Body is a Cage: the Role of Morphology in Graph-Based Incompatible Control） | ICLR 2021 | — | https://arxiv.org/abs/2010.01856 | 未读 | B17 |
| Body Transformer（Body Transformer: Leveraging Robot Embodiment for Policy Learning） | CoRL 2024（PMLR 270，3407-3424，2025 年出版） | — | https://arxiv.org/abs/2408.06316 | 摘要 | B8 |
| URMA（One Policy to Run Them All: an End-to-end Learning Approach to Multi-Embodiment Locomotion） | CoRL 2024 已正式发表（PMLR 270，3356-3378，2025 年出版；原记预印本 2024） | — | https://arxiv.org/abs/2409.06366 | 未读（第二轮） | B9 |
