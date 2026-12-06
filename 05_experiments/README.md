# 05 实验记录

训练产生的模型和原始结果留在服务器 `/data3/robotic_dog/lyy_ws/gram_innov/results/`，不进仓库。已关闭路线的记录（创新验证、FLAIR、UR7e）在 [99_archive/05_experiments/](../99_archive/05_experiments/)。

| 文件 | 内容 |
|---|---|
| [capability_map.CN.md](capability_map.CN.md) | 能力地图（进行中）：原生与 GRAM 系列在各类扰动下的剂量曲线，§5 gap 清单；表和图在 `capability_map/` |
| [wheel_leg_redundancy.CN.md](wheel_leg_redundancy.CN.md) | 轮足冗余容错实验：坏腿自己的轮子能否顶替坏掉的关节，多种子数据 |
| [gram_reproduction.CN.md](gram_reproduction.CN.md) | GRAM 复现记录（论文表 III，已复现） |
| [go2w_port.CN.md](go2w_port.CN.md) | 把 GRAM 环境从 Go2 移植到 Go2-W |
| [go2w_mpc_opensource.CN.md](go2w_mpc_opensource.CN.md) | Go2-W MPC 开源实现调研 |
| [go2w_feasibility.CN.md](go2w_feasibility.CN.md) | Go2-W 实机软件链可行性：lowcmd、robot_lab、rl_sar（实机前参考） |
| [go2w_onboard_compute.CN.md](go2w_onboard_compute.CN.md) | Go2-W 机载算力能否跑 MPC 与 RL 推理（实机前参考） |
| [lab_requirements.CN.md](lab_requirements.CN.md) | 实机实验条件清单（吊架、场地、安全），待与老师确认 |
| [server/inventory.CN.md](server/inventory.CN.md) | 服务器盘点：GPU、磁盘、已有环境（不含密码） |
| [server/gram_compatibility.CN.md](server/gram_compatibility.CN.md) | GRAM 在服务器上的兼容性测试 |

记录要求：写明目的、代码版本（仓库与提交号）、环境、命令或配置、结果文件、结论与边界。
