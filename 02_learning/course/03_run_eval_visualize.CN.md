# 03 运行、评估与可视化：把训练好的模型放进环境，看数字，看画面

> 路径以服务器为准：`I=/data3/robotic_dog/lyy_ws/gram_innov`，`C=/data3/robotic_dog/lyy_ws/gram_compatibility`。工具源码在 `$I/code/gram_w/source/`（`w_eval.py`、`w_play.py`、`wrench_util.py`），仓库副本在 `03_code/gram_innov/scripts/innov/w/`。
> 本章 `w_eval.py` 的行号取自服务器文件，和仓库副本逐字节一致（md5 相同，核对日期 2026-12-06）；`weval.sh` 两处不同，见 §2.2。

## 本章在总图里的位置

```mermaid
flowchart LR
  A[02 环境] --> B[03 运行 评估 可视化 你在这里]
  M[训练得到的模型 model_N.pt] --> B
  B --> R[json npz 分数 存活率]
  B --> V[录像 实时网页]
  R --> H[08 我们的工作]
  style B fill:#ffe9a8,stroke:#b58900
```

---

## 1 是什么：几个入口

| 入口 | 文件 | 干什么 | 谁在用 |
|---|---|---|---|
| 训练 | `source/train.py`，由 `scripts/run_innov_go2w.sh <GPU> <名字> <小时> <参数>` 启动 | 创建环境与 runner，训练并周期性存 `model_N.pt` | 训练 |
| 原版评估 | `source/eval.py`，由 gram_repro 的 `run_eval.sh` 启动 | 论文 Table III 的场景（质量、坡、粗糙度、关节冻结） | GRAM 复现，见 [server_guide §9](../platform/server_guide.CN.md) |
| **我们的评估工具** | `source/w_eval.py`，由 `scripts/weval.sh` 启动 | 在环境外加故障、推力、负载偏移、指令限幅等，批量评估一个模型 | 所有能力地图与故障实验 |
| **交互与录像** | `source/w_play.py`，由 `scripts/w/play.sh`、`record.sh`、`wctl.sh` 启动 | 1–4 只狗，实时下命令，或按剧本录 mp4 | 看现象、写汇报 |

"play"一词：Isaac Lab 官方例子里 `play.py` 指"加载训练好的策略跑起来看"。我们没有用官方的 `play.py`（GRAM 的 runner 和上下文包装器是自定义的，官方脚本能否直接加载【未核实】），对应功能是 `w_play.py`（交互）和 `w_eval.py`（批量统计）。

### 1.1 检查点

- 训练每 `save_interval` 次迭代存一次（`agent.yaml` 里 5000），另存第 0 次和最后一次，如 `go2w_gram_fault_s2` 里有 `model_0.pt、model_5000.pt、model_10000.pt、model_14999.pt`，每个约 7.4 MB。
- `model_N.pt` 里存的内容（网络、归一化统计、优化器等）见 [`gram/code/06_runner_train_eval.CN.md`](../gram/code/06_runner_train_eval.CN.md) §3。
- 评估工具通过 `--load_run <训练文件夹名>` 找模型，默认取该文件夹里编号最大的 `model_*.pt`（`w_eval.py:151-153`，`get_checkpoint_path`；`agent.yaml: load_checkpoint: model_.*.pt`）。注意：扩大故障族接着训的模型最后一个是 `model_18998.pt`（`scripts/w/cm_models.txt`），域随机化基线是 `model_9999.pt`。
- 训练文件夹名格式 `<日期_时间>_<训练名>`，例如 `2026-12-04_17-41-24_go2w_gram_fault_s2`。`code/gram_w/logs` 是指向 `$I/runs` 的软链接，所以 `--load_run` 只需要文件夹名。

### 1.2 一次评估在做什么

```mermaid
flowchart TB
  A[读环境变量与场景参数] --> B[创建环境 加载 model_N.pt]
  B --> C{对每个模式 gram zero full}
  C --> D[复位 同一随机种子]
  D --> E[第 onset 步前 健康 之后注入故障]
  E --> F[逐步 取观测 算动作 env.step]
  F --> G[只累计还活着的狗的数据]
  G --> H[1000 步后汇总 写 json npz]
```

