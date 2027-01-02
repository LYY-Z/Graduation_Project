# 总导览：东西都放在哪，从哪里看起

更新：2027-01-02。这是查找全部资料的唯一入口：先按"想做什么"找，再按文件夹找。每个主题只列现行的主文档，旧版本见第六节。

**一句话概括这个课题：** 用一个控制策略，让机器狗在行驶中任意 1 到 4 个电机突然没力时，还能站住并继续走。

## 一、先记住三个地方

| 位置 | 用途 |
|---|---|
| **[08_final_delivery/](08_final_delivery/README.md)** | **要交、要讲、要放的定稿全在这里**，平时只打开它就够 |
| [MY_TODO.CN.md](MY_TODO.CN.md) | 只有你本人能办的事 |
| [STATUS.CN.md](STATUS.CN.md) | 项目现状与仍有效的决定，一页 |

## 二、我想……就打开……

### 准备答辩

| 我想 | 打开 |
|---|---|
| 放 PPT | [答辩PPT.pptx](08_final_delivery/02_defense/答辩PPT.pptx)；视频放不出来或要发给别人时用 [PDF](08_final_delivery/02_defense/答辩PPT.pdf) |
| 背讲稿 | [讲稿.md](08_final_delivery/02_defense/讲稿.md)，文末有删减顺序和追问答法 |
| 练老师会问的问题 | [必练 15 题](08_final_delivery/03_defense_prep/00_必练15题.md) → [题库 120 题](08_final_delivery/03_defense_prep/01_问答题库.md) |
| 记数字、记术语 | [关键数字一页纸](08_final_delivery/03_defense_prep/02_关键数字一页纸.md)、[术语小抄](08_final_delivery/03_defense_prep/03_术语小抄.md) |
| 看答辩当天怎么做 | [流程与临场指南](08_final_delivery/03_defense_prep/04_答辩流程与临场指南.md) |
| 说清自己做了什么 | [工作量与本人贡献](08_final_delivery/03_defense_prep/06_自述工作量与本人贡献.md) |
| 单独放视频 | [展示成片](08_final_delivery/04_videos/展示成片.mp4)（2 分 55 秒）、[三种网络对比短片](08_final_delivery/04_videos/comparison/) |

### 提交论文

| 我想 | 打开 |
|---|---|
| 看论文、改论文 | [PDF](08_final_delivery/01_thesis/论文_完整版.pdf)、[Word](08_final_delivery/01_thesis/论文_待填个人信息.docx)（个人信息已填，文件名是历史遗留）。**只改这份 Word** |
| 知道提交前还差什么 | [填写与导出步骤](08_final_delivery/01_thesis/填写与导出步骤.md) |
| 查最近改了哪些字 | [论文小改记录](07_thesis/thesis_edits_2027-01-01.CN.md) |
| 看开题报告 | [文字版](07_thesis/proposal/proposal.CN.md)，Word 版在同一目录，正式提交版待你指明 |
| 交代码 | [代码包](08_final_delivery/05_code/go2w_fault_rl/README.md) |

### 看懂自己的课题

| 我想 | 打开 |
|---|---|
| 5 分钟看完结果 | [结果摘要](08_final_delivery/06_results/结果摘要.md) |
| 用通俗的话学一遍论文 | [论文学习文档 7 篇](02_learning/thesis_study/README.md) |
| 补基础（仿真、强化学习、PPO） | [自学课程](02_learning/course/00_overview.CN.md) |
| 弄懂基础框架 GRAM | [GRAM 学习手册](02_learning/gram/README.md) |
| 了解 Go2-W 和服务器怎么用 | [平台说明](02_learning/platform/README.md) |

### 回顾研究过程

