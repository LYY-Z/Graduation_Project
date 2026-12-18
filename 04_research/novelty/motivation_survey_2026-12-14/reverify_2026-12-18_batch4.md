# 第四批复核（2026-12-18）：COMPOSER / FT-CPG / Su / MetaMorph / Pathak / SMP / NerveNet / Body Transformer

访问日期均为 2026-12-18。方法：WebFetch 打开 arXiv HTML（工具返回的是小模型对页面的抽取，引文可能有轻微改写，凡标"逐字"处来自抽取结果，未经 PDF 二次比对；FT-CPG 例外，见下）。

## 1. COMPOSER（arXiv 2310.00871）——页面已打开（arXiv HTML v1），读了摘要、I、III-A/B/C、IV-A/B、表 II/III
- ① 记录写"ICRA 2024 正式发表 + DOI"。**NOT-VERIFIABLE**：arXiv 页只显示 "arXiv:2310.00871v1 [cs.RO], 02 Oct 2023"，没有任何会议字样；DOI/ICRA 须查 IEEE 页。
- ② CONFIRMED。引言："exploring a high-dimensional space that grows exponentially with the snake robot DOF"；"can be highly inefficient"（I）。假设一（IV）："compared to centralized policies, the modular policy employed by COMPOSER can improve learning efficiency."
- ③ CONFIRMED（蛇形机器人，关节多）。
- ④ CONFIRMED，并补事实：每个体段一个智能体；单一策略"parameterized by θ and shared by all agents"（III-A）；执行时局部观测 o_i = O(s;i)，含"local positions, velocities, orientations, and applied torques"（IV-A）；自注意力用于"provide global information for each agent by augmenting inter-module communication"（III-C）；另有"想象策略"（imagination policy，III-B，预测各段位移并给额外奖励，记录未提）。
- ⑤ CONFIRMED（数字逐项吻合）：表 II，八智能体 Goal Reaching，成功率 0 故障 PPO 0.51±0.15 / MAPPO 0.76±0.08 / COMPOSER 0.90±0.028；1 个动作故障 0.28 / 0.52 / 0.55；2 个 0.17 / 0.28 / 0.33。3 个种子，每场景 100 回合；仿真（改自 SomoGym）。
  - 记录遗漏：表 II 还有"1 个观测故障"：PPO 0.35±0.085，MAPPO **0.44±0.14**，COMPOSER 0.39±0.033，即此项 MAPPO 优于 COMPOSER（作者归因于注意力把被污染的观测传开）。记录只写"1 个观测置零"而未给结果，须补全。
  - 记录遗漏：零样本泛化（表 III），训练 8 个智能体，测试 9/10/11 个；文中写 10 个时 COMPOSER 约 33%，表中为 0.35±0.18（文表略不一致）。
- ⑥ CORRECTED/补全。作者列三条假设（IV）：学习效率；"policy-level robustness against individual actuator malfunction"；"generalizes better to snake robots with different numbers of joints"。贡献（引言）：首个带通信的去中心化模块化蛇形控制策略；想象策略；五个任务上更优、更鲁棒、零样本泛化更好。记录的⑥只写了前两条，漏了"关节数泛化"。
- ⑦ 记录"全文核对（V2）"。本次读的是 HTML 的上述章节，未读附录。
- (b) 与记录的矛盾：无硬矛盾；两处遗漏（观测故障 MAPPO 更优；关节数泛化）。记录"MAPPO"的说法对：III-B "jointly trained following the framework of Multi-Agent PPO (MAPPO)"。
- (c) 组合/多样性语句：仅有 "grows exponentially with the snake robot DOF"（I，针对动作空间维度，不是故障组合数）。没有"一故障一策略不可行"的说法。
- (d) 应对方式：不对故障做任何训练；靠共享模块化策略"天然冗余"，测试时把故障体段的动作或观测置零。权重共享：全部体段共享一个策略。未见过的故障组合：训练从不含故障，所有测试故障都是未见的，但最多 2 个动作故障（8 段中）。多智能体训练事实：共享策略 = 是；执行时局部观测 = 是；训练用 critic 输入联合状态（"map the joint state to value"，CTDE）= 是（抽取结果还说"没有细述是否完全集中式"，我据此只写"critic 吃联合状态"）；MAPPO = 是；基线含 PPO、MAT、MAT_dec、SMP、MAPPO。
- 访问：打开成功；章节：摘要、I、III、IV、表 II/III。

