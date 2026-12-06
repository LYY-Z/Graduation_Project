# 2026｜Learning Perceptive Legged Robot Locomotion in the Real World: A Systematic Review
- 作者与单位：Irfan Tito Kurniawan、Wei Zhu、Dai Owaki、Mitsuhiro Hayashibe（四人均在东北大学 Tohoku University 工学研究科机器人系 Neuro-Robotics Laboratory，PDF 作者栏）。
- 出处与状态：**正式发表**，IEEE Robotics & Automation Magazine（杂志的综述类文章），33(1)：8–23，2026 年 3 月刊；DOI 10.1109/MRA.2025.3639794；"Date of publication 23 December 2025; date of current version 19 March 2026"；CC BY 4.0（均取自 PDF 首页）。文献检索截止 2024 年 10 月（见 §7）。
- 链接：https://doi.org/10.1109/MRA.2025.3639794（由 DOI 推出，未点开核）；arXiv 版未查。
- 全文获取：已读全文（期刊版 PDF，共 16 页：正文 p1–14，参考文献 p14–16；杂志页码 8–23，**PDF 页 = 杂志页 − 7**，下文一律写 PDF 页）。
- 覆盖范围：只收"**感知型**（用相机/激光雷达/高度图等外感知）+ **基于学习**"的足式运动，共 61 篇研究；以四足为主，少量双足/六足/人形。明确**排除**纯本体感觉（盲）策略、非学习方法、不真实的仿真模型、只做导航/建图/全局规划的工作。因此对"适应、鲁棒、故障"不是专门综述，鲁棒性只在"感知条件下的评测"这一层出现。
- 本卡读法：全文精读（p1–14 正文逐页读完）；参考文献只用来查被引论文的题目和年份。关键词检索只在正文（p1–14）里做。