- 一个评估 = 一批并行狗（默认 2048），每只狗从复位起走 1000 步（20 s，`T = max_episode_length`，`w_eval.py:159`），只走一个回合。狗摔倒后环境会自动重置，但 `alive` 标志置 0，其后的奖励不再累计（`:659-668,768`）。
- 随机种子固定为 1（`weval.sh` 传 `--seed 1`），且每个模式开始前重设种子（`:505-506`），所以三个模式看到的是同一批质量、摩擦、电机强度，和同一批故障分配。仿真本身不是逐次可复现的，同设置重复跑会差约 0.01–0.02（[capability_map §3.1](../../05_experiments/capability_map.CN.md)），小于 0.01 的差别不要解读。
- 故障分配是确定的：候选集 `cand` 里第 i 只狗得到 `cand[i % len(cand)]`（`:248`），每个候选执行器被坏的次数相等。

### 1.3 三个模式 gram / zero / full

| 模式 | 策略拿到的"工况信息" z | 代码 | 含义 |
|---|---|---|---|
| `gram` | 学生：从最近 16 步观测历史估计，再按不确定性 α 向保守点收缩 | `w_eval.py:615-616`，`ac.act_inference(obs, ctx, oh, unc, ...)` | **部署时的样子** |
| `zero` | z = 0 | `:618-620` | 不用工况信息的"保守点" |
| `full` | 教师：用环境真实参数（含哪个电机坏了）编码 | `:618,622` 的 `encode_context(ctx)` | 作弊的上限，用来分解差距 |

三者的原理在 [07](07_gram.CN.md)。读结果时的习惯：先看 `gram`，再用 `zero` 和 `full` 上下夹一夹。

---

## 2 怎么做

### 2.1 场景文件

`weval.sh` 逐行读场景文件（`grep -v '^#'`，空 tag 的行跳过），每行一个场景，竖线分隔：

```
tag | W_FAULT | W_SET | W_ONSET | WRENCH | 额外命令行参数 | 额外开关
```

对应 `weval.sh` 里 `read -r tag ft fs on wr args ex`。示例（仓库 `scripts/innov/w/sc_wmain.txt`，服务器 `$I/scripts/w/sc_wmain.txt`）：

```
nominal|none|all|0||
dead|dead|all|0||
dead_on300|dead|all|300||
weak03|weak:0.3|all|0||
mass9|none|all|0||--base_mass_min 9 --base_mass_max 9
fz90|none|all|0|const:0,0,-90,0,0,0|
fric01|none|all|0||--friction_mult_min 0.1 --friction_mult_max 0.1
mass6dead|dead|all|0||--base_mass_min 6 --base_mass_max 6
```

字段与环境变量：

| 字段 | 环境变量 | 取值与含义 |
|---|---|---|
| tag | — | 场景名，结果文件名，不要含空格 |
| W_FAULT | `W_FAULT` | `none` 无故障；`dead` 力矩置零；`weak:<s>` 力矩强度设为 s（0–1）；`lock` 力矩置零加极大阻尼（黏性卡死，并非严格锁死）；`hardlock` 力矩置零并把关节钉在故障时刻的角度（限位夹紧加强刚度驱动）。`w_eval.py:1-18` |
| W_SET | `W_SET` | **候选执行器集合，不是物理变化**：`all`、`legs`、`wheels`，或逗号分隔的编号如 `8` 或 `8,9,10,11`。编号 0–3 髋，4–7 大腿，8–11 小腿，12–15 轮（FL FR RL RR）。第 i 只狗坏候选集里的第 `i % 个数` 个 |
| W_ONSET | `W_ONSET` | 故障发生的策略步。0 = 开局就坏；300 = 第 6 s（300 × 0.02）才坏。只统计 onset 之后的叫 `post` |
| WRENCH | `WRENCH` | 机身持续外力，`const:fx,fy,fz,tx,ty,tz`（N，N·m，**世界坐标系**）或 `rand:p,fh,fdown,fup,tmax`（`wrench_util.py:1-8`）。因为每只狗出生朝向随机，世界系的恒力相对狗的方向是随机的 |
| 额外命令行参数 | — | 改**物理变化**：`--base_mass_min/max`（附加质量 kg）、`--friction_mult_min/max`、`--terrain_slope_degrees`、`--terrain_roughness_cm`、`--motor_strength_mult_min/max` 等，全部来自 `cli_utils.py:248-331`，见 02 章 |
| 额外开关 | 传给 `W_EXTRA` | 第二个故障执行器：`same_wheel`（再关坏腿自己的轮）、`other_wheel`（对角腿的轮）、`diag_same`、`side_same`、`axle_same`（别的腿上同类关节），`w_eval.py:472-484` |

在 `weval.sh` 之外设置的其他环境变量（**默认关闭，未设置时行为不变**，`w_eval.py:19-51`）：