## 2. FT-CPG（DOI 10.1109/LRA.2025.3572772）
- 访问：DOI 跳转 IEEE Xplore（document/11012730），WebFetch 抽取返回空，**线上全文打不开（付费墙/脚本页）**；搜索出摘要（作者 Pei Zhang 等）；未找到 arXiv 版。**本次全文核对读的是本地 PDF 01_papers/motor_papers/FT-CPG_*.pdf（IEEE 下载件），不是在线页**，用 pdftotext 抽取；表 I、II 的数字被抽成图像，未取得。
- ① CONFIRMED：RA-L vol.10 no.7，pp.6936-6943，2025（页眉）。
- ② CONFIRMED。逐字，Sec. III-D："As a result, the algorithm requires training separate fault policies for different fault-affected legs."（p.6940）；结论："a limitation of our approach is that separate fault policies must be trained for different legs experiencing multi-joint failures. Future work will explore a unified policy to handle multi-leg, multi-joint failures."（p.6943）。另 III-A："making it difficult to learn a single, universal policy."
- ③ CONFIRMED。逐字（II-A）："Different combinations of concurrent failures significantly increase the difficulty of fault-tolerant control."
- ④ CONFIRMED：27 个状态（三关节各 健康/锁定/断力；"27 possible state combinations ... leg state"，p.6940），含全健康。补充：两阶段分段训练（healthy policy 先训，冻结后训 fault policy）；CPG 模块四个振荡器；判别器（单层 Transformer 编码器）预测腿状态；MLP [512,256,128]；PPO；Isaac Gym 4096 并行；第二阶段约 1.5 小时。
- ⑤ FILLED（记录"数字记录无"）：2700 个并行环境覆盖 27 个腿状态，每状态 100 个（"2700 parallel robot environments for all 27 fault leg states, with 100 environments for each state"，IV-A）；"our proposed method maintains a 100% survival rate under all fault conditions"；随机关节掩码法(Kim 等)单关节故障 100%，多故障下降；基线 Rudin 等随故障数增加显著下降。跟踪误差表 II 的数值本次未取得。真机 Go1 零样本迁移，两种故障腿态 (1,1,2)、(2,2,2) 作图展示，无成功率表。注意：测试的 27 态在训练中全部出现（训练时每关节按 1:1:1 抽样），所以不是"未见组合"。
- ⑥ CORRECTED（补全）：贡献三条——FT-CPG 框架（单腿多关节并发故障）；可由两个 RL 策略调节的容错 CPG 模块，分段训练，无需复杂约束；故障下全向速度跟踪；Go1 零样本真机。"提出统一多腿多关节为下一步"成立（结论原话见上）。
- ⑦ 记录"12-17 复核核对本地原文"——本次又读了本地原文全文（含参考文献）；线上页未能打开。
- (b) 矛盾：无。但记录"不同故障腿需分别训练"需加限定：原文指"不同受故障影响的**腿**"各训一个 fault policy（只做 FL 腿、HR 腿，Table I），不是"每种故障组合各一策略"；同一腿内 27 个状态共用一个策略。
- (c) 逐字：上述 p.6940、p.6943 两句；"Different combinations of concurrent failures significantly increase the difficulty"（II-A）。原文没有"组合数爆炸"字样，也没有"不现实"的说法。
- (d) 应对：单腿内用一个 fault policy + 判别器 + 掩码；跨腿靠为每条故障腿单独训策略。权重共享：两阶段间不共享；跨腿不共享（正是其局限）；四条腿共用一个 CPG 模块。未见过的故障组合：测试覆盖全部 27 态且都在训练分布内；多腿同时故障只在真机/图中做定性展示（FL 与 HR 腿同时故障，Fig.1b、Fig.6）。数字：单腿 0-3 个并发故障下生存率 100%。

