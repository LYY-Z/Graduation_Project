# 01 仿真器：Isaac Sim、Isaac Lab、PhysX、USD、rsl_rl 是什么，怎么叠在一起

> 面向没用过 Isaac Sim、也没系统学过强化学习的本科生。本章只回答三件事：我们的"仿真"由哪几层软件组成；时间在仿真里怎么走；这些东西在服务器的什么位置。
> 标记 【未核实】 的内容没有在代码或服务器上直接确认，不要当事实引用。

## 本章在总图里的位置

```mermaid
flowchart LR
  A[01 仿真器 你在这里] --> B[02 环境搭建]
  B --> C[03 运行 评估 可视化]
  B --> D[04 策略输入输出]
  D --> E[05 RL 与 PPO]
  E --> F[06 鲁棒与自适应]
  F --> G[07 GRAM]
  G --> H[08 我们的工作]
  C --> H
  style A fill:#ffe9a8,stroke:#b58900
```

总图见 [00_overview.CN.md](00_overview.CN.md)。

---

## 1 是什么

### 1.1 五个名词和一条依赖链

| 名词 | 一句话 | 我们用的版本（已核实：服务器 `site-packages` 的 dist-info） |
|---|---|---|
| PhysX | NVIDIA 的物理引擎，负责刚体、关节、接触、摩擦的数值求解，有 GPU 版本 | 随 Isaac Sim 5.1 提供，单独版本号【未核实】 |
| USD | Universal Scene Description，描述 3D 场景的文件格式：机器人、地面、灯光、物体都是"场景树"上的节点 | 机器人文件 `go2w_description.usd` |
| Isaac Sim | 建在 Omniverse 上的机器人仿真应用：加载 USD、调用 PhysX、渲染画面。官方说明见 [What Is Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/5.1.0/index.html) | `isaacsim 5.1.0.0` |
| Isaac Lab | 建在 Isaac Sim 上的机器人学习框架：把"场景、动作、观测、奖励、终止、随机化"组织成可配置的环境 | 发行版 2.3.2；Python 包 `isaaclab 0.54.2`、`isaaclab_tasks 0.11.12`、`isaaclab_assets 0.2.4`、`isaaclab_rl 0.4.7` |
| rsl_rl | 苏黎世联邦理工 RSL 实验室的强化学习库：PPO 算法、训练循环（runner） | `rsl_rl 2.0.0`，源码在 `/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/rsl_rl/rsl_rl`（editable 安装） |

注意版本号的两种写法：文档和代码注释写 "Isaac Lab 2.3.2"（发行版本），`pip` 里看到的是 `isaaclab 0.54.2`（Python 包版本）。二者是同一份代码。仓库里 `STATUS.CN.md` 写的 "Isaac Lab 0.54.2" 指的就是后者。

### 1.2 软件栈

```mermaid
flowchart TB
  L7[我们的补丁 w_eval w_play go2w_assets]
  L6[GRAM 官方代码 source 目录]
  L5[rsl_rl 2.0.0 PPO 与 runner]
  L4[Isaac Lab 2.3.2 环境框架与管理器]
  L3[Isaac Sim 5.1 USD 场景 渲染 Kit]
  L2[PhysX GPU 物理引擎]
  L1[PyTorch 2.7 cu128 与 CUDA 驱动 580]
  L0[GPU RTX PRO 5000 Blackwell 两张]
  L7 --> L6 --> L5 --> L4 --> L3 --> L2 --> L1 --> L0
  L4 -.张量接口.-> L1
```

- 上层调用下层。最重要的一条旁路：Isaac Lab 把物理状态直接以 **GPU 上的 PyTorch 张量**读出（关节角、速度、接触力），策略网络也在同一块 GPU 上，数据不经过 CPU。
- Python 3.11，PyTorch `2.7.0+cu128`。环境目录 `/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/`。
- GPU 为 Blackwell 架构（sm_120），这是旧代码要移植的原因之一，见 [`05_experiments/gram_reproduction.CN.md`](../../05_experiments/gram_reproduction.CN.md)。

### 1.3 GRAM 代码和 Isaac Lab 的分工

