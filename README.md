# 轮足机器人多电机失效下的自适应运动控制

本科毕业设计“机器人自适应运动控制方法研究与实现”的工作仓库。课题在仿真中训练一个控制策略，使 Unitree Go2-W 轮足机器人（12 个腿电机、4 个轮电机）在行驶中任意 1 至 4 个电机突然失去力矩后，仍能保持直立并按速度指令行驶。

训练、评测、论文、答辩 PPT 与讲稿、视频和代码包均已定稿。**找任何资料先看[总导览](DOCS_INDEX.CN.md)**，当前状态见 [STATUS.CN.md](STATUS.CN.md)。（更新：2027-01-02）

## 从哪里开始看

最终成果集中在 **[08_final_delivery/](08_final_delivery/README.md)**：

| 想了解 | 打开 |
|---|---|
| 主要结果，约 5 分钟读完 | [结果摘要](08_final_delivery/06_results/结果摘要.md) |
| 完整内容 | [毕业论文 PDF](08_final_delivery/01_thesis/论文_完整版.pdf)，53 页 |
| 机器人的实际表现 | [展示成片](08_final_delivery/04_videos/展示成片.mp4)，2 分 55 秒；[三种网络的对比短片](08_final_delivery/04_videos/comparison/) |
| 答辩 PPT 与讲稿 | [PPT（PDF 版）](08_final_delivery/02_defense/答辩PPT.pdf)、[讲稿](08_final_delivery/02_defense/讲稿.md) |
| 代码与复现方法 | [代码包说明](03_code/go2w_fault_rl/README.md)、[复现层级](03_code/go2w_fault_rl/docs/REPRODUCE.md) |

## 方法

仿真平台为 Isaac Lab，训练算法为 PPO，基础代码为开源项目 GRAM。比较三种策略网络，三者的训练算法、奖励函数与失效采样相同：

| 网络 | 说明 |
|---|---|
| 共享网络（本文方法） | 四条腿共用一个腿网络；计算每条腿的指令前，先用左右镜像和前后换位把观测与失效标志重排到该腿的视角 |
| 对称网络（对照） | 整机网络，对原输入和左右镜像输入的输出取平均，使左右行为严格对称 |
| 整机网络（对照） | 一个全连接网络读取整机观测，一次输出 16 个电机的指令 |

## 主要结果

指标为**行驶成功率**：整个回合保持直立，且失效后沿指令方向的平均速度不低于指令速度的一半。下表为第 10000 次训练迭代、开发集、仿真平地场景的均值；共享网络和对称网络各 4 个随机种子，整机网络 3 个。

| 网络 | 无失效 | 失效 1 个 | 失效 2 个 | 失效 3 个 | 失效 4 个 |
|---|---|---|---|---|---|
| **共享网络** | 0.969 | **0.932** | **0.815** | **0.528** | **0.244** |
| 对称网络 | 0.979 | 0.898 | 0.735 | 0.428 | 0.172 |
| 整机网络 | 0.968 | 0.866 | 0.629 | 0.306 | 0.118 |

- **成功率更高**：失效 2 个和 3 个电机时，共享网络比对称网络高 0.079 和 0.100，各随机种子两两比较全部为正。
- **训练效率更高**：对称网络约需 3.4 至 3.9 倍的迭代次数，才能达到共享网络第 5000 次迭代的水平；训练至 23500 次迭代时，两种网络的成功率相近。
- **换测试集后结论相同**：在未参与方法选择的测试集上，失效 2 个和 3 个电机时高 0.080 和 0.130。
- **换仿真器后结论相同**：策略不重新训练，直接部署到 MuJoCo，高 0.068 和 0.090。

全部结果来自仿真平地场景；主要实验中失效标志直接给定，另做了由检测器在线给出标志的评测。

最终读数为 [`readout_2026-12-23d`](05_experiments/final_results/readout_2026-12-23d/H_summary.md)，详细判读记录见[结果记录](05_experiments/final_results/RESULTS_DIGEST.CN.md)，论文各图表对应的数据与脚本见 [RESULTS_MAP](03_code/go2w_fault_rl/docs/RESULTS_MAP.md)。

## 目录

| 目录 | 内容 |
|---|---|
| [08_final_delivery/](08_final_delivery/README.md) | 最终交付物：论文、答辩 PPT、视频、代码包、结果摘要 |
| [07_thesis/](07_thesis/README.md) | 论文源稿与合稿脚本、答辩 PPT 的构建代码、视频素材、开题报告 |
| [05_experiments/](05_experiments/README.md) | 实验记录、最终读数、MuJoCo 验证 |
| [04_research/](04_research/README.md) | 文献调研、查新、实验方案与审稿记录 |
| [03_code/](03_code/README.md) | 代码提交包 `go2w_fault_rl/`、开发期脚本、早期 UR7e 项目 |
| [02_learning/](02_learning/README.md) | 自学课程、GRAM 学习手册、平台说明、科研手册 |
| [01_papers/](01_papers/README.md) | 参考论文 |
| [06_reports/](06_reports/README.md) | 阶段汇报文档与幻灯片 |
| [99_archive/](99_archive/README.md) | 已被取代的旧材料 |

按主题查找资料用[总导览](DOCS_INDEX.CN.md)，协作规则见 [AGENTS.md](AGENTS.md)。

## 复现

代码包整理自训练服务器上实际运行的代码，包含训练、评测、读数、作图和 MuJoCo 验证的脚本，不含模型权重和原始评测数据，因此复现需要从头训练。整理后的代码包通过了文件清单自检，尚未用它重新运行训练与评测。

## 许可证与致谢

本人编写的代码以 [MIT 许可证](03_code/go2w_fault_rl/LICENSE)发布。该许可证只覆盖本人编写的部分；第三方代码、机器人模型和参考论文保留各自的许可证与版权，见[第三方声明](03_code/go2w_fault_rl/THIRD_PARTY_NOTICES.md)。

本课题建立在以下开源项目之上：

- [GRAM](https://github.com/merlresearch/gram)：基础代码与训练框架，BSD-3-Clause
- [robot_lab](https://github.com/fan-ziqi/robot_lab)：Go2-W 机器人描述与参考设置，Apache-2.0
- [Isaac Lab](https://github.com/isaac-sim/IsaacLab)：仿真与强化学习环境，BSD-3-Clause
