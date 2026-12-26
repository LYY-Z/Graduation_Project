# 论文插图（对应定稿 v5u 正文）

## 重画

    python make_ch345_figs.py                # 全部
    python make_ch345_figs.py fig5 fig4-1    # 按文件名前缀挑选

需要 matplotlib ≥ 3.6（中西文字体逐字回退，本机用 conda 环境 py39），Windows 字体宋体与 Times New Roman。
画布宽 13.97 cm（版心内），合稿时按 1:1 插入，图内最小字号 9 磅（小五号）。输出 600 dpi PNG。
脚本运行时检查文字是否超出框或画布、是否小于 9 磅，有问题打印 WARN。

第 5 章的数据图不在本目录直接重画：`build/fill_results.py` 从读数目录取数，写到 `v5_filled/figs/fig_data.json`，并把图画到 `v5_filled/figs/`。合稿时优先取该目录的同名图，本目录里的同名文件是旧版或副本。单独重画时用环境变量指定数据：

    set FIG_DATA=<thesis_draft>\v5_filled\figs\fig_data.json
    set FIG_OUT=<thesis_draft>\v5_filled\figs

网络名称在脚本的 `NAME` 字典里（整机网络 / 对称网络 / 共享网络 / 无前后换位的共享网络），术语以 `v5_staging/STYLE_NOTES.md` 为准；示意图中少数框内文字直接写在各函数里，改名时一并搜索。

## 正文引用的图（13 幅）

图号由合稿脚本按出现顺序给出；文件名里的序号只是文件名，与图号不一定相同。

| 图号 | 文件 | 图题 | 类型 | 数据 / 依据 |
|---|---|---|---|---|
| 1-1 | fig1-1_roadmap | 技术路线 | 示意 | 论文章节结构，无实验数据 |
| 3-1 | fig3-1_robot_motors | Go2-W 的 16 个电机编号与失效组合示例 | 示意 | `fig_data.json` 的 `fig3_1_fault_example`；编号规则见第 3 章 |
| 3-2 | fig3-4_fault_scene | 电机失效场景示意 | 示意 | 第 3 章失效模型；机器人侧视为自绘简图，非比例 |
| 3-3 | fig3-2_dataset_split | 失效镜像类在各评测集合中的分布 | 数据图（计数） | `fig_data.json` 的 `fig3_2_split`；“其余镜像类”675 类 = 留出集 216 类 + 未使用 459 类 |
| 3-4 | fig3-3_eval_timeline | 单个评测回合的时间线 | 示意 | 第 3 章评测流程 |
| 4-1 | fig4-1_three_policies | 三种策略网络结构示意 | 示意 | 第 4 章各网络公式与参数量 |
| 4-2 | fig4-2_leg_views | 观测对齐的视角重排与无前后换位对照 | 示意 | 第 4 章视角变换 |
| 4-3 | fig4-3_system | 系统总体框图 | 示意 | 第 3 章控制接口、第 4 章网络与系统实现 |
| 5-1 | fig5-1_capability_map | 三种网络在开发集上按失效电机数分层的行驶成功率 | 数据图 | 读数 `T01_main10000_values.csv` |
| 5-2 | fig5-7_survival | 存活率与行驶成功率的对比 | 数据图 | 读数 `T05_b1_values.csv` |
| 5-3 | fig5-9_behavior | 失效前后三种网络的行为对比 | 仿真画面与曲线 | `07_thesis/media/isaac/showcase/paper_keyframes/`（t = 4、8、15 s 帧，`V1_k3main_steps.csv`） |
| 5-4 | fig5-3_longrun | 行驶成功率随训练迭代次数的变化 | 数据图 | 读数 `T03_long_values.csv` |
| 5-5 | fig5-8_flag_delay | 失效标志延迟下的行驶成功率变化 | 数据图 | 读数 `T12_b4_values.csv`，种子 1、2 的均值 |

读数目录：`05_experiments/final_results/readout_2026-12-23d/`。逐图出处见 `SOURCES.md`。

v5o、v5p 两轮的改动：v5o 重画图 1-1、4-1、4-3、5-3、5-5（尺寸与内容变化见 `07_thesis/_night_review/W2_figs_changelog.md`）；v5p 重画图 3-3，图例“含另行评测的 216 类”改为“含留出集 216 类”，数据与尺寸不变。v5r 重画图 4-1，图内“视角:”改为全角冒号，其余不变。v5s 至 v5u 只调整图的位置和图 5-2 的题注，没有重画。旧图在 `_bak_v5n/`、`_bak_v5o/`、`_bak_v5q/`。

## 脚本能画、正文不引用的图

fig2-2_ppo_loop、fig3-5_train_eval_flow、fig5-2_bars10000、fig5-4_probe_design、fig5-5_probe_result、fig5-6_aligned_vs_fixed。

fig1_elements、fig2_networks、fig3_funnel、fig4_map、fig5_coverage、fig6–fig9（无连字符的旧文件名）、go2w_joint_map 是更早的旧图，本脚本不生成。

## 图注

图内不放说明性长句。合稿脚本把图后紧接的 `注：……` 段落排成五号宋体。定稿中图 4-2、5-1、5-2、5-3、5-4、5-5 有图注，文字以 `v5_staging/ch4.md`、`ch5.md` 为准；图 1-1、3-1 至 3-4、4-1、4-3 无图注。

插入写法：`![图题](figs/文件名.png){#fig:标签}`，标签见 `v5_staging/FIGURE_TABLE_LIST.md`。