- 原作者的 GRAM 代码是在 Isaac Lab v1.0 上写的；服务器上是移植到 2.3.2 的版本（补丁见 `03_code/gram_innov/patches/repro/`），并恢复了论文所用 v1.0 的三处默认值。
- GRAM 自己的 runner 继承 rsl_rl 的 `OnPolicyRunner`（`source/algs/gram/gram_on_policy_runner.py:20-21`），环境包装器继承 `RslRlVecEnvWrapper`（`source/compat/rsl_rl_vecenv_v1.py`）。
- 任务名 `Isaac-Velocity-Custom-Unitree-Go2W-v0` 由 `source/envs/__init__.py:12-15` 注册，`create_unitree_go2_custom_env` 在 `unitree_go2_custom_env.py:37-329` 里生成。

### 1.4 GPU 并行仿真

```mermaid
flowchart LR
  P[一个 PhysX 场景] --> E0[env_0 一只狗]
  P --> E1[env_1 一只狗]
  P --> E2[env_2 一只狗]
  P --> EN[env_4095 一只狗]
  E0 --> T[GPU 张量 形状 4096 x 维度]
  E1 --> T
  E2 --> T
  EN --> T
  T --> NN[策略网络 一次前向算出 4096 个动作]
```

- 训练时 `num_envs = 4096`（`cli_utils.py:26`，训练日志里 `Number of environments: 4096`，间距 2.5 m，`Replicate physics: True`）。4096 只狗在同一个物理场景里同时求解，彼此在空间上相隔，互不影响（Isaac Lab 通用做法，环境互相隔离的实现细节【未核实】）。
- 所有量的第一维是环境编号。动作 `(4096, 16)`，观测 `(4096, 53)`，奖励 `(4096,)`。一次 `env.step(actions)` 一口气推进 4096 只狗。
- 这就是 GPU 并行仿真比"一个机器人跑一遍再跑下一遍"快几个数量级的原因：每个训练迭代采集 24 步 × 4096 只 = 98304 个样本（训练日志 `Total timesteps: 98304`），单次迭代约 2–2.5 秒。
- 显存占用与环境数大致成正比；Go2 的 GRAM 4096 环境训练约 8.4 GB（[复现记录](../../05_experiments/gram_reproduction.CN.md)）。Go2-W 的显存占用【未核实】。

---

## 2 为什么：时间怎么走

### 2.1 三个时间量

| 量 | 值 | 来源 |
|---|---|---|
| 物理步长 `sim.dt` | 0.005 s（200 Hz） | Isaac Lab `velocity_env_cfg.py:311`；训练日志 `Physics step-size: 0.005` |
| 控制抽取 `decimation` | 4 | `velocity_env_cfg.py:308`；`runs/.../params/env.yaml:84` |
| 策略步长（环境步长） | 4 × 0.005 = 0.02 s（50 Hz） | 日志 `Environment step-size: 0.02` |
| 回合长度 `episode_length_s` | 20 s = 1000 个策略步 = 4000 个物理步 | `velocity_env_cfg.py:309` |
| 速度指令重采样 | 每 10 s | `unitree_go2_cfg.py:103-104` |

其中 Isaac Lab 路径为 `/data3/robotic_dog/lyy_ws/gram_compatibility/work/IsaacLab/source/isaaclab_tasks/isaaclab_tasks/manager_based/locomotion/velocity/velocity_env_cfg.py`。数值与实际训练日志、保存的 `env.yaml` 一致。

```mermaid
flowchart LR
  subgraph STEP[一个策略步 0.02 s]
    A[策略读观测 输出动作] --> B[物理子步 1 0.005 s]
    B --> C[物理子步 2]
    C --> D[物理子步 3]
    D --> E[物理子步 4]
    E --> F[算奖励 判终止 随机事件 读新观测]
  end
```

