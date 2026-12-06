# 09 仿真半练习：从登录到自己写场景

> 配合 [01](01_simulator.CN.md)、[02](02_environment.CN.md)、[03](03_run_eval_visualize.CN.md)。练习 1–2 只读；练习 3–6 会启动评估；练习 7 只读代码。
> **写作时服务器两张 GPU 都被占用，本章命令没有在写作时实际运行**。"你应该看到"一栏的数字取自服务器已有的日志（`$I/logs_console/w_wmain_wfault_s2.status`），已标明来源；用 256 只狗时，数字会因抽样不同而有偏差（偏差大小【未核实】），请看趋势，不要要求逐位相同。命令本身的语法已对照 `weval.sh`、`w_eval.py` 源码检查。

## 开始前的约定

- 密码**不要写进任何文件、脚本或聊天记录**。登录时在提示符下自己输入（输入时屏幕无显示，正常）。地址和端口见 [server_guide](../platform/server_guide.CN.md)，下文用 `<端口> <用户名>@<地址>` 代替。
- 服务器多人共用，同一个 Linux 账号下有别人的训练和评估。**只停自己的任务，只用唯一的名字匹配**。下文把你的名字记为 `NAME`（例如拼音缩写加学号后两位，只用小写字母数字），所有评估名都带 `ex_NAME_` 前缀。
- 每次评估前检查 GPU；环境数一律 **256**，模式只用 `gram`（单模式，最省）。
- 只在 `$I/exercises/NAME/` 下建文件，不改 `code/`、`scripts/`、`runs/`、`results/` 里别人的东西。
- 下文的变量（每次登录重新设置）：

```bash
I=/data3/robotic_dog/lyy_ws/gram_innov
C=/data3/robotic_dog/lyy_ws/gram_compatibility
NAME=<你的名字>
RUN=2026-12-04_17-41-24_go2w_gram_fault_s2     # Go2-W，GRAM + 单电机故障训练，种子 2
```

```mermaid
flowchart LR
  E1[练习 1 登录看 GPU] --> E2[练习 2 读模型目录与配置]
  E2 --> E3[练习 3 跑一次评估读数字]
  E3 --> E4[练习 4 杀一个电机比较]
  E4 --> E5[练习 5 改摩擦与负载]
  E5 --> E6[练习 6 自己写场景行]
  E6 --> E7[练习 7 找配置预测影响]
```

---

## 练习 1：登录，列出 GPU 和正在跑的任务（15 分钟，只读）

**目标**：能登录，能判断服务器忙不忙，认出别人的任务。

**命令**（先在自己电脑的 PowerShell）：

```powershell
ssh -o ServerAliveInterval=30 -p <端口> <用户名>@<地址>
```

登录后：

```bash
nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv
ps -u $USER -o pid,etime,args | grep -E "source\.(train|w_eval|w_play|eval)" | grep -v grep | cut -c1-200
df -h /data3 | tail -1
```

**你应该看到**：两行 GPU，名字 `NVIDIA RTX PRO 5000 Blackwell`，总显存约 48935 MiB，已用显存因当时负载而异（写作时 GPU0 约 22 GB、GPU1 约 17 GB）。进程列表里能看到若干 `python -u -m source.w_eval ...` 或 `source.train --run_name ...`，那是别人（或自动队列）的任务。`/data3` 剩余约 3 TB。

**检查理解**：A. 哪张卡更空？你会选哪张跑后面的练习？B. 进程列表里怎样看出某个任务是训练还是评估？它跑了多久？C. 为什么不能 `pkill python`？

---

## 练习 2：读一个模型目录和它的配置（30 分钟，只读）

**目标**：知道一个训练结果里有什么；能从保存的配置里读出时间步参数。

