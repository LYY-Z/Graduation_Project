# 合稿说明

一条命令（在任意目录，需本机 Word 已装，Python 需有 python-docx、lxml、Pillow，PATH 里要有 pandoc）：

    python D:\lyy_work\graduation_docs\thesis_draft\build\build_thesis.py --out thesis_draft_v1.docx

输出在 `build/out/`：`thesis_draft_v1.docx`、`thesis_draft_v1.pdf`（Word 导出）、`build_report.md`（字数、引用数、待补清单、日志）、`todo_list.txt`。
- 脚本读 `thesis_draft/` 下的 `ch0_abstract.md`、`ch1.md`–`ch6.md`、`ack.md`、`refs.md`、`figs/`；封面、两份声明、页眉页脚取自 `../毕业论文/6.本科毕业论文格式范例.docx`。
- `--no-word`：不调用 Word（目录和"共 y 页"不会更新，需在 Word 里 Ctrl+A、F9）。
- 渲染成图片检查：`pdftoppm -r 60 -f 页 -l 页 -png build/out/thesis_draft_v1.pdf 前缀`（MiKTeX 自带）。
- 运行时不要在 Word 里同时打开同名 docx。
- 本次对脚本的改动：封面日期栏写"（待填）"；封面、声明页里的标题去掉标题样式（否则诚信声明等被收进目录）；中文段落里的半角 " 自动换成“ ”。
