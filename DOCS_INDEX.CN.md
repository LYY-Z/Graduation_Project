# 文档总索引：所有文档在哪里

更新：2026-12-06。只管本仓库 `D:/LYY/Graduation_Project` 里**我们自己写的**文档，加上仓库外的录像和服务器结果。第三方代码（`03_code/references/` 等）、单个论文 PDF、单个脚本不逐个列。
状态标签：【当前】在用且最新 · 【进行中】还在写 · 【历史】已被取代但留着 · 【未审核】助手写的、还没人核对。
**当前主线（2026-12-04/05 起）**：Go2-W 轮足冗余容错，工作流是「先测能力地图、找差距、再想办法」。决定与理由见 [STATUS.CN.md](STATUS.CN.md)。

## 0. 我现在想做什么 → 打开哪个文件

| 我想…… | 打开 |
|---|---|
| 看当前进度和已做的决定 | [STATUS.CN.md](STATUS.CN.md)（决策日志，接手先读） |
| 给老师汇报（最新进度） | [06_reports/topic_selection/proposal_brief.CN.md](06_reports/topic_selection/proposal_brief.CN.md)；领域现状版：[adaptive_robust_locomotion_landscape.CN.md](06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md) |
| 看机器狗录像 | 仓库外 `D:/LYY/Graduation_Project_videos/2026-12-05/`，先读 [index.md](file:///D:/LYY/Graduation_Project_videos/2026-12-05/index.md) |
| 自己打开仿真手动测试 | [02_learning/platform/visual_sim_guide.CN.md](02_learning/platform/visual_sim_guide.CN.md)（连接方法见 [vnc.md](02_learning/platform/vnc.md)） |
| 系统学习（课程从哪开始） | [02_learning/course/00_overview.CN.md](02_learning/course/00_overview.CN.md)，按 01→02→03→04…→11 顺序；练习在 09 和 11 |
| 看综述树和创新点候选 | [04_research/survey_tree/03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md)（图形版 [final_tree.html](04_research/survey_tree/final_tree.html)），差距与适配度见 [04_gaps_and_fit.CN.md](04_research/survey_tree/04_gaps_and_fit.CN.md) |
| 今天要帮忙下载的文献清单 | [04_research/survey_tree/TODO_for_student.CN.md](04_research/survey_tree/TODO_for_student.CN.md)（PDF 存到 `01_papers/survey_tree/`） |
| 看能力地图和差距 | [05_experiments/capability_map.CN.md](05_experiments/capability_map.CN.md)（§5 gap 清单）；表 [tables.md](05_experiments/capability_map/tables.md)，图 [figs/](05_experiments/capability_map/figs/) |
| 看轮足容错的实验数据 | [05_experiments/wheel_leg_redundancy.CN.md](05_experiments/wheel_leg_redundancy.CN.md) |
| 查某个方向有没有人做过 | [04_research/novelty/README.md](04_research/novelty/README.md)（查新总表）；主线 [fault_tolerance_check.md](04_research/novelty/fault_tolerance_check.md)；邻近领域 [_neighbor_transfer_check.CN.md](04_research/survey_tree/_neighbor_transfer_check.CN.md) |
| 复现 GRAM 的记录 | [05_experiments/gram_reproduction.CN.md](05_experiments/gram_reproduction.CN.md)；Go2-W 移植 [go2w_port.CN.md](05_experiments/go2w_port.CN.md) |
| 服务器怎么用 | [02_learning/platform/server_guide.CN.md](02_learning/platform/server_guide.CN.md)；跑评估/出视频 [course/03_run_eval_visualize.CN.md](02_learning/course/03_run_eval_visualize.CN.md) |
| 科研流程约定、协作规则 | [AGENTS.md](AGENTS.md)、[04_research/00_goals_and_standards.CN.md](04_research/00_goals_and_standards.CN.md)、[rethink_2026-12-04.CN.md](04_research/rethink_2026-12-04.CN.md)（「先地图后方法」的来由） |
| 学 GRAM 论文和代码 | [02_learning/gram/README.md](02_learning/gram/README.md) |
| 和老师面谈 GRAM 的问答准备 | [02_learning/gram/06_teacher_qa.CN.md](02_learning/gram/06_teacher_qa.CN.md) |
| 实验原始结果在哪 | 服务器 `/data3/robotic_dog/lyy_ws/gram_innov/results/`（仓库里没有；怎么查见 [course/03_run_eval_visualize.CN.md](02_learning/course/03_run_eval_visualize.CN.md)） |


## 1. 根目录

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [README.md](README.md) | 总导航：项目概要、「我想找……去哪里」（部分表格是 11 月的旧状态，以 STATUS 为准） | 2026-12-06 | 【当前】 |
| [STATUS.CN.md](STATUS.CN.md) | 决策日志与交接，第一入口；所有「当前/历史」判断以它为准 | 2026-12-06 | 【当前】 |
| [AGENTS.md](AGENTS.md) | 给助手（agent）的入口规则：先读 STATUS、结束前更新 STATUS、不建重复文档 | 2026-11-25 | 【当前】 |
| [DOCS_INDEX.CN.md](DOCS_INDEX.CN.md) | 本文件 | 2026-12-06 | 【当前】 |

## 2. 02_learning 学习资料（说明：[02_learning/README.md](02_learning/README.md)）

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [02_learning/README.md](02_learning/README.md) | 学习资料目录总表 | 2026-11-26 | 【当前】 |
| [02_learning/course/00_overview.CN.md](02_learning/course/00_overview.CN.md) | 自学课程总入口：从仿真器到 GRAM 到评估的一张系统图 | 2026-12-06 | 【当前】 |
| [02_learning/course/01_simulator.CN.md](02_learning/course/01_simulator.CN.md) | Isaac Sim / Isaac Lab / PhysX / USD / rsl_rl 是什么、怎么叠 | 2026-12-06 | 【当前】 |
| [02_learning/course/02_environment.CN.md](02_learning/course/02_environment.CN.md) | Go2-W 任务在 Isaac Lab 里怎么配出来（质量、摩擦、电机、奖励等旋钮在哪） | 2026-12-06 | 【当前】 |
| [02_learning/course/03_run_eval_visualize.CN.md](02_learning/course/03_run_eval_visualize.CN.md) | 怎么评估模型、录视频；服务器路径与结果目录 | 2026-12-06 | 【当前】 |
| [02_learning/course/04_policy_io.CN.md](02_learning/course/04_policy_io.CN.md) | 策略每步看到什么、输出什么（16 个执行器）；代码核对中 | 2026-12-05 | 【未审核】 |
| [02_learning/course/05_rl_ppo.CN.md](02_learning/course/05_rl_ppo.CN.md) | 本项目所需的最小强化学习与 PPO；代码核对中 | 2026-12-05 | 【未审核】 |
| [02_learning/course/06_robust_adaptive.CN.md](02_learning/course/06_robust_adaptive.CN.md) | 适应与鲁棒方法的思想谱系（RMA、GRAM 等）；代码核对中 | 2026-12-05 | 【未审核】 |
| [02_learning/course/07_gram.CN.md](02_learning/course/07_gram.CN.md) | GRAM 各部件拆解，公式对代码位置；代码核对中 | 2026-12-05 | 【未审核】 |
| [02_learning/course/08_our_work.CN.md](02_learning/course/08_our_work.CN.md) | 我们在 GRAM 流水线上加了什么、怎么检验；代码核对中 | 2026-12-06 | 【未审核】 |
| [02_learning/course/09_exercises_sim.CN.md](02_learning/course/09_exercises_sim.CN.md) | 仿真半练习（登录到自己写场景）；写作时命令未实际运行 | 2026-12-06 | 【当前】 |
| [02_learning/course/10_research_thinking.CN.md](02_learning/course/10_research_thinking.CN.md) | 研究思维：拆系统、验证理解、找局限 | 2026-12-06 | 【当前】 |
| [02_learning/course/11_exercises_algo.CN.md](02_learning/course/11_exercises_algo.CN.md) | 算法半习题（纸笔、读代码、读曲线）；代码核对中 | 2026-12-06 | 【未审核】 |
| [02_learning/platform/visual_sim_guide.CN.md](02_learning/platform/visual_sim_guide.CN.md) | 可视化仿真上手：自己看、手动关电机/加扰动 | 2026-12-05 | 【当前】 |
| [02_learning/platform/server_guide.CN.md](02_learning/platform/server_guide.CN.md) | 服务器零基础操作：登录、看显卡、启停训练（不含密码） | 2026-11-26 | 【当前】 |
| [02_learning/platform/vnc.md](02_learning/platform/vnc.md) | 连服务器桌面（VNC）的几步命令 | 2026-11-23 | 【当前】 |
| [02_learning/platform/go2w.CN.md](02_learning/platform/go2w.CN.md) | Go2-W 硬件、16 路执行器、SDK 接口 | 2026-11-23 | 【当前】 |
| [02_learning/platform/interfaces.CN.md](02_learning/platform/interfaces.CN.md) | Go2-W/UR7e 双平台输入输出审查（11-22 阶段记录） | 2026-11-23 | 【历史】 |
| [02_learning/platform/README.md](02_learning/platform/README.md) | 平台资料目录 | 2026-11-26 | 【当前】 |
| [02_learning/gram/README.md](02_learning/gram/README.md) | GRAM 学习手册入口和 12-02 讲授顺序 | 2026-12-03 | 【当前】 |
| [02_learning/gram/01_background.CN.md](02_learning/gram/01_background.CN.md) | 读 GRAM 需要的概念（零基础） | 2026-11-26 | 【当前】 |
| [02_learning/gram/02_paper_walkthrough.CN.md](02_learning/gram/02_paper_walkthrough.CN.md) | 论文逐节精读 | 2026-11-26 | 【当前】 |
| [02_learning/gram/03_experiments.CN.md](02_learning/gram/03_experiments.CN.md) | 每张表每张图在证明什么 | 2026-11-26 | 【当前】 |
| [02_learning/gram/04_code_walkthrough.CN.md](02_learning/gram/04_code_walkthrough.CN.md) | 官方代码精读总览 | 2026-11-26 | 【当前】 |
| [02_learning/gram/05_critical_reading.CN.md](02_learning/gram/05_critical_reading.CN.md) | 批判性阅读：贡献、局限、可改进点 | 2026-11-26 | 【当前】 |
| [02_learning/gram/06_teacher_qa.CN.md](02_learning/gram/06_teacher_qa.CN.md) | 和老师讨论 GRAM 的问答 | 2026-11-26 | 【当前】 |
| [02_learning/gram/07_server_and_reproduction.CN.md](02_learning/gram/07_server_and_reproduction.CN.md) | 11-26 服务器核查与复现计划 | 2026-11-26 | 【历史】 |
| [02_learning/gram/code/](02_learning/gram/code/) | 官方代码逐文件精读，7 篇（Python 基础、环境、actor-critic、对手、PPO、runner） | 2026-11-26 | 【当前】 |
| [02_learning/diffusion_policy/](02_learning/diffusion_policy/) | Diffusion Policy 教材：基础、论文、13 节代码、UR7e 部署（已不在主线） | 2026-11-25 | 【历史】 |
| [02_learning/flair/](02_learning/flair/) | FLAIR 六足复现导读 3 篇（已不在主线） | 2026-11-25 | 【历史】 |
| [02_learning/locoformer/](02_learning/locoformer/) | LocoFormer 学习手册与复现规划（已不在主线） | 2026-11-25 | 【历史】 |

## 3. 04_research 调研（说明：[04_research/README.md](04_research/README.md)，其「当前主文档」栏是 11 月旧状态）

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [04_research/00_goals_and_standards.CN.md](04_research/00_goals_and_standards.CN.md) | 研究目标、老师要求、评价标准、协作方式 | 2026-11-25 | 【当前】 |
| [04_research/rethink_2026-12-04.CN.md](04_research/rethink_2026-12-04.CN.md) | 12-04 重新规划；§9 是轮足冗余主线方案；含「哪里走偏了」复盘 | 2026-12-04 | 【当前】 |
| [04_research/learning_vs_model_based.CN.md](04_research/learning_vs_model_based.CN.md) | 学习控制 vs 传统控制：答辩证据 | 2026-11-25 | 【当前】 |
| [04_research/decision_memo.CN.md](04_research/decision_memo.CN.md) | 选题决策备忘第 5 版（选 GRAM+分组方向） | 2026-11-26 | 【历史】 |
| [04_research/top_journal_plan.CN.md](04_research/top_journal_plan.CN.md) | 12-02 冲顶刊规划（门控方法为主） | 2026-12-03 | 【历史】 |
| [04_research/paper_plan.CN.md](04_research/paper_plan.CN.md) | 论文提纲与倒排时间表（分组门控） | 2026-11-30 | 【历史】 |
| [04_research/review.CN.md](04_research/review.CN.md) | 11 月早期候选比较（双平台阶段） | 2026-11-25 | 【历史】 |
| [04_research/survey_tree/00_method_and_log.CN.md](04_research/survey_tree/00_method_and_log.CN.md) | 综述生长树：方法与过程日志 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/01_survey_list.CN.md](04_research/survey_tree/01_survey_list.CN.md) | 主链综述清单与取舍 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/02_tree_iterations.CN.md](04_research/survey_tree/02_tree_iterations.CN.md) | 树逐轮生长过程 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md) | 最终的树（含 12-06 更新） | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/final_tree.html](04_research/survey_tree/final_tree.html) | 最终树的网页版，浏览器直接打开 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/04_gaps_and_fit.CN.md](04_research/survey_tree/04_gaps_and_fit.CN.md) | 开放节点与适配度：哪些空白适合这位同学 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/05_neighbor_fields.CN.md](04_research/survey_tree/05_neighbor_fields.CN.md) | 邻近领域（容错控制、安全 RL 等）能搬什么 | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/TODO_for_student.CN.md](04_research/survey_tree/TODO_for_student.CN.md) | 学生用学校账号补下载的文献清单（今天要帮忙下载的） | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/_neighbor_transfer_check.CN.md](04_research/survey_tree/_neighbor_transfer_check.CN.md) | 19 个邻域思想是否已进入足式研究的核查 | 2026-12-05 | 【当前】 |
| [04_research/survey_tree/_post_survey_primary_papers.CN.md](04_research/survey_tree/_post_survey_primary_papers.CN.md) | 综述之后（2025–26）一手论文核查 | 2026-12-05 | 【当前】 |
| [04_research/survey_tree/cards/](04_research/survey_tree/cards/) | 综述阅读卡 36 张（主链 11 + 邻近领域 N1–N6） | 2026-12-06 | 【当前】 |
| [04_research/survey_tree/tools/](04_research/survey_tree/tools/) | 生成树的脚本与阅读卡写作要求（CARD_BRIEF） | 2026-12-06 | 【当前】 |
| [04_research/novelty/README.md](04_research/novelty/README.md) | 查新目录与结论状态 | 2026-11-26 | 【当前】 |
| [04_research/novelty/fault_tolerance_check.md](04_research/novelty/fault_tolerance_check.md) | 轮腿冗余容错可行性与查重（主线） | 2026-12-05 | 【当前】 |
| [04_research/novelty/fault_identification_check.CN.md](04_research/novelty/fault_identification_check.CN.md) | 11-27 故障识别方向查新 | 2026-11-30 | 【历史】 |
| [04_research/novelty/systematic_search_application.CN.md](04_research/novelty/systematic_search_application.CN.md) | 11-30 系统查新：应用侧（执行器故障 RL） | 2026-11-30 | 【历史】 |
| [04_research/novelty/systematic_search_method.CN.md](04_research/novelty/systematic_search_method.CN.md) | 11-30 系统查新：方法侧（分组门控） | 2026-11-30 | 【历史】 |
| [04_research/novelty/fullread_batch1.CN.md](04_research/novelty/fullread_batch1.CN.md) | 精读批次 1：四篇最相关预印本 | 2026-11-30 | 【历史】 |
| [04_research/novelty/fullread_batch2.CN.md](04_research/novelty/fullread_batch2.CN.md) | 精读批次 2：PROOF 等 | 2026-11-30 | 【历史】 |
| [04_research/novelty/gap_closure_search.CN.md](04_research/novelty/gap_closure_search.CN.md) | 查新缺口补查（中文文献、引用链） | 2026-11-30 | 【历史】 |
| [04_research/novelty/final_novelty_verdict.CN.md](04_research/novelty/final_novelty_verdict.CN.md) | 11-30 查新总结（五要素） | 2026-12-02 | 【历史】 |
| [04_research/novelty/final_check.md](04_research/novelty/final_check.md) | 11-25 选题前最终查重 | 2026-11-25 | 【历史】 |
| [04_research/novelty/leg_turning_check.md](04_research/novelty/leg_turning_check.md) | 腿姿辅助转向查重 | 2026-11-25 | 【历史】 |
| [04_research/novelty/mode_transition_check.md](04_research/novelty/mode_transition_check.md) | 滚/走模式切换查重 | 2026-11-25 | 【历史】 |
| [04_research/novelty/pioneering_check.md](04_research/novelty/pioneering_check.md) | 开拓性选题核查 | 2026-11-25 | 【历史】 |
| [04_research/novelty/sysid_plus_delta_action.md](04_research/novelty/sysid_plus_delta_action.md) | 系统辨识+delta-action 查重（PACE 相关） | 2026-11-25 | 【历史】 |
| [04_research/candidates/gram.md](04_research/candidates/gram.md) | GRAM 精读与代码审查摘要 | 2026-11-26 | 【当前】 |
| [04_research/candidates/fault_tolerance_base.md](04_research/candidates/fault_tolerance_base.md) | Random Joint Masking 精读（容错方法参考） | 2026-11-26 | 【当前】 |
| [04_research/candidates/fault_tolerance_baselines.CN.md](04_research/candidates/fault_tolerance_baselines.CN.md) | 容错基线精读：RJM 与 DreamFLEX | 2026-11-30 | 【当前】 |
| [04_research/candidates/README.md](04_research/candidates/README.md) | 证据卡目录；其余各卡见下一行 | 2026-11-26 | 【当前】 |
| [04_research/candidates/compute_requirements.md](04_research/candidates/compute_requirements.md) | 8 篇精读论文的算力需求 | 2026-11-26 | 【历史】 |
| [04_research/candidates/teacher_chain_core.md](04_research/candidates/teacher_chain_core.md) | 五篇核心论文十项论证链精读 | 2026-11-26 | 【历史】 |
| [04_research/candidates/teacher_chain_secondary.md](04_research/candidates/teacher_chain_secondary.md) | 次要论文论证链精读 | 2026-11-26 | 【历史】 |
| [04_research/candidates/pace.md](04_research/candidates/pace.md) | PACE 证据卡（旧首选） | 2026-11-25 | 【历史】 |
| [04_research/candidates/asap.md](04_research/candidates/asap.md) | ASAP 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/dsrl.md](04_research/candidates/dsrl.md) | DSRL 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/rwm_u.md](04_research/candidates/rwm_u.md) | RWM-U 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/locowm.md](04_research/candidates/locowm.md) | LocoWM 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/moe_cts.md](04_research/candidates/moe_cts.md) | MoE-CTS 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/simdist.md](04_research/candidates/simdist.md) | SimDist 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/multi_loco.md](04_research/candidates/multi_loco.md) | Multi-Loco 证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/embodiment_scaling.md](04_research/candidates/embodiment_scaling.md) | 具身尺度律证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/thermal_aware.md](04_research/candidates/thermal_aware.md) | 热与负载感知证据卡 | 2026-11-25 | 【历史】 |
| [04_research/candidates/gs_visual_report.CN.md](04_research/candidates/gs_visual_report.CN.md) | 3DGS 视觉策略可行性核查 | 2026-11-25 | 【历史】 |
| [04_research/candidates/motion_imitation_report.CN.md](04_research/candidates/motion_imitation_report.CN.md) | 动捕模仿迁移可行性核查 | 2026-11-25 | 【历史】 |
| [04_research/reviews/fault_literature.md](04_research/reviews/fault_literature.md) | 容错 RL 与故障恢复文献筛查（含中文文献） | 2026-11-30 | 【当前】 |
| [04_research/reviews/](04_research/reviews/) | 其余三份 11-21/22 文献审计（策略、动力学、平台基准）与 11-25 实现审查 | 2026-11-30 | 【历史】 |
| [04_research/review_opus/](04_research/review_opus/) | 11-25 复核：最接近工作、选题终审、PACE 审核 | 2026-11-25 | 【历史】 |
| [04_research/screening/](04_research/screening/) | 11-23 至 25 选题期粗筛 21 份（会议/期刊普查、各方向候选表）；只是过程 | 2026-11-26 | 【历史】 |
| [04_research/evidence/](04_research/evidence/) | 检索目录与链接核查记录（JSON） | 2026-11-25 | 【历史】 |
| [04_research/tools/](04_research/tools/) | 会议论文筛选、链接核查脚本 | 2026-11-25 | 【历史】 |

