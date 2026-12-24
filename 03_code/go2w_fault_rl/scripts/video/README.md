# 入口六：录像

| 文件 | 服务器原位置 | 作用 |
|---|---|---|
| `run_all.sh` | `tmp/g35/video/` | 一键流程：`run_all.sh <标签> <种子，如 1,2>`；`STYLE=v2` 为答辩版式。选类与模型 → 轨迹任务 → 选回合 → 回放渲染任务 → 叠字、三联视频、关键帧 |
| `vidpipe.py` | 同上 | 各步骤的实现（`perclass`、`plan`、`pick`、`post`，以及答辩版式的 `pick2`、`post2`） |
| `showcase.py`、`film.py` | 同上 | 展示视频：选类与回合、分段渲染、字幕与合成；先于它们需要 `run_all.sh` 的产物 |
| `paircheck.py` | 同上 | 比较两个轨迹文件的初始状态、指令与随机化参数是否相同（配对核对） |
| `select_classes.py`、`perclass.py` | 同上 | 选失效类与模型；逐类成功率（读已有评测输出） |
| `patch_tree.py` | 同上 | 给评测树的**副本**的 `ca_eval.py` 插入 4 处录像钩子 |
| `vid_hooks.py` | 同上 | 钩子实现（轨迹记录、回放渲染）；副本树里的同名文件见 `src/variants/video_eval/` |

录像用的是评测代码树的副本（`tmp/g35/video/gram_w_vid`），轨迹任务与原评测任务行、机器人数、种子相同，只多一个被动记录器；回放任务渲染已存的轨迹，不运行策略和物理。录像不产生论文数字。

未放入：早期的 `ca_eval_vid.py` 流程所用脚本（`scripts/cmap/vid_*.py` 等）；该文件本身保留在 `src/eval_tree/source/` 中，当前流程不使用。MuJoCo 的无失效录像见 `../sim2sim/render.py`。
