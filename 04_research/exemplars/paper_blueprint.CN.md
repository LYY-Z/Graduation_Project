# 论文蓝图：从 16 篇范文学"一篇 RA-L / IROS 论文需要什么"，并据此指导选 gap 与研究计划（2026-12-07）

> 范文卡在 [cards/](cards/)（每篇一张，`E_年份_作者_关键词.CN.md`），核对记录在 [cards/_VERIFY_LOG.CN.md](cards/_VERIFY_LOG.CN.md)，PDF 在 `01_papers/exemplars/`。给学生的读法指南见 [how_to_read_a_paper.CN.md](how_to_read_a_paper.CN.md)。
> 约定：**事实** = 论文里写了什么（卡里有页码）；**判断** = 主编者的评价；**想法** = 还没做、没验证的研究设想。我们自己的数字都来自 [cause_analysis_2026-12-07 §2](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)（坏电机主表）与 [wheel_leg_redundancy](../../05_experiments/wheel_leg_redundancy.CN.md)。

## 摘要（先看这里）

1. **范文全部没有定理。** 18 篇里 17 篇读到全文（FT-Net 拿不到全文），**0 篇有定理、引理或收敛证明**，包括两篇 RA-L 容错 / 适应论文（Liu 2025 的自适应律只有一句"会收敛"的断言，GRAM 只有直觉论证）。RA-L 在这个方向上要的"形式内容"= **问题形式化（POMDP / CMDP）+ 一条写清楚的故障模型方程 + 方法的损失 / 切换规则**，大约 0.5–1 栏。理论不是门槛，但写清楚形式化是。
2. **一篇 RA-L（6+2 页）的典型解剖**（12 篇 IEEE 双栏范文的中位数）：8 页，图 7–8、表 3–4；引言约 1 页，方法 1.5–2.3 页，实验约 3 页（≈ 40 %），结论 ≤ 0.4 页；**外部基线中位 2 个、消融中位 2 个**；实机有定量试验次数的只有 4/12，典型"每格 5 次"。
3. **范文最常见的弱点就是审稿人的攻击点**：只有 2/12 在终稿写了训练种子数（CTS、Gravina 都是 5 个），没有一篇做显著性检验；容错类 7 篇里 3 篇没有任何外部方法作对比（Kim、Liu、Gravina）；实机怎么"弄坏电机"有一半没写。**我们用低成本就能在这些方面超过范文**：≥ 3 个种子并以种子为统计单位、同一份 160 种坏法给所有方法、实机故障注入方式和次数写清楚。
4. **gap 的证据多数只是文献论证。** 17 篇里只有少数在引言或方法前给出"现有方法失败"的定量证据（LocoFormer 的动机曲线、GRAM 的训练范围对照图、Cully 引用对手的耗时数字）。**我们的能力地图 + 坏电机主表正好是范文缺的那种证据**，应当作为论文的第 2 张图 / 第 1 张表（"motivating study"）。
5. **容错论文的标准骨架**（DreamFLEX、Gravina、Kim、FT-WBC、Liu 共同）：故障模型方程（掩码 / 裁剪 / 力矩乘系数）→ 故障估计或隐式识别 → 条件策略 → 课程 → 同一故障集上的仿真表（逐故障位置）→ 去模块消融 + 特权"Oracle"上限 → 实机零样本 + 软件注入故障。我们若只做到这一套，就是"第 N 篇"；**贡献必须落在这套骨架做完之后还剩的东西上**。
6. **当前主线（多电机失效 + 轮腿冗余）按 7 项检查表得 7 / 14**：问题可测（2）、所有基线都失败（2：坏 2 个腿关节最好的部署模型仍有 19–38 % 摔倒）、余地已部分证明（1：教师比部署高 0.04–0.17，坏 4 个时教师也只有 0.17–0.22）、**可命名的想法 0**、可消融部件 0（方法未定）、实机可演示 1（软件注入可行，Go2-W 底层权限未核）、查新 1（全文核过的近作都没有轮足多故障，但 IIT 已把"轮足容错"列为未来工作、LocoFormer 已在 Go2-W 上定性演示锁轮锁腿）。其余 B 类：全身变弱 8 / 14（但"放宽随机化"反驳强，且 K2 在强度 0.4 有 0.63，"所有基线都失败"不完全成立）、组合扰动 4 / 14、偏心负载被 K2 解决（不合格）。**结论（判断）：主线保持，但下一步的瓶颈是"可命名的想法"，不是更多地图。**
7. **最小可信的形式化（想法）有三种**，建议 F1 必做、F2 二选一（详见 §3）：
   - **F1 故障 = 执行映射在未知时刻突变的 POMDP**（与 GRAM / RMA 的"情境在一个回合内不变"不同）；可推出一个可测的三段分解：部署损失 =（教师 − 部署：估计 / 检测）+（上限 − 教师：策略能力）+（物理上做不到）。
   - **F2 轮–腿功能冗余的可达集**：坏腿关节后，同腿轮子仍能沿纵向移动接地点 → 给故障组合一个事先的三类划分（轮可顶替 / 不可顶替 / 静态不可行），可用 160 种坏法检验。只作定性可达性陈述（12-05 准静态"存活预测器"已按事先规则被否定）。
   - **F3 故障后的约束 MDP + 命令改写**：max 跟踪 s.t. P(摔) ≤ ε，命令投影到可行集 V̂(f)。风险：FT-WBC 已占"改写姿态指令"，手写兜底在我们数据里很差（坏 2 个时 0.08–0.34）。
