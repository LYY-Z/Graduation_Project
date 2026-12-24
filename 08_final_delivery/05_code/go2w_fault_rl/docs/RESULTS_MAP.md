# 运行名、模型键、评测任务与论文内容的对应

本表只说明"哪组运行和任务行对应论文的哪类结果"，不含任何结果数字。来源：`configs/train_queue.txt`、`configs/eval/cm_models.txt`、`configs/eval/checkpoint_registry.tsv`（全部评测结束后的版本）、`configs/eval/*_snapshot.txt`、`04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md`。

图号、表号以论文第五版源稿为准（全部图表与脚本、数据的对应见 `README.md` 第 7 节）。"未进论文"表示论文正文没有对应的图表或数字。

## 1 命名规则

- 运行名：`go2w_r18<网络><变体>_s<种子>`，如 `go2w_r18lsc_s2`。运行目录 `runs/unitree_go2w_custom/<时间戳>_<运行名>/`，启动日志 `runs/_console/<运行名>.log`。
- 模型键：`R18<网络大写>[S<种子>]<迭代数>`，种子 1 省略 `S1`。例：`R18PHC9999` = 整机网络种子 1 第 9999 次迭代；`R18LSCS210000` = 共享网络种子 2 第 10000 次迭代；`R18PHCL23499`、`R18MSYML23499` = 种子 1 的 23500 次迭代长训练。键到"运行名、检查点文件"的映射在 `configs/eval/cm_models.txt`（格式 `键|运行名|算法|模式|检查点`）。
- 10000 次迭代的训练最后一个检查点是 `model_9999.pt`，23500 次的是 `model_23499.pt`；读点"10000"在前者指 9999。
- 读点任务 id：`G1W_<模型键>_<分块>`，分块为 `fa0 fb0 k10 w20 main0 main1 main2 main3 main4`（开发集 9 块）；`P1TW_<组合名>_<模型键>` 为专门组合的镜像配对评测（5 行）。每个读点共 14 行。
- 积压评测 id：`EQ_<项目>_...`，标签见第 3 节。

## 2 训练运行

| 论文内容 | 网络 | 运行名 | 迭代数 | 读点模型键（开发集） | 论文图表 |
|---|---|---|---|---|---|
| 主对比（10000 次迭代读点） | 整机 | `go2w_r18phc_s1`、`_s2`、`_s4`（有效）；`_s3`、`_s5`（判为表现性无效，不进入比较） | s1、s2：10000；s3–s5：23500（s3、s5 在判定后停止） | `R18PHC9999`、`R18PHCS29999`、`R18PHCS410000`；无效：`R18PHCS310000`、`R18PHCS510000` | 图 5-1、5-2，表 5-1；无效运行只在 5.1 节说明 |
| 同上 | 对称 | `go2w_r18msym_s1`–`_s4` | s1、s2：14500；s3、s4：23500 | `R18MSYM10000`、`R18MSYMS210000`、`R18MSYMS310000`、`R18MSYMS410000` | 图 5-1、5-2，表 5-1（表 5-3 的对照行） |
| 同上 | 共享 | `go2w_r18lsc_s1`–`_s4` | s1：14500；s2–s4：23500 | `R18LSC10000`、`R18LSCS210000`、`R18LSCS310000`、`R18LSCS410000` | 图 5-1、5-2，表 5-1（表 5-3、5-4 的对照行） |
| 长训练读点（5000、10000、14500、19000、23499） | 整机 | `go2w_r18phc23_s1`、`go2w_r18phc_s4` | 23500 | `R18PHCL*`、`R18PHCS4*` | 图 5-3、5.4 节 |
| 同上 | 对称 | `go2w_r18msym23_s1`、`_s3`、`_s4` | 23500 | `R18MSYML*`、`R18MSYMS3*`、`R18MSYMS4*` | 图 5-3、5.4 节 |
| 同上 | 共享 | `go2w_r18lsc_s2`、`_s3`、`_s4` | 23500 | `R18LSCS2*`、`R18LSCS3*`、`R18LSCS4*` | 图 5-3、5.4 节 |
| 公平对照 | a1 | `go2w_r18a1_s1`–`_s3` | 10000 | `R18A1S1*`、`R18A1S2*`、`R18A1S3*`（读点 5000、9999） | 表 5-3 |
| 消融：无前后换位（只取消后腿的前后换位） | 共享 + `GRAM_LS_FIXED` | `go2w_r18lscfix_s1`–`_s3` | 10000 | `R18LSCFXS1*`–`S3*` | 表 5-4 |
| 消融：无前后腿标志位 | 共享 + `GRAM_LS_NOBIT` | `go2w_r18lscnobit_s1`、`_s2` | 10000 | `R18LSCNBS1*`、`S2*` | 表 5-4 |
| 消融：训练失效个数分布 | 共享 + `GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25` | `go2w_r18lsckp_s1` | 10000 | `R18LSCKPS1*` | 未进论文 |
| 文献方法对照臂（同一基础上的已有读数） | — | `go2w_r18aug_s1`、`_mml_`、`_panc_`、`_panc23_`、`_plrk_` 等 | — | `R18AUG*`、`R18MML*`、`R18PANC*`、`R18PANCL*`、`R18PLRK*` | 5.7 节正文只引用 `R18PANCL23499`（`go2w_r18panc23_s1`，1 个种子）；其余未进论文 |

