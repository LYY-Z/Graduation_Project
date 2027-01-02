# 当前状态与交接

**更新：2027-01-02。** 各类资料在哪里见[总导览](DOCS_INDEX.CN.md)，长期目标见[研究目标与标准](04_research/00_goals_and_standards.CN.md)。本页只留现状与仍有效的决定；决策与逐版记录全文见归档：[至 2027-01-02](99_archive/status_history/STATUS_until_2027-01-02.CN.md)、[至 12-25](99_archive/status_history/STATUS_until_2026-12-25.CN.md)、[至 12-22](99_archive/status_history/STATUS_until_2026-12-22.CN.md)。

术语（括号内为旧称）：共享网络（四腿共用）、对称网络（左右对称整机）、整机网络、统一输入对称网络（公平对照）。

## 1. 当前阶段

**全部成果已定稿（2027-01-02）。** 训练、评测、论文、答辩 PPT 与讲稿、视频、代码包和过程记录均已完成，剩余事项须由作者本人办理（第 4 节）。最终读数为 [`readout_2026-12-23d`](05_experiments/final_results/readout_2026-12-23d/H_summary.md)。

主要结论（第 10000 次迭代，仿真平地，主要实验中失效标志直接给定；对外数字以[结果摘要](08_final_delivery/06_results/结果摘要.md)为准）：

- 失效 2、3 个电机时，共享网络的行驶成功率比对称网络高 0.079、0.100（开发集），0.080、0.130（测试集），0.068、0.090（MuJoCo），种子间配对在开发集和测试集上全部为正。
- 训练效率：对称网络约需 3.4–3.9 倍的迭代次数才能达到共享网络第 5000 次迭代的水平；训练至 23500 次迭代时两者相近。
- 统一输入路径与探索噪声后，共享网络仍高 0.040、0.051；取消前后换位后下降 0.048、0.064。
- 逐类（开发集 357 类）：共享网络有 296 类高于对称网络。

按事先规则的内部判读（对外口径见论文）：H1 主对比、H6 测试集为“更高”；H2 长训练、H4 统一输入−对称为“读不出差别”；H3 共享−统一输入、H5 前后换位为“未定”。依据见[结果记录](05_experiments/final_results/RESULTS_DIGEST.CN.md)。

## 2. 各工作线

| 工作线 | 状态 | 位置 |
|---|---|---|
| 最终交付物 | 全部定稿产物的副本集中存放 | [08_final_delivery](08_final_delivery/README.md) |
| 训练、评测与读数 | 完成（12-23）；H1、H2 做过独立重算，其余表未做 | [收尾方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)、[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)、[读数目录说明](05_experiments/final_results/README.md) |
| 论文 | **定稿**，53 页，正文 45 页，参考文献 53 条。在 v5u 基础上，作者 12-31 填写个人信息并小改，2027-01-01 再改 11 处文字、写入致谢、按 Word 与 WPS 调整排版。现行稿以交付目录的 Word 为准，Markdown 分章草稿未同步。只剩签名与工具使用声明 | [交付文件](08_final_delivery/01_thesis/)、[改动清单](07_thesis/thesis_edits_2027-01-01.CN.md)、[早前变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md) |
| 答辩 PPT 与讲稿 | **定稿为第 28 版**（作者 2027-01-02 确认），17 页正式页加 2 页备查页；讲稿一份，去标点约 2530 字，已写入备注。视频未做放映测试，讲稿未掐表 | [交付文件](08_final_delivery/02_defense/)、[版本说明](07_thesis/defense/README.md)、[近期旧版](07_thesis/defense/history/README.md) |
| 答辩备答材料 | 必练 15 题、题库 120 题、关键数字、流程指南等；2027-01-02 页码与时间安排改为对应第 28 版 | [阅读顺序](08_final_delivery/03_defense_prep/README.md)（源目录 `07_thesis/defense/prep/` 只在本地） |
| 论文学习文档 | 7 篇，把论文各部分讲一遍并附答辩说法，逐项对照论文、代码和结果核对 | [thesis_study](02_learning/thesis_study/README.md) |
| 视频与图片 | 展示成片 v1.6（2 分 55 秒）；失效 2、3、4 个电机的三网络对比短片，Isaac Lab 与 MuJoCo 各有一套 | [说明](07_thesis/media/README.md) |
| 代码包 | MIT 许可证与第三方声明齐全，自检 308 个文件 0 问题；说明文档的用语已按收尾盘点 D1、D2 核对订正；未用包内代码重新训练或评测 | [说明](03_code/go2w_fault_rl/README.md)、[第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md) |
| 科研手册与研究纪实 | 2027-01-02 补写到定稿阶段：纪实新增 Part K 与错误账 B.S10（未另请人审核），手册更新到第 13 版 | [手册](02_learning/research_handbook.CN.md)、[纪实](02_learning/research_chronicle_detailed.CN.md) |
| 收尾盘点 | 12-26 完成，共 84 条：AI 可做 51、需作者决定 20、须作者本人 13。文档类条目已处理；需作者决定和办理的已列入 [MY_TODO](MY_TODO.CN.md) | `07_thesis/_night_review/P6_closing_audit.md`（本地，不入库） |
| 服务器迁移 | 工作区已拷贝到新位置，核对与重跑结果一致；旧位置未删除；旧盘是否已更换待作者确认 | [迁移报告](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md) |
| 仓库整理 | 完成（2027-01-02）：早期版本、第三方源码快照、重复文献与中间产物已清理，总导览已更新 | [总导览](DOCS_INDEX.CN.md)、[整理方案](REPO_CLEANUP_PLAN.CN.md) |

