# 2003｜Bibliographical review on reconfigurable fault-tolerant control systems（IFAC SAFEPROCESS 2003 会议版）
- 作者与单位：Youmin Zhang、Jin Jiang（The University of Western Ontario，电气与计算机工程系，London, Ontario, 加拿大）。单位来自首页。
- 出处与状态：**会议论文，不是期刊版。** PDF 首页版权行写的是 "Copyright © IFAC Fault Detection, Supervision and Safety of Technical Processes, Washington, D.C., USA, 2003"（IFAC SAFEPROCESS 2003 会议论文集，印刷页码 257–268，PDF 共 12 页，正文到第 264 页，其后是 250 条参考文献）。**我们文件夹里的这份不是 2008 年 Annual Reviews in Control 32:229–252 的期刊增订版**（该期刊版 Abbaspour 2020 等后来的论文引用的就是它）。两版的内容、章节、页码都不能互相套用；期刊版的数字（如参考文献条数、章节编号）不要往这份卡上套。
- 链接：会议版无 DOI 在 PDF 内可见（未核）；期刊版见 Annu. Rev. Control 32:229–252, 2008（链接未核）。
- 全文获取：已读全文（扫描 PDF + OCR，pdftotext 提取，共 12 页：正文 PDF 第 1–8 页，参考文献第 8–12 页）。**OCR 文本有损且每页文字层重复了一遍**（同一段话出现两次，第二遍识别质量不同），部分字符被识别错（如 "FrCS" 实为 FTCS、"Bight" 实为 flight）。关键页（第 3 页）已对照 PDF 页面图像核对。页码换算：PDF 第 n 页 = 印刷页 256+n（第 3 页图像底部印 259，已核）。
- 覆盖范围：主动容错控制系统（AFTCS：用在线故障诊断 FDD 的结果去重构控制器）的文献综述，重点是"可重构控制律"的分类（§3）和 13 个开放问题（§5）；FDD 只用一小节带过（§4，"detailed discussion ... is omitted"）；被动容错（PFTCS）明确声明"不在本文范围"。没有足式、轮式、强化学习内容；把"机器人"只当作 Table 2 的一类应用（4 篇，机械臂与一台全向移动机器人，见 6b）。
- 本卡读法：精读 §1、§2、§4、§5 全部（5.1–5.13）、§6；§3 的分类只看结构与 Table 1（对照了页面图像）；参考文献表只用来核对 Table 2 中"机器人"那几条。

## 1. 这篇综述怎么给方法分类
- §1 引言：把 FTCS 分成被动 PFTCS（对"预设故障集"鲁棒，不需要 FDD 也不需要重构）与主动 AFTCS（FDD + 重构）→ F1、F2。
- §2 AFTCS 的目标与结构（Fig. 1）：四个模块——在线实时 FDD、重构机制、可重构控制器、指令/参考管理器（command/reference governor）→ F2、F8。
- §3.1 按控制算法分类：LQR、特征结构配置 EA、自适应 AC、多模型 MM、增益调度/LPV、伪逆 PI（控制混合器 control mixer）、模型跟随 MF、变结构/滑模 VS/SM、反馈线性化 FL、动态逆 DI、MPC、H∞ 等鲁棒、QFT、LMI、神经网络 NN、模糊、组合方法。再按"设计途径"分为 预先计算的控制律（MM、GS/LPV、QFT、LMI）与 在线自动重新设计（LQR、EA、PI、FL/DI、MF、VS/SM、MPC）；再按"重构的实现方式"分为 跟随式（模型跟随）与 切换式。→ F5。其中 NN / 模糊 / 专家系统一行各只列几条参考文献，未展开 → F4/F6 极弱相关。
- §3.2 按应用领域分类（Table 2：航空、航天、汽车、自主车辆、发动机、核电、化工、机器人、其他）。
- §4 FDD 分类：只写了一段结论——基于状态估计的方案"最快、延迟最短"但信息不够细，基于参数估计的方案更适合重构，二者结合更合适 → F3、F8。
- §5 开放问题 13 条：5.1 冗余与冗余管理；5.2 FDD 与重构的集成设计；5.3 性能的"优雅降级"；5.4 稳定性分析与保证；5.5 非线性系统；5.6 输入/状态约束；5.7 FDD 不确定性与重构延迟；5.8 实时性；5.9 闭环在线辨识；5.10 控制再分配；5.11 过渡/切换瞬态管理；5.12 安全、可靠性与可重构性分析；5.13 其他。→ F2、F5、F7、F8、A4、A5。
- 对应主树：整体 → M12（执行器故障容错）的上游理论；5.3、5.11 → M11F（故障下恢复与容错统一）；5.7、5.2 → L10a（自信地估错）的经典来源；5.12 的可重构性 → F7。

