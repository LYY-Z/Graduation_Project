# PAPER_FACTS：2026-12-22 精简版组会 PPT 的事实卡与出处对照

范围：8 篇论文（ReLimb、MASA、ROLT、Higher-Order、MASQ、MASH、JAT、COMPOSER）的发表信息与内容事实，以及 PPT 每页数字的出处。

## 0. 出处写法与核实方式

- **LIT** = `06_reports/2026-12-18_literature_and_motivation_full.CN.md`（行号为文件行号）
- **ARCH** = `06_reports/2026-12-21_legshare_policy_architecture.CN.md`
- **FC** = `06_reports/advisor_deck_2026-12-21/FACTCHECK_REVIEW.md`
- **SR** = `06_reports/2026-12-19_survey_report_short.CN.md`
- **HB** = `02_learning/research_handbook.CN.md`
- 网页核实日期：2026-12-21。读法：用网页抓取工具打开下面写明的页面，页面内容由抓取工具中的小模型摘要后返回（所以作者名单、标题以页面摘要为准；引号内的原文片段是抓取返回的，未逐字对 PDF）。
- 发表信息以 **Crossref 记录**（api.crossref.org，出版方登记的会议名与日期）加 **arXiv 摘要页** 为依据。IEEE Xplore 页面本次抓取返回空内容，没有用作依据。
- "旧记录"指 LIT 与 §5.2 中的写法。

## 1. 发表信息核实（逐篇）