| 变量 | 作用 |
|---|---|
| `W_CMDCLIP="vy:0.3,vx:0.5,wz:0.5"` | 指令限幅（"速度调节器"测试）：从 onset 起把所有狗的速度指令夹到 ±c，观测和奖励都看到夹后的指令；原指令另存 |
| `W_CMDGRID=1` | 能力地图：每只狗固定一个 (vx, vy) 取自网格 `W_GRID_VX`×`W_GRID_VY`（默认 5×6=30 格），保证每格里每个坏执行器出现次数相同 |
| `W_CMDSET="vx,vy,wz"`、`W_CMDREV=<步>` | 全体固定指令；到该步指令取反 |
| `W_DMASK="rand:k[:池]"` 或 `"grp:a+b;c"`，`W_MFAULT` | 多电机故障 |
| `W_ADELAY`、`W_ANOISE`、`W_TLIM`、`W_OBSNOISE` | 动作延迟（步）、动作噪声、力矩上限比例、观测噪声倍数 |
| `W_GBIAS`、`W_GYROBIAS`、`W_ENCOFF` | 重力方向偏置、陀螺偏置、编码器偏置 |
| `W_PAYLOAD_OFF`、`W_FRICSIDE`、`W_TERRAIN`、`W_PUSH`、`W_BWRENCH`、`W_NOTERM`、`W_INIT` | 载荷偏心、左右轮摩擦不对称、台阶/障碍/波浪地形、一次速度冲击、机身系恒力、关闭摔倒终止、初始姿态扰动 |
| `W_MECH=1` | 额外记录脚受力、受力线与关节轴关系等机理量 |

在 `weval.sh` 前设置 `export W_CMDGRID=1` 之类即可（脚本会把当前环境传给 Python；`weval.sh` 自己只设置 `W_FAULT W_SET W_ONSET WRENCH W_MODES W_OUT W_EXTRA`）。

### 2.2 启动脚本 `weval.sh`

```
bash $I/scripts/weval.sh <GPU> <go2w|go2> <训练文件夹名> <评估名> <场景文件> [环境数=2048] [模式=gram,zero,full]
```

- 它设好环境（Python 路径、缓存目录、`CUDA_VISIBLE_DEVICES=<GPU>`），然后对场景文件每一行调用 `python -m source.w_eval --headless --seed 1 --num_envs <N> ...`，每个场景最长 2 小时（`timeout`）。
- 环境变量 `ALG`（默认 `gram`）：评估域随机化基线模型（`--alg_name domain_rand`）时要设 `ALG=domain_rand`；`IDC` 选 `default`/`wide`。**服务器版有 `ALG`，仓库副本 `scripts/innov/w/weval.sh` 还是旧版（硬写 `--alg_name gram`）**。
- 任务选择：`go2w` → `Isaac-Velocity-Custom-Unitree-Go2W-v0`，`go2` → `...Go2-v0`。
- **前台运行**：命令不会自己进后台。评估多个场景会跑很久，放进 `tmux`（server_guide §12）。
- 产物：
  - `$I/results/w/<评估名>/<tag>.json` 与 `<tag>.npz`
  - `$I/logs_console/w_<评估名>_<tag>.log`（每个场景的完整控制台日志）
  - `$I/logs_console/w_<评估名>.status`（每个场景一行的进度与摘要）

### 2.3 怎么读结果

**第一眼：`.status` 文件。** 每行格式：`场景 exit=<退出码> tb=<Traceback 数> | <模式> return=… surv=… post=… [类别=回报/存活 …]; … 时刻`。例（`logs_console/w_wmain_wfault_s2.status`，Go2-W 故障训练种子 2，2048 只狗）：

```
nominal exit=0 tb=0 | gram return=0.894 surv=1.000 post=0.894;zero return=0.876 ...;full return=0.894 ...; 05:39
dead    exit=0 tb=0 | gram return=0.819 surv=0.988 post=0.819 calf=0.822/0.98 hip=0.739/0.98 thigh=0.855/0.99 wheel=0.858/1.00;...
```

先看 `exit=0 tb=0`（退出正常、没有 Traceback）。`tb` 非 0 或 `exit` 非 0 的行，数字不可信。

**指标含义**（`w_eval.py:769-772`）：

