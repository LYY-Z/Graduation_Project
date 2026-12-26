# 最终结果目录说明

**取数以 [`readout_2026-12-23d/`](readout_2026-12-23d/H_summary.md) 为准**，`LATEST.txt` 指向它。对外使用的整理版是[结果摘要](../../08_final_delivery/06_results/结果摘要.md)，数字与论文第 5 章各表一致。

## 各次读数

六个读数目录由同一套读数程序先后生成，区别在于当时已完成的评测数量。后一次在前一次基础上补数据，已有数值没有改动，变动的格子都是“待数据”变为有数（见各目录的 `DIFF_vs_previous.txt`；23c 到 23d 改动为 0）。读数目录由脚本生成，不手改。

| 目录 | 时间 | 打开的评测文件 | 相对前一次新增 |
|---|---|---|---|
| `readout_2026-12-22a/` | 12-22 18:31 | 984 | 第一次正式读数：主对比、长训练 |
| `readout_2026-12-22b/` | 12-22 19:07 | 993 | 整机网络种子 4 第 23499 次迭代等 |
| `readout_2026-12-23a/` | 12-23 09:52 | 1350 | 统一输入对照、无前后换位、测试集与留出集等 |
| `readout_2026-12-23b/` | 12-23 10:44 | 1386 | 无前后腿标志位种子 2、部分敏感性数据 |
| `readout_2026-12-23c/` | 12-23 12:25 | 1458 | 提高失效 4 个电机抽样比例的变体、部分敏感性数据 |
| **`readout_2026-12-23d/`** | 12-23 17:37 | 1656 | 其余敏感性数据；**全部批次读完，最终读数** |

每个目录先看 `H_summary.md`（假设与类别）和 `ALL_TABLES.md`（全部表格）；`T` 开头的文件逐表给出 csv 与 md。论文图表与各表的对应关系见 [RESULTS_MAP](../../03_code/go2w_fault_rl/docs/RESULTS_MAP.md)。

## 其他文件

| 文件 | 内容 |
|---|---|
| [RESULTS_DIGEST.CN.md](RESULTS_DIGEST.CN.md) | 判读记录：第一至八节写于 22b，第九节为 12-23 的更新 |
| [favourable_analysis/](favourable_analysis/FAVOURABLE_FINDINGS.CN.md) | 补充统计；逐类计数以[更正](favourable_analysis/CORRECTION_per_class_counts.md)为准 |
| `sync_readout.sh` | 从服务器取回读数目录的脚本 |

MuJoCo 验证的结果不在本目录，见 [RESULTS_sim2sim](../sim2sim_mujoco_2026-12-22/RESULTS_sim2sim.CN.md)。
