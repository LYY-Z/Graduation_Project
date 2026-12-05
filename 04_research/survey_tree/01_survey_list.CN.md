# 综述清单：候选、取舍与全文状态

核查日期：2026-12-05。引用数取自 Semantic Scholar 批量接口（同日查询），只作"有多少人在用"的参考信号；S2 有时把 arXiv 版和期刊版拆成两条记录，这时两个数都写出。

标记：**全文** = 本次下载 PDF 并通读（转文字后逐条核对引文）；**摘要** = 只看到摘要或检索摘要；**元数据** = 只核到题目、作者、出处。

## 一、主链（按首次公开时间排序，共 8 篇 + 2026 补充 2 篇）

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

**关于第 9 轮的说明（诚实交代）**：2026 年**没有找到**顶级实验室写的、专讲足式学习控制的综述（检索过 Science Robotics、Annual Review、arXiv）。9a 是正式发表的 2026 四足综述，但作者单位不是知名足式机器人组、期刊分量一般、引用很少；9b 是知名组的预印本，但主题偏窄（运动平台上的扰动）。所以第 9 轮的权重低于第 5、6、8 轮，在树上只用来补"2026 年还有人这么说"的证据，不用来推翻前面的判断。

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
3. **没有找到 Science Robotics 或 Annual Review 上专讲足式学习控制的综述**（Annual Review 上只有跨领域的 Tang 2025 和 Aljalbout 2026）。
4. **没有找到轮足学习控制的专门综述**（ETH 2022 的轮足综述只有元数据）。