## 3. Su 等 2024（arXiv 2403.17320，标题 Leveraging Symmetry in RL-based Legged Locomotion Control）——页面已打开（HTML v3），全部章节粗读
- ① CORRECTED：arXiv 页面不写 IROS（引言/相关工作/结论/致谢均无）；只显示 "arXiv:2403.17320v3 [cs.RO] 11 Mar 2025"。IROS 2024 须另查。
- ② FILLED。逐字（引言）："the under-exploration of some modes leads to asymmetric behaviors that are often unnatural and sub-optimal"；"failure to fully capture the two symmetric modalities of bipedal locomotion leads to limping behaviors."
- ③ FILLED：对称 MDP 的最优策略是等变的，但在腿式机器人上利用此结构的工作少；无约束 RL 学出不对称步态。
- ④ FILLED：PPOeqic = 等变 MLP 策略 + 不变 MLP 评论器，普通 PPO 训练，加相位信号避免"中性状态问题"；PPOaug = 每个小批量加镜像样本，近对称初始化；基线 PPO。
- ⑤ CORRECTED：记录的三个数字对应"只练一侧"，Door Pushing 成功率均值：PPO(1 side) 43.40±1.73；PPOaug(1 side) 54.39±32.56；PPOeqic(1 side) 65.65±23.16；对照两侧训练：PPO 61.18±7.56，PPOaug 50.24±36.52，PPOeqic 59.92±17.39。标准差很大（±23、±32），三个种子，1 侧结果相互重叠，"等变最好"的结论统计上弱；记录写成"65.65、54.39、43.40"没写标准差，须补。其他任务：Dribbling、Stand Turning、Slope Walking，差异多在标准差内；平台 Isaac Gym 仿真，真机 Xiaomi CyberDog2 与 Go1 零样本，Stand Turning 真机 PPOaug 10 次成功 9 次；作者承认 PPOeqic 在双足行走上对分布偏移更脆弱（VI-F3）。无故障。
- ⑥ FILLED：比较数据增广与硬等变约束；PPOeqic 样本效率、性能与对称性更好；对称策略可零样本上真机；只练右开门可开左开门。
- ⑦ 本次读 HTML 全文抽取。
- (b) 矛盾：记录"卡片称严格等变策略样本效率最高"——原页面在 Door Pushing 上的差异不显著（标准差大），不应写成"样本效率最高"的定论；记录"无故障"正确。
- (c) 无任何组合爆炸/多样性语句。

## 4. MetaMorph（arXiv 2203.11931）——页面已打开（HTML v1）
- ① 记录写 ICLR 2022：arXiv 页面不写会议，抽取称链接里有 "iclr"，**NOT-VERIFIABLE**。
- ② CORRECTED（记录引文需核）：抽取结果称摘要/引言说 UNIMAL 设计空间估计"超过 10^18 个机器人，逐个训练不可行"（Sec. 4）；记录的摘要引文 "given the exponentially large number of possible robot morphologies, training a controller for each new design is impractical." 本次抽取没有逐字返回此句，**NOT-VERIFIABLE（本次）**，应对照原 HTML 再确认；引言 "one robot one task" 对照预训练范式。
- ③ CONFIRMED：多任务 RL，一个共享策略最大化 K 个机器人平均回报（3.2）。
- ④ CONFIRMED（补）：深度优先遍历运动学树成 token 序列，Transformer 编码器、全形态共享一个策略和价值网络；动态回放缓冲区按回合长度平衡采样；PPO。
- ⑤ CONFIRMED + 补：约 5× 样本效率于独立 MLP；对 GNN 更优；零样本到新动力学/运动学；微调到新形态省 2-3×；约 1.5 GPU 天对 Amorpheus 约 30 GPU 天。全部 MuJoCo 仿真，无真机；无故障测试（硬件故障仅作动机，抽取称"motivation only"）。
- ⑥ CONFIRMED/补：贡献三条：通用控制器；对未见动力学、运动学、形态、任务的零样本泛化；注意力分析与涌现的"运动协同"。
- ⑦ 读了摘要、引言、3-4 节、结果，未读附录。
- (b) 矛盾：无。(c) 见②（10^18，Sec. 4）；这是组合数量最强的原文证据，但其句子须再核。

