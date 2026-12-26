# B4 评测补丁（第二阶段）：待独立代码审查，**未部署、未排队**

写于 2026-12-21。依据：方案 v3.1（md5 `2f4f63c0f0734414d980f9af66a303dc`）5 节 B4、7 节 U8。服务器上的位置：`/path/to/ws/gram_innov/tmp/g35/b4_patch/`，补丁副本树 `/path/to/ws/gram_innov/code/gram_w_b4p/`（现行评测树 `code/gram_w` 一字未动）。

## 1. 补丁范围（只有两个文件）

基于现行评测树：`code/gram_w/source/ca_eval.py`（md5 `c2db88e0…`，12-13 13:20）与 `…/algs/gram/gram_actor_critic.py`（md5 `7430f411…`，12-21 已替换版）。**`gram_actor_critic.py` 没有改**（副本与现行逐字节相同）；断言限制在 `ca_eval.py` 里，不在网络里。

| # | 文件 | 改动 | 默认 |
|---|---|---|---|
| 1 | `source/ca_eval.py`（+10 行，改 1 行） | 镜像平均网络（MSYM）读部署上下文的条件 `_madep` 从 `lat_mode == "dep"` 扩到 `lat_mode == "dep"` 或（`W_DET=1` 且模式为 `det`、`deto`、`deto:D`、`fa`）。仍要求 `W_P0_MAVG_DEP=1` 与 `W_P0=1`；不开 `W_P0_MAVG_DEP` 时仍报原来的 `AssertionError`。 | 关（不带 `W_P0_MAVG_DEP=1` 行为不变） |
| 2 | `source/ca_eval.py` | 新开关 `W_FLAG_DROP=1`（漏报）、`W_FLAG_SWAP=leg`（同腿错位）、`W_FLAG_SWAP=mirror`（镜像腿同类电机错位）；只作用于模式 `deto`、`deto:D`（真值标志，延迟 D 步）；要求 `W_DET=1 W_P0=1`；`DROP` 与 `SWAP` 互斥 | 关 |
| 3 | `source/flag_edit.py`（新文件） | 纯 torch 函数 `flag_edit(entries, drop, swap)`，规则见下 | — |

**选法（方案 B4 写死"编号最小"，其余细节在此固定，审查时请核对）**：每个机器人只改**当前被标记的编号最小的电机** a*（电机号 a = 4×类型 + 腿，类型 0 髋 1 大腿 2 小腿 3 轮，腿 0 FL 1 FR 2 RL 3 RR；k = 1 时 a* 就是唯一的失驱电机）。
- `drop`：去掉 a* 的标志。
- `leg`：标志移到同一条腿上**第一个未被标记**的电机，按类型 (类型+1, +2, +3) mod 4 的顺序找；该腿其余电机都已被标记时标志留在原处（不注入错误）。
- `mirror`：标志移到镜像腿的同类电机（腿 0↔1、2↔3）；若该电机本来就被标记，两个标志合并（净效果等于 `drop`）。
- 没有任何标志的机器人不动；非电机的 14 个上下文项不动；输出值只取 −5.0 / 0.0（与 `context_entries()` 一致）。

漏报的"始终不给"、延迟与错位的叠加：开关作用在 `deto:D` 给出的标志上，所以 `deto:0` + 开关 = 失驱瞬间给错标志；`deto:D` + 开关 = 晚 D 步给错标志。方案 B4 条件 4、6、7 取 `deto:0`（草稿作业文件如此生成）。

## 2. 测试（服务器，CPU，`code/gram_w_b4p` 下，三种网络各一次，网络结构用对应真实运行的 `params/agent.yaml`）

脚本 `ut_b4flags.py`（`plain | msym | lsc`），输出 `ut_plain.out`、`ut_msym.out`、`ut_lsc.out`。方法与 `scripts/cmap/ut_mavgdep.py` 相同：把 `ca_eval.py` 里把上下文交给策略的代码块逐字切出，在真实的 `GRAMActorCritic` 上执行，新旧两份各跑一遍。