8. **论文骨架草案**（§5）：C1 问题与证据（≥ 2 个腿执行器失效时所有现有策略都失败，且损失可分解）；C2 方法（**待定**，必须利用轮腿冗余、可消融、在没训练过的故障组合上也成立）；C3 实机（Go2-W 软件注入"失电 / 锁死 / 轮失效"，吊架保护，每格 ≥ 10 次）。最少基线：GRAM 原版、GRAM + 故障训练、DR + 故障训练、robot_lab 社区策略（+ 同样故障训练）、一个已发表容错方法的复现（Kim 式随机掩码 + 关节状态估计，或 DreamFLEX 式故障向量调制）；教师作上限、"腿固定 + 轮差速"作下限。
9. **倒排计划**（§6，以 IROS 2027 截稿约 2027-03-01 为准，**需在官网确认**；RA-L 投稿可选 IROS 展示）：12-14 前锁定 gap 和评测基准、核实 Go2-W 底层权限；12-28 前写定方法候选与淘汰判据、基线复现开训；**01-18 是生死线**——方法 v1 三个种子必须按事先阈值赢最强基线，否则转"系统研究 + 分解 + 实机"的分析型论文；02-01 前方法冻结、实机做完（**2027 春节 2 月 6 日前后**，实机必须在此之前）；02-15 全文初稿；03-01 投稿。
10. **写作教训 10 条**（§7）：标题"名字: 能力 via 机制"；引言第一段四步（背景 → 具体问题 → 现有做法哪里不够 → 本文）；gap 写成一句"交点 / 矛盾"；点名对手的具体设计；贡献条目与章节 / 消融一一对应；实验开头列研究问题；一句话交代公平性；故障模型方程放正文；样本量写进句子；坦白不能声称的东西。

---

## 1. 选文规则与范文清单

**规则（事先写定）**：(a) 最近问题类：学习型 / 自适应足式容错，经典 1 篇 + 近三年 7 篇；(b) 基础方法谱系：RMA、GRAM、按安全价值切换策略的足式论文；(c) 轮足学习：Science Robotics 1 篇 + RA-L/T-RO 1 篇 + 在 Go2-W 上做过锁腿锁轮的 1 篇；(d) RA-L 2024–2026 足式 RL 按 OpenAlex 被引数挑 2 篇（没查到获奖记录，靠"被引 + 主题近"）。每篇读全文；发表状态逐篇核实。

| # | 类 | 范文（卡） | 出处与状态（核实来源） | 格式 |
|---|---|---|---|---|
| 1 | a | Cully 等，Robots that can adapt like animals（[卡](cards/E_2015_cully_adaptlikeanimals.CN.md)） | **已发表** Nature 521, 2015（Crossref；读的是 arXiv v4 投稿前稿） | Nature |
| 2 | a | Luo 等，FT-Net（[卡](cards/E_2023_luo_ftnet.CN.md)） | **已发表** RA-L 8(12), 2023（Crossref）；**未获全文**，只作题录 | RA-L |
| 3 | a | Liu 等，Saving the Limping（[卡](cards/E_2023_liu_savinglimping.CN.md)） | **预印本** arXiv 2210.00474v3，注明"submitted to RA-L"；同作者 CAI 2024 可能是后续版（未读） | RA-L 稿式 |
| 4 | a | Kim 等，Random Joint Masking（[卡](cards/E_2024_kim_randomjointmasking.CN.md)） | **已发表** ICRA 2024（Crossref + arXiv 注释） | IEEE 会议 |
| 5 | a | Hou 等，Multi-Task FTC for Leg Failures（[卡](cards/E_2024_hou_multitaskftc.CN.md)） | **已发表** ICRA 2024（Crossref） | IEEE 会议 |
| 6 | a | Lee 等，DreamFLEX（[卡](cards/E_2025_lee_dreamflex.CN.md)） | **已发表** ICRA 2025（Crossref，主编者亲查） | IEEE 会议 |
| 7 | a | Liu 等，GRU 检测 + 自适应容错（[卡](cards/E_2025_liu_gruftc.CN.md)） | **已发表** RA-L 10(10), 2025（PDF 页眉 + Crossref） | **RA-L** |
| 8 | a | Gravina 等，Adaptive Gait Timing（[卡](cards/E_2026_gravina_adaptivegaittiming.CN.md)） | **已发表** IROS 2026（Crossref 主编者亲查 + arXiv 注释） | IEEE 会议 |
| 9 | a | Zhong 等，FT-WBC（[卡](cards/E_2026_zhong_ftwbc.CN.md)） | **已录用** CoRL 2026（仅作者项目页自述，官方名单未核到） | CoRL 单栏 |
| 10 | a | Turrisi 等，MoE 容错（[卡](cards/E_2026_turrisi_moeft.CN.md)） | **预印本** arXiv 2606.25965v2，去向未知 | IEEE 双栏 |
| 11 | b | Kumar 等，RMA（[卡](cards/E_2021_kumar_rma.CN.md)） | **已发表** RSS 2021（Crossref + 论文集页） | RSS |
| 12 | b | Queeney 等，GRAM（[卡](cards/E_2026_queeney_gram.CN.md)） | **已发表** RA-L 11(2), 2026（Crossref + PDF 脚注） | **RA-L** |
| 13 | b | Zhang 等，SAC-Loco（[卡](cards/E_2025_zhang_sacloco.CN.md)） | **已发表** IROS 2026（仅 Crossref，主编者亲查；PDF 无 venue） | IEEE 会议 |
| 14 | c | Lee 等，Wheeled-legged navigation & locomotion（[卡](cards/E_2024_lee_wheeledlegged_scirob.CN.md)） | **已发表** Science Robotics 9(89), 2024（PDF 页眉 + Crossref） | Sci. Robot. |
| 15 | c | Liu 等，LocoFormer（[卡](cards/E_2025_liu_locoformer.CN.md)） | **已发表** CoRL 2025 Oral, PMLR 305（PDF 脚注 + PMLR + OpenReview 记录） | CoRL 单栏 |
| 16 | c | Jiang 等，RFM 轮式四足带臂全身控制（[卡](cards/E_2025_jiang_rfm.CN.md)） | **已发表** RA-L 10(2), 2025（PDF 页眉 + Crossref，主编者亲查）；没找到 ETH 或 Go2-W/B2-W 的 RA-L/T-RO 轮足 RL 论文，按被引数选它（候选表在卡里） | **RA-L** |
| 17 | d | Wang 等，CTS（[卡](cards/E_2024_wang_cts.CN.md)） | **已发表** RA-L 9(11), 2024（PDF 页眉 + Crossref），OpenAlex 被引 87 | **RA-L** |
| 18 | d | Wu 等，Learn to Teach（[卡](cards/E_2025_wu_learntoteach.CN.md)） | **已发表** RA-L 10(9), 2025（PDF 页眉 + Crossref），被引 27 | **RA-L** |

