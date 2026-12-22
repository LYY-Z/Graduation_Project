# 当前状态与交接

**2026-12-22 重写。** 此前全文见归档：[STATUS](99_archive/status_history/STATUS_until_2026-12-22.CN.md)、[待办清单](99_archive/status_history/MY_TODO_until_2026-12-22.CN.md)。

文档索引见 [DOCS_INDEX.CN.md](DOCS_INDEX.CN.md)，长期目标见[研究目标与标准](04_research/00_goals_and_standards.CN.md)。

## 1. 当前阶段

毕业论文收尾：主对比已解封判定，剩余实验跑完后补读；同时改论文第 5 版、做答辩材料和代码提交包、整理仓库。

主结论（第 10000 次迭代，开发集，仿真平地，失效位置已知）：失效 2 个、3 个电机时，四腿共用网络的行驶成功率比左右对称整机网络高 0.079、0.100；训练到第 23499 次迭代时读不出差别。数字与限定以[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)为准。

## 2. 各工作线

| 工作线 | 状态 | 位置 |
|---|---|---|
| 训练与评测 | 进行中：公平对照、消融、敏感性部分条件、测试集；改变抽样比例等诊断项待数据 | [收尾方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)、[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md) |
| 读数 | H1（主对比）、H2（长训练）已判定；H3–H6 待数据 | [结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md) |
| 换仿真器（MuJoCo） | 无故障门槛 11 个模型通过；带失效的正式评测在服务器运行，结果未读 | [方案](05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md) |
| 论文 | 第 5 版改写与填数中 | [第 5 版源稿](07_thesis/thesis_draft/v5_staging/)、[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md) |
| 答辩 PPT 与讲稿 | 第 1 版（24 页）；数字取自较早一次读数目录，定稿前按最新读数重建 | [构建说明](07_thesis/defense/BUILD_NOTES.md) |
| 视频与图片 | Isaac 仿真录像已建立：答辩主视频（失效 3 个电机三联）、4 段备用视频、3 张静帧、逐步数据；种子 1 素材库；独立展示视频（1920×1080，186 s）及其分段、论文关键帧素材；已有 MuJoCo 无故障行走视频 | [media 说明](07_thesis/media/README.md)、[选片规则](07_thesis/media/SELECTION_RULE.md)、[MuJoCo](05_experiments/sim2sim_mujoco_2026-12-22/media/) |
| 代码包 | 第一版（只整理、不重构）；运行验证未做，本人代码许可证未定 | [说明](03_code/go2w_fault_rl/README.md) |
| 仓库整理 | 阶段 0（忽略规则）已写入；阶段 1（文档入口）本次完成；其余阶段未执行 | [整理方案](REPO_CLEANUP_PLAN.CN.md) |

## 3. 仍然有效的关键决定

研究范围与对象

- 2026-11-24：实验平台只做 Go2-W，不再要求 UR7e。[研究目标与标准](04_research/00_goals_and_standards.CN.md)
- 2026-11-26：以 GRAM 为基础代码，先复现再改。[复现记录](05_experiments/gram_reproduction.CN.md)
- 2026-12-07：主线定为多个电机同时失效。[查新](04_research/novelty/multifault_prior_art_2026-12-07.CN.md)
- 2026-12-19：未见故障组合试探判为 NO-GO，论文不主张组合泛化。[试探方案](04_research/method_design/probe_unseen_combos_2026-12-18.CN.md)
- 2026-12-19：论文按不做实机实验写，列为局限；原因措辞待作者确认。[论文待办](07_thesis/thesis_draft/v5_staging/TODO_FOR_AUTHOR.md)

判读规则（收尾实验）