| 指标 | 含义 | 注意 |
|---|---|---|
| `return` = `norm_return_mean` | 归一化回报 = 总奖励 ÷ 30。评估只保留两项跟踪奖励，每步最大 (1.0+0.5)×0.02 = 0.03，1000 步满分 30 | 摔倒后不再累计，但分母不变，所以摔得早分数就低 |
| `norm_return_sem` | 均值的标准误 | 判断差异是否显著时用 |
| `surv` = `survival_rate` | 20 s 内没摔倒的比例（最后一步的超时不算摔倒，`:746`）。"摔倒"= 机身、髋、大腿或头部触地（02 章 §2.5） | |
| `post` = `post_return_mean` | 只累计 onset 及之后的奖励 ÷ 30 | onset=0 时等于 return；onset>0 时比 return 小，因为只有一部分时间 |
| 类别项 `calf=0.822/0.98` | 按"被坏的执行器类别"分组的 回报/存活（`by_kind`，`by_act` 是按单个执行器） | 仅故障场景有 |
| `fall` | 摔倒比例、摔倒时间中位数、摔倒时刻直方图（秒分箱 0–1、1–2、2–5、5–10、10–15、15–20） | json |
| `upright` | 第 5、10、20 s 时机身直立且高度 >0.25 m 的比例 | json，恢复实验用 |
| `reward_trace`、`alpha_trace` | 每步所有活着的狗的平均奖励和平均 α（GRAM 对自己估计的信心，1 = 信，0 = 退回保守） | json，画曲线 |
| `fj_dev` | 故障关节在 onset 后偏离故障时角度的量（检验卡死是否真卡死） | json |

**读 json/npz。**

```bash
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
$PY -c "
import json,sys
j=json.load(open('$I/results/w/<评估名>/<tag>.json'))
m=j['modes']['gram']
print(m['norm_return_mean'], m['norm_return_sem'], m['survival_rate'], m.get('by_kind'))
"
```

`.npz` 里是逐只狗的数组：`<模式>_ret`（回报）、`<模式>_surv`（是否存活）、`<模式>_tfall`（摔倒步，-1 表示没摔）、`fact`（每只狗坏的执行器编号），以及高度、倾斜、速度误差、轮速、脚受力等均值。汇总脚本：`$I/scripts/w_summ.py <results/w/评估名> [模式]`（按类别出表）、`w_cap_summ.py`（能力地图 5×6 格存活与进展）、`w_cc_summ.py`（指令限幅）。

**读数的经验。**
- 比较两个条件前先问：差值是否大于 0.01–0.02（重复噪声）？是否大于 2 倍标准误？
- 不要把一个种子的差别当结论。仓库里的结论表几乎都标"单个种子"。
- `surv` 高但 `return` 低 = 站得住但走不动（如摩擦 0.1：`fric01` return 0.505、surv 0.999）；`surv` 低 = 会摔。
- 分数 0.3–0.5 的含义：约 0.3–0.5 的跟踪得分，不是"30% 成功"。

### 2.4 训练曲线：TensorBoard

训练的事件文件在 `$I/runs/unitree_go2w_custom/<文件夹>/events.out.tfevents.*`。在服务器上（环境里自带）：

```bash
$C/envs/lyy_gram_smoke_py311/bin/tensorboard --logdir $I/runs/unitree_go2w_custom --port 6106 --bind_all
```

本地另开 PowerShell：`ssh -N -L 6106:localhost:6106 -p <端口> <用户名>@<地址>`，浏览器开 `http://localhost:6106`。（隧道细节与密码约定见 [server_guide §10](../platform/server_guide.CN.md)；端口被占就换一个。）

runner 写的标量标签（`gram_on_policy_runner.py:415-445` 一带）：`Train/mean_reward`、`Train/mean_episode_length`（含所有惩罚的训练回报，**不等于**评估的归一化回报）、`Episode_Reward/<项>`（各奖励项的每回合均值）、`Episode_Termination/time_out`、`Episode_Termination/base_contact`、`Loss/value_function`、`Loss/surrogate`、`Loss/history`、`Loss/learning_rate`、`Policy/mean_noise_std`、`Perf/total_fps`。不开 TensorBoard 时，用控制台日志也能看：`grep -E "Learning iteration|Mean reward|Mean episode length|Iteration time" $I/runs/_console/<名字>.log | tail`。

怎么看曲线是否健康：`Mean episode length` 在上升并趋近 1000（20 s 满回合），`Episode_Termination/time_out` 趋近 1，`mean_noise_std` 缓慢下降。例（`go2w_gram_fault_s2`，迭代 4000）：`Mean episode length: 970`，`time_out: 0.963`，`base_contact: 0.037`。曲线的 RL 含义见 [05](05_rl_ppo.CN.md)。

### 2.5 看画面：录像与交互