## 1. 这篇综述怎么给方法分类
它用**两个维度**交叉：
- **应用（"能做什么"，§Perceptive Locomotion Applications，p4–7）**：① 不规则地形穿越（p4）；② 不连续地形穿越，如缺口/踏石（p5）；③ 避障（p5–6）；④ 障碍交互，如攀爬、钻缝、跑酷（p6–7）。
- **方法（"怎么做"，§Perceptive Locomotion Approaches，p7–14）**：① **学习式地形理解**（地形材质分类、地形物理属性回归，p7–8）；② **RL**（动作空间 p8、观测空间 p9、训练策略 p10–11 含特权学习/世界模型、奖励函数 p11、其他细节如非对称 actor-critic/课程/约束 p11–12、sim-to-real p12、RGB 图像策略 p12–13）；③ **学习 + 动力学混合**（学习式函数逼近如落脚点网络 p13、分层控制 p13–14、其他 p14）。
- 综述方法：PRISMA 2020；5 个数据库，1,162 条记录 → 去重后 581 → 题摘筛 431 排除 → 150 篇全文评估 → 35 篇合格；加引文追溯 18 篇、预印本/会议 8 篇，共 61 篇（p2、图 1）。
对应我们的节点：**M17（全篇主题）**、M4（特权学习）、M14（世界模型）、M8（混合）、M1、M2、M9（约束/感知失效兜底）、M13、M6（地形属性估计）；M3、M5、M10（只一处置信度图）、M11、M12、M15、M16 无对应段落。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]；链接均未核） | 综述对它的评价 |
|---|---|---|---|
| M17 感知运动 | 整篇主题。RL 策略输入主要是高度图或深度图；高度图"computationally cheap to simulate and transfer well to the real world"但"unable to represent certain obstacles such as overhanging or tall objects"（p9）；深度图稠密、能表示任意结构，但视野受限需要记忆（p9） | Learning robust perceptive locomotion for quadrupedal robots in the wild, Miki et al., Sci. Robot. 2022（[20]）；Legged locomotion in challenging terrains using egocentric vision, Agarwal et al., CoRL 2023（[26]）；Extreme parkour with legged robots, Cheng et al., ICRA 2024（[59]） | 优点：能预判地形、盲策略做不到不连续地形（p5）；缺点：高度图/深度图只含几何，不含摩擦刚度（见 §3） |
| M4 特权学习/师生 | §Training strategies（p10）：教师用特权信息（真实高程图、接触、摩擦）训练，学生只用可得观测去模仿；"Privileged learning allows policies to learn to estimate true elevation maps and unobtainable information, such as contacts and frictions"（p10）；多数深度图策略如此训练 | Learning by cheating, Chen et al., CoRL 2020（[82]）；Miki 2022（[20]）；Extreme parkour（[59]） | 缺点（引 Lai et al.，p10）："They argued that in privileged learning, the student often cannot perfectly imitate the teacher's behavior due to generalization errors and information gaps."；教师的特权信息设计也要大量人工 |
| M14 世界模型 | p10–11：Lai et al. 用基于模型的 RL 训练深度图策略，世界模型预测未来观测，跑酷指令跟踪误差低于特权学习基线；"policies can additionally learn with less data from the simulator or real world, which might be useful when data collection is expensive or difficult" | World model-based perception for visual legged locomotion, Lai et al., ICRA 2025（[35]）；Mastering diverse domains through world models, Hafner et al., arXiv 2024（[83]） | 只讲了这一条线，评价偏正面 |
| M8 学习+模型基 | §Learning and Dynamics-Based Hybrid（p13–14）：学习式落脚点网络（VFA 比启发式快 200×、保留 99% 精度）、学习规划器+动力学控制器、动力学规划器+学习控制器、RL 模仿盲最优控制器 | Fast and continuous foothold adaptation for dynamic locomotion through CNNs, Magaña et al., RA-L 2019（[65]）；DTC: Deep tracking control, Jenelten et al., Sci. Robot. 2024（[33]）；RL + model-based control: Using on-demand optimal control to learn versatile legged locomotion, Kang et al., RA-L 2023（[32]） | 优点：动力学模块带来稳定性与可预测性；缺点（p14）："Generally, hierarchical control systems combining learning and dynamics-based approaches can be limited by the assumptions inherent in the dynamics-based module." |
| M1 域随机化 | §Sim-to-real transfer（p12）：随机化连杆尺寸、质量、执行器动力学、摩擦、观测噪声与延迟、外力外力矩；"Domain randomization effectively narrows the gap in characteristics between the simulated and real worlds." | Sim-to-real transfer of robotic control with dynamics randomization, Peng et al., ICRA 2018（[93]）；A survey of sim-to-real transfer techniques applied to RL for bioinspired robots, Zhu et al., TNNLS 2023（[94]，作者自己的综述） | 评价偏正面；但见 §3：多数评测仍在理想地面（p5） |
| M2 执行器建模 | p12："Some studies have employed neural network-based learned actuator models in simulation to represent complex actuator dynamics"，在 ANYmal 上用真实执行器数据训练，类似系统辨识 | Learning agile and dynamic motor skills for legged robots, Hwangbo et al., Sci. Robot. 2019（[95]） | 只一句话，无评价 |
| M9 安全与约束 | p11–12：奖励里加足端碰撞/打滑惩罚、机身碰撞终止回合；约束放到奖励外（终止条件或约束 RL）；p9 本体感觉是"exteroception failures"时的兜底；p6 "dynamically adjusting its locomotion RL policy's risk preference" | CaT: Constraints as terminations for legged locomotion RL, Chane-Sane et al., arXiv 2024（[91]）；Not only rewards but also constraints, Kim et al., arXiv 2024（[92]）；Learning risk-aware quadrupedal locomotion using distributional RL, Schneider et al., ICRA 2024（[57]） | 无系统评价；"安全"指不碰撞/不打滑，不含故障 |
| M13 运动先验/模仿 | p11：AMP 当奖励学步态风格；p12：模仿学习可辅助 sim-to-real | Adversarial motion priors make good substitutes for complex reward functions, Escontrela et al., IROS 2022（[84]） | 一笔带过 |
| M6 显式估计 | §Terrain property regression（p7–8）：从 RGB 预测摩擦/刚度；Chen et al. 的网络还输出"confidence mask"；Margolis 用本体摩擦估计器监督视觉网络 | Identifying terrain physical parameters from vision, Chen et al., RA-L 2024（[61]）；Learning to see physical properties with active sensing motor policies, Margolis et al., CoRL 2023（[62]） | 缺点：预测结果"尚未被任何控制器使用"（p5） |
| M7 真机训练 | 只在 p12：RGB 图像无法在仿真里高保真训练，"existing research has focused on training these policies in the real world"；p8 提到在线学习更新视觉-物理映射 | Learning visual locomotion with cross-modal supervision, Loquercio et al., ICRA 2023（[27]） | 无评价；这里是用盲策略采集真机数据监督视觉估计，不是真机 RL |
| M10 不确定性 | 仅两处（见 §6）：p8 "confidence mask ... high estimation uncertainty"；p6 风险偏好 | [61]、[57] | 非 OOD 检测 |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| L6/L3 | "their performance evaluations were mostly limited to flat, rigid surfaces with sufficient friction and no external disturbances." | §Discontinuous terrain traversal，p5 | 训练时虽然随机化了打滑、推力，但**评测**多在平整硬地、无外扰下做——评测条件理想化 |
| L3/L1 | "Furthermore, existing methods rely on sensors that capture only terrain structure" | 同上，p5 | 传感器只测几何，难以预判摩擦、稳定性、可变形性 |
| L3/L6 | "Existing studies rarely evaluate performance in demanding environments with unstable, slippery, and deformable surfaces or in the presence of dynamic obstacles." | §Future Perspectives，p14 | 作者列的第一条挑战：很少在湿滑、不稳、软地形或动态障碍下评测 |
| L10/M9 | "Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions." | 同上，p14 | 很少有人研究"感知失效"和恶劣视觉条件（本综述里最接近"失效容错"的一句，但指的是传感器，不是执行器） |
| L3 | "the robustness of these studies against common real-world adverse visual conditions such as low lighting, glare, and occlusions has yet to be tested." | §Terrain property regression，p8 | 低光、眩光、遮挡下的鲁棒性没测过 |
| L8 | "Real-world terrain properties also change over time, which poses another challenge." | 同上，p8 | 地面会随时间变（下雨变滑变软），而现有方法靠接触才能更新映射 |
| L3 | "no existing work has explicitly incorporated this information into its controller." | §Irregular terrain traversal，p5 | 虽然能从 RGB 估计摩擦/刚度，但没有控制器真正用它 |
| L7 | "Extensive reward shaping is typically required for RL policies to learn satisfactory locomotion behavior." | §Other details，p12 | 奖励要大量人工调 |
| L11 | "existing research requires extensive manual effort to facilitate learning each skill." | §Obstacle interactions，p6 | 多技能（跑酷）每个技能都要人工设计，技能选择也是难点 |
| L4 | "learning-based approaches offer robustness and adaptability without requiring explicit modeling but rely on large numbers of data and might struggle to generalize to unseen scenarios." | §Learning and dynamics-based hybrid，p13 | 学习方法鲁棒适应，但依赖大量数据、"可能难以泛化到没见过的情形"（一句话，无展开） |
| L1/L14 | "make it intractable to learn directly from RGB images in simulation, existing research has focused on training these policies in the real world" | §RGB image-based locomotion policies，p12 | 彩色图像要照片级仿真，成本高，所以只能真机训练 |
| L1 | "However, these policies rely on perfect exteroception and might struggle to transfer to real-world scenarios with noisy or unreliable information." | §Training strategies，p10 | 直接用完美感知训练的策略难迁移到有噪声/不可靠感知的真机 |
| L12（范围） | "Finally, the predominant focus of existing studies on quadrupedal robots has resulted in a gap concerning other types of legged robots." | §Future Perspectives，p14 | 太偏四足；注意原文说的是"其他类型的足式机器人"，没点名轮足 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| L3/M17 | "First, there is a need to improve the robustness and precision of existing controllers." | §Future Perspectives，p14 | 第一条：提高现有控制器的鲁棒性与精度，尤其在湿滑/不稳/软地形与动态障碍下 |
| M9/L10 | "Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions." | 同上，p14 | 研究感知失效与恶劣视觉条件 |
| M17/M6 | "Second, existing controllers primarily use perception to anticipate terrain structures, overlooking their broader potential for locomotion." | 同上，p14 | 第二条：感知不要只用来看几何；识别障碍类型、预测地形属性、提前适应危险地形 |
| L11/L7 | "Therefore, future research could focus on simplifying the learning process, such as by leveraging ... unsupervised learning or demonstrations" | §Obstacle interactions，p6–7（句子跨页，脚本未能整句核页） | 简化各技能的学习过程；提高技能选择的准确性；用 RGB 辨别物体 |
| L12 | "Finally, the predominant focus of existing studies on quadrupedal robots has resulted in a gap concerning other types of legged robots." | §Future Perspectives，p14 | 第三条：补足四足之外的足式机器人 |

