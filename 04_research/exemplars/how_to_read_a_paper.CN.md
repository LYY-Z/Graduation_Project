# 怎么读范文：给第一次做科研的你（2026-12-07）

> 目的：读范文不是为了学它的方法，而是学**它怎么把一个问题做成一篇能发表的论文**。配套文件：[论文蓝图](paper_blueprint.CN.md)（我们从范文总结出的结论）、[范文卡](cards/)（每篇一张，已帮你抽好页码）。PDF 在 `01_papers/exemplars/`（LocoFormer、RMA、GRAM、FT-WBC、MoE、Liu 2025 用仓库里已有的副本）。

## 1. 三遍读法（每篇总共约 2 小时，不要从第一个字读到最后一个字）

### 第一遍：10 分钟，只回答"它说了什么"
按这个顺序看，**别的都跳过**：
1. 标题和摘要。
2. 图 1（teaser）和它的图注。
3. 引言最后一段：贡献列表（通常是 2–4 条，带粗体或项目符号）。
4. 所有图表只看图注，不看正文。
5. 结论第一段和"Limitations / Future work"。

读完在纸上写三句话：① 他们解决什么问题；② 他们的想法一句话是什么；③ 他们拿什么证明（仿真什么、实机什么）。写不出来就说明第一遍还没读完。

### 第二遍：40–60 分钟，看"它怎么搭起来的"
这一遍看结构，不抠公式推导：
1. **引言**：每段第一句连起来读，看它怎么从大背景一步步收到 gap（我们的蓝图 §8 第 2 条讲了"四步"）。把"gap 那一句"抄下来。
2. **问题形式化**：它是 MDP 还是 POMDP？故障 / 扰动写成了什么方程？只记"有哪些符号、各代表什么"。
3. **方法**：只看框图，用手指沿箭头走一遍：输入是什么 → 经过哪些模块 → 输出什么。数一下关键方程有几个，每个属于哪一类（损失、估计器、切换规则、奖励）。
4. **实验**：找三样东西——基线名单、消融名单、表格里"平均行"。问自己：它是怎么保证比较公平的（找 "fair"、"same" 这类句子）？用了几个种子、实机跑了几次（找 "seed"、"trials"）？
5. 对照范文卡第 6–8 节，看自己漏了什么。

### 第三遍：只在需要时做，1 小时以上
只对**和我们最像的 1–2 篇**做：把它的故障模型和损失函数自己在纸上重写一遍；想一想"如果我是审稿人，我会要求它补什么实验"，再和卡里第 10 节对照。

### 读的时候随手记（每篇一张表就够）

| 问题 | 我的回答（附页码） |
|---|---|
| 一句话 claim | |
| gap 那一句原文 | |
| 形式化：MDP/POMDP？故障方程？ | |
| 方法：几个模块、几个关键方程 | |
| 有没有定理 | |
| 基线 / 消融 / 种子 / 实机次数 | |
| 最让我信服的一张图 | |
| 我会问的一个审稿问题 | |

## 2. 示范：用三遍读法读 Gravina 等 2026（离我们最近的一篇）

论文：*Learning Fault-Tolerant Locomotion with Adaptive Gait Timing*，IROS 2026，PDF `01_papers/exemplars/2026_gravina_adaptivegaittiming.pdf`，卡 [E_2026_gravina](cards/E_2026_gravina_adaptivegaittiming.CN.md)。为什么先读它：机器人 Kyon 本来是轮腿机器人（只用了腿），问题是"电机突然失电"，结论里还把"轮腿混合系统的容错"列为未来工作——这正是我们想做的地方。

**第一遍（10 分钟）的结果**
- 标题模式："Learning + 能力 + with + 机制"。
- 摘要第一句就是问题："Hardware failures require legged robots to rapidly reorganize coordination and gait timing to maintain stability and mobility."（p.1）
- 图 1：68 kg 的 Kyon，一个关节标红，图注说 "experiences a complete torque failure during motion"（p.1）。
- 贡献四条，每条前面有粗体小标题（"Fault-aware locomotion from fault-unaware sensing"、"Adaptive gait timing" 等，p.1–2）。
- 局限 / 未来："exploring fault tolerance in hybrid wheeled-legged systems"（§V, p.7）。
- 三句话：① 大机器人坏一个电机后还要能走；② 让策略自己学步频，并让 actor 从历史里"猜"出 critic 看到的特权信息（含故障掩码）；③ 仿真 1024 只机器狗 × 每只在第 5 秒坏一个关节，实机只在平地演示。

