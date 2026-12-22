# 运行名、模型键、评测任务与论文内容的对应

本表只说明"哪组运行和任务行对应论文的哪类结果"，不含任何结果数字。来源：`configs/train_queue.txt`、`configs/eval/cm_models.txt`、`configs/eval/checkpoint_registry.tsv`（取回时刻的快照）、`configs/eval/*_snapshot.txt`、`04_research/method_design/closing_plan_reviews/FREEZE_RECORD_2026-12-21.md`。

**表号一栏未填**：论文第五章表格编号尚在定稿，定稿后把表号补进最后一列。

## 1 命名规则

- 运行名：`go2w_r18<网络><变体>_s<种子>`，如 `go2w_r18lsc_s2`。运行目录 `runs/unitree_go2w_custom/<时间戳>_<运行名>/`，启动日志 `runs/_console/<运行名>.log`。
- 模型键：`R18<网络大写>[S<种子>]<迭代数>`，种子 1 省略 `S1`。例：`R18PHC9999` = 整机网络种子 1 第 9999 次迭代；`R18LSCS210000` = 共享网络种子 2 第 10000 次迭代；`R18PHCL23499`、`R18MSYML23499` = 种子 1 的 23500 次迭代长训练。键到"运行名、检查点文件"的映射在 `configs/eval/cm_models.txt`（格式 `键|运行名|算法|模式|检查点`）。
- 10000 次迭代的训练最后一个检查点是 `model_9999.pt`，23500 次的是 `model_23499.pt`；读点"10000"在前者指 9999。
- 读点任务 id：`G1W_<模型键>_<分块>`，分块为 `fa0 fb0 k10 w20 main0 main1 main2 main3 main4`（开发集 9 块）；`P1TW_<组合名>_<模型键>` 为专门组合的镜像配对评测（5 行）。每个读点共 14 行。
- 积压评测 id：`EQ_<项目>_...`，标签见第 3 节。

## 2 训练运行

| 论文内容 | 网络 | 运行名 | 迭代数 | 读点模型键（开发集） | 表号 |
|---|---|---|---|---|---|
| 主对比（10000 次迭代读点） | 整机 | `go2w_r18phc_s1`、`_s2`、`_s4`（有效）；`_s3`、`_s5`（判为表现性无效，附录） | s1、s2：10000；s3–s5：23500（s3、s5 在判定后停止） | `R18PHC9999`、`R18PHCS29999`、`R18PHCS410000`；无效：`R18PHCS310000`、`R18PHCS510000` | 待填 |
| 同上 | 对称 | `go2w_r18msym_s1`–`_s4` | s1、s2：14500；s3、s4：23500 | `R18MSYM10000`、`R18MSYMS210000`、`R18MSYMS310000`、`R18MSYMS410000` | 待填 |
| 同上 | 共享 | `go2w_r18lsc_s1`–`_s4` | s1：14500；s2–s4：23500 | `R18LSC10000`、`R18LSCS210000`、`R18LSCS310000`、`R18LSCS410000` | 待填 |
| 长训练读点（5000、10000、14500、19000、23499） | 整机 | `go2w_r18phc23_s1`、`go2w_r18phc_s4` | 23500 | `R18PHCL*`、`R18PHCS4*` | 待填 |
| 同上 | 对称 | `go2w_r18msym23_s1`、`_s3`、`_s4` | 23500 | `R18MSYML*`、`R18MSYMS3*`、`R18MSYMS4*` | 待填 |
| 同上 | 共享 | `go2w_r18lsc_s2`、`_s3`、`_s4` | 23500 | `R18LSCS2*`、`R18LSCS3*`、`R18LSCS4*` | 待填 |
| 公平对照 | a1 | `go2w_r18a1_s1`–`_s3` | 10000 | `R18A1S1*`、`R18A1S2*`、`R18A1S3*`（读点 5000、9999） | 待填 |
| 消融：不做观测对齐 | 共享 + `GRAM_LS_FIXED` | `go2w_r18lscfix_s1`–`_s3` | 10000 | `R18LSCFXS1*`–`S3*` | 待填 |
| 消融：无前后标志 | 共享 + `GRAM_LS_NOBIT` | `go2w_r18lscnobit_s1`、`_s2` | 10000 | `R18LSCNBS1*`、`S2*` | 待填 |
| 消融：训练失效个数分布 | 共享 + `GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25` | `go2w_r18lsckp_s1` | 10000 | `R18LSCKPS1*` | 待填 |
| 文献方法对照臂（同一基础上的已有读数） | — | `go2w_r18aug_s1`、`_mml_`、`_panc_`、`_panc23_`、`_plrk_` 等 | — | `R18AUG*`、`R18MML*`、`R18PANC*`、`R18PANCL*`、`R18PLRK*` | 待填 |

