# 2026｜Passive wheels on legged robots: a survey
- 作者与单位：James Florin Petri、Gerard Lacey（Department of Electronic Engineering, Maynooth University, 爱尔兰）。
- 出处与状态：**正式发表**（Review 类型）。Frontiers in Robotics and AI 13:1857985，2026-06-17 发表（收稿 2026-04-16，修回 2026-05-13，录用 2026-05-14）。DOI 10.3389/frobt.2026.1857985。开放获取（CC BY）。
- 链接：DOI https://doi.org/10.3389/frobt.2026.1857985 ；本地 PDF：`01_papers/survey_tree/2026_petri_wheellegged_passive.pdf`（1.8 MB，共 13 页）。
- 全文获取：已读全文（正式版 PDF，13 页，参考文献在 p11–13）。txt：`S_2026_petri_wheellegged.txt`、`R_2026_petri_wheellegged.txt`，位于 scratchpad/r13/txt/。页码 = PDF 页 = 期刊印刷页（页脚 "Frontiers in Robotics and AI 0x"）。
- 覆盖范围：**只综述"被动轮"（unactuated / passive wheel，又叫"溜冰式"skating）足式机器人**：脚上装不带电机的轮子（滑冰鞋、滑雪板、滑板），靠腿的动作推动自己滑行。涵盖双足、四足、六足及其他构型，共约 92 篇参考文献、Table 1 列出约 35 个系统。**它明确说自己不是主动驱动轮（带电机的轮）的综述**：摘要写"大多数文献关注主动轮变体"，本文反而讲少数派。
- 本卡读法：全文精读（正文只有约 10 页）；参考文献只用于取题录，未逐条核对。

> 白话背景：**主动轮**=轮子有自己的电机，机器人可直接控制轮速（ANYmal on Wheels、Handle 等）；**被动轮**=轮子能自由转，不受电机控制，机器人必须靠腿的蹬、锁、摆来产生前进力。**非完整约束（non-holonomic）**=轮子只能沿自身朝向滚，不能横着走，因此控制更难。**CoT（Cost of Transport，运输成本）**=走单位距离耗多少能量，越低越省。

## 先说清楚：本综述与我们平台（Go2-W）的范围关系
- Go2-W 是**主动驱动轮**的轮足机器人：每条腿末端轮子由电机驱动。本综述的主题恰好是**反面**（被动轮）。所以**它只能部分覆盖我们的平台**：
  - 部分可借用：①学习式控制 vs 模型式控制在"欠驱动/非完整约束"系统上的对比结论（§3，p9–10）；②评测不统一的批评（§4，p10）；③少量用 Unitree Go1 做 RL 的案例（Cho & Kim 2024、Wang et al. 2026、Liu et al. 2025、Yoon et al. 2026，p7）；④"主动轮已被广泛研究、但有机械复杂/功耗/重量/可靠性代价"的一句背景（p2）。
  - **不能借用**：被动轮的推进方法（移动锁定、爪、推进腿、风扇，§2.4）、溜冰步态（swizzle）、制动问题，对主动轮机器人基本无意义。
  - 作者自己把主动轮当"已经充分研究"的背景（"The domain of active wheel-legged robots has been extensively explored", p2），因此**本文无法回答"主动轮足研究是否足够"**，反而间接说明主动轮是文献主流。

