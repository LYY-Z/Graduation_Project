# 05 实验记录

训练与评测已于 2026-12-23 全部完成。论文与答辩的数字取自 [final_results/](final_results/README.md)。模型权重和逐回合原始数据不入库。

## 论文所用的结果

| 位置 | 内容 | 对应论文 |
|---|---|---|
| [final_results/](final_results/README.md) | 各次读数与补充统计；最终读数为 `readout_2026-12-23d/` | 第 5 章 |
| [sim2sim_mujoco_2026-12-22/](sim2sim_mujoco_2026-12-22/README.md) | 换仿真器（MuJoCo）验证：方案、代码、[结果](sim2sim_mujoco_2026-12-22/RESULTS_sim2sim.CN.md) | 5.6.3 节 |
| `capability_map/g35_seed3_2026-12-21/` | 收尾实验的代码、测试与数据备份，对应[收尾方案](../04_research/method_design/thesis_closing_experiments_2026-12-21.CN.md) | 第 5 章 |
| [capability_map/closing_reanalysis_2026-12-21/](capability_map/closing_reanalysis_2026-12-21/RESULTS.CN.md) | 收尾阶段对已有数据的离线重算 | 主指标口径的依据 |

## 过程记录（已停止，仅存档）

| 位置 | 内容 |
|---|---|
| [capability_map/cause_analysis_2026-12-07.CN.md](capability_map/cause_analysis_2026-12-07.CN.md) | 逐步实验主记录：从成因分析到共享网络 |
| [capability_map.CN.md](capability_map.CN.md) | 能力地图：原生与 GRAM 系列在各类扰动下的剂量曲线；表和图在 `capability_map/` |
| `capability_map/p0_results_2026-12-11/`、`p34_results_2026-12-18/` | 早期对照与未见失效组合试探的结果 |
| [wheel_leg_redundancy.CN.md](wheel_leg_redundancy.CN.md) | 轮足冗余容错：坏腿自己的轮子能否顶替失效关节（路线已退出主线） |
| [gram_reproduction.CN.md](gram_reproduction.CN.md) | GRAM 复现记录 |
| [go2w_port.CN.md](go2w_port.CN.md) | 把 GRAM 环境从 Go2 移植到 Go2-W |
| [baselines/moe_ft_port.CN.md](baselines/moe_ft_port.CN.md) | 对照方法 MoE-FT 的移植可行性记录（没有正式训练） |

## 服务器

| 位置 | 内容 |
|---|---|
| [server/inventory.CN.md](server/inventory.CN.md) | 服务器盘点：GPU、磁盘、已有环境（不含密码） |
| [server/gram_compatibility.CN.md](server/gram_compatibility.CN.md) | GRAM 在服务器上的兼容性测试 |
| [server_migration_2026-12-24/VERIFY_REPORT.CN.md](server_migration_2026-12-24/VERIFY_REPORT.CN.md) | 数据迁移核对：全量校验，并在新位置重跑评测、训练与读数 |

## 实机相关调研（未开展实机实验，供后续工作参考）

| 位置 | 内容 |
|---|---|
| [go2w_feasibility.CN.md](go2w_feasibility.CN.md) | 实机软件链可行性：lowcmd、robot_lab、rl_sar |
| [go2w_onboard_compute.CN.md](go2w_onboard_compute.CN.md) | 机载算力能否运行 MPC 与强化学习推理 |
| [go2w_mpc_opensource.CN.md](go2w_mpc_opensource.CN.md) | Go2-W MPC 开源实现调研 |
| [lab_requirements.CN.md](lab_requirements.CN.md) | 实机实验条件清单（吊架、场地、安全）；没有完成确认 |

更早已关闭路线的记录（创新验证、FLAIR、UR7e）在 [99_archive/05_experiments/](../99_archive/05_experiments/)。

记录要求：写明目的、代码版本（仓库与提交号）、环境、命令或配置、结果文件、结论与边界。