注：Hou 2024 是代理时间允许时加读的；FT-Net 拿不到全文，按规则只保留题录。共 18 张卡，**读全文 17 篇**。公开评审：**一篇也没拿到**——RA-L / ICRA / IROS / RSS / Nature 不公开评审；LocoFormer 的 OpenReview 页需浏览器验证，API 查不到评审笔记；FT-WBC、MoE 在 OpenReview 上查不到。所以各卡"审稿人想要什么"都是判断。

## 2. 共同解剖：一篇 RA-L / IEEE 8 页论文长什么样

### 2.1 数量表（事实，取自各卡；"IEEE 8 页"= 12 篇 IEEE 双栏范文：#3–8、#10、#12、#13、#16、#17、#18）

| 项目 | 最少 | 典型（中位） | 最多 | 说明 |
|---|---|---|---|---|
| 总页数（含参考文献） | 7（DreamFLEX、Kim、Hou、MoE） | 8 | 9（L2T、SAC-Loco 的 arXiv 版） | RA-L：6 页 + 最多 2 页付费超页（RAS 官网原文 "Papers are six pages long, with at most two extra pages allowed at a charge."）；Liu、GRAM、CTS 都用满 8 页 |
| 引言 | 0.7 页（L2T、GRAM 0.8） | ≈ 1 页 | 1.5 页（Liu、DreamFLEX 含相关工作） | 5/11 不设独立相关工作节（Liu、DreamFLEX、CTS 等把文献评述并进引言） |
| 相关工作 | 0 | 0.4–0.8 页 | ≈ 0.9 页（Gravina 1.8 栏） | |
| 问题形式化 | 0（FT-WBC、Hou、MoE） | 0.3–0.7 页 | 1 页（Liu 含框架） | 显式 POMDP / CMDP：GRAM、CTS、DreamFLEX、Gravina、SAC-Loco；Liu 是约束最优控制 |
| 方法 | 1.0 页（Liu 式 3–7 不到 1 页） | 1.5–2 页 | 2.3 页（GRAM、SAC-Loco） | 关键方程 3–6 个：损失（PPO + 对齐 / 回归）、估计器、切换规则、奖励表 |
| 实验（仿真 + 实机） | 2.6 页 | ≈ 3 页（35–45 %） | 3.5 页 | 实机部分 0.7–1.2 页 |
| 结论 / 局限 | 0.15 页 | 0.3 页 | 0.4 页 | 局限多半一两句 |
| 图 | 4（Kim） | 7–8 | 10（Gravina） | 几乎都有：teaser、方法框图、仿真结果图、实机快照序列 |
| 表 | 1（MoE） | 3–4 | 5（GRAM、Gravina、SAC-Loco） | 通常：奖励 / 随机化表、主结果表、消融表、实机表 |
| 理论（定理 / 界） | 0 | 0 | 0 | 全部 17 篇全文为 0；最多是"Remark"（CTS）或一句直觉论证（L2T、RMA） |
| 外部基线（别人的方法） | 0（Liu、Gravina、Jiang；Kim 只有通用 PPO） | 2 | 5（CTS、L2T） | 容错类里只有 DreamFLEX（Kim + FT-Net）、SAC-Loco（HAC-Loco + FACET）复现了别人的容错 / 抗扰方法 |
| 特权"Oracle / Expert / 教师"上限 | — | 多数有 | — | DreamFLEX、CTS、Gravina、RMA、LocoFormer、Liu（无） |
| 消融（去掉一个部件） | 0（CTS、MoE） | 2 | 4（SAC-Loco、Jiang） | 常见写法：表里逐列叠加部件（Kim）或 "w/o X" 行（DreamFLEX、SAC-Loco、GRAM） |
| 训练种子数写明 | — | **只有 2/12**（CTS 5、Gravina 5） | — | GRAM 的 v1 预印本写了 5 个种子，RA-L 终稿删了；"±" 没说是什么 |
| 显著性检验 | — | 0/12 | — | 只有 Nature 的 Cully 给了 p 值 |
| 实机定量试验 | 0（CTS、L2T、Gravina、DreamFLEX、Hou、MoE 只有快照；Jiang 只有误差 ± 无次数） | 有次数的 4/12：每格 1–5 次 | GRAM 105 次（7 场景 × 3 方法 × 5）、Liu 48 次（每格 1 次） | CoRL 的 FT-WBC 180 次（每格 20），Nature 的 Cully 530 次 |

### 2.2 篇幅分配的共同规律（判断）