## 4. 05_experiments 实验记录（说明：[05_experiments/README.md](05_experiments/README.md)，状态栏较旧）

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [05_experiments/capability_map.CN.md](05_experiments/capability_map.CN.md) | 能力地图：原生与 GRAM 系列在 A1–F 各类扰动下的剂量曲线；§5 gap、§6 可疑结果 | 2026-12-06 | 【进行中】 |
| [05_experiments/capability_map/tables.md](05_experiments/capability_map/tables.md) | 能力地图结果表（脚本自动生成） | 2026-12-06 | 【进行中】 |
| [05_experiments/capability_map/gaps.md](05_experiments/capability_map/gaps.md) | gap 清单（自动生成） | 2026-12-06 | 【进行中】 |
| [05_experiments/capability_map/figs/](05_experiments/capability_map/figs/) | 能力地图曲线图 PNG（每轴一对：存活率、得分） | 2026-12-06 | 【进行中】 |
| [05_experiments/wheel_leg_redundancy.CN.md](05_experiments/wheel_leg_redundancy.CN.md) | 轮足冗余容错实验记录：轮子能否顶替坏腿关节，多种子数据 | 2026-12-05 | 【当前】 |
| [05_experiments/gram_reproduction.CN.md](05_experiments/gram_reproduction.CN.md) | GRAM 复现记录（论文表 III，趋势一致） | 2026-12-03 | 【当前】 |
| [05_experiments/go2w_port.CN.md](05_experiments/go2w_port.CN.md) | 把 GRAM 环境从 Go2 移植到 Go2-W | 2026-12-02 | 【当前】 |
| [05_experiments/server/inventory.CN.md](05_experiments/server/inventory.CN.md) | 服务器只读盘点（GPU、磁盘、已有环境） | 2026-11-25 | 【当前】 |
| [05_experiments/server/gram_compatibility.CN.md](05_experiments/server/gram_compatibility.CN.md) | GRAM 在服务器上的兼容性测试 | 2026-11-30 | 【当前】 |
| [05_experiments/innovation_validation.CN.md](05_experiments/innovation_validation.CN.md) | 创新点验证长记录（分组门控 7.x，按时间追加；开头有阅读说明） | 2026-12-04 | 【历史】 |
| [05_experiments/lab_requirements.CN.md](05_experiments/lab_requirements.CN.md) | 实机实验条件清单，待与老师确认 | 2026-11-25 | 【当前】 |
| [05_experiments/go2w_feasibility.CN.md](05_experiments/go2w_feasibility.CN.md) | Go2-W 实机与软件链可行性（11-25） | 2026-11-25 | 【历史】 |
| [05_experiments/go2w_onboard_compute.CN.md](05_experiments/go2w_onboard_compute.CN.md) | Go2-W 机载算力调研 | 2026-11-26 | 【历史】 |
| [05_experiments/go2w_mpc_opensource.CN.md](05_experiments/go2w_mpc_opensource.CN.md) | Go2-W MPC 开源现状 | 2026-11-26 | 【历史】 |
| [05_experiments/flair/](05_experiments/flair/) | FLAIR 六足复现记录与数据 | 2026-11-25 | 【历史】 |
| [05_experiments/ur7e_diffusion_policy/deployment_record.CN.md](05_experiments/ur7e_diffusion_policy/deployment_record.CN.md) | UR7e Diffusion Policy 部署记录 | 2026-11-25 | 【历史】 |
| [05_experiments/README.md](05_experiments/README.md) | 实验目录总表 | 2026-11-26 | 【当前】 |