## 2. 方法族与代表论文
（[综述引用] 表示取自本文正文或参考文献表；只引到本文正文给出的作者与题目，参考文献表 OCR 受损处不写全题。链接均未核。）

| 领域方法族 id | 综述里的说法 | 代表论文（[综述引用]） | 在原领域的成熟度（综述怎么说） | 前提假设 |
|---|---|---|---|---|
| F1 被动 FTC | PFTCS 对一类预设故障做鲁棒设计（p.1 末，OCR 把 "of presumed" 连写，故不作逐字引用）；p.2 写 "this approach needs neither FDD schemes nor controller reconfiguration but with limited fault-tolerant capability"；本文不讨论，转引 [62–68] | 参考文献 [62–68]（PFTCS 近期进展，本卡未逐条展开） | 简单但能力有限（p.2） | 故障必须属于预设集合 |
| F2 主动 FTC 总体 | 四模块结构（Fig. 1）；设计目标是 FDD 给出"time, type and magnitude"尽量精确的故障信息，并重构控制器 | 本文以编号引用，代表工作见 [38–55]（早期与综述类；正文说 [40] 是 1985 年关于容错飞机控制设计问题的早期工作）；各编号的完整题目因 OCR 受损未核 | 会议版称"飞行已测试但仍无认证技术用于商业或军用"（p.3，见 §3 引文） | 需要在线、实时、足够准的 FDD |
| F5 重构控制律 | 预先计算的控制律（MM、GS/LPV、QFT、LMI）vs 在线重新设计（LQR、EA、PI、FL/DI、MF、VS/SM、MPC）；伪逆（PI，亦称 control mixer 控制混合器）一行在 Table 1，可视为后来"重新分配"的前身（判断） | Table 1 只给参考文献编号：伪逆 [77–81]，多模型 [72,91,47,92,93,73,94]，MPC [103,71,104–106]，等（页面图像核对，p.3） | 航空领域大量研究并有飞行测试（p.3） | 大多基于线性化模型；多数文献"considered either fault scenarios or operating condition changes, not for both"（p.6，见 §3） |
| F8 FDD 与控制的集成 | §5.2：FDD 与 RC 应联合考虑；多数 FDD 只当诊断工具；多数重构控制假设 FDD 完美 | 参考文献 [135]（"integrated approach to control and diagnosis ... designed together"，p.5）；[137,206]；稳定性随机分析 [209,210,224,55]，把故障过程、FDD 过程、重构过程分别建模为独立马尔可夫链（p.5） | 仍是开放问题 | 假设各块"operate perfectly"（p.5，见 §3） |
| F3 模型基 FDI | §4：状态估计法快、延迟短，但信息不够细；参数估计法更适合重构；二者结合 | 参考文献 [49,150]（初步研究）、[151,74]（状态+参数结合）；OCR 受损，题目未核 | 综述只用一段，细节省略 | 需要对象模型 |
| F7 可重构性 | §5.12："Control reconfigurability assesses the system ability to allow performance restoration in the presence of faults"；已有量化尝试 [240,239][53,54,241] | 参考文献 [239,240,241]（题目 OCR 受损未核） | "waiting for further development"（p.7） | 需要对象与故障模型 |
| A4/A1 控制再分配（对应 N2） | §5.10：执行器增多（如 11 个效应器的无尾飞机）→ 需要 "control allocation/re-allocation"；列出方法：gauging、direct allocation、伪逆、修正伪逆、LP、QP、不动点 | 参考文献 [230–235]（CA 综述与算法，题目未核） | 只列方法清单，转引读者看 [230–235,94] | 线性效应器—力矩关系（本文未明说，属判断） |

