# 仓库整理与代码整理方案

编写：2026-12-22。状态：**待主线程审核，未执行**。本轮只新建了本文件，没有移动、删除、修改任何现有文件，没有做会改变仓库的 git 操作，没有连接服务器。

统计时刻为 12-22 约 05:10（本机时间）。实验回传和论文写作仍在写盘，带"进行中"的目录数字会变。

## 0 结论

1. **不做大搬家，做三件事**：把最终交付物集中到新目录 `08_submission/`；新建干净的代码发布包 `03_code/go2w_fault_rl/`；把与课题无关或已被取代的内容移出主视线。
2. **证据链目录原地保留**：`04_research/method_design/`、`05_experiments/capability_map/`、`06_reports/` 中被论文引用的文件不移动。冻结记录与审稿意见不能改内容，其中写的是现有路径和行号；移动后引用会失效且无法修正。
3. **代码选"只整理、加薄入口"，不重构核心代码。** 训练和评测代码保持与服务器逐字节一致。
4. **有三件事不应等到收尾**：处理公开仓库里的敏感内容（第 1.4 节）；防止未跟踪的大文件和封存数据被误提交（阶段 0）；从服务器取回实际运行的代码（第 3.4 节）。

---

## 1 现状盘点

### 1.1 总量

| 项目 | 数值 | 说明 |
|---|---|---|
| 工作区（不含 `.git`） | 14,484 个文件，6.67 GB | |
| `.git` | 1.11 GB | 对象约 1.0 GB（松散约 0.50 GB，打包约 0.50 GB），LFS 0.10 GB |
| 已跟踪 | 10,053 个文件，当前版本解压后 1.63 GB | |
| 其中第三方代码快照 | 7,552 个文件（占 75%） | `references` 7,169、`diffusion_policy` 369、`locoformer` 14；另有本人早期项目 `diffusion_policy_ur7e` 768 |
| 未跟踪且未被忽略 | 2,100 余个文件 | 一次 `git add -A` 会全部加入 |
| 只存在于历史、当前版本已没有的对象 | 约 1.4 MB | 体积几乎都来自当前仍在的文件 |

### 1.2 逐目录

"被引用"指从同级其他目录以 Markdown 相对链接指入的次数，不含纯文本提及。

| 目录 | 文件数 | MB | 最近修改 | 已跟踪 | 被引用 | 判断 |
|---|---:|---:|---|---:|---:|---|
| `01_papers/` | 193 | 1,272 | 12-18 | 82 | 约 33 | 论文 PDF 公开分发有版权问题；另有 111 个 PDF 未跟踪 |
| ├ `gap_multifault/` | 120 | 645 | 12-18 | 9 | 1 | 未跟踪的 111 个都在这里 |
| ├ `survey_tree/` | 37 | 270 | 12-06 | 37 | – | 含一个 101 MB 的 LFS 文件 |
| ├ `exemplars/` | 12 | 127 | 12-07 | 12 | – | |
| ├ `locoformer/` | 3 | 112 | 11-24 | 3 | 4 | 含 87 MB 视频，路线已关闭 |
| ├ `research/` | 8 | 84 | 11-30 | 8 | 17 | GRAM、RMA 等，仍在用 |
| ├ `motor_papers/` | 7 | 24 | 12-10 | 7 | 4 | |
| └ `diffusion_policy/`、`flair/`、`manipulator_report/` | 5 | 11 | 11-24 | 5 | 6 | 已关闭的路线 |
| `02_learning/` | 42 | 2.2 | 12-21 | 41 | 45 | 课程、GRAM 手册、平台说明、科研手册；结构尚可 |
| `03_code/references/` | 7,169 | 341 | 11-25 | 7,169 | 4 | 8 个第三方仓库 |
| `03_code/diffusion_policy_ur7e/` | 768 | 29 | 11-25 | 768 | 50 | 本人早期项目，引用几乎都来自归档 |
| `03_code/diffusion_policy/`、`locoformer/` | 383 | 53 | 11-25 | 383 | 6 | 第三方；含 35 MB 数据文件 `enwik8.gz` |
| `03_code/gram_innov/` | 743 | 4.8 | 12-18 | 735 | 28 | **本课题代码，但只有补丁和脚本，不能运行** |
| `04_research/method_design/` | 28 | 1.0 | 12-22 | 28 | 14 | 方案、审稿、冻结登记；**进行中** |
| `04_research/novelty/` | 46 | 1.6 | 12-21 | 46 | 35 | 查新 25 份，加动机调研 21 份 |
| `04_research/survey_tree/` | 88 | 1.7 | 12-06 | 86 | 37 | 综述树与阅读卡 |
| `04_research/` 其余 | 32 | 0.4 | 12-07 | 32 | 约 31 | |
| `05_experiments/*.md` | 9 | 0.3 | 12-07 | 9 | 约 65 | 各阶段主记录 |
| `05_experiments/capability_map/` | 3,827 | 4,362 | 12-22 | 182 | 39 | 主记录 1.4 MB、12,397 行；**进行中** |
| ├ `p34_results_2026-12-18/` | 2,214 | 2,701 | 12-20 | 2 | – | 其中 2.2 GB 是主对比的逐回合数据 |
| ├ `g35_seed3_2026-12-21/` | 1,433 | 1,654 | 12-22 | **0** | – | **进行中**；自动备份持续写入 |
| └ `closing_reanalysis_2026-12-21/` | 40 | 1.1 | 12-21 | 40 | – | 可重跑的离线重算 |
| `05_experiments/sim2sim_mujoco_2026-12-22/` | 742 | 8.5 | 12-22 | 80 | – | **进行中**；自带 `.gitignore` |
| `06_reports/` | 40 | 7.8 | 12-21 | 39 | 约 36 | 三版组会材料、四份长报告 |
| `07_thesis/references/` | 54 | 325 | 12-12 | 54 | 1 | 有 29 个文件是同目录的重复副本 |
| `07_thesis/thesis_draft/` | 约 80 | 19 | 12-22 | 78 | 3 | **进行中** |
| `07_thesis/defense/` | 1 | – | 12-22 | 0 | – | **进行中**；`media/` 在统计时尚未建立 |
| `07_thesis/proposal/` | 5 | 0.1 | 12-12 | 4 | – | 含用户未提交的改动，**不碰** |
| `99_archive/` | 224 | 245 | 12-06 | 224 | 约 150 | 有索引；两个 zip 和 `records/` 占 222 MB |

没有空目录。

### 1.3 具体问题

**A 大文件**

