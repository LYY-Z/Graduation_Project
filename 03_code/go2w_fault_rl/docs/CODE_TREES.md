# 服务器上的代码树：关系、差异、训练与评测各用哪一棵

查法：2026-12-22 在服务器上只读执行 `git rev-parse`、`git log`、`git status`、`diff -rq`，并读了启动脚本。路径相对服务器工作区 `gram_innov/`。

## 1 结论

| 用途 | 服务器代码树 | 入口 | 启动脚本 | 本包位置 |
|---|---|---|---|---|
| 训练：整机、对称、共享网络及两个消融 | `code/gram_wfam` | `python -m source.train` | `scripts/run_wfam.sh` | `src/train_tree` |
| 训练：统一输入对称网络（a1，旧称公平对照） | `code/gram_wfam_c` | 同上 | `scripts/run_wfam_c.sh` | `src/train_tree` + `src/variants/a1_fair_control_train` |
| 评测：全部网络的读点评测、镜像核对（B3）、敏感性（B5）、延迟与误报、检测器闭环（整机与共享网络） | `code/gram_w` | `python -m source.ca_eval` | `scripts/cmap/d1_worker.sh`、`tmp/g35/evalq/evq_one.sh` | `src/eval_tree` |
| 评测：失效标志漏报与错位，对称网络的延迟、误报、检测器闭环（B4 第二阶段） | `code/gram_w_b4p` | 同上 | `evq_one.sh`，任务行带 `EVQ_CODE=<副本树>` | `src/eval_tree` + `src/variants/b4_flag_error_eval` |
| 录像 | `tmp/g35/video/gram_w_vid` | 同上 | `tmp/g35/video/run_all.sh` | `src/eval_tree` + `src/variants/video_eval` |

启动脚本都是先 `cd` 到代码树、`unset PYTHONPATH`、再 `python -m source.<入口>`，所以用哪棵树只由 `cd` 的目录决定，环境变量改不了（`scripts/train/run_wfam.sh` 第 22 行；`scripts/evaluate/evq_one.sh` 第 17、23 行）。

## 2 各代码树的 git 状态

所有代码树是同一个 git 仓库的多个工作区（worktree），共同的根提交是上游 GRAM 的 `ea3f26c`（Create release 1.2.1）。

| 代码树 | 分支 | HEAD | 未提交状态（不计 `.bak*` 备份文件） |
|---|---|---|---|
| `code/gram_wfam` | wfam | `686fa7a` | 7 个已跟踪文件有改动，15 个未跟踪新文件 |
| `code/gram_wfam_c` | — | `686fa7a` | 同上，另有 `gram_actor_critic.py` 的统一输入对照补丁 |
| `code/gram_w` | w | `01eba67` | 3 个已跟踪文件有改动，10 个未跟踪新文件（另有 1 个备份文件 `ca_eval_vid.py.v1_eqtested`，未取） |
| `code/gram_w_c` | — | `01eba67` | 与 `code/gram_w` 的 `source/` 完全相同 |
| `code/gram_w_b4p` | — | `01eba67` | 相对 `code/gram_w`：`ca_eval.py` 不同，多一个 `flag_edit.py` |

`upstream/patches/*.git_state.txt` 是取回时 `git status --porcelain` 的原样输出。其余代码树（`gram`、`gram_dec`、`gram_go2w`、`gram_group`、`gram_trust`）属于早期探索，论文实验不使用，未取回。

提交历史（提交说明原文，取自服务器 git 记录）：

```text
训练树 wfam:
686fa7a wfam: optional extended training fault family (GRAM_FAULT_FAMILY=1, default off) ...
d698359 go2w: register Go2W task; name-based hips, subset joint limits, shared 16-actuator faults, friction/motor context for wheels
560dcd1 go2w: Go2-W articulation and override helper (new file)
7c844fd innov: optional GRAM_HIDE_MOTOR_CONTEXT switch (default off)
cffe516 / 3cfad55 screen: zero-training selective-fallback evaluation
be39e7a parity: restore Isaac Lab v1.0 defaults (mass w/o inertia rescale, PhysX stabilization, 2-quadrant DC motor clip)
49e7aaa compat: Isaac Lab 2.3.2 namespace/API port
ea3f26c Create release 1.2.1          <- 上游
评测树 w: 在 7c844fd 之后另有 16 个早期评测相关提交（eval v2、gram_group、plaus_gate、scaleact 等），最后两个是
c28361f go2w: Go2-W articulation and override helper (new file)
01eba67 go2w: register Go2W task; ...
```