- 2026-12-21：收尾方案 v3.1 经两轮审稿后冻结判读规则，看过数据后的改动须在论文中写明。[方案](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：论文主线收窄为评测方法、受控对比和如实写局限。[方案 4.8](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：增加证据用新种子，不用同种子重跑。[方案第 3 节](04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md)
- 2026-12-21：无故障行驶没学会的运行记为无效，不进比较，附录如实列出；每臂最多按固定规则替补。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-21：低指令档"摔得更多"是分析口径造成的假象，主指标不改。[重算结果](05_experiments/capability_map/closing_reanalysis_2026-12-21/RESULTS.CN.md)
- 2026-12-22：测试集只做一次独立确认，写定主对比措辞后才放行。[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)
- 2026-12-22：方案文字的 8 处歧义按字面或更保守的读法裁定。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：整机网络替补种子仍无效，以种子 1、2、4 进入主对比，不再补跑。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：论文与冻结方案的判定规则不一致时，以冻结方案为准。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：增加换仿真器验证，判读规则在运行前冻结，以服务器一轮结果为准。[方案](05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md)

写作与交付

- 2026-12-22：作者确认按毕业论文规范写，结果如实写、不改主指标与数据集、不删结果。[冻结记录](04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md)
- 2026-12-22：论文第 5 版要求专业、精简、不设附录。[变更记录](07_thesis/thesis_draft/v5_staging/CHANGELOG_v5.md)
- 2026-12-22：文献组件方法在第 23499 次迭代高于四腿共用网络，正文如实列出、不进摘要，不写"四腿共用最优"。[结果摘要](05_experiments/final_results/RESULTS_DIGEST.CN.md)
- 2026-12-22：代码提交包只整理、不重构，核心代码与实际运行版本一致。[代码包说明](03_code/go2w_fault_rl/README.md)
- 2026-12-22：冻结记录、审稿意见和被论文引用的证据文件原地保留，不移动。[整理方案](REPO_CLEANUP_PLAN.CN.md)
- 2026-12-22：答辩视频的选片规则先写成文件定稿（20:30），之后才选回合和渲染；录像用"评测重跑记录轨迹、再回放渲染"的办法，评测代码树不改动；三种网络逐机器人配对已核对。[选片规则](07_thesis/media/SELECTION_RULE.md)、[media 说明](07_thesis/media/README.md)

## 4. 下一步

1. 等剩余训练和评测完成，用同一脚本补读 H3–H6 与其余表。
2. 写定主对比措辞后放行测试集评测。
3. 读换仿真器结果，按冻结规则判定。
4. 论文第 5 版填数、压缩、审稿；清掉剩余占位符。
5. 答辩 PPT 按最新读数重建；整理视频与图片。
6. 代码包运行验证；按整理方案继续后续阶段。

## 5. 需要作者本人处理的事项

与 [MY_TODO.CN.md](MY_TODO.CN.md) 是同一份清单；细节见[论文待办](07_thesis/thesis_draft/v5_staging/TODO_FOR_AUTHOR.md)和[整理方案第 6 节](REPO_CLEANUP_PLAN.CN.md)。

尽早处理

1. 按整理方案第 1.4 节检查仓库里的敏感内容；若有仍有效的口令，先更换。
2. 决定仓库是否转为私有（方案推荐：旧仓库转私有，另建干净的公开仓库）。

论文提交前

3. 封面信息。
4. 诚信声明手签。
5. 人工智能工具使用声明，并事先与导师确认使用边界。
6. 致谢正文。
7. 用校园网检索知网、万方、IEEE Xplore，记录检索式、日期和命中数，补中文文献。
8. 参考文献核对：网页访问日期、书籍页码、几条文献的正式出版状态与题名、一篇原文的故障个数。
9. 决定参考文献的删留。
10. 确认未做实机实验的原因措辞。
11. 与导师确认题目中"自适应""实现"与论文内容的对应（失效位置已知、无实机）。

代码与公开

12. 选定本人代码的许可证；核对机器人模型资产能否公开。
13. 确认学校对代码提交的形式、是否附权重、能否公开。
14. 决定论文 PDF、第三方代码快照、早期项目、含个人信息的文件是否移出公开版本，以及历史记录里的服务器信息是否可接受。