| 文件 | MB | 状态 | 处理 |
|---|---:|---|---|
| `01_papers/survey_tree/` 的轮足机器人综述 | 101 | LFS | 移出版本库，本地保留 |
| `01_papers/locoformer/video.mp4` | 87 | 已跟踪 | 同上 |
| `99_archive/code.zip`、`history.zip` | 80、72 | 已跟踪 | 见 1.4；用户决定 |
| `99_archive/records/plan.json`、`inventory.before.json` | 37、32 | 已跟踪 | 11 月整理工具的输出，用户同意后移出 |
| `03_code/locoformer/data/enwik8.gz` | 35 | 已跟踪 | 随第三方快照移出 |
| 逐回合 `.npz` 共 1,730 个 | 3,708 | 仅 24 个小文件被跟踪 | 不入库；发布用精简抽取版 |
| 检查点 `.pt` 共 43 个 | 492 | 均未跟踪 | 不入库；用 Release 附件 |

**B 重复**（按 MD5 逐字节比较）：共 149 组，可省约 511 MB。主要三类：

- `07_thesis/references/03_proposal_4p_12refs/`（12 个）和 `04_proposal_6p_17refs/`（17 个）与 `01_published_version/` 逐个相同，合计 160 MB。除同目录 README 外没有引用。
- `01_papers/` 内部以及它与 `07_thesis/references/` 之间的同一论文多份副本，如 RJM 一篇有 4 份。
- `07_thesis/thesis_draft/figs/` 中 9 张旧图（`fig1_elements`、`fig2_networks`、`fig3_funnel`、`fig4_map`、`fig5_coverage`、`fig6_bars10000`、`fig7_longrun`、`fig8_probe_design`、`fig9_probe_result`）与 `06_reports/figs_2026-12-19/` 完全相同。`figs/README.md` 写明论文不引用。

**C 同一主题多份文档**

| 主题 | 现有文件 | 主文档 | 其余 |
|---|---|---|---|
| 研究总方案 | `master_plan_2026-12-11`、`master_plan_v3_2026-12-11`、`capability_map/method_improvement_plan_2026-12-11`（311 字节，只剩指向语） | 收尾方案 `thesis_closing_experiments_2026-12-21` | 原地留痕，在索引标"被取代" |
| 选题与动机 | `06_reports/` 三份长报告、`motivation_survey_2026-12-14/` 的 `synthesis_v1`–`v3` | 论文第 1、2 章 | 原地留痕 |
| 阶段结论 | `stage_report_2026-12-08`、`final_conclusion_2026-12-09`、`abandoned_items_2026-12-10` | 论文第 5、6 章 | 原地留痕 |
| 组会 PPT | 12-19、12-21、12-22（中英两版） | 答辩 PPT | 答辩定稿后归档 |
| 论文源稿 | `thesis_draft/ch*.md`（v3）、`v4_staging/`、`v4_filled*/`；docx v2、v3、v3b | 定稿后唯一一份 | 定稿后归档 |
| 论文格式与写作约定 | `FORMAT_SPEC.md`、`STYLE_NOTES.md` 在两处各一份 | `v4_staging/` 版 | 随旧稿归档 |
| 状态 | `STATUS.CN.md` 597 行、117 KB，混有大量逐时日志 | 重写为一页 | 全文归档 |

**D 应跟踪而未跟踪**（丢失后难以重建，优先级高）

- `g35_seed3_2026-12-21/a1_fair_control/`：公平对照网络的补丁、单元测试、部署核对。冻结方案引用的 `03_code/gram_innov/patches/c_raw30/` 在本机并不存在，这里是唯一的本机副本。
- 同目录的 `b4_patch/`、`evalq_scripts/` 和 `readout/*.py`：失效标志出错评测的补丁、评测队列、最终读数程序。
- `p34_results_2026-12-18/server_snapshot/` 中的 `scripts/cmap/ca_jobs_d1c.txt`（评测任务行）、`cm_models.txt`（模型登记）、`tmp/pp_args.txt`（训练参数），以及 `CHECKPOINT_MANIFEST.txt`。
- `sim2sim_mujoco_2026-12-22/server/` 下 4 个脚本，由该任务的执行者自行提交。

**E 已跟踪而不该跟踪**

- `03_code/gram_innov/` 下 48 个 `.bak*` 文件。
- `06_reports/`、`07_thesis/thesis_draft/` 中由脚本生成的 docx、pdf（定稿版除外）。
- `__pycache__` 没有被跟踪，只需清理本机。

**F 链接**：检查 1,601 个相对链接，108 个失效，其中 65 个在 `99_archive/`。归档以外的 43 个大多不是真错误：`v4_staging/` 的图由合稿脚本回退查找，`survey_tree/tools/` 的是生成模板。

### 1.4 敏感内容（只列位置）

扫描对象为文本文件和 Office 文件的内部文本。`02_learning/platform/vnc.md` 按要求没有打开，两个 zip 只看了文件名列表。PDF 与图片没有做文字识别。

| 类别 | 位置 | 建议 |
|---|---|---|
| **待用户处理** | `02_learning/platform/vnc.md` | 用户本人查看并处理 |
| **压缩包含连接记录** | `99_archive/history.zip`：文件名列表中有 3 份 VNC 连接说明，`99_archive/README.md` 也写明"含原始连接记录，公开前需审查"，但它自首次提交起就在公开仓库中 | 用户检查；若有有效口令，**先改口令**，再决定是否清历史 |
| **文件名含姓名** | `07_thesis/proposal/` 的开题报告 `.doc`：已跟踪 3 个，未跟踪 1 个 | 用户决定，本方案不动 |
| **正文含姓名** | `99_archive/06_reports/diffusion_policy/report.CN.pptx` 第 1 页；`99_archive/06_reports/locoformer/paper.CN.pptx` 第 1 页 | 用户同意后移出公开版本 |
| Office 作者栏非空 | `99_archive/06_reports/` 下 `diffusion_policy`、`flair`、`locoformer`、`research` 的 9 个 pptx | 核对后随上一条处理 |
| 论文封面 | `thesis_draft_v2.docx`、`v3.docx`、`v3b.docx` 与 `v2.pdf`：个人信息栏为"待填"，但含学校名称 | 填好个人信息的定稿**不得入库** |
| 本机用户名路径 | `04_research/exemplars/cards/`：`E_2025_liu_gruftc`:5、`E_2026_turrisi_moeft`:5、`E_2026_zhong_ftwbc`:5、`_BRIEF`:13；`04_research/novelty/verified_references_2026-12-09`:331；`04_research/survey_tree/cards/NC_2003_hespanha_switching`:5；`04_research/survey_tree/tools/`：`CARD_BRIEF`:6、`CARD_BRIEF_FULLTEXT_1206`:8、`CARD_BRIEF_NEIGHBOR`:9、`verify_quotes.py`:5；`05_experiments/capability_map.CN.md`:64 | 替换为占位符 |
| 同上，归档内 | `99_archive/02_learning/diffusion_policy/05_code_and_deployment/verification/` 的 4 个 txt；`99_archive/04_research/candidates/pace.md`:252；`99_archive/04_research/review_opus/pace_audit.CN.md`:15 | 同上 |
| 服务器账号名与数据路径 | **423 个已跟踪文件**，其中 `03_code/gram_innov/` 约 340 个 | 发布包用环境变量；历史脚本见第 6 节决定 3 |
| 内网地址 | `99_archive/02_learning/diffusion_policy/05_code_and_deployment/`：`02_hardware_and_observations`:24、`05_reading_and_operation`:60、`06_refactoring_and_verification`:68、`README`:92；`01_papers/manipulator_report/main.tex`:137、417 | 私有网段，风险低，替换为占位符 |
| 疑似误报 | `04_research/survey_tree/cards/N6_2026_liu_inwheelmotor`:95 | 人工看一眼 |
| 邮箱 | `99_archive/04_research/evidence/primary_review_records.json` 62 行；第三方代码中 1,894 个文件 | 前者疑为检索结果中的作者邮箱，需人工确认；后者随快照移出 |
| "密码 / token"字样 | 68 个自有文件 | 对非第三方文件另用"关键词后直接跟值"的规则扫描，`vnc.md` 以外没有命中。其余多为安全规则说明或神经网络中的 token |

