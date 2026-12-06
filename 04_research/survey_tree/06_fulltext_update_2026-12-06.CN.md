# 全文补读总结：学生下载的 22 个 PDF 改变了什么（2026-12-06）

一句话：**树没有变色，但几个关键空白从"检索没找到"升级为"全文确认没有"**；分数只动了一处（F 误诊与可诊断性分析 18 → 19，与 A 并列第一）；没有切入点被前人关闭。

阅读方式：Sonnet 阅读代理按全文写卡（22 个文件 → 21 张新卡 + Frey 卡升级），主编者对每张卡抽查 ≥ 3 条引文的 PDF 页码，并用 `tools/verify_quotes.py` 全量核对引文（过程见 [`00_method_and_log.CN.md`](00_method_and_log.CN.md) 第 47 条起）。下文"事实"都带出处和页码；"判断"单独标出。

## 1. 每个文件读成了什么

| 文件（`01_papers/survey_tree/`） | TODO # | 卡片（`cards/`） |
|---|---|---|
| A Survey of Wheeled-Legged Robots（整本 CLAWAR 2022 论文集，综述在 PDF 109–116 页） | 7 | `2022_bjelonic_wheeledlegged` |
| Predictive Maintenance in Robotic Systems（预印本） | 8 | `N1_2026_pillai_robotpdm` |
| FTC strategies for UAVs（Aner 等） | 11 | `N6_2026_aner_uavftc` |
| Advances, challenges, and opportunities for legged robots（正式版） | 19 | `2026_frey_legged_scirob`（升级，含"与旧卡的差别"） |
| Beyond alignment（观点文章） | 17 | `N4_2026_robey_contextsafety` |
| Bibliographical review on reconfigurable FTC（**2003 会议版**） | 2（部分） | `N1_2003_zhang_reconfigftc` |
| Control allocation — A survey | 3 | `N2_2013_johansen_controlallocation` |
| Wheel force sensing and yaw stability（Wang 等） | 12 | `N6_2026_wang_wheelforce` |
| Blanke 等教材第 3 版（只读第 1、4、5、8、9 章） | 15 | `N1_2016_blanke_textbook` |
| Evolution of humanoid locomotion control（Gu Yan 等） | 4 | `2026_gu_humanoid_scirob` |
| FT-WBC | 22b | `P_2026_ftwbc` |
| Fault detection for serial robotic manipulators | 10 | `N3_2026_french_manipulatorfd` |
| FD and FTC of in-wheel motors（Liu 等） | 1 | `N6_2026_liu_inwheelmotor` |
| Jiang & Yu / Yu & Jiang 合并文件（**实际只有 2015 那篇**） | 13（部分） | `N1_2015_yu_safetyftc` |
| Fault-tolerant gaits of quadruped robots for locked joint failures | 20b | `P_2002_yang_ftgaits` |
| Humanoid Robot Locomotion in Unstructured Environments | 18b | `2026_cao_humanoid_unstructured` |
| Learning Perceptive Legged Robot Locomotion | 18a | `2026_kurniawan_perceptive` |
| Learning with Stability and Robustness Guarantees | 9 | `N4_2026_manchester_nnloop` |
| Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion | 22c | `P_2026_moe_ftloco` |
| On Fault Detection and Diagnosis in Robotic Systems | 16 | `N1_2018_khalastchi_robotfdd` |
| RL in fault tolerance and diagnosis fields（Noun 等） | 5 | `N1_2026_noun_rlftc` |
| SG-CPG | 22a | `P_2026_sgcpg` |

TODO #6（CoRL 2026 "Damage-Aware Quadruped Locomotion"）：已尽力检索（arXiv、Crossref、OpenAlex、学生用学校账号），拿不到全文；仅按标题评估：普通四足电机故障，标题未涉及轮足；来源是 11 月会议普查抓取的录用列表，未经原始页面核对。只作低权重风险备注，不再是学生待办。

## 2. 全文改变了什么（对树）

- **颜色：没有变化。** 新增 1 个节点 L19"感知失效、本体感知回退"（Kurniawan 2026 p.14；与执行器故障课题关系远）。⭐ 新增在 L15、L6、L12、M16、M11、L19 和 NB 枝的 NT17（误诊 / 延迟）、NT10（可诊断性）。详见 [02 的 R12 节](02_tree_iterations.CN.md)、[03](03_final_tree.CN.md)、[final_tree.html](final_tree.html)。
- **更正的旧说法**（详见 02 R12"以前哪些说法是错的"）：迁移表 T4"已发表只有二值"只对学习型 RL 策略成立；SG-CPG 的严重度是给定不是估计；FT-WBC 不是连续严重度扫描；"MoE 发布权重用真值标签"在论文里核不到；Gu 2026 与 Gu 2025 不是同一第一作者；Frey 正式版 "uncertain*" 3 次、"wheel*" 3 次（结论不变）；TODO #2、#7、#13 的文件内容与清单不同。

## 3. 对选题最重要的 5 个新事实（事实，附出处）