说明：
- 有效性结论（哪些种子有效）取自冻结记录，不是本包代码的输出；判定程序是 `scripts/readout/validity.py`。
- 取回时公平对照 s2、s3 刚启动，三组消融尚在排队；它们的模型键以队列文件第 5 列为准。
- 文献方法对照臂用到的开关（`GRAM_SYM_AUG`、`GRAM_PAN*`、`GRAM_FF_PLR*` 等）属于 `SWITCHES.md` 第 4 节，代码在训练树中，本包没有为它们单独整理配置。

## 3 评测任务

| 论文内容 | 任务行来源 | 标签或 id 前缀 | 模式 | 代码树 | 表号 |
|---|---|---|---|---|---|
| 开发集读数（各表的主数据） | `configs/eval/readpoint_jobs_R18_snapshot.txt` | `G1W_<键>_<块>`（783 行） | `dep` | eval_tree | 待填 |
| 专门组合的镜像配对评测 | 同上 | `P1TW_*`（410 行） | `dep` | eval_tree | 待填 |
| 镜像组合核对（B3） | `configs/eval/evalq_jobs_snapshot.txt` | 标签 `B3`（81 行） | `dep`，失效组合换成镜像 | eval_tree | 待填 |
| 标志延迟、误报、检测器闭环（B4，整机与共享网络） | 同上 | 标签 `B4`（28 行） | `deto:2,deto:5,deto:10,fa,det` | eval_tree | 待填 |
| 同上（对称网络） | 同上；`configs/eval/b4_phase2_jobs.txt` | 标签 `B4P_msym`（14 行） | 同上 | b4 副本树 | 待填 |
| 标志漏报、同腿错位、镜像错位 | 同上 | 标签 `B4P_flags`（126 行） | `deto:0` + `W_FLAG_DROP` / `W_FLAG_SWAP` | b4 副本树 | 待填 |
| 敏感性：失效时刻、力矩上限、被动阻力、指令网格（B5） | `configs/eval/evalq_jobs_snapshot.txt` | 标签 `B5`（378 行）；条件名 `ONS1 ONS500 TLIM075 TLIM150 PAS00 PAS0410 CGRID` | `dep` | eval_tree | 待填 |
| 测试集、附加评测集 | 取回时尚未生成任务行（排队器在主对比解封前拒绝测试集任务）；评测集定义在 `scripts/evaluate/p0_sets.py` | — | — | — | 待填 |
| 换仿真器验证 | `scripts/sim2sim/models.json`（11 个模型）、`dev_classes.txt` | — | — | MuJoCo | 待填 |
| 录像 | 标签 `VID`（23 行） | — | — | video 副本树 | — |

快照里其余标签（`SMOKE_*`、`M1c`、`M1d`、`M1d2`、`P2TEST_*`）是冒烟与补丁测试，不进入论文结果。行数是取回时刻的计数，之后还会增加。

## 4 检查点登记表

`configs/eval/checkpoint_registry.tsv`：读数程序登记的"模型键 → 检查点路径、字节数、md5、网络、种子、读点、状态"。它是取回时刻的快照（62 条），可在发布检查点时用来核对文件。
