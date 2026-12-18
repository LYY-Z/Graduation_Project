# 复核批次2（2026-12-18）：ReLimb / UMC / JHA / DEFT / MoE-FT

访问日期 2026-12-18。五篇均用 WebFetch 打开 https://arxiv.org/html/<id>，页面均能打开。
重要限制：WebFetch 由小模型对页面作答，返回的是抽取与转述，英文引文是它给出的，未逐字回查原页面；章节名多数只到"Introduction / Method / Section V-C"级别。凡取回文本里没有的，记 NOT-VERIFIABLE，不代表原文没有。

标记：CONFIRMED 确认；CORRECTED 更正；FILLED 补空；NV 不可核实。

---
## D1 ReLimb（2612.08960v1，2026-12-05）
读过：Introduction、Problem、Method、Results（仿真+实机）、Contributions、Related work 的片段。

(a) 字段
1. 链接/出处：CONFIRMED。v1，2026-12-05，自称 "a preliminary version"，无会议/期刊。
2. 动机：NV。取回的引言引文是 "Losing a wheel, a calf, or a whole leg shifts the body's mass and inertia and changes its ground contacts completely." 与 "The bus often keeps the last packet from a missing part, and motors left on a cut limb still swing the stump."；记录里的 "every left-leg loss has a right-side twin" 本次没取回，不能确认也不能否认。
3. 问题：CONFIRMED（轮足、肢体丢失、一个策略）。FILLED：损伤分截断等级 1–4（轮、转向+轮、小腿、整腿）加 "limp"（无力矩、编码器仍回传）和 "unpowered"（无力矩、无包）；成功判据 "minimum-mobility criterion"：存活且在损伤后 2–7 s、7–12 s 两窗各有符号前进 >=0.25 m，20 s 回合。（记录 ③⑥ 与此一致。）
4. 方法：CONFIRMED 镜像平均 μ(o)=½[g(o)+R_a g(R_o o)]、PPO、16 个在线标志、单腿只训左侧。FILLED：学生网络无教师部署，训练时有教师引导（执行动作 β·ā_T+(1−β)·a_S，β 随成功下降，学生损失无模仿项）；5 帧(0.1 s)50 Hz 观测；MLP 编码历史，两个线性头估计截断级别和力矩丢失（仅训练监督）；MuJoCo Warp，特权评论家，23000 次更新；域随机（连杆质量/惯量 x0.90–1.11，力矩上限 x0.85–1.05）。注意：记录写"无教师"指部署；训练有引导，需要在汇报里分清。
5. 效果：基本 CONFIRMED。448 条件/56 类（18 单腿、38 双腿），5 种子 95.8±1.4%；对称消融 8000 更新、3 种子：镜像平均 72.9% 两侧差 0.0，无对称处理差 +20.0，镜像增广差 +1.7。FILLED：部署策略 97.3%（训练侧 97.2、留出镜像侧 97.3）；存活回合中位前进 0.92；6 个左腿被改动的不对称机体上变化 <=0.3 点；历史长度 0.1 s 72.9±0.6，2 s 61.7±5.3；实机 22 次、无微调、未摔倒，8 次行驶中拔线中位速度 0.88–1.14 倍指令。"16 电机"= 4 腿 x 4 关节，一致。
6. 贡献：CONFIRMED + FILLED：0.1 s 本体感觉加总线标志；镜像平均精确等变并迁移到未训镜像损伤；引导（共享执行动作并撤除）；用原始电机总线读数加在线标志训练。
7. 读到深度：记录写"全文核对"，本次为 WebFetch 抽取，不能替代。

(b) 与原文矛盾处：未发现明确矛盾。需调整的措辞：记录"无教师"应写"部署时无教师，训练时有引导"。记录写"它没有训练效率、组合爆炸说法"——本次也没取回，一致。

(c) 组合数/逐故障一策略不可行的句子：页面没有。最接近：448 条件评测；相关工作提到 LocoFormer 约 10 万个生成机器人。无可引用的动机句。

(d) 应对方式：一个策略 + 镜像等变（只训左侧单腿损伤，右侧零样本）；损伤标志做输入；不是逐故障专家，也无门控。跨肢/关节共享：除镜像对称外未明确说明（NV）。未见组合：留出的是"镜像侧"（97.3%）；未见 56 类之外的任意电机子集：原文未给。

(e) 读过章节见顶部；页面已打开。

---
## D2 UMC（2502.03035v1，2025-02-05）
读过：Abstract、Introduction、Method、Experiments、Appendix 表（Table 2-5, 9）、Contributions。