`server_guide.CN.md` 第 55、81、486、569 行的连接命令用的是占位符，没有真实地址。

---

## 2 目标结构

### 2.1 目录树

```text
Graduation_Project/
├── README.md                 项目说明：是什么、结果、怎么跑、目录导览
├── STATUS.CN.md              一页：当前状态、待办、最近决定
├── DOCS_INDEX.CN.md          按用途索引，只列现行文档
├── AGENTS.md
├── 01_papers/                文献清单 + 本地 PDF（PDF 不入库）
├── 02_learning/              课程、GRAM 手册、平台说明、科研手册
├── 03_code/
│   ├── README.md
│   ├── THIRD_PARTY.md        第三方项目的来源、提交号、许可证
│   └── go2w_fault_rl/        ★ 代码发布包（第 3 节）
├── 04_research/              调研与方案（原地留痕）
│   ├── method_design/        冻结方案、审稿、登记
│   ├── novelty/  survey_tree/  exemplars/
├── 05_experiments/
│   ├── README.md             每个实验：目的、主记录、数据、对应论文章节
│   ├── final_results/        ★ 论文每张表图的最终数据（csv/json）
│   ├── capability_map/       主记录与各批次（原地留痕）
│   └── sim2sim_mujoco_2026-12-22/
├── 06_reports/               汇报材料
├── 07_thesis/
│   ├── thesis_draft/  defense/  media/  proposal/  references/
├── 08_submission/            ★ 最终交付物
│   ├── README.md             交付清单：文件、版本、MD5、来源
│   ├── thesis/  defense/  media/  code/
└── 99_archive/
    ├── README.md             归档索引
    ├── PATH_MAP.csv          旧路径 → 新路径
    └── 02_learning/  03_code/  04_research/  05_experiments/  06_reports/  07_thesis/
```

`08_submission/` 只放导出成品，不放源文件。`thesis/` 放不含个人信息的公开版 PDF，带封面的版本由用户在仓库外保存；`code/` 放发布包的版本号和下载位置，不再复制一份代码。

### 2.2 命名规则

- 目录和文件名用英文小写加下划线；中文文档以 `.CN.md` 结尾。
- 记录、方案、审稿带日期 `_YYYY-MM-DD`；主文档不带日期，不带 `final`、`v2`、`new`。
- 不提交 `.bak`、`_old`、`_tmp`，版本由 git 管理。
- 已有文件不为统一命名而改名，规则只约束新文件和本方案要移动的文件。

### 2.3 移动与归档对照表

"阶段"见第 5 节。

| 现路径 | 新路径 | 阶段 | 需同步修改 |
|---|---|---|---|
| `STATUS.CN.md` 的完整现有内容 | `99_archive/STATUS_log_2026-12.CN.md` | 1 | 新 STATUS 链接到归档。原文 97 个相对链接需加 `../` 前缀 |
| `MY_TODO.CN.md` | `99_archive/MY_TODO_2026-12-06.CN.md` | 1 | README、DOCS_INDEX、`course/00_overview` 等处的链接（共 2 个外部目录引用） |
| `03_code/diffusion_policy_ur7e/` | `99_archive/03_code/diffusion_policy_ur7e/` | 2 | 约 50 处链接，除 `01_papers/README.md` 1 处外都在 `99_archive/` |
| `03_code/gram_innov/` | `99_archive/03_code/gram_innov/` | 4 | 28 处链接；发布包验证通过后才移 |
| `06_reports/advisor_deck_2026-12-19/`、`_12-21/`、`_12-22/` | `99_archive/06_reports/` 同名目录 | 4 | 12-22 的 `build/` 整体移动，内部是相对路径。12-21 的 `FACT_TRACE.md`、`code_refs/` 被论文说明和冻结方案引用，写入 `PATH_MAP.csv` |
| `06_reports/topic_selection/`、`topic_discussion/` | `99_archive/06_reports/` | 2 | 13 处链接 |
| `07_thesis/thesis_draft/` 的 v3 源稿、审稿与报告、旧 docx | `99_archive/07_thesis/thesis_draft_history/` | 4 | 见 2.5 第 1–3 项 |
| `capability_map/QUEUE_STATUS_snapshot.txt`、`search_picks.md` | `99_archive/05_experiments/capability_map/` | 2 | 无引用 |

**明确不移动**：`04_research/method_design/`、`04_research/novelty/`、`capability_map/cause_analysis_2026-12-07.CN.md`、`capability_map/{p0,p34,closing_reanalysis,g35}*`、`sim2sim_mujoco_2026-12-22/`、`06_reports/` 根目录下的四份报告。`figs/SOURCES.md` 按文件名和行号引用其中多份，冻结登记按路径和 MD5 引用。

### 2.4 删除对照表

"移出版本库"指 `git rm --cached` 并加入忽略规则，本机文件保留；"删除"指从当前版本删除，git 历史仍可取回。