- **实验 ≈ 40 %，方法 ≈ 25 %，引言 + 相关工作 ≈ 20 %**；方法写得短（1.5–2 页），靠一张框图 + 一个算法框 + 3–6 个方程讲清楚。
- **RA-L 三篇（Liu、GRAM、CTS）都用满 8 页**：说明 6 页装不下"仿真 + 消融 + 实机"，要预留超页费（问导师）。
- 期刊 / 会议版会压缩预印本：GRAM 从 19 页 v1 压到 8 页，删掉了假设列表、多种子说明和附加实验，**加了实机一节**（v1 局限里写的"将来做实机"在 RA-L 版变成了第 VIII 节）。判断：审稿循环很可能要求了实机。
- 附录：IEEE 8 页论文都没有附录（细节放表格或删掉）；CoRL 单栏（FT-WBC、LocoFormer）把奖励、超参、故障定义放附录。

### 2.3 理论：要多少（事实 + 判断）

- **事实**：17 篇全文 0 篇有定理。两篇 RA-L 最接近"控制理论味"：Liu 2025 的自适应律 η̂̇ = Γξ，全文对收敛只有一句 "the estimated torque retention rate gradually decreases until it converges to the actual torque retention rate"（§IV-A, p.4），没有条件、没有 Lyapunov；GRAM 的 α 混合规则引"evidential deep learning 后验预测均值"作动机（§IV, p.6），局限里坦白 OOD 没有保证。CTS 用一个 "Remark" 预先回应"学生在追移动目标"的疑虑（p.4），用实验回答。
- **判断**：对我们，**理论不是录用门槛，但"问题被写成一个清楚的数学对象"是**。RA-L 审稿人会问"你的故障到底是什么、你在优化什么"；范文里没写故障方程的（Hou、MoE）被各卡判为"复现不友好、审稿人会追问"。一个小而真的命题（例如 F2 的可达性陈述，能被数据检验）会让论文比范文多一层，但不要为了"像理论"写不能检验的定理。

## 3. 我们的问题：最小可信的形式化（**想法，不是结果**）

数据依据（事实）：坏 2 个腿关节，故障训练后最好的部署模型存活 0.53–0.81；教师比部署高 0.04–0.17；坏 4 个时教师也只有 0.17–0.22；不坏时故障训练只降跟踪分 0.03–0.05；"腿固定 + 轮差速"兜底不坏 0.81–0.84、坏 2 个 0.08–0.34；K1（无故障训练）坏后 α 从 0.96 降到 0.2–0.4，**门控是察觉到了的**，但换教师隐变量、z=0、置零都不帮忙（[cause_analysis §2.5–2.6](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)）。

### F1（必做）故障 = 执行映射在未知时刻的突变，隐藏故障情境的 POMDP

