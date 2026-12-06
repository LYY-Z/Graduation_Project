# 明天用学校图书馆账号要做的事（综述树补漏清单）

更新：2026-12-06。所有 PDF 存到 `D:/LYY/Graduation_Project/01_papers/survey_tree/`，文件名用"年份_第一作者_关键词.pdf"（例如 `2008_zhang_ftc_review.pdf`）。拿到一篇就在本表"状态"一栏打勾，并告诉我（我会补读、补卡片、改树）。

**按重要性排序**。"替代品可靠度"说明：没拿到原文时我们用了什么来顶替、顶替得怎么样。

## 一、最重要：直接影响树和选题判断（先做）

| # | 文献 | 去哪里找 | 为什么没拿到 | 我们现在用的替代品 / 可靠度 | 状态 |
|---|---|---|---|---|---|
| 1 | Liu 等，in-wheel motor 故障诊断与容错控制综述，*Measurement Science and Technology* 2026，DOI [10.1088/1361-6501/ae80f0](https://doi.org/10.1088/1361-6501/ae80f0) | IOP Science（学校订阅）；不行再试知网外文库 | 出版社页面写"all rights reserved"，脚本只拿到网页不是 PDF | 无直接替代；轮毂电机容错只用了 Stolte 2021 车辆综述（预印本）。**与 Go2-W 的轮子最相关，优先** | ☐ |
| 2 | Zhang, Jiang, "Bibliographical review on reconfigurable fault-tolerant control systems", *Annual Reviews in Control* 32(2):229–252, 2008，DOI [10.1016/j.arcontrol.2008.03.008](https://doi.org/10.1016/j.arcontrol.2008.03.008) | ScienceDirect（Elsevier） | 付费墙；作者主页、开放仓库都没找到预印本 | Abbaspour 等 2020（Electronics，开放获取，引用 212）+ Khan 等 2025（AI Review）。**可靠度中**：概念覆盖够用，但缺这篇经典的分类和历史脉络（S2 引用 2737，是容错控制领域的锚点综述） | ☐ |
| 3 | Johansen, Fossen, "Control allocation — A survey", *Automatica* 49(5):1087–1103, 2013，DOI [10.1016/j.automatica.2013.01.035](https://doi.org/10.1016/j.automatica.2013.01.035) | ScienceDirect | 付费墙；NTNU 开放仓库未检到接受稿 | Blaha 等 2023（Actuators，航空）+ Stolte 2021（车辆）+ Milz & Looye 2026（预印本）。**可靠度中**：航空、车辆两头都有，但缺"船舶 + 容错分配"部分和 Johansen 本人对线性 / 非线性分配的权威分类 | ☐ |
| 4 | Gu 等（Purdue 13 人），"Evolution of humanoid locomotion control", *Science Robotics* 2026-08，DOI [10.1126/scirobotics.aed3973](https://doi.org/10.1126/scirobotics.aed3973) | Science 官网（学校订阅）；作者主页可能有 author version | 付费墙，未见预印本 | 无；人形 2026 只靠 Gu 等 2025 T-Mech 综述。**2026 主链候选**，拿到后我加为一轮 | ☐ |
| 5 | Noun, Saied, …, Noura, "Reinforcement learning in fault tolerance and diagnosis fields: A literature review", *Annual Reviews in Control* 2026，DOI [10.1016/j.arcontrol.2026.101055](https://doi.org/10.1016/j.arcontrol.2026.101055) | ScienceDirect | 付费墙 | 无；"RL 用于容错控制"的综述只有 Khan 等 2025 的一节。**能直接回答"学习型容错控制在控制圈已经做到哪"** | ☐ |
| 6 | 只见标题的一手论文："Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL"（CoRL 2026） | OpenReview（CoRL 2026）、作者主页、arXiv 按标题搜 | 未找到 arXiv 版 | 无。**查新风险项**：可能涉及故障严重度估计、降级、评测指标（迁移表 T4、T6、T18） | ☐ |

## 二、补全文：替代品已有，但原文能提高可信度

| # | 文献 | 去哪里找 | 为什么没拿到 | 替代品 / 可靠度 | 状态 |
|---|---|---|---|---|---|
| 7 | Bjelonic, Klemm, Lee, Hutter, "A Survey of Wheeled-Legged Robots", CLAWAR 2022, LNNS 530:83–94，DOI [10.1007/978-3-031-15226-9_11](https://doi.org/10.1007/978-3-031-15226-9_11) | SpringerLink（学校订阅） | Springer 付费，无 arXiv | Ha 等 IJRR 综述 §8.5 + Frey 等 2026 Sci. Robot.。**可靠度中**：轮足硬件与模型基控制的权威整理缺失 | ☐ |
| 8 | preprints.org 202609.2443，"A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems: Fault Detection, Diagnosis, Prognosis, and Fault-Tolerant Control" | 浏览器直接打开 https://www.preprints.org/manuscript/202609.2443 下载 PDF（不需要账号，只是脚本被 403） | 网站拒绝脚本访问 | 无。唯一含足式的容错综述，但未同行评审 | ☐ |
| 9 | Manchester 等，"Neural Networks in the Loop …", *Annu. Rev. Control Robot. Auton. Syst.* 2026，DOI [10.1146/annurev-control-022624-032459](https://doi.org/10.1146/annurev-control-022624-032459) | 浏览器打开 DOI（开放获取，只是脚本被 403） | 脚本 403 | Wang 等 2026 安全证书综述、Hsu 等 2024。可靠度中高 | ☐ |
| 10 | French 等，"Fault detection for serial robotic manipulators: A review", *Robotics and Autonomous Systems* 2026，DOI [10.1016/j.robot.2026.105611](https://doi.org/10.1016/j.robot.2026.105611) | 浏览器打开（开放获取）；或 SSRN 10.2139/ssrn.5958875 | 脚本 403 | Quamar & Nasir 2024（预印本，质量一般）。N3 领域**唯一的 2026 综述** | ☐ |
| 11 | Aner 等，UAV 容错控制系统综述（"from model-based to learning-augmented"），*Aerospace Science and Technology* 2026，DOI [10.1016/j.ast.2026.113916](https://doi.org/10.1016/j.ast.2026.113916) | ScienceDirect | 付费墙 | Fourlas & Karras 2021。可靠度中：缺 2021 后的学习型容错 | ☐ |
| 12 | Wang 等，分布式驱动电动车轮力感知与横摆稳定控制综述，*Annual Reviews in Control* 2026，DOI [10.1016/j.arcontrol.2026.101051](https://doi.org/10.1016/j.arcontrol.2026.101051) | ScienceDirect | 付费墙 | Stolte 2021。与"轮子做力分配"相关 | ☐ |
| 13 | Jiang, Yu, "Fault-tolerant control systems: A comparative study between active and passive approaches", *Annual Reviews in Control* 36:60–72, 2012，DOI [10.1016/j.arcontrol.2012.03.005](https://doi.org/10.1016/j.arcontrol.2012.03.005)；Yu, Jiang, "A survey of fault-tolerant controllers based on safety-related issues", 同刊 39:46–57, 2015，DOI [10.1016/j.arcontrol.2015.03.004](https://doi.org/10.1016/j.arcontrol.2015.03.004) | ScienceDirect | 付费墙 | Abbaspour 2020 §3。被动 / 主动容错取舍的原始权威表述 | ☐ |
| 14 | Visinsky, Cavallaro, Walker, "Robotic fault detection and fault tolerance: A survey", *Reliability Engineering & System Safety* 46:139–158, 1994，DOI [10.1016/0951-8320(94)90132-5](https://doi.org/10.1016/0951-8320(94)90132-5) | ScienceDirect；Rice 大学仓库（已迁到 repository.rice.edu，按标题搜） | Rice 旧链接 403，仓库已迁移 | Zhang 等 2017 Resilient Robots。机器人容错的经典起点 | ☐ |
| 15 | Blanke, Kinnaert, Lunze, Staroswiecki, *Diagnosis and Fault-Tolerant Control*, 3rd ed., Springer 2016，DOI [10.1007/978-3-662-47943-8](https://doi.org/10.1007/978-3-662-47943-8) | SpringerLink 电子书；图书馆纸本 | 付费 | 无。只需看第 1–2 章（被动 / 主动容错分类、可重构性定义）和第 5 章（结构分析，判断"哪些故障可诊断"，对应迁移表 T10） | ☐ |
| 16 | Khalastchi, Kalech, "On Fault Detection and Diagnosis in Robotic Systems", *ACM Computing Surveys* 51(1), 2018，DOI [10.1145/3146389](https://doi.org/10.1145/3146389) | ACM Digital Library | 付费墙 | Quamar 2024、Fourlas 2021 | ☐ |
| 17 | Robey 等（V. Kumar 组），"Beyond alignment … context-aware safety"，*Science Robotics* 2026 perspective，DOI [10.1126/scirobotics.aef2191](https://doi.org/10.1126/scirobotics.aef2191) | Science 官网 | 付费墙 | 无（观点文章，非综述） | ☐ |
| 18 | 两篇 IEEE RA Magazine 2026：Kurniawan…Hayashibe 真实世界感知足式运动系统综述 DOI [10.1109/MRA.2025.3639794](https://doi.org/10.1109/MRA.2025.3639794)；Cao 等人形非结构化环境运动 DOI [10.1109/MRA.2026.3703697](https://doi.org/10.1109/MRA.2026.3703697) | IEEE Xplore | 付费墙 | Frey 2026 已覆盖足式 2026。分量中 | ☐ |
| 19 | Frey 等 2026 *Science Robotics* 11(116):eaee0787 的**正式排版版** | Science 官网 | 我们读的是作者版（author version），页码与正式版不同 | 作者版内容可信；只影响引用页码 | ☐ |

## 三、需要读全文核对的一手论文（迁移表里"未核"的格子）

| # | 论文 | 要核什么 | 去哪里找 | 状态 |
|---|---|---|---|---|
| 20 | Yang, Kim 等锁死关节容错步态系列，如 "Fault-tolerant crab gaits and turning gaits for a hexapod robot"（*Robotica* 2005 前后）及四足版本（2002） | 是否给出"锁死关节下哪些步态可行"的判据（迁移表 T5，可直接借给轮足的受力可行性判据） | Cambridge Core（Robotica）、IEEE Xplore | ☐ |
| 21 | Bongard, Zykov, Lipson, "Resilient Machines Through Continuous Self-Modeling", *Science* 314:1118–1121, 2006，DOI [10.1126/science.1133687](https://doi.org/10.1126/science.1133687) | 是否"主动选动作来区分候选模型"（迁移表 T9） | Science 官网 | ☐ |
| 22 | SG-CPG（arXiv 2609.25687）、FT-WBC（arXiv 2606.24466）、MoE（arXiv 2606.25965） | SG-CPG 的严重度是估计的还是给定的；FT-WBC、MoE 有没有误诊 / 延迟实验（T4、T17）。arXiv 免费，脚本没解析出 MoE 的 PDF，手动下载即可 | arXiv | ☐ |

## 四、我们跑不了的原生检索（用学校账号做）

| # | 去哪里 | 检索式 | 记录什么 | 状态 |
|---|---|---|---|---|
| 23 | IEEE Xplore（文献类型选 Journals + Magazines，年份 2026） | `"legged" AND (survey OR review)`；`"wheel-legged" OR "wheeled-legged"`；`"fault-tolerant" AND (survey OR review)`；`"control allocation" AND review` | 截图前 20 条题目，标出"综述"和"2026" | ☐ |
| 24 | Google Scholar（时间设 2026 起） | `legged locomotion survey`；`quadruped reinforcement learning review`；`fault-tolerant control survey 2026`；`wheel-legged robot fault tolerant` | 同上，另记引用数最高的 3 篇 | ☐ |
| 25 | 知网 / 万方 | `足式机器人 综述`；`四足机器人 强化学习 综述`；`轮足机器人`；`容错控制 综述`；`控制分配 综述`（均限 2025–2026） | 有没有《自动化学报》《机器人》《控制理论与应用》上的综述；中文综述常有国内团队的轮足工作 | ☐ |
| 26 | OpenReview（CoRL 2026、ICLR 2027 投稿） | `fault`、`damage`、`wheel-legged`、`actuator failure` | 有没有轮足容错的在审稿件（查新） | ☐ |

## 五、问导师（10 分钟）

27. 您认为 2025–2026 年哪一篇足式 / 强化学习控制综述最权威？我们目前用 Frey 等 2026 *Science Robotics*（ETH）和 Ha 等 IJRR 2025。☐
28. 在控制圈，容错控制、控制分配您推荐看哪本书或哪篇综述（是否认可 Zhang & Jiang 2008、Johansen & Fossen 2013、Blanke 教材）？☐
29. 把"轮子顶替失效的腿关节"叫作**功能冗余 / 过驱动系统的容错控制分配**，这个说法在控制圈是否准确？☐

## 已经解决、不用再做的

- Gu 等 2025 人形综述的出处：Crossref 已核到 IEEE/ASME T-Mech 31:2300–2330, 2026-04，DOI 10.1109/TMECH.2025.3579247（原清单第 (c) 项）。
- Frey 等 2026 的出处：Crossref 已核到 *Science Robotics* 11(116):eaee0787, 2026-07-29（只缺正式排版版，见 #19）。
