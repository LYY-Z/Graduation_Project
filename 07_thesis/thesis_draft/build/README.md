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

- **摘要两页页眉线**：学校范例（`6.本科毕业论文格式范例.docx`，用 Word 导出核对）第 7 页中文摘要**无**页眉线，第 8 页英文摘要**有**页眉线，范例自身两页不一致。本稿按中文摘要页统一为两页都无页眉线（`clear_abstract_header`）。如学校要求照范例第 8 页，删去该调用即可恢复。
- **行内公式**：只含字母、数字、运算符和单层上下标的公式按 Times New Roman 文字输出（`tex_runs`）；分式、求和、上下标叠放等仍用公式对象，两侧与汉字之间补窄空格，所在段落固定行距 23.4 磅。表格里同一列公式写法一致。
- **标题层次**：独占一段的加粗小标题并到下一段段首（`merge_runins`），全文只有“段首加粗”一种。
- **目录与编号**：标题编号数字用 Times New Roman 加粗，目录随之一致。
- **标点与网址**：段落关闭标点悬挂；网址只在路径的 `/`、`_` 后换行；`YYYY-MM-DD` 用不间断连字符。
- **图表回填**：图表放不下时只提前同一小节内的普通段落（遇标题或段首加粗段落即停）；图可缩到不低于 88%；不少于 11 行的表和算法框允许跨页，表跨页后加“续表”。
- **图 5-5**：`figs/make_ch345_figs.py fig5-9`，素材为 `07_thesis/media/isaac/defense_v2/` 的 V1 回合（第 5.2 s 帧、第 15 s 末帧、逐步速度 CSV）。