## 5. 与上一篇综述相比
- 作者自己的定位（§Existing Reviews，p3）：七篇已有综述中，四篇讲硬件，Torres-Pardo 讲评测协议；与本文最近的两篇是 Ha et al. [74]（学习式四足与双足运动，对应已有卡 `2024_ha_legged.CN.md`）和 Gu et al. [75]（2025 年人形运动与操作，对应已有卡 `2025_gu_humanoid.CN.md`），"neither focused on perceptive locomotion"（p3）。
- 与主链上一篇 2025 Gu T-Mech 对比：2025 篇是人形、"基于模型 vs 学习"；本篇是足式（四足为主）+ 只看感知 + 只收学习方法，**主动排除了盲策略**，所以 RMA 类隐式适应只在引言里作为"盲机器人也很鲁棒"的例子出现（p2，引用 [2][3][4]）。因此本篇不能当作"适应/鲁棒"主线综述来读。
- 与 2026 的另两篇（Gu SciRob、Cao RAM，见同批卡）关系：由主编者补。

## 6. 对我们领域的空白说明
- **M10 不确定性与 OOD 检测：只一笔带过。** 两处：p8 描述 Chen et al. 的网络"outputs a confidence mask alongside the terrain property maps, which helps identify regions of high estimation uncertainty"（地形属性估计的置信度图，视觉估计层面）；p6 Schneider et al. 通过"risk preference"调整策略（分布式 RL，只一句）。没有策略层面的认知不确定性、集成、OOD 检测。"uncertainty" 正文 6 次，其余 p12、p13 是"随机化引入不确定性"和"落脚点启发式里的不确定性项"。
- **M11 跌倒恢复：未提及。** 仅 p7 "blindly stepping can lead to losing balance, which can be hard to recover from"（这是支持"需要感知预判"的论据，不是恢复方法）。"fall"正文 0 次。
- **M12 执行器故障/损伤容错：未提及。** 无任何执行器故障/失效内容；全文唯一的"failure"相关是**感知**失效（见 6b）。
- **M16 轮足混合运动：未提及。** "wheel"仅在 p1 两次，作为"轮式/履带机器人到不了的环境"的反衬。L12 未讨论；p14 说的是"其他类型足式机器人"，没点名轮足。
- **L9 真机试错风险：未提及。** 无硬件损坏、人工复位讨论。
- **L10 不知道估计/适应是否可信：只一笔带过**，即上述置信度图与"感知失效研究稀缺"（p14）。**L10a（自信地估错）**：未直接讨论，但 p8 "estimation uncertainty bound to exist"与 p14 对感知失效的呼吁是相邻话题。
- **L15 多因素同时变化/复合故障：未提及。** 最接近的是 p14 指出"在不稳定、湿滑、可变形地面或有动态障碍时"很少被评测——是几种不利条件，但作者没把它当复合扰动单独分析。
- 我们新增节点 M11F、M12W、L12a、L16：全部未提及。
- M3 鲁棒/对抗 RL、M5 元学习/在线适应、M15 基础模型：未提及（M5 只在 p8 提到"online learning to update their mapping between visual features and physical parameters"一句，属 M7 范畴）。
- NEW 节点：无需新增。可以备注：**"感知失效容错（NEW-perception-failure）"**——[20] Miki 2022 是"perception failure-tolerant RL policy"（p4），p9 说本体感觉可作外感知失效的兜底，p14 说研究稀缺。是否值得在树上单列由主编者定；它是与"执行器故障"平行的"传感器侧"故障。