| 对象 | 动作 | 理由与证据 | 阶段 |
|---|---|---|---|
| `03_code/gram_innov/` 的 48 个 `.bak*` | 删除 | 同名现行文件都在；git 历史保留 | 2 |
| 本机各处 `__pycache__/`、`MUJOCO_LOG.TXT` | 删除（未跟踪） | 运行时生成；`sim2sim` 目录内的等评测结束 | 2 / 4 |
| `07_thesis/references/03_proposal_4p_12refs/`、`04_proposal_6p_17refs/` | 删除 | 29 个文件与 `01_published_version/` 的 MD5 逐个相同；README 已有编号对照表 | 2 |
| `thesis_draft/figs/` 的 9 张旧图 | 删除 | 与 `06_reports/figs_2026-12-19/` 逐字节相同，论文不引用。另一张旧图 `go2w_joint_map.png` 没有副本，移入归档 | 4 |
| `03_code/references/`、`diffusion_policy/`、`locoformer/` | 移出版本库 | 与课题结果无关；来源和提交号已在 `03_code/README.md` 与 `references/sources.json`；`FLAIR`、`TAM`、`metamorph` 的快照根目录没有许可证文件，不宜再分发 | 2 |
| `01_papers/**/*.pdf`、`07_thesis/references/**/*.pdf`、`locoformer/video.mp4` | 移出版本库 | 出版社版权；README 已有题录。先把清单补全为"题名、DOI 或链接、文件名、MD5" | 2，待用户同意 |
| `99_archive/history.zip`、`code.zip`、`records/plan.json`、`records/inventory.before.json` | 移出版本库 | 见 1.4 与 1.3 A；`history.zip` 有 7 处引用，改为"本地保存" | 2，待用户同意 |
| `thesis_draft_v2.*`、`v3.docx`、`v3b.docx` | 移出版本库 | 由脚本和各版源稿生成；含学校封面 | 4 |

`99_archive/02_learning/flair/`、`locoformer/` 中约 40 处链接指向第三方源码。移出版本库后本机仍可打开，在 GitHub 上会失效。归档正文不改，在 `THIRD_PARTY.md` 说明如何取回对应提交。

### 2.5 路径依赖清单

| # | 文件 | 依赖 | 移动时的改法 |
|---|---|---|---|
| 1 | `07_thesis/thesis_draft/build/build_thesis.py` | `ROOT` = 上级目录；`--src` 指定源稿；图按 `<src>/figs` → `ROOT/figs` → `--fig-dir` 查找；`refs`、`ack`、附录缺失时退回 `ROOT`；模板由 `THESIS_TEMPLATE` 给出，在仓库外 | `build/` 与 `figs/` 必须保持同级。归档 v3 源稿前，先把 `ack.md` 等公共文件放进定稿源稿目录，否则回退会失败 |
| 2 | `build/fill_results.py` | 固定读 `ROOT/v4_staging`、`ROOT/figs/fig_data.json`，调用 `ROOT/figs/make_ch345_figs.py`，默认写 `ROOT/v4_filled` | 数据填完前 `v4_staging` 不得改名；之后若改名，改第 25 行 `STG` |
| 3 | `figs/make_ch345_figs.py` | 只依赖同目录 `fig_data.json`；文件头注释写有数据出处路径 | 与 `fig_data.json` 一起移动 |
| 4 | `figs/SOURCES.md`、`figs/README.md` | 按路径**和行号**引用主记录、`probe_unseen_combos`、`p34_read_batch1/2.txt`、`06_reports` 两份报告 | 被引用文件不移动、不增删行 |
| 5 | `closing_reanalysis_2026-12-21/lib.py` 第 6 行 | **写死的本机绝对路径**，指向 `p34_results_2026-12-18/large_not_in_git/r18_evals_and_logs/results/ca` | 该目录不移动。发布包中的副本改为参数或环境变量 `RESULTS_DIR`，原件不改 |
| 6 | 同目录其余脚本 | 以当前目录为根，读写 `out/`、`figs/` | 只能整目录移动，在目录内运行 |
| 7 | `sim2sim_mujoco_2026-12-22/*.py`、`*.ps1` | 都以脚本所在目录为根；权重、日志、Python 由参数给出，位于仓库外；`run_eval.py` 把 `sim.py`、`policy.py`、`run_eval.py` 的 MD5 写进清单，续跑时核对 | 评测结束前不动；之后也不改这三个文件 |
| 8 | `sim2sim_mujoco_2026-12-22/check_prerun.py` | 参数需要 `g29_read.py`，现位于 `03_code/gram_innov/scripts/cmap/` | `gram_innov` 归档后改传新路径，脚本不改 |
| 9 | `sim2sim_mujoco_2026-12-22/server/*.sh` | 按部署目录的相对层级定位日志 | 不移动 |
| 10 | `g35_seed3_2026-12-21/` | 仓库外的自动备份持续写入；`readout/ro_lib.py` 用环境变量 `RO_ROOT`，默认是服务器路径；`preunseal_check.py` 调用同目录 `ro_test.py` | 备份停止前不移动、不改名 |
| 11 | `p34_results_2026-12-18/` | 第 5 项的数据源；服务器脚本 `notes.sh` 的说明文字也引用它 | 不移动 |
| 12 | `03_code/gram_innov/scripts/**` | 大量服务器绝对路径；`g29_read.py` 依赖当前目录下的 `scripts/cmap/ca_jobs_g1_template.txt`，**该文件本机没有** | 归档件不改；发布包使用环境变量 |
| 13 | `06_reports/advisor_deck_2026-12-22/build/build_deck.js` | 输出到上级目录，`require` 同目录文件 | 整目录移动 |
| 14 | `06_reports/figs_2026-12-19/`、`figs_2026-12-21/` 的 `make_figs.py` | 输出到自身目录；报告正文以相对路径引用这些图（14 处） | 不移动 |
| 15 | `04_research/survey_tree/tools/verify_quotes.py` | 写死仓库绝对路径和已失效的临时目录 | 已不可运行，只替换用户名，不修复 |
| 16 | `.git/info/exclude` | 只忽略 p34 的 `large_not_in_git/`，且只在本机有效 | 阶段 0 移入 `.gitignore` |

**换行符**：本机 `core.autocrlf=true`。冻结登记中 `thesis_closing_experiments_2026-12-21.CN.md`、`SIM2SIM_PLAN.md`、`analyze.py` 三个 MD5 在统计时与工作区和仓库内容都一致（`SIM2SIM_PLAN.md` 随后又有改动，核对时以冻结登记的最新条目为准）；但任何一次重新检出（包括 `git revert`、切换分支）都可能把它们写成 CRLF，导致 MD5 不符。因此阶段 0 必须先给这些文件加 `-text`。

---

## 3 代码发布包

### 3.1 现状差距

`03_code/gram_innov/` 是补丁和运行脚本的备份，不能据此还原最终代码：

- 用评测代码副本的 MD5 清单核对了 41 个 `.py`：9 个有一致的本机副本，30 个本机没有，`ca_eval.py` 和 `gram_actor_critic.py` 有副本但版本不同。
- 训练代码树是"某提交加未提交改动"，很多功能由 `patch_*.py` 就地插入，正式补丁只覆盖早期版本。
- `scripts/cmap/` 下 488 个文件绝大多数是一次性队列控制，运行不了也不需要提交。

### 3.2 目录设计