## 1. 这篇综述怎么给方法分类
- §1 引言（p1–2）：动机、PRISMA 检索方法。检索截至 2026-03-19，IEEE Xplore / Google Scholar / arXiv / GitHub / Google / YouTube；去重后 198 篇筛选，84 篇入选，经 Inciteful 引用图补漏后共 92 篇参考文献。**纳入标准：必须有真机滑行演示**，只在仿真中的一般排除（p2）。
- §2 溜冰机器人背景，**按腿的构型分类**（p2–9）：§2.1 双足（轮式：单轮 / 直排 inline / 四轮 quad；滑雪双足；滑板双足）；§2.2 四足（Roller-Walker、SkaterBot、ANYmal 冰刀、QSkater、RoboSimian、Go1 溜冰与滑板）；§2.3 其他构型（六足滑板/滑雪、三足、混合主被动轮 Jelly）；§2.4 **推进方法**概览（p8–9）：舵向/swizzle、推滑、移动锁定（mobility locking）、爪/轮罩、推进腿、风扇、可变形腿、重力、刹车（Table 1 的 PM 列 1–9）。
- §3 滑行控制：**模型式 vs 学习式**（p9–10）。
- §4 讨论（p10–11），§5 结论（p11）。
- Table 1（p3–4）：每个系统的类型 T、最高速度 MV、高度 H、重量 W、每腿自由度 D、轮径 WD、滑冰类型 SC、推进方法 PM、是否学习式控制 LC、是否模型式控制 MC、是否在斜坡 ST / 崎岖地形 RT 验证。

对应我们的节点：**M16 轮足混合运动**（整篇，但只是被动轮分支）；**L12**（间接，见第 6 节）；**L6**（评测不统一，§4）；M1/M3/M4/M5/M10/M11/M12：全文没有作为主题出现。

## 2. 方法族与代表论文
| 节点 | 综述里的说法 | 代表论文（[综述引用]） | 综述对它的评价 |
|---|---|---|---|
| M16（被动轮·模型式） | §2.1–2.3：ZMP 规划、质心动力学 + QP、轨迹优化 + 在线 MPC、预计算开环轨迹。 | Takasugi et al. 2019（JAXON 滑板/轮滑，RA-L）；Xu et al. 2024（四足滑板，线性 MPC，ICRA）；Yang et al. 2023a（六足滑板，TMECH） | "在受控条件下仍有效"，但"依赖精确模型与预定义运动结构，难以扩展到复杂地形、快速机动、环境变化"（§4, p10）。 |
| M16（被动轮·学习式） | §2.1–2.3、§3：PPO 等 RL，在 IsaacGym / IsaacLab 训练；奖励项编码物理一致性、左右对称、非完整约束，不依赖显式相位或参考轨迹。 | Gu et al. 2026（SKATER 人形，arXiv 2601.04948）；Cho & Kim 2024（Go1，KSME 会议）；Wang et al. 2026（Go1，arXiv 2603.18408）；Liu et al. 2025（DHAL，Go1 滑板，arXiv 2503.01842）；Li et al. 2025（滑雪六足，RA-L） | 作者结论：RL 速度更高、更适应地形、更能容忍误差；但"可解释性、形式保证、可复现性"仍是挑战（§4, p10）。 |
| M8（模型引导的学习） | Cho & Kim：用简化单刚体模型算地面反力来训练；Bellegarda & Byl 2019：把运动学先验放进 RL。 | Cho & Kim 2024；Bellegarda & Byl 2019（IROS） | 先验显著降低训练样本量（p7）。 |
| M13（隐式步态/先验） | Gu et al. 的"隐式步态表述"、Han et al. 2026（HUSKY）用运动先验学自然蹬滑。 | Gu et al. 2026；Han et al. 2026（arXiv 2602.03205） | 只作案例描述。 |
| M16 的硬件分支 | 被动轮的推进机构（移动锁定、爪、可变形腿、风扇）。 | Chen et al. 2021/2023/2024（QSkater）；Bjelonic et al. 2018（ANYmal 冰刀）；Hung et al. 2025（SKOOTR） | 与主动轮机器人几乎无关。 |
| M1 / M3 / M4 / M5 / M9 / M10 / M11 / M12 / M17 | 全文未作为主题出现（见第 6 节）。 | — | — |