## 5. 06_reports 汇报材料（说明：[06_reports/README.md](06_reports/README.md)）

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [06_reports/topic_selection/proposal_brief.CN.md](06_reports/topic_selection/proposal_brief.CN.md) | 给老师的进度汇报：轮足执行器容错（12-05 版，取代 12-02） | 2026-12-05 | 【当前】 |
| [06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md](06_reports/topic_discussion/adaptive_robust_locomotion_landscape.CN.md) | 领域现状+我的工作+选题讨论（12-03，给老师谈选题） | 2026-12-03 | 【当前】 |
| [06_reports/expert_review/innovation_review_2026-12-03.CN.md](06_reports/expert_review/innovation_review_2026-12-03.CN.md) | 12-03 专家评审材料（门控阶段） | 2026-12-03 | 【历史】 |
| [06_reports/progress_2026-11-30.CN.md](06_reports/progress_2026-11-30.CN.md) | 11-30 阶段汇报：GRAM 复现完成 | 2026-11-30 | 【历史】 |
| [06_reports/topic_selection/report.CN.md](06_reports/topic_selection/report.CN.md) | 11-26 选题调研汇报（8 篇精读） | 2026-11-26 | 【历史】 |
| [06_reports/topic_selection/轮足机器人-论文调研.md](06_reports/topic_selection/轮足机器人-论文调研.md) | 与上一份几乎相同的 11-30 副本（另有 PDF 版） | 2026-11-30 | 【历史】 |
| [06_reports/topic_selection/qa_prep.CN.md](06_reports/topic_selection/qa_prep.CN.md) | 汇报问答准备（自用） | 2026-11-26 | 【历史】 |
| [06_reports/topic_selection/README.md](06_reports/topic_selection/README.md) | 选题汇报目录 | 2026-11-26 | 【历史】 |
| [06_reports/options_overview.CN.md](06_reports/options_overview.CN.md) | 约 35 个选题方向统一评分 | 2026-11-25 | 【历史】 |
| [06_reports/pace/](06_reports/pace/) | PACE 精读与早期方案汇报（已被取代） | 2026-11-26 | 【历史】 |
| [06_reports/thermal/](06_reports/thermal/) | 备选：电机过热汇报 | 2026-11-25 | 【历史】 |
| [06_reports/adaptation/](06_reports/adaptation/) | 备选：TEMPO 快速适应汇报 | 2026-11-25 | 【历史】 |
| [06_reports/perception/](06_reports/perception/) | 备选：雷达感知避障汇报 | 2026-11-25 | 【历史】 |
| [06_reports/research/](06_reports/research/) | 适应与扰动恢复文献调研 PPT（中英）与讲稿 | 2026-11-25 | 【历史】 |
| [06_reports/flair/](06_reports/flair/) | FLAIR PPT（中英）与讲稿 | 2026-11-25 | 【历史】 |
| [06_reports/locoformer/](06_reports/locoformer/) | LocoFormer 论文与复现 PPT（中英）与讲稿 | 2026-11-25 | 【历史】 |
| [06_reports/diffusion_policy/](06_reports/diffusion_policy/) | Diffusion Policy PPT、讲稿、知识回顾（docx） | 2026-11-25 | 【历史】 |
| [06_reports/ur7e/](06_reports/ur7e/) | UR7e 部署进展汇报 | 2026-11-25 | 【历史】 |
| [06_reports/README.md](06_reports/README.md) | 汇报目录总表 | 2026-11-26 | 【当前】 |