```text
03_code/go2w_fault_rl/
├── README.md                 环境、最小流程、入口表
├── LICENSE                   本人代码的许可证（用户选定）
├── THIRD_PARTY_NOTICES.md    GRAM、robot_lab、机器人模型等的出处与许可证原文
├── env/                      environment.yml、版本锁定、paths.example.env
├── upstream/
│   ├── UPSTREAM.md           GRAM release 1.2.1，提交 ea3f26c
│   ├── patches/              0001-compat … 0002-go2w … 0003-fault-training …
│   ├── new_files/            legshare.py、fault_family.py、clipfix.py、go2w_assets.py …
│   ├── apply.sh              克隆 → 打补丁 → 复制新文件 → 校验
│   └── TREE_MD5.txt          应得到的代码树校验值
├── configs/
│   ├── networks/             whole_body.env  mirror.env  leg_shared.env
│   │                         mirror_fair.env  unaligned.env  no_indicator.env
│   ├── train_args.txt        取自 pp_args.txt
│   └── eval/                 开发集、测试集、附加集的失效类清单与评测参数
├── scripts/                  六个入口（3.3）
├── analysis/                 读数与作图
├── sim2sim/                  取自实验目录的定稿版，保持 MD5
├── tests/                    保留的单元测试与一致性检查
├── docs/                     SWITCHES.md  GLOSSARY.md  RESULTS_MAP.md  VERIFICATION.md
└── data/                     README.md（检查点与逐回合数据的下载位置、MD5）
```

GRAM 代码以"补丁加新文件"呈现，不复制上游全文，改动范围一目了然。许可证方面，仓库记录 GRAM 为 BSD-3-Clause、robot_lab 为 Apache-2.0；本机没有这两份许可证原文，机器人 URDF 的许可证也未核实，**发布前必须取回原文核对**。

### 3.3 入口

| 用途 | 命令 | 底层 |
|---|---|---|
| 训练 | `scripts/train.sh <网络> <种子> [迭代次数]` | `run_wfam.sh` 的启动部分，去掉排队逻辑 |
| 评测 | `scripts/evaluate.sh <网络> <检查点> <dev\|test\|extra>` | `ca_eval.py` 及 9 个开发集分块 |
| 读数 | `python analysis/readout.py --results <目录>` | `readout/ro_*.py` |
| 作图 | `python analysis/plot_figures.py` | `make_ch345_figs.py` 与 `fig_data.json` |
| 换仿真器 | `scripts/sim2sim.sh <权重目录>` | `run_formal.py`、`analyze.py` |
| 录像 | `scripts/record_video.sh <网络> <失效组合>` | `ca_eval_vid.py`（Isaac）、`render.py`（MuJoCo，仅无失效） |

路径统一由 `env/paths.env` 给出：`GRAM_ROOT`、`ISAACLAB_PY`、`RESULTS_DIR`、`WEIGHTS_DIR`。入口在启动时打印全部生效的开关，并写入输出目录。

已记录的环境：Isaac Sim 5.1、Isaac Lab 2.3.2、PyTorch 2.7（cu128）、Python 3.11。换仿真器部分需要 `mujoco`、`numpy`、`imageio`、`imageio-ffmpeg`、`pillow`，准确版本随 3.4 节取回。

### 3.4 需要从服务器取回的文件

本轮不取。下表 `W` 为训练代码树 `code/gram_wfam`，`E` 为评测代码树 `code/gram_w`，都相对 `gram_innov/`。

| # | 内容 | 用途 |
|---|---|---|
| 1 | `W`、`E` 的 `source/` 下全部 `.py`（排除 `.bak*`、缓存），以及当前提交号、`git diff HEAD`、未跟踪文件列表 | 生成最终补丁 |
| 2 | 公平对照的副本树 `gram_wfam_c`、`gram_w_c`，失效标志评测的副本树 `gram_w_b4p` | 对应的 `.py` 与 MD5 |
| 3 | GRAM 上游在 `ea3f26c` 的原始代码与 `LICENSE`（也可直接从 GitHub 获取） | 补丁基准 |
| 4 | robot_lab 的版本号、`LICENSE`，`go2w_description` 的来源与许可证 | 许可证说明 |
| 5 | `scripts/run_wfam*.sh`、`scripts/cmap/` 中的 `ca_jobs_g1_template.txt`、`p1b_jobs.py`、`g29_read.py`、`p0_sets.py`、`cm_models.txt`，以及最终读数程序 | 评测与读数入口 |
| 6 | 环境导出：`conda list --explicit`、`pip freeze`，Isaac Lab 提交号，驱动与 CUDA 版本 | `env/` |
| 7 | 每个正式运行的 `params/env.yaml`、`params/agent.yaml` 和控制台日志开头的 `GRAM_*` 段 | 核对开关 |
| 8 | 主对比各有效种子 10000 次迭代的检查点及 MD5（每个约 12 MB） | Release 附件 |
| 9 | 主对比、消融、稳健性评测的精简抽取数据（`extract.py` 的输出） | 不用 GPU 重算主表 |
| 10 | 单元测试 `ut_*.py` 中与六种发布网络有关的部分 | `tests/` |

**取法**：在服务器上只读打包，生成 `MD5SUMS`，经现有连接方式下载到仓库外的新目录；逐文件校验并扫描敏感字样后，才把需要的文件复制进发布包。不在服务器上改名、清理或停止任何进程。第 8、9 项等评测全部结束并解封后再取。

### 3.5 开关清单

所有 `GRAM_*` 开关默认关闭；关闭时应与改动前的行为一致。以下含义来自代码注释和方案文档，写入 `SWITCHES.md` 前要按取回的代码再核对一遍。

**发布版使用的开关**

| 开关 | 取值 | 含义 |
|---|---|---|
| `GRAM_FAULT_FAMILY` | 1 | 每回合重新抽取失效组合 |
| `GRAM_FF_MODE` | `kdead` | 失效类型为若干电机力矩为零 |
| `GRAM_FF_KP` | 默认 `0.30,0.25,0.25,0.10,0.10` | 失效电机数为 0–4 的概率；另以 0.05 的概率整条腿失效 |
| `GRAM_HEAD_PEN` | 1 | 头部触地计入碰撞惩罚 |
| `GRAM_DEP_TRAIN` | 1 | 策略网络读取部署条件向量 |
| `GRAM_PASSIVE_RAND` | `0.2,0.5` | 失效关节被动阻力的随机范围（黏性系数上限、摩擦力矩上限） |
| `GRAM_PASSIVE_CORNER` | 0.30 | 取阻力极端值的概率（**待按代码核对**） |
| `GRAM_NORM_RESUME_COUNT` | 1 | 续训时恢复观测归一化的样本计数；从头训练时应无影响（**待核对**） |
| `GRAM_CLIP_FIX` | 1 | 修正梯度裁剪只在进程首个小批量生效的问题 |
| `GRAM_GRADNORM_LOG` | 1 | 只记录梯度范数，不影响训练 |
| `GRAM_SAVE_EVERY` | 500 或 2500 | 存档间隔 |
| `GRAM_MIRROR_AVG` | 1 | 动作均值取原输入与镜像输入的平均（对称网络） |
| `GRAM_SIGMA_TIE` | 1 | 左右镜像电机共用探索噪声（对称网络，8 个参数） |
| `GRAM_LEGSHARE` | 1 | 四条腿共用一个网络（共享网络） |
| `GRAM_ACT_RAW30`、`GRAM_SIGMA_TYPE` | 1 | 公平对照：直接读 30 维部署条件向量；噪声按关节类型取 4 个参数 |
| `GRAM_LS_FIXED` | 1 | 消融：不做观测对齐 |
| `GRAM_LS_NOBIT` | 1 | 消融：前后腿标志位恒为 0 |