```bash
ls -l $I/runs/unitree_go2w_custom/$RUN/
grep -nE "^  dt:|render_interval|^decimation|episode_length_s|enable_stabilization" $I/runs/unitree_go2w_custom/$RUN/params/env.yaml
grep -nE "max_iterations|num_steps_per_env|finetune_iterations|alg_name|num_latent|obs_history_length" $I/runs/unitree_go2w_custom/$RUN/params/agent.yaml
grep -E "Learning iteration|Mean reward|Mean episode length|Iteration time" $I/runs/_console/go2w_gram_fault_s2.log | tail -4
```

**你应该看到**：目录里有 `model_0.pt model_5000.pt model_10000.pt model_14999.pt`（每个约 7.4 MB）、`params/`、一个 `events.out.tfevents.*`；`dt: 0.005`、`render_interval: 4`、`decimation: 4`、`episode_length_s: 20.0`；`max_iterations: 10000`、`num_steps_per_env: 24`、`finetune_iterations: 5000`、`num_latent: 8`、`obs_history_length: 16`。最后一行日志的 Mean episode length 应接近 1000。

再用你电脑上的视频（`D:\LYY\Graduation_Project_videos\2026-12-05\`，每个视频的说明见同夹 `index.md`）看一个 `fault_dead_calf_gram.mp4`，对照 [visual_sim_guide §1](../platform/visual_sim_guide.CN.md) 认出画面左上角各项和右下角 4×4 方格。

**检查理解**：A. 策略每秒被调用多少次？物理每秒算多少步？B. 总共训练了多少次迭代？其中前 10000 和后 5000 各是什么阶段（提示：[07](07_gram.CN.md)）？C. 每次迭代用到多少个样本？

---

## 练习 3：跑一次评估，读出分数（40 分钟含等待）

**目标**：完整走一遍"写场景文件 → 启动 → 看 status → 读数字"。

**第 1 步：选卡**。用练习 1 的输出，选**剩余显存大于 10 GB** 的卡，记为 `G`（0 或 1）。256 只狗实际需要多少显存【未核实】，10 GB 是保守下限；启动后每分钟看一次 `nvidia-smi`，若你的任务显存超过 6 GB 或别人的任务因此报错，立刻按第 5 步停掉。

**第 2 步：写场景文件**。

```bash
mkdir -p $I/exercises/$NAME
cat > $I/exercises/$NAME/sc_ex3.txt <<'EOF'
# tag|W_FAULT|W_SET|W_ONSET|WRENCH|extra args
nominal|none|all|0||
dead_all|dead|all|0||
EOF
```

**第 3 步：启动**（放进 tmux，断线不丢）：

```bash
tmux new -s ex_$NAME
bash $I/scripts/weval.sh $G go2w $RUN ex_${NAME}_3 $I/exercises/$NAME/sc_ex3.txt 256 gram
```

（`$G` 请直接写成数字，tmux 新会话里变量需重新设置 `I NAME RUN`。离开 tmux：`Ctrl+B` 再 `D`；回来：`tmux attach -t ex_$NAME`。）

**第 4 步：看进度**。

```bash
cat $I/logs_console/w_ex_${NAME}_3.status
tail -3 $I/logs_console/w_ex_${NAME}_3_nominal.log
```

启动约 1–2 分钟，之后每个场景几十秒到数分钟（256 只狗、单模式，时间【未核实】；参考：2048 只狗三模式单个场景约 3 分钟）。

**第 5 步（只在需要时）：停止自己的任务**。

```bash
pgrep -af "ex_${NAME}_3"            # 先看匹配到什么，确认全是自己的
pkill -INT -f "ex_${NAME}_3"        # 只匹配带你名字的进程
pgrep -af "ex_${NAME}_3" || echo stopped
```

**你应该看到**：`.status` 里每行 `exit=0 tb=0`，并有 `gram return=… surv=…`。参考值（同一个模型，2048 只狗，来自 `w_wmain_wfault_s2.status`）：`nominal` return 0.894、surv 1.000；`dead`（全 16 个执行器轮流坏）return 0.819、surv 0.988。你的 256 只狗应在这附近。

**读结果**：

```bash
PY=$C/envs/lyy_gram_smoke_py311/bin/python
$PY -c "
import json
for t in ['nominal','dead_all']:
    m=json.load(open('$I/results/w/ex_${NAME}_3/'+t+'.json'))['modes']['gram']
    print(t, round(m['norm_return_mean'],3), '+-', round(m['norm_return_sem'],3), 'surv', round(m['survival_rate'],3), m.get('by_kind'))
