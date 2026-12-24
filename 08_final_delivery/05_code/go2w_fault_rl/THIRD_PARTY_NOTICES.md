# 第三方组件与许可证

本项目自己编写和修改的部分采用 MIT 许可（`LICENSE`）。下列第三方内容保留各自的许可证与版权声明。许可证类型以包内或上游随附的许可证文件为准。

| 组件 | 来源 | 许可证 | 许可证文件 | 在包内的位置 |
|---|---|---|---|---|
| GRAM（release 1.2.1） | merlresearch/gram；Copyright (c) 2024-2025 Mitsubishi Electric Research Laboratories (MERL) | BSD-3-Clause | `upstream/original_meta/LICENSE.md`、`upstream/original_meta/LICENSES/BSD-3-Clause.md` | `src/` 中文件头带 MERL 版权行的 `.py`（多数经本项目修改）；`upstream/original_meta/`；`upstream/patches/` 的补丁文本含上游代码片段 |
| Isaac Lab（改编片段，经 GRAM 引入） | The Isaac Lab Project Developers；Copyright (c) 2022-2024 | BSD-3-Clause（文件头 SPDX 标注） | 许可证文本同上 BSD-3-Clause.md，版权行在各文件头 | `src/*/source/` 下的 `compat/rsl_rl_vecenv_v1.py`、`envs/envs_utils.py`、`eval.py`、`launcher.py`、`train.py`、`utils/cli_utils.py` |
| rsl_rl（改编片段，经 GRAM 引入） | ETH Zurich、NVIDIA CORPORATION；Copyright (c) 2021 | BSD-3-Clause（文件头 SPDX 标注） | 同上 | `src/*/source/algs/gram/` 下的 `gram_actor_critic.py`、`gram_adversary.py`、`gram_on_policy_runner.py`、`gram_ppo.py`、`gram_rollout_storage.py`，以及 `src/variants/a1_fair_control_train/` 中的 `gram_actor_critic.py` |
| Go2-W 机器人描述文件（URDF） | robot_lab v2.3.2，fan-ziqi/robot_lab；Copyright 2024-2026 Ziqi Fan；原始机器人描述来自宇树（Unitree） | Apache-2.0（robot_lab 仓库根目录的许可证；描述文件目录内没有单独的许可证文件） | `assets/go2w_description/LICENSE.robot_lab` | `assets/go2w_description/urdf/go2w_description.urdf`，未修改 |
| 由上述 URDF 生成的 MuJoCo 模型 | 同上，由 `scripts/sim2sim/build_model.py` 转换，**属修改后的衍生文件** | Apache-2.0 | 同上 | `scripts/sim2sim/model/go2w_train.xml`（文件头注明来源） |
| robot_lab 的 Go2-W 参考设置 | 同上 | Apache-2.0 | 同上 | `src/*/source/envs/go2w_assets.py` 为本项目新写，关节初值、执行器分组等设置参照 robot_lab |
| 辅助力课程（探索阶段对照，论文不使用） | 参照 VincentYu68/SymmetryCurriculumLocomotion 的做法编写 | 未随附许可证文件，使用前请查阅上游仓库 | — | `src/train_tree/source/algs/gram/yu_assist.py` |
| 优先级采样 PLR（探索阶段对照，论文不使用） | 参照 Prioritized Level Replay（ICML 2021）论文及其官方 `level_sampler.py` 的公式编写 | 未随附许可证文件，使用前请查阅上游仓库 | — | `src/train_tree/source/envs/plr_sampler.py` |
| 按任务的优势归一化与价值网络层归一化（探索阶段，论文主结果不使用） | 参照论文 TOPPO（Li 等，arXiv 2605.11473）实现 | 参照论文实现，许可证以上游仓库为准 | — | `src/train_tree/source/algs/gram/pan.py` |
| 随机关节遮蔽（探索阶段对照，论文不使用） | 参照论文 Learning Quadrupedal Locomotion with Impaired Joints Using Random Joint Masking（Kim、Shin、Kim，ICRA 2024）实现 | 参照论文实现，许可证以上游仓库为准 | — | `src/train_tree/source/algs/gram/rjf.py`、`src/eval_tree/source/algs/gram/rjf.py` |

带第三方版权头的文件，文件头均原样保留。

## 未随包提供、运行时需要的软件

Isaac Sim、Isaac Lab、rsl_rl、PyTorch、MuJoCo、NumPy、Matplotlib 等只作为依赖使用，本包不含它们的代码，各按自己的许可证使用。机器人网格文件（约 30 MB）与 USD 没有放入，获取方式见 `README.md` 第 4 节。

更详细的出处、版本与改动说明见 `THIRD_PARTY.md`。