## 6b. 专项检索
范围：正文 p1–14，不含参考文献（含参考文献的数字在 R_P17.txt 里更大，因为参考文献题目含 legged、sim-to-real 等词）。
| 关键词组 | 命中 | 文中怎么说 |
|---|---|---|
| redundan* / over-actuat* | 0 | 未提及。 |
| control allocation / reallocation / effectiveness matrix | 0 | 未提及。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | fault 0；"failure" 3 次（p4、p9、p14） | 3 次全是**感知**失效：p4 "Miki et al. [20] proposed a perception failure-tolerant RL policy."；p9 "Proprioception is essential for locomotion and can provide a fallback in case of exteroception failures [20]."；p14 "Similarly, there is a scarcity of research addressing perception failures and adverse visual conditions."。执行器故障：未提及。damage/malfunction：0。 |
| wheel* / wheeled-legged / in-wheel / rover | 2 | 仅 p1（摘要与引言）作反衬："inaccessible to wheeled or tracked robots"；"superior mobility compared to their wheeled or tracked counterparts"。 |
| legged / quadruped / hexapod / walking / locomotion | legged 58、quadruped 23、hexapod 2（p3 检索词；p5 "hexapodal"）、biped 9、humanoid 5、walking 8、locomotion 95 | 四足为主；p5 说 "although most research has focused on quadrupedal robots, similar advancements in irregular terrain traversal have also been achieved with bipedal and hexapodal robots"。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0 | 未提及。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI | 0 | 未提及（唯一相近：p12 讨论深度相机延迟最高 40 ms，用仿真延迟/异步训练，是感知延迟，不是故障诊断延迟）。 |
| fault-tolerant / FTC | 0 | 未提及；只有 "failure-tolerant"（p4，感知）。 |
| learning-based / RL FTC | RL 65 次 | 全是感知运动 RL；无 RL 容错控制。 |
| 补充：uncertainty / OOD | uncertainty 6；OOD 类 0 | 见 §6。 |
| 补充：fall / recover | fall 0；recover 2（p7、p10） | p7 见 §6；p10 "forced to learn to recover the environment's state from partial observations"（学生策略恢复环境状态，非跌倒）。 |
| 补充：safe / safety | 9 | 多指落脚点安全（"safe foothold"）、奖励里的安全惩罚（p11）、"robust, safe, and efficient traversal"（p4）；无故障语境。 |
| 补充：benchmark | 0（正文） | 无基准讨论；p3 提到 Torres-Pardo 的评测协议综述；p6 提到 Barkour 是"a course"。 |
| 补充：sim-to-real / DR | sim-to-real 11；DR 7 | §Sim-to-real（p12）。 |