| 论文 | 完整标题 | 作者（页面顺序） | 发表处与时间 | 链接 | 打开了哪些页面 | 与旧记录 |
|---|---|---|---|---|---|---|
| ReLimb | ReLimb: Recovering Locomotion After Limb Loss with One Policy on a Wheel-Legged Robot | Zong Chen, Fei Pan, Xuebin Li, Xiang Zou, Yifei Jiang, Zhifei Teng, Bo Feng, Min Li, Zhouping Yin, Yiqun Li | arXiv 预印本，仅 v1，2026-12-05；Comments："7 pages, 5 figures. Preliminary version; the complete paper will follow in a later revision"；无期刊信息 | https://arxiv.org/abs/2612.08960 | arXiv 摘要页 | 一致 |
| MASA | Learning Continuous Control with Geometric Regularity from Robot Intrinsic Symmetry | Shengchao Yan, Baohe Zhang, Yuan Zhang, Joschka Boedecker, Wolfram Burgard | **ICRA 2024**（2024 IEEE International Conference on Robotics and Automation，登记日期 2024-05-13，IEEE）；arXiv v1 2023-06-28，v2 2024-03-18，Comments "accepted by ICRA 2024" | https://arxiv.org/abs/2306.16316 ；DOI https://doi.org/10.1109/ICRA57147.2024.10610949 | arXiv 摘要页；`api.crossref.org/works/10.1109/ICRA57147.2024.10610949` | 一致（旧记录的 DOI 本次由 Crossref 证实） |
| ROLT | Generalized Locomotion in Out-of-distribution Conditions with Robust Transformer | Lingxiao Guo, Yue Gao | **IROS 2025**（2025 IEEE/RSJ International Conference on Intelligent Robots and Systems，登记日期 2025-10-19，IEEE）；arXiv v1 2025-07-05，arXiv 页面不写会议 | https://arxiv.org/abs/2507.04039 ；DOI https://doi.org/10.1109/IROS60139.2025.11247492 | arXiv 摘要页；`api.crossref.org/works/10.1109/IROS60139.2025.11247492` | 一致。12-18 重开 arXiv 页面时没有会议字样，是沿用 12-17 记录；本次 Crossref 直接证实 |
| Higher-Order | Higher-Order Morphology Priors for Quadruped Reinforcement Learning Under Actuator Degradation | Derek You, Zafir Shamsi, Keqin Wang, Christine Allen-Blanchette | arXiv 预印本，仅 v1，2026-10-07；Comments："Accepted to IROS Workshop BLPC 2026"，即**研讨会稿，不是主会论文** | https://arxiv.org/abs/2610.10934 | arXiv 摘要页 | **不同**：12-18 的记录写"页面上没有 IROS 或 BLPC 字样，出处未核实"（LIT:1450 附近、核对更正表第 23 行）；本次直接读摘要页，Comments 栏有这句，所以研讨会接收可以写 |
| MASQ | MASQ: Multi-Agent Reinforcement Learning for Single Quadruped Robot Locomotion | Qi Liu, Jingxiang Guo, Sixu Lin, Shuaikang Ma, Jinxuan Zhu, Yanjie Li | arXiv 预印本，v1 2024-08-25，v2 2024-10-17；无 Comments 与期刊信息。**不是 ICML 主会论文**（任务说明：曾在 ICML 2025 附属活动 New In ML 以海报展示；这一条本次没有另行上网核实，来自任务说明） | https://arxiv.org/abs/2408.13759 | arXiv 摘要页 | 一致（旧记录写 v2；摘要页 v2 是当前版本） |
| MASH | MASH: Cooperative-Heterogeneous Multi-Agent Reinforcement Learning for Single Humanoid Robot Locomotion | Qi Liu, Xiaopeng Zhang, Mingshan Tan, Shuaikang Ma, Jinliang Ding, Yanjie Li | arXiv 预印本，仅 v1，2025-08-14；无 Comments 与期刊信息；**未查到正式发表版本** | https://arxiv.org/abs/2508.10423 | arXiv 摘要页；一次网页检索（题目整句，无个人信息）；Crossref 按题目检索一次（返回 3 条无关结果） | 一致。"未查到"只表示这两个检索没有命中，不等于确认没有发表 |
| JAT | JAT: Reinforcement Learning with Joint-Aware Transformer for Hexapod Damage Locomotion | Jialei Li, Yang Yang, Weien Zhou, Wei Peng, Yue Gao, Wen Yao, Tingsong Jiang | **IJCNN 2026**（2026 International Joint Conference on Neural Networks，IEEE，登记为 2026 年 6 月） | https://doi.org/10.1109/IJCNN69854.2026.11729603 | `api.crossref.org/works/10.1109/IJCNN69854.2026.11729603`；IEEE Xplore 页面（`ieeexplore.ieee.org/document/11729603/`）抓取返回空内容 | 一致（旧记录来自 PDF 版权页，本次 Crossref 证实） |
| COMPOSER | COMPOSER: Scalable and Robust Modular Policies for Snake Robots | Yuyou Zhang, Yaru Niu, Xingyu Liu, Ding Zhao | **ICRA 2024**（登记日期 2024-05-13，IEEE）；arXiv v1 2023-10-02，Comments "7 pages, 5 figures" | https://arxiv.org/abs/2310.00871 ；DOI https://doi.org/10.1109/ICRA57147.2024.10611040 | arXiv 摘要页；`api.crossref.org/works/10.1109/ICRA57147.2024.10611040` | 一致 |

PPT 上的写法：ReLimb、MASQ、MASH、Higher-Order 写"预印本"（Higher-Order 另注明页面写明被 IROS 2026 研讨会 BLPC 接收）；MASA、COMPOSER 写 ICRA 2024；ROLT 写 IROS 2025；JAT 写 IJCNN 2026。没有"发表信息未查到"的论文，MASH 写"未查到正式发表"。

## 2. 八张事实卡（内容字段）

字段对应 PPT 上的 6 个条目。"原文未写"照记录写，没有补。

