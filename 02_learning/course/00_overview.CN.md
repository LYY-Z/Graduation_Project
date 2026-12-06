# 00 总览：从仿真器到 GRAM 到评估，一张图看完整个系统

> 这是自学课程的总入口。课程分仿真半（01、02、03、09）和算法半（04–08、10）。读完本页应当能说出：系统由哪几块组成、数据怎么流、每一章讲哪一块、该按什么顺序学。
> 约定：【未核实】= 没有在代码或服务器上直接确认。本课程只描述我们实际的代码与服务器，Go2-W 为主，原版 Go2 作对照。

## 1 主框图：系统由什么组成

```mermaid
flowchart LR
  subgraph SIM[仿真层 01]
    S1[PhysX 物理引擎 GPU]
    S2[Isaac Sim 5.1 与 USD 场景]
    S3[Isaac Lab 2.3.2]
  end
  subgraph ENV[环境层 02]
    E1[场景 机器人 16 执行器 地面]
    E2[执行器 PD 与电机强度]
    E3[观测 动作 指令 奖励 终止 事件]
  end
  subgraph POL[策略层 04]
    P1[观测 53 维 加 16 步历史]
    P2[策略网络 actor]
    P3[动作 16 维]
  end
  subgraph TRN[训练层 05]
    T1[rsl_rl runner]
    T2[PPO 与 GAE]
  end
  subgraph GRAM[适应层 06 07]
    G1[上下文编码器 教师]
    G2[历史编码器 学生 加 epinet]
    G3[不确定性 alpha 回退]
    G4[对抗者 鲁棒锚点]
  end
  subgraph EVAL[评估层 03]
    V1[w_eval 故障 推力 负载]
    V2[分数 存活率 json npz]
    V3[w_play 录像 实时]
  end
  S3 --> E1
  E1 --> E3
  E2 --> E1
  E3 -->|观测 奖励| P1
  P1 --> P2
  P2 --> P3
  P3 -->|目标| E2
  E3 -->|样本| T1
  T1 --> T2
  T2 -->|更新参数| P2
  E3 -->|特权上下文 30 维| G1
  G1 -->|z| P2
  P1 -->|历史| G2
  G2 -->|z 估计| P2
  G2 --> G3
  G3 --> P2
  G4 --> E3
  P2 --> V1
  V1 --> E1
  V1 --> V2
  P2 --> V3
```

读法：左边仿真和环境产生"世界"；中间策略和训练把"世界"变成"控制器"；GRAM 模块决定策略要不要、以及多大程度相信对自己所处环境的估计；评估层把训练好的策略放回环境，外加我们设计的扰动，量出它在哪里好、在哪里崩。

## 2 一个控制步的数据流（50 Hz）

```mermaid
sequenceDiagram
  participant W as 世界 PhysX
  participant O as 观测管理器
  participant H as 历史缓冲 16 步
  participant N as 网络 学生 教师 actor
  participant A as 动作管理器
  participant M as 执行器 PD 与电机
  W->>O: 机身角速度 重力 关节角 关节速度
  O->>O: 加噪声 拼上指令与上一步动作 共 53 维
  O->>H: 归一化后放入历史
  H->>N: 16 x 53 历史
  O->>N: 当前观测
  N->>A: 动作 16 维
  A->>M: 腿 目标角 轮 目标速度
  loop 4 个物理子步 各 0.005 s
    M->>W: 力矩 等于 PD 乘电机强度 再限幅
  end
  W->>O: 新状态 并算奖励 终止 随机事件
```

- 细节：观测和动作 [04](04_policy_io.CN.md)；执行器 [02 §2.2](02_environment.CN.md)；时间步 [01 §2](01_simulator.CN.md)。
- 部署时策略看不到"特权上下文"（质量、摩擦、电机强度、哪个电机坏了）；它只能靠历史去猜，这是 GRAM 的核心问题。

## 3 一次训练迭代的数据流

```mermaid
flowchart TB
  A[4096 只狗并行 采集 24 步] --> B[得到 98304 个样本 观测 动作 奖励 价值]
  B --> C[GAE 计算优势与回报 gamma 0.99 lambda 0.95]
  C --> D[PPO 更新 5 轮 x 4 个小批 裁剪 0.2]
  D --> E{GRAM 额外项}
  E --> F[前 10000 次 联合训练 教师 z 加 对抗者 加 鲁棒掩码]
  E --> G[后 5000 次 微调 历史编码器 监督 加 epinet 定标 alpha]
  F --> H[记录日志 每 5000 次存 model_N.pt]
  G --> H
  H --> A
```

