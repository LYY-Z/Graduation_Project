# 文档总索引

更新于 2026-12-17。研究判断以 [STATUS.CN.md](STATUS.CN.md) 和最新组会决策报告为准。历史资料见 [99_archive/](99_archive/README.md)。

## 1. 我想做什么 → 打开哪个

| 我想…… | 打开 |
|---|---|
| 看当前进度、决定和下一步 | [STATUS.CN.md](STATUS.CN.md) |
| 看 12-08 早的阶段报告（差距、原因、创新点建议） | [stage_report_2026-12-08.CN.md](05_experiments/capability_map/stage_report_2026-12-08.CN.md) |
| 看我今天要做的事 | [MY_TODO.CN.md](MY_TODO.CN.md) |
| 给老师汇报当前选题 | [Go2-W 多电机失驱研究的选题决策与证据](06_reports/2026-12-15_innovation_motivation_report.CN.md#decision) |
| 查创新点、关键对照与组合划分 | [文献与原文证据](04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md#review-20261215) · [实验判据和可执行枚举](04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md#test-protocol) |
| 看能力地图和差距（gap） | [capability_map.CN.md](05_experiments/capability_map.CN.md) §5 |
| 看轮足容错的实验数据 | [wheel_leg_redundancy.CN.md](05_experiments/wheel_leg_redundancy.CN.md) |
| 看综述树和可能的切入点 | [03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md)、[04_gaps_and_fit.CN.md](04_research/survey_tree/04_gaps_and_fit.CN.md) |
| 系统学习（课程） | [course/00_overview.CN.md](02_learning/course/00_overview.CN.md)，按 01→11 顺序 |
| 自己开仿真手动测试 | [visual_sim_guide.CN.md](02_learning/platform/visual_sim_guide.CN.md)（连接见 [vnc.md](02_learning/platform/vnc.md)） |
| 看机器狗录像 | 仓库外 `D:/LYY/Graduation_Project_videos/2026-12-05/`，先读其中 `index.md` |
| 用服务器、找原始结果 | [server_guide.CN.md](02_learning/platform/server_guide.CN.md)；结果在服务器 `/data3/robotic_dog/lyy_ws/gram_innov/results/` |
| 学 GRAM 论文和代码 | [02_learning/gram/README.md](02_learning/gram/README.md) |
| 看每个候选 gap 用上已知方法后还剩多少 | [gap_solution_map_2026-12-07.CN.md](04_research/novelty/gap_solution_map_2026-12-07.CN.md) |
| 学一篇能发表的论文需要什么、该读哪几篇范文 | [paper_blueprint.CN.md](04_research/exemplars/paper_blueprint.CN.md)、[how_to_read_a_paper.CN.md](04_research/exemplars/how_to_read_a_paper.CN.md) |
| 查某个方向有没有人做过 | [novelty/fault_tolerance_check.md](04_research/novelty/fault_tolerance_check.md)、[_neighbor_transfer_check.CN.md](04_research/survey_tree/_neighbor_transfer_check.CN.md) |

## 2. 当前在用的文档（按最近修改时间，新的在上）

| 日期 | 文档 | 一句话说明 | 状态 |
|---|---|---|---|
| 2026-12-17 | [选题决策与证据复核](06_reports/2026-12-15_innovation_motivation_report.CN.md) | 选题、轮腿故障的控制难点、证据边界和研究取舍 | 组会建议 |
| 2026-12-17 | [多电机失驱的调研主文档](04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md) | 近邻原文、组合留出、阻力干预与[数据复算代码](04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md#archived-outcomes) | 当前 |
| 2026-12-15 | [能力分析实验主记录](05_experiments/capability_map/cause_analysis_2026-12-07.CN.md) | 早期故障、门控、转向与教师对照，§7.51 评测协议和阻力试验，§7.76 三策略比较 | 当前 |
| 2026-12-08 | [04_research/novelty/applicable_methods_2026-12-08.CN.md](04_research/novelty/applicable_methods_2026-12-08.CN.md) | 查新（只列事实）：可借给 P-A（一个策略管上千种坏法组合）与 P-B（认不准 / 认得慢时怎么动）的已有方法。主表覆盖 18 个方法族：形态无关、对称、条件化、多任务规模、课程 / 对抗采样、估计值微调、信念策略、主动诊断、无需隔离的容错飞控、多模型、轮式邻域。另有按 P-A / P-B 分四档的清单、检索记录与缺口、给学生的检索串；全文 18 篇，PDF 在 `01_papers/gap_multifault/`（已查重） | 当前 |
| 2026-12-07 | [04_research/novelty/multifault_prior_art_2026-12-07.CN.md](04_research/novelty/multifault_prior_art_2026-12-07.CN.md) | 查新（只列事实）：足式"同时 ≥ 2 个执行器失效"论文表（15 篇：平台、最多同时失效数、整腿、显式/隐式识别、实机、代码）；方向 A（显式健康估计）、B（专家→通才）各最近 3 篇；C–E 各一行；给学生的下载与检索清单；PDF 在 `01_papers/gap_multifault/` | 当前 |
| 2026-12-07 | [04_research/exemplars/paper_blueprint.CN.md](04_research/exemplars/paper_blueprint.CN.md) | 论文蓝图：18 篇范文（17 篇全文）的共同解剖（页数、图表、基线、消融、种子、实机次数）、理论要多少（0 篇有定理）、我们问题的 3 种形式化候选、gap 检查表打分、主线论文骨架与最少基线、实机故障注入方案、到 2027-03-01 的倒排计划、10 条写作教训 | 当前 |
| 2026-12-07 | [04_research/exemplars/how_to_read_a_paper.CN.md](04_research/exemplars/how_to_read_a_paper.CN.md)、[cards/](04_research/exemplars/cards/)（[核对记录](04_research/exemplars/cards/_VERIFY_LOG.CN.md)） | 给学生的三遍读法 + Gravina 示范 + 5 篇必读清单；每篇范文一张"怎么搭、怎么写"的卡；PDF 在 `01_papers/exemplars/` | 当前 |
| 2026-12-07 | [04_research/novelty/gap_solution_map_2026-12-07.CN.md](04_research/novelty/gap_solution_map_2026-12-07.CN.md) | 7 个候选 gap（含两条手测新线索）的解法地图：已知方法用上之后还剩多少、最便宜的决定性实验、审稿人反对、排序与明天数据的改判条件 | 当前 |
| 2026-12-07 | [04_research/method_notes_gap_finding.CN.md](04_research/method_notes_gap_finding.CN.md) | 找 gap 的方法文献（种子方差、多重比较、赢家诅咒等）与我们做法的违规表、最小改动清单 | 当前 |
| 2026-12-07 | [04_research/survey_tree/03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md)、[02 R13](04_research/survey_tree/02_tree_iterations.CN.md)、[05 §8](04_research/survey_tree/05_neighbor_fields.CN.md)、[final_tree.html](04_research/survey_tree/final_tree.html) | 综述树 R13 补薄处：11 张新卡（DR 对适应、运行时保证、RL 的 OOD、元 / 上下文 RL、鲁棒 RL 基准、被动轮足综述），新增节点 L10b、L10c、L21、L12b、L12c | 当前 |
| 2026-12-07 | [04_research/survey_tree/TODO_for_student.CN.md](04_research/survey_tree/TODO_for_student.CN.md) §六 | 本轮拿不到的全文（题名 + DOI + 为什么）与新主题的 Xplore / Scholar / 知网 / OpenReview 检索式 | 当前 |
| 2026-12-07 | [05_experiments/capability_map.CN.md](05_experiments/capability_map.CN.md) 顶部"阶段性结果（12-07 早）"与 §1b"评估设计 v2" | 三模型强弱表、候选 gap 多种子判定、学生四个印象的核对、v2 新轴（组合指令、站立、逐配置关电机、扰动×指令、撤除、随机场景搜索）；视频 见仓库外的 `Graduation_Project_videos/2026-12-07/00_README.md` | 进行中 |
| 2026-12-17 | [STATUS.CN.md](STATUS.CN.md) | 当前状态、下一步、12-04 起的决策日志（接手先读） | 当前 |
| 2026-12-06 | [04_research/novelty/candidate_gaps_prior_art_2026-12-06.CN.md](04_research/novelty/candidate_gaps_prior_art_2026-12-06.CN.md) | 候选 gap 1/2/3/7 的跨领域查新（门控、侧向力、组合交互、偏航）、改分理由、下载清单与覆盖缺口 | 当前 |
| 2026-12-06 | [05_experiments/capability_map/candidate_gaps.CN.md](05_experiments/capability_map/candidate_gaps.CN.md) | 10 个候选 gap（地图 → 成因 → 查新 → 打分），单种子 | 进行中 |
| 2026-12-06 | [cards/P_2025_liu_gruftc](04_research/survey_tree/cards/P_2025_liu_gruftc.CN.md)、[NC_1985_rohrs_adaptive](04_research/survey_tree/cards/NC_1985_rohrs_adaptive.CN.md)、[NC_2003_hespanha_switching](04_research/survey_tree/cards/NC_2003_hespanha_switching.CN.md) | 新全文卡：Liu RA-L 2025 足式部分失效检测与自适应容错；Rohrs 1985 自适应控制的鲁棒性反例；Hespanha 等 2003 逻辑切换（监督控制） | 当前 |
| 2026-12-06 | [MY_TODO.CN.md](MY_TODO.CN.md) | 给学生本人的待办清单，按顺序做 | 当前 |
| 2026-12-06 | [05_experiments/capability_map.CN.md](05_experiments/capability_map.CN.md) | 能力地图：7 个模型在各类扰动下的剂量曲线，§5 gap、§6 可疑结果；表 [tables.md](05_experiments/capability_map/tables.md)、图 [figs/](05_experiments/capability_map/figs/) | 进行中 |
| 2026-12-06 | [02_learning/course/](02_learning/course/00_overview.CN.md) | 自学课程：00 总览 → 01 仿真器 → 02 环境 → 03 评估与录像 → 04 策略输入输出 → 05 PPO → 06 鲁棒与适应 → 07 GRAM → 08 我们的工作 → 09 仿真练习 → 10 研究思维 → 11 算法练习；99 旧材料勘误 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md) | 综述演化树的最终树（网页版 [final_tree.html](04_research/survey_tree/final_tree.html)） | 进行中 |
| 2026-12-06 | [04_research/survey_tree/04_gaps_and_fit.CN.md](04_research/survey_tree/04_gaps_and_fit.CN.md) | 树上的开放节点与适配度：哪些空白适合本课题 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/05_neighbor_fields.CN.md](04_research/survey_tree/05_neighbor_fields.CN.md) | 邻近领域（容错控制、安全 RL 等）能借什么 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/TODO_for_student.CN.md](04_research/survey_tree/TODO_for_student.CN.md) | 需要用学校账号补下载的文献清单（存到 `01_papers/survey_tree/`） | 当前 |
| 2026-12-06 | [04_research/survey_tree/00_method_and_log.CN.md](04_research/survey_tree/00_method_and_log.CN.md) | 综述树的方法与过程日志 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/01_survey_list.CN.md](04_research/survey_tree/01_survey_list.CN.md) | 主链综述清单与取舍 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/02_tree_iterations.CN.md](04_research/survey_tree/02_tree_iterations.CN.md) | 树逐轮生长过程 | 进行中 |
| 2026-12-06 | [04_research/survey_tree/cards/](04_research/survey_tree/cards/) | 综述阅读卡 36 张（主链 11 + 邻近领域 N1–N6） | 进行中 |
| 2026-12-06 | [03_code/gram_innov/scripts/](03_code/gram_innov/README.md) | 我们写的训练、评估脚本（`innov/w/` 是能力地图批量评估）；补丁在 `patches/` | 当前 |
| 2026-12-06 | [01_papers/](01_papers/README.md) | 论文 PDF 原文（GRAM、RMA、TAM 等；综述树新文献在 `survey_tree/`） | 当前 |
| 2026-12-06 | [AGENTS.md](AGENTS.md) | 给助手的协作规则与目录职责 | 当前 |
| 2026-12-06 | [05_experiments/go2w_mpc_opensource.CN.md](05_experiments/go2w_mpc_opensource.CN.md) | Go2-W MPC 开源实现调研（有未提交的修改） | 进行中 |
| 2026-12-05 | [轮足执行器容错阶段汇报](06_reports/topic_selection/proposal_brief.CN.md) | 早期问题选择与实验背景 | 阶段记录 |
| 2026-12-05 | [05_experiments/wheel_leg_redundancy.CN.md](05_experiments/wheel_leg_redundancy.CN.md) | 轮足冗余容错实验：轮子能否顶替坏腿关节，多种子数据 | 当前 |
| 2026-12-05 | [04_research/novelty/fault_tolerance_check.md](04_research/novelty/fault_tolerance_check.md) | 轮—腿冗余容错查新（主线） | 当前 |
| 2026-12-05 | [02_learning/platform/visual_sim_guide.CN.md](02_learning/platform/visual_sim_guide.CN.md) | 可视化仿真上手：自己看、手动关电机、加扰动 | 当前 |
| 2026-12-05 | [04_research/survey_tree/_neighbor_transfer_check.CN.md](04_research/survey_tree/_neighbor_transfer_check.CN.md) | 19 个邻域思想是否已进入足式研究的核查 | 当前 |
| 2026-12-05 | [04_research/survey_tree/_post_survey_primary_papers.CN.md](04_research/survey_tree/_post_survey_primary_papers.CN.md) | 综述之后（2025–26）的一手论文核查 | 当前 |
| 2026-12-04 | [04_research/rethink_2026-12-04.CN.md](04_research/rethink_2026-12-04.CN.md) | 12-04 重新规划与复盘；§9 是轮足冗余主线方案 | 当前 |
| 2026-12-03 | [06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md](06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md) | 领域现状、我的工作与选题讨论（和老师谈选题用） | 当前 |
| 2026-12-03 | [05_experiments/gram_reproduction.CN.md](05_experiments/gram_reproduction.CN.md) | GRAM 复现记录（论文表 III，趋势一致） | 当前 |
| 2026-12-03 | [02_learning/gram/README.md](02_learning/gram/README.md) | GRAM 学习手册：背景、论文、实验、代码（`code/` 7 篇）、批判性阅读、老师问答 | 当前 |
| 2026-12-02 | [05_experiments/go2w_port.CN.md](05_experiments/go2w_port.CN.md) | 把 GRAM 环境从 Go2 移植到 Go2-W | 当前 |
| 2026-11-30 | [04_research/candidates/fault_tolerance_baselines.CN.md](04_research/candidates/fault_tolerance_baselines.CN.md) | 容错基线精读：Random Joint Masking 与 DreamFLEX | 当前 |
| 2026-11-30 | [04_research/reviews/fault_literature.md](04_research/reviews/fault_literature.md) | 容错 RL 与故障恢复文献筛查（含中文文献） | 当前 |
| 2026-11-30 | [04_research/novelty/fault_identification_check.CN.md](04_research/novelty/fault_identification_check.CN.md) | "识别故障执行器并针对性适应"的查新 | 当前 |
| 2026-11-30 | [05_experiments/server/gram_compatibility.CN.md](05_experiments/server/gram_compatibility.CN.md) | GRAM 在服务器上的兼容性测试 | 当前 |
| 2026-11-26 | [04_research/candidates/gram.md](04_research/candidates/gram.md) | GRAM 精读与代码审查摘要 | 当前 |
| 2026-11-26 | [04_research/candidates/fault_tolerance_base.md](04_research/candidates/fault_tolerance_base.md) | Random Joint Masking 精读（足式容错基础论文） | 当前 |
| 2026-11-26 | [02_learning/platform/server_guide.CN.md](02_learning/platform/server_guide.CN.md) | 服务器零基础操作：登录、看显卡、启停训练 | 当前 |
| 2026-11-26 | [02_learning/gram/07_server_and_reproduction.CN.md](02_learning/gram/07_server_and_reproduction.CN.md) | 服务器核查与 GRAM 复现计划 | 当前 |
| 2026-11-26 | [05_experiments/go2w_onboard_compute.CN.md](05_experiments/go2w_onboard_compute.CN.md) | Go2-W 机载算力能否跑 MPC 与 RL 推理（实机前参考） | 当前 |
| 2026-11-25 | [04_research/00_goals_and_standards.CN.md](04_research/00_goals_and_standards.CN.md) | 研究目标、老师要求、评价标准 | 当前 |
| 2026-11-25 | [04_research/learning_vs_model_based.CN.md](04_research/learning_vs_model_based.CN.md) | 学习控制 vs 传统控制：答辩用证据 | 当前 |
| 2026-11-25 | [05_experiments/lab_requirements.CN.md](05_experiments/lab_requirements.CN.md) | 实机实验条件清单，待与老师确认 | 当前 |
| 2026-11-25 | [05_experiments/go2w_feasibility.CN.md](05_experiments/go2w_feasibility.CN.md) | Go2-W 实机软件链可行性（实机前参考） | 当前 |
| 2026-11-25 | [05_experiments/server/inventory.CN.md](05_experiments/server/inventory.CN.md) | 服务器盘点：GPU、磁盘、已有环境 | 当前 |
| 2026-11-23 | [02_learning/platform/go2w.CN.md](02_learning/platform/go2w.CN.md) | Go2-W 硬件、16 路执行器、SDK 接口 | 当前 |
| 2026-11-23 | [02_learning/platform/interfaces.CN.md](02_learning/platform/interfaces.CN.md) | Go2-W 观测与控制接口审查（含早期 UR7e 对照） | 当前 |
| 2026-11-23 | [02_learning/platform/vnc.md](02_learning/platform/vnc.md) | 连服务器桌面（VNC）的几步命令 | 当前 |

日期取自 `git log -1`，有未提交修改的取文件修改时间；只改了链接位置的文件仍按原内容日期。各目录 README 只是目录说明，不单列。

## 3. 历史归档

已被取代的文档（11 月选题材料、分组门控路线、旧汇报、旧学习材料）都按原路径搬进了 `99_archive/`。
清单、每份是什么、何时为何不用：[99_archive/README.md](99_archive/README.md)。
