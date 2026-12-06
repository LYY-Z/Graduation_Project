# Go2-W MPC 开源现状调研（核查日 2026-11-26）

数据来自 GitHub API / 页面抓取；星数、pushed_at 为当日值（pushed_at 即最近推送，近似最近提交）。Gitee 无法检索，**未核实**。

## 1. 直接面向 Go2-W 的 MPC
| 项目 | 星 | 许可 | 最近推送 | 说明 |
|---|---|---|---|---|
| [meisman-ucb/go2w-roll-control-mpc](https://github.com/meisman-ucb/go2w-roll-control-mpc) | 9 | 无（null） | 2026-09-08 | 即 arXiv 2606.26313（Borrelli 组，AVEC 2026）的配套代码 |
| [RayyanRafikh/wheeled-quadruped-mpc](https://github.com/RayyanRafikh/wheeled-quadruped-mpc) | 0 | 无 | 2026-11-20 | 仅 README+报告，MPC 内容未证实，不可用 |
| [TrackinBIT/Wheel_legged-Robot](https://github.com/TrackinBIT/Wheel_legged-Robot) | 31 | 无 | 2025-08-08 | MATLAB Simscape 仿真，复现论文，非 Go2-W |
| [LYHrmer/wheel-legged-control-lab](https://github.com/LYHrmer/wheel-legged-control-lab) | 0 | MIT | 2026-11-20 | 16 自由度轮足，VMC+LQR+MPC+残差 PPO，仅仿真（平台是否 Go2-W 未核实） |

要点：
- 搜 "go2w mpc"、"go2-w mpc"、"b2w mpc" 在 GitHub 无直接结果；Henry Kou 的 MPPI Wheeled Quadruped（Go2W，MuJoCo）只有项目页，**未找到仓库**。
- **2606.26313 代码**：这是规划层，不是全身控制。mpc.py 基于动态单轨（bicycle）模型，输出 [a_x, M_psi, M_theta]（纵向加速度、横摆/俯仰力矩，用于主动侧倾），IPOPT 求解（README 间接推断），仅含离线赛车线生成 + 闭环仿真（simulate.py）。16 个关节由论文里的全身 RL 策略驱动，**该 RL 策略与实机接口不在仓库内**。结论：不能直接上 Go2-W 实机，也不是腿部 MPC，无许可证，复用有法律风险。
- 另有 [kosuke-satake/go2-w_ws](https://github.com/kosuke-satake/go2-w_ws)（0 星，无许可，2026-07）仅为 Go2-W ROS2/RL 学习工作区，无 MPC。

## 2. Go2（无轮）成熟 MPC 栈
| 项目 | 星 | 许可 | 最近推送 | 实机 / 状态估计 |
|---|---|---|---|---|
| [qiayuanl/legged_control](https://github.com/qiayuanl/legged_control)（OCS2 NMPC+WBC） | 1857 | BSD-3 | 2025-02-13（已归档） | A1 实机；线性卡尔曼估计，用关节+IMU 估计基座位置速度；官方无 Go2 |
| [WeixianLin-cc/leggedcontrol_go2](https://github.com/WeixianLin-cc/leggedcontrol_go2) | 39 | BSD-3 | 2024-05-08 | 声称仿真+实机 Go2（未核实验证） |
| [bb0928/Go2_legged_control](https://github.com/bb0928/Go2_legged_control) | 4 | BSD-3 | 2025-07-15 | Go2 版 legged_control，实机情况未核实 |
| [leggedrobotics/ocs2](https://github.com/leggedrobotics/ocs2) | 1545 | BSD-3 | 2026-09-29 | 示例含 legged_robot、ballbot、mobile_manipulator；**无轮足示例** |
| [LeCAR-Lab/dial-mpc](https://github.com/LeCAR-Lab/dial-mpc)（ICRA 2025） | 1018 | Apache-2.0 | 2025-05-28 | 有 Go2 实机部署（unitree_sdk2_python）；采样式 MPC，需外部定位提供基座位置速度（ROS2 里程计 ≥50 Hz 或 Vicon）；README 无轮式 |
| [robomechanics/quad-sdk](https://github.com/robomechanics/quad-sdk) | 975 | MIT | 2025-11-25 | 原生 Spirit/Go1 类，非 Go2 原生（第三方栈集成见 darshmenon/quadruped-robotics-stack，35 星） |
| [go2-convex-mpc](https://github.com/elijah-waichong-chan/go2-convex-mpc)（CasADi+OSQP） | 138 | MIT | 2026-04-17 | 仅 MuJoCo，实机"准备中" |
| [unitreerobotics/unitree_guide](https://github.com/unitreerobotics/unitree_guide) | 644 | BSD-3 | 2024-07-22 | 官方示例，主要面向 A1/Go1，无 Go2 实机 MPC 证据 |
| [Khaledsweid1/ocs2-perceptive-mpc-go2](https://github.com/Khaledsweid1/ocs2-perceptive-mpc-go2) | 2 | Apache-2.0 | 2026-07-22 | OCS2 感知 MPC，Go2 + unitree_mujoco，仅仿真 |

Cheetah-Software 移植：GitHub 检索无 Go2 结果，**未核实**。

加轮要改什么（对 legged_control / OCS2 类栈）：
1. 模型：URDF 补 4 个轮关节，足端接触点改为轮心加滚动半径；动力学 12→16 自由度。
2. 接触：约束从"零速度站立"改为"无滑动滚动"（非完整约束，速度沿轮向），步态模式增加纯滚动。
3. 代价：加轮速/前进速度跟踪；OCS2 需改 ocs2_legged_robot 的 constraint、reference manager、状态输入维度（工作量大）。
4. 硬件接口：Go2-W 轮电机经 unitree_sdk2 低层指令控制（可行性未核实）；状态估计需融合轮速里程计，足式卡尔曼的"支撑足静止"假设对轮子不成立。

## 3. 轮足 MPC 先例
- **ETH 轮式 ANYmal**：Bjelonic 等的 [Whole-Body MPC and Online Gait Sequence Generation for Wheeled-Legged Robots](https://arxiv.org/abs/2010.06322)，基于 OCS2，**未找到该论文专用开源代码**（OCS2 主仓库无轮足示例）。
- **IIT**：[ADVRHumanoids/horizon](https://github.com/ADVRHumanoids/horizon)（86 星，许可 NOASSERTION，推送 2026-11-23），基于 CasADi 的轨迹优化框架，Centauro/Kyon 用此建模。
- **[AndrePatri/AugMPC](https://github.com/AndrePatri/AugMPC)**：39 星，GPL-2.0，推送 2026-07-18。MPC 后端是 Horizon（README 称 "Horizon-based MPC implementations"），上层 SAC/PPO 选接触序列与速度指令。验证 Centauro（零样本实机），README 称覆盖 30–120 kg 的多种构型，B2W 仅见于演示文件名（未核实），Go2/Go2-W 未提及。移植到 Go2-W 要自己写机器人模型+接口（xbot2/Isaac Sim/硬件）；依赖 ibrido-containers，GPL-2.0 有传染性。
- Diablo/Ascento：未找到开源 MPC，**未核实**。

## 4. 最短路径结论
| 路径 | 工作量粗估 | 风险 |
|---|---|---|
| A 直接可用 | 无 | **不存在**：没有 Go2-W 全身 MPC 开源实现 |
| B 用 2606.26313 代码做规划层 + 自有底层 | 1–2 周（仿真复现），实机另需底层 | 无许可证；只有单轨规划层，需自备 RL/底层控制器；与"腿部 MPC"目标不同 |
| C 改 Go2 栈加轮（legged_control 或 Go2 凸 MPC） | 约 2–4 个月（OCS2 路线）；凸 MPC 改轮约 1–2 个月（仅仿真） | OCS2 学习曲线陡；状态估计需重写；轮约束建模；实机接口未核实 |
| D 改 IIT 栈（AugMPC/Horizon） | 约 2–3 个月 | GPL、依赖重、文档少；Horizon 求解速度需验证 |
| E 从零 | 3 个月以上 | 毕设周期风险高 |

**推荐**：毕设稳妥路线为"2606.26313 单轨 MPC 作规划层 + 现成 Go2-W RL 底层策略"（若有）；若必须腿部 MPC，选 go2-convex-mpc（MIT，已含 Go2 模型）在 MuJoCo 中加轮，先仿真后实机。


## 补充：主模型直接用 GitHub API 复查（2026-11-26）

查询式：`go2w mpc`、`go2-w mpc`、`go2w`、`wheel-legged mpc`、`wheeled quadruped mpc`、`wheel legged mpc`、`b2w mpc`、`wheeled-legged mpc`（按星数排序）。

**MPC 相关（均不能直接上 Go2-W 实机）**：

| 仓库 | 星数 / 最近更新 | 内容 | 判断 |
|---|---|---|---|
| meisman-ucb/go2w-roll-control-mpc | 9 / 2026-09-08 | Go2-W 赛车论文的单轨模型 MPC | 只有规划层和仿真，无许可证 |
| TrackinBIT/Wheel_legged-Robot | 31 / 2025-08-07 | MATLAB Simscape 中轮式四足的地面反力 MPC，复现中文论文《复杂地形下轮腿复合机动平台动态运动控制》 | 个人学习项目，纯仿真，无许可证；可作 MPC 入门参考 |
| LYHrmer/wheel-legged-control-lab | 0 / 2026-11-20 | 16 自由度轮足的分层控制（VMC + LQR / 约束 MPC / 有界残差 PPO），MIT | 个人求职作品，平面教学模型，纯仿真 |
| RayyanRafikh/wheeled-quadruped-mpc | 0 | 辅助出行轮式四足设计 | 无关 |

**意外收获：Go2-W 的强化学习开源项目（对 GRAM 主线有用）**：

| 仓库 | 星数 / 最近更新 | 用途 |
|---|---|---|
| ShengqianChen/DreamWaQ_Go2W | 136 / 2026-05-12 | DreamWaQ（ICRA 2023，隐式地形想象）的 Go2-W 版，Isaac 平台。可作适应类基线，以及 Go2-W 资产与奖励的参考 |
| TrackinBIT/HIMLoco-for-Go2W | 111 / 2025-11-18 | HIMLoco（ICLR 2024，混合内部模型）的 Go2-W 版。可作适应类基线 |
| vigorlee/wave-go | 101 / 2026-11-10 | WAVE-Go：Go2-W 世界模型动作适应 |
| uwvwko-zzz/go2w-supermimic | 39 / 2026-11-12 | Go2-W 动作模仿 |

结论不变：没有可直接用于 Go2-W 实机的轮足 MPC。另外，DreamWaQ 与 HIMLoco 已有 Go2-W 开源实现，可直接作为 GRAM 主线中"历史编码器类"基线，并为 Go2-W 适配提供参考（框架版本未核对）。


## 出厂控制器能否在仿真里测（2026-12-06 核查）

**结论：否（置信度高）。** 出厂 sport 控制器（遥控器 / `SportClient` 背后的运动服务）是机载闭源服务，官方未提供可离机运行的形式；官方仿真器只暴露底层 LowCmd/LowState。要得到"传统/出厂式"基线，只能（a）真机测、（b）自建开源控制器当"类出厂"代理，或（c）用 RL 基线。

### 1. 官方文档与仓库（均为 WebFetch 已打开核实，GitHub 页面文字）
- [unitree_mujoco](https://github.com/unitreerobotics/unitree_mujoco)：原文 "Current version only supports low-level development, mainly used for sim to real verification of controller."；消息只列 LowCmd、LowState、SportModeState（后者仅是仿真器输出的位姿/速度，不是运动服务）。未提 SportClient。机器人目录含 go2、b2、b2w、go2w、h1 等，**含 go2w 模型**（目录列表经小模型摘要，已打开核实；Python 配置里只列 go2/b2/b2w/h1，C++ 注释含 go2w）。
- [unitree_ros2](https://github.com/unitreerobotics/unitree_ros2)：支持 Go2/B2/H1，未提 Go2-W；sport 控制是 `/api/sport/request` 请求/应答，说明里 Go2 sport client 为 "High level control for Go2"；未说仿真中可用。
- [unitree_rl_gym](https://github.com/unitreerobotics/unitree_rl_gym)（Go2/H1/H1_2/G1）、[unitree_rl_lab](https://github.com/unitreerobotics/unitree_rl_lab)（Go2/H1/G1-29dof）、[unitree_rl_mjlab](https://github.com/unitreerobotics/unitree_rl_mjlab)（Go2/A2/AS2/G1/R1/H1_2/H2…）、[unitree_sim_isaaclab](https://github.com/unitreerobotics/unitree_sim_isaaclab)（H2-D/R1/G1-D/G1-29dof）：均**不含 Go2-W**，均不提 sport mode；部署步骤要求先进 debug mode（关闭内置运动服务）。
- 社区侧证（仅搜索摘要）：[MyBotShop 论坛帖](https://forum.mybotshop.de/t/unitree-go2-edu-run-sdk2-examples-on-mujoco-simulator/1118) 在 unitree_mujoco 上跑高层 sport 示例；报错内容未核实。
- support.unitree.com 开发者文档为动态页面，WebFetch 只拿到标题，**未能核实**其中 sport 服务章节原文。
- 小结：Go2-W 模型仅在 unitree_mujoco 里有，且只能走底层接口；没有任何官方仿真器带运动服务。

### 2. 出厂控制器是什么、在哪跑
- 机载运行的 sport 运动服务（需 debug/释放才能用底层）；未找到官方二进制/仿真镜像分发，未找到官方对 Go2、Go2-W、B2-W 控制器类型（MPC/WBC 还是 RL）的明确声明（搜索未命中，非"官方否认"）。
- 第三方文献口径：[arXiv 2404.18225](https://arxiv.org/html/2404.18225)（已打开）称 "Go2 default controller based on NMPC, which only compared in real experiment"，作者自述、无内部细节；[arXiv 2610.04250 ROOT](https://arxiv.org/html/2610.04250)（已打开）把真机上的出厂控制器称为 "Unitree's MPC controller"。均为作者推断，不能当官方证据。

### 3. 社区替代（成熟度与是否带轮）
| 项目 | 内容 | 成熟度 | 带轮 |
|---|---|---|---|
| [robot_lab](https://github.com/fan-ziqi/robot_lab)（已打开） | Isaac Lab 扩展；任务 `RobotLab-Isaac-Velocity-Rough-Unitree-Go2W-v0`，另含 B2W 等 | 约 2.0k 星，较成熟；这是 RL 策略不是出厂控制器 | 是 |
| [go2w-roll-control-mpc](https://github.com/meisman-ucb/go2w-roll-control-mpc)（已打开）/ [arXiv 2606.26313](https://arxiv.org/pdf/2606.26313)（PDF 不可读，仅元数据） | 动力学自行车模型的高层 MPC，输出 [a_x, M_psi, M_theta]；仓库只是自行车模型仿真，9 星 2 提交，未见许可证 | 论文配套代码，非全身控制器 | 是（Go2-W 为推断） |
| MPPI Wheeled Quadruped（[页面](https://kenryhou2.github.io/projects/mppi-wheeled-quadruped/)，仅搜索摘要） | MuJoCo 全身 MPPI，加 4 路轮扭矩；是否开源未知 | 个人项目 | 是 |
| [MuJoCo iLQR MPC](https://johnzhang3.github.io/mujoco_ilqr)（[arXiv 2503.04613](https://arxiv.org/pdf/2503.04613)，仅搜索摘要） | 开源全身 MPC，Go1/Go2 | 研究代码 | 否，需自改 |
| legged_control 移植、CHAMP、Gazebo Go2 描述 | 均为有腿 Go2；未找到 Go2-W 版本 | - | 否 |
| [go2_omniverse](https://github.com/abizovnuralem/go2_omniverse)（仅搜索摘要） | Isaac Sim 里 Go2 数字孪生/键盘控制，镜像真机关节状态 | 社区 | 否 |
- 未找到把仿真器接到真机运动服务的"硬件在环"项目；孪生项目只是镜像状态，不是在仿真里跑出厂控制器。
- 未找到"复刻出厂步态"的开源实现。

### 4. 文献里的出厂控制器基线
- 找到的都是**只在真机**测：2404.18225（Go2-default，成功率，每类 10 次，障碍越野）；2610.04250（步态质量指标，每控制器 7-8 次直线行走）。
- 未找到 Go2-W / B2-W 出厂控制器作基线、且做载荷/推扰/湿滑/电机故障的论文。[MUJICA arXiv 2605.13058](https://arxiv.org/html/2605.13058)（已打开）在 Go2-W 上，但基线是 DreamWaQ+P3O 与 PPO，无出厂控制器，推/载荷/摩擦只在训练域随机化。

### 5. 可行选项与工作量（估算）
1. **真机测出厂控制器**（遥控/SportClient 加推扰、载荷、地面）：约 1-3 天，唯一真"出厂"基线，但不可复现、不能做电机故障等危险项。
2. **自建 Go2-W 开源 MPC 代理**（MuJoCo go2w 模型 + 全身 MPC/MPPI，腿用 iLQR 思路加轮项）：约 2-4 周，成熟度低，只能称"传统模型基线"，不能称出厂。
3. **RL 基线**（robot_lab Go2-W 任务，或已有 DreamWaQ/HIMLoco-Go2W）：约 2-5 天，最省力，但属于学习类。
4. 不建议：试图逆向/复刻出厂控制器（闭源、无依据，数周且无法验证）。

变更触发：若 support.unitree.com 文档明确出现仿真中的 sport 服务，或 Unitree 发布运动服务仿真镜像，则本结论失效。