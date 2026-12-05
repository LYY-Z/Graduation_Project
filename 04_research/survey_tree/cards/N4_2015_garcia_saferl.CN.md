# 2015｜A Comprehensive Survey on Safe Reinforcement Learning
- 作者与单位：Javier García、Fernando Fernández（Universidad Carlos III de Madrid，西班牙）。编辑 Joelle Pineau。单位来自全文首页。
- 出处与状态：正式发表。Journal of Machine Learning Research 16 (2015) 1437–1480（2013-12 投稿，2014-11 修改，2015-08 发表），开放获取。
- 链接：正式版 https://jmlr.org/papers/v16/garcia15a.html（链接按 JMLR 命名规则写出，未逐字核对）；无 arXiv 版（未见）。
- 全文获取：已读全文（JMLR PDF，pdftotext 提取，共 44 页含参考文献；下文"PDF 页"= 期刊页码 − 1436）。
- 覆盖范围：覆盖 2015 年以前的"安全强化学习"（Safe RL，学习过程中或部署时既要拿高回报、又要避免危险状态的 RL）。按"改优化目标"与"改探索过程"两大类整理。几乎全是离散/小规模 MDP（马尔可夫决策过程，RL 的标准数学模型）和直升机悬停之类的任务。**不覆盖**控制论里的安全工具：Lyapunov、控制障碍函数（CBF）、可达性分析、Simplex/运行时保证都没有出现。不讲足式机器人。
- 本卡读法：精读 §1–§2（分类）、§3.1、§3.3、§4 开头、§4.1.3.1（"不确定时向老师求助"）、§5（讨论与开放问题）、§6；略读 §3.2、§3.4、§4.1.1–4.1.2、§4.1.3.2–3。

## 1. 这篇综述怎么给方法分类
- 第一类：**改优化目标**（§3）。§3.1 最坏情况准则（worst-case / minimax：只看最坏结果；分为环境固有随机性 §3.1.1 和 MDP 参数不确定 §3.1.2，后者就是"鲁棒 MDP"）；§3.2 风险敏感准则（指数效用、回报−λ×方差、进入错误状态的概率）；§3.3 约束准则（约束 MDP：在满足约束的策略里找最优，含"保持可遍历性 ergodicity"，即总能回到初始状态）；§3.4 其他（VaR、Sharpe 比、回报分布）。
- 第二类：**改探索过程**（§4）。§4.1 引入外部知识：§4.1.1 用先验初始化、§4.1.2 从示范学策略（离线、所以安全）、§4.1.3 老师建议（§4.1.3.1 学习者在"没把握/没见过"的状态向老师求助；§4.1.3.2 老师主动接管；§4.1.3.3 两者混合）；§4.2 风险引导的探索（用 TD 误差波动、熵等作为风险指标来引导探索）。
- 对应领域 id：§3.3 → **S1**；§3.1–§3.2、§4.2 → **S2**；§4.1.3（老师在危险时接管）→ **S4 的雏形**（有"监控 + 回退"的结构，但回退者是人或简单控制器，没有任何"已验证"保证）；§4.1.3.1 中"按与已知状态的距离判定风险"→ 接近 N5 的 U3/U5（输入层 OOD 检测 + 回退）。S3、S5、S6 基本空缺（只有"模型基方法"的泛泛讨论）。
- 对应主树：S1/S2 → M9；§3.1.2 鲁棒 MDP → M3；§4.1.2 示范学习 → M13（只沾边）；"未知状态 = 危险"的风险度量 → M10。

