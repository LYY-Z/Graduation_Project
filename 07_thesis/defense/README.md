# 答辩 PPT 与讲稿

**定版为第 9 版（2026-12-26）**，成品副本在 [08_final_delivery/02_defense/](../../08_final_delivery/02_defense/)。第 6、7、8 版为历史版本，更早版本只作留档。

| 文件 | 内容 |
|---|---|
| `答辩PPT_v9.pptx`、`答辩PPT_v9.pdf` | 13 页正式页加 3 页备用页，共 16 页 |
| [讲稿_v9.md](讲稿_v9.md) | 逐页讲稿、删减顺序与 14 条追问答法；约 930 字，目标不超过 4 分 40 秒；第 1–13 页已写入 pptx 的演讲者备注 |
| [DESIGN_v9.md](DESIGN_v9.md) | 设计方案：设计原则、页面表、与第 7、8 版的取舍、评审与修订、制作命令 |
| `build/v9/` | 构建代码：`lib.js` 为公用函数，`slides/` 每页一个文件，`build.js` 总装，`run.sh` 依次出图、构建、校验、审计字号、渲染 |
| `render_v9/` | 逐页渲染图，只在本地 |
| `figs/make_figs_v9.py`、`figs/v9/` | 本版配图脚本与产物；脚本调用 `make_figs_v6_b.py`、`make_figs_v8_b.py` 中的函数 |
| `figs/v8/`、`figs/prep_media_v8.py` | 第 9 页两段视频及封面图、电机标注用的机器人图，及其处理脚本 |
| `figs/v6/` | 校徽、封面机器人图、失效前后与 MuJoCo 画面 |
| `figs/media_v5_1/` | 第 11 页的 MuJoCo 视频及封面图 |
| `figs/defense_fig_data.json` | 页面实验数字的来源，由读数 `readout_2026-12-23d` 生成 |
| `prep/` | 备答材料，源目录只在本地；副本在 [03_defense_prep/](../../08_final_delivery/03_defense_prep/README.md) |

- 第 9 页嵌两段三网络对比视频（失效 3 个、4 个电机），第 11 页嵌一段 MuJoCo 视频，均设为进页自动播放、循环；尚未经放映验证。
- 封面日期为 2027 年 5 月。
- 历史版本：第 6 版（`答辩PPT_v6.*`、`讲稿_v6.md`、`DESIGN_v6.md`、`build/v6/`）；第 7 版（`讲稿_v7.md`、`DESIGN_v7.md`、`build/v7/`，成品 pptx、pdf 只在本地）；第 8 版（`答辩PPT_v8.*`、`讲稿_v8.md`、`DESIGN_v8.md`、`build/v8/`）。
- 更早版本说明：[BUILD_NOTES.md](BUILD_NOTES.md)（v4.1 及以前的改动记录）、[BUILD_NOTES_v5.1.md](BUILD_NOTES_v5.1.md)、`DESIGN_v2.md`、`DESIGN_v5.md`、`REVIEW_*.md`。
