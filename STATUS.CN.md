# 当前状态与交接

**更新：2026-12-26。** 文档索引见 [DOCS_INDEX.CN.md](DOCS_INDEX.CN.md)，长期目标见[研究目标与标准](04_research/00_goals_and_standards.CN.md)。12-22 重写前的全文见归档：[STATUS](99_archive/status_history/STATUS_until_2026-12-22.CN.md)、[待办清单](99_archive/status_history/MY_TODO_until_2026-12-22.CN.md)。

术语：共享网络（四腿共用）、对称网络（左右对称整机）、整机网络、统一输入对称网络（旧称公平对照网络）。

## 1. 当前阶段

毕业论文与答辩材料收尾。训练与评测已完成，最终读数为 [`readout_2026-12-23d`](05_experiments/final_results/readout_2026-12-23d/H_summary.md)。论文、答辩 PPT、视频和代码包的现状见第 2 节，剩余事项以作者本人办理为主。

主结论（第 10000 次迭代，仿真平地，失效位置已知；依据见[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)和[补充统计分析](05_experiments/final_results/favourable_analysis/FAVOURABLE_FINDINGS.CN.md)）：

- 开发集上，失效 2、3 个电机时，共享网络的行驶成功率比对称网络高 0.079、0.100（相对提高 10.8%、23.2%，失效 4 个时为 41.5%），各随机种子配对全部为正。
- 测试集上高 0.080、0.130；换到 MuJoCo 后高 0.068、0.090。
- 训练效率：对称网络约需 3.4–3.9 倍的迭代次数才能达到共享网络第 5000 次迭代的水平（插值估计）。
- 公平对照：统一输入路径与噪声后，共享网络仍高 0.040、0.051，12 对配对全部为正。
- 逐类统计（开发集 357 类）：共享网络有 296 类高于对称网络，其中 130 类高出超过 0.1（[计数更正](05_experiments/final_results/favourable_analysis/CORRECTION_per_class_counts.md)）。

以下假设表与结果要点是内部判读记录，对外口径见论文与答辩材料。

| 假设 | H1 主对比 | H2 长训练 | H3 共享−公平对照 | H4 公平对照−对称 | H5 前后换位 | H6 测试集 |
|---|---|---|---|---|---|---|
| 类别 | 更高 | 读不出差别 | 未定 | 读不出差别 | 未定 | 更高 |

新结果要点（k 为同时失效电机数，数值为 k=2 / k=3 的行驶成功率差）：

- 测试集：共享−对称 +0.080 / +0.130。
- 公平对照网络介于两者之间：共享−公平对照 +0.040 / +0.051，公平对照−对称 +0.040 / +0.049。
- 消融：去掉前后换位低 0.048 / 0.064；去掉前后腿标志位低 0.011 / 0.025（未过阈值）。
- 敏感性：各条件差值方向不变；力矩上限 ×0.75（k=2 差 0.038）和固定指令网格（0.043 / 0.073）类别为未定。
- 换仿真器（[MuJoCo](05_experiments/sim2sim_mujoco_2026-12-22/RESULTS_sim2sim.CN.md)）：共享−对称 +0.068 / +0.090。
- “提高坏 4 个电机抽样比例”变体全面变差，不进论文。

## 2. 各工作线