## 2. 方法族与代表论文
| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| S1 约束 MDP / 拉格朗日 | §3.3：在"安全策略空间"里最大化回报；约束可以是回报下限、方差上限、保持可遍历性；可用拉格朗日法把约束问题变成无约束问题 | Geibel, "Reinforcement learning for mdps with constraints", ECML 2006；Moldovan & Abbeel, "Safe exploration in markov decision processes", ICML 2012；Kadota et al. 2006（题目链接未核） | 仍在研究。Table 3 的评价：直觉上最自然，但"许多问题计算上不可解"；阈值难选；不能阻止短期致命后果（见 §3） | 需要阈值；"保持可遍历性"类方法需要已知或学到的 MDP 模型（§5.1.3 原文："the risk related to the ergodicity requires the model of the MDP to be known or learned"，p.27） |
| S2 风险敏感 / 最坏情况准则 | §3.1 最大化最坏情况回报；§3.2 指数效用、均值−方差、进入错误状态的概率；§4.2 用 TD 误差或熵当风险指标来引导探索 | Heger, "Consideration of risk in reinforcement learning", ICML 1994；Mihatsch & Neuneier, "Risk-sensitive reinforcement learning", Machine Learning 49(2-3), 2002；Geibel & Wysotzki, "Risk-sensitive reinforcement learning applied to control under constraints", JAIR 24, 2005；Gehring & Precup, "Smart exploration in reinforcement learning using absolute temporal difference errors", AAMAS 2013 | 理论较成熟（有收敛结果），但多数只在网格世界或小规模离散 MDP 上验证。缺点：minimax 过分悲观；方差不等于风险；风险函数要靠反复进入危险状态才能学准 | 多数要求离散、有限状态；风险函数要等学准后才有用 |
| S2/M3 参数不确定下的鲁棒 MDP | §3.1.2：在一组可能的转移矩阵里按最坏者优化，"robust control community" 的思路 | Nilim & El Ghaoui 2005（链接未核）；Tamar, Xu, Mannor, "Scaling Up Robust MDPs by Reinforcement Learning", arXiv:1306.6189, 2013 | 只作简述 | 需要事先给出"不确定集合"（可能的模型集合） |
| S4 雏形：老师 / 求助式回退 | §4.1.3：学习者在没把握或"没见过"的状态向老师求助；也可以由老师主动接管。Geramifard 等假设有一个 safe(s,a) 函数，判定不安全时执行老师（假设安全）的动作 | Clouse, "On integrating apprentice learning and reinforcement learning", 技术报告 1997；García & Fernández, "Safe exploration of state and action spaces in reinforcement learning", JAIR 45:515–564, 2012；Geramifard et al., "Intelligent cooperative control architecture...", J. Intell. Robot. Syst. 72(1), 2013；Hans et al., "Safe Exploration for Reinforcement Learning", ESANN 2008 | 仍在研究；作者认为求助式方法能"自动检测风险并按需求助"，但只能看到短期风险（Table 3） | 需要一个可用的老师（人或简单控制器）；Geramifard 类方法需要已知或部分已知的系统模型（见 §3 引文） |
| （S6 空缺） | 无认证、验证方法；只指出风险定义五花八门、难以建基准（§5.1.3） | — | — | — |
| M13 示范学习（沾边） | §4.1.2：用老师示范学一个动力学模型，再离线求策略，所以"安全" | Abbeel, Coates, Ng, "Autonomous helicopter aerobatics through apprenticeship learning", IJRR 29(13), 2010 | 有真机（直升机）成功案例 | 性能受示范质量限制；示范没覆盖的状态不知怎么办 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| S2, L2 | "In general, the minimax criterion is too restrictive as it takes into account severe but extremely rare events which may never occur" | §3.1.1, p.9 | 只按最坏情况设计会过度保守（和"域随机化范围设太大导致保守"是同一类问题）。 |
| S1, L5 | "Second, they do not prevent the fatal consequences in the short term." | §3.3, p.15 | 按"期望值"施加约束，挡不住某一步立刻发生的灾难（比如一次摔倒）。 |
| S2, L9 | "it is impossible to completely avoid undesirable situations in high-risk environments without a certain amount of external knowledge (that is, not coming from interaction between the agent and the system): the use of random exploration would require an undesirable state to be visited before it can be labeled as undesirable." | §4, p.15 | 纯靠试错，必须先撞上危险才知道它危险；想避免，就必须引入外部知识。 |
| S1, L9 | "Unfortunately, many risky domains are not ergodic. For example, our robot helicopter learning to fly cannot recover on its own after crashing." | §3.3, p.14 | 很多真实系统出事后回不来（摔坏了），所以"总能回到初始状态"这个假设往往不成立。 |
| S4, L10 | "The main drawback of most of these approaches is that the risk is detected on the basis of the current state ... and it may be too late to react." | §5.2.2, p.32 | 求助式方法只看当前状态，等发现危险时可能已经来不及；需要能提前预判。 |
| S2, L10 | "The study of risk metrics easily generalizable to arbitrary domains is still an open issue in Safe RL." | §5.2.1, p.31 | 还没有通用的"风险度量"；作者看好"对该状态了解多少"这一类度量。 |
| S6, L6 | "Table 2 shows the wide variety of forms of risk considered in the literature. This makes the drawing up of a benchmark problem difficult" | §5.1.3, p.27 | 各论文对"风险"的定义不同，难以设计统一基准。 |
| S5, L4 | "they generally have trouble scaling to tasks with many state and action variables due to the curse of dimensionality." | §5.1.1, p.25 | 模型基安全 RL 扩展不到高维系统（"维数灾难"：维度一多，计算量爆炸）。 |
| L3 | "much fewer approaches address problems with continuous or large state and action spaces" | §5.1.2, p.27 | 当时能处理连续高维状态和动作的方法很少，而足式机器人正是这种情况。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| S4/U5, L9 | "this should be carried out in combination with an automatic risk detection mechanism (able to detect immediate and/or long term risk situations from the early steps in the learning process) and abandoning the goal in order to ensure the safety of the agent (e.g., asking for help from a teacher)." | §5.2.5, p.34 | 只要探索不受约束，就该配一个"自动风险检测器"：检测到风险就放弃当前任务、交给安全的一方。这已经是"监控器 + 回退"的思路。 |
| S2, L10 | "The combination of immediate and long term risk detection mechanisms is still an open issue in Safe RL." | §5.2.2, p.33 | 要同时检测"马上要出事"和"长期会出事"两种风险。 |
| S4 | "The mechanism for risk detection should be automatic and not based on the intuition of a human teacher." | §5.2.3, p.33 | 风险检测要自动化，不能靠人凭感觉判断什么时候接管。 |
| S5, M14 | "Having such a model is a useful entity for Safe RL: it allows the agent to predict the consequences of actions before they are taken, allowing the agent to generate virtual experience." | §5.2.4, p.34 | 有了动力学模型就能"先预演再行动"，作者认为建模是安全 RL 的关键方向（这正是后来预测安全滤波器的基础）。 |
| L1, L9 | "It has been shown that parameters learned in simulation often do not translate directly to reality" | §6, p.35 | 仿真里学到的参数不能直接用于真机，所以需要能在真机上安全学习的算法，以减少损坏、延长机器人寿命。 |