1. **最近的三篇学习型足式容错都在普通 Go2 上，都不涉及轮子或异类执行器冗余。** FT-WBC 平台是 Go2 + 机械臂（p.5），"wheel" 0 次；MoE 只在引言与 "wheeled systems" 对比一句（p.1）；SG-CPG 是 Go2，"wheel" 0 次。它们的补偿都来自腿与腿之间。
2. **三篇都走"故障信息 → 条件策略"，但都没测诊断出错的后果。** FT-WBC：逐关节二值故障估计，只报"locks onto the correct joint index within approximately 0.05 s"（p.5），无准确率、无误诊注入；MoE："our method leverages fault information provided by the diagnostic subsystem to perform explicit expert selection"（p.3），one-hot 硬选，评测时用真值还是诊断输出未写明；SG-CPG："evaluated with the severity of a single weakened joint provided as true or hand-set information"（p.3），实机一次估计 0.363 / 0.385 对真值 0.85 时策略仍能走（p.6），但不是系统实验。
3. **多关节同时故障被最近一手论文的作者自己列为未解决。** FT-WBC："does not yet address concurrent multi-joint failures, where the possible fault combinations become high-dimensional"（§6，p.8）。MoE 只有"两条后腿同时失效"一种组合（p.5）。
4. **邻近领域 2026 综述把"诊断出错的代价"写成必须报告的项目或未来方向。** Aner 2026（UAV）："a controller that assumes exact fault information may overstate deployability unless it includes delay, false alarms, missed detections, or bounded estimation error in the proof and validation."（§7.2，p.18）；Liu 2026（轮毂电机）："Once a misjudgment occurs, it may trigger unpredictable system behavior."（p.39），并提出置信度不足时"automatically switch to a conservative passive fault-tolerant strategy"（p.39）。
5. **"能不能分开"有了形式依据，且已有一手论文承认某类故障本体感知看不见。** Blanke 教材："the ambiguity of the diagnostic result is caused by the system and not by the diagnoser"（PDF 34｜书 15）；SG-CPG：力矩上限下降时只要需求低于新上限，"the fault sits in a dead band that proprioception cannot see"（p.4）。没有任何一篇做"电机故障 vs 低摩擦"的区分分析。

## 4. 新风险：最近的前人工作（判断，附依据）

| 工作 | 为什么危险 | 我们与它的区别（目前） |
|---|---|---|
| MoE-RL（IIT DLS，arXiv 2606.25965，预印本） | Go2、代码公开（p.1）；与点名"hybrid wheeled-legged fault tolerance"的 Gravina 等同属 IIT；移植到 Go2-W 门槛很低 | 无轮、无异类冗余、只有 4 类训练内故障、无误诊测试 |
| FT-WBC（港科大广州，arXiv 2606.24466；仓库记为 CoRL 2026） | "故障估计 + 条件策略 + 改写指令"的完整框架，审稿人会拿它比较 | 无轮；估计器只给二值、不给严重度；只改姿态指令不改速度；无误诊测试 |
| SG-CPG（arXiv 2609.25687，预印本） | 连续严重度、Go2 实机 28/29（p.1）；若我们用连续严重度，必须引用并比较 | 严重度给定而非估计；单关节；无轮 |
| Liu 等 RA-L 2025（原文未读，Pillai p.15 转述） | 足式连续"力矩保留率"在线估计 + 自适应补偿，已正式发表 | 非 RL；无轮；是否测估计误差的影响**未知**（决定 F 的 S4，见 04 第四部分改变条件 9） |
| 概念层面："功能冗余"早已有名（Johansen 2013 p.2 用刹车做横摆控制；Stolte 2021） | 审稿人可能说"轮顶腿只是已知概念换平台" | 新意只能来自"学习型策略自发出现 + 因果对照 + 误诊 / 可诊断性分析 + 实机" |
| CoRL 2026 Damage-Aware（拿不到） | 低权重 | 按标题是普通四足 |

## 5. 分数变化（详见 [04 第四部分](04_gaps_and_fit.CN.md)）

- **F 误诊与可诊断性分析：18 → 19（S5 +1）**，理由是事实 2、4、5：缺口被最近三篇全文和三篇 2026 邻近综述同时确认，且有公开代码可作被测对象。
- A 维持 19（S4 不降不升：轮足仍空白，但 IIT 的抢发风险没有下降）；B 18、D 18、C 17、G 16、E 15 不变。
- **没有切入点被前人工作关闭。** 建议仍是 A 为主线、F 作为 A 的分析章节。

## 6. 学生还要做的事（详见 [TODO 末节](TODO_for_student.CN.md)）

1. 下载 Liu 等 RA-L 2025（DOI 10.1109/LRA.2025.3598620）——最近的已发表连续健康度估计工作。
2. 做 TODO 第 23–26 项原生检索（IEEE Xplore、Google Scholar、知网 / 万方、OpenReview）。
3. 打开 MoE 代码仓库，看评测时专家由真值还是诊断输出选；打开 FT-WBC 项目页看有没有代码。
4. 低优先：Bongard 2006、Zhang & Jiang 2008 期刊版、Jiang & Yu 2012、Visinsky 1994、Yang 六足 2006、Wang TIE 2025、Allard Nat. Commun. 2026。
5. 第 27–29 项问导师（不变）。

## 7. 本次没做到的

- 只对每张卡抽查了 ≥ 3 条引文的页码（全部引文都过了脚本的逐字核对）；卡片里的数字表格（如 FT-WBC 表 2，提取文本行错位）只核了平均行。
- Blanke 教材只读了 5 章；第 6–7 章（阈值与误报统计）未读。
- Pillai 综述转述的三篇足式 / 恢复论文原文未读。