**完整步骤已有专门指南，不在此重复：[`02_learning/platform/visual_sim_guide.CN.md`](../platform/visual_sim_guide.CN.md)**（正在编写完善中，细节以该文为准）。这里只给结构和与评估的对应：

```mermaid
flowchart LR
  A[已录好的 mp4 48 个 服务器 play videos 1205] --> X[看现象]
  B[play.sh 模型 web 狗数] --> Y[浏览器实时 命令框与按钮]
  C[play.sh 模型 gui 狗数] --> Z[远程桌面窗口 较慢]
  D[record.sh 模型 剧本 模式] --> E[按剧本批量录 mp4]
  Y --> F[rec start 名字 边玩边录]
```

- 命令集与 `w_eval.py` 的故障概念一一对应：`kill 电机`≈`dead`，`weak 电机 S`≈`weak:S`，`lock`≈`hardlock`，`mass KG`≈`--base_mass_*`，`fric M`≈`--friction_mult_*`，`push`≈`W_PUSH`，`force`≈`WRENCH`，`mode gram|zero|full`≈ 三个模式。物理实现与评估工具相同（visual_sim_guide 末段）。
- 画面左上角的 `score(3s)` 是最近 3 秒的跟踪得分（1 完全按指令走），与评估的归一化回报同源但时间窗不同；`alpha` 是同一个 α。
- 录像规则：先看 `index.md` 了解每个视频的模型、场景；录像是**单只狗的一次样例**，不能当统计结论。
- 实时仿真同一时间只开一个会话，4 小时自动结束；结束用 `quit` 或 Ctrl+C，检查残留 `ps -u $USER -o pid,etime,args | grep source.w_play | grep -v grep`。

### 2.6 共享服务器上的规矩（重要）

- 先看卡：`nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv`。别人（同一账号下的其他任务）会占用大量显存。显存剩余不足 10 GB 不要新开；用小的环境数（256）。
- 你的评估名要**唯一**（带你的名字或学号），因为停止时靠名字匹配。
- 停止自己的任务：先 `pgrep -af "<你的评估名>"` 看清匹配到什么，再 `pkill -INT -f "<你的评估名>"`。不要 `pkill python`、不要 `killall`。
- 不修改 `$I/code/`、`$I/scripts/`、`$I/runs/` 里的现有文件；自己的场景文件放自己的目录（09 章）。

---

## 和前后章节的关系

- 评估工具的"环境"就是 [02 环境](02_environment.CN.md)；故障注入通过改 `ScaledDCMotor._effort_scale` 实现（02 §2.2）。
- 三个模式是 [07 GRAM](07_gram.CN.md) 的教师/学生/保守点；结果表在 [08 我们的工作](08_our_work.CN.md)；能力地图的设计与数据在 [`05_experiments/capability_map.CN.md`](../../05_experiments/capability_map.CN.md)。
- 动手练习见 [09 练习](09_exercises_sim.CN.md)。

## 自测题

1. `W_SET=8,9,10,11`、`W_FAULT=dead`、2048 只狗，每个坏执行器各多少只狗？坏的是哪四个执行器？
2. `W_ONSET=300` 对应多少秒？此时 `return` 和 `post` 哪个大？为什么？
3. 一个场景 `surv=0.999` 而 `return=0.505`，说明什么？
4. `gram`、`zero`、`full` 三个模式中，哪个是"上限"，哪个是"部署"？
5. 想评估一个域随机化基线模型，要注意什么？
6. 为什么不能拿训练日志的 `Mean reward` 和评估的 0.89 比？
7. 想做"摩擦 0.1"的场景，行怎么写？它改的是 W_SET 吗？

<details><summary>参考答案</summary>

1. 每个 512 只（2048/4）；FL、FR、RL、RR 的小腿。
2. 6 s；`return` 大，因为 `return` 包含故障前的健康时段，`post` 只含 onset 之后。
3. 狗没摔倒但没有跟上速度指令（滑得动不了或很慢）。
4. `full` 是上限（拿到真实信息），`gram` 是部署，`zero` 是保守点。
5. 设 `ALG=domain_rand`，并确认最后的检查点是 `model_9999.pt`；这类模型没有 gram 学生，只有一个模式（见 `cm_models.txt`）。
6. 训练奖励含 9 项惩罚且未除 30；评估只含两项跟踪奖励且除以 30。
7. `fric01|none|all|0||--friction_mult_min 0.1 --friction_mult_max 0.1`；不是，物理变化走第 6 字段的命令行参数，W_SET 只选"坏哪个执行器"。

</details>