### 2.1 ReLimb

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 轮足机器人失去轮、小腿或整条腿后，质量与惯量改变，不再镜像对称；一个策略恢复运动 | LIT:190、LIT:1367–1380（D1 ③） |
| 动机 | "每个左腿损伤在右侧有孪生"；该句 12-18 重开原文时**未取回**，沿用旧记录；无组合数或训练效率的句子 | LIT:190、LIT:1367–1380（D1 ② ⑦） |
| 任务设置 | 轮足 16 电机；肢体截断 1–4 级加单电机 limp；一到四条腿；在线失效标志；损伤后 2–7 秒、7–12 秒各前进至少 0.25 米；仿真加实机 | LIT:191 |
| 方法 | 整机 MLP；输出与镜像输入的输出取平均（左右等变）；PPO；单腿损伤只练左侧；训练时有教师引导，部署无教师 | LIT:192、核对更正表第 10 行（LIT:1671 起） |
| 效果 | 56 类展开 448 个条件，主表 5 个种子 95.8%±1.4%；消融（3 个种子）镜像平均 72.9%、两侧差 0.0，镜像增广差 1.7 点，不处理对称差 20.0 点；实机 22 次，其中 8 次行驶中拔线 | LIT:193 |
| 局限 | 自称初步版本（arXiv 页面 Comments）；整机网络，无逐腿共享；是否测过任意电机子集原文未给；成功判据与我们不同 | LIT:197；arXiv 页面 |
| 与我们 | 相近：平台、16 电机、行驶中、多电机、在线标志；其镜像平均 = 我们的对照臂 R18MSYM（只复现了镜像平均与镜像对共用噪声两个部件）。不同：故障单位是肢体截断，无逐腿共享 | LIT:196–197；FC 第 7 条 |
| 架构图 | 观测（含 16 个标志）→ 整机 MLP；观测 → 镜像 → 同一个 MLP → 镜像回来；两路输出取平均。依据 LIT:192 "输出与镜像输入的输出取平均" | **把握中等**：教师引导没有画；"镜像回来"来自"取平均使输出左右等变"的一般做法，原文摘录里没有逐字写 |

### 2.2 MASA

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 连续控制里机器人有对称结构，普通网络没有利用 | LIT:1116–1129（A1 ③） |
| 动机 | 多智能体里的参数共享 "drastically reduces the optimization space and speeds up the learning process"（引言） | LIT:204、LIT:1116–1129（A1 ②） |
| 任务设置 | 5 个任务（人形、A1、Ant、TriFinger 等），无故障；人形 2、A1 2、TriFinger 3、Ant 4 个智能体（附录 Table III）；Isaac Gym 仿真，TriFinger 有离线学习的真机评估 | LIT:205–207；A1 ⑤ ⑦ |
| 方法 | 机器人分成对称部件，每部件一个智能体，共用一套策略；每个智能体拿到整机观测变换到自己坐标系的版本；不用腿编号；集中式 critic；多智能体 PPO | LIT:206；A1 ④ ⑦ |
| 效果 | 同预算优于单智能体基线，5 个种子，只有曲线；"共享但不变换"失败（IV-A2 "cannot guarantee meaningful results at all"） | LIT:207 |
| 局限 | 需要结构与变换的领域知识；无故障；A1 只分 2 个部件 | LIT:1116–1129（A1 ⑦ 全文复核）、LIT:211 |
| 与我们 | 相近：共用策略并把观测变到部件视角，核心设计基本相同（LIT:210 记为"确定事实"）。不同：无故障、多智能体 PPO | LIT:210–211 |
| 架构图 | 整机观测 → 变换到部件 i 的视角 → 共用策略（同一套参数）→ 动作；集中式 critic 训练用 | **把握较高**；"变换"在原文是循环移位、旋转或反射，图中画成一个框 |

### 2.3 ROLT

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 分布外条件下的泛化；摘要/引言："it's time-consuming to simulate all the situations that robot may encounter in the real world"（p.2） | LIT:1227–1240（A9 ③ ⑦） |
| 动机 | III-A："once a leg has a calf joint broken, ... the fault-tolerant experience mastered by this leg could be transferred to other legs" | LIT:218 |
| 任务设置 | A1 训练只含健康加右前腿小腿锁死，测左前、右后、左后；六足训练 3 个单关节，测 9 个没练过的（力矩置零）；Go1 实机零样本 | LIT:219、LIT:221 |
| 方法 | 每腿一个 token（含 10 步历史、指令、IMU），加"动作 token"代替位置编码，另有高程图 patch token；2 层 Transformer；单个 PPO；无观测重表达；腿 token 是否共享权重原文未明说 | LIT:220；核对更正表第 9 行 |
| 效果 | 六足：ROLT 9 例都是 20.0 秒不摔，RMA 7 例提前摔倒（Table II，12-18 由 8 更正为 7，学生提供 PDF 读图确认） | LIT:221；A9 ⑤ |
| 局限 | 每次一个关节；种子数、故障时刻原文未写；故障测试无普通 MLP 对照 | LIT:221、LIT:225 |
| 与我们 | 相近：一条腿的容错经验迁移到其他腿的动机。不同：单关节、仅测试时未见、无重排、无轮 | LIT:224–225 |
| 架构图 | 腿 token ×4、动作 token、地形 patch token → 2 层 Transformer → 关节动作 | **把握中等**：token 内部构成只写了名称；是否共享权重原文未明说，图里没有画共享标记；图上画 4 个腿 token 是示意（A1 四腿；六足为 6 条） |