## 5. 与上一篇综述相比
由主编者补。

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- **"没见过就求助"的回退触发**：原领域做法：PI-SRL 等方法用"当前状态与已知安全状态库的距离"当风险；距离超过阈值就交给老师执行（§4.1.3.1, p.20："Certainly, humans benefit from help when they are in novel or unknown situations. The authors use a case-based approach to detect such situations."）。→ 解决：学习者在陌生状态下乱动造成的损坏。→ 搬到足式需要：一个可信的"老师"（例如模型基控制器或保守的站立/趴下策略），以及高维本体感知状态下有意义的距离或新颖度度量；作者自己也指出，阶跃式阈值"may be too late"，应改为渐进式风险（p.20）。→ 对应 L10、L9、M11F。
- **把"检测风险 + 放弃任务 + 交出控制"当作探索的标配**（§5.2.5）：→ 解决：真机试错风险。→ 前提：能提前（而不只是在当前状态）预判风险，否则来不及（§5.2.2）。→ 对应 L9、L5。
- **区分"短期致命"与"长期期望"两类约束**：约束 MDP 只管期望值，挡不住一步致命的事件（§3.3）。→ 对足式的启示：摔倒、关节超限属于短期致命事件，单靠 CMDP/拉格朗日奖励约束不够，需要逐步检查的硬机制。→ 前提：能写出"失败集合"（如机身高度、姿态角阈值）。→ 对应 L5。
- **可遍历性（能否回到起点）作为安全定义**：→ 足式里对应"跌倒后能否自己站起来"。作者指出直升机坠毁后不可恢复（§3.3）。→ 可借鉴为"只允许进入还能自恢复的状态"，但需要已知或学到的模型来判定。→ 对应 M11F、L9。
- **足式提及统计**：在 txt 中搜索 legged / quadruped / walking / hexapod / locomotion，均为 **0 次**；只有 "humanoid" 1 次（§4.1.3.2, p.22，Aldebaran Nao 人形机器人由人类老师给奖励）。这篇综述完全没有涉及接触丰富的高维运动系统。
- **空白说明**：没有 Simplex/已验证的回退控制器、CBF、HJ 可达性、Lyapunov 稳定性（全文搜索 lyapunov/barrier/reachab/shield/backup/fallback/simplex 均无命中）；没有执行器故障；没有不确定性量化（只有"已知/未知状态"这种粗粒度的知识度量）。

## 7. 可信度标注
- 全部引文来自 JMLR PDF 的 pdftotext 输出（R_ 版本阅读顺序，页码按换页符计算，并与期刊页脚对照：PDF 页 = 期刊页 − 1436）。作者名中的重音字符在提取时乱码，含这类字符的引文用 "..." 省略。
- Table 2/Table 3 在提取时排版错乱，第 2 节中关于 Table 3 的评价是根据可读部分概括的，没有直接引用。
- JMLR 正式版 URL 按 JMLR 的命名规则写出，没有点开核对。
- 代表论文均来自本综述的参考文献表；标"链接未核"的只核到作者和年份。