**各网络相对公共开关的差别**

| 网络 | 增加的开关 |
|---|---|
| 整机网络 | 无 |
| 对称网络 | `GRAM_MIRROR_AVG=1 GRAM_SIGMA_TIE=1` |
| 共享网络 | `GRAM_LEGSHARE=1` |
| 公平对照 | `GRAM_MIRROR_AVG=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1` |
| 不对齐 | `GRAM_LEGSHARE=1 GRAM_LS_FIXED=1` |
| 无前后标志 | `GRAM_LEGSHARE=1 GRAM_LS_NOBIT=1` |

评测时必须带上与训练一致的网络开关；对称网络还需 `W_P0_MAVG_DEP=1`。漏掉 `GRAM_MIRROR_AVG` 时，评测会不报错地按整机网络加载，所以入口脚本必须按网络名自动设置，不让使用者手填。

**评测侧主要开关**：`W_ONSET`（失效时刻，250 步）、`W_DMASK`（失效组合）、`W_MASK_SEED`、`W_TERMBASE`（仅机身触地终止，其他触地记为失败）、`W_P0`（部署条件评测与分窗统计）、`W_P0_PASSIVE`（被动阻力）、`W_MODES`、`W_OUT`。

**探索阶段开关**：保留在代码中，发布包不使用，`SWITCHES.md` 中列名并标"论文未用"或"仅文献对照"。

| 类别 | 开关前缀 |
|---|---|
| 失效采样变体 | `GRAM_FF_{BAL,MULTI,H2E,HOLDOUT,SETS,ONSET*,WEAK*,LOCK*,WHOLELEG}` |
| 文献方法对照 | `GRAM_FF_RJM`、`GRAM_RJM_*`、`GRAM_RJF_*`、`GRAM_FF_MASK_ACTION`、`GRAM_FF_PLR*`、`GRAM_PLR_*`、`GRAM_SYM_AUG*`、`GRAM_MIRROR_LOSS*`、`GRAM_YU_ASSIST`、`GRAM_PAN*`、`GRAM_GSL*` |
| 教师与蒸馏 | `GRAM_TEACH*`、`GRAM_DISTILL_*` |
| 其他结构与训练设置 | `GRAM_LEGSHARE_FR`、`GRAM_CRITIC_PRIV`、`GRAM_FLAG_DELAY_MAX`、`GRAM_LR_*`、`GRAM_RESUME_LR`、`GRAM_NOISE_RESET*`、`GRAM_SAVE_AT`、`GRAM_CLIP_MAXNORM` |
| 诊断 | `GRAM_GRADMEAS*`、`GRAM_GRADNORM_EVERY`、`GRAM_SYM_RATIO_PROBE`、`GRAM_M736`、`GRAM_FF_DEBUG*` |

### 3.6 内部代号与论文术语对照

| 内部代号 | 论文术语 |
|---|---|
| PHC、`r18phc` | 整机网络 |
| MSYM、`r18msym` | 对称网络 |
| LSC、`r18lsc`、`legshare` | 共享网络 |
| PHCL、MSYML、`phc23`、`msym23` | 同一网络训练到 23500 次迭代 |
| A1、`r18a1` | 公平对照网络 |
| FIXED、`ls_fixed` | 不做观测对齐的共享网络 |
| NOBIT | 去掉前后腿标志位的共享网络 |
| `k0`–`k4`、`kdead` | 失效电机数 0–4、电机失效 |
| 坏法、失驱组合、dead set | 失效组合 |
| 留出结构组 | 附加评测集 |
| 噪声界 | 判别阈值 |
| `dep` 模式 | 使用部署条件向量评测 |
| `S2`、`S3`…后缀 | 随机种子编号，如 `R18LSCS210000` 是共享网络种子 2 第 10000 次迭代 |
| G34、P34 | 未见失效组合试探 |
| G35、B4、T1–T5b | 收尾实验、失效标志出错评测、收尾训练编号 |
| K1、M0、K2 | 早期能力地图中的 GRAM、普通随机化策略、robot_lab 策略 |

检查点文件名和数据文件名不改，只在文档里对照。

### 3.7 复现主表的最小流程

| 层级 | 需要 | 步骤 | 判定 |
|---|---|---|---|
| A 从数据到表 | 普通电脑 | 下载精简数据 → `readout.py` → `plot_figures.py` | 与论文表格各位数字一致 |
| B 从检查点到表 | GPU、Isaac Lab | `apply.sh` → 下载检查点 → `evaluate.sh` 跑开发集 → A | 原机器逐位一致；其他机器看差值是否在判别阈值内 |
| C 从头训练 | 同上；方案记录每个运行 10000 次迭代约 6.5 小时 | `train.sh` 各网络各种子 → B | 只比较统计结论，不要求数字相同 |

README 以 A 为默认流程。已有的 9 个旧读点精简数据共 28 MB，全部种子的规模适合放在 GitHub Release，不进 git。

### 3.8 是否重构

| | 只整理（推荐） | 小幅重构 |
|---|---|---|
| 做法 | 核心 `.py` 不改；新增入口脚本、配置和文档；读数脚本仅把绝对路径改为参数 | 删除未使用的开关，把插入式代码拆成模块，用配置类替代环境变量 |
| 好处 | 代码与产生论文结果的版本一致，可用 MD5 证明 | 代码更短、更易读 |
| 坏处 | `fault_family.py`、`ca_eval.py` 仍然较长，含未用分支 | 需重新验证所有网络，占用显卡 |
| 主要风险 | 漏取某个服务器文件，或开关配错 | 随机数调用次序、参数初始化顺序变化，使结果改变而不报错 |

选择"只整理"。阅读体验由 `UPSTREAM.md` 的"从哪几个函数看起"和 `SWITCHES.md` 弥补。若答辩后仍想重构，另开分支，并通过下面全部检查。

### 3.9 "结果不变"的验证