说明：
- 有效性结论（哪些种子有效）见 `configs/readout_inputs/VALIDITY_LOG.txt`；判定程序是 `scripts/readout/validity.py`。
- 公平对照与三组消融的 9 个训练全部完成并判为有效（`configs/readout_inputs/VALIDITY_LOG.txt`）；论文取第 9999 次迭代的检查点，即 10000 次训练的最后一个。
- 文献方法对照臂用到的开关（`GRAM_SYM_AUG`、`GRAM_PAN*`、`GRAM_FF_PLR*` 等）属于 `SWITCHES.md` 第 4 节，代码在训练树中，本包没有为它们单独整理配置。

## 3 评测任务

| 论文内容 | 任务行来源 | 标签或 id 前缀 | 模式 | 代码树 | 论文图表 |
|---|---|---|---|---|---|
| 开发集读数（各表的主数据） | `configs/eval/readpoint_jobs_R18_snapshot.txt` | `G1W_<键>_<块>`（936 行） | `dep` | eval_tree | 图 5-1 至 5-3，表 5-1、5-3、5-4 |
| 专门组合的镜像配对评测 | 同上 | `P1TW_*`（495 行） | `dep` | eval_tree | 未进论文 |
| 镜像组合核对（B3） | `configs/eval/evalq_jobs_snapshot.txt` | 标签 `B3`（81 行） | `dep`，失效组合换成镜像 | eval_tree | 未进论文 |
| 标志延迟、误报、检测器闭环（B4，整机与共享网络） | 同上 | 标签 `B4`（28 行） | `deto:2,deto:5,deto:10,fa,det` | eval_tree | 图 5-4，表 5-5 |
| 同上（对称网络） | 同上；`configs/eval/b4_phase2_jobs.txt` | 标签 `B4P_msym`（14 行） | 同上 | b4 副本树 | 图 5-4，表 5-5 |
| 标志漏报、同腿错位、镜像错位 | 同上 | 标签 `B4P_flags`（126 行） | `deto:0` + `W_FLAG_DROP` / `W_FLAG_SWAP` | b4 副本树 | 表 5-5 |
| 敏感性：失效时刻、力矩上限、被动阻力、指令网格（B5） | `configs/eval/evalq_jobs_snapshot.txt` | 标签 `B5`（378 行）；条件名 `ONS1 ONS500 TLIM075 TLIM150 PAS00 PAS0410 CGRID` | `dep` | eval_tree | 表 5-6（固定指令网格 `CGRID` 未列入） |
| 测试集 | `configs/eval/evalq_jobs_snapshot.txt`；由 `scripts/evaluate/b7_build_valid.sh` 生成，`d3a_auto.sh` 放行 | 标签 `B7`、id 含 `_test_`（96 行，其中 `_rep_` 76 行、`_mirror_` 20 行） | `dep` | eval_tree | 表 5-2 |
| 附加评测集 | 同上 | 标签 `B7`、id 含 `_holdout_`（72 行） | `dep` | eval_tree | 未进论文 |
| 换仿真器验证 | `scripts/sim2sim/models.json`（11 个模型）、`dev_classes.txt` | — | — | MuJoCo | 表 5-6 的 MuJoCo 一行 |
| 录像 | 标签 `VID`（54 行） | — | — | video 副本树 | — |

快照里其余标签（`SMOKE_*`、`M1c`、`M1d`、`M1d2`、`P2TEST_*`）是冒烟与补丁测试，不进入论文结果。读点快照另有 `P34F_*`、`A3M_*` 共 25 行，属未进论文的探索性评测。行数为全部评测结束后第二次取回时的计数。

## 4 检查点登记表

`configs/eval/checkpoint_registry.tsv`：读数程序登记的"模型键 → 检查点路径、字节数、md5、网络、种子、读点、状态"。它是最终读数时的版本（80 条），可在发布检查点时用来核对文件。

## 5 读数程序的输出表与论文图表

读数程序 `scripts/readout/final_readout/ro_readout.py` 输出 `T01`–`T16` 等表（每张有 `.csv` 和 `.md`）。表中"普通网络、普通加对称、四腿共用、不对齐"即论文的"整机网络、对称网络、共享网络、无前后换位"。

| 输出表 | 内容 | 论文图表 |
|---|---|---|
| `T00_manifest` | 各运行、种子、读点及有效性 | 5.1 节 |
| `T01_main10000_values`、`T02*` | 第 10000 次迭代逐种子数值与主比较 | 图 5-1，表 5-1 |
| `T03_long_values`、`T03b`、`T03c` | 长训练各读点 | 图 5-3，5.4 节 |
| `T05*` | 存活率与行驶成功率 | 图 5-2，5.3 节 |
| `T06_t3_values`、`T06b` | 公平对照 | 表 5-3 |
| `T07_ablation_values`、`T08`、`T09` | 两种消融 | 表 5-4 |
| `T10_t5b`、`T11*` | 失效个数分布变体、镜像组合核对 | 未进论文 |
| `T12*` | 失效标志延迟、误报、漏报、错位、检测器闭环 | 图 5-4，表 5-5 |
| `T13*` | 敏感性 | 表 5-6 |
| `T14_b7_test_values`、`T14b` | 测试集 | 表 5-2 |
| `T14c_b7_heldout_values` | 附加评测集 | 未进论文 |
| `T15_b6_literature` | 文献方法对照 | 5.7 节正文 |
| `T16_invalid_runs` | 无效运行 | 5.1 节 |
