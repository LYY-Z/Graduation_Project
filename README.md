# 轮足机器人学习运动控制：毕业设计工作区

所有文档在哪里 → [DOCS_INDEX.CN.md](DOCS_INDEX.CN.md)

面向 Unitree Go2-W 轮足机器人，研究学习驱动的运动控制。路线：基础论文复现 → 改进创新 → 对比与消融 → 实机验证 → 论文。

## 当前阶段

| 项目 | 状态 |
|---|---|
| 基础论文 | **GRAM**（IEEE RA-L 2026，鲁棒适应模块），表 III 已复现 |
| 主线（2026-12-04 起） | Go2-W 轮足冗余容错；分组门控已退出主线（历史） |
| 正在做 | 先测能力地图（原生 Go2-W 与 GRAM 在各类扰动下的全能力）、找 gap，再选方法；综述演化树并行找切入点；尚未选定方法，实机暂缓 |
| 详细状态与决策记录 | [STATUS.CN.md](STATUS.CN.md)（接手先读） |

## 我想找……去哪里

| 我想…… | 去这里 |
|---|---|
| 看当前进度、做过哪些决定 | [STATUS.CN.md](STATUS.CN.md) |
| 看给老师的最新进度汇报 | [06_reports/topic_selection/proposal_brief.CN.md](06_reports/topic_selection/proposal_brief.CN.md)（11-26 选题调研汇报见 [report.CN.md](06_reports/topic_selection/report.CN.md)，历史） |
| 看能力地图和 gap | [05_experiments/capability_map.CN.md](05_experiments/capability_map.CN.md) |
| 看轮足冗余容错实验数据 | [05_experiments/wheel_leg_redundancy.CN.md](05_experiments/wheel_leg_redundancy.CN.md) |
| 看综述树和创新点候选 | [04_research/survey_tree/03_final_tree.CN.md](04_research/survey_tree/03_final_tree.CN.md) |
| 自己打开仿真手动测试 | [02_learning/platform/visual_sim_guide.CN.md](02_learning/platform/visual_sim_guide.CN.md) |
| 系统学习（自学课程） | [02_learning/course/00_overview.CN.md](02_learning/course/00_overview.CN.md) |
| 系统学习 GRAM（论文 + 代码） | [02_learning/gram/README.md](02_learning/gram/README.md) |
| 准备和老师讨论 GRAM | [02_learning/gram/06_teacher_qa.CN.md](02_learning/gram/06_teacher_qa.CN.md) |
| 看 GRAM 复现进度和参数核对 | [05_experiments/gram_reproduction.CN.md](05_experiments/gram_reproduction.CN.md) |
| 学怎么登录和使用服务器 | [02_learning/platform/server_guide.CN.md](02_learning/platform/server_guide.CN.md) |
| 看服务器硬件和已有环境 | [05_experiments/server/inventory.CN.md](05_experiments/server/inventory.CN.md) |
| 看 Go2-W 硬件、接口 | [02_learning/platform/README.md](02_learning/platform/README.md) |
| 看论文 PDF 原文 | [01_papers/README.md](01_papers/README.md) |
| 看调研过的论文、筛选和查重记录 | [04_research/README.md](04_research/README.md) |
| 看为什么选 GRAM（11 月选题决策，历史） | [04_research/decision_memo.CN.md](04_research/decision_memo.CN.md) |
| 回答"学习控制比传统控制好在哪" | [04_research/learning_vs_model_based.CN.md](04_research/learning_vs_model_based.CN.md) |
| 看实机实验需要的条件（吊架、场地） | [05_experiments/lab_requirements.CN.md](05_experiments/lab_requirements.CN.md) |
| 找旧材料 | [99_archive/README.md](99_archive/README.md) |

## 目录结构

```text
README.md          本页：总导航
STATUS.CN.md       当前状态、决定、下一步、决策日志
AGENTS.md          协作规则
01_papers/         论文原文 PDF、补充材料、视频（只放原始资料，不改动；survey_tree/ 放综述树补下载的文献）
02_learning/       学习讲解：论文精读、代码逐行讲解、平台与服务器使用
  ├─ gram/           ★ 当前主线：GRAM 学习手册（论文、实验、代码、问答、复现）
  ├─ course/         自学课程：仿真器到 GRAM 到评估（从 00_overview 开始）
  ├─ platform/       Go2-W 硬件、接口、服务器入门、VNC、可视化仿真指南
  └─ locoformer/ diffusion_policy/ flair/   历史学习资料（已不在主线）
03_code/           本地保存的代码（GRAM 代码在服务器上，不在这里）
04_research/       调研：综述演化树（survey_tree，当前）、查重、证据卡、11 月选题材料（历史）
05_experiments/    实验记录：能力地图、轮足冗余、GRAM 复现、服务器、实机条件
06_reports/        汇报材料：最新进度汇报（当前）与历史汇报 PPT、讲稿
99_archive/        历史归档压缩包与整理记录
```

## 文件命名约定

| 约定 | 含义 |
|---|---|
| `*.CN.md` / `*.EN.md` | 中文 / 英文正文 |
| 文件名、目录名 | 用英文；正文以中文为主 |
| `README.md` | 每个目录的索引页，说明本目录放什么、从哪里开始看 |
| 同一主题 | 只维护一份当前主文档，不另建"最终版""最新版"副本 |

## 安全提醒

不提交密码、密钥、`.env`、环境目录、缓存和大型权重；服务器密码只在连接时临时提供，不写入任何文件。
