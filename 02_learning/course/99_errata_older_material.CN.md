# 99 旧资料勘误（对照服务器实际代码）

> 本文件只记录**已用服务器代码核实**的旧文档错误；旧文档本身没有改动。服务器路径记作 `$G` = `/data3/robotic_dog/lyy_ws/gram_innov/code/gram_go2w`。核对方式：只读（`cat`/`grep`/`sed -n`），未运行仿真。

## 错误 1：历史损失的默认形式

| 项 | 内容 |
|---|---|
| 旧文档 | `02_learning/gram/04_code_walkthrough.CN.md` §4.3 "历史损失（`gram_ppo.py:240-257`）：L = mean_over_8_samples ‖z_teacher − latent_all‖²，这就是论文的式 8" |
| 代码实际 | 默认是**两项之和**：`‖z_ctx − z_base‖²`（base 回归，对 8 维求和）+ `mean_over_8_samples ‖e_i‖²`（epinet 修正项压向 0）。字面等于论文式 (8) 的写法只在加 `--history_loss_include_epinet` 时才走 |
| 证据 | `$G/source/utils/cli_utils.py:220-222`（开关 `--history_loss_include_epinet` 为 `store_true`，默认关）与 `:741`（`history_loss_epinet_separate = not args_cli.history_loss_include_epinet`，默认 True）；运行时保存的配置 `$G/logs/unitree_go2w_custom/2026-11-30_21-45-47_go2w_gram_fault_s1/params/agent.yaml:112` 为 `history_loss_epinet_separate: true`；损失本体 `$G/source/algs/gram/gram_ppo.py:245-250`（`update()`，仅 `--train_and_finetune` 时用）与 `:522-531`（`finetune()`，适应阶段实际使用）；上游副本 `/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/gram/source/utils/cli_utils.py:742` 同样如此，算法文件与我们的工作树逐行相同 |
| 结论 | `02_learning/gram/code/05_ppo_and_storage.CN.md` §3.10.4（默认 base 项 + epinet 压零项；`--history_loss_include_epinet` 才是式 (8) 字面形式）**正确**；`04_code_walkthrough` §4.3 该段**错误**。同一段里其余内容（历史编码器在 RL 阶段默认不训练、学习率 1e-3、`act_from_context=False`、关闭对抗者、冻结归一化器）已核实无误：`agent.yaml` 中 `train_and_finetune: false`、`history_lr: 0.001`；`gram_on_policy_runner.py:287-299`；`cli_utils.py:223`（注意旧文写 `:224`，实为 `:223`） |

## 错误 2：把"61"当成观测维度

| 项 | 内容 |
|---|---|
| 旧文档 | `05_experiments/go2w_port.CN.md:119`（表中"观测维度 | 61"） |
| 代码实际 | Go2-W 策略观测是 **53** 维；61 = 53 + 8（z）是 actor 与 critic 的**输入**维度 |
| 证据 | 训练日志 `/data3/robotic_dog/lyy_ws/gram_innov/logs_console/go2w_smoke_train.log:648-659`（`Active Observation Terms in Group: 'policy' (shape: (53,))`，6 项维度 3/3/3/12/16/16）与 `:700-713`（actor、critic `Linear(in_features=61 …)`）、`:736`（历史编码器 `in_features=848` = 16 × 53） |

## 小项（行号漂移，非内容错误）

- `context_env_wrapper.py:17` 读上下文：实际 `_set_context()` 在 `$G/source/envs/context_env_wrapper.py:18`（上游副本为 `:17`，Go2-W 工作树在文件头多了一行 `import os`）。
- 旧精读里 `context_env_wrapper.py:108-199`、`envs_utils.py:345-389`、`unitree_go2_custom_env.py:243-292` 等环境文件行号，对应上游副本；Go2-W 工作树分别为 `:109-210`、`envs_utils.py:360-412`、`unitree_go2_custom_env.py:259-320`。`algs/gram/*.py` 的行号全部一致。

## 已被代码证实的旧文断言（供参考，不是错误）

- `02_learning/gram/code/06_runner_train_eval.CN.md:643`（标【推断】）：超时回合做价值自举。证实：`/data3/robotic_dog/lyy_ws/gram_compatibility/upstream/rsl_rl/rsl_rl/algorithms/ppo.py:83-90`，且环境包装器 `$G/source/compat/rsl_rl_vecenv_v1.py:185-186` 提供 `time_outs`。
- `02_learning/gram/07_server_and_reproduction.CN.md` §六 第 6 条（梯度裁剪迭代器问题）：证实，且范围略大于旧文的说法：`history_params` 在 `gram_ppo.py:61` 建 Adam 时已被耗尽，裁剪对它从未生效；`ac_adapt_params`、`context_params` 只在第一次小批量生效（`gram_ppo.py:217-220`，`gram_actor_critic.py:369-414`）。