### 2.4 Higher-Order

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 不加专门故障机制，仅靠表示能否对退化鲁棒 | LIT:233、D7 ③（LIT:1450–1463） |
| 动机 | "rather than adding dedicated fault-handling mechanisms, can robustness emerge simply from how the quadruped is represented in the policy?" | LIT:232 |
| 任务设置 | Go1，平地；每回合固定一对执行器：30% 健康、50% 弱（ρ 对数均匀 0.05–0.20）、20% 失效；66 对无序对中 44 训练、22 留出 | LIT:233；D7 ⑦（全文复核段） |
| 方法 | 单元复形：12 个关节为 0-cell、16 条边为 1-cell、5 个面为 2-cell；Hodge 消息传递；基线 MLP-C（整机，全局 48 维观测直接映射）、MLP-D（逐关节共享、无关节间通信）、GCN、Hodge-L | LIT:234；D7 ④ ⑦ |
| 效果 | 同预算 4 亿步、种子 11/12/13、参数匹配；D→D：回报 MLP-C 19.98、MLP-D 18.15、Hodge-F 22.40，存活 0.88/0.83/0.94；H→H：33.88、31.17、32.58；H→D：16.89、13.87、15.59 | LIT:235；D7 ⑦ 表 I、II |
| 局限 | 恰好 2 个执行器；Hodge-F 在 H→H、H→D 不如 MLP-C；Go1 无轮；每回合固定、非行驶中突发 | LIT:235、LIT:239 |
| 与我们 | 相近：留出多执行器故障组合的协议；逐关节共享只作基线且略差。不同：恰好 2 个、每回合固定、图消息传递 | LIT:238–240 |
| 架构图 | 观测 → 单元复形（12 关节、16 边、5 面）→ Hodge 消息传递 → 各关节动作 | **把握中等**：LIT 记"同一个解码器逐关节使用"未核实，图里只画到"各关节动作"；输入维数不写（48 维只确认是基线 MLP-C 的输入） |
| 附注 | "表 I、II 的退化测试列是对留出 22 对的平均"来自评价句 "Evaluation averages over all held-out pairs ..."（p.4，学生提供 PDF 全文复核） | LIT:1450–1463（D7 ⑦ 末段）；核对更正表第 43 行 |

### 2.5 MASQ

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 四足分腿协作下的训练效率与鲁棒性（鲁棒指外力推搡），无故障 | LIT:247、LIT:1130–1143 |
| 动机 | "improves training efficiency and robustness"；"allows the robot to share experiences" | LIT:246 |
| 任务设置 | Go2，仿真训练；真机平地、草地、沙地；鲁棒性测试是重击与侧踢 | LIT:249 |
| 方法 | 每腿一个智能体，四腿共用一个 actor，全局 critic（73 维输入、4 个价值输出），MAPPO（CTDE）；每腿 35 维观测含腿编号 one-hot 和相位偏移；无坐标变换 | LIT:248；A2 ④ |
| 效果 | 对"PPO 师生基线"画训练曲线，无数字，没明说同预算 | LIT:249 |
| 局限 | 无故障；腿编号而不是重排；actor 输入原文有两种描述；无代码 | LIT:253；A2 ④ |
| 与我们 | 相近：四腿共用一个 actor、训练效率动机、Go2 系平台。不同：无故障、腿编号、MAPPO | LIT:252–253 |
| 架构图 | 4 个"腿 i：35 维观测" → 共用 actor → 4 个腿动作；全局 critic 训练用 | **把握中等**：actor 输入在原文有"4×35 拼接"与"各自观测加共享量"两种描述，图按"每腿 35 维输入、共用 actor"画 |

