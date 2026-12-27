# 答辩 PPT 与讲稿

**定版为第 10 版（2026-12-26）**，成品副本在 [08_final_delivery/02_defense/](../../08_final_delivery/02_defense/)。第 6 至 9 版为历史版本（第 9 版文件仍保留在库中），更早版本只作留档。

| 文件 | 内容 |
|---|---|
| `答辩PPT_v10.pptx`、`答辩PPT_v10.pdf` | 16 页正式页，没有备用页 |
| [讲稿_v10.md](讲稿_v10.md) | 逐页讲稿、删减顺序、页面不写的数据口径表与追问答法；约 910 字，按每秒 3.8 个字约 4 分 45 秒；16 页均已写入 pptx 的演讲者备注 |
| [DESIGN_v10.md](DESIGN_v10.md) | 设计说明：作者对第 9 版的意见、全局规则、页面清单 |
| `build/v10/` | 构建代码：`lib.js` 为公用函数，`slides/` 每页一个文件，`build.js` 总装，`run.sh` 依次出图、构建、校验、审计字号、渲染 |
| `render_v10/` | 逐页渲染图，只在本地 |
| `figs/make_figs_v10.py`、`figs/v10/` | 本版重出的图表 |
| `figs/v9/`、`figs/v6/` | 沿用的画面、校徽与封面图 |
| `figs/v8/` | 第 11 页两段视频及封面图、电机标注用的机器人图 |
| `figs/media_v5_1/` | 第 13 页的 MuJoCo 视频及封面图 |
| `figs/defense_fig_data.json` | 页面实验数字的来源，由读数 `readout_2026-12-23d` 生成 |
| `prep/` | 备答材料，源目录只在本地；副本在 [03_defense_prep/](../../08_final_delivery/03_defense_prep/README.md) |

- 第 11 页嵌两段三网络对比视频（失效 3 个、4 个电机），第 13 页嵌一段 MuJoCo 视频，均设为进页自动播放、循环；尚未经放映验证。
- 封面日期为 2027 年 5 月。
- 历史版本：第 6 版（`答辩PPT_v6.*`、`讲稿_v6.md`、`DESIGN_v6.md`、`build/v6/`）；第 7 版（`讲稿_v7.md`、`DESIGN_v7.md`、`build/v7/`，成品 pptx、pdf 只在本地）；第 8 版（`答辩PPT_v8.*`、`讲稿_v8.md`、`DESIGN_v8.md`、`build/v8/`）；第 9 版（`答辩PPT_v9.*`、`讲稿_v9.md`、`DESIGN_v9.md`、`build/v9/`）。
- 更早版本说明：[BUILD_NOTES.md](BUILD_NOTES.md)（v4.1 及以前的改动记录）、[BUILD_NOTES_v5.1.md](BUILD_NOTES_v5.1.md)、`DESIGN_v2.md`、`DESIGN_v5.md`、`REVIEW_*.md`。