- 数字来自 `runs/unitree_go2w_custom/*/params/agent.yaml` 与训练日志。单次迭代约 2–2.5 s，15000 次约 10–12 小时（视 GPU 共享情况）。
- 采样、GAE、PPO 见 [05](05_rl_ppo.CN.md)；教师、学生、对抗者、α 见 [06](06_robust_adaptive.CN.md) 与 [07](07_gram.CN.md)；训练在服务器上怎么启动与监视见 [03 §2.4](03_run_eval_visualize.CN.md) 与 [server_guide](../platform/server_guide.CN.md)。

## 4 课程地图

```mermaid
flowchart TB
  R[课程 Go2-W 与 GRAM 自学]
  R --> A[仿真半]
  R --> B[算法半]
  A --> A1[01 仿真器 软件栈 时间步 位置]
  A --> A2[02 环境 管理器 执行器 随机化]
  A --> A3[03 运行 评估 可视化]
  A --> A4[09 仿真练习]
  B --> B1[04 策略输入输出]
  B --> B2[05 RL 与 PPO]
  B --> B3[06 适应与鲁棒 思想谱系]
  B --> B4[07 GRAM 拆解]
  B --> B5[08 我们的工作]
  B --> B6[10 科研思维]
  R --> C[平台资料]
  C --> C1[server_guide 服务器入门]
  C --> C2[visual_sim_guide 可视化]
  C --> C3[go2w 硬件与 SDK]
```

| 章 | 文件 | 一句话 |
|---|---|---|
| 00 | 本页 | 总图、数据流、顺序、术语表 |
| 01 | [01_simulator.CN.md](01_simulator.CN.md) | Isaac Sim、Isaac Lab、PhysX、USD、rsl_rl 怎么叠；时间步；headless；服务器位置 |
| 02 | [02_environment.CN.md](02_environment.CN.md) | Go2-W 环境由哪些管理器配成；执行器；随机化；怎么读与改配置 |
| 03 | [03_run_eval_visualize.CN.md](03_run_eval_visualize.CN.md) | 加载模型、`w_eval.py`、`weval.sh`、读结果、TensorBoard、录像 |
| 04 | [04_policy_io.CN.md](04_policy_io.CN.md) | 观测、网络、动作、力矩 |
| 05 | [05_rl_ppo.CN.md](05_rl_ppo.CN.md) | MDP、价值、GAE、PPO |
| 06 | [06_robust_adaptive.CN.md](06_robust_adaptive.CN.md) | 域随机化、鲁棒 RL、情境自适应、教师—学生 |
| 07 | [07_gram.CN.md](07_gram.CN.md) | GRAM 的零件与训练 |
| 08 | [08_our_work.CN.md](08_our_work.CN.md) | 我们的故障训练、评估与发现（轮足冗余） |
| 09 | [09_exercises_sim.CN.md](09_exercises_sim.CN.md) | 仿真半的 7 个递进练习 |
| 10 | [10_research_thinking.CN.md](10_research_thinking.CN.md) | 怎么从现象到研究问题 |

补充资料（已有，课程只链接不重写）：
- 服务器操作入门：[`02_learning/platform/server_guide.CN.md`](../platform/server_guide.CN.md)
- 看仿真、手动加扰动：[`02_learning/platform/visual_sim_guide.CN.md`](../platform/visual_sim_guide.CN.md)（正在完善）
- 远程桌面：[`02_learning/platform/vnc.md`](../platform/vnc.md)
- Go2-W 硬件与 SDK：[`02_learning/platform/go2w.CN.md`](../platform/go2w.CN.md)
- GRAM 原论文精读与代码逐行：[`02_learning/gram/`](../gram/README.md)（`gram/code/02_environment.CN.md` 是 Go2 环境的逐行讲解）
- 项目当前状态：[`STATUS.CN.md`](../../STATUS.CN.md)

## 5 建议学习顺序与时间估计

时间为"认真读、动手做"的估计，个人差异大。

```mermaid
flowchart LR
  A[01 1.5 h] --> B[02 3 h]
  B --> C[03 2 h]
  C --> D[练习 1 2 3 约 2 h]
  D --> E[04 2 h]
  E --> F[05 4 h]
  F --> G[06 2 h]
  G --> H[07 4 h]
  H --> I[练习 4 5 6 7 约 3 h]
  I --> J[08 2 h]
  J --> K[10 1 h]
```

| 阶段 | 内容 | 估计 | 完成标志 |
|---|---|---|---|
| 一 看懂仿真 | 01、02 | 4.5 h | 能画软件栈；能在配置里找到任一旋钮 |
| 二 会用工具 | 03，练习 1–3 | 4 h | 跑出一次评估并说清每个数的含义 |
| 三 理解策略与 RL | 04、05 | 6 h | 能说出观测、动作、一次 PPO 迭代做了什么 |
| 四 理解适应 | 06、07 | 6 h | 能解释教师、学生、α、为什么要回退到鲁棒点 |
| 五 动手实验 | 练习 4–7 | 3 h | 独立写场景并预测结果 |
| 六 读我们的工作 | 08、10 | 3 h | 能转述故障实验的发现与证据边界 |

