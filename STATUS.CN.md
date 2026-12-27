# 当前状态与交接

**更新：2026-12-26。** 文档索引见 [DOCS_INDEX.CN.md](DOCS_INDEX.CN.md)，长期目标见[研究目标与标准](04_research/00_goals_and_standards.CN.md)。本页只留现状与仍有效的决定；决策原文全文见归档：[至 12-25](99_archive/status_history/STATUS_until_2026-12-25.CN.md)、[至 12-22](99_archive/status_history/STATUS_until_2026-12-22.CN.md)。

术语（括号内为旧称）：共享网络（四腿共用）、对称网络（左右对称整机）、整机网络、统一输入对称网络（公平对照）。

## 1. 当前阶段

收尾。训练、评测、论文、答辩 PPT、视频和代码包均已完成，剩余事项以作者本人办理为主（第 4 节）。最终读数为 [`readout_2026-12-23d`](05_experiments/final_results/readout_2026-12-23d/H_summary.md)。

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
| 论文 | 定稿 v5u：52 页，正文 44 页，参考文献 53 条（中文 7 条）；经多轮独立审查并逐页复看；只剩作者填写封面、声明与致谢 | [待填稿与步骤](08_final_delivery/01_thesis/填写与导出步骤.md)、[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)、[作者清单](07_thesis/thesis_draft/v5_staging/TODO_FOR_AUTHOR.md) |
| 答辩 PPT 与讲稿 | 第 10 版为定版（12-26）：16 页正式页，没有备用页；第 11 页嵌两段对比视频，第 13 页嵌一段 MuJoCo 视频，均设为进页自动播放、循环，**未经放映验证**；封面日期为 2027 年 5 月；讲稿约 910 字，按每秒 3.8 个字约 4 分 45 秒（未经掐表），已写入演讲者备注；第 6 至 9 版为历史版本；第 10 版尚未提交推送 | [目录说明](07_thesis/defense/README.md)、[设计说明](07_thesis/defense/DESIGN_v10.md)、[讲稿](07_thesis/defense/讲稿_v10.md) |
| 答辩备答材料 | 必练 15 题、问答题库、关键数字、流程指南等内容完成，页码与问答已对齐 PPT 第 10 版（题库 120 题） | `07_thesis/defense/prep/`（本地），副本在 `08_final_delivery/03_defense_prep/` |
| 视频与图片 | 展示成片 v1.6（2 分 55 秒）；失效 2、3、4 个电机的三网络对比短片，Isaac Lab 与 MuJoCo 各有一套 | [说明](07_thesis/media/README.md) |
| 代码包 | MIT 许可证与第三方声明齐全，自检 308 个文件 0 问题；说明文档的用语已按收尾盘点 D1、D2 核对订正；未用包内代码重新训练或评测 | [说明](03_code/go2w_fault_rl/README.md)、[第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md) |
| 科研手册与研究纪实 | 均于 12-26 补写到收尾阶段；纪实已过独立审核并修改，手册经三轮陌生读者试用（67、77、80 分）并逐轮返修到第 8 版；12-26 又按答辩 PPT 的迭代经验更新到第 10 版（第 23 章），再按第 10 版答辩稿的修改意见更新到第 11 版 | [手册](02_learning/research_handbook.CN.md)、[纪实](02_learning/research_chronicle_detailed.CN.md) |
| 收尾盘点 | 12-26 完成，共 84 条：AI 可做 51、需作者决定 20、须作者本人 13。文档类条目已处理；需作者决定和办理的已列入 [MY_TODO](MY_TODO.CN.md) | `07_thesis/_night_review/P6_closing_audit.md`（本地，不入库） |
| 服务器迁移 | 工作区已拷贝到新位置，核对与重跑结果一致；旧位置未删除；旧盘是否已更换待作者确认 | [迁移报告](05_experiments/server_migration_2026-12-24/VERIFY_REPORT.CN.md) |
| 仓库整理 | 阶段 0、1 已做；后续清理等作者决定 | [整理方案](REPO_CLEANUP_PLAN.CN.md) |

## 3. 仍然有效的关键决定

原因与证据见归档中同日期的条目。新决定写在最前。

| 日期 | 决定 |
|---|---|
| 12-26 | 答辩 PPT 改用第 10 版并设为定版（16 页正式页，没有备用页），取代第 9 版。原因（作者意见）：仍偏密、字多、有点乱，灰色小字不必上页面；研究方法部分逻辑和内容不足，备用页内容更有价值；总结页字多，毕业设计不写后续研究方向；检测部分已经做了，不应再写成待做。[设计说明](07_thesis/defense/DESIGN_v10.md) |
| 12-26 | 答辩 PPT 改用第 9 版并设为定版（13 页正式页、3 页备用页），取代第 8 版（后由第 10 版取代）。原因：作者认为第 8 版过于简单，学术性、正式程度和严谨性不足，要求与第 7 版融合取中；第 9 版以第 7 版的结构与信息量为底，采用第 8 版的规范标题、措辞与数据口径，同一独立评审人按同一标准评分为 85（第 8 版 79，第 7 版 77）。[设计方案与修订要点](07_thesis/defense/DESIGN_v9.md)；评审报告 `P18_deck_v9_review.md`、`P19_speech_v9_listen_review.md` 在 `07_thesis/_night_review/`（本地，不入库） |
| 12-26 | （作者）含姓名、导师、学院、校徽等个人信息的文件可以进入公开仓库；密码、令牌等凭据仍不得入库 |
| 12-26 | 答辩 PPT 改为第 8 版（14 页正式页、3 页备用页），取代第 6 版（后由第 9、10 版取代）。原因：讲稿先行、每页一句结论、五分钟内讲完。[设计方案与修订记录](07_thesis/defense/DESIGN_v8.md) |
| 12-26 | 答辩 PPT 出第 6 版（后由第 8、9、10 版取代）。原因：作者否定第 5.1 版（内容空、版式单调）；第 6 版按作者提供的优秀参考稿重新设计，先做样张再铺开。[设计方案](07_thesis/defense/DESIGN_v6.md) |
| 12-26 | 另有一份 15 页主讲、6 页隐藏备答的外来答辩稿，由作者放入 `08_final_delivery/02_defense/其他agent_PPT/`，只作参考，不是定版。归档中“仅在本地”的说法不再成立；该目录的去留见 [MY_TODO](MY_TODO.CN.md) 第 1 条 |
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

1. **作者**：按 [MY_TODO.CN.md](MY_TODO.CN.md) 办理。最先处理人工智能工具使用声明，以及学校的提交清单与答辩安排。
2. **AI**：第 10 版已于 12-26 按作者要求提交并推送，另打标签 `final-v10-2026-12-26`；标签 `final-2026-12-26` 仍指向第 9 版时的提交 `d93e363`。备答材料、入口文档、交付目录和校验清单 `MANIFEST.md` 已按第 10 版对齐（清单 338 个文件，复核 0 处不符）。此前已完成：实验记录脱敏整理（G1、G2）；公平对照与消融等 42 个权重已从服务器下载到本机不入库目录 `05_experiments/capability_map/closing_weights_2026-12-26/`，登记表 80 个权重本机齐全、校验值一致（I1）；答辩 PPT 第 6 版、第 8 版已推送（12-26，第 8 版提交 `089238e`），第 9 版及收尾修改已推送（12-26，提交 `834b045`）。
3. 提交与推送须由作者提出；推送前检查暂存内容中没有密码、令牌等凭据。
