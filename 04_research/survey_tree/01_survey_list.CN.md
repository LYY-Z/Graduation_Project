# 综述清单：候选、取舍与全文状态

核查日期：2026-12-05。引用数取自 Semantic Scholar 批量接口（同日查询），只作"有多少人在用"的参考信号；S2 有时把 arXiv 版和期刊版拆成两条记录，这时两个数都写出。

标记：**全文** = 本次下载 PDF 并通读（转文字后逐条核对引文）；**摘要** = 只看到摘要或检索摘要；**元数据** = 只核到题目、作者、出处。

## 一、主链（按首次公开时间排序，共 8 篇 + 2026 补充 3 篇）

链条按**首次公开年份**排序，因为综述的内容反映它写作时的文献；正式发表年份在"出处"一列写明。

| 轮次 | 首次公开 | 综述 | 作者与单位 | 出处与状态 | 引用信号 | 覆盖范围 | 全文 | 卡片 |
|---|---|---|---|---|---|---|---|---|
| 1 | 2020-09 | Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey | Zhao, Peña Queralta, Westerlund（芬兰图尔库大学） | **正式发表**，IEEE SSCI 2020, pp.737–744（S2 元数据）；[arXiv 2009.13303](https://arxiv.org/abs/2009.13303) | 1227 | 通用 sim-to-real，例子以操作、导航为主；足式只一笔 | 全文（v2，8 页） | [卡片](cards/2020_zhao_sim2real.CN.md) |
| 2 | 2021-02 | How to train your robot with deep reinforcement learning: lessons we have learned | Ibarz, Tan, Finn, Kalakrishnan, Pastor, Levine（Google 机器人组、X、Stanford、UC Berkeley） | **正式发表**，IJRR 40(4–5):698–721, 2021（S2 元数据）；[arXiv 2102.02915](https://arxiv.org/abs/2102.02915) | 738 | 真机深度 RL 的经验教训，含 Minitaur 四足案例 | 全文（v1，22 页） | [卡片](cards/2021_ibarz_howtotrain.CN.md) |
| 3 | 2022-02 | Robust Reinforcement Learning: A Review of Foundations and Recent Advances | Moos, Hansel, Abdulsamad, Stark, Clever, Peters（TU Darmstadt、ABB） | **正式发表**，Mach. Learn. Knowl. Extr. 4(1):276–315, 2022，[DOI 10.3390/make4010013](https://doi.org/10.3390/make4010013) | 204 | 鲁棒 RL 理论（四类鲁棒设计）；没有足式真机内容 | 全文（期刊版 PDF，40 页） | [卡片](cards/2022_moos_robustRL.CN.md) |
| 4 | 2023-01 | A Survey of Meta-Reinforcement Learning（期刊版改名 *A Tutorial on Meta-Reinforcement Learning*） | Beck, Vuorio, Liu, Xiong, Zintgraf, Finn, Whiteson（牛津、Stanford 等） | **正式发表**，Found. Trends Mach. Learn. 18(2–3):224–384, 2025（arXiv 页面 journal-ref，已核）；[arXiv 2301.08028](https://arxiv.org/abs/2301.08028) | 187 | 元强化学习（快速适应）全景，含机器人应用一节 | 全文（**注意：读的是 v4 = 2025 期刊版**，不是 2023 v1） | [卡片](cards/2023_beck_metarl.CN.md) |
| 5 | 2024-06 | Learning-based legged locomotion: state of the art and future perspectives | Ha（Georgia Tech）, Lee（Neuromeka）, van de Panne（UBC）, Xie（AI Institute）, Yu（Google DeepMind）, Khadiv（TU Munich） | **正式发表**，IJRR 44(8):1396–1427, 2025，[DOI 10.1177/02783649241312698](https://doi.org/10.1177/02783649241312698)（Crossref 已核）；[arXiv 2406.01152](https://arxiv.org/abs/2406.01152) | 53（期刊记录）+ 67（arXiv 记录） | **专讲足式学习运动控制**，含 §8.4 安全、§8.5 轮足 | 全文（v2，31 页） | [卡片](cards/2024_ha_legged.CN.md) |
| 6 | 2024-08 | Deep Reinforcement Learning for Robotics: A Survey of Real-World Successes | Tang, Abbatematteo, Hu, Chandra, Martín-Martín, Stone（UT Austin 等） | **正式发表**，Annu. Rev. Control Robot. Auton. Syst. 8:153–188, 2025，DOI 10.1146/annurev-control-030323-022510（卡片代理检索出版社页面核对）；[arXiv 2408.03539](https://arxiv.org/abs/2408.03539) | 550 | 全机器人领域的真机 DRL 成功案例与成熟度分级；运动在 §4.1 | 全文（v3，48 页） | [卡片](cards/2024_tang_realworld_drl.CN.md) |
| 7 | 2025-01 | Humanoid Locomotion and Manipulation: Current Progress and Challenges in Control, Planning, and Learning | Gu 等 18 位（Georgia Tech 通讯，USC、TUM、DeepMind、Stanford、CMU、NVIDIA 等） | **正式发表**，IEEE/ASME T-Mech 31:2300–2330, 2026-04，[DOI 10.1109/TMECH.2025.3579247](https://doi.org/10.1109/TMECH.2025.3579247)（2026-12-05 第二部分经 Crossref 核到；此前只有 S2 元数据） | 189 | 人形的控制、规划与学习；运动学习部分有 sim-to-real 与安全讨论 | 全文（v2，39 页；只精读运动相关章节） | [卡片](cards/2025_gu_humanoid.CN.md) |
| 8 | 2025-10 | The Reality Gap in Robotics: Challenges, Solutions, and Best Practices | Aljalbout, Xing, Romero, Scaramuzza（苏黎世大学）；Akinola, Garrett, Heiden, Hermans, Narang, Ramos（NVIDIA）；Gupta, Fox（华盛顿大学） | **录用**，Annu. Rev. Control Robot. Auton. Syst. Vol. 9, 2026（arXiv comment 自述，已核页面）；[arXiv 2510.20808](https://arxiv.org/abs/2510.20808) | 67 | 现实差距的成因、方法、评测指标、开放问题；跨操作、无人机、足式 | 全文（v1，32 页） | [卡片](cards/2026_aljalbout_realitygap.CN.md) |
| 9a | 2026-07 | AI-driven quadruped robots: from fundamental locomotion to advanced biomimetic behaviors | Wu, Chow 等（马来亚大学、山东华宇工学院、釜山大学） | **正式发表**，Front. Neurorobot. 20:1855550, 2026，[DOI 10.3389/fnbot.2026.1855550](https://doi.org/10.3389/fnbot.2026.1855550) | 1 | 四足 AI 方法按能力分类（含跌倒、故障诊断）；系统检索 287 篇 | 全文（开放获取 PDF，27 页） | [卡片](cards/2026_frontiers_quadruped.CN.md) |
| 9b | 2026-04 | A Survey of Legged Robotics in Non-Inertial Environments: Past, Present, and Future | Chang, Huang, Lin, Teng, Li, Ghaffari, Yi, Gu（Purdue、Rutgers、密歇根大学） | **预印本**，[arXiv 2604.20990](https://arxiv.org/abs/2604.20990)（无 journal-ref） | 7 | 足式机器人在运动平台（船、车）上的建模、估计、控制；学习只占一小节 | 全文（v1，18 页） | [卡片](cards/2026_noninertial_legged.CN.md) |
| 9c | 2026-07 | Advances, challenges, and opportunities for legged robots | Frey, Mattamala, Park, Mittal, Martius, Osborne, Sparrow, Hutter（ETH Zurich RSL、Edinburgh、KAIST、Tübingen/MPI、Oxford、Monash） | **正式发表**，*Science Robotics* 11(116):eaee0787, 2026-07-29，[DOI 10.1126/scirobotics.aee0787](https://doi.org/10.1126/scirobotics.aee0787)（Crossref 与 arXiv journal-ref 已核，2026-12-06）；[arXiv 2607.28952](https://arxiv.org/abs/2607.28952) | 10 | 足式（四足 + 人形）硬件、控制、自主、数据与仿真、应用、伦理与政策；适应 / 故障 / 不确定性 / 轮足几乎未讲 | 全文（arXiv 作者版，20 页；页码按作者版） | [卡片](cards/2026_frey_legged_scirob.CN.md) |

**关于第 9 轮的说明（诚实交代）**：（2026-12-06 更正：第二次专门检索 2026 年综述时找到了 9c，Frey 等 2026 *Science Robotics*，ETH Hutter 组，分量高，作为 R9c 加入；下面这段是第一次检索时的说法，保留原文。）2026 年**没有找到**顶级实验室写的、专讲足式学习控制的综述（检索过 Science Robotics、Annual Review、arXiv）。9a 是正式发表的 2026 四足综述，但作者单位不是知名足式机器人组、期刊分量一般、引用很少；9b 是知名组的预印本，但主题偏窄（运动平台上的扰动）。所以第 9 轮的权重低于第 5、6、8 轮，在树上只用来补"2026 年还有人这么说"的证据，不用来推翻前面的判断。

## 二、考虑过但没有放进主链的候选

| 候选 | 出处与状态 | 引用信号 | 全文 | 不入主链的原因 |
|---|---|---|---|---|
| A Survey of Sim-to-Real Methods in RL: Progress, Prospects and Challenges with Foundation Models（Da 等）[arXiv 2502.13187](https://arxiv.org/abs/2502.13187) | 预印本（S2 只有 arXiv 记录） | 76 | 已下载未精读 | 与第 8 轮 Aljalbout 重叠，后者权威性更高（Annual Review、作者组更强） |
| Deep Reinforcement Learning for Robotic Bipedal Locomotion: A Brief Survey（Bao 等）[arXiv 2404.17070](https://arxiv.org/abs/2404.17070) | 正式发表，Artificial Intelligence Review 59（S2 元数据） | 42 | 未读 | 只讲双足，范围被 Gu 2025 覆盖 |
| A Survey of Wheeled-Legged Robots（Bjelonic, Klemm, Lee, Hutter，ETH） | 正式发表，CLAWAR 2022，LNNS 530:83–94 | 未查 | **元数据**（未找到开放全文） | 轮足最权威的综述，但拿不到全文；偏硬件与模型基控制，早于轮足 RL 的主要工作。轮足内容改用 Ha 等 §8.5 |
| Hybrid Legged-Wheeled Robotic Platforms: Survey on Existing Solutions（Moreira 等，CLAWAR 2022 同卷） | 正式发表 | 未查 | 元数据 | 硬件平台对比，不涉及学习控制 |
| 轮足双足综述（J. Bionic Eng. 2023，DOI 10.1007/s42235-023-00468-1） | 正式发表 | 未查 | 摘要 | 双足轮足、偏模型基平衡控制 |
| A Systematic, Taxonomy-Guided Survey of Predictive Maintenance in Robotic Systems: Fault Detection, Diagnosis, Prognosis, and Fault-Tolerant Control（preprints.org 202609.2443） | 预印本（未同行评审），2026-09 提交 | — | **摘要**（网站对直接抓取返回 403；作者未获取） | 唯一找到的、含足式机器人的容错综述，但拿不到全文，无法按方法引用。树上不用它，只在 `04_gaps_and_fit` 里作为"有人开始系统整理容错"的线索 |
| Review on Fault Diagnosis and Fault-Tolerant Control Scheme for Robotic Manipulators（arXiv 2402.02980） | 未核 | — | 未读 | 只讲机械臂 |
| Next generation legged robot locomotion: A review on control techniques（Heliyon 2024） | 正式发表 | — | 摘要 | 偏模型基控制（MPC、轨迹优化） |
| Imitation learning for legged robot locomotion: a survey（Front. Robot. AI 2025） | 正式发表 | — | 摘要 | 主题是模仿学习，与适应/鲁棒关系弱 |
| A Systematic Review of Deep RL for Legged Robot Locomotion（MDPI *Instruments* 2026） | 正式发表 | — | 摘要 | 期刊分量低；有 Frontiers 2026 代表"2026 年的足式综述"即可 |
| EAI 2026 四足 RL 综述、SSRN "Quadruped Robot Locomotion in the Learning Era" | 会议论文集 / 未评审 | — | 检索摘要 | 分量低 |
| Reinforcement Learning For Quadrupedal Locomotion: Current Advancements And Future Perspectives（arXiv 2410.10438） | 预印本 | 未查 | 未读 | 与 Ha 等同年、同主题，Ha 等权威性明显更高 |

## 三、没找到的东西（也是信息）

1. **没有找到 2019 年以前或 2019 年的足式学习综述**：链条从 2020 年的通用 sim-to-real 综述开始。2020–2023 年的四篇都不是足式专门综述，足式只是其中的例子；第一篇足式专门的权威综述是 2024 年的 Ha 等。
2. **没有找到足式或轮足机器人"执行器故障/损伤容错"的专门综述**（同行评审的）。
3. **没有找到 Science Robotics 或 Annual Review 上专讲足式学习控制的综述**（Annual Review 上只有跨领域的 Tang 2025 和 Aljalbout 2026）。**2026-12-06 更正**：第二次检索找到 Frey 等 2026 *Science Robotics*（见 9c），它覆盖足式整体，但同样不专讲适应与故障。
4. **没有找到轮足学习控制的专门综述**（ETH 2022 的轮足综述只有元数据）。

## 四、2026 年综述专项检索（2026-12-06，按学生要求"最新一年最重要"）

检索范围：arXiv API（标题含 survey / review / roadmap / perspective / tutorial + 各领域摘要词，按提交时间倒序，筛 2026）；Crossref 按期刊拉 2026 目录（*Annu. Rev. CRAS* 第 9 卷全部 25 篇、*Annual Reviews in Control*、*IEEE CSM*、*Prog. Aerosp. Sci.*、*Science Robotics*、*IJRR*、*T-RO*、*Automatica*、*RAS*）；WebSearch；Semantic Scholar 批量接口查引用；Unpaywall 查开放获取。完整检索式见 `00_method_and_log.CN.md` 日志第 40 条。

| 领域 | 2026 年最好的综述 | 权威性 | 全文 | 处理 |
|---|---|---|---|---|
| 主链（学习型足式 / 人形 / sim-to-real） | Frey 等，*Science Robotics* 2026（ETH） | **高**：顶刊 + 头部足式组 | 全文（arXiv 作者版） | **加入主链 R9c**，有卡片 |
| 主链 | Gu 等（Purdue 13 人），"Evolution of humanoid locomotion control"，*Science Robotics* 2026，DOI 10.1126/scirobotics.aed3973 | 高 | **未获取**（付费） | 列入 TODO #4 |
| 主链 | Kurniawan…Hayashibe，真实世界感知足式运动系统综述，IEEE RA-M 2026；Cao 等，人形非结构化环境运动，RA-M 2026 | 中 | 未获取 | TODO #18 |
| 主链 / 具身 AI | Gao 等（NUS 等），"Physical AI: A Survey of Models, Learning, Systems, and Open Challenges"，arXiv 2610.21171 | 中：范围宽、非控制或足式课题组，预印本 | 全文（只读 §5.5、§5.6、§9.3、§10.2–10.4） | 作为 N5 卡片（适应与运行时安全部分） |
| 主链 | Piccinini…Peters 等，"Embedding Physics Priors in Robot Learning"，arXiv 2609.22319；Tiwari，*RAS* 2026 sim-to-real RL 综述 | 中 / 低–中 | 未读 | 只列出 |
| N1 容错 / 诊断 | Sheikhi 等，*Annu. Rev. CRAS* 9:147–179（2026） | 高 | 全文（TU Delft 仓库正式版） | 有卡片 |
| N1 | Noun…Noura，"Reinforcement learning in fault tolerance and diagnosis fields"，*Annual Reviews in Control* 2026 | 中–高：最贴近"RL 容错" | **未获取** | TODO #5 |
| N1 | Doostmohammadian 等，分布式滤波 / 估计 / 故障检测，*Annual Reviews in Control* 2026（arXiv 2609.29640） | 中：主题是分布式检测，不贴题 | 已下载未读 | 只列出 |
| N2 控制分配 | **没有 2026 年的专门控制分配综述**。最接近：Milz & Looye（DLR）动态逆综述，arXiv 2608.23229，受邀 *Prog. Aerosp. Sci.* | 中–高 | 全文 | 有卡片；最新的专门综述仍是 Blaha 2023（及 Johansen & Fossen 2013） |
| N2 | Liu 等，轮毂电机故障诊断与容错综述，*Meas. Sci. Technol.* 2026；Wang 等，分布式驱动电动车综述，*Annual Reviews in Control* 2026 | 中 | **未获取** | TODO #1、#12（#1 与轮子最相关） |
| N3 冗余 / 损伤恢复 | **没有 2026 年的 QD / 损伤恢复综述**。只有 French 等，机械臂故障检测综述，*RAS* 2026 | 中 | **未获取**（开放获取但 403） | TODO #10；本领域最新已读的是 Quamar 2024（预印本）与 Chatzilygeroudis 2020 |
| N4 安全 RL | Wang…Bansal，HJ 可达性与 CBF 安全证书统一综述，arXiv 2611.07537 | 高：作者来自主要安全滤波器课题组；预印本 | 全文 | 有卡片 |
| N4 | Schoellig…Zeilinger，"A Decade of Learning-Based Control"，arXiv 2610.29187 | 高 | 已下载未读（与 Brunke 2022 重叠） | 只列出 |
| N4 | Manchester 等，"Neural Networks in the Loop"，*Annu. Rev. CRAS* 2026 | 高 | **未获取**（开放获取但 403） | TODO #9 |
| N5 不确定性 / 失败检测 | Wan 等，"No Free Checker: A Survey of Verifiers for Robot Policies"，arXiv 2609.09250 | 中：预印本，偏 VLA 操作 | 全文 | 有卡片 |
| N6 无人机 / 车辆 | Zheng 等，自动驾驶应急规划综述，*Annual Reviews in Control* 63:101086（arXiv 2601.14880） | 高 | 全文（arXiv v2） | 有卡片 |
| N6 | Aner 等，UAV 容错控制综述，*Aerosp. Sci. Technol.* 2026 | 中 | **未获取** | TODO #11 |

**结论**：六个邻近领域里，N2（控制分配）和 N3（冗余与损伤恢复）**没有 2026 年的专门综述**；其他领域都有，其中 N1、N4、N6 的 2026 综述发在 Annual Review 级别的刊物上。主链补到了一篇高分量的 2026 足式综述（Frey），但它同样不讨论故障与轮足。

## 五、邻近领域综述（2026-12-06，用于 `05_neighbor_fields.CN.md`）

"引用"为 2026-12-05 Semantic Scholar 批量接口数值，只作参考信号。全文均为本次下载的 PDF 转文字后通读（长综述只读相关章节，卡片里写明）。

| 领域 | 年份 | 综述 | 作者 / 单位 | 出处与状态 | 引用 | 全文 | 选它的原因 | 卡片 |
|---|---|---|---|---|---|---|---|---|
| N1 | 2020 | A Survey on Active Fault-Tolerant Control Systems | Abbaspour, Mokhtari, Sargolzaei, Yen（FIU 等） | 正式发表，*Electronics* 9(9):1513，DOI 10.3390/electronics9091513，开放获取 | 212 | 全文（24 页） | 主动容错设计思路最系统、开放获取；替代拿不到的 Zhang & Jiang 2008 | [卡片](cards/N1_2020_abbaspour_aftc.CN.md) |
| N1 | 2025 | Fault-tolerant control strategies for industrial robots: state of the art and future perspective on AI-based … | Khan, Nasir, Mekid（KFUPM） | 正式发表，*Artificial Intelligence Review* 58:362，DOI 10.1007/s10462-025-11327-2，开放获取 | 42 | 全文（33 页） | 近期、含 AI / RL 容错一节、面向机器人 | [卡片](cards/N1_2025_airev_robotftc.CN.md) |
| N1 | 2026 | Fault Diagnosis in Dynamical Systems: Geometric Interpretation and Tractable Algorithms | Sheikhi, Gleizer, Keviczky, Mohajerin Esfahani（TU Delft） | 正式发表，*Annu. Rev. CRAS* 9:147–179，DOI 10.1146/annurev-control-030123-015422 | 2 | 全文（TU Delft 仓库正式版，34 页） | 2026 年、权威刊物；可诊断性与主动诊断 | [卡片](cards/N1_2026_sheikhi_fdi.CN.md) |
| N2 | 2021 | Actuator Fault-Tolerant Vehicle Motion Control: A Survey | Stolte（TU Braunschweig） | **预印本**，arXiv 2103.13671 v2（IEEE T-IV 模板，未见正式发表） | 6 | 全文（19 页） | 唯一系统讲"过驱动车辆 + 功能冗余 + 执行器容错"的综述，与轮足最像 | [卡片](cards/N2_2021_stolte_vehicleftc.CN.md) |
| N2 | 2023 | A Survey of Optimal Control Allocation for Aerial Vehicle Control | Blaha, Smeur, Remes（TU Delft） | 正式发表，*Actuators* 12(7):282，DOI 10.3390/act12070282，开放获取 | 未查到（S2 无记录） | 全文（12 页） | 开放获取、讲清分配的假设与可达集；替代拿不到的 Johansen & Fossen 2013 | [卡片](cards/N2_2023_blaha_controlallocation.CN.md) |
| N2 | 2026 | Dynamic Inversion: An Incrementally Evolving Methodology for Flight Control Design | Milz, Looye（DLR） | **预印本**，arXiv 2608.23229（comment：受邀 *Prog. Aerosp. Sci.*） | — | 全文（只读 §6.1、§6.3、§7.3、结论） | 2026 年唯一含控制分配与执行器失效处理的综述 | [卡片](cards/N2_2026_milz_ndi.CN.md) |
| N3 | 2017 | Resilient Robots: Concept, Review, and Future Directions | Zhang, Zhang, Gupta（Saskatchewan） | 正式发表，*Robotics* 6(4):22，DOI 10.3390/robotics6040022 | 118 | 全文（14 页） | 韧性概念、锁死 / 自由关节、韧性度量 | [卡片](cards/N3_2017_zhang_resilient.CN.md) |
| N3 | 2018/2020 | A survey on policy search algorithms for learning robot controllers in a handful of trials | Chatzilygeroudis, Vassiliades, Stulp, Calinon, Mouret（Inria 等） | 正式发表，*IEEE T-RO* 36(2):328–347，DOI 10.1109/TRO.2019.2958211；读 arXiv 1807.02303 v5 | 175 | 全文（21 页）；附 QD 综述 arXiv 2012.04322 的 3 条原文 | IT&E 损伤恢复的权威综述 | [卡片](cards/N3_2020_chatzilygeroudis_fewtrials.CN.md) |
| N3 | 2024 | Review on Fault Diagnosis and Fault-Tolerant Control Scheme for Robotic Manipulators: Recent Advances in AI, Machine Learning, and Digital Twin | Quamar, Nasir（KFUPM） | **预印本**，arXiv 2402.02980 v1 | 26 | 全文（24 页） | 机械臂容错 + 学习；**质量一般**（引用编号有错，见卡片） | [卡片](cards/N3_2024_quamar_manipulatorftc.CN.md) |
| N4 | 2015 | A Comprehensive Survey on Safe Reinforcement Learning | García, Fernández | 正式发表，*JMLR* 16:1437–1480 | 2380 | 全文（44 页） | 安全 RL 奠基综述 | [卡片](cards/N4_2015_garcia_saferl.CN.md) |
| N4 | 2021/2022 | Safe Learning in Robotics: From Learning-Based Control to Safe Reinforcement Learning | Brunke, Greeff, Hall, Yuan, Zhou, Panerati, Schoellig（Toronto / TUM） | 正式发表，*Annu. Rev. CRAS* 5:411–444，DOI 10.1146/annurev-control-042920-020211（Crossref 已核） | 1223 | 全文（36 页） | 机器人安全学习的权威综述 | [卡片](cards/N4_2022_brunke_safelearning.CN.md) |
| N4 | 2023/2024 | The Safety Filter: A Unified View of Safety-Critical Control in Autonomous Systems | Hsu, Hu, Fisac（Princeton） | 录用，*Annu. Rev. CRAS* 7（arXiv 自述 accepted；卷页未核） | 317 | 全文（26 页） | 安全滤波器 / 运行时保证统一框架 | [卡片](cards/N4_2024_hsu_safetyfilter.CN.md) |
| N4 | 2026 | Unified Overview of Safety Certificate Functions: Techniques from Hamilton–Jacobi Reachability and Control Barrier Functions | Wang, Cohen, …, Fisac, Hu, Choi, Bansal | **预印本**，arXiv 2611.07537 v1 | 1 | 全文（31 页） | 2026 年、作者组权威 | [卡片](cards/N4_2026_wang_safetycert.CN.md) |
| N5 | 2022 | A Review of Uncertainty for Deep Reinforcement Learning | Lockwood, Si（RPI） | 正式发表，AIIDE 2022, 18:155–162（卷页来自 S2，未核） | 103 | 全文（9 页） | 深度 RL 不确定性的唯一专门综述 | [卡片](cards/N5_2022_lockwood_uncertaintyrl.CN.md) |
| N5 | 2022 | A System-Level View on Out-of-Distribution Data in Robotics | Sinha, Sharma, Banerjee, Lew, Luo, Richards, Sun, Schmerling, Pavone（Stanford ASL） | **预印本**，arXiv 2212.14020 v2（作者自称不是全面综述） | 55 | 全文（9 页） | 系统级 OOD、监控 + 回退的权威观点 | [卡片](cards/N5_2022_sinha_systemood.CN.md) |
| N5 | 2026 | No Free Checker: A Survey of Verifiers for Robot Policies | Wan … Linchao Zhu（浙江大学） | **预印本**，arXiv 2609.09250 v2 | 6 | 全文（34 页） | 2026 年唯一的机器人策略失败检测 / 验证综述 | [卡片](cards/N5_2026_nofreechecker.CN.md) |
| N5 | 2026 | Physical AI: A Survey of Models, Learning, Systems, and Open Challenges | Gao … Mitra（NUS 等） | **预印本**，arXiv 2610.21171 v2 | 0 | 部分章节 | 2026 年具身 AI 综述中有适应与运行时安全章节 | [卡片](cards/N5_2026_physicalai.CN.md) |
| N6 | 2021 | A Survey on Fault Diagnosis and Fault-Tolerant Control Methods for Unmanned Aerial Vehicles | Fourlas, Karras | 正式发表，*Machines* 9(9):197，DOI 10.3390/machines9090197 | 179 | 全文（34 页） | 无人机容错综述、开放获取、含统计 | [卡片](cards/N6_2021_fourlas_uavftc.CN.md) |
| N6 | 2026 | Contingency Planning for Safety-Critical Autonomous Vehicles: A Review and Perspectives | Zheng … Grammatico, Ma, Liu | 正式发表，*Annual Reviews in Control* 63:101086（Crossref 已核，卷年 2027）；读 arXiv 2601.14880 v2 | 3 | 全文（26 页） | 2026 年、权威刊物，讲退化模式与运行时保证 | [卡片](cards/N6_2026_zheng_contingency.CN.md) |

### 考虑过但没有选、或没拿到的

| 候选 | 状态 | 原因 |
|---|---|---|
| Zhang & Jiang 2008，*Annu. Rev. Control* 32(2):229–252（引用 2737） | 元数据 | Elsevier 付费；检索作者主页、开放仓库均无预印本 → 用 Abbaspour 2020 + Khan 2025 替代（可靠度中）。TODO #2 |
| Johansen & Fossen 2013，*Automatica* 49(5):1087–1103（引用 1212） | 元数据 | Elsevier 付费；NTNU 开放仓库未检到接受稿 → 用 Blaha 2023 + Stolte 2021 替代（可靠度中）。TODO #3 |
| Jiang & Yu 2012；Yu & Jiang 2015（*Annu. Rev. Control*） | 元数据 | 付费。TODO #13 |
| Blanke 等《Diagnosis and Fault-Tolerant Control》教材 | 元数据 | Springer 付费。TODO #15 |
| Visinsky 等 1994，机器人容错综述（*RESS*） | 元数据 | Rice 大学旧仓库链接 403（仓库已迁移）。TODO #14 |
| Khalastchi & Kalech 2018，*ACM CSUR* | 元数据 | 付费。TODO #16 |
| Gu 等，"A Review of Safe Reinforcement Learning"，arXiv 2205.10330（引用 343） | 已下载未读 | 与 García、Brunke 重叠；预印本 |
| Chatzilygeroudis 等，Quality-Diversity Optimization 书章，arXiv 2012.04322 | 只摘 3 条原文 | 方法论为主；损伤恢复内容由 T-RO 综述覆盖 |
| Alexis 等，"Towards a Science of Resilient Robotic Autonomy"，arXiv 2004.02403 | 未读 | 6 页讨论稿，引用 4 |
| Razzaghi 等，RL 在航空中的应用综述（*EAAI* 2024） | 未读 | 只有一节 RL 容错，Fourlas 已覆盖无人机 |
| Rahman 等 2021 运行时监控综述（arXiv 2101.01364） | 未读 | 只讲感知 |
| Hodge 等 2025 OOD 与安全保证综述（arXiv 2510.21254） | 未读 | 面向全生命周期安全论证，控制覆盖不明 |