## 3. 局限与开放问题（原文引用）
| 节点 | 原文（逐字） | 位置（§, PDF 页） | 白话解释 |
|---|---|---|---|
| M16 / L12（主流在主动轮） | "Most of the literature focuses on the actuated or active-wheel variant because it is simpler to control." | 摘要, p1 | 作者承认文献大多讲主动轮；本文自己讲少数派被动轮。 |
| L6 / L12a（鲁棒性不被量化） | "Moreover, key aspects such as robustness to disturbances, terrain variability, braking performance, manoeuvrability, and long-term reliability are rarely quantified in a standardized manner." | §4, p10 | 抗扰动鲁棒性、可靠性这类指标很少被标准化地量化。**这是全文与"鲁棒性评测"最接近的一句**，但范围是被动轮溜冰机器人。 |
| L6 | "Another challenge across the literature is the lack of unified evaluation metrics." | §4, p10 | 缺乏统一评测指标；CoT 与最高速度常在不同条件下测，难比较。 |
| L6 | "the absence of consistent benchmarks hinders objective assessment of progress and obscures the true trade-offs between competing designs and control strategies." | §4, p10 | 没有一致的基准，难以客观判断进展和各方案的取舍。 |
| L5 / L13（学习式的代价） | "Nevertheless, challenges remain in terms of interpretability, formal guarantees, and reproducibility" | §4, p10 | 学习式控制的黑箱、缺形式保证、难复现仍是问题。 |
| M16（学习式尚早期） | "The adoption of learned controllers in skating robotics remains in its early stages compared to their widespread implementation in conventional legged systems." | §3, p10 | 滑行机器人里学习式控制的采用仍处早期。 |
| L9 / L3（模型式易受建模误差与扰动影响） | "bipedal skating remains highly sensitive to modelling errors and balance disturbances, with very few examples of truly dynamical bipedal skaters." | §4, p10 | 双足滑行对建模误差和平衡扰动很敏感。 |
| L3（具体工作的局限，案例） | "However, the study does not report performance on rough or discontinuous terrain, does not evaluate performance on slopes, and focuses primarily on continuous swizzle gaits on relatively planar environments, leaving these aspects as open limitations." | §2.1（评 Gu et al. 2026）, p5 | 作者点评：SKATER 未测崎岖地形与斜坡。 |
| L3 | "However, the performance on rough/sloped terrain was not presented." | §2.2（评 Cho & Kim 2024）, p7 | Go1 滑行 RL 同样未报崎岖/斜坡。 |
| L9（硬件风险，仅被动轮） | "at higher wheel angles, there can be considerable tension on the joints, which can lead to failure points or overheating" | §2.4, p9 | 被动轮的"移动锁定"角度越大，关节受力越大，可能发热或成为故障点。这是设计取舍，不是故障容错研究。 |
| M16（被动轮特有） | "Notably, active braking mechanisms for passive wheels are largely absent from current systems" | §4, p10 | 被动轮缺主动制动；对主动轮机器人不适用（主动轮可直接用电机制动）。 |

## 4. 作者点名的未来方向（原文引用）
| 节点 | 原文（逐字） | 位置 | 白话解释 |
|---|---|---|---|
| M16 + 学习式（整体） | "Future research would benefit from a stronger emphasis on integrated system design, combining mechanical innovations such as adaptive braking and transformable limbs with learning-based controllers that exploit these capabilities." | §4, p10 | 未来要把机械创新（自适应刹车、可变形腿）和学习式控制一起设计。 |
| L6 | "Additionally, the development of standardized benchmarks and evaluation protocols would greatly enhance comparability and accelerate progress in this emerging domain." | §4, p10–11 | 要建立标准化基准与评测协议。 |
| L6 / M16 | "Addressing these gaps through integrated mechanical design, learning-based control, and standardised benchmarks would be critical for advancing skating legged robots toward reliable real-world deployment." | §5, p11 | 结论重申：机械设计 + 学习控制 + 标准基准。 |
| 学习式趋势 | "learning-based methods consistently exhibit superior adaptability, robustness to uncertainty, and performance." | §5, p11 | 作者的总体判断（注意这是在被动轮滑行机器人范围内、且是综述者的归纳，不是对照实验；表格 Table 1 显示多数系统并未同时做模型式与学习式对比）。 |