### 2.6 MASH

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 人形全身多肢体协作训练慢，无故障 | LIT:261、LIT:1144–1157 |
| 动机 | "MASH accelerates training convergence and improves whole-body cooperation ability"（摘要） | LIT:260 |
| 任务设置 | 人形 BanXing，无故障；同样 3000 回合（每回合 48 步）；真机只有一个稳定步态 | LIT:262–263；A3 ⑤ |
| 方法 | 两腿共用一个 actor（每腿 32 维观测含 2 维 one-hot），两臂共用另一个 actor（26 维）；MAPPO；集中式 critic 106 维；无变换 | LIT:262；核对更正表第 4 行 |
| 效果 | 对单智能体 PPO，达到收敛的迭代数 1306 对 1661、1017 对 1238（基线按回合训练、收敛按迭代数报告，口径不一致）；种子数未写 | LIT:263；核对更正表第 5 行 |
| 局限 | 口径不一致；种子数未写；无故障；真机无对基线对照 | LIT:263、LIT:267 |
| 与我们 | 相近：同类肢体共用 actor、加速训练动机。不同：人形、无故障、两腿共用、无变换 | LIT:266–268 |
| 架构图 | 左腿/右腿观测 → 腿 actor（共用）→ 腿动作；左臂/右臂观测 → 臂 actor（共用）→ 臂动作；集中式 critic | **把握较高**（原文记录给出了分组、维数与 critic）；两个 actor 的输出只写了"腿动作""臂动作" |

### 2.7 JAT

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 摘要（p.1）："Universal control policies often fail under local actuator damage because failure changes the effective action space and weakens credit assignment."；损伤状态 "often not directly observable" | LIT:1241–1264（A10 ② ③） |
| 动机 | 相关工作（p.2）："Classical approaches (gait switching, CPGs, and rule-based control) handle limited failure patterns but scale poorly as damage combinations grow"；原文没有"跨腿迁移"或"组合多所以共享"的句子 | LIT:274–275；A10 ② |
| 任务设置 | 六足 18 关节；锁死或零力矩；训练与测试同时 1–3 个关节，限同一条腿，双损伤只出现在相邻胫节与股节，30 种位置模式 × 2 种模式 = 60 种；MuJoCo 仿真加 JetHexa 实机（三执行器：LF 锁死、LM 锁死、LR 失效）；行驶中是否突发原文未写 | A10 ③ ⑤ ⑦；LIT:150、LIT:274–275 |
| 方法 | 仅编码器交叉注意力，每个执行器一个 token；查询 = 当前关节状态与基座状态；键 = 形态邻接 + 损伤掩码；值 = 过去 5 步的关节状态、动作、基座状态；3 层、嵌入 128、1 个头；MLP 解码为关节动作；PPO 6M 步、3 个种子；训练给损伤掩码，部署由规则模块推断（阈值 0.1，准确率 75.56%，召回 80.18%） | A10 ④ |
| 效果 | Table III（成功 = 400 步内走完 8 米）：MLP 2.73%、因果 Transformer 65.57%、JAT-w/o-T 76.50%、JAT-w/o-S 74.86%、JAT 80.33% | A10 ⑤ |
| 局限 | 损伤限同一条腿；原文没有留出组合的说明；失效位置推断准确率 75.56%；摘要称能泛化到其他腿式平台，正文无对应表 | LIT:275–276；A10 ⑤ |
| 与我们 | 相近：零力矩、同时多个、一个网络处理全部关节、实机。不同：六足、限同一条腿、无按腿重排、无前后标志、无对称；按腿共享原文未说明 | LIT:274–275；A10 末 |
| 架构图 | 查询/键/值三路输入 → 交叉注意力编码器（3 层）→ MLP 解码 → 关节动作；部署时规则模块推断失效位置写入损伤掩码 | **把握较高**（A10 ④ 给出较完整描述） |

### 2.8 COMPOSER