## 6. 文件夹级条目（不逐个列）

| 文件 | 是什么 | 最后修改 | 状态 |
|---|---|---|---|
| [01_papers/](01_papers/) | 论文 PDF：research/（GRAM、RMA、TAM、SADL、ASID 等）、diffusion_policy/、flair/、locoformer/、manipulator_report/；综述树的新 PDF 将放 [survey_tree/](01_papers/survey_tree/)；目录说明见 README.md | 2026-11-30 | 【当前】 |
| [03_code/gram_innov/](03_code/gram_innov/) | 我们对 GRAM 的全部修改（补丁 patches/ 与脚本 scripts/）：go2w 移植、group、innov、repro、wfam；脚本里 w/ 子目录是能力地图的批量评估 | 2026-12-06 | 【当前】 |
| [03_code/diffusion_policy_ur7e/](03_code/diffusion_policy_ur7e/) | UR7e 部署工程（含 docs/guide、technical_report；已不在主线） | 2026-11-24 | 【历史】 |
| [03_code/diffusion_policy/](03_code/diffusion_policy/) | Diffusion Policy 官方源码快照 | 2026-11-24 | 【历史】 |
| [03_code/locoformer/](03_code/locoformer/) | LocoFormer 第三方实现 | 2026-11-24 | 【历史】 |
| [03_code/references/](03_code/references/) | 第三方参考仓库（FLAIR、TAM 等），不索引 | 2026-11-24 | 【历史】 |
| [99_archive/](99_archive/) | 旧源码和旧方案压缩包（code.zip、history.zip）与整理记录 records/，一般不用打开 | 2026-11-26 | 【历史】 |