(a)
1. 出处：CONFIRMED 预印本 v1；关键词里有 "ICML"，但页面未写录用会议（记录"出处找不到"基本成立，补一句：关键词含 ICML）。
2. 动机：CORRECTED/NV。记录的引文 "complex maintenance, generalization to various damaged conditions" 未在取回文本中找到；取回的是摘要 "based on multi-policy or meta-learning frameworks face challenges like limited generalization and complex maintenance" 与引言 "Most current research focuses on the network design based on observational signals and self-states. ... However, they ignore robustness, particularly when their joints or limbs malfunction."。建议改用摘要句并标 Abstract。
3. 问题：CONFIRMED（多策略/元学习框架维护复杂、泛化受限）。
4. 方法：CONFIRMED 每关节 token + 损伤检测 token、Transformer 或 MLP、两阶段。FILLED：掩码 M 加在注意力 logits（损伤关节位置变 −inf），观测置零；检测 token F∈{−1,1}^{1x3}；评论家不带掩码；PPO；Stage II 在四类（正常、仅传感器损伤、可检测关节损伤、不可检测关节损伤）上均匀采样。分词器："a set of linear layers, each of which maps an element"，是否跨关节共享：原文未说明（CONFIRMED NV）；反分词器每关节一组线性层。
5. 效果：基本 CONFIRMED。训练/测试损伤个数 FILLED：A1 2–4 训练、4–5 推理；H1 2–4 训练、2–3 推理；G1 2–4/2–4；Solo8 1–3/2–4。FILLED 种子与预算：训练故障种子 42；推理故障种子 [1,50,75]（H1/G1）、[1,800,50]（A1）、50（Solo8）；单块 A6000；Table 9 每阶段 2500 epoch，环境数 A1 7400 / H1 10000 / G1 8192 / Solo8 4096。失败率（无掩码基线→UMC）：A1 Trf 7→2、MLP 23→4；G1 Trf 56→9、MLP 67→14；H1 Trf 43→5、MLP 43→3；Solo8 MT-FTC 46→Trf-UMC 12。记录的"平均提升 36%、39%"：摘要数字，正文取回部分无推导，NV。仿真，无实机。
6. 贡献：FILLED：八类故障分类、两阶段掩码流程（兼容 Transformer/MLP）、三任务实验、推理时无需先验。
7. 深度：同上。

(b) 矛盾：记录"种子、同预算原文未说明"被更正——原文给了推理故障种子与训练预算（见上）。同预算对比是否严格（基线与 UMC 是否同 epoch）：NV。

(c) 组合数句子：无。仅 "complex maintenance"、"limited generalization"、"human intervention is impractical or even impossible"（不是关于故障数）。

(d) 应对：掩码 token + 一个整机网络，两阶段训练、训练时随机掩蔽。跨关节共享：NV。未见组合：论文称推理设置 "all of which differ from those used during the training stage"（不同地形、关节组合、故障时刻）；结果即上面的失败率。

(e) 页面已打开。

---
## D3 Joint-Health-Aware RL（2610.41348v1，2026-10-30）
读过：Introduction、Section II、III、IV-A..D、V-A、V-C、Table I/II/IV。

(a)
1. 出处：CONFIRMED 预印本 v1，天津大学作者，无会议。
2. 动机：CONFIRMED "few explicitly represent how much actuation capability remains at each individual joint"；另 FILLED（Sec. II）："Treating such a joint as either healthy or failed can overlook usable residual control authority."
3. 问题：CONFIRMED。FILLED 形式化（Sec. III）：MDP 带逐关节健康向量 h∈[0,1]^J，执行动作 a^e = h ⊙ a，部署时只用历史窗口估计 ĥ。
4. 方法：CONFIRMED "共享 MLP"；原文 "a shared multilayer perceptron, followed by a projection layer and a sigmoid output head"，"shared"指对展平历史窗口的 MLP，不是跨关节/腿共享权重。FILLED：策略输入 [o, ĥ]，评论家同；损失 L=L_actor+λ_v L_value+λ_h L_h（数值未给）；Walker 用 TD-MPC2，Go2、Cassie 用 PPO（RSL-RL）；K=10；每平台单独训练策略。
5. 效果（FILLED，Table I，回报；操作为成功率）：
   Walker Walk 633.46/642.37/775.99（名义/无健康/本文）；Run 237.24/266.70/370.14；WalkBack 489.24/588.58/736.08；RunBack 184.20/239.38/317.52；
   Go2 Flat 12.37/18.22/36.07（+191.6%）；Go2 Rough 18.01/20.46/27.88（+54.8%）；Cassie Flat 14.89/16.86/52.14；Cassie Rough 16.94/20.57/38.29；
   StackCube 12.2/11.1/27.4%；OpenCabinetDrawer 59.6/64.8/72.6%；PickSingleYCB 40.6/42.0/46.5%。
   对名义策略的胜率：Walker 92.3%、Go2 94.3%、Cassie 84.2%、Panda 81.8%。消融（相对完整模型）：无健康条件 74.6%、标量健康 82.3%、无退化门 70.1%、无 HealthNet 65.4%。3 个种子；基线两种：名义、"退化训练无健康"。"同大小/同算法/同预算"：本次 NV。仿真。
   健康值：CORRECTED 记录"Go2 网格用哪些值原文未说明"——V-A 给出健康值集合 {0.7,0.5,0.3,0.0}，0.0 = "fully disabled action channel"；但该集合是否即 Go2 网格的值，取回文本未逐平台限定，需回原文确认。
   条件数：Go2/Cassie 每任务 1840（"fixed sampling grid"）；Walker 每任务 1545，枚举至多 3 个退化关节；Panda 枚举至多 4 个关节的掩码。1840 = 48 + 7x256，与记录的"1 关节 48 种、d=2..8 各 256"相容（算术吻合，原句本次未取回）。