| 字段 | 内容 | 出处 |
|---|---|---|
| 问题与挑战 | 蛇形机器人关节多，集中式策略训练困难（"Training a centralized policy ... can be highly inefficient"） | LIT:1213–1226（A8 ② ③） |
| 动机 | 假设 1（IV）："the modular policy ... can improve learning efficiency"；另两条假设：对单个执行器故障的策略级鲁棒性、对不同关节数的泛化 | A8 ② ⑥ |
| 任务设置 | 训练无故障；测试 8 个智能体里 1 或 2 个动作置零（每回合开头随机选）或 1 个观测置零；仿真（改自 SomoGym）；3 个种子，每场景 100 回合 | A8 ⑤ |
| 方法 | 每个关节一个智能体，策略共享（θ shared by all agents）；局部观测加自注意力通信；MAPPO 框架；另有想象策略（图中未画）；无坐标变换 | A8 ④ ⑦ |
| 效果 | 成功率 0/1/2 个动作故障：PPO .51/.28/.17，MAPPO .76/.52/.28，COMPOSER .90/.55/.33 | A8 ⑤ |
| 局限 | 最多 2 个故障；训练无故障；1 个观测故障时 PPO .35、MAPPO .44±.14、COMPOSER .39±.033，MAPPO 好于 COMPOSER；附录未读 | A8 ⑤ ⑦ |
| 与我们 | 相近：共用策略，并比较随故障个数的变化；不同：蛇形、无观测变换、故障只在测试时注入 | A8 末段比较行（LIT:1213–1226） |
| 架构图 | 各体段局部观测 → 自注意力（体段间交换信息）→ 共用策略 θ（同一套参数）→ 各体段动作 | **把握中等**：三步的先后顺序按"局部观测加自注意力通信"的一句话概括画成简图；想象策略未画；附录没读 |

## 3. 我们自己的部分：PPT 第 2–4 页的事实与出处（13 页版；原 17 页版的第 2+3 页合并为新第 2 页，原第 4 页为新第 3 页，原第 5 页删除，原第 6 页为新第 4 页）

| 页 | 内容 | 出处 |
|---|---|---|
| 2 | 轮足机器人 16 个电机（4 条腿 × 髋、大腿、小腿、轮）；行驶中任意 1–4 个电机失去力矩；共 2516 种（16+120+560+1820，算术） | ARCH:109、LIT:58、LIT:107 |
| 2 | 第 5 秒故障；失驱电机力矩为 0，关节仍可被外力带动（不是锁死） | ARCH:212（FF:642–645 的实现描述）、ARCH:232 |
| 2 | 假设策略知道哪几个电机坏了（16 个故障标志） | ARCH:74–80、ARCH:215 |
| 2 | 示意图的故障例子（左前髋、左后小腿、右前轮）= 组合 {0, 10, 13} | ARCH:90 |
| 2 | 观测 53 维；条件信息 30 维，其中最后 16 维是电机故障标志；腿网络输入 84 维（53+30+1）输出 4 维；每步对四条腿各调用一次、同一套参数；拼成 16 个动作 | ARCH:33–37、ARCH:47–75、ARCH:155–156、ARCH:163–166 |
| 3 | 右侧腿左右镜像（髋关节的量取反）、后腿前后换位；本腿永远在槽位 1：本腿、对侧、同侧另一条、对角；前后标志前 0 后 1；输出时右侧腿髋取反 | ARCH:117–126、ARCH:138–139、ARCH:164 |
| 3 | 图中 FL 与 RR 两行的顺序（FL：FL/FR/RL/RR；RR：RR/RL/FR/FL） | ARCH:94–97；FC:55（运行核对） |
| （原5，已删；一行说明见新4） | 三种网络对比：读什么、调用次数、输出、参数 198,032 / 198,032 / 208,260、噪声参数 16 / 8（镜像对共用）/ 4（②的 8 个依据：训练带 GRAM_SIGMA_TIE=1，独立代码审查确认是 8 个自由值；ARCH:190 原写“16 个，镜像对共用，有效 8 个自由值”）、左右对称 | ARCH:182–192、ARCH:157–159 |
| （原5，已删；一行说明见新4） | "不能说成只有结构不同" | ARCH:201；FC 第 2 条 |
| 4 | 开发集（357 类）、仿真平地、第 5 秒故障；成功 = 故障后保持直立且沿指令方向平均速度 ≥ 指令的一半 | ARCH:232、SR:242 |
| 4 | 10000 轮、两个种子均值：坏 2 个 .818 / .735 / .619；坏 3 个 .531 / .419 / .299 | ARCH:234；SR:246 附近（图 6 说明） |
| 4 | 长训练一次、种子不同，对称网络对共用种子 2（23499 轮）差距 +0.002 / +0.034，只能说"相同轮数下学得更快" | ARCH:235；SR:249–256 |
| 4 | 局限：只有仿真；输入路径、参数量、噪声参数也不同，公平对照正在补做 | ARCH:201、ARCH:223–230 |
| 4 | "看起来差别主要在能继续按指令行驶，而不是更不容易摔" | **来自任务说明**；记录里只有间接旁证：旧模型复算直立总数不变、继续行驶下降（SR:314、LIT:318，旧模型、单检查点、探索性）。PPT 用"看起来"措辞 |
| 2–4 | 已避免 FC 指出过的错误说法：不写"参数相同"（FC 第 2 条）、不说"读原始上下文"而说"30 维条件信息"（FC 第 8 条；PPT 中称"条件信息"，备注与讲稿未称原始）、不把前后标志说成有证据（FC 第 1 条，PPT 只写"多加 1 位"）、不称"唯一旁证" | FC |