## 7. 可信度标注
- 版本：IEEE RAM 期刊/杂志正式版（Date of publication 23 Dec 2025；current version 19 Mar 2026；CC BY 4.0）。没有对照预印本。
- 全文精读；所有 §3/§4 引文已用脚本在 R_P17.txt 上逐字匹配并取得页码（PDF 页 = 杂志页 − 7）。"Therefore, future research could focus ..."一句跨页，脚本未能整句匹配，页码按上下文标为 p6–7，主编者抽查时可略过或重核。
- 检索范围受限：文献检索到 2024 年 10 月（图 1："Time constraint: 2014–2024 (search last performed on 22 October 2024)"），因此 2025 年的感知/人形/世界模型工作多数未纳入；纳入标准（图 1 与 p2）排除"purely proprioceptive sensors"的盲策略、"unrealistic simulation models"，所以本篇对"适应/鲁棒/故障"天然沉默，并非"领域里没有"。
- 61 篇的比例：RL 方法 38 篇（我按表 1 的 RL 行引用编号数得），其余是学习式地形理解和混合；四足占大头。综述是叙述式评价，没有定量对比表。
- 参考文献的题目/年份取自文末列表；表 1 的参考编号我只抽用，未全核。"IEEE RAM"为杂志栏目，审稿深度我没有核对。
