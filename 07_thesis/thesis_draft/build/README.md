# 合稿说明

在 `thesis_draft/` 下运行（需本机 Word；Python 3.7+ 装有 python-docx、lxml、Pillow；PATH 里有 pandoc）：

    python build/build_thesis.py --template <学校范例.docx> --out thesis_draft.docx

范例模板含学校名称，放在仓库外，不要复制进来；也可以设环境变量 `THESIS_TEMPLATE`。找不到模板时脚本报错退出。

| 参数 | 作用 |
|---|---|
| `--src 目录` | 源稿目录（默认 `thesis_draft/`），如 `--src v4_staging`。章节文件只从该目录读；`refs.md`、`ack.md`、`appendix.md`、图缺省时退回 `thesis_draft/` |
| `--template 路径` | 学校格式范例 docx |
| `--out 名称或路径` | 只给文件名时写到 `build/out/` |
| `--pdf 路径` | PDF 输出位置（默认与 docx 同名同目录） |
| `--fig-dir 目录` | 额外的找图目录，可重复 |
| `--no-word` | 不调用 Word：目录、总页数不更新，不检查表格跨页，不出 PDF |

输出：docx、PDF；`build/out/build_report_<名称>.md`（字数、引用数、日志）；待补清单在默认源稿时写 `build/todo_list.txt`（带文件名和行号），其他源稿目录写 `build/out/todo_list_<名称>.txt`。

运行时不要在 Word 里打开同名 docx。生成的 docx、PDF 带学校封面，提交仓库前注意。

## 填入实验结果

    python build/fill_results.py [--readout <读数目录>] [--sim <analyze.py 的 report.json>]
    # 看 v4_filled/FILL_REPORT.md，在 v4_staging/FILL_CHOICES.json 里给人工句选 A/B/C/D，再跑一遍
    python build/build_thesis.py --src v4_filled --template <范例.docx> --out thesis_draft_v4.docx

登记表 `v4_staging/FILL_MAP.csv`。缺数据的键原样保留，人工句未选时保留原文。
输出目录含重画的图 5-1～5-3（需要 matplotlib ≥ 3.6 的解释器，可用环境变量 FIG_PYTHON 指定）。
演练加 `--dryrun --out v4_filled_dryrun`。

读数目录默认取 `05_experiments/final_results/LATEST.txt` 所指目录。填数脚本遇到嵌套标记、未登记的键、残留花括号、
图表与正文不一致时列在报告“错误”一节并返回非零码。图 5-1～5-3 取自读数目录，图 5-5、5-6 解析试探实验读数原件，
`figs/fig_data.json` 只保存设计性数据。合稿脚本的 Word 步骤失败时返回非零码；`--no-word` 生成的 docx 不能交付。

人工句标记内可以套数值键标记（先填内层数值，再处理人工句的选择；人工句未选定时保留现有文字）。其他嵌套、标记不配对、未登记的键、残留花括号仍报错。单元测试：`python -m unittest discover -s build`。

`--placeholder dash`：待填数值写“—”、整句待填删去（定稿版面预览）；`--placeholder hide-table`：另隐藏多数未填的表，引用处写“（略）”。
调用 Word 时会把图表后的正文段落回填到图表前的大空白处（算法框除外），参考文献末页只剩一两条时取消条目段前段后。

## 版式处理与依据（2026-12-22，REVIEW_v5_round2 版式部分）

- **行内公式**：只含字母、数字、运算符和单层上下标的公式按 Times New Roman 文字输出（`tex_runs`）；分式、求和、上下标叠放等仍用公式对象，两侧与汉字之间补窄空格，所在段落固定行距 23.4 磅。表格里同一列公式写法一致。
- **标题层次**：独占一段的加粗小标题并到下一段段首（`merge_runins`），全文只有“段首加粗”一种。
- **目录与编号**：标题编号数字用 Times New Roman 加粗，目录随之一致。
- **标点与网址**：段落关闭标点悬挂；网址只在路径的 `/`、`_` 后换行；`YYYY-MM-DD` 用不间断连字符。
- **图表回填**：图表放不下时只提前同一小节内的普通段落（遇标题或段首加粗段落即停）；图可缩到不低于 88%；不少于 18 行的表允许跨页，跨页后加“续表”。断开后会再把续表断点向后试排（从“续表留 2 行”起，取第一个不使前半表跨页、续表所在页不后移的位置），消除按旧版面测得的断点在前页留下的空行；每次试排要多跑一遍 Word，整个合稿因此变慢（单版约 20 min）。
- **缩图步长与出错退出**：缩图按估计高度起、每次减 6 磅重试，直到放进前页或到 88%。`docx2pdf.ps1` 出错时丢弃改动、打印错误并以非零码退出。
- **结构图高度**：图 4-1、4-2、4-3 画布高度为 12.8、8.4、7.2 cm，按能排进所在页确定；改画时保持不超过该高度。
- **摘要两页页眉线**：与学校范例一致（Word 导出核对）：第 7 页中文摘要无页眉线，第 8 页英文摘要有页眉线。
- **算法框跨页**：合稿时检测到跨页后拆成两框，续框另起页，标题加“（续）”。
- **缩图下限**：89%（图内最小字号 9 磅，缩后不低于约 8 磅）。需要更矮的图时改画版式，不缩字。
- **生成图 5-5 的素材**：`07_thesis/media/isaac/showcase/paper_keyframes/`（t = 4、8、15 s 帧与逐步速度 CSV）。
- **换仿真器数据**：填数时加 `--sim 05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json`（相对仓库根目录）。