- 策略每 0.02 s 输出一次动作；动作在这 4 个物理子步里**保持不变**，但底层 PD 在每个子步都用最新的关节角重新算一次力矩（所以 PD 是 200 Hz，策略是 50 Hz）。
- 一个回合 20 s 是 1000 个策略步。评估的"分数"就是 1000 步的累计（见 03 章）。
- 官方文档里 `decimation`、`sim.dt` 出现在 [Creating a Manager-Based RL Environment](https://isaac-sim.github.io/IsaacLab/v2.3.2/source/tutorials/03_envs/create_manager_rl_env.html)（文档版本 v2.3.2，与我们一致）；该页只给出赋值，没有定义，上面的含义是从我们日志核实的。
- 实机 Go2-W 的命令发布频率是另一回事（官方例程 500 Hz），见 [`02_learning/platform/go2w.CN.md`](../platform/go2w.CN.md) §3.4。

### 2.2 仿真时间和墙钟时间

仿真时间是"狗经历了多少秒"；墙钟时间是"你等了多少秒"。

- 评估：2048 只狗 × 1000 步，单个场景 3 个模式约 3 分钟（`logs_console/w_wmain_wfault_s2.status` 里相邻场景时间戳间隔 3 分钟），其中包含约 1 分钟的启动时间。
- 训练：15000 次迭代 × 约 2–2.5 s ≈ 9–10 小时（`go2w_gram_fault_s2` 在 12-04 17:41 开始，12-05 05:34 结束，约 11.9 小时，GPU 被别人同时占用会变慢）。
- 交互可视化（`w_play.py`）是 1–4 只狗，速度约 0.8 倍实时，见 [visual_sim_guide](../platform/visual_sim_guide.CN.md)。

---

## 3 怎么做：无头与有界面、要点

### 3.1 headless 与 GUI

| 方式 | 谁在用 | 特点 |
|---|---|---|
| **headless（无头）** | 训练 `source/train.py`、评估 `source/w_eval.py`、`source/eval.py` | 不开窗口、不渲染，只算物理，最快。`source/launcher.py:18-19` 强制 `args_cli.headless = True` |
| **渲染到网页** | `w_play.py`（`play.sh <模型> web`） | 离屏相机渲染成图，通过 SSH 隧道在浏览器看，可输入命令 |
| **GUI 窗口** | `w_play.py`（`play.sh <模型> gui`） | Isaac Sim 窗口显示在服务器远程桌面（VNC）里，慢 |
| **录像** | `record.sh`、`w_play.py --record` | 无头离屏相机，输出 mp4 |

- 本地电脑**不需要装** Isaac Sim。服务器没有物理屏幕，所以画面只能走"网页隧道"或"VNC 桌面"。
- 训练时不渲染是常识：渲染比物理贵得多，而且训练不需要。训练时若加 `--video`，才打开相机（`launcher.py:20-22`）。
- 物理默认在 GPU 上算（评估、训练）；`play.sh` 里 1–4 只狗时物理放在 CPU 上更快，因为 GPU 被训练占满（`DEVICE=cuda:0` 可切回），见 visual_sim_guide 末尾说明。

### 3.2 USD 在我们这里扮演什么角色

- Go2-W 的原始模型是 URDF（`/data3/robotic_dog/lyy_ws/gram_innov/assets/go2w_description/urdf/go2w_description.urdf`）。第一次运行时 Isaac Lab 把它转换成 USD，放在 `.../assets/go2w_usd/go2w_description.usd`（`go2w_assets.py:25-29,39-45`）。
- 之后"机器人"是 USD 场景里的一棵树：`/World/envs/env_0/Robot/...`。训练日志里的 `Source prim name: /World/envs/env_0` 就是这个"模板环境"，其余 4095 份由复制得到。
- 你一般不需要打开 USD 文件。需要改机器人（质量、惯量、碰撞体）时才碰它；改动用环境配置里的事件（见 02 章）更安全。

### 3.3 一次训练、一次评估各启动什么

```mermaid
flowchart TB
  S1[run_innov_go2w.sh] --> T[python -m source.train]
  S2[weval.sh] --> V[python -m source.w_eval]
  S3[play.sh] --> W[python -m source.w_play]
  T --> L[source.launcher 启动 Isaac Sim 应用]
  V --> L
  W --> L
  L --> I[导入 isaaclab isaaclab_tasks]
  I --> R[注册任务 创建环境]
  R --> X[runner 训练或评估]
```

要点：**必须先启动 Isaac Sim 应用，再 import `isaaclab`**，所以所有入口脚本都是"先 `from source.launcher import ...`，再在函数里 import 其余"（`train.py:15-38`、`w_eval.py:61-73`）。把 import 提到文件开头会报错。

### 3.4 服务器上东西在哪里

根目录：`I=/data3/robotic_dog/lyy_ws/gram_innov`（我们的创新工作区），`C=/data3/robotic_dog/lyy_ws/gram_compatibility`（环境与 Isaac Lab）。

| 内容 | 路径 |
|---|---|
| Python 环境 | `$C/envs/lyy_gram_smoke_py311/bin/python` |
| Isaac Lab 源码 | `$C/work/IsaacLab/`（含 `velocity_env_cfg.py`） |
| rsl_rl 源码 | `$C/upstream/rsl_rl/rsl_rl/` |
| 代码工作树（git worktree） | `$I/code/gram_w`（评估与可视化工具，Go2-W 移植）、`$I/code/gram_go2w`（Go2-W 训练）、`$I/code/gram_wfam`、`gram_group`、`gram_trust`、`gram_dec`、`gram` |
| 环境配置 | `$I/code/gram_w/source/envs/`：`unitree_go2_cfg.py`、`unitree_go2_custom_env.py`、`go2w_assets.py`、`envs_utils.py`、`context_env_wrapper.py` |
| 评估与可视化程序 | `$I/code/gram_w/source/w_eval.py`、`w_play.py`、`wrench_util.py` |
| 脚本 | `$I/scripts/`（`weval.sh`、`run_innov_go2w.sh`、`chain_*.sh`）、`$I/scripts/w/`（`play.sh`、`record.sh`、`wctl.sh`、`sc_*.txt`） |
| 训练结果与模型 | `$I/runs/unitree_go2w_custom/<时间>_<名字>/model_*.pt`（Go2 的在 `runs/unitree_go2_custom/`）；`code/gram_w/logs` 是指向 `$I/runs` 的软链接 |
| 训练控制台日志 | `$I/runs/_console/<名字>.log` |
| 评估结果 | `$I/results/w/<评估名>/<场景>.json` 与 `.npz` |
| 评估控制台日志与进度 | `$I/logs_console/w_<评估名>_<场景>.log`、`w_<评估名>.status` |
| 录像与交互会话 | `$I/play/`（`videos/`、`clips/`、`logs/`） |
| 机器人资产 | `$I/assets/go2w_description`、`$I/assets/go2w_usd` |

仓库里的副本：`03_code/gram_innov/`（补丁在 `patches/`，脚本在 `scripts/innov/`，评估与可视化工具在 `scripts/innov/w/`）。**仓库副本可能落后于服务器**：例如仓库的 `weval.sh` 比服务器少了 `ALG` 环境变量（见 03 章）。以服务器为准。

服务器共用：同一个 Linux 账号下还有别人的训练和评估（`ps` 能同时看到多个 `source.w_eval` 和训练进程），所以**只停自己的进程，并用唯一的名字匹配**。操作入门见 [`02_learning/platform/server_guide.CN.md`](../platform/server_guide.CN.md)（登录、`nvidia-smi`、tmux、TensorBoard 隧道），不在此重复。

---

## 和前后章节的关系

- 后接 [02 环境搭建](02_environment.CN.md)：本章说"仿真器是什么"，02 说"在这个仿真器里 Go2-W 的任务是怎么配出来的"。
- 本章的时间量（50 Hz / 200 Hz / 20 s）在 [04 策略输入输出](04_policy_io.CN.md) 的"动作怎么变成目标角"和 [05 RL 与 PPO](05_rl_ppo.CN.md) 的"一次迭代采集 24 步"里反复出现。
- 并行环境数与 [05](05_rl_ppo.CN.md) 的批量大小直接相关：每迭代样本数 = 24 × 4096。

## 自测题

1. 画出从 GPU 到 GRAM 代码的软件栈，说出 PhysX、USD、Isaac Sim、Isaac Lab、rsl_rl 各自负责什么。
2. 一只狗在仿真里走 20 秒，物理引擎一共算了多少步？策略网络被调用了多少次？
3. 为什么所有入口脚本都要先启动仿真应用再 import `isaaclab`？
4. 训练一次迭代产生多少个样本？为什么能这么快？
5. `isaaclab 0.54.2` 和 "Isaac Lab 2.3.2" 是两个东西吗？
6. 想看到画面，有哪几种方式？为什么训练时不开？

<details><summary>参考答案</summary>

1. 见 §1.2 的图。PhysX 求解物理；USD 描述场景；Isaac Sim 加载 USD、调 PhysX、渲染；Isaac Lab 把任务组织成管理器；rsl_rl 提供 PPO 与训练循环。
2. 物理 4000 步，策略 1000 次。
3. Isaac Lab 的很多模块依赖已经启动的 Omniverse/Kit 运行时，先 import 会失败（见 `train.py:15-38` 的写法）。
4. 24 × 4096 = 98304；4096 只狗在同一物理场景并行，观测和动作都是 GPU 张量。
5. 同一份代码；前者是 Python 包版本，后者是发行版本。
6. 看录像、网页实时画面、VNC 桌面窗口三种；训练不需要画面，渲染很贵。

</details>
