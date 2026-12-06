# 明天用学校图书馆账号要做的事（综述树补漏清单）

> **核对说明**：本表所有 DOI 于 2026-12-06 经 Crossref（api.crossref.org）核对，题名、作者、刊名、年份与下表一致。
> 若点开链接是另一篇文章，请不要使用该链接，改用每条里的"搜索用标题"（带引号）在出版社网站或图书馆检索，并告诉我条目编号。
> 无法核实的条目标有【DOI 未核实，请按标题搜索】（目前仅第 6 条，已关闭）；第 3 条的 DOI 经核实无误，出问题的原因待你告知所打开的页面。

更新：2026-12-06（晚，学生下载 22 个文件后逐条打勾；☑ 已拿到并写卡，◐ 只拿到一部分或别的版本，☒ 已关闭）。所有 PDF 存到 `D:/LYY/Graduation_Project/01_papers/survey_tree/`，文件名用"年份_第一作者_关键词.pdf"（例如 `2008_zhang_ftc_review.pdf`）。拿到一篇就在本表"状态"一栏打勾，并告诉我（我会补读、补卡片、改树）。

**按重要性排序**。"替代品可靠度"说明：没拿到原文时我们用了什么来顶替、顶替得怎么样。

## 一、最重要：直接影响树和选题判断（先做）