| 级别 | 检查 | 通过标准 |
|---|---|---|
| V0 | 在干净目录执行 `apply.sh`，与服务器代码树比较 | 全部 `.py` 的 MD5 一致（统一为 LF 后） |
| V1 | 现有单元测试 | 全部通过 |
| V2 | 配置核对：由 `configs/networks/*.env` 生成的开关与正式运行日志比较 | 除种子、运行名、存档间隔外无差异 |
| V3 | 固定检查点评测：三种主网络各取种子 1（第 10000 次迭代读点，整机网络为 9999），用发布包各跑 1 个开发集分块 | 同一台机器上，与原 `.npz` 的所有共有数组逐位相同，可用现有 `cmp_npz.py` |
| V4 | 短训练：共享网络种子 1 训练 500 次迭代 | 全部张量与原训练逐位相同；12-21 做过同类核对，177 个张量一致 |
| V5 | 层级 A 的读数 | 主表逐位一致；`closing_reanalysis/repro.py` 复现 30 个数 |
| V6 | 换仿真器 | `sim.py`、`policy.py`、`run_eval.py`、`analyze.py` 的 MD5 不变；重跑无失效的一格，结果一致 |
| V7 | 发布包敏感字样扫描 | 无账号、用户名路径、地址、姓名 |

逐位一致只对同一台机器、同一驱动和软件版本成立，`VERIFICATION.md` 须写明。V3、V4 需要显卡，必须等实验结束。

---

## 4 文档体系

| 文档 | 写法 |
|---|---|
| `README.md` | 面向老师和后来者，约一页半：课题一句话；一张方法图；主结果表（解封并定稿后填）；局限（仅仿真）；层级 A 的运行命令；目录导览；代码出处与许可证。现文停留在 12-06，称"方法还没选定"，已经过时 |
| `STATUS.CN.md` | 不超过 80 行：当前阶段、待办、阻塞项、最近 10 条决定。旧日志全文归档，不删字 |
| `DOCS_INDEX.CN.md` | 改为按用途组织：最终交付物、论文证据链、代码、学习资料、归档。每个主题只列一份主文档，去掉现有 60 余行按日期排列的长表 |
| `05_experiments/README.md` | 改成实验总表：编号、目的、主记录与章节、数据位置、对应论文表图、状态。现文没有收录 12-07 以后的实验 |
| `04_research/method_design/README.md`（新增） | 说明各方案、审稿、冻结登记的先后与取代关系 |
| `03_code/README.md` | 现文称"GRAM 的代码不在这里"，发布包完成后重写 |
| `07_thesis/README.md` | 改正目录说明（现写的 `thesis/`、`midterm/` 不存在） |
| `99_archive/README.md` | 追加本次条目；新增 `PATH_MAP.csv` |
| `AGENTS.md` | 目录职责加入 `08_submission/`，写明忽略规则和禁止 `git add -A` |

**合并原则**：过程文档不合并正文，只在索引里标明主文档与取代关系，因为它们属于研究留痕。真正合并的只有三处：README、DOCS_INDEX、STATUS 重复的"当前进度"只保留在 STATUS；`thesis_draft/` 与 `v4_staging/` 两份格式约定在定稿后留一份；`02_learning/_audit_handbook_2026-12-15.md`（未跟踪）归档，不单独列入索引。

---

## 5 执行计划

### 5.1 通用规则

1. 每阶段一个提交，提交前由主线程看 `git diff --cached --stat`。
2. **全程禁止** `git add -A`、`git add .`、`git commit -a`、`git clean -x`、`git stash`、`git add --renormalize`。只按明确路径暂存。原因：工作区有用户未提交的开题报告改动、其他代理的在写文件和封存数据；`clean -x` 会删掉被忽略但不可重建的实验数据。
3. 未跟踪的数据不受 git 保护。移动前先复制、核对 MD5，再删原件。
4. 移动用 `git mv`，同一提交内改链接；不能改的文件记入 `PATH_MAP.csv`。
5. 回退用 `git revert <提交>`。移出版本库的文件不同：revert 会把它们重新检出，若本机已有同名文件会中止，此时先核对 MD5 相同再移开。
6. 每阶段结束运行 5.4 的检查。

### 5.2 现在可以做

**阶段 0：保护**（一个提交，只改 `.gitignore`、`.gitattributes`）

1. 确认没有其他代理正在提交，记录当前提交号，由主线程打标签 `pre-cleanup-2026-12`。
2. 更新 `.gitignore`（5.5 节）。
3. `.gitattributes` 追加，只针对已冻结文件：

   ```gitattributes
   04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md -text
   05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md -text
   05_experiments/sim2sim_mujoco_2026-12-22/*.py -text
   ```

4. 检查：`git status` 不应出现新的"已修改"文件；冻结文件的 MD5 不变；`git check-ignore` 对 `g35…/large_not_in_git` 有输出。若 `-text` 使某文件显示为已修改，把该文件从规则中去掉，不提交内容变化。

**阶段 1：文档入口**（一个提交）

1. 归档 STATUS 全文与 MY_TODO，重写 STATUS、DOCS_INDEX、README（主结果处写"待定稿"）。
2. 新增 `04_research/method_design/README.md`，更新 `05_experiments/README.md`、`07_thesis/README.md`、`AGENTS.md`。
3. STATUS 由主线程维护，执行前须协调，避免覆盖别人刚写的内容。

**阶段 2：低耦合清理**（拆成 2a–2d 四个提交，便于单独回退）

- 2a：删除 48 个 `.bak*`；归档 `topic_selection/`、`topic_discussion/` 和两个无引用文件。
- 2b：删除 29 个重复参考文献 PDF，更新 `07_thesis/references/README.md`。
- 2c：第三方快照移出版本库，写 `THIRD_PARTY.md`；`diffusion_policy_ur7e` 归档并改链接。
- 2d：**用户同意后**，论文 PDF、视频、两个 zip 和两个大 JSON 移出版本库。

  2c、2d 使用 `git rm -r --cached`，**不得**用 `git rm -r`。推送后，其他克隆拉取时会删除各自工作区中的这些文件；用户若有第二台电脑，须先备份。

**阶段 3：代码包骨架**（一个提交，只新增）

1. 建立 `go2w_fault_rl/` 的 README、`SWITCHES.md`、`GLOSSARY.md`、`configs/`、入口脚本草稿。
2. 把 `a1_fair_control/`、`b4_patch/` 的补丁和测试**复制**进去并去除服务器路径，原目录不动。
3. 不复制 `readout/` 的任何输出，不打开封存读数。
4. 代码取回（3.4 节第 1–7、10 项）是只读操作，可在主线程安排下提前做，不必等训练结束。

### 5.3 必须等待