## 7. 仓库外的东西

| 位置 | 内容 |
|---|---|
| `D:/LYY/Graduation_Project_videos/2026-12-05/` | 48 个 mp4（3 个模型 nofault / fault / wfam × 16 个场景），文件名 `<模型>_<场景>_gram.mp4`；怎么看见 [index.md](file:///D:/LYY/Graduation_Project_videos/2026-12-05/index.md) 的「建议先看」，画面符号见 visual_sim_guide §1 |
| 服务器 `/data3/robotic_dog/lyy_ws/gram_innov/results/` | 实验原始结果（评估 JSON、日志）。仓库里的 tables.md、数据表是它的汇总。用法见 course/03 |
| 服务器 `/data3/robotic_dog/lyy_ws/gram_innov/code/`、`logs*` | 训练代码与日志（仓库只有补丁） |

## 8. 文档之间的关系

```mermaid
flowchart TD
  S[STATUS.CN.md 决策日志] --> R[04_research 调研与综述树]
  S --> E[05_experiments 实验记录]
  S --> P[06_reports 汇报]
  S --> L[02_learning 学习课程]
  R -- 差距与问题 --> E
  E -- 数据 --> P
  R -- 依据 --> P
  E -- 结果链接 --> L
  L -- 前置知识 --> E
  E -. 原始结果 .-> V[服务器 results 与录像]
```

## 9. 已过时、不用再看（可放心忽略）

- 双平台与 UR7e：`02_learning/platform/interfaces.CN.md`、`04_research/review.CN.md`、`05_experiments/ur7e_diffusion_policy/`、`06_reports/ur7e/`、`03_code/diffusion_policy_ur7e/`
- 11 月选题过程：`04_research/screening/`、`candidates/` 里除 gram、fault_tolerance_* 外各卡、`review_opus/`、`reviews/` 中除 fault_literature 外各份、`decision_memo`、`paper_plan`、`top_journal_plan`
- 分组门控与「自信地认错」路线（G1 未通过）：`05_experiments/innovation_validation.CN.md`、`04_research/novelty/` 中 11-27 至 11-30 各份、`06_reports/expert_review/`
- 其他选题汇报：`06_reports/` 下 pace、thermal、adaptation、perception、research、flair、locoformer、diffusion_policy 及 `options_overview`
- 其他论文的学习与复现：`02_learning/` 下 diffusion_policy、flair、locoformer；`05_experiments/flair/`
- `99_archive/` 全部
- 各目录 README 的「当前/★」标记已在 2026-12-06 更新；如与 STATUS 冲突，**以 STATUS 为准**