## Word 进程安全（必须遵守）
- **绝不按进程名结束 WINWORD**（不用 `taskkill /IM`、`Stop-Process -Name`）：用户可能开着自己的文档。
- `docx2pdf.ps1` 只处理自己启动的实例，进程号记在构建日志的 `wordpid=` 行；退出后仍存活且无窗口时，只按该进程号结束。实例里混入别的文档时保留 Word。
- 手工清理残留进程时，也只按日志里的 `wordpid` 结束，并先确认该进程没有窗口标题。
- **回填阈值**：前页空白超过约 3.7 厘米（80 磅）就提前后续正文。

## v5h 起新增的版式处理
- 数字与单位、图表号之间加不间断空格与不换行连字符；正文“仿宋_GB2312”统一用本机“仿宋”；声明页第二页内容收进一页。
- Word 导出 PDF 会把插图降到约 200 dpi，导出后按顺序换回源图（`restore_picture_resolution`，宽高比对不上则不换并记 WARN）。
- 一次只能运行一个合稿进程（并发时 Word 保存会失败）。

## v5j 起的版式处理

- 图题、表题编号后空一个全角空格；节标题编号后用固定宽度空格。
- 表头为“名称 $k=2$、名称 $k=3$”成对时自动排成两级表头（不做纵向合并：docx2pdf.ps1 需要逐行访问表格）。
- 同一段内有公式必须用公式对象时，整段都用公式对象，避免同一符号两种字形。
- 中止合稿时，它启动的 Word 可能残留并锁住 docx；按日志里的 wordpid（或占用该文件的进程号）结束，不按进程名。

## v5o 起的版式处理

- 范例模板在仓库外：学校下发的《本科毕业论文格式范例》docx，用 `--template` 传入。
- 行内变量一律用公式对象；含等号的短公式放进不可断行的 `m:box`；单独的 ×、± 用普通文字并在两侧加窄空格。
- 标题字体写在标题样式里（黑体），目录条目不继承。
- 少于 18 行的表和算法框整体同页，不再跨页。
- 参考文献网址不加零宽字符，本行放不下时整体换行。
- 收尾清除 WPS 用户号、设备号、tblCaption 和图片描述里的本机路径。
- 数值统一四舍五入（`fill_results.py` 的 `f3`）。

## v5r 起的版式处理

- 正文一律 1.5 倍行距；只有含帽号、下伸下标等会撑高行距的行内公式的段落用等高的固定值 23.4 磅（`RE_TALL`、`fix_line_height`）。
- 公式编号五号；表内、表注、正文里的 ± × 两侧统一为窄空格（`RE_PM_TIMES`）。
- 目录二级条目缩进 28 磅，条目段前段后各 2 磅；第 1 章标题段前与其他章相同。
- 参考文献网址不再手动换行：放不下的网址在路径的“/”后加零宽断点（U+200B），只在这些位置换行；此条取代上文“网址不加零宽字符”。导出 PDF 的文字层里没有该字符。
- 图可在标签后写 `scale=0.95` 指定缩放，如 `{#fig:c4-system scale=0.95}`；自动缩图步长改为 2 磅、下限 88%。
- 算法框紧接在表后时多留 9 磅间距。

## 定稿 v5u 的合稿记录

源稿为 `v5_staging/`，读数为 `readout_2026-12-23d`，构建日期 2026-12-25。v5u 没有单独的合稿脚本，下面的命令按 v5t 的脚本和 v5u 的构建日志整理，在 `thesis_draft/` 下运行：

    python build/fill_results.py --src v5_staging --out v5_filled --sim ../../05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json
    python build/build_thesis.py --src v5_filled --placeholder hide-table --template <学校范例.docx> --out thesis_draft_v5u1_final_preview.docx

- 产物 `build/out/thesis_draft_v5u1_final_preview.docx`、`.pdf` 与 `08_final_delivery/01_thesis/` 的 `论文_待填个人信息.docx`、`论文_完整版.pdf` 的 md5 相同（docx `2b752f2e80ca9ea553805fef09c1f2b6`，pdf `d31acfdfdb2b2c31c401c535b2044eb1`）。文件名中的 `v5u1` 即定稿 v5u。
- 构建日志：共 52 页，插图 13 幅换回源分辨率，正文引用 53 条文献。
- 不要同时运行两个合稿。

## 作者填写与导出（v5u）

- 填写以 `08_final_delivery/01_thesis/论文_待填个人信息.docx` 的**副本**为准，不用 `build/out/` 里的文件。
- 导出：`python build/export_pdf.py "<填好的副本.docx>"`（只读打开 docx，插图换回源分辨率）。
- 详细步骤见[填写与导出步骤](../../../08_final_delivery/01_thesis/填写与导出步骤.md)。
