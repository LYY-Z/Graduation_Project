# 论文插图

## 重画

    python make_ch345_figs.py            # 全部
    python make_ch345_figs.py fig5 fig4-1   # 按文件名前缀挑选

需要 matplotlib ≥ 3.6（中西文字体逐字回退），Windows 字体宋体与 Times New Roman。
画布宽 13.97 cm（版心内），合稿时按 1:1 插入，图内最小字号 9 磅（小五号）。输出 600 dpi PNG。
脚本运行时检查文字是否超出框或画布、是否小于 9 磅，有问题打印 WARN。

网络名称在脚本的 `NAME` 字典里（当前：整机网络 / 对称网络 / 共享网络，取自 `v4_staging/STYLE_NOTES.md`；“失效”“迭代”“部署条件向量”“前后腿标志位”“附加评测集”“判别阈值”等术语同此）；示意图中少数框内文字直接写在各函数里，改名时一并搜索。

## 数据来源

数据图的数字全部在 `fig_data.json`，换数据只改该文件。各数字在仓库记录中的出处见 `SOURCES.md` 同名小节。

| 图文件 | 类型 | 数据 / 依据 |
|---|---|---|
| fig1-1_roadmap | 新增，技术路线图 | 论文章节结构，无实验数据 |
| fig2-2_ppo_loop | 新增，PPO 训练流程 | 第 2 章公式、第 4 章 PPO 超参数表 |
| fig3-1_robot_motors | 重画 | `fig3_1_fault_example`；编号规则见第 3 章 |
| fig3-2_dataset_split | 数据图 | `fig3_2_split` |
| fig3-3_eval_timeline | 重画 | 第 3 章评测流程 |
| fig3-4_fault_scene | 新增，失效场景示意 | 第 3 章失效模型；机器人侧视为自绘简图，非比例 |
| fig3-5_train_eval_flow | 新增，训练与评测流程 | 第 3、4 章 |
| fig4-1_three_policies | 重画 | 第 4 章各网络公式与参数量表 |
| fig4-2_leg_views | 重画 | 第 4 章视角变换 |
| fig4-3_system | 新增，系统总体框图 | 第 3 章控制接口、第 4 章训练设置 |
| fig5-1_capability_map | 数据图 | `fig5_1_capability` |
| fig5-2_bars10000 | 数据图 | `fig5_2_bars` |
| fig5-3_longrun | 数据图（两分图同一刻度，纵轴从 0.2 起） | `fig5_3_longrun` |
| fig5-4_probe_design | 示意 | 试探设计（数字写在脚本内） |
| fig5-5_probe_result | 数据图 | `fig5_5_probe` |
| fig5-6_aligned_vs_fixed | 数据图 | `fig5_6_align` |

其余 fig1_elements、fig2_networks、fig3_funnel、fig4_map、fig5_coverage、fig6–fig9、go2w_joint_map 是论文不引用的旧图，未重画。

数据图的原始记录文件（相对仓库根目录；逐格行号见 `SOURCES.md`）：

| 图 | 原始记录 |
|---|---|
| 3-2 | `05_experiments/capability_map/cause_analysis_2026-12-07.CN.md` §7.51.1 |
| 5-1、5-2、5-3 | 同上文件的能力地图、双种子与长训练读数表 |
| 5-5、5-6 | `05_experiments/capability_map/p34_results_2026-12-18/p34_read_batch1.txt`、`p34_read_batch2.txt`；`04_research/method_design/probe_unseen_combos_2026-12-18.CN.md` §9 |

## 从图内移出的说明（需要写进源稿的图题下“注：”行）

图内不再放说明性长句。合稿脚本把图后紧接的 `注：……` 段落排成五号宋体。建议写法：

| 图 | 建议的注 |
|---|---|
| 3-2 | 注：各集合以左右镜像等价类为单位划分，每类只评测一个固定的代表组合；集合在实验开始前用固定随机种子一次抽定。 |
| 3-3 | 注：评测中速度指令在回合内不重采样。 |
| 3-4 | 注：机器人侧视图为示意，未按比例；只画出两条腿。 |
| 4-2 | 注：槽位指各类关节量内部的腿顺序；上下文中的 12 个关节零偏和 16 个失效标志同步重排；着色格为本腿所在槽位。 |
| 5-1 | 注：开发集（357 类），第 10000 次迭代（整机网络取第 9999 次迭代）；各点为该失效电机数下各类行驶成功率的平均；失效电机加被动阻力（η = 0.2 N·m·s/rad，F = 0.5 N·m）。 |
| 5-2 | 注：柱高为两个种子的均值，圆点为单个种子；开发集，第 10000 次迭代（整机网络取第 9999 次迭代）。 |
| 5-3 | 注：每条曲线为一次训练；共享网络种子 1 只训练到 14500 次迭代（末点为第 14499 次迭代）；两分图刻度相同，纵轴不从 0 开始。 |
| 5-5 | 注：每组柱为一次训练（种子 1，10000 次迭代）；“留出乙”表示训练时不给乙折。 |
| 5-6 | 注：（a）每个组合取训练时未见它的模型的行驶成功率后在集合内平均；（b）浅灰带为 ±0.05。 |

## 插入新增图的写法

    ![技术路线](figs/fig1-1_roadmap.png){#fig:c1-roadmap}
    ![PPO 训练流程](figs/fig2-2_ppo_loop.png){#fig:c2-ppo}
    ![电机失效场景示意](figs/fig3-4_fault_scene.png){#fig:c3-scene}
    ![训练与评测流程](figs/fig3-5_train_eval_flow.png){#fig:c3-flow}
    ![系统总体框图](figs/fig4-3_system.png){#fig:c4-system}

编号由脚本按出现顺序自动给出，文件名里的序号只是文件名。
