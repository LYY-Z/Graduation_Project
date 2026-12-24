# 入口四：作图

| 文件 | 原位置（毕业设计仓库） | 作用 |
|---|---|---|
| `make_ch345_figs.py` | `07_thesis/thesis_draft/figs/` | 论文插图。`python make_ch345_figs.py [前缀...]`，输出 600 dpi PNG 到脚本所在目录；环境变量 `FIG_OUT` 改输出目录，`FIG_DATA` 改数据文件 |
| `fig_data.json` | `07_thesis/thesis_draft/v5_filled_final/figs/` | 数据图的全部数字。第 5 章各节由填数脚本从读数表取出，每节的 `_source` 写明来源表；图 5-1 至 5-4 的数字已与最终读数逐个比对，全部相符 |
| `SOURCES.md` | `07_thesis/thesis_draft/figs/` | 12-19 的数据出处记录。第 5 章部分是旧的两种子数据，以 `fig_data.json` 为准（见其文件头说明） |

前缀与论文图号不同，对应关系见包根目录 `README.md` 第 7 节。重画论文第 3–5 章数据图与示意图（图 5-5 除外）：

```bash
python make_ch345_figs.py fig1-1 fig3-1 fig3-2 fig3-3 fig3-4 fig4 fig5-1 fig5-3 fig5-7 fig5-8
```

- `fig5-9`（论文图 5-5）需要录像关键帧与 `V1_k3main_steps.csv`，未随包提供；不带前缀运行会在这一张停下报错，其他图已先画完。
- `fig2-2`、`fig3-5`、`fig5-2`、`fig5-4`、`fig5-5`、`fig5-6` 是论文第五版没有采用的图。
- `fig_data.json` 开头的"说明"是源文件的原话，写的是填数前的状态；本文件已含实验结果。其中 `fix` 键的"未对齐的共享网络"即"无前后换位的共享网络"。

依赖：matplotlib ≥ 3.6，Windows 字体 SimSun 与 Times New Roman（见脚本文件头）。