## 3. 局限与开放问题（原文引用）
（以下引文所在页均为 PDF 页；OCR 无损伤处直接引用。）

| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| F8, L10, L10a | "most of the reconfigurable controls are carried out with the assumption of perfect information from FDD." | §1, p.1 | 多数重构控制律的论文默认诊断结果是完美的——和"诊断会错、会慢"的现实脱节。 |
| F8, L10a | "An incorrect or much delayed FDD result may not only result in a loss of system performance, but also instability of overall system." | §5.2, p.4 | 诊断错或太慢，不只性能变差，整个系统可能失稳。这是本文对"误诊对闭环的影响"最直接的一句话。 |
| F8 | "The main difficulty that arises when integrating the blocks of FTCS is that each individual block is assumed to operate perfectly and is readily available to provide decisions/actions instantaneously to other blocks." | §5.2, p.5 | 把 FDD、重构、控制拼起来的难点：每块都被当作"完美且瞬时"，实际上互相影响。 |
| F2, F8 | "The critical issue in any AFTCS is the limited amount of time available for the FDD and for the control system reconfiguration." | §1, p.2 | 主动容错最关键的是：诊断 + 重构的可用时间极短。 |
| F8 | "There is a hard deadline in taking action for controller reconfiguration to avoid potential system destruction." | §5.8, p.6 | 重构有硬性截止时间，错过就可能毁坏系统（对会摔倒的机器人同理）。 |
| F8, F5 | "to take into account of these FDD uncertainties in the design of reconfigurable controller" | §5.7, p.6 | 设计目标之一：重构控制器要把诊断误差和延迟考虑进来（"鲁棒重构控制"）。 |
| F5, L15 | "how to distinguish the changes due to failures or operating conditions are still challenging issues." | §5.5, p.6 | 分不清"状态变化是故障引起还是工况引起"仍是难题（与"同一信号既可能是地形变化也可能是故障"同构）。 |
| F2, M11F | "trade-off between achievable performance and available actuator capability should be carefully considered in all FTCS designs." | §5.3, p.5 | 故障后要在"想恢复的性能"与"剩余执行器能给的能力"之间取舍——即性能优雅降级。 |
| F7, A5 | "Automated and real-time analysis for the reliability and reconfigurability of FTCS is still waiting for further development." | §5.12, p.7 | 自动、实时地判断"系统还能不能被重构补救"（可重构性分析）还没做好。 |
| F2, L5 | "However, stability analysis and stability robustness for real-time reconfigurable control and in a more practical problem setting are still open problems." | §5.4, p.5 | 实际条件下重构控制的稳定性证明仍是开放问题。 |
| F2 | "However, there seems still no certified technique having been used to commercial or military service yet." | §3.2, p.3 | 到 2003 年，可重构飞控虽已飞行测试，仍无认证技术投入商用/军用。 |

## 4. 作者点名的未来方向（原文引用）
本文没有单独的"future work"章节，§5 整章就是"开放问题与研究课题"；以下是明确点出"待研究"的句子。

| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| F8 | "How to mitigate the adverse interaction between each blocks is an important issue to be further investigated" | §5.2, p.5 | 研究怎样减弱 FDD、重构、控制之间的不良相互作用。 |
| F8, F2 | "How to balance the performance robustness during the system normal operation versus fault sensitivity at the time of a system component failure is also an important issue to be considered" | §5.2, p.5 | 正常工况下的鲁棒性与故障时的灵敏度之间要取舍（被动/主动取舍的另一面）。 |
| F5, F8 | "New approaches to deal with such FDD uncertainties and time-delays and a good trade-off between performance in FDD and reconfiguration are issues for further investigation." | §5.7, p.6 | 需要新方法同时处理诊断误差、延迟，并在"诊断做得多好"与"重构做得多好"之间找平衡。 |
| M11F | "how to manage or reduce these transients during controller reconfiguration is still a challenging issue." | §5.11, p.7 | 控制器切换的瞬间会产生冲击，怎样降低仍是难题（对应"策略切换时别摔"）。 |
| F2 | "From theoretical point of view, unified, systematic theory and design techniques are waiting for developing." | §5.13, p.7 | 缺少统一、系统的 FTC 理论。 |

## 5. 与上一篇综述相比
由主编者补。（提示：本文是 Zhang & Jiang 2008 期刊版的 2003 年会议前身，规模小得多：正文 8 页，13 个开放问题。）

## 6. 对学习型足式 / 轮足运动的可借鉴点（候选，仅限本综述内容）
- 足式相关提及：legged / quadruped / walking / hexapod / locomotion / wheel / humanoid 在正文中均为 0 次；"robot" 仅出现在应用列表（"tele-robots for surgery""robots used in industrial processes"）和 Table 2 的 "Robots [182-185]" 一行（对应参考文献：可运动学冗余机械臂的实时故障容错控制、机械臂执行器故障的检测与恢复、考虑执行器性能退化与故障的机械臂控制、一台全向移动机器人 OmniKity-III 的容错策略；题目取自参考文献表，OCR 受损处未核）。没有任何足式或轮足内容。
- 想法 1｜FDD 与重构"需求—供给匹配"（§5.2）→ 先问"重构那一层需要诊断给出什么信息、诊断能给什么"，两者要对上，否则整体不工作 → 搬到学习型足式需要：明确策略的故障条件输入是什么（二值/类别/连续严重度），并检验诊断模块的真实输出是否满足 → 对应 L10a、M11F、M12W。
- 想法 2｜把诊断延迟与误差当作设计约束而非异常（§5.7）→ "鲁棒重构控制"思想 → 搬到学习型足式需要：训练时注入诊断延迟/误判（作者只提这一思路，本文没给学习型做法）→ 对应 L10a、L10。
- 想法 3｜性能优雅降级（§5.3）：执行器故障后剩余执行器不应被逼到饱和，应接受降级 → 搬到学习型足式需要：把"降级后的目标"（如降速、改步态）写进奖励或指令层 → 对应 M11F、M12W、L9。
- 想法 4｜指令/参考管理器（command / reference governor，§2、§5.6）：故障时由上层自动调低指令或把建议给人 → 不改下层控制器，只改"要它做什么" → 搬到学习型足式需要：下层学习策略保持不变，上层根据故障估计裁剪速度/姿态指令 → 对应 M12W、M9。
- 想法 5｜可重构性评估（§5.12）：先判断"这个故障后还能不能补偿" → 需要对象模型或可达集分析（本文只指出方向，未给方法）→ 对应 F7、L10、L12a。

## 6b. 专项检索
（对 OCR 文本去重后统计，仅正文 PDF 第 1–8 页；OCR 文字层重复且有识别错误，计数为近似，"0 次"以人工扫读 + 关键词检索共同确认。）