## 3. 仍然有效的关键决定

原因与证据见归档中同日期的条目。新决定写在最前。

| 日期 | 决定 |
|---|---|
| 2027-01-02 | （作者）没用的内容全部清理：第三方源码快照、重复文献、旧备份脚本和作废的中间产物已删，入库过的可从标签 `archive-all-versions-2027-01-02` 找回；实验数据、权重、审稿与过程记录保留。[整理方案](REPO_CLEANUP_PLAN.CN.md) |
| 2027-01-02 | （作者）文献 PDF 入库：`01_papers/gap_multifault/` 的 96 篇 arXiv 预印本与开放获取论文已提交；15 篇出版社版本或来源未核实的只留本机，名单见 `.gitignore` |
| 2027-01-02 | （作者）没有做实机实验的原因：时间不够，实机实验比较复杂，而且可能损坏机器人。已写入备答材料与讲稿文末追问表 |
| 2027-01-02 | （作者）`02_defense/优秀PPT参考/`、`02_defense/其他agent_PPT/`、`01_thesis/致谢参考/` 保留在仓库，不移除 |
| 2027-01-02 | （作者）早期版本可以删除，只留近期。清理前的完整状态存于 Git 标签 `archive-all-versions-2027-01-02`；实验数据、读数、审稿与设计记录未删 |
| 2027-01-02 | （作者）答辩 PPT 与讲稿第 28 版定稿，不再修改。第 12 至 27 版的逐版经过见[存档](99_archive/status_history/STATUS_until_2027-01-02.CN.md) |
| 2027-01-01 | （作者）答辩共 10 分钟，讲 7 分钟左右，留约 2 分钟提问 |
| 2027-01-01 | （作者）致谢与正文措辞先给候选，选定后才改文件；其余日常改动检查后直接提交推送 |
| 12-28 | 作者确认答辩 PPT 第 20 版定稿，取代第 10、11 版作为交付版本；讲稿改为完整、精简、5 分钟三份，按学院给的时长选用。[设计说明](07_thesis/defense/history/DESIGN_v20.md) |
| 12-27 | （作者）第 10 版与第 11 版（缩减版）两版都保留、都入库，选用哪一版尚未决定。第 10 版仍觉得内容多时，保留原版、另出缩减版供对比；正式页的每一页都要认真讲，系统总体框架页保留。[设计说明末节](07_thesis/defense/history/DESIGN_v10.md) |
| 12-27 | 第 10 版的奖励函数与训练设置页移到致谢页之后作备查页（不讲，老师问到时翻到），正式页 15 页，之后各页页号前移。[设计说明末节](07_thesis/defense/history/DESIGN_v10.md) |
| 12-26 | 答辩 PPT 改用第 10 版并设为定版（16 页正式页，没有备用页；页序与定版状态后由 12-27 两条更新），取代第 9 版。原因（作者意见）：仍偏密、字多、有点乱，灰色小字不必上页面；研究方法部分逻辑和内容不足，备用页内容更有价值；总结页字多，毕业设计不写后续研究方向；检测部分已经做了，不应再写成待做。[设计说明](07_thesis/defense/history/DESIGN_v10.md) |
| 12-26 | 答辩 PPT 改用第 9 版并设为定版（13 页正式页、3 页备用页），取代第 8 版（后由第 10 版取代）。原因：作者认为第 8 版过于简单，学术性、正式程度和严谨性不足，要求与第 7 版融合取中；第 9 版以第 7 版的结构与信息量为底，采用第 8 版的规范标题、措辞与数据口径，同一独立评审人按同一标准评分为 85（第 8 版 79，第 7 版 77）。[设计方案与修订要点](07_thesis/defense/history/DESIGN_v9.md)；评审报告 `P18_deck_v9_review.md`、`P19_speech_v9_listen_review.md` 在 `07_thesis/_night_review/`（本地，不入库） |
| 12-26 | （作者）含姓名、导师、学院、校徽等个人信息的文件可以进入公开仓库；密码、令牌等凭据仍不得入库 |
| 12-26 | 答辩 PPT 改为第 8 版（14 页正式页、3 页备用页），取代第 6 版（后由第 9、10 版取代）。原因：讲稿先行、每页一句结论、五分钟内讲完。[设计方案与修订记录](07_thesis/defense/history/DESIGN_v8.md) |
| 12-26 | 答辩 PPT 出第 6 版（后由第 8、9、10 版取代）。原因：作者否定第 5.1 版（内容空、版式单调）；第 6 版按作者提供的优秀参考稿重新设计，先做样张再铺开。[设计方案](07_thesis/defense/history/DESIGN_v6.md) |
| 12-26 | 另有一份 15 页主讲、6 页隐藏备答的外来答辩稿，由作者放入 `08_final_delivery/02_defense/其他agent_PPT/`，只作参考，不是定版。归档中“仅在本地”的说法不再成立 |
| 12-25 | 论文按毕业论文规范写，不按期刊论文的体例；定稿为 v5u。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md) |
| 12-25 | 展示成片只补 MuJoCo 中的表现，其余不动，定为 v1.6。[选片规则](07_thesis/media/mujoco/SELECTION_RULE.md) |
| 12-24 | （作者）论文、PPT、视频以主结果为主线，只保留属实且必要的部分；局限集中在论文 6.2 节；其余数据原样保留在结果目录，答辩时如实回答 |
| 12-24 | （作者）代码包可以公开，许可证为 MIT。[第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md) |
| 12-24 | 按评测结果挑选的示例回合，放映时标明“示例回合”。[选片说明](07_thesis/media/SELECTION_RULE_examples_v2.md) |
| 12-24 | 代码包如实写明使用人工智能编程工具的情况；使用声明的登记范围应包括代码开发，由作者与指导教师确定 |
| 12-23 | 统一输入对照只报数值与方向，不对余下差距的来源作归因；效果归于“所设计的共享网络”，不归于“参数共享”本身。[H 总表](05_experiments/final_results/readout_2026-12-23d/H_summary.md) |
| 12-22 | 不写“共享网络最优”。[结果记录](05_experiments/final_results/RESULTS_DIGEST.CN.md) |
| 12-22 | 代码提交包只整理、不重构。[代码包说明](03_code/go2w_fault_rl/README.md) |
| 12-22 | 冻结记录、审稿意见和被论文引用的证据文件原地保留，不移动。[整理方案](REPO_CLEANUP_PLAN.CN.md) |
| 12-21 | 收尾方案 v3.1 的判读规则冻结；论文与冻结方案不一致时以冻结方案为准；看过数据后的改动须在论文中写明。[方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md) |
| 12-21 | 无故障行驶未学会的训练记为无效，不进比较；整机网络以种子 1、2、4 进主对比。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md) |
| 12-19 | 论文不主张对未见失效组合的泛化（试探结果为 NO-GO）；按不做实机实验写，列为局限。[试探方案](04_research/method_design/probe_unseen_combos_2026-12-18.CN.md) |
| 12-07 | 主线为多个电机同时失效。[查新](04_research/novelty/multifault_prior_art_2026-12-07.CN.md) |
| 11-26、11-24 | 以 GRAM 为基础代码；实验平台只做 Go2-W。[复现记录](05_experiments/gram_reproduction.CN.md) |

## 4. 下一步

1. **作者**：按 [MY_TODO.CN.md](MY_TODO.CN.md) 办理，最先处理人工智能工具使用声明，以及学校的提交清单与答辩安排。
2. **AI**：没有待做的固定任务。作者试讲后如需压缩讲稿，或学院要求改动论文格式时再处理；换版后同步 pptx、PDF、备注、备答页码和校验清单。
3. 日常改动检查后直接提交推送；推送前检查暂存内容中没有密码、令牌等凭据。强制推送、改写历史和删除远端内容须先征得作者同意。