"
```

**检查理解**：A. `dead_all` 比 `nominal` 低多少？这个差值是否大于标准误的 2 倍？B. `by_kind` 里哪一类执行器坏了最伤？C. 用 `norm_return_mean` 推算平均原始奖励（提示：乘以 30）。

---

## 练习 4：杀一个电机，比较不同电机（40 分钟含等待）

**目标**：体会"哪个电机坏"差别很大；会用 W_SET 指定电机编号。

编号（`[W] actuators:`）：0–3 髋（FL FR RL RR），4–7 大腿，8–11 小腿，12–15 轮。

```bash
cat > $I/exercises/$NAME/sc_ex4.txt <<'EOF'
FL_hip|dead|0|0||
FL_thigh|dead|4|0||
FL_calf|dead|8|0||
FL_wheel|dead|12|0||
FL_calf_wheel|dead|8|0|||same_wheel
EOF
bash $I/scripts/weval.sh $G go2w $RUN ex_${NAME}_4 $I/exercises/$NAME/sc_ex4.txt 256 gram
```

最后一行是"小腿失效，再关同一条腿的轮子"（额外开关 `same_wheel`，`w_eval.py:472-475`）。

**你应该看到**：先在练习前**写下你的预测**（哪个最糟？轮子失效伤不伤？）。参考（`w_wmain_wfault_s2.status`，按类别汇总，同模型 2048 只狗，每类 4 个执行器混合）：髋 0.739、小腿 0.822、大腿 0.855、轮 0.858。单个执行器的数字会有差别。第 5 行没有现成的同模型参考数，查 [wheel_leg_redundancy §2.2](../../05_experiments/wheel_leg_redundancy.CN.md)：另一个模型（`go2w_gram_fault_s1`）上，再关同腿轮子使大腿/小腿失效的分数从约 0.8 掉到 0.2–0.34。你的结果趋势应一致，数字不必相同。

**检查理解**：A. 排出 5 个场景的好坏顺序，与你的预测比较。B. 为什么"小腿坏 + 同腿轮坏"会比"小腿坏"差得多？（提示：想想这条腿还剩什么能撑住机身。解释见 [08](08_our_work.CN.md)。）C. 把 `dead` 换成 `weak:0.3`，你预测分数会比 `dead` 高还是低？为什么？

---

## 练习 5：改摩擦和负载（40 分钟含等待）

**目标**：区分"物理变化"（第 6 字段命令行参数）和"故障"（W_FAULT/W_SET）。

```bash
cat > $I/exercises/$NAME/sc_ex5.txt <<'EOF'
nominal|none|all|0||
mass9|none|all|0||--base_mass_min 9 --base_mass_max 9
fric01|none|all|0||--friction_mult_min 0.1 --friction_mult_max 0.1
mass6_dead|dead|all|0||--base_mass_min 6 --base_mass_max 6
EOF
bash $I/scripts/weval.sh $G go2w $RUN ex_${NAME}_5 $I/exercises/$NAME/sc_ex5.txt 256 gram
```

**你应该看到**（`w_wmain_wfault_s2.status`，gram 模式，2048 只狗）：`mass9` return 0.878、surv 0.996；`fric01` return 0.505、surv 0.999；`mass6dead` return 0.774、surv 0.951；`nominal` 0.894。

**检查理解**：A. 9 kg 负载几乎无损，而摩擦 0.1 分数大降但不摔，为什么？（提示：Go2-W 有轮；摩擦限制的是什么？）B. `mass6_dead` 比单独的 `dead`（0.819）和单独的 `mass6`（0.893）都低，这说明什么？C. 本训练的质量随机化范围是 U[-1, 3] kg（`unitree_go2_cfg.py:42-43`），9 kg 是训练范围外多少？摩擦 0.1 在训练范围 [0.05, 4.5] 内还是外？

---

## 练习 6：写自己的场景行（60 分钟含等待）

**目标**：组合故障、onset、外力、命令行参数，写出一个有意义的场景并预测。

任选一个或自拟，**先写下预测再跑**：

1. 行走 6 秒后左后膝（RL_calf，编号 10）失效，同时机身受到向 +y 的 40 N 恒力：
   `late_calf_push|dead|10|300|const:0,40,0,0,0,0|`
2. 6 秒后右前髋（FR_hip，编号 1）失效，同时 9 kg 负载：
   `late_hip_mass9|dead|1|300||--base_mass_min 9 --base_mass_max 9`
3. 全体电机强度变为一半（不是故障，用强度倍数；注意这个模型训练范围是 0.8–1.2）：
   `weak_all|none|all|0||--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5`

写完存成 `sc_ex6.txt`，启动评估名 `ex_${NAME}_6`。

**检查理解**：A. 场景 1 里 `return` 和 `post` 哪个更大？为什么？B. 恒力 `const` 用世界坐标系，狗出生朝向随机，这对"向 +y 推"意味着什么？C. 场景 3 与 `weak:0.5` 故障有什么本质区别（提示：作用范围、是否告诉了策略的上下文）？

---

## 练习 7：在配置里找到电机强度随机化范围，预测改动影响（30 分钟，只读）

**目标**：读配置，预测，不运行。

```bash
cd $I/code/gram_w/source
grep -rn "motor_strength_mult" --include=*.py . | grep -v "context_scale"
sed -n 55,68p envs/unitree_go2_cfg.py
sed -n 370,376p envs/envs_utils.py
```

**任务**：（a）说出电机强度范围的默认值在哪个文件哪几行；（b）追踪它是怎样一路传到每个电机的；（c）假设把默认范围改成 [0.5, 1.5] 并重新训练，预测会发生什么：训练分布、上下文向量、性能、故障鲁棒性各怎样变？（d）还需要同时改哪里才自洽？

---

## 答案

<details><summary>练习 1</summary>

A. 看 `memory.used` 与 `utilization.gpu` 较小的那张；这是与你当时看到的实际数字对应的，没有固定答案。
B. 命令行里有 `source.train` 是训练，`source.w_eval` 是评估，`source.w_play` 是交互；`etime` 列是已运行的时间。
C. 同一个账号下有别人的任务，`pkill python` 会把它们一起杀掉。只能用你自己的唯一名字去匹配。

</details>

<details><summary>练习 2</summary>

A. 策略 50 次/秒（0.02 s 一步）；物理 200 步/秒。
B. 共 15000 次：前 10000 次是联合训练（强化学习），后 5000 次是微调（`finetune_iterations: 5000`，历史编码器的监督学习与定标，见 [07](07_gram.CN.md)）。
C. 24 步 × 4096 只 = 98304。

</details>

<details><summary>练习 3</summary>

A. 参考 0.894 − 0.819 ≈ 0.075；256 只狗的标准误会比 2048 只大约 √8 ≈ 2.8 倍，请据 `norm_return_sem` 判断。差值若大于 2 倍标准误就可认为显著。
B. 参考：同模型的类别汇总里髋最低（0.739），但你的 256 只狗里每类只有 64 只，波动更大。
C. 0.894 × 30 ≈ 26.8；`dead_all` 约 24.6。

</details>

<details><summary>练习 4</summary>

A. 期望趋势：髋最差，小腿其次，大腿和轮较好，小腿 + 同腿轮最差。依据是类别汇总 髋 0.739 < 小腿 0.822 < 大腿 0.855 ≈ 轮 0.858，以及另一个模型上的"关同腿轮"干预（0.2–0.34）。
B. 腿电机失效时，该腿自己的轮子通过地面接触力替代它撑住机身；轮子也坏时这条腿就没有任何可控的承力方式了。这是我们的发现之一，机理见 [08](08_our_work.CN.md) 与 `05_experiments/wheel_leg_redundancy.CN.md`；"物理解释"一节仍标"待定量核对"。
C. 更高：`weak:0.3` 保留 30% 力矩，电机仍有出力，`dead` 为零。参考：`w_wmain_wfault_s2.status` 中 `weak03` return 0.857，`dead` 0.819。

</details>

<details><summary>练习 5</summary>

A. 轮足用轮子滚动，质量变化主要靠腿和轮的力矩余量，训练范围上限 3 kg，9 kg 虽超范围，但该模型对质量不敏感（0.878）。摩擦 0.1 时轮子与地面之间能传递的力很小，狗站得住（腿不受影响）但推不动自己，所以不摔但分数低。
B. 两种扰动叠加的代价大于各自单独的影响之和的一部分，说明故障时的余量变小；注意单个种子，不能下强结论。
C. 9 kg 超出训练范围上限 3 kg，约 6 kg；摩擦 0.1 在范围 [0.05, 4.5] 内。

</details>

<details><summary>练习 6</summary>

A. `return` 更大，因为 `return` 包含 onset 之前健康的 6 秒，`post` 只含 onset 之后。
B. 狗开始时的朝向随机，所以"世界 +y"相对机身可能是前、后、左、右中任一方向，一批狗里大约平均分布；想让所有狗受同一方向的力要用机身系的 `W_BWRENCH`。
C. `weak:0.5` 是 W_FAULT 机制：只对候选集中的一个执行器、把强度设为 0.5，注入点在评估环境外，注入后用 `env._set_context()` 更新送给教师的上下文；`--motor_strength_mult_*` 是环境构造时的随机化范围，影响全部 16 个电机、从一开始就固定，上下文也会随之读到。

</details>

<details><summary>练习 7</summary>

(a) `source/envs/unitree_go2_cfg.py:58-59`：`motor_strength_mult_min=0.80`、`motor_strength_mult_max=1.20`（Go2 默认配置；`wide` 配置不改它，`:125-133`）。
(b) 命令行 `--motor_strength_mult_min/max`（`cli_utils.py:280-281`）→ `parse_custom_inputs_cfg`（`:408-412` 附近）→ `create_unitree_go2_custom_env` 的同名参数（`unitree_go2_custom_env.py:47-48`）→ 创建 `ScaledDCMotorCfg`（腿 `:201-202`；Go2-W 腿和轮 `go2w_assets.py:112-113,127-128`）→ `ScaledDCMotor._set_effort_scale` 里 `uniform_(min, max)`（`envs_utils.py:373`）：每只狗每个电机独立采样一次；运行时 `_clip_effort`（`:404`）里 `scaled = effort_scale × τ`。
(c) 训练分布变宽，部分狗有很弱的电机（0.5）或很强的电机（1.5）；策略要在更大范围内工作，名义（0.8–1.2 内）性能很可能略降，对"弱电机"类故障的鲁棒性可能提高（预测，未做实验）。
(d) 上下文归一化范围 `motor_strength_mult_context_scale_min/max`（`unitree_go2_cfg.py:62-63`，也有命令行 `--motor_strength_mult_context_scale_min/max`，`cli_utils.py:288-293`）不改，则真实强度 0.5 的归一化值是 −1 + 2×(0.5−0.8)/0.4 = −2.5，超出 [−1, 1]；应同时改成 0.5/1.5。另外评估的默认范围也要和训练对齐才能比较。

</details>
