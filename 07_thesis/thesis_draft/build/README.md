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