| 工作线 | 状态 | 位置 |
|---|---|---|
| 训练与评测 | 完成（12-23） | [收尾方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)、[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md) |
| 读数 | 完成；H1、H2 做过独立重算，其余表未做 | [结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)、[总表](05_experiments/final_results/readout_2026-12-23d/H_summary.md) |
| 最终交付物汇总 | 全部定稿产物的副本集中在 [08_final_delivery](08_final_delivery/README.md) |
| 论文 | 定稿 v5u（52 页，正文 44 页，参考文献 53 条，其中中文 7 条）。12-24 夜间经四轮独立审查（冷读、数字重算、格式实测、五位评委模拟、文献联网核对），主线程逐页看完全部 48 页；产物在 `07_thesis/thesis_draft/build/out/`，不入库，定稿副本在 `08_final_delivery/01_thesis/`；只剩作者填写封面、声明与致谢。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)、[文献核对](07_thesis/thesis_draft/v5_staging/REFS_VERIFY_2026-12-24.md)、[作者待办](07_thesis/thesis_draft/v5_staging/TODO_FOR_AUTHOR.md) |
| 答辩 PPT 与讲稿 | 定版 v5.1（12-25 按作者意见整体重做）：13 页正式页、4 页备用页，正式页文字不小于 18 pt，有致谢页；第 8、9、11 页内嵌视频并设为进页自动播放，未经放映验证；讲稿约 1020 字，各页用时合计 284 秒，已写入演讲者备注 | [设计规范](07_thesis/defense/DESIGN_v5.md)、[构建说明](07_thesis/defense/BUILD_NOTES_v5.1.md)、[讲稿](07_thesis/defense/讲稿_v5.1.md) |
| 答辩备答材料 | 完成：必练 15 题、题库 92 题（追问写到第三层）、关键数字、术语、流程指南、三分钟与一分钟版、本人贡献说明；页码与说法已对齐 PPT v5.1、讲稿 v5.1 和论文 v5u | `07_thesis/defense/prep/`（本地目录）；副本在 `08_final_delivery/03_defense_prep/` |
| 视频与图片 | 展示视频 v1.6（175 s；在 v1.5 的三段 Isaac Lab 对比之后加入失效 2、3、4 个电机的三段 MuJoCo 对比，其余画面与 v1.5 逐帧相同）；三网络对比短片 V7（失效 2 个）、V1 与 V8（3 个）、V6（4 个）及其 MuJoCo 对照短片均有带标注版。[说明](07_thesis/media/README.md)、[分段表](07_thesis/media/isaac/showcase/CLIPS.md) |
| 代码包 | 已补齐评测、读数、视频、换仿真器脚本与 MIT 许可证；说明文档与论文 v5u 的表号、用语一致；包内绘图脚本为论文最终版；自检 308 个文件 0 问题；训练与评测未用包内代码重新运行 | [说明](03_code/go2w_fault_rl/README.md)、[第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md) |
| 服务器迁移 | 工作区已拷贝到新位置；全量校验和一致，环境、评测、训练、读数、换仿真器在新拷贝上重跑与原结果一致；旧位置未删除 | [迁移报告](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md) |
| 仓库整理 | 阶段 0、1 已做；后续清理等作者决定 | [整理方案](REPO_CLEANUP_PLAN.CN.md) |

## 3. 仍然有效的关键决定

- 2026-12-26：针对策略原理与证据展示不足，本地答辩稿改为 15 页主讲、6 页隐藏备答。根据[逐腿策略实现](03_code/go2w_fault_rl/src/train_tree/source/algs/gram/legshare.py)重画控制闭环、视角对齐与共享网络，按[逐类计数](07_thesis/defense/figs/class_counts_10000.csv)和[训练曲线](05_experiments/final_results/readout_2026-12-23d/T03_long_values.csv)区分同预算收益与长期表现。来源放在备注，三段仿真视频嵌入正文。含个人信息的文件留在本地 `Go2W_Academic_Defense/deliver`，原答辩稿与仓库交付包保留。
- 2026-12-25：按作者要求另做本地五分钟答辩稿 `Go2W_Thesis_Defense.pptx`，14 页主讲、5 页隐藏备答。为解释有限样本下的收益，正文增加[逐类比较](07_thesis/defense/figs/class_counts_10000.csv)、[训练曲线](05_experiments/final_results/readout_2026-12-23d/T03_long_values.csv)与[对照消融](08_final_delivery/01_thesis/论文_待填个人信息.docx)；四电机个例与分层结果分别报告。该稿含个人信息，仅在本地交付，保留仓库内 v5.1 及原交付包。

研究范围与对象

- 2026-11-24：实验平台只做 Go2-W，不再要求 UR7e。[研究目标与标准](04_research/00_goals_and_standards.CN.md)
- 2026-11-26：以 GRAM 为基础代码，先复现再改。[复现记录](05_experiments/gram_reproduction.CN.md)
- 2026-12-07：主线定为多个电机同时失效。[查新](04_research/novelty/multifault_prior_art_2026-12-07.CN.md)
- 2026-12-19：未见故障组合试探判为 NO-GO，论文不主张组合泛化。[试探方案](04_research/method_design/probe_unseen_combos_2026-12-18.CN.md)
- 2026-12-19：论文按不做实机实验写，列为局限。[论文待办](07_thesis/thesis_draft/v5_staging/TODO_FOR_AUTHOR.md)

判读规则（收尾实验）