6. 贡献：CONFIRMED + FILLED：连续逐关节健康表示加动作门；HealthNet 条件化 RL；跨运动与操作评测。
7. 深度：同上。

(b) 矛盾：(1) 记录 "具体数字记录无"已补；(2) 健康值如上；(3) 记录称"1–8 个"多关节：Go2 部分 NV，Walker 为最多 3、Panda 最多 4。

(c) 组合数/逐故障一策略不可行的句子：页面没有。只有 "each platform uses a separately trained policy"（V-C），非动机论证。

(d) 应对：单个整机策略，条件于估计的健康向量；训练时随机退化。跨肢共享：NV。未见组合：未描述留出（Walker 全枚举、Go2 固定网格），本文无留出测试。

(e) 页面已打开。

---
## D5 DEFT（2602.02895v2，2026-03-11）
读过：Abstract/Introduction、Method、仿真与实机结果、Contributions。

(a)
1. 出处：CORRECTED/NV。取回页面不写会议；记录的 "ICRA 2026（to be published）" 本次未核到。版本 v2。题名 "Moving On, Even When You're Broken: Fail-Active Trajectory Generation via Diffusion Policies Conditioned on Embodiment and Task"。
2. 动机：CONFIRMED（Problem 段）："Each joint can fail independently in multiple ways, and this complexity scales combinatorially with the robot's degrees of freedom."；另 "The space of failure modes is effectively unbounded."；"There are potentially infinite embodiments to generalize across"。记录的第二句 "scale poorly with the combinatorial space of failure types" 本次未取回（NV）。
3. 问题：CONFIRMED。补：现有工作不能泛化到任意故障、不能串联多个原语、不处理多关节故障；对照标准 "Prevailing safety standards mandate fail-freeze behavior"。
4. 方法：CONFIRMED（扩散轨迹生成器、条件于执行器向量）。FILLED：embodiment 向量 ξ∈R^(4N)（每关节位置/速度上限）加 one-hot 任务约束；起终点 inpainting，每步去噪把预测夹到故障限位内，K=25；训练数据来自 RRT-Connect 与带姿态约束的 IK，最小加加速度平滑。
5. 效果：CONFIRMED Franka（固定底座 7 自由度）、4.7k 条件、22% ID / 78% OOD、ID 78.33 vs OOD 73.61。FILLED：整体约束满足 DEFT 74.51% vs 基线 36.85%；角度故障 84.3 vs 48.2、速度故障 70.8 vs 32.5；无约束 99.58 vs RRT 42.4；有约束 46.42 vs IK 30.93；4.7k 中 2.9k 含关节角约束；每条件 100 个起终点对，共 4.7M 轨迹；ID/OOD 由马氏距离与 k-NN 以第 95 百分位划分。实机各 10 次：抽屉 DEFT 1.00、优化 0.00、无条件 0.60；擦拭 DEFT 1.00、优化 0.35、无条件 0.93。记录的"每条件随机 1–7 个关节（锁死、限位、限速）"本次 NV（取回文本只说限位和限速）。
6. 贡献：CONFIRMED + FILLED：逐关节故障 embodiment 编码（在线适应未见故障）；约束编码（一模型多原语）；inpainting 加夹取。
7. 深度：同上。