| 阶段 | 内容 | 开始条件 |
|---|---|---|
| 4 归档与固化 | 论文旧稿、旧图、旧 docx、组会材料归档；g35 的代码与文字记录入库；取回检查点与精简数据；生成 `05_experiments/final_results/`；`gram_innov` 归档 | 训练和评测全部结束；读数已解封；本机备份与换仿真器进程已停止；论文、答辩、媒体定稿；代码包通过 V0–V2 |
| 5 代码验证与发布 | V3–V7；敏感扫描；打标签 `v1.0-thesis`；上传 Release 附件 | 显卡空闲；阶段 4 完成 |
| 6 最终交付 | 建立 `08_submission/`，写清单与 MD5；README 填入最终结果；全仓扫描 | 论文与 PPT 不再修改 |

阶段 4 也应拆成"论文""汇报""实验记录""旧代码"四个提交。`gram_innov` 必须最后移，因为换仿真器的运行前检查还会用到 `g29_read.py`。

### 5.4 每阶段的检查

| 检查 | 方法 | 标准 |
|---|---|---|
| 冻结文件 | 对登记的文件算 MD5 | 与冻结登记一致 |
| 论文生成 | 用当前源稿跑 `build_thesis.py --no-word`，输出到临时目录 | 无缺图、无缺文件 |
| 作图 | 在临时副本中运行 `make_ch345_figs.py` | 无报错，图与原图一致 |
| 离线重算 | 在 `closing_reanalysis` 的临时副本中运行 `repro.py` | 30 个数一致 |
| 换仿真器 | `test_analyze.py`、`check_interface.py` | 通过；评测进行时不跑 |
| 链接 | 重新统计相对链接 | 归档以外的失效数不超过 43，且无新增 |
| 误提交 | `git diff --cached --stat` | 无 `.npz`、`.pt`、封存目录、开题报告 |

### 5.5 `.gitignore` 追加内容

```gitignore
# 备份与临时文件
*.bak
*.bak[_0-9]*
*.pyc
MUJOCO_LOG.TXT

# 权重
*.pt

# 实验大文件与服务器快照：本地保存，不入库
05_experiments/capability_map/*/large_not_in_git/
05_experiments/capability_map/*/server_snapshot/
05_experiments/capability_map/*/extract_old/
# 封存读数：解封并核对后再逐个放行
05_experiments/capability_map/g35_seed3_2026-12-21/readout/*out*/

# 换仿真器评测中作废的本机结果
05_experiments/sim2sim_mujoco_2026-12-22/results/formal_local_discarded/

# 论文生成物与带个人信息的文件
07_thesis/thesis_draft/build/out/*.docx
07_thesis/thesis_draft/build/out/*.pdf
07_thesis/thesis_draft/thesis_draft_*.docx
07_thesis/thesis_draft/thesis_draft_*.pdf
*_with_cover.*

# 文献原文（阶段 2d 获同意后启用）
# 01_papers/**/*.pdf
# 01_papers/**/*.mp4
# 07_thesis/references/**/*.pdf

# 第三方快照（阶段 2c 启用）
# /03_code/references/
# /03_code/diffusion_policy/
# /03_code/locoformer/
```

用临时规则文件试过（未改动仓库）：除 48 个 `.bak*` 和旧版 `thesis_draft_v2`、`v3` 的 docx、pdf 外，不会命中其他已跟踪文件；g35 的代码和文字记录仍可见。`v4_filled*/` 含读数，是否入库由论文执行者在解封后决定。

忽略规则不影响已跟踪的文件。`p34_results_2026-12-18/server_snapshot/` 中需要入库的三份清单（1.3 D）复制到发布包，不直接放行快照。没有对 `*.npz` 设全局忽略，因为换仿真器的无失效结果是有意入库的。

### 5.6 是否清理历史

| | 不改历史（默认） | 重写历史 |
|---|---|---|
| 体积 | 仍约 1 GB；HEAD 清理后，浅克隆即可变小 | 估计可降到 0.1–0.2 GB |
| 敏感内容 | 旧版本仍可从历史中看到 | 可从本仓库移除，但已有的克隆、派生和缓存无法收回 |
| 代价 | 无 | 全部提交号改变，记录中引用的提交号失效；需强制推送；其他克隆必须重建 |

默认不改。**只有一种情况建议改**：用户确认 `vnc.md` 或 `history.zip` 中有真实凭据或其他必须撤回的内容。即便如此，第一步仍是更换口令，清理历史不能代替它；并应在全部写作结束后，用镜像备份先做一次演练。

另一种办法是不动旧仓库，把它设为私有，另建只含 `08_submission/` 和代码包的公开仓库。它同时解决体积、版权和敏感历史问题，旧提交号也不失效。**若用户接受改变仓库可见性，推荐这种做法。**

---

## 6 需要用户本人决定

1. **`vnc.md` 与 `history.zip`**：是否含仍有效的口令。若有，请立即更换，不必等整理。
2. **仓库形式**：旧仓库转为私有并另建干净的公开仓库（推荐），还是继续公开现仓库。
3. **服务器账号名与路径**：423 个已跟踪文件含有这些内容。默认只保证发布包干净，历史脚本归档时不改；若不能接受，需选决定 2 的方案或重写历史。
4. **论文 PDF** 是否移出公开版本（推荐移出，本地保留）。
5. **含姓名的文件**：开题报告 `.doc` 的文件名、两份归档 PPT 的首页。
6. **第三方快照和早期 UR7e 项目**：是否同意移出或归档。
7. **代码许可证**：建议本人代码用 BSD-3-Clause，与 GRAM 一致；需确认学校或导师没有另外要求。
8. **学校对代码提交的要求**：形式（压缩包或链接）、是否要求附训练权重、是否允许公开。

## 7 风险最大的三处

1. **误提交或误删未跟踪数据。** g35 目录约 1.65 GB 目前没有任何忽略规则，其中有封存读数和检查点；它也是部分代码在本机的唯一副本。对策：最先做阶段 0，全程按路径暂存，禁用 `git clean -x`。
2. **发布代码与实际运行代码不一致。** 41 个评测源文件中，本机缺 30 个，另有 2 个版本不同，训练树还有未提交改动。对称网络漏开关时不会报错。对策：以服务器代码树的 MD5 为准，执行 V0–V4，由入口脚本自动设置开关。
3. **破坏冻结记录与论文证据链。** 移动文件会使路径和行号引用失效，换行符转换会使冻结 MD5 改变。对策：证据链目录不移动，冻结文件设 `-text`，每阶段核对 MD5。

## 8 本方案的局限

- 没有查看服务器，3.4 节的清单由本机记录推断，取回时以实际目录为准。
- 没有打开封存读数、`vnc.md` 和 zip 内的文件内容。
- 开关含义主要来自注释，标"待核对"的两项尚未对照代码。
- 引用统计覆盖 Markdown 与 HTML 相对链接，脚本依赖由搜索路径语句得到；运行时拼接出的路径可能有遗漏，因此每阶段都要实际运行 5.4 的检查。