## 3 两棵主代码树之间的差异

两棵树 `source/` 下同名文件 27 个，其中 20 个逐字节相同，7 个不同：

- 相同（20）：`__init__.py`、`algs/__init__.py`、`algs/gram/__init__.py`、`algs/gram/gram_adversary.py`、`algs/gram/legshare.py`、`algs/gram/rjf.py`、`compat/` 4 个、`envs/__init__.py`、`envs/envs_utils.py`、`envs/go2w_assets.py`、`envs/unitree_go2_cfg.py`、`eval.py`、`launcher.py`、`screen_eval.py`、`train.py`、`utils/__init__.py`、`utils/torch_utils.py`。
- 不同（7）：`algs/gram/gram_actor_critic.py`、`gram_on_policy_runner.py`、`gram_ppo.py`、`gram_rollout_storage.py`、`envs/context_env_wrapper.py`、`envs/unitree_go2_custom_env.py`、`utils/cli_utils.py`。
- 只在训练树（14）：`algs/gram/` 下的 `c1c_sched.py clipfix.py d1_train.py flag_delay.py grad_meas.py m736.py noise_reset.py pan.py sym_probe.py teach_pert.py vrho.py yu_assist.py`，`envs/fault_family.py`、`envs/plr_sampler.py`。
- 只在评测树（13）：`ca_eval.py ca_eval_moe.py ca_eval_orig1211.py ca_eval_vid.py collect_enc.py collect_hist.py collect_trans.py det_rule.py p0_eval.py screen_eval_v2.py w_eval.py w_play.py wrench_util.py`。

含义：**评测时网络的前向计算用的是评测树自己的 `gram_actor_critic.py` 和 `legshare.py`**，不是训练树的。`legshare.py` 两边相同；`gram_actor_critic.py` 两边不同（训练树 40443 字节，评测树 47610 字节）。两边对同一检查点给出相同动作这一点，在服务器上用单元测试和小块评测核对过（`docs/as_run_notes/A1_HOWTO_LAUNCH.txt`、`scripts/tests/`）。

## 4 入口的导入范围

静态分析 `from source... import` 得到（含条件导入）：

- 训练入口 `source.train`（训练树 41 个文件）：导入 38 个；不在范围内的 3 个是 `eval.py`、`screen_eval.py`、`compat/io.py`。
- 评测入口 `source.ca_eval`（评测树 40 个文件）：导入 27 个；不在范围内的 13 个是 `ca_eval_moe.py`、`ca_eval_orig1211.py`、`ca_eval_vid.py`、`collect_enc.py`、`collect_hist.py`、`collect_trans.py`、`eval.py`、`screen_eval.py`、`screen_eval_v2.py`、`train.py`、`w_eval.py`、`w_play.py`、`compat/io.py`。
- `ca_eval.py` 还有一处运行时导入：开 `W_DIAG` 时从 `W_CMAP_DIR` 目录导入 `dead_diag.py`（本包 `scripts/evaluate/dead_diag.py`）。论文评测的任务行不带 `W_DIAG`。

范围内的条件导入里有很多只在探索阶段开关打开时才执行（如 `pan.py`、`yu_assist.py`、`m736.py`、`plr_sampler.py`）；发布版开关组合下实际执行到的新文件是 `fault_family.py`、`d1_train.py`、`flag_delay.py`（由 `GRAM_DEP_TRAIN` 触发导入）、`clipfix.py`、`legshare.py`（共享网络）。这一句由读代码得出。

## 5 三处副本树的补丁