(b) 矛盾：记录"非运动中"：论文是机械臂轨迹生成，吻合；无其他矛盾。注意 OOD 不是"留出的组合"而是按分布距离划分，勿写成人工留出。

(c) 精确句：见 2（"scales combinatorially with the robot's degrees of freedom"；"effectively unbounded"；"potentially infinite embodiments"，后者被论文用来说明逐构型恢复不可行）。

(d) 应对：不为每种故障做策略，用一个扩散模型条件于故障向量；无多肢共享说明（机械臂）。未见组合：有，78% OOD，73.61（OOD）对 78.33（ID）。

(e) 页面已打开。

---
## D9 MoE-FT（2606.25965v2，2026-06-30）
读过：Method II-A..C、Results（Fig 4/5、实机）、Section IV 局限、Contributions。

(a)
1. 出处：CONFIRMED 预印本 v2（页面无会议）。代码：github.com/iit-DLSLab/fault-locomotion-isaaclab。
2. 动机：NV/CORRECTED。记录的引文 "As the number of fault conditions increases, ... representational interference and reduced learning efficiency" 未取回；取回的是：单体策略 "must simultaneously encode terrain perception, locomotion control, and fault adaptation"（可能造成表示干扰）。局限（Sec. IV）部分 CONFIRMED："the sample efficiency of the proposed approach is expected to decrease as the number of experts increases."；扩展到更多故障条件 "may require either additional simulation environments or more sophisticated parameter-sharing strategies among experts"。
3. 问题：部分 CONFIRMED（表示干扰）。
4. 方法：CONFIRMED 共享编码器 + K 专家 + 故障检测网络。CORRECTED：无学习的门控，诊断出的故障经 one-hot 选一个专家（论文对比标准 softmax MoE）；故障检测网络由历史观测输出故障类别分布，用仿真标签监督（RMA 式），与策略同时训练。记录的"告知失效"应改为"由检测网络诊断得到，非直接告知"。评论家用特权信息；奖励约 20 项，随失效腿数 n_f 切换（如 n_f>=2 关闭基座高度项）。参数随 K 线性增长，推理只运行一个专家。
5. 效果：CONFIRMED Go2（Isaac Lab）、4 条件（No Fail、LF、LH、LH+RH）、有实机、无留出。CORRECTED "8192 个机器人/条件"：Fig. 4 是 8192 个机器人的奖励小提琴图；局限节写训练用 >16,384 并行环境，约每故障条件 4096。FILLED（文字层面，无数值）：No Fail 与单体相当；单腿失效 MoE 奖励更高且更集中；LH+RH 增益最大；容量实验 Large[128x3]/Medium[64x3]/Small[32x3]，MoE-Small 与 Large 单体 "comparable"；种子、成功率、回报数值：文中未给（确认记录"无"为原文无）。实机：一次 Go2 连续序列（岩石地形无故障 → 两后腿停用仅前腿走平地 → 恢复 → 左后腿失效三足走岩石），无定量指标。
6. 贡献：CONFIRMED + FILLED：故障感知 MoE（诊断条件化的显式专家、无学习路由）；不同容量评测、减少活跃算力、代码发布。
7. 深度：同上。

(b) 矛盾：(1) "告知失效"错，应为检测网络诊断；(2) "8192/条件"错；(3) 记录 ② 的动机引文未取回。

(c) 句子：见上 Sec. IV 两句；另页面称 "does not explicitly call one-expert-per-fault impractical"（我方取回结果：论文没有明说"不可行"）。故记录"逐个组合做专家不可扩展作为先例"要降调：论文只说样本效率会随专家数下降、需要更多环境或参数共享。论文还提到对称可减少冗余条件（如右前与左前互为镜像）。

(d) 应对：一个故障条件一个专家 + 检测网络选择（硬选择）；共享的仅编码器，专家之间不共享（"共享仅为未来工作"）；不跨肢共享（但提及利用镜像对称减少条件）。未见组合：未测，仅 4 条件。

(e) 页面已打开。

---
## 总体提示
1. 五篇里只有 DEFT 有明确的"组合式增长"句子；MoE-FT 有"专家数增多样本效率下降"；ReLimb、UMC、JHA 页面无此类句子。
2. 需要改记录的点：ReLimb 的"无教师"；UMC 的种子/预算和动机引文；JHA 的健康值集合和结果数字；DEFT 的会议；MoE-FT 的"告知失效"、"8192/条件"和动机引文。
3. 本次所有结论基于 WebFetch 抽取，凡写 NV 的建议人工回原页面确认后再入论文。
