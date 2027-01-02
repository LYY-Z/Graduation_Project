# 答辩 PPT 与讲稿

**定稿为第 28 版（作者 2027-01-02 确认）。** 答辩时用交付目录里的副本：[08_final_delivery/02_defense/](../../08_final_delivery/02_defense/)。

| 位置 | 内容 |
|---|---|
| `答辩PPT_v28.pptx` | 定稿，共 19 页：17 页正式页加 2 页备查页（第 18 页在线失效检测验证、第 19 页奖励函数与训练设置）；备注为讲稿正文 |
| [讲稿_v28.md](讲稿_v28.md) | 定稿讲稿，文末有时间安排、删减顺序与追问答法 |
| `build/v28/build28.py` | 生成第 28 版的脚本：`python build28.py 源.pptx 目标.pptx 讲稿.md`，源文件为 `history/答辩PPT_v21.pptx`（作者 2026-12-31 用 WPS 保存的第 20 版） |
| `build/v20/` | 第 20 版的构建代码，页面主体由它生成 |
| `figs/` | 配图、动画与嵌入视频；`defense_fig_data.json` 是页面数字的来源 |
| [history/](history/README.md) | 第 20、21、27 版，以及各版设计说明与审查记录；其余旧版已清理，可从 Git 标签找回 |
| `prep/` | 备答材料的本地源目录，内容与[公开副本](../../08_final_delivery/03_defense_prep/README.md)一致 |

- 第 12 页两段、第 14 页一段视频，设为进页自动播放、循环，尚未经放映验证。
- 换版时一起更新：pptx、PDF、讲稿、备注、备答材料页码、[校验清单](../../08_final_delivery/MANIFEST.md)。
