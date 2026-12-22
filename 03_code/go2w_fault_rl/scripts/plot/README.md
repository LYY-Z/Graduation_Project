# 入口四：作图

| 文件 | 原位置 | 作用 |
|---|---|---|
| `make_ch345_figs.py` | 本仓库 `07_thesis/thesis_draft/figs/make_ch345_figs.py`（不在服务器上） | 论文第 3–5 章插图。`python make_ch345_figs.py [图号前缀...]`，输出 600 dpi PNG 到脚本所在目录 |

数据文件 `fig_data.json`（数据图的全部数字）和出处说明 `SOURCES.md` 在原目录，**没有复制到本包**：其中是实验读数，等读数定稿后再决定随包发布的版本。脚本按"同目录下的 `fig_data.json`"读取，单独运行本目录的副本会找不到数据。

依赖：matplotlib ≥ 3.6，Windows 字体 SimSun 与 Times New Roman（见脚本文件头）。