## 4. 第 5–13 页其余数字（13 页版；论文页 5–12，关系页 13 由原 15、16 页合并，原 17 页“正在做的”不再上幻灯片，改为讲稿第 4 页与第 13 页口述）

| 页 | 数字或说法 | 出处 |
|---|---|---|
| 5–12 | 各页条目数字见第 2 节各卡 | 同上 |
| （原15，已并入13，不再有表） | 8 行"看起来相近 / 看起来不同"是各页"与我们"一行的缩写 | 第 2 节各卡"与我们"行 |
| 13 | "别人已经做了"六项：MASA（共用并变换）、MASQ（四腿共用 actor）、ReLimb（左右镜像；轮足行驶中多电机设置）、Higher-Order（留出故障配对）、ROLT（腿经验迁移动机） | LIT:210、252、196、238、224；LIT:305–306（0A.5 结论 3、4） |
| 13 | "我们可能还能补的"三项：受控对比（LIT:327 S1）、观测重排作用无消融（LIT:212、ARCH:227）、按电机定义故障"为什么重要还需论证"（LIT:372，Q1） | 同左 |
| 13 | IEEE Xplore、知网、万方未查；只写"据读到的范围" | LIT:95、LIT:380（Q9） |
| （原17，不上幻灯片，口述于4、13） | 标题“正在做的”，五项：公平对照（对照网络也直接读 30 维条件信息、噪声参数按关节类型，已在训练队列中）、消融（去掉后腿观测重排、去掉前后标志位）、每种网络补到 4 个种子、故障标志延迟/漏报/位置出错时的表现、补查文献库（实机验证视条件再定）；讲稿另加一句：之前做过一次三腿组合留出的试探，没读出见过与没见过的组合之间的差别，不作主要方向（ARCH:237、SR:283–287） | **来自主线程 2026-12-21 的指示**（队列状态与“8 个”的代码审查结论本次未自行核对）；试探结果出处见左 |

## 5. 查不到而留空的字段

- ReLimb 动机原句（"every left-leg loss has a right-side twin"）：12-18 重开未取回，PPT 写"该原句未再核对"。
- ROLT：腿 token 是否共享权重、种子数、故障时刻：原文未写。
- JAT：是否按腿共享、是否行驶中突发、是否留出组合：原文未写。
- MASQ：训练步数、同预算与否：原文未写。
- MASH：种子数：原文未写；正式发表：未查到。
- Higher-Order：解码器是否逐关节共用：未核实。
- COMPOSER：附录未读。
- 本次没有逐篇重新打开 PDF 全文；内容字段取自记录（LIT，含 12-18 重开原文与学生提供 PDF 的核对），发表信息字段取自本次网页核实。

## 6. 读论文的框架

PPT 每页的条目（问题与挑战 / 动机 / 任务设置 / 方法 / 效果 / 局限，加发表处）对应 HB:213–231 的三遍读法与卡片字段（标识、发表状态、平台与方法、动机原文、问题与挑战、实验、阅读程度）；详细内容放演讲者备注。