- 2026-12-21：收尾方案 v3.1 经两轮审稿后冻结判读规则，看过数据后的改动须在论文中写明。[方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：论文主线收窄为评测方法、受控对比和如实写局限。[方案 4.8](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：增加证据用新种子，不用同种子重跑。[方案第 3 节](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：无故障行驶没学会的运行记为无效，不进比较；每臂最多按固定规则替补。整机网络替补种子仍无效，以种子 1、2、4 进主对比。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-21：低指令档“摔得更多”是分析口径造成的假象，主指标不改。[重算结果](05_experiments/capability_map/closing_reanalysis_2026-12-21/RESULTS.CN.md)
- 2026-12-22：测试集只做一次独立确认，写定主对比措辞后才放行。[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)
- 2026-12-22：方案文字的歧义按字面或更保守的读法裁定；论文与冻结方案的判定规则不一致时以冻结方案为准。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：增加换仿真器验证，判读规则在运行前冻结，以服务器一轮结果为准。[方案](05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md)

写作与交付

- 2026-12-22：按毕业论文规范写，结果如实写、不改主指标与数据集、不删结果。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：论文第 5 版要求专业、精简、不设附录。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)
- 2026-12-22：文献组件方法在第 23499 次迭代高于共享网络，正文如实列出、不进摘要，不写“共享网络最优”。[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)
- 2026-12-22：代码提交包只整理、不重构，核心代码与实际运行版本一致。[代码包说明](03_code/go2w_fault_rl/README.md)
- 2026-12-22：冻结记录、审稿意见和被论文引用的证据文件原地保留，不移动。[整理方案](REPO_CLEANUP_PLAN.CN.md)
- 2026-12-22：答辩视频的选片规则先定稿，之后才选回合和渲染。[选片规则](07_thesis/media/SELECTION_RULE.md)
- 2026-12-23：论文与答辩对公平对照定为“统一输入路径与探索噪声参数化后差距缩小约一半，余下约一半仍在，不对余下差距的来源作进一步归因”。原因：H3 未定、H4 读不出差别。[H 总表](05_experiments/final_results/readout_2026-12-23d/H_summary.md)、[审查 M1](07_thesis/defense/REVIEW_v2.3.md)
- 2026-12-23：摘要末句不再把效果归于“参数共享”本身，改称“所设计的共享网络”。原因同上。[摘要](07_thesis/thesis_draft/v5_staging/ch0_abstract.md)
- 2026-12-23：答辩 PPT 删除“未见组合”备用页（读数目录无数据、论文已删该节），新增“自适应体现在哪”备用页。[审查 M2、M3](07_thesis/defense/REVIEW_v2.3.md)
- 2026-12-24（作者决定）：论文、答辩 PPT、视频以主结果为主线，内容从简，只保留属实且必要的部分；局限集中写在论文 6.2 节，每条一句；不夸大。其余实验数据与读数原样保留在结果目录中，答辩时如实回答。原因：毕业论文与 5 分钟答辩的篇幅有限，应聚焦主要工作。本条取代 12-22“文献组件方法……正文如实列出”和 12-23“公平对照定为差距缩小约一半……”两条决定的写法。[论文变更记录第四至六轮](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)
- 2026-12-24：MuJoCo 对照短片的失效部位标红有误（渲染脚本读类清单时未跳过注释行），已修正并重新渲染；评测程序读法不同，22 个结果文件逐类核对无误，评测数据不受影响。[说明](07_thesis/media/mujoco/README.md)
- 2026-12-24：综述补引一篇按退化关节数分层评测的工作，并把“缺少分层评测”“未见两者结合”两类说法收窄到与文献相符的范围。原因：原说法在该文献存在时不成立。[文献核对](07_thesis/thesis_draft/v5_staging/REFS_VERIFY_2026-12-24.md)
- 2026-12-24：服务器工作区已迁到新数据盘，旧盘已更换；写死旧路径的脚本通过进程私有的挂载视图运行。[迁移核对](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md)
- 2026-12-24：新增的示例回合按评测结果挑选，放映时标明“示例回合”；V2、V3 不再展示。原因：示例用于展示优势明显的情形，平均水平以总体成功率为准。[选片说明](07_thesis/media/SELECTION_RULE_examples_v2.md)
- 2026-12-24（作者决定）：代码包可以公开。原因：许可证与第三方声明已补齐。[许可证与第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md)
- 2026-12-24 夜：按作者"最终产物零返工"的要求，对全部产物做四轮独立审查与主线程逐页复看后定稿：论文 v5r、PPT v4.1、成片 v1.5、题库 92 题；交付目录同步刷新。第四轮的主要改动：论文不再写各项设计"均有贡献"，改为只报数值与方向（按 3.5 节的判别规则，失效 2 个时各项差值未过阈值）；摘要把训练效率归于共享网络整体；测试集不再写"一次"评测（实际读了第 10000 与 23499 次两个点，判定只用前者）；表 1-1 中 Fu 等一行按原文改为 3 个关节。审稿报告与裁定在 `07_thesis/_night_review/`（本地，不入库）。
- 2026-12-25：按作者"这是毕业论文、不是期刊论文"的意见出 v5s。段首加粗小标题（英文论文的写法，学校规范无此层级）全部取消，改为规范规定的三级标题 1.1.1；第 1 章按学校范例定为"研究背景与意义、国内外研究现状、本文主要研究内容"三节，不再单设"论文组织结构"，"贡献"改称"研究内容"；第 2 章补本章小结；节名改为"结果讨论""全文总结""不足"；表 3-1、表 4-2、表 4-3 与算法 4-1 归入各自小节并消除三处换页空白。6.2 节第（2）条改为与正文一致的写法：主要实验中失效标志直接给定，检测器评测只在仿真中进行。数字与 v5r 逐个核对一致。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)
- 2026-12-25：论文出 v5t。两名独立审稿人（评阅教师视角审用语与内容、格式审查视角实测版面）审 v5s 后，主线程亲自改约 60 处句子并逐页复看：前言与 5.1 节先交代"主要实验中失效标志直接给定，也可由检测器给出"；第 2、3、5 章补章首导语，第 3、4 章小结补全；研究不足与研究展望逐条对应；去掉"进一步分析""在 k=2 上"等写法；表 1-1 移回 1.2.2 节，图 3-2、图 5-1 调到首次引用处；目录压回 3 页；二、三级标题改两端对齐。数字与 v5s 逐个核对，无实验数值变动。审稿记录在 07_thesis/_night_review/R5_1、R5_2（本地）。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)
- 2026-12-25：论文出 v5u。第六轮独立冷读（评阅教师视角，评分 90、优秀，无需改结论）后，主线程亲自改约 40 处：缩写 RL 一词两义、两处指代不清、两处病句、失效采样概率的叙述、有效训练条件的写法（按读数记录核实）；"部署条件向量""速度检查窗口"用语统一；口语词改书面语；6.3 节删去无数据支撑的一句；5.7 节补失效 4 个电机示例类的行驶成功率（答辩 PPT 引用）。页数不变。审稿记录在 07_thesis/_night_review/R6（本地）。
- 2026-12-25（作者意见）：答辩 PPT v4.1 被否定（小字多、版式与逻辑差、图表视频没用足、无致谢页、备用页过多），整体重做为 v5。主线程先调研工具并写设计规范，执行人出 v5.0；经评委视角与版式视角两轮独立冷读（84→内容 88、版式 90），主线程逐条裁定后出 v5.1。要点：训练效率页改画失效 3 个电机的同批训练曲线，使图、3.5 倍与论文同一口径；删去论文中没有的"264 万回合"；总体框架页写明"自适应"的含义；失效 4 个电机示例单列一页。讲稿由主线程重写，按读音数核时。[设计规范](07_thesis/defense/DESIGN_v5.md)、[构建说明](07_thesis/defense/BUILD_NOTES_v5.1.md)；审稿记录在 07_thesis/_night_review/P2–P4（本地）
- 2026-12-25（作者意见）：成片只缺 MuJoCo 中的表现，其余不动。出 v1.6：选片规则先写后看（[规则](07_thesis/media/mujoco/SELECTION_RULE.md)），新增三段的类与模型同对应的 Isaac Lab 段。[分段表](07_thesis/media/isaac/showcase/CLIPS.md)
- 2026-12-24 夜：代码包 README 如实写明注释与运行记录中的 `coordinator`、`agent` 等是使用人工智能编程工具时的分工称呼；人工智能工具使用声明的登记范围应包括代码开发，由作者与指导教师确定。
- 2026-12-24：因原数据盘要更换，服务器工作区整体拷贝到新位置，旧位置保留，是否删除由作者决定。换盘后用符号链接或私有挂载视图方式使用。[迁移报告](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md)

## 4. 下一步

1. 作者在 `08_final_delivery/01_thesis/` 的待填 docx 副本上填写个人信息页并导出 PDF；在答辩用机上试放 PPT 内嵌视频。
2. 作者办理 [MY_TODO.CN.md](MY_TODO.CN.md)。
3. 推送须由作者提出（讲稿与 pptx 备注的公开范围作者已于 12-24 决定为全部公开）。
4. 服务器换盘后建立链接并做一次冒烟检查。
5. 仓库后续清理等作者决定。

## 5. 需要作者本人处理的事项

逐项清单只在 [MY_TODO.CN.md](MY_TODO.CN.md)：

- 尽早：AI 工具使用声明与导师沟通、仓库敏感内容检查、是否转私有。
- 论文：封面、声明、致谢与 PDF 导出，参考文献核对，题目对应与未做实机原因的确认。
- 答辩：封面信息、视频试放、秒表试讲、熟悉备答材料、确认题库中的事实。
- 代码与公开：模型资产与敏感字样复查、提交形式、公开范围。
- 服务器：换盘后告知；旧位置是否删除。