## 5. 与上一篇综述相比
- 与已有卡 `2022_bjelonic_wheeledlegged.CN.md`（Bjelonic 等，CLAWAR 2022，轮足机器人总览，含主动轮、漫游车式、被动轮三类）相比：Bjelonic 总览三类、以主动轮为主、只有一小节 RL；Petri & Lacey **专讲被动轮**，并新增 2023–2026 的学习式案例（SKATER、Wang 2026、DHAL 等）和"学习式 vs 模型式"一节。两篇**都不讲主动轮的鲁棒性评测、故障、恢复**。
- 与 `2026_frey_legged_scirob.CN.md` 等足式综述相比：后者是通用足式，本文只是轮足的一个窄分支。

## 6. 对我们领域的空白说明
- **学习式控制**：有（§3，p9–10），但**仅限被动轮溜冰**；没有主动轮的学习式控制综述，也没有讲域随机化、系统辨识、在线适应、教师-学生等具体学习方法（全文检索无 "randomization"）。Gu et al. 只写"robust sim-to-real transfer"（p5），未给方法细节。
- **鲁棒性 / 扰动**：只在 §4 一句话承认"很少被标准化量化"（p10）；另有个案提到"recovery from perturbations"（Yoon et al. 2026, p7）和"maintaining recovery capabilities"（Liu et al. 2025, p10）。**没有系统的鲁棒性评测框架**。
- **执行器故障 / 损伤（M12W）**：**未提及**。唯一相近的是 p9 关于"关节受力过大可能成为故障点或过热"，那是被动轮设计取舍，不是故障容错。全文检索 "fault" 无匹配。
- **转弯 / 偏航（L12b）**：**只在被动轮语境下涉及**：QSkater-E 增加第 4 个自由度控制轮的偏航角，"the added DoF lowered the turning circle and increased the manoeuvrability of the robot"（p6）；Wang et al. 2026 用 Bayesian 优化搜索轮偏航角（p7）；Li et al. 2025 滑雪六足"tighter turns"（p7/p10）。没有"边走边转（walking while turning）"的评测，更不涉及主动轮差速转向。
- **零指令站立 / 轮子蠕动（L12c）**：**未提及**。只有 Ishihara et al. 2020 的"demonstrating standing on flat ground"（p4）一笔，以及 ALPHRED "bipedal standing"（p8）。被动轮机器人静止时不会像主动轮那样因电机残余输出而"蠕动"，所以这个问题在被动轮语境本就不存在。
- **复合扰动 / 自信地估错（L15 / L10a）**：未提及。
- **门控切换、自适应 vs 鲁棒回退**：未提及。
- **主动轮足机器人**：作者明确放在范围之外，仅在 p1–2 与 p8（"active wheel-legged ... direct controllability"）作背景。

## 7. 可信度标注
- 读的是 Frontiers 官方正式版 PDF（2026-06-17）；所有引文取自 R_ 文本，页码依页脚核对。txt 中有少量乱码字符（如度数符号、破折号），引文已避开。
- 判断类内容（"不能借用""被动轮无蠕动"）是本卡的评价，不是作者所说；作者事实与评价已用"作者说/本卡判断"区分，其中"被动轮静止时不会蠕动"属于机理推断，未经文献验证。
- Table 1 的数值只作整体参考，未逐项核对原论文。参考文献题录取自参考文献表，未逐条核对链接。
- 拿不准：该综述只是单一小团队的综述，引用量暂无（2026-06 刚发表）；作者对"学习式优于模型式"的判断偏乐观，且纳入标准（必须真机）使其对"学习式"的样本有选择性。
- 提议新增节点：无。