| 测试 | 内容 | plain | msym | lsc |
|---|---|---|---|---|
| T0 | `flag_edit` 三种规则对独立的 python 循环参照实现逐位相同（600 个机器人，含 0–4 个标志、整条腿被标记、镜像撞车），关闭时返回原对象 | 通过 | 通过 | 通过 |
| T1 | 开关关闭：新旧代码块动作均值逐位相同（模式 dep / full，`W_P0_MAVG_DEP` 0/1），标志编辑语句为空操作 | 通过 | 通过 | 通过 |
| T2 | 仅 msym：`deto:2`、`deto:0`、`fa`、`det` 旧代码 `AssertionError`；新代码不带 `W_P0_MAVG_DEP` 仍同样报错；带 `W_P0_MAVG_DEP=1` 读 `ctx_hat`，等于旧代码在 full 模式用 `ctx_hat` 替换后的结果（逐位）；dep 模式不变 | — | 通过 | — |
| T3 | 仅 msym：镜像平均两次前向都用同一个（被编辑过的）上下文：手算 0.5·(f(o,E(c)) + M·f(Mo,E(Mc))) 与新代码输出逐位相同，对 无编辑 / drop / leg / mirror 四种 | — | 通过 | — |
| T4 | 注入的错误标志确实到达策略输入：编辑后上下文 = 参照实现的标志、非电机项不变；变化的项恰为 ±5 且只在标志模式改变处；策略实际读到的张量（msym 的 `ac._ma_ctx`、lsc 的 `ac._ls_ctx`）与编辑后上下文逐位相同；plain / lsc 的动作均值等于对编辑后上下文的独立前向；动作均值与未编辑相比不同 | 通过 | 通过 | 通过 |

计数：plain 26 项、msym 42 项、lsc 29 项，全部通过（"ALL PASS"）。仿真层面的测试（同一副本树，经评测积压运行器 `EVQ_CODE`，小块 `fa0`，4000 个机器人）见 `P2_SIM_TESTS.txt`。

## 3. 部署步骤草稿（**审查通过后才做；现在不做**）

方案 A（推荐，现行树一字不动）：不部署。B4 第二阶段的作业行带 `EVQ_CODE=/path/to/ws/gram_innov/code/gram_w_b4p`，评测积压运行器会在该树里启动评测；草稿作业文件 `b4_phase2_draft_jobs.txt`（140 行：MSYM 的 d = 2、5、10、误报、检测器闭环 14 行；漏报、同腿错位、镜像错位 × 6 个模型 × 7 块 126 行）。只需审查通过后 `bash tmp/g35/evalq/evalq.sh add tmp/g35/b4_patch/b4_phase2_draft_jobs.txt`。

方案 B（原子替换现行树，仅当审查人要求）：
1. `touch tmp/g35/evalq/PAUSE`，等运行中的积压作业结束（`evalq.sh status`）；读点评测（d1 工作进程）也会读 `gram_w`，所以还要确认没有 `source.ca_eval` 进程（`ps -u SERVER_USER`），在两个读点评测之间的空档做。
2. 备份：`cp -p code/gram_w/source/ca_eval.py code/gram_w/source/ca_eval.py.bak_20261221c`，记 md5（`c2db88e0…`）。
3. 先放新文件 `source/flag_edit.py`，再用临时文件 + `mv` 替换 `ca_eval.py`（`gram_w_b4p/source/ca_eval.py`，md5 见 `MD5SUMS.txt`）。
4. 在 `code/gram_w` 下重跑三个 `ut_b4flags.py`，再用评测积压运行器重跑 `EQP2_OFF_*`（开关关闭、三种网络，必须与旧读数逐位相同）。
5. `rm tmp/g35/evalq/PAUSE`。

回滚：`mv ca_eval.py.bak_20261221c ca_eval.py`，删 `flag_edit.py`。

## 4. 没有做的、以及请审查人看的几点

- 开关对 `fa`、`det` 模式不起作用（方案条件 6、7 是"真值标志被移位"，只在 `deto` 路径上有定义）。
- k = 1 的类做 `drop` 等于一个标志都不给（等同"不知道失驱"），不是 k ≥ 2 的"少一个"；论文里要分开写。
- 同腿错位时"第一个未被标记"的顺序（类型 +1, +2, +3）是本补丁固定的，方案没有写；镜像错位撞上已标记电机时两标志合并。
- MSYM 在 `det`（检测器闭环）模式下读部署上下文只是去掉断言；检测器内部不读策略网络，没有单独测试。
- 草稿作业文件里的评测未跑过 MSYM 的 `deto:0` 以外的真实仿真读数；仿真小块冒烟见 `P2_SIM_TESTS.txt`。
