# 入口四：作图

| 文件 | 原位置（毕业设计仓库） | 作用 |
|---|---|---|
| `make_ch345_figs.py` | `07_thesis/thesis_draft/figs/` | 论文插图。`python make_ch345_figs.py [前缀...]`，输出 600 dpi PNG；输出目录由环境变量 `FIG_OUT` 指定（须已存在），不设时写到脚本所在目录；`FIG_DATA` 改数据文件 |
| `fig_data.json` | `07_thesis/thesis_draft/v5_filled_final/figs/` | 数据图的全部数字。第 5 章各节由填数脚本从读数表取出，每节的 `_source` 写明来源表；图 5-1、5-2、5-4、5-5 的数字已与最终读数逐个比对，全部相符 |

前缀与论文图号不同，对应关系见包根目录 `README.md` 第 7 节。重画论文第 3–5 章数据图与示意图（图 5-3 除外），在包根目录运行：

```bash
mkdir -p ../figs_out                 # 放在包外，避免图片进入包内
FIG_OUT=../figs_out python scripts/plot/make_ch345_figs.py fig1-1 fig3-1 fig3-2 fig3-3 fig3-4 fig4 fig5-1 fig5-3 fig5-7 fig5-8
```

- `fig5-9`（论文图 5-3）需要录像关键帧与 `V1_k3main_steps.csv`，未随包提供；不带前缀运行会在这一张停下报错，其他图已先画完。
- `fig2-2`、`fig3-5`、`fig5-2`、`fig5-4`、`fig5-5`、`fig5-6` 是论文第五版没有采用的图。
- `fig_data.json` 开头的"说明"是源文件的原话，写的是填数前的状态；本文件已含实验结果。其中 `fix` 键的"未对齐的共享网络"即"无前后换位的共享网络"。

## 第 3、4 章图中数字的出处

| 图（作图前缀） | 图上内容 | 出处 |
|---|---|---|
| `fig3-1` | 电机编号 = 类型 × 4 + 腿号；示例失效组合为电机 0、10、13 | 编号规则见包根目录 `README.md` 第 10 节；示例为作图时选定，不是实验结果 |
| `fig3-2` | k=1–4 的开发集、测试集和其余镜像类的类数（其余镜像类含留出集 216 类） | `scripts/evaluate/p0_sets.py` 用固定随机种子生成 |
| `fig3-3` | 回合 20 s = 1000 步，第 250 步失效，速度检查窗口为第 300 至 998 步 | 任务行的 `W_ONSET=250`；`scripts/sim2sim/sim.py` 的 `T_EP`、`WIN` |
| `fig4-1` | 三种网络的输入维数、参数量 | 包根目录 `README.md` 第 5.1 节的表；实现见 `gram_actor_critic.py`、`legshare.py` |
| `fig4-2` | 四个视角的腿序重排与前后腿标志 | `src/train_tree/source/algs/gram/legshare.py` |

脚本文件头和 `fig_data.json` 提到的 `SOURCES.md` 是作图过程的工作记录，未随包提供；仍有用的出处已并入上表。

依赖：matplotlib ≥ 3.6，Windows 字体 SimSun 与 Times New Roman（见脚本文件头）。
