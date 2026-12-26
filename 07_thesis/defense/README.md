# 答辩 PPT 与讲稿

**定版为第 6 版（2026-12-26）**，成品副本在 [08_final_delivery/02_defense/](../../08_final_delivery/02_defense/)。本目录中其他版本号的文件都是旧版，只作留档。

| 文件 | 内容 |
|---|---|
| `答辩PPT_v6.pptx`、`答辩PPT_v6.pdf` | 15 页正式页加 4 页备用页，共 19 页 |
| [讲稿_v6.md](讲稿_v6.md) | 逐页讲稿，约 1110 字，各页用时合计 285 秒；已写入 pptx 的演讲者备注 |
| [DESIGN_v6.md](DESIGN_v6.md) | 设计方案：版式规范、逐页内容、制作方式 |
| `build/v6/` | 构建代码：`lib.js` 为公用函数，`slides/` 每页一个文件，`build.js` 总装，`run.sh` 依次出图、构建、校验、审计字号、渲染。整稿重建前，先在 `figs/` 下运行 `make_figs_v6_a.py`、`make_figs_v6_b.py`；`run_a.sh`、`run_partB.sh` 只用于分段制作 |
| `figs/make_figs_v6*.py`、`figs/v6/` | 本版配图的脚本与图 |
| `figs/defense_fig_data.json` | 页面实验数字的来源，由读数 `readout_2026-12-23d` 生成 |
| `figs/media_v5_1/` | 嵌入的三段视频及封面图，沿用第 5.1 版 |
| `prep/` | 备答材料，只在本地 |

- 第 10 页嵌两段三网络对比视频（失效 3 个、4 个电机），第 12 页嵌一段 MuJoCo 视频，均设为进页自动播放、循环；尚未经放映验证。
- 封面日期为占位，由作者填写。
- 旧版说明：[BUILD_NOTES.md](BUILD_NOTES.md)（v4.1 及以前的改动记录）、[BUILD_NOTES_v5.1.md](BUILD_NOTES_v5.1.md)、`DESIGN_v2.md`、`DESIGN_v5.md`、`REVIEW_*.md`。