| 我想 | 打开 |
|---|---|
| 看从选题到定稿的全过程 | [研究纪实](02_learning/research_chronicle_detailed.CN.md)：Part A 与 H 至 K 是时间线，Part B 是错误账 |
| 看总结出的科研方法 | [科研手册](02_learning/research_handbook.CN.md)，做下一个课题时直接用 |
| 查某个决定当时为什么这样定 | [状态页第 3 节](STATUS.CN.md)，更早的见[状态存档](99_archive/status_history/) |
| 看给老师的阶段汇报 | [06_reports/](06_reports/README.md) |

## 三、查依据：实验、方案与文献

| 主题 | 主文档 |
|---|---|
| 最终读数（论文数字的来源） | [总表](05_experiments/final_results/readout_2026-12-23d/H_summary.md)、[全部表格](05_experiments/final_results/readout_2026-12-23d/ALL_TABLES.md)、[各次读数的关系](05_experiments/final_results/README.md) |
| 论文每张图表对应的数据和脚本 | [RESULTS_MAP](03_code/go2w_fault_rl/docs/RESULTS_MAP.md) |
| 结果判读（含没写进论文的） | [RESULTS_DIGEST](05_experiments/final_results/RESULTS_DIGEST.CN.md) |
| 存活率（PPT 第 11 页） | [T05b](05_experiments/final_results/readout_2026-12-22a/T05b_b1_compare.md) |
| 补充统计与计数更正 | [补充统计](05_experiments/final_results/favourable_analysis/FAVOURABLE_FINDINGS.CN.md)、[计数更正](05_experiments/final_results/favourable_analysis/CORRECTION_per_class_counts.md) |
| MuJoCo 验证 | [结果](05_experiments/sim2sim_mujoco_2026-12-22/RESULTS_sim2sim.CN.md)、[方案](05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md) |
| 收尾实验方案与冻结规则 | [方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)、[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)、[历次方案的关系](04_research/method_design/README.md) |
| 已有数据的离线重算 | [closing_reanalysis](05_experiments/capability_map/closing_reanalysis_2026-12-21/RESULTS.CN.md) |
| 未见失效组合的试探（结论为不做） | [probe_unseen_combos](04_research/method_design/probe_unseen_combos_2026-12-18.CN.md) |
| 逐步实验主记录 | [cause_analysis](05_experiments/capability_map/cause_analysis_2026-12-07.CN.md)（很长，按日期查） |
| GRAM 复现、移植到 Go2-W | [复现](05_experiments/gram_reproduction.CN.md)、[移植](05_experiments/go2w_port.CN.md) |
| 服务器数据迁移 | [核对报告](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md) |
| 动机与相关工作 | [调研主文档](04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md)、[多电机失效查新](04_research/novelty/multifault_prior_art_2026-12-07.CN.md)、[综述演化树](04_research/survey_tree/03_final_tree.CN.md) |
| 论文引用的 53 条文献 | [文献表](07_thesis/thesis_draft/v5_staging/refs.md)、[核对记录](07_thesis/thesis_draft/v5_staging/REFS_VERIFY_2026-12-24.md)、[论文原文](01_papers/README.md) |
| 视频怎么选的、怎么做的 | [media 说明](07_thesis/media/README.md)、[示例回合选片说明](07_thesis/media/SELECTION_RULE_examples_v2.md) |
| 代码包核对过什么、没核对什么 | [VERIFY_PLAN](03_code/go2w_fault_rl/docs/VERIFY_PLAN.md) |

## 四、文件夹地图