| # | 文献 | 去哪里找 | 为什么没拿到 | 我们现在用的替代品 / 可靠度 | 状态 |
|---|---|---|---|---|---|
| 1 | Liu Zikang, He Deqiang, Xu Yuan, Jin Zhenzhen, "Fault diagnosis and fault-tolerant control of in-wheel motors: a review", *Measurement Science and Technology* 37(28):282002, 2026，DOI [10.1088/1361-6501/ae80f0](https://doi.org/10.1088/1361-6501/ae80f0)<br>**搜索用标题**：`Fault diagnosis and fault-tolerant control of in-wheel motors: a review` | IOP Science（学校订阅）；不行再试知网外文库 | 出版社页面写"all rights reserved"，脚本只拿到网页不是 PDF | 无直接替代；轮毂电机容错只用了 Stolte 2021 车辆综述（预印本）。**与 Go2-W 的轮子最相关，优先** | ☑（2026-12-06） `Fault diagnosis and fault-tolerant control of in-wheel motors.pdf` → 卡 `cards/N6_2026_liu_inwheelmotor.CN.md` |
| 2 | Zhang Youmin, Jiang Jin, "Bibliographical review on reconfigurable fault-tolerant control systems", *Annual Reviews in Control* 32(2):229–252, 2008，DOI [10.1016/j.arcontrol.2008.03.008](https://doi.org/10.1016/j.arcontrol.2008.03.008)<br>**搜索用标题**：`Bibliographical review on reconfigurable fault-tolerant control systems` | ScienceDirect（Elsevier） | 付费墙；作者主页、开放仓库都没找到预印本 | Abbaspour 等 2020（Electronics，开放获取，引用 212）+ Khan 等 2025（AI Review）。**可靠度中**：概念覆盖够用，但缺这篇经典的分类和历史脉络（S2 引用 2737，是容错控制领域的锚点综述） | ◐（2026-12-06） 只拿到 **2003 年 IFAC SAFEPROCESS 会议版**（12 页扫描件，`Bibliographical review on reconfigurable fault-tolerant control systems.pdf`），不是 2008 年 *Annu. Rev. Control* 期刊版（24 页）→ 卡 `cards/N1_2003_zhang_reconfigftc.CN.md`。期刊版仍缺（低优先：会议版已给出分类框架） |
| 3 | Johansen Tor A., Fossen Thor I., "Control allocation — A survey", *Automatica* 49(5):1087–1103, 2013，DOI [10.1016/j.automatica.2013.01.035](https://doi.org/10.1016/j.automatica.2013.01.035)（2026-12-06 复核：Crossref 与 doi.org 均解析到这篇，作者、刊、页码全部吻合，DOI 本身无误；若你点开是医学文章，请改用出版社直达链接 [ScienceDirect pii S0005109813000368](https://www.sciencedirect.com/science/article/pii/S0005109813000368)，并把你实际打开的页面标题告诉我）<br>**搜索用标题**：`Control allocation — A survey Johansen Fossen` | ScienceDirect | 付费墙；NTNU 开放仓库未检到接受稿 | Blaha 等 2023（Actuators，航空）+ Stolte 2021（车辆）+ Milz & Looye 2026（预印本）。**可靠度中**：航空、车辆两头都有，但缺"船舶 + 容错分配"部分和 Johansen 本人对线性 / 非线性分配的权威分类 | ☑（2026-12-06） `Control allocation — A survey.pdf` → 卡 `cards/N2_2013_johansen_controlallocation.CN.md` |
| 4 | Gu Yan, Shi Guanya, Shi Fan, Chang I-Chia, Wang Yen-Jen, Cheng Qilong, Olkin Zachary, Lopez-Sanchez Ivan, Feng Yunchu, Zhang Jian, Ames Aaron D., Su Hao, Sreenath Koushil（13 人），"Evolution of humanoid locomotion control", *Science Robotics* 11(117), 2026-08-19，DOI [10.1126/scirobotics.aed3973](https://doi.org/10.1126/scirobotics.aed3973)<br>**搜索用标题**：`Evolution of humanoid locomotion control` | Science 官网（学校订阅）；作者主页可能有 author version | 付费墙，未见预印本 | 无；人形 2026 只靠 Gu 等 2025 T-Mech 综述。**2026 主链候选**，拿到后我加为一轮 | ☑（2026-12-06） `Evolution of humanoid locomotion control.pdf` → 卡 `cards/2026_gu_humanoid_scirob.CN.md` |
| 5 | Noun Ziad, Saied Majd, Muhieddine Hamze, Shraim Hassan, Francis Clovis, Noura Hassan, "Reinforcement learning in fault tolerance and diagnosis fields: A literature review", *Annual Reviews in Control* 61:101055, 2026，DOI [10.1016/j.arcontrol.2026.101055](https://doi.org/10.1016/j.arcontrol.2026.101055)<br>**搜索用标题**：`Reinforcement learning in fault tolerance and diagnosis fields: A literature review` | ScienceDirect | 付费墙 | 无；"RL 用于容错控制"的综述只有 Khan 等 2025 的一节。**能直接回答"学习型容错控制在控制圈已经做到哪"** | ☑（2026-12-06） `Reinforcement learning in fault tolerance and diagnosis fields.pdf` → 卡 `cards/N1_2026_noun_rlftc.CN.md` |
| 6 | "Damage-Aware Quadruped Locomotion: Zero-Shot Adaptation to Motor Failures via Pain-Inspired RL"（CoRL 2026，标题与作者来自我们早先的记录）。**【DOI 未核实，请按标题搜索】**：2026-12-06 在 Crossref、OpenAlex、arXiv 均未检索到该题，无法确认作者与正式标题 | OpenReview（CoRL 2026）、作者主页、arXiv 按标题搜 | 未找到 arXiv 版 | 无。**查新风险项**：可能涉及故障严重度估计、降级、评测指标（迁移表 T4、T6、T18） | ☒ 关闭（2026-12-06）：已尽力检索（arXiv、Crossref、OpenAlex、学生用学校账号），拿不到全文；仅按标题评估：普通四足电机故障，标题未涉及轮足；来源是 11 月会议普查抓取的录用列表，未经原始页面核对。只作低权重风险备注：CoRL 2026 论文集公开后复查一次，**不再是学生待办** |

## 二、补全文：替代品已有，但原文能提高可信度

| # | 文献 | 去哪里找 | 为什么没拿到 | 替代品 / 可靠度 | 状态 |
|---|---|---|---|---|---|
| 7 | Bjelonic Marko, Klemm Victor, Lee Joonho, Hutter Marco, "A Survey of Wheeled-Legged Robots", in *Robotics in Natural Settings (CLAWAR 2022)*, Lecture Notes in Networks and Systems 530:83–94, 2022，DOI [10.1007/978-3-031-15226-9_11](https://doi.org/10.1007/978-3-031-15226-9_11)<br>**搜索用标题**：`A Survey of Wheeled-Legged Robots` | SpringerLink（学校订阅） | Springer 付费，无 arXiv | Ha 等 IJRR 综述 §8.5 + Frey 等 2026 Sci. Robot.。**可靠度中**：轮足硬件与模型基控制的权威整理缺失 | ☑（2026-12-06） `A Survey of Wheeled-Legged Robots.pdf`（Git LFS；实为整本 CLAWAR 2022 论文集 633 页，综述在 PDF 第 109–119 页）→ 卡 `cards/2022_bjelonic_wheeledlegged.CN.md` |
| 8 | Pillai Nisha, Cummins Logan, Mittal Sudip, Amiri Golilarz Noorbakhsh, Rahimi Shahram, Perkins Andy, "A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems: Fault Detection, Diagnosis, Prognosis, and Fault-Tolerant Control", Preprints.org（MDPI），2026-09-29，预印本，DOI [10.20944/preprints202609.2443.v1](https://doi.org/10.20944/preprints202609.2443.v1)；页面 https://www.preprints.org/manuscript/202609.2443<br>**搜索用标题**：`A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems` | 浏览器直接打开 https://www.preprints.org/manuscript/202609.2443 下载 PDF（不需要账号，只是脚本被 403） | 网站拒绝脚本访问 | 无。唯一含足式的容错综述，但未同行评审 | ☑（2026-12-06） `A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems.pdf` → 卡 `cards/N1_2026_pillai_robotpdm.CN.md` |
| 9 | Manchester Ian R., Wang Ruigang, Barbara Nicholas H., "Neural Networks in the Loop: Learning with Stability and Robustness Guarantees", *Annual Review of Control, Robotics, and Autonomous Systems* 9(1):181–214, 2026，DOI [10.1146/annurev-control-022624-032459](https://doi.org/10.1146/annurev-control-022624-032459)<br>**搜索用标题**：`Neural Networks in the Loop: Learning with Stability and Robustness Guarantees` | 浏览器打开 DOI（开放获取，只是脚本被 403） | 脚本 403 | Wang 等 2026 安全证书综述、Hsu 等 2024。可靠度中高 | ☑（2026-12-06） `Learning with Stability and Robustness Guarantees.pdf` → 卡 `cards/N4_2026_manchester_nnloop.CN.md` |
| 10 | French Thomas, Kosierb Patrick, Wu Yuandi, McCafferty-Leroux Alex, Gadsden S. Andrew, "Fault detection for serial robotic manipulators: A review", *Robotics and Autonomous Systems* 205:105611, 2026，DOI [10.1016/j.robot.2026.105611](https://doi.org/10.1016/j.robot.2026.105611)；SSRN 预印本 "Fault detection for Robotic Manipulators: A Review"，DOI [10.2139/ssrn.5958875](https://doi.org/10.2139/ssrn.5958875)<br>**搜索用标题**：`Fault detection for serial robotic manipulators: A review` | 浏览器打开（开放获取）；或 SSRN 10.2139/ssrn.5958875 | 脚本 403 | Quamar & Nasir 2024（预印本，质量一般）。N3 领域**唯一的 2026 综述** | ☑（2026-12-06） `Fault detection for serial robotic manipulators.pdf` → 卡 `cards/N3_2026_french_manipulatorfd.CN.md` |
| 11 | Aner Elsayed Atif, Awad Mohammed Ibrahim, ElHady Nancy E., Shehata Omar M., "A systematic review of fault-tolerant control strategies for unmanned aerial vehicles: From model-based to learning-augmented approaches", *Aerospace Science and Technology* 180:113916, 2026（Crossref 记卷期为 2027-01 期），DOI [10.1016/j.ast.2026.113916](https://doi.org/10.1016/j.ast.2026.113916)<br>**搜索用标题**：`A systematic review of fault-tolerant control strategies for unmanned aerial vehicles: From model-based to learning-augmented approaches` | ScienceDirect | 付费墙 | Fourlas & Karras 2021。可靠度中：缺 2021 后的学习型容错 | ☑（2026-12-06） `A systematic review of fault-tolerant control strategies for unmanned aerial vehicles....pdf` → 卡 `cards/N6_2026_aner_uavftc.CN.md` |
| 12 | Wang Wenjie, Shu Ran, Yu Yijie, Chu Zhigang, Shu Hongyu, "Data-driven integration of wheel force sensing and yaw stability control in distributed drive electric vehicle: A review and perspective", *Annual Reviews in Control* 61:101051, 2026，DOI [10.1016/j.arcontrol.2026.101051](https://doi.org/10.1016/j.arcontrol.2026.101051)<br>**搜索用标题**：`Data-driven integration of wheel force sensing and yaw stability control in distributed drive electric vehicle: A review and perspective` | ScienceDirect | 付费墙 | Stolte 2021。与"轮子做力分配"相关 | ☑（2026-12-06） `Data-driven integration of wheel force sensing and yaw stability control....pdf` → 卡 `cards/N6_2026_wang_wheelforce.CN.md` |
| 13 | (a) Jiang Jin, Yu Xiang, "Fault-tolerant control systems: A comparative study between active and passive approaches", *Annual Reviews in Control* 36(1):60–72, 2012，DOI [10.1016/j.arcontrol.2012.03.005](https://doi.org/10.1016/j.arcontrol.2012.03.005)；(b) Yu Xiang, Jiang Jin, "A survey of fault-tolerant controllers based on safety-related issues", *Annual Reviews in Control* 39:46–57, 2015，DOI [10.1016/j.arcontrol.2015.03.004](https://doi.org/10.1016/j.arcontrol.2015.03.004)<br>**搜索用标题**：`Fault-tolerant control systems: A comparative study between active and passive approaches；A survey of fault-tolerant controllers based on safety-related issues` | ScienceDirect | 付费墙 | Abbaspour 2020 §3。被动 / 主动容错取舍的原始权威表述 | ◐（2026-12-06） 文件名写两篇，但 PDF（12 页）**只有 (b) Yu & Jiang 2015** → 卡 `cards/N1_2015_yu_safetyftc.CN.md`；**(a) Jiang & Yu 2012 仍缺**（低优先） |
| 14 | Visinsky Monica L., Cavallaro Joseph R., Walker Ian D., "Robotic fault detection and fault tolerance: A survey", *Reliability Engineering & System Safety* 46(2):139–158, 1994，DOI [10.1016/0951-8320(94)90132-5](https://doi.org/10.1016/0951-8320(94)90132-5)<br>**搜索用标题**：`Robotic fault detection and fault tolerance: A survey` | ScienceDirect；Rice 大学仓库（已迁到 repository.rice.edu，按标题搜） | Rice 旧链接 403，仓库已迁移 | Zhang 等 2017 Resilient Robots。机器人容错的经典起点 | ☐ |
| 15 | Blanke Mogens, Kinnaert Michel, Lunze Jan, Staroswiecki Marcel, *Diagnosis and Fault-Tolerant Control*, 3rd ed., Springer 2016，DOI [10.1007/978-3-662-47943-8](https://doi.org/10.1007/978-3-662-47943-8)<br>**搜索用标题**：`Diagnosis and Fault-Tolerant Control Blanke Kinnaert Lunze Staroswiecki` | SpringerLink 电子书；图书馆纸本 | 付费 | 无。只需看第 1–2 章（被动 / 主动容错分类、可重构性定义）和第 5 章（结构分析，判断"哪些故障可诊断"，对应迁移表 T10） | ☑（2026-12-06） `Diagnosis and Fault-Tolerant Control Blanke....pdf`（701 页）→ 只读第 1、4、5、8、9 章相关节 → 卡 `cards/N1_2016_blanke_textbook.CN.md` |
| 16 | Khalastchi Eliahu, Kalech Meir, "On Fault Detection and Diagnosis in Robotic Systems", *ACM Computing Surveys* 51(1):1–24, 2018，DOI [10.1145/3146389](https://doi.org/10.1145/3146389)<br>**搜索用标题**：`On Fault Detection and Diagnosis in Robotic Systems` | ACM Digital Library | 付费墙 | Quamar 2024、Fourlas 2021 | ☑（2026-12-06） `On Fault Detection and Diagnosis in Robotic Systems.pdf` → 卡 `cards/N1_2018_khalastchi_robotfdd.CN.md` |
| 17 | Robey Alexander, Ravichandran Zachary, Jones Eliot Krzysztof, Perlo Jared, Barez Fazl, Kumar Vijay, Kolter J. Zico, Hassani Hamed, Pappas George J.，"Beyond alignment: Why robotic foundation models need context-aware safety", *Science Robotics* 11(113), 2026-04-29，DOI [10.1126/scirobotics.aef2191](https://doi.org/10.1126/scirobotics.aef2191)<br>**搜索用标题**：`Beyond alignment: Why robotic foundation models need context-aware safety` | Science 官网 | 付费墙 | 无（观点文章，非综述） | ☑（2026-12-06） `Beyond alignment....pdf` → 卡 `cards/N4_2026_robey_contextsafety.CN.md` |
| 18 | (a) Kurniawan Irfan Tito, Zhu Wei, Owaki Dai, Hayashibe Mitsuhiro, "Learning Perceptive Legged Robot Locomotion in the Real World: A Systematic Review", *IEEE Robotics & Automation Magazine* 33(1):8–23, 2026，DOI [10.1109/MRA.2025.3639794](https://doi.org/10.1109/MRA.2025.3639794)；(b) Cao Yifeng, He Junpeng, Li Bingxian, Xu Songchen, Tao Xiaowen, Fan Lili, Wen Weisong, Cao Dongpu, "Humanoid Robot Locomotion in Unstructured Environments: A Survey and Perspectives", *IEEE Robotics & Automation Magazine* 2026:2–15，DOI [10.1109/MRA.2026.3703697](https://doi.org/10.1109/MRA.2026.3703697)<br>**搜索用标题**：`Learning Perceptive Legged Robot Locomotion in the Real World: A Systematic Review；Humanoid Robot Locomotion in Unstructured Environments: A Survey and Perspectives` | IEEE Xplore | 付费墙 | Frey 2026 已覆盖足式 2026。分量中 | ☑（2026-12-06） (a) `Learning Perceptive Legged Robot Locomotion....pdf` → `cards/2026_kurniawan_perceptive.CN.md`；(b) `Humanoid Robot Locomotion in Unstructured Environments.pdf` → `cards/2026_cao_humanoid_unstructured.CN.md` |
| 19 | Frey 等（Frey, Mattamala, Park, Mittal 等共 8 人），"Advances, challenges, and opportunities for legged robots", *Science Robotics* 11(116):eaee0787, 2026-07-29，DOI [10.1126/scirobotics.aee0787](https://doi.org/10.1126/scirobotics.aee0787)（的**正式排版版**）<br>**搜索用标题**：`Advances, challenges, and opportunities for legged robots` | Science 官网 | 我们读的是作者版（author version），页码与正式版不同 | 作者版内容可信；只影响引用页码 | ☑（2026-12-06） `Advances, challenges, and opportunities for legged robots.pdf`（正式排版版）→ 升级旧卡 `cards/2026_frey_legged_scirob.CN.md`（见卡内"与旧卡的差别"） |

## 三、需要读全文核对的一手论文（迁移表里"未核"的格子）

| # | 论文 | 要核什么 | 去哪里找 | 状态 |
|---|---|---|---|---|
| 20 | (a) Yang Jung-Min, "Fault-tolerant crab gaits and turning gaits for a hexapod robot", *Robotica* 24(2):269–270, 2006（Crossref 记 2005-10-31 在线，卷期 24(2)），DOI [10.1017/S0263574705002237](https://doi.org/10.1017/S0263574705002237)；(b) 四足版本：Yang Jung-Min, "Fault-tolerant gaits of quadruped robots for locked joint failures", *IEEE Trans. Systems, Man, and Cybernetics, Part C* 32(4):507–516, 2002，DOI [10.1109/TSMCC.2002.807274](https://doi.org/10.1109/TSMCC.2002.807274)；另有 Yang, "Crab walking of quadruped robots with a locked joint failure", *Advanced Robotics*, 2003，DOI [10.1163/156855303770558660](https://doi.org/10.1163/156855303770558660)<br>**搜索用标题**：`Fault-tolerant crab gaits and turning gaits for a hexapod robot；Fault-tolerant gaits of quadruped robots for locked joint failures` | 是否给出"锁死关节下哪些步态可行"的判据（迁移表 T5，可直接借给轮足的受力可行性判据） | Cambridge Core（Robotica）、IEEE Xplore | ◐（2026-12-06） 只拿到 (b) 四足 2002 `Fault-tolerant gaits of quadruped robots for locked joint failures.pdf` → 卡 `cards/P_2002_yang_ftgaits.CN.md`；(a) 六足 Robotica 2006 与 Crab walking 2003 仍缺（低优先） |
| 21 | Bongard Josh, Zykov Victor, Lipson Hod, "Resilient Machines Through Continuous Self-Modeling", *Science* 314(5802):1118–1121, 2006，DOI [10.1126/science.1133687](https://doi.org/10.1126/science.1133687)<br>**搜索用标题**：`Resilient Machines Through Continuous Self-Modeling` | 是否"主动选动作来区分候选模型"（迁移表 T9） | Science 官网 | ☐ |
| 22 | (a) Kosta Adarsh Kumar, Roy Kaushik, "SG-CPG: Severity-Gated Central Pattern Generators for Adaptive Quadruped Locomotion under Continuous Actuator Degradation", arXiv:[2609.25687](https://arxiv.org/abs/2609.25687)；(b) Zhong Yudong, Mai Pengfei, Guo Sikai, Cao Jiahang, Bi Zhihai, Liu Qiuyue, Feng Ziyan, Zhou Jinni, Ma Jun, "FT-WBC: Learning Fault-Tolerant Whole-Body Control for Legged Loco-Manipulation", arXiv:[2606.24466](https://arxiv.org/abs/2606.24466)；(c) Turrisi Giulio, Pali Ozan, Oneto Luca, Semini Claudio, "Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion", arXiv:[2606.25965](https://arxiv.org/abs/2606.25965)（三个 id 均经 arXiv API 核实，题目、作者吻合）<br>**搜索用标题**：`SG-CPG: Severity-Gated Central Pattern Generators；FT-WBC: Learning Fault-Tolerant Whole-Body Control；Mixture-of-Experts RL for Fault-Tolerant Legged Locomotion` | SG-CPG 的严重度是估计的还是给定的；FT-WBC、MoE 有没有误诊 / 延迟实验（T4、T17）。arXiv 免费，脚本没解析出 MoE 的 PDF，手动下载即可 | arXiv | ☑（2026-12-06） 三篇全有：(a) SG-CPG → `cards/P_2026_sgcpg.CN.md`；(b) FT-WBC → `cards/P_2026_ftwbc.CN.md`；(c) MoE → `cards/P_2026_moe_ftloco.CN.md` |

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

## 2026-12-06 晚：拿到 22 个文件之后，还缺什么

22 个文件已全部读完、写卡、抽查（对应关系见上表的 ☑ / ◐，汇总见 [`06_fulltext_update_2026-12-06.CN.md`](06_fulltext_update_2026-12-06.CN.md)）。还缺的按重要性排：

| 优先 | 条目 | 为什么要 | 去哪里 |
|---|---|---|---|
| ☑ 高 | **新增**（☑ 2026-12-06 深夜：学生已下载 `Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures.pdf`，已读全文 → 卡 `cards/P_2025_liu_gruftc.CN.md`；没有估错实验，04 第四部分改变条件 9 未触发）：Liu K., Wang Z., Li B., Zhu L., Ding H., "Fault Joint Detection and Adaptive Fault-Tolerant Control of Legged Robots Under Joint Partial Failures", *IEEE RA-L* 10:10234–10241, 2025，DOI [10.1109/LRA.2025.3598620](https://doi.org/10.1109/LRA.2025.3598620)（DOI 取自 Pillai 2026 参考文献表，未经 Crossref 核对） | Pillai 综述说它用连续"力矩保留率"估计部分失效并自适应补偿；它改写了迁移表 T4，并决定 04 第四部分改变条件第 9 条（有没有做"估计误差的影响"） | IEEE Xplore |
| ☑ 高 | **新增（候选 gap 1 依据）**：Rohrs, Valavani, Athans, Stein, "Robustness of continuous-time adaptive control algorithms in the presence of unmodeled dynamics", *IEEE TAC* 30(9):881–889, 1985，DOI [10.1109/TAC.1985.1104070](https://doi.org/10.1109/TAC.1985.1104070) | "自适应在未建模动态下可能比固定设计更差"的经典原文 | ☑ 2026-12-06 深夜：学生已下载 `Robustness_of_continuous-time_adaptive_control_algorithms_in_the_presence_of_unmodeled_dynamics.pdf`，已读全文 → 卡 `cards/NC_1985_rohrs_adaptive.CN.md` |
| ☒ 高 | **新增（候选 gap 1 依据）**：Hespanha, Liberzon, Morse, "Overcoming the limitations of adaptive control by means of logic-based switching", *Systems & Control Letters* 49(1):49–65, 2003，DOI [10.1016/S0167-6911(02)00342-0](https://doi.org/10.1016/S0167-6911(02)00342-0) | 监督切换：按闭环预测误差在候选控制器间切换 | **学校未订阅**。替代：在 Yale 课题组站点找到期刊版式的同文副本（https://www.eng.yale.edu/controls/2003/overcoming.pdf），已读全文 → 卡 `cards/NC_2003_hespanha_switching.CN.md`；与原文无内容差别，**不再是学生待办** |
| 中 | **新增（候选 gap 2）**："Residual Policy Optimization With Trust Region Constraints: A Learning Framework for Stable and Agile Wheel-Legged Locomotion", *IEEE T-ASE*, 2025，DOI [10.1109/TASE.2025.3620908](https://doi.org/10.1109/TASE.2025.3620908)；另 *Machines* 14(5):568, 2026，DOI [10.3390/machines14050568](https://doi.org/10.3390/machines14050568)（开放获取，脚本被 403，浏览器可下） | 两篇轮足 RL 是否有推扰 / 侧向力评测，决定"轮足持续侧向力未见"是否成立（[查新 §7](../novelty/candidate_gaps_prior_art_2026-12-06.CN.md)） | IEEE Xplore；MDPI |
| 高 | 第 23–26 项原生检索（IEEE Xplore、Google Scholar、知网 / 万方、OpenReview） | 查新覆盖面仍只有 arXiv + 网页检索；轮足容错是否已有人做，这是最后一道关 | 同第四节 |
| 中 | **新增**：MoE 代码仓库 `github.com/iit-DLSLab/fault-locomotion-isaaclab`（论文 p.1 给出）：看评测脚本里专家是由**真值标签**还是**诊断网络输出**选的 | 论文没写明（卡 P_2026_moe_ftloco 第 4 节）；如果它将来作为 F（误诊分析）的被测对象，这一点必须先弄清 | 浏览器打开 GitHub |
| 中 | **新增**：FT-WBC 项目页 https://ft-wbc.github.io/ 有没有代码 / 权重 | 论文正文未声明（卡 P_2026_ftwbc 第 6 节） | 浏览器 |
| 中 | **新增**：Wang Z., Li H., Du Y., Chen Z., "Learning-Based Fault Identification and Fault-Tolerant Control for Quadruped Robots With Small Samples", *IEEE TIE* 2025；Allard M., Flageat M., Lim B., Cully A., "Getting robots back on track by reconstituting control in unexpected situations with online learning", *Nature Communications* 17:3715, 2026 | 都由 Pillai 综述转述（p.15），原文未读；前者是足式学习型故障识别 + 容错，后者涉及 T11（在线学习恢复） | IEEE Xplore；Nature Communications（开放获取） |
| 低 | 第 21 项 Bongard 2006 *Science* | 迁移表 T9（主动探测）仍"未核" | Science 官网 |
| 低 | 第 2 项期刊版 Zhang & Jiang 2008（只拿到 2003 会议版）；第 13 (a) 项 Jiang & Yu 2012（文件里只有 2015 那篇） | 会议版和 2015 版已覆盖主要观点，期刊版只提高引用的准确性 | ScienceDirect |
| 低 | 第 14 项 Visinsky 1994；第 20 (a) 项 Yang 六足 Robotica 2006 与 Crab walking 2003 | 历史起点与 T5 的 (b) 栏补全 | ScienceDirect；Cambridge Core |
| — | 第 27–29 项问导师 | 不变 | — |

**已关闭、不用再做**：第 6 项 CoRL 2026 "Damage-Aware Quadruped Locomotion"（见表中说明，只在 CoRL 2026 论文集公开后由我们复查一次）。

**你下载的文件里有三处和清单不一样**（不是你的错，只是记录）：(1) `A Survey of Wheeled-Legged Robots.pdf` 是整本 CLAWAR 2022 论文集（633 页），综述在 PDF 第 109–116 页；同书第 145–153 页还有一篇 Lee、Bjelonic、Hutter 的轮足 RL 论文，已顺带看过。(2) `Fault-tolerant control systems_A comparative study ..._A survey of ...pdf` 只有 2015 那一篇。(3) `Bibliographical review ...pdf` 是 2003 年会议版。

## 六、2026-12-07 凌晨：候选 gap"解法地图"之后的统一清单

背景：7 个候选 gap（含你昨晚的两条手测线索）的解法地图见 [`../novelty/gap_solution_map_2026-12-07.CN.md`](../novelty/gap_solution_map_2026-12-07.CN.md)。下表是这一轮**拿不到全文**的条目，按对排序的影响排列。DOI 都于 2026-12-07 经 Crossref 核过题名与刊名（Breach 一条 Crossref 未命中，已标）。

### 6.1 付费 / 被拦的全文

| 优先 | 文献（准确题名） | DOI / 位置 | 为什么要 |
|---|---|---|---|
| 高 | "Residual Policy Optimization With Trust Region Constraints: A Learning Framework for Stable and Agile Wheel-Legged Locomotion"，*IEEE T-ASE* 2025（上一轮已列，仍缺） | 10.1109/TASE.2025.3620908 | 候选 #2：唯一可能做过轮足推扰评测的期刊文；Crossref 无摘要 |
| 高 | 轮腿 "Contrastive History-Aware RL"，*Machines* 14(5):568，2026（开放获取，但 MDPI 对脚本返回 403） | 10.3390/machines14050568 | #2、#7：摘要提到用髋关节偏离惩罚抑制摩擦引起的偏航；浏览器直接下载即可 |
| 中 | Safonov & Tsao, "The unfalsified control concept and learning", *IEEE TAC* 42(6), 1997 | 10.1109/9.587340 | #1：按闭环后果证伪控制器的源头，想法方向用到它 |
| 中 | Anderson 等, "Multiple model adaptive control with safe switching", *Int. J. Adaptive Control and Signal Processing* 2001 | 10.1002/acs.684 | #1：多模型切换的覆盖条件 |
| 中 | 转弯时的步态策略（生物力学，bioRxiv 2026） | 10.64898/2026.01.12.699101（bioRxiv 对脚本 403） | #6：跨领域看"边走边转"为何难 |
| 低 | Sha, "Using simplicity to control complexity", *IEEE Software* 2001 | 10.1109/MS.2001.936213 | #1：Simplex 源头，目前只用 Hobbs 2023 的转述 |
| 低 | Annpureddy 等, "S-TaLiRo: A Tool for Temporal Logic Falsification for Hybrid Systems", TACAS 2011 | 10.1007/978-3-642-19835-9_21 | #3：证伪式测试的源头 |
| 低 | Donzé, "Breach, A Toolbox for Verification and Parameter Synthesis of Hybrid Systems", CAV 2010 | Crossref 未命中，SpringerLink 按题名搜 | #3 同上 |
| 低 | Grabisch & Roubens, "An axiomatic approach to the concept of interaction among players in cooperative games", *Int. J. Game Theory* 1999 | 10.1007/s001820050125 | #3：Shapley 交互指数（≥ 3 个因素时才需要） |
| 低 | Burgess 等, "Classifying ecosystem stressor interactions: Theory highlights the data limitations of the additive null model and the difficulty in revealing ecological surprises", *Global Change Biology* 2021 | 10.1111/gcb.15630 | #3：零模型选择的第二个来源 |
| 低 | Gomes & Pinto, "Systematic Literature Review on Hybrid Robotic Vehicles", *Robotics* 13(3):34, 2024（MDPI 开放获取，但对脚本返回 403） | 10.3390/robotics13030034 | 2024–2026 唯一找到的腿-轮混合综述候选（非学习专题）；主动轮足的学习型综述检索未见。浏览器直接下载即可 |
| 低 | Sculley 等, "Winner's Curse? On Pace, Progress, and Empirical Rigor", ICLR 2018 Workshop | OpenReview 按题名搜 | 方法笔记：只有题录 |

### 6.2 新主题的检索式（直接粘贴）

IEEE Xplore（Command Search）：
- 门控 / 切换：`("adaptive" AND ("robust policy" OR "fallback" OR "switching")) AND ("legged" OR "quadruped") AND ("reinforcement learning")`
- 侧向力：`("wheel-legged" OR "wheeled-legged" OR "wheeled quadruped") AND ("lateral" OR "rollover" OR "push" OR "disturbance") AND ("reinforcement learning" OR "learning")`
- 组合扰动：`("legged" OR "quadruped") AND ("combined" OR "compound" OR "multiple simultaneous") AND ("disturbance" OR "perturbation" OR "fault") AND "reinforcement learning"`
- 边走边转：`("wheel-legged" OR "wheeled quadruped" OR "skid-steer") AND ("turning" OR "yaw rate" OR "cornering") AND ("velocity tracking" OR "reinforcement learning")`
- 站立漂移：`("wheel-legged" OR "wheeled-legged" OR "wheeled quadruped") AND ("standstill" OR "zero velocity command" OR "stand still" OR "standing") AND "reinforcement learning"`
- 整体变弱：`("legged" OR "quadruped") AND ("motor degradation" OR "torque limit" OR "actuator weakening" OR "loss of effectiveness") AND ("reinforcement learning" OR "reference governor")`

Google Scholar（2024 至今）：
- `"wheeled-legged" OR "wheel-legged" lateral push robustness reinforcement learning`
- `quadruped "zero velocity command" standing drift reinforcement learning`
- `"history encoder" OR "adaptation module" stationary "persistent excitation" legged`
- `legged locomotion "trust" adaptation fallback "robust policy" uncertainty gate`

知网（主题 + 2024–2026）：`轮腿 AND (侧向 OR 侧翻 OR 推扰)`；`轮腿 AND (原地转向 OR 差速转向 OR 转弯) AND 强化学习`；`四足 AND (静止 OR 零速) AND 强化学习`；`四足 AND (电机退化 OR 力矩受限 OR 执行器故障) AND 强化学习`。

OpenReview（CoRL 2025/2026、ICLR 2026、NeurIPS 2025 全文检索）：`wheeled-legged`、`wheel-legged push`、`compound perturbation locomotion`、`adaptation fallback legged`。

### 6.3 不用账号、明天顺手能做的

- 打开 robot_lab 的 Go2-W 资产（或本地 `03_code/gram_innov/scripts/innov/w/mech/go2w_description.urdf`）确认轮距：主编者按 URDF 算出轮接地点距中线约 0.142 m（轮距约 0.28 m），与赛车论文表里的 0.55 m 不一致——这决定侧翻力是约 70 N 还是约 100 N，会改变候选 #2 的判断。
- 在实机上看：零指令站立时，是**腿在变形**还是**轮子在慢慢滚**？这能把 #7 拆成"加奖励就好"和"轮子蠕动"两半。