**第二遍（50 分钟）的结果**
- 引言每段首句连起来：机器人上野外 → 故障更常见 → 两类故障（锁死 / 失电）→ RL 有进展但 "several open challenges remain"（p.1）→ 本文。gap 那一句："many prior approaches implicitly constrain locomotion under failure, either by relying on predefined gait generators for healthy legs or by discouraging the use of faulty legs."（§I, p.1）——注意它点名了别人的**具体设计**，然后自己的两个设计（不罚坏腿、可学步频）正好对着它。
- 形式化：部分可观测 + 非对称 actor-critic；故障 = 掩码 m（只给 critic）+ 力矩乘系数 k；发生时刻在回合内随机。
- 方法：一张框图、两个损失（PPO + 潜变量对齐 MSE）、一个步频动作。方程很少。
- 实验：**没有外部基线**，只和自己的变体比；"For a fair comparison, we performed five independent training runs for each variant."（§IV-B, p.5）；消融是历史长度和可学步频；实机没有次数。
- 理论：没有。

**第三遍（我会问的审稿问题）**：为什么不和 DreamFLEX 比？实机试验几次、怎么弄坏电机、有没有保护？"大机器人更难"有没有证据？——这三个问题也就是**我们自己的论文必须先回答好的**。

## 3. 你本人要读的 5 篇（按顺序）

| 顺序 | 论文（卡） | 为什么读 | 重点看 | 预计时间 |
|---|---|---|---|---|
| 1 | Gravina 2026，IROS（[卡](cards/E_2026_gravina_adaptivegaittiming.CN.md)） | 离我们最近；8 页，好读 | 用上面的示范对照自己读一遍；故障模型（§III-D）怎么写；"无外部基线"这个弱点 | 1.5 小时 |
| 2 | Queeney 等 2026，GRAM，RA-L（[卡](cards/E_2026_queeney_gram.CN.md)；你在 `02_learning/gram/` 已学过方法） | 我们的基础方法，也是一篇 RA-L：学"一个想法怎么在 8 页里讲完" | 引言的两句对称 gap（p.3）；CMDP 形式化（p.4）；3 个消融各回答什么；实机 105 次怎么排（p.9）；终稿删掉了种子数——我们不要学这一点 | 1.5 小时（方法部分可跳） |
| 3 | Lee 等 2025，DreamFLEX，ICRA（[卡](cards/E_2025_lee_dreamflex.CN.md)） | 容错论文的"标准骨架"写得最清楚 | 式 (3)(4)(5)：一张图 + 三个短公式讲完故障注入；基线公平那一句（§III-A, p.4）；Oracle 上限；表 III 按故障位置列 | 1 小时 |
| 4 | Liu 等 2025，RA-L（[卡](cards/E_2025_liu_gruftc.CN.md)） | 已发表的 RA-L、同一问题类、模型基方法 | 实验开头的四个研究问题（p.5）；自适应律没有证明也能发；48 次实机怎么用软件"弄坏"电机（p.6）；把检测器的失败写进正文（p.8） | 1 小时 |
| 5 | Wang 等 2024，CTS，RA-L（[卡](cards/E_2024_wang_cts.CN.md)） | 写作范文：被引最多的 RA-L 足式 RL 之一 | 引言怎么先讲清对手再批评（p.1–2）；Remark 1 预先回应审稿人；5 个种子的曲线和误差棒；按地形逐个报数字 | 1 小时 |

可选（有空再读）：Cully 等 2015 Nature（[卡](cards/E_2015_cully_adaptlikeanimals.CN.md)）——看"样本量写进句子"和"把失败放进补充材料"；LocoFormer（[卡](cards/E_2025_liu_locoformer.CN.md)）——唯一在 Go2-W 上锁轮锁腿的论文，看它的动机图（Fig.2）和"把轮增益置零"的实机做法。

## 4. 读完后做什么

1. 每篇填一张第 1 节的小表，放在你自己的笔记里（不用提交）。
2. 5 篇读完后，回答一个问题并写下来（半页）："如果我们的论文只能有 3 张图，应该是哪 3 张？"——对照[蓝图 §6](paper_blueprint.CN.md) 看和主编者的想法是否一致，不一致的地方正好拿来讨论。
3. 有看不懂的词，先查范文卡（卡里第一次出现的术语都有中文解释），再问。