| 关键词组 | 命中 | 文本怎么说 |
|---|---|---|
| redundancy / over-actuated / functional redundancy | redundan* 约 24 次；over-actuat* 0；functional redundancy 0 | §5.1（p.4）专节讲冗余："Redundancy is the key ingredient in any fault-tolerant systems."；"through the use of analytical redundancy, it is possible to reduce the level of hardware redundancy but not to replace hardware redundancy"；还提出"quantitative measure of the degree of redundancy is also important issue for research"。§5.3（p.5）讲执行器故障后冗余度下降。未提异类执行器互相顶替。 |
| control allocation / reallocation / effectiveness | allocat* 约 5 次（均在 §5.10 与 Table 1 的 PI 一行）；effectiveness 1 次（"control effectiveness reduction"，§5.5，p.6） | §5.10（p.7）："Such a control redundancy has created the need for a control allocation/re-allocation to distribute/redistribute the required control moment over the effector suite."；只列算法名、转引 [230–235,94]，无展开。未提"效率矩阵"（effectiveness matrix）。 |
| actuator fault / failure / loss of effectiveness / lock / stuck | actuator 约 19 次；failure(s) 约 7 次；lock/stuck 作为故障类型 0 次（"lock" 只来自 "block"）；loss of effectiveness 0 | 执行器相关内容集中在 §5.3（p.5）和 §5.6（饱和）：§5.3（p.5）说明传感器故障时可借冗余传感器或观测器恢复原性能，而执行器故障后控制冗余度和可用执行器能力会明显下降（该句 OCR 文本有误：把 "actuator" 识别成 "act11&tor"，因此这里只转述、不作逐字引用）；强行保持原性能会让剩余执行器超负荷，可能饱和甚至进一步损坏。未区分故障类型（卡死/失效/效率下降）。 |
| wheel* / wheeled-legged / in-wheel / rover | 0 | 未提及。 |
| legged / quadruped / hexapod / walking / locomotion | 0 | 未提及。 |
| diagnosab* / isolab* / detectab* / identifiab* | 0 | 未提及这些词；但 §5.9（p.7）谈了"闭环在线辨识"的难点：共线性、"lacking sufficient input excitation"、辨识与控制的不良相互作用（相当于可辨识性问题的工程表述，属判断）。 |
| false alarm / misdiagnosis / missed detection / detection delay / FDI error | false alarm 0；misdiagn* 0；missed 0；delay 约 9 次；"incorrect ... FDD" 与 "FDD uncertainties" 有 | 有"误诊"概念，但不叫 misdiagnosis：§5.2 "An incorrect or much delayed FDD result may not only result in a loss of system performance, but also instability of overall system."（p.4）；§5.7 把"estimation or identification errors"称为 "FDD uncertainties"，并把"稳定性随机分析"（把故障、FDD、重构当三个独立马尔可夫过程）列为相关理论（p.5）。没有给出误诊代价的数值。 |
| learning-based / RL FTC | learning 0；reinforcement 0；neural 约 3 次 | 仅 Table 1 的"Neural network and fuzzy logic"一行（[46,121–132]）和 §5.5 非线性重构方案列表里的 neural networks；无强化学习、无学习型 FDD。 |

## 7. 可信度标注
- 版本：2003 IFAC SAFEPROCESS 会议版（印刷页 257–268），**不是** 2008 Annu. Rev. Control 期刊版；卡内一切页码为本 PDF 页码。
- 全部引文来自 R_P06.txt（扫描 + OCR）。OCR 文字层在每页重复一遍，且有识别错误（"FrCS/AFrCS" 实为 FTCS/AFTCS）；引文选取无明显识别错误的句子，已逐条用脚本对照 R_P06.txt 核对；第 3 页（Table 1、分类树）已对照页面图像；Table 1 中 "Neural network and fuzzy logic" 一行和 "Pseudo-Inverse (PI) or Control Mixer" 的字样取自页面图像。
- 参考文献表 OCR 受损严重，所以"代表论文"一栏只给编号和文本中可读的信息，没有补全题目；F2 一行因此只给编号区间，没有具体论文。
- 未核实：Table 2 中 Robots 对应的 4 篇论文的实际内容（只读了题目）。