**统一输入对照训练补丁（A1）**。`code/gram_wfam_c` 只有 `source/algs/gram/gram_actor_critic.py` 与训练树不同（md5 `11756a0b…`，训练树 `52435b80…`）。新增两个默认关闭的开关 `GRAM_ACT_RAW30`、`GRAM_SIGMA_TYPE`。同一段补丁也装进了评测树的 `gram_actor_critic.py`（md5 `7430f411…`，12-21 替换，替换前的版本在服务器上留有 `.bak_20261221b`），所以统一输入对称网络的评测直接在 `code/gram_w` 里跑。补丁文本：`upstream/patches/variants/a1_fair_control.DIFF.patch`；说明：`docs/as_run_notes/A1_HOWTO_LAUNCH.txt`；测试脚本：`scripts/tests/a1_fair_control/`。

**失效标志出错评测补丁（B4 第二阶段）**。`code/gram_w_b4p` 相对评测树：`source/ca_eval.py`（md5 `babed5bc…`，评测树 `c2db88e0…`）加一个新文件 `source/flag_edit.py`（md5 `6c32b3b7…`）。新增开关 `W_FLAG_DROP`、`W_FLAG_SWAP`，并允许对称网络在 `det`、`deto`、`fa` 模式下读部署条件向量。只在副本树里运行，评测树没有替换。这三个 md5 与 `FREEZE_RECORD_2026-12-21.md` 登记的开头一致。补丁文本：`upstream/patches/variants/b4_flag_error.DIFF.patch`；说明：`docs/as_run_notes/B4_README_PATCH.md`。

**录像补丁**。`tmp/g35/video/gram_w_vid` 是评测树的副本，`source/ca_eval.py` 由 `scripts/video/patch_tree.py` 插入 4 处钩子（`W_VIDREPLAY`、`W_VIDTRAJ`），另加 `source/vid_hooks.py`。只用于录像，不产生论文数字。

## 6 脚本位置对照

| 功能 | 服务器位置 | 本包位置 |
|---|---|---|
| 训练启动 | `scripts/run_wfam.sh`、`scripts/run_wfam_c.sh` | `scripts/train/` |
| 训练队列控制（排队、健康检查、到读点自动排评测） | `tmp/g35/qctl.sh`、`tmp/g35/queue.txt` | `scripts/queue_control/qctl.sh`、`configs/train_queue.txt` |
| 看守、无效运行自动替补、开关自动核对 | `tmp/g35/watchdog.py`、`subst.py`、`swcheck.py` | `scripts/queue_control/` |
| 读点评测工作进程 | `scripts/cmap/d1_worker.sh`、`d1_worker2.sh`、`ca_worker.sh` | `scripts/evaluate/` |
| 积压评测排队器与单任务启动 | `tmp/g35/evalq/evalq.sh`、`evq_one.sh`、`gen/gen_jobs.py`、`autoadd.py` | `scripts/evaluate/` |
| 评测集定义、任务行生成 | `scripts/cmap/p0_sets.py`、`p1b_jobs.py`、`ca_jobs_g1_template.txt`、`cm_models.txt` | `scripts/evaluate/`、`configs/eval/` |
| 有效性判定 | `tmp/g35/validity/validity.py`、`vloop.sh` | `scripts/readout/` |
| 读数 | `scripts/cmap/g29_read.py`、`tmp/g35/readout/ro_*.py`、`run_readout.sh` | `scripts/readout/` |
| 精简数据抽取、npz 逐位比较 | `tmp/g35/extract.py`、`tmp/g35/evalq/cmp_npz.py` | `scripts/evaluate/` |
| 录像 | `tmp/g35/video/` | `scripts/video/` |
| 换仿真器 | `sim2sim/code/` | `scripts/sim2sim/` |
| 测试集任务行生成与放行 | `tmp/g35/b7_build_valid.sh`、`d3a_auto.sh` | `scripts/evaluate/` |
| 作图 | 不在服务器，在毕业设计仓库 `07_thesis/thesis_draft/figs/make_ch345_figs.py` | `scripts/plot/` |