## 5. Pathak 等（arXiv 1902.05546）——页面已打开（HTML v2）
- ① 记录写 NeurIPS 2019：页面不写，**NOT-VERIFIABLE**（arXiv v2 2019-11-21）。题目：Learning to Control Self-Assembling Morphologies: A Study of Generalization via Modularity。
- ② FILLED（记录"没有原句"）："we are primarily focused on modularity as a way of improving adaptability and generalization to novel test-time scenarios."（Sec. 1）
- ③ CONFIRMED（自组装形态的泛化）。
- ④ CONFIRMED：动态图网络 DGN，"The parameters θ are shared across each primitive limbs"（3.3）；链接/断开作为 RL 动作；PPO。
- ⑤ FILLED：训练环境对比（Table 1），站起：DGN 17518，动态整体策略 4104，固定形态整体 5351；运动：8.71 / 0.96 / 2.96。新环境（Table 2）DGN 保持大部分性能，整体基线常大幅下降。仿真，无真机。测试时肢体数：引言说 6 肢策略可用于 3 或 12 肢，4.2 节实测 12 与 4 肢，两处不一致（原文自相矛盾）。
- ⑥ FILLED：四条（自组装、形态搜索作 RL 问题、模块化 DGN、泛化与训练更好）。
- ⑦ 本次读摘要、引言、3、4 节、附录 A.3。
- (b) 矛盾：记录"测试时改变可用肢体数"成立，但应注明原文肢体数不一致。
- (c) 逐字："the monolithic policy can perform well on up to three limbs but does not reach the optimum on four to six limbs"（App. A.3）；整体策略 "can't accommodate different action and state-space dimensions from training"（4.2，必须为每个肢体数重训）。"it is possible to do well with a large variety of morphologies"（4.1）。没有组合爆炸的明确句。

## 6. SMP（arXiv 2007.04976）——页面已打开（HTML v1）
- ① 页面不写 ICML 2020：**NOT-VERIFIABLE**。
- ② CONFIRMED："A centralized and holistic artificial neural network policy misses an opportunity to exploit modularity and reuse advantages both at training and execution."（Sec. 1）。FILLED 补："limited to learning a separate controller for one agent at a time with tedious hyperparameter tuning"（Sec. 1）；摘要："would normally require training and manual hyperparameter tuning for each morphology."
- ③ FILLED：策略通常为单一形态训练，要有可跨形态的通用控制器。
- ④ CONFIRMED + 补：每个执行器一个相同模块；模块间消息传递（自下而上、自上而下、双向）；"centralized coordination emerges via message passing between decentralized modules"。
- ⑤ CONFIRMED + 补：附录 A.4："is certainly at a disadvantage when only trained and tested on a single morphology against a monolithic policy"，但"can achieve comparable performance to a monolithic baseline in all experiments"；5.4 训练 1M 步奖励：左脚作根 3709.87±580.87，躯干作根 3215.04±447.82，整体 3592.70±111.13；多任务基线"fails to perform well in any environment"（5.1）。形态数：超过 20 个智能体（12 walker、8 humanoid、15 cheetah、3 hopper 变体，Sec. 4）。仿真，Gym MuJoCo，无真机。
- ⑥ FILLED：可泛化模块化策略架构；单个策略控制多种平面智能体并媲美各自专家；分析集中协调如何从分散模块涌现。
- ⑦ 本次读摘要、1、4、5、附录 A.4。
- (b) 矛盾：无。(c) 见②两句。