- 动力学 M(q)q̈ + h(q, q̇) = Sᵀτ + J_cᵀλ；执行映射 τ = Φ_f(u, q, q̇)。故障 f = (健康掩码 m ∈ {0,1}^16，每个坏电机的类型：失电 τ_j = 0 / 锁死 q̇_j = 0 / 变弱 τ_j = η_j·τ_j^cmd），发生时刻 t_f 未知、发生后不变。
- POMDP：隐藏状态 (s, f)，观测只有本体历史。**与 GRAM / RMA 的 CMDP 不同之处**：情境在回合内会跳变（change point），不是开局固定的 DR 参数。范文对应：DreamFLEX 式 (3)(4)(5)、Gravina 式 (1) 与力矩乘系数、Liu 式 (2)。
- **能让我们定义**：故障集合 𝓕_k（16 个执行器选 k 个 × 类型）、按组合报告的指标、"所有方法同一份 160 种坏法"的公平规则、"训练见过的组合 / 没见过的组合"的划分。
- **能让我们推出（简单、可测，不是定理）**：部署损失的三段分解——(i) 教师 − 部署 = 情境估计 / 检测造成的损失；(ii) 上限 − 教师 = 策略能力不足；(iii) 物理上做不到的部分（上限本身 < 1）。前两段我们已经能测（M2 s1 同侧 2 个：部署 0.61、教师 0.78）；第三段需要一个"物理上限"的估计（例如对每个组合单独训练的专家，或力矩上限 ×2 的对照）。范文里 Oracle 行只用来"显示上限"，**没有一篇把差距拆开讲**——这是我们可以多出来的一层分析。

### F2（二选一）轮–腿功能冗余的可达集

- 把坏腿关节后的执行器有效矩阵 B_f = B·diag(m) 看成"该腿接地点（轮心）可调方向"的集合。轮子转动能沿前后方向移动接地点，所以同腿大腿 / 膝失效时，接地点纵向调节仍可达；同腿轮也失效时不可达。
- **能让我们陈述**：一个可检验的定性命题——"同腿大腿或膝失效、该腿轮有效 → 存在纵向补偿；同腿轮也失效 → 不存在"，它与 12-04 的干预实验方向一致（再关同腿轮存活掉到 0.19–0.34，[wheel_leg_redundancy §2](../../05_experiments/wheel_leg_redundancy.CN.md)）。由此把 160 种坏法**事先**分为"轮可顶替 / 不可顶替 / 静态不可行"三类，再用能力地图检验；方法设计（例如把"轮可顶替"类作为课程重点）也有了依据。
- **风险（事实）**：12-05 准静态"可恢复性预测器"按事先规则被否定（[wheel_leg_redundancy §9](../../05_experiments/wheel_leg_redundancy.CN.md)），所以 F2 只能写**可达性（能 / 不能）**，不能写"预测存活率"；而且必须事先写好检验规则。

### F3（二选一）故障后的约束 MDP 与命令改写

- 故障后任务从"跟踪任意 (vx, vy, wz)"变为"在可行命令集 V(f) 内跟踪、摔倒概率 ≤ ε"：max E[跟踪] s.t. P(摔) ≤ ε，命令改写 v' = Proj_{V̂(f)}(v)。轮足特有的降级模式（腿当支架、轮驱动）在某些 f 下属于 V(f)。
- **能让我们主张**：坏后的问题不在"估计"而在"该做的事变了"（K1 换教师隐变量也不帮），并给出可测的"降级命令集"。
- **风险**：FT-WBC 已占"学习式改写姿态指令"（PAM）；我们的手写兜底很差（坏 2 个 0.08–0.34），降级模式必须是学出来的；约束 RL 会增加实现成本。

**建议（判断）**：F1 是所有方案都要写的 0.5–1 栏；F2 与轮足的卖点直接相连、能被已有数据检验、篇幅小，优先；F3 只有在方法本身就是"命令改写 / 模式切换"时才用。

## 4. 研究过程：范文怎么做的，我们做到哪了

### 4.1 范文的研究过程模式（事实 → 判断）

| 环节 | 范文的做法（事实） | 对我们（判断） |
|---|---|---|
| gap 怎么证明 | 大多只有文献论证（DreamFLEX、Gravina、Kim、Hou、Liu、FT-WBC、CTS、L2T、Jiang）；少数有定量动机：LocoFormer 引言里放"长 / 短上下文在加倍随机化下"的曲线（Fig.2）；GRAM 用"训练范围改变胜负反转"（Fig.5）；Cully 引用对手耗时数字 | 我们的坏电机主表（160 种坏法 × 8 个模型 × 3 种子）比任何一篇的 gap 证据都强，应作为 Fig.2 / Table I |
| 预实验 | 几乎没有单独的"预实验"一节；GRAM v1 曾写 H1–H4 假设，RA-L 版删掉 | 放一节 "Motivating study"（约 0.5 页）+ 事先写定的判据 |
| 怎么隔离贡献 | ① 去模块消融（DreamFLEX w/o fault vector、w/o modulation；SAC-Loco 4 行；GRAM 3 行）；② 逐列叠加部件（Kim）；③ Oracle 上限（DreamFLEX、CTS、LocoFormer、RMA）；④ "已知解法"基线（Kim 的掩码训练 ≈ 故障注入训练） | 我们的"已知解法" = M2/M3/M4（故障注入训练），必须是主基线；教师 = Oracle；方法的每个部件要有一行 w/o |
| 统计 | 多数无种子、无方差；CTS、Gravina 5 个种子；SAC-Loco 每个配置 30 回合 × 2304 配置 | 我们已按[方法笔记](../method_notes_gap_finding.CN.md)以种子为单位，3 种子起步，主结论 5 种子 |
| 实机故障 | 软件缩放力矩（Liu、DreamFLEX、Gravina 推断）；提高 PD 模拟锁死（Hou）；目标角截断 + 3D 打印锁具（Saving the Limping）；轮增益置零（LocoFormer）；人手物理损伤（Cully）；安全绳（Saving the Limping）；"基线明显失败就只跑 2 次"（RMA） | 我们可直接沿用"软件注入 + 吊架 + 事先写的终止规则"，见 §5.3 |
| 泛化证明 | 训练外故障零样本（FT-WBC 锁死、DreamFLEX 真实过热、LocoFormer 剪腿） | 训练用一部分组合、测试用没见过的组合，是我们最该做的泛化实验 |

### 4.2 我们已经有的 → 能变成论文哪一块

| 已有（位置） | 对应论文内容 | 还差什么 |
|---|---|---|
| 能力地图 + B2 坏电机主表（[cause_analysis §2](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)） | Fig.2 / Table I "所有策略在 ≥ 2 个腿执行器失效时失败" | K2 多种子；K2 + 同样故障训练；一个已发表容错方法的复现 |
| 教师 vs 部署（同表） | Oracle 行 + F1 分解的前两段 | 物理上限的估计（第三段） |
| M2 / M3 / M4（故障注入训练，3 / 1 / 2 种子） | "已知解法"基线 | M3、M4 补到 3 种子；统一训练预算记录 |
| 轮腿冗余因果对照（关同腿轮，3 种子，[wheel_leg_redundancy](../../05_experiments/wheel_leg_redundancy.CN.md)） | 机理分析图（类似 Gravina 的接触时序图、RMA 的 ẑ 轨迹） | 换成严格锁定方式重测（现在"卡滞"用强阻尼，不是严格锁死） |
| 录像 64 段 | 补充视频 | 方法的录像 |
| 查新与综述树 | 相关工作、能力对比表（学 SAC-Loco Table I） | 对 6 篇最近作品的逐项对比表（§5.4） |
| — | **方法** | **全部缺**：可命名的想法、可消融部件 |
| — | 实机 | Go2-W 底层权限、吊架、注入脚本、安全规则 |

## 5. 检查表："一个 gap 要成为 RA-L 论文必须提供什么"与打分

每项 0 / 1 / 2（0 = 没有，1 = 部分，2 = 已有证据）。前三项是**门槛**：任何一项为 0 就不该作主线。

| 项目 | 主线：多电机失效 + 轮腿冗余 | 全身执行器变弱（#5） | 组合扰动（#3） | 偏心 / 重负载（#6） |
|---|---|---|---|---|
| 1 问题清楚、可测量（门槛） | **2**：160 种坏法、存活 / 直立 / 跟踪三指标已定 | **2**：强度 / Kp / 力矩上限剂量曲线 | **1**：交互要选零模型，二值存活会掩盖余量（[解法地图 §2.3](../novelty/gap_solution_map_2026-12-07.CN.md)） | **2** |
| 2 所有基线都失败（门槛） | **2**：坏 2 个腿关节最好的部署模型摔 19–38 %；K2 直立 0.10–0.60；坏 3/4 个都 < 0.5 | **1**：强度 0.4 时 K1 0.33、M0 0.28，但 K2 0.63、M4 0.69；≤ 0.2 都 ≤ 0.05（可能是物理极限） | **0**：故障训练模型与 K2 没测 | **0**：K2 前偏 12 kg 1.00、加 20 kg 0.89 → 不合格 |
| 3 余地已证明（门槛） | **1**：教师 +0.04–0.17（2–3 个）；坏 4 个教师也只有 0.17–0.22，物理上限未知 | **1**：M2 教师在 0.4 时 0.78 | **0**：未知 | — |
| 4 可命名的想法 | **0**：方法未定（候选：轮腿冗余感知的课程 / 动作结构，未成形） | **1**：按估计能力缩指令（解法地图 #5 的想法） | **0** | — |
| 5 可消融的部件 | **0**（取决于方法） | **1** | **1** | — |
| 6 实机可演示且安全 | **1**：软件注入失电 / 锁死 / 轮失效有范文先例；Go2-W 底层权限、吊架未核；坏 2 个会摔，必须吊架 | **2**：全局缩放力矩上限 / Kp，软件即可，摔倒风险低 | **1**：故障 + 加配重都可做 | **2** |
| 7 对 5 篇最近作品有新意 | **1**：全文核过的 Gravina、DreamFLEX、FT-WBC、MoE、Liu 都无轮、最多 2 关节；但 Gravina（IIT）把 "fault tolerance in hybrid wheeled-legged systems" 列为未来工作（§V, p.7），LocoFormer 已在 Go2-W 上定性锁轮锁腿；MoE 代码公开 → 抢发风险真实 | **1**：逐关节变弱已有（SG-CPG、Liu），"放宽随机化"是显然的反驳 | **1**：方法有先例（LIBERO-Plus） | **0**：四足负载适应拥挤 |
| **合计** | **7 / 14** | **9 / 14**（但门槛 2 只有 1） | **4 / 14**（门槛不过） | 门槛不过 |

**判断**：
- 主线保持。它的三项门槛都 ≥ 1，且门槛 2 是 2——这是 RA-L 最看重的"所有现有方法都失败"。它弱在 4、5（还没有方法），这正是下一步要做的事；**再多扫地图不会提高这两项**。
- 全身变弱总分更高，因为实机容易；但它的门槛 2 只有 1（K2 / M4 已经做到 0.63–0.69），且"放宽随机化"一句话就能反驳。可作为主线论文里的"同一方法也适用于连续变弱"附加实验，而不是主线。
- 一个需要更正的旧线索（事实）：12-07 协调者给出的线索之一"坏后自适应策略的动作有害且门控没察觉"，对**腿关节故障不成立**——K1 坏后 α 从 0.96 降到 0.2–0.4（察觉到了），只是 z=0 / 教师 / 置零都不帮；对**坏轮**成立（坏 2–4 个轮时 α 0.85–0.91 而 z=0 更好，[cause_analysis §3](../../05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)）。写论文时不能用"门控没察觉"概括坏腿。

## 6. 当前主线的论文骨架草案（占位，**C1–C3 都是待证的主张**）

**暂定题目模式**（学范文"名字: 能力 via 机制"）：`<Name>: Multi-Actuator Fault-Tolerant Locomotion for Wheeled-Legged Robots via <wheel–leg redundancy mechanism>`。

| 节 | 篇幅（8 页内） | 内容 |
|---|---|---|
| I 引言 | 1 页（含 Fig.1 teaser：Go2-W 坏两个腿电机后靠轮子继续走） | 背景 → 轮足 + 电机故障 → 现有容错 RL 都是纯腿、单故障 → 一句交点式 gap → 3 条贡献对应 C1–C3 |
| II 相关工作 | 0.5 页 + 能力对比表（学 SAC-Loco Table I） | 学习型足式容错；适应 / 鲁棒 RL；轮足学习；控制分配与功能冗余 |
| III 问题形式化 | 0.6 页 | F1 + F2（或 F3） |
| IV 动机研究 | 0.5 页（Fig.2） | C1 的证据：160 种坏法 × 全部基线；F1 分解 |
| V 方法 | 1.5–2 页（框图 + 算法框） | **待定** |
| VI 仿真实验 | 2 页 | 研究问题 Q1–Q4；主表；消融；没见过的组合；不坏时代价 |
| VII 实机 | 1 页 | C3 |
| VIII 结论与局限 | 0.3 页 | |

### 6.1 主张与所需实验

- **C1（问题与证据）**：在轮足机器人上，≥ 2 个腿执行器同时失效时，所有现有策略（含故障注入训练）仍有 ≥ X % 摔倒，且损失可分为估计、策略能力、物理极限三部分。需要：B2 主表补成"每个模型 ≥ 3 种子 + 已发表容错方法复现 + K2 故障训练版"；分解表；物理上限对照（力矩上限 ×2 或逐组合专家，评测级，需批准）。
- **C2（方法，待定）**：利用轮腿冗余的方法在坏 2 个腿执行器的组合上比最强基线高 ≥ Δ（Δ 在开训前写定），**在训练时没见过的组合上也成立**，不坏时跟踪分下降 ≤ 0.02。需要：主表（5 种子，种子为单位，均值 ± 95 % CI）；每个部件一行 w/o；训练 / 测试组合划分；不坏代价表。
- **C3（实机）**：零样本部署到 Go2-W，在软件注入的"1 个腿电机失电、2 个腿电机失电、腿 + 同腿轮失效"下，与最强基线对比存活与行走距离。需要：每格 ≥ 10 次（GRAM 是 5 次 / 格，偏少），事先写定终止规则。

### 6.2 最少基线与公平规则

| 基线 | 作用 | 现状 |
|---|---|---|
| GRAM 原版（K1） | 基础方法，显示 gap | 有，3 种子 |
| GRAM + 故障注入训练（M2 / M4） | **已知解法**，最重要的对手 | M2 3 种子、M4 2 种子 |
| DR + 故障注入训练（M3） | 无自适应的已知解法 | 1 种子 |
| robot_lab 社区策略（K2）及其 + 同样故障训练版 | 外部强基线 | K2 有；故障训练版未训 |
| 一个已发表容错方法的复现：Kim 2024（随机掩码 + 关节状态估计 + 课程）或 DreamFLEX（故障向量 + 调制） | 让审稿人看到"别人的方法也失败" | 未做（MoE 代码公开，但它是预印本） |
| 教师（真实故障掩码） | Oracle 上限，不是对手 | 有 |
| 腿固定 + 轮差速兜底 | 下限 | 有 |

公平规则（学 CTS / DreamFLEX 的一句话写法）：同一仿真与资产；需要故障训练的基线用**同一故障分布**；同一训练样本预算（迭代数 × 环境数）；部署时同样的观测（无特权）；同样的基础奖励；每个基线关键超参用相同调参预算；每个方法 ≥ 3 种子、种子为统计单位；评测用同一份 160 种坏法和同一评测种子；指标与判据事先写定；同时报告不坏时的表现。

### 6.3 实机：怎样安全地在 Go2-W 上模拟电机故障（范文先例 + 我们的方案草案）

- **范文先例（事实）**：软件缩放指令力矩（Liu "scaling the desired motor torque by a predefined torque retention rate after a specific time t = 15 s"，p.6）；软件施加固定故障参数（DreamFLEX p.6）；提高 PD 模拟锁死（Hou Fig.1 图注）；目标角截断的"软锁"+ 3D 打印外部锁具的"硬锁"+ 安全绳（Saving the Limping p.3、Fig.7）；轮子增益置零（LocoFormer "we programmatically lock the wheels during execution by setting the gains to zero in software"，p.7）；基线明显失败就只跑两次以保护硬件（RMA §V-A, p.8）。
- **我们的方案（想法，需用户 / 导师批准，未核权限）**：通过底层接口在第 t_f 秒把某电机的 Kp = Kd = 0、前馈力矩 = 0（= 失电，与仿真注入一致）；锁死 = 用高增益保持当前角度（注明这是"模拟锁死"）；轮失效 = 轮速增益置零。安全：吊架 / 龙门架 + 留松弛的安全绳（绳在机身下沉约 10 cm 时接住）；软垫；从站立或 ≤ 0.3 m/s 开始；软件看门狗（倾角 > 30° 或机身高 < 0.2 m 立即进入阻尼模式）；先单电机、再两电机；每个条件事先写好最多试验次数和"基线明显失败即停"的规则，并在论文里写明（学 RMA）。
- **先要核实（待办）**：Go2-W 是否开放底层关节级控制（EDU / 开发者模式）；实机控制链路时延；吊架是否可用。

### 6.4 新意对比表需要覆盖的最近作品（写相关工作时逐项对比）

Gravina 2026（IROS，纯腿、单关节失电、无外部基线）；DreamFLEX 2025（ICRA，纯腿、单关节、故障向量调制）；FT-WBC 2026（CoRL 录用、单关节、带臂）；MoE 2026（预印本、代码公开、只有后腿双失效一种组合）；Liu 2025（RA-L、模型基、≤ 2 关节、部分失效）；LocoFormer 2025（CoRL、Go2-W 锁轮锁腿但只有定性演示）。比较维度：平台是否轮足 / 是否利用异类执行器冗余 / 同时故障个数 / 故障类型 / 是否测没见过的组合 / 实机次数 / 代码。

## 7. 倒排计划（以 2027-03-01 投稿为终点）

IROS 2027 在佛罗伦萨，截稿各来源写 2027-03-01（一处写 03-02），**以官网为准**；RA-L 投稿可选 IROS 展示（RAS 页面写 "IROS 2027: August 1, 2026 to April 30, 2027"，指 RA-L 录用后转会议的窗口）。2027 春节是 2 月 6 日。

| 截止日 | 必须为真的事 | 不成立时怎么办 |
|---|---|---|
| **12-14** | gap 锁定为"≥ 2 个腿执行器失效（+ 轮腿冗余）"，写下 C1 的判据；评测基准冻结（160 种坏法、指标、种子、训练 / 测试组合划分）；F1 写成 0.5 页草稿；**Go2-W 底层权限与吊架核实**；对 §6.4 的 6 篇做逐项对比表 | 实机不可行 → 目标改为"仿真 + 有限实机"，并提前告诉导师 |
| **12-28** | 方法候选 ≤ 2 个，每个写清"想法一句话 + 淘汰判据"；K2 故障训练版、已发表方法复现、M3/M4 补种子全部开训 | 想不出可命名的想法 → 按[科研流程](../method_notes_gap_finding.CN.md)先跨领域调研（控制分配、过驱动多旋翼、功能冗余），不进入调参 |
| **01-18（生死线）** | 方法 v1 三个种子按事先阈值赢最强基线（含没见过的组合）；实机吊架上用健康策略跑通故障注入脚本 | 不赢 → 转"首个轮足多故障系统研究 + 分解 + 机理 + 实机"的分析型论文（RA-L 也收此类，但分量低一档） |
| **02-01** | 方法冻结；消融、5 种子主表、组合泛化完成；**实机全部做完（春节前）** | 实机没做完 → 只保留已完成的条件，不补做 |
| 02-05 ~ 02-13 | 春节缓冲：只写作 | |
| **02-15** | 全文初稿 + 全部图表 + 视频粗剪，交导师 | |
| **02-22** | 按导师意见改完；引文全部核对；补充材料 | |
| **03-01** | 投稿 | |

另：本科毕业论文的时间节点（未知，问导师）应与此对齐——毕业论文可以用同一套实验，但答辩时间可能要求更早出结果。

## 8. 写作教训 10 条（附范文原文）

1. **标题："名字: 能力 via / with 机制"。** "LocoFormer: Generalist Locomotion via Long-context Adaptation"；"Learning Fault-Tolerant Locomotion with Adaptive Gait Timing"；"GRAM: Generalization in Deep RL with a Robust Adaptation Module"。不要只写方法名或只写领域。
2. **引言第一段四步：背景 → 具体问题 → 现有做法哪里不够 → 本文。** GRAM 用两句对称句立起 gap："learn to identify and adapt to the current environment dynamics to achieve the best performance, but this adaptation is only reliable for the range of in-distribution (ID) scenarios seen during training."（§I, p.3），紧接着鲁棒方法 "at the cost of conservative performance in ID environments."
3. **把 gap 写成一句"交点 / 矛盾"。** FT-WBC："Existing fault-tolerant control methods mainly focus on locomotion alone, leaving the coupled problem of whole-body stability and arm reachability in fault-tolerant loco-manipulation largely unaddressed."（摘要 p.1）。我们的对应句应是"纯腿容错 vs 轮足的异类冗余"。
4. **点名对手的具体设计，而不是泛泛说"现有方法不足"。** Gravina："many prior approaches implicitly constrain locomotion under failure, either by relying on predefined gait generators for healthy legs or by discouraging the use of faulty legs."（§I, p.1）；CTS："the policy network itself is not updated"（§I, p.1–2，批评 ROA）。
5. **贡献条目 = 粗体名词短语，并与章节 / 消融一一对应。** Liu："Real-time localization of multiple faulty joints."（§I, p.2）；Kim 三个部件 = 三条贡献 = 表 II 的三列。不要把"做了很多实验"单列为贡献（CTS、L2T 的反例）。
6. **实验开头列研究问题，后面小节按序回答。** Liu："Can GRUFD accurately detect the location of faulty joints? Can FTC accurately estimate the torque retention rate? Are both GRUFD and FTC indispensable? How versatile is the proposed GRUFD-FTC control scheme?"（§V, p.5）；SAC-Loco 的 Q1–Q4。
7. **一句话交代公平性。** CTS："all the methods above were trained within asymmetric actor-critic framework under the same training configuration detailed in Section III-B, and use the same network scale and random seeds."（§IV-A, p.5）；DreamFLEX："Each method described above was trained within the same simulation environment, utilizing a uniform curriculum strategy and failure mechanism."（§III-A, p.4）。
8. **故障模型方程放正文，配一张示意图。** DreamFLEX 用式 (3)（目标角裁剪 = 锁死）、式 (4)（力矩乘系数 = 变弱）和 Fig.3 一张图讲完，读者一分钟能复现；反例：Hou 没有写注入方程，FT-WBC 放在附录。
9. **样本量写进句子，"±" 说明是什么。** Cully："we ran our adaptation step 5 times for each of 8 independently generated behavior-performance maps"（p.2）；Gravina："For a fair comparison, we performed five independent training runs for each variant."（§IV-B, p.5）。反例：GRAM 终稿 Table III 的 "±" 没说明种子数（v1 里有）。
10. **坦白不能声称的东西，失败率照实报告。** L2T："we do not claim that L2T outperforms TSL in final policy quality"（p.6）；Liu 把检测器失败写进正文（"the GRU-based detector failed to identify any faulty joints because the degradation was too subtle"，§V-B, p.8）；RMA 写明为保护硬件对明显失败的基线只跑两次。反例：FT-WBC 把实机 9/20 的成功率解释为 "survival-first" 设计取向——可以解释，但数字必须同时给出。

另两条结果措辞：先下结论再给数（DreamFLEX "FEMNet improves the tracking performance up to 36.49% on average"，p.5）；按条件列出数字而不是只给平均（CTS "improvements of 17.85% on slopes, 19.12% on rough slopes, 7.9% on stairs, and 21.85% on discrete obstacles"，p.6）。

## 9. 覆盖缺口与可信度

- FT-Net（RA-L 2023）拿不到合法全文，只有题录卡。没找到 ETH 或 Go2-W / B2-W 的 RA-L / T-RO 轮足 RL 论文（检索不完整：Semantic Scholar 与 arXiv API 限流），以 Jiang 2025（LimX W1 + 臂）替代。
- 公开评审一篇也没拿到（见 §1 注）；"审稿人想要什么"全部是判断。
- 每张卡由主编者用脚本核对全部英文引文（与自己重新抽取的 PDF 文本逐字比较），并按页抽查 ≥ 3 条关键事实，结果见 [_VERIFY_LOG](cards/_VERIFY_LOG.CN.md)。未通过的引文都属于外部来源（arXiv 注释、项目页、GRAM v1）或跨行断词，已逐条说明。
- 表格里的数量（页数、图表数、篇幅分配）来自代理的粗估，主编者只核了页数与部分数字；篇幅占比误差约 ± 0.3 页。
- Saving the Limping、Hou、Kim 的表格数字有部分来自打乱的文本抽取（卡里已标"请核"），不影响本文结论。
- 本文没有运行任何实验、没有连接服务器、没有提交。