| 文件夹 | 放什么 | 什么时候打开 |
|---|---|---|
| **08_final_delivery/** | 定稿：`01_thesis` 论文、`02_defense` PPT 与讲稿、`03_defense_prep` 备答、`04_videos` 视频、`05_code` 代码、`06_results` 结果摘要；[校验清单](08_final_delivery/MANIFEST.md) | 提交、答辩 |
| [07_thesis/](07_thesis/README.md) | 制作过程：论文源稿、PPT 构建代码与近期旧版、视频素材、开题报告 | 要改定稿时 |
| [06_reports/](06_reports/README.md) | 给老师的阶段汇报 | 回顾 |
| [05_experiments/](05_experiments/README.md) | 实验记录与读数 | 查数字出处 |
| [04_research/](04_research/README.md) | 文献调研、查新、方案与审稿 | 查依据 |
| [03_code/](03_code/README.md) | 代码；本课题只看 `go2w_fault_rl/`，其余为参考或旧项目 | 看代码 |
| [02_learning/](02_learning/README.md) | 课程、手册、论文学习文档、研究纪实 | 学习、复盘 |
| [01_papers/](01_papers/README.md) | 文献原文 | 读文献 |
| [99_archive/](99_archive/README.md) | 已不用的旧材料 | 一般不用 |

根目录的其他文件：[README.md](README.md) 是给外人看的项目介绍，[AGENTS.md](AGENTS.md) 是 AI 协作规则，[REPO_CLEANUP_PLAN.CN.md](REPO_CLEANUP_PLAN.CN.md) 是仓库整理方案，[研究目标与标准](04_research/00_goals_and_standards.CN.md)是早期写定的目标。

## 五、只在你电脑上、GitHub 上没有的东西

换电脑或重装系统前先备份这些，从 GitHub 重新下载拿不回来。

| 位置（相对仓库根目录） | 内容 |
|---|---|
| `05_experiments/capability_map/*/large_not_in_git/`（3 个） | 86 个模型权重与部分原始评测数据，约 3.2 GB，**最需要备份** |
| `05_experiments/capability_map/*/server_snapshot/`（2 个） | 论文数字对应的逐回合原始评测数据与训练日志，约 2 GB，**同样要备份** |
| `05_experiments/capability_map/g35_seed3_2026-12-21/extract_old/` | 旧模型的部分评测数据，28 MB，别处没有副本，随上面的文件夹一起备份 |
| `07_thesis/defense/prep/` | 备答材料源目录，公开副本内容相同 |
| `07_thesis/_night_review/` | 历次独立审稿报告与盘点记录 |
| `07_thesis/media/isaac/library_seed1_v1style/` | 早期录制的仿真素材，约 80 MB |
| `07_thesis/proposal/开题报告-赖咏怡_7p.doc` | 开题报告 7 页版，没有入库 |
| `01_papers/gap_multifault/` 中的 15 篇 PDF | 出版社版本或来源未核实，不公开；名单见 `.gitignore`。其余 96 篇为 arXiv 预印本或开放获取论文，已入库 |
| 仓库旁边的 `Graduation_Project_videos/`、`sim2sim_env/` | 12 月上旬的汇报视频；MuJoCo 验证用的本机环境与权重 |
| 仓库旁边的 `07_thesis/` | 开题报告的早期 Word 稿，与仓库中的几份内容不同 |

## 六、旧版本在哪

| 找什么 | 位置 |
|---|---|
| PPT 与讲稿近期旧版（第 20、21、27 版）及各版设计说明 | [07_thesis/defense/history/](07_thesis/defense/history/README.md) |
| 已清理的早期 PPT、讲稿、论文草稿、第三方源码快照 | Git 标签 `archive-all-versions-2027-01-02`，取回方法见上一行的说明。从未入库的中间稿不在其中 |
| 论文源稿与审稿意见 | [07_thesis/thesis_draft/](07_thesis/thesis_draft/README.md)；最后三轮审查：[内容](07_thesis/thesis_draft/v5_staging/REVIEW_v5_round4.md)、[版式](07_thesis/thesis_draft/v5_staging/REVIEW_v5_round4_layout.md)、[终审](07_thesis/thesis_draft/v5_staging/REVIEW_v5_round5_final.md) |
| 旧的状态页与待办 | [99_archive/status_history/](99_archive/status_history/) |
| 过程中的方案、查新与能力地图 | [方案与审稿](04_research/method_design/)、[查新](04_research/novelty/)、[能力地图](05_experiments/capability_map.CN.md) |
| 早期选题与已关闭的路线 | [99_archive/](99_archive/README.md) |