## 7. NerveNet（ICLR 2018）
- 访问：arXiv 无此论文（没找到 arXiv 号）。OpenReview forum/pdf 被"浏览器验证页"拦截，**论文正文本次仍未读到**。读到：作者项目页（cs.toronto.edu/~tingwuwang/nervenet.html）与一份第三方讲课幻灯片（catalina17.github.io/files/nervenet.pdf，下载后抽文本）。
- ① FILLED：Tingwu Wang、Renjie Liao、Jimmy Ba、Sanja Fidler，ICLR 2018；OpenReview forum id S1sqHMZCb（幻灯片和项目页均给出）；代码 github.com/WilsonWangTHU/NerveNet。
- ② NOT-VERIFIABLE（论文原句未读到）。幻灯片转述（二手）："Longer training times and exposure to environment needed to discover latent relationships between observations"。
- ③ 二手：用图结构利用身体结构与物理依赖。
- ④ 二手（幻灯片）：MuJoCo 树图，节点有 body/joint/root 类型；输入—传播—输出；"Edges of same type share instance of message function"、"Nodes of same type share instance of update function"（同类型节点/边共享权重）；PPO；T=3..6 步传播。
- ⑤ 项目页（一手作者页）："basically matches the performance of MLP"（样本效率与最终性能）；"the only model able to walk in the zero-shot evaluations of centipedes"；预训练微调显著减少回合数。幻灯片（二手）：尺寸迁移（蜈蚣 4..40 节）、残疾迁移（CrippleCentipede，后两腿去掉）、五个 2D 步行者的多任务；数字未取得。无真机。
- ⑥ 二手（幻灯片）：先验图结构带来可迁移特征；基准上与 MLP 相当；结构迁移与多任务更好。
- ⑦ 项目页 + 幻灯片；**未读论文全文**，所有"CONFIRMED"一律不能标。
- (b) 矛盾：无（记录只引了项目页）。(c) 无。

## 8. Body Transformer（arXiv 2408.06316）——页面已打开（HTML v1）
- ① 页面不写 CoRL 2024：抽取称图片文件名含 "corl2024"，**NOT-VERIFIABLE**。
- ② FILLED：摘要 "vanilla transformers do not fully exploit the structure of the robot learning problem"；引言：现有学习架构 "do not typically exploit spatial interrelations between sensors and actuators."
- ③ FILLED：机器人策略沿用语言/视觉架构，未用身体结构。
- ④ FILLED：身体图 + 掩码注意力（节点只看自身及相邻节点）；BoT-Hard（每层掩码）与 BoT-Mix（掩码层与非掩码层交替）。
- ⑤ CONFIRMED + 补：附录 F.2 逐字："the use of tokenizers shared across different limbs for Transformer-based policies hinders efficient learning"（抽取称句子前有 "This shows that"）。模仿学习（MoCapAct）验证归一化回报：BoT-Hard 0.650±0.035，Transformer 0.576±0.038，MLP 0.534±0.025（5 种子）；RL（PPO，Isaac Gym，4 个任务）BoT-Mix 优于 MLP 与 Transformer，文中无数字；Unitree A1 真机 5 次行走各 10 秒全成功。无故障。
- ⑥ FILLED：四条（BoT 架构；模仿学习更好；在线 RL 更好；掩码注意力的运行时间与 FLOPs 减少）。
- ⑦ 本次读摘要、方法、结果、附录 F.2。
- (b) 矛盾：记录"无故障"正确；"tokenizers shared across limbs hinders"需注意：这是 BoT 自己的结论，即**跨肢共享 tokenizer 对它不利**，不应被当作"共享权重普遍有利"的证据。
- (c) 无组合爆炸语句。

## 对"组合/多样性/一例一策略不可行"的汇总（只列确认到的原句）
1. MetaMorph Sec.4（抽取）：UNIMAL 设计空间估计超过 10^18 个机器人（具体措辞需再核）。
2. SMP Sec.1：deep RL "limited to learning a separate controller for one agent at a time with tedious hyperparameter tuning"；摘要 "would normally require training and manual hyperparameter tuning for each morphology."
3. COMPOSER I："exploring a high-dimensional space that grows exponentially with the snake robot DOF"（指自由度，不是故障数）。
4. FT-CPG p.6940/p.6943：不同故障腿需分别训练（自认局限）；II-A "Different combinations of concurrent failures significantly increase the difficulty"。
5. Pathak App. A.3 / 4.2：整体策略随肢体数增多变差，且不能跨不同动作/状态维度迁移。