合计约 26 小时。算法半章节的时间是我基于篇幅的估计，【未核实】实际用时。若时间紧：先做 01→03→练习 3，再读 04 和 07，其余作为参考。

## 6 术语索引

| 术语 | 一句话 | 主要所在章 |
|---|---|---|
| Isaac Sim / Isaac Lab / PhysX / USD / rsl_rl | 仿真应用 / 机器人学习框架 / 物理引擎 / 场景格式 / RL 库 | [01](01_simulator.CN.md) |
| headless | 不开窗口不渲染的运行方式 | [01 §3.1](01_simulator.CN.md) |
| 物理步长 / decimation / 策略步 | 0.005 s / 4 / 0.02 s | [01 §2](01_simulator.CN.md) |
| 回合 episode | 一只狗从复位到结束，最长 20 s = 1000 步 | [01](01_simulator.CN.md)、[03](03_run_eval_visualize.CN.md) |
| manager-based 环境 | 用配置项组装的任务 | [02 §1](02_environment.CN.md) |
| 执行器 / PD / ScaledDCMotor | 目标到力矩的模型；电机强度倍数与故障 | [02 §2.2](02_environment.CN.md) |
| 域随机化 | 在训练时随机化质量、摩擦、电机等 | [02 §2.6](02_environment.CN.md)、[06](06_robust_adaptive.CN.md) |
| 特权上下文 | 部署时拿不到的真实环境参数，30 维 | [02](02_environment.CN.md)、[07](07_gram.CN.md) |
| 观测 / 动作 | 53 维 / 16 维 | [04](04_policy_io.CN.md) |
| 回报 / 价值 / 优势 / GAE | RL 基本量 | [05](05_rl_ppo.CN.md) |
| PPO | 带裁剪的策略梯度算法 | [05](05_rl_ppo.CN.md) |
| 情境 RL / 教师—学生 | 让策略知道所处环境；先有特权教师再蒸馏到学生 | [06](06_robust_adaptive.CN.md) |
| 鲁棒 RL / 对抗者 | 追求最坏情况下的表现 | [06](06_robust_adaptive.CN.md)、[07](07_gram.CN.md) |
| GRAM / z / α / epinet | 稳健适应模块；隐变量；信任权重；不确定性估计 | [07](07_gram.CN.md) |
| 归一化回报 / 存活率 | 评估指标，总奖励 ÷ 30；20 s 不摔的比例 | [03 §2.3](03_run_eval_visualize.CN.md) |
| gram / zero / full 模式 | 部署 / 保守点 / 真实信息上限 | [03 §1.3](03_run_eval_visualize.CN.md) |
| dead / weak / lock / hardlock | 故障类型：置零 / 变弱 / 阻尼卡死 / 钉死 | [03 §2.1](03_run_eval_visualize.CN.md) |
| onset | 故障发生的步 | [03](03_run_eval_visualize.CN.md) |
| 能力地图 | 各类扰动剂量下的存活与进展表 | [03](03_run_eval_visualize.CN.md)、[`capability_map`](../../05_experiments/capability_map.CN.md) |
| 轮足冗余 | 腿电机坏时同腿轮子顶替 | [08](08_our_work.CN.md) |

## 7 和各章的关系

本页是总图，没有"前一章"。读完后进入 [01](01_simulator.CN.md)。每章末尾有自测题；仿真半的动手练习在 [09](09_exercises_sim.CN.md)。

## 自测题

1. 画出主框图，并指出"特权上下文"进入系统的位置，以及为什么部署时它不可用。
2. 一个控制步里，策略网络调用几次，PD 力矩计算几次？
3. 一次训练迭代采集多少个样本？之后更新几轮？
4. 评估的 `gram`、`zero`、`full` 分别对应系统的哪一部分？
5. 要比较两个模型在"左前膝电机失效"下的表现，你会在哪里指定这个故障、读哪个指标？

<details><summary>参考答案</summary>

1. 特权上下文来自环境（质量、摩擦、电机强度）直接读出，只进教师编码器；部署的机器上没有这些传感量。
2. 策略 1 次，PD 4 次。
3. 24 × 4096 = 98304；PPO 5 轮 × 4 小批。
4. 学生估计 + α 回退（部署）；z 置零（保守点）；教师用真实上下文（上限）。
5. 场景行 `...|dead|8|0||`（FL_calf 编号 8），模式 gram，读 `norm_return_mean` 与 `survival_rate`，见 [03](03_run_eval_visualize.CN.md)。

</details>
