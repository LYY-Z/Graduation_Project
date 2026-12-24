# 复现步骤

步骤按服务器上实际的做法写出。想先复现主结果（第 10000 次迭代），直接用 `README.md` 第 4、5 节的完整命令与预期数值；本文件给出全部实验的一般步骤。逐位一致的验证方案见 `VERIFY_PLAN.md`。

## 0 准备

1. 环境：Isaac Sim 5.1.0、Isaac Lab 2.3.2、rsl_rl 2.0.0、PyTorch 2.7.0、Python 3.11（完整包列表见 `configs/environment/train_env_packages.txt`）。
2. 工作区目录布局（脚本按此布局写死，相对工作区根目录）：

   ```text
   <工作区>/
   ├── code/gram_wfam/source/     <- src/train_tree/source
   ├── code/gram_wfam_c/source/   <- train_tree 的副本，gram_actor_critic.py 换成 src/variants/a1_fair_control_train 里的
   ├── code/gram_w/source/        <- src/eval_tree/source
   ├── code/gram_w_b4p/source/    <- eval_tree 的副本，换入并加入 src/variants/b4_flag_error_eval 的两个文件
   ├── assets/go2w_description/、assets/go2w_usd/     机器人资产（THIRD_PARTY.md 第 3 节）
   ├── scripts/run_wfam.sh、run_wfam_c.sh             <- scripts/train/
   ├── scripts/cmap/                                  <- scripts/evaluate/ 与 scripts/readout/ 中来自 scripts/cmap 的文件、configs/eval/ 的模板与模型表
   ├── tmp/pp_args.txt                                <- configs/train_args.txt
   ├── tmp/g35/                                       <- 队列控制、积压评测、读数（来源路径见 MANIFEST.md）
   ├── runs/、results/、cache/                         运行时生成
   ```

   每个文件在服务器上的原位置见 `MANIFEST.md` 的"来源"列。
3. 把脚本里的占位路径换成自己的（`docs/SANITIZATION.md`）。`src/` 里的默认资产路径用 `GRAM_GO2W_URDF`、`GRAM_GO2W_USD_DIR` 覆盖。

## 1 层级 C：从头训练

每个运行的启动命令（与 `configs/run_samples/launch_headers/*.head.txt` 记录的一致）：

```bash
cd <工作区>
( export <configs/networks/<网络>.env 中的全部 GRAM_* 变量>
  bash scripts/run_wfam.sh <显卡号> <运行名> 48 $(sed "s/--seed 1 /--seed <种子> /; s/--max_iterations 10000/--max_iterations <迭代数>/" tmp/pp_args.txt) )
```

- 统一输入对称网络（`mirror_fair.env`）用 `scripts/run_wfam_c.sh`，它进入 `code/gram_wfam_c`；误用 `run_wfam.sh` 不报错，但训练出的不是该网络。
- 迭代数决定最后一个检查点的编号：10000 得到 `model_9999.pt`，10001 得到 `model_10000.pt`，23500 得到 `model_23499.pt`。各运行用哪个值见 `README.md` 5.1 节，模型键与检查点的对应见 `configs/eval/cm_models.txt`。
- 参数：`--task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl --id_context default --num_envs 4096 --seed S --max_iterations N --finetune_iterations 0`，后接 32 个 `--motor_fault_indices`（16 个 −1 和 0…15；这是上游的单电机失效表，被失效采样器接管）。
- 耗时：冻结记录与启动说明中的数字是三个训练并排时每个约 6.5 小时（10000 次迭代）。
- 判定：从头训练不要求数字相同，只比较统计结论。同一台机器上，共享网络种子 1 的前 500 次迭代已核对为逐位相同（`scripts/train/drift_launch.sh`、`drift_cmp.py`；冻结记录"代码偏移核对"一项）。

服务器上实际由队列控制器 `scripts/queue_control/qctl.sh` 读 `configs/train_queue.txt` 启动训练、做健康检查，并在读点到达时自动排评测任务。

## 2 层级 B：从检查点到评测输出

1. 评测集：`python scripts/evaluate/p0_sets.py <out.json>` 确定性地生成开发集、测试集、留出集（纯 Python + NumPy，种子写在文件里）。
2. 开发集任务行：`python scripts/cmap/p1b_jobs.py dev <模型键> <检查点文件名>` 从模板 `ca_jobs_g1_template.txt` 生成 9 行（模式 `dep`）；再按网络加上评测前缀（`configs/networks/*.env` 的 `EVAL_PREFIX`；整机与对称网络要去掉模板自带的 `GRAM_LEGSHARE=1`，服务器上由 `qctl.sh` 完成）。实际用过的全部任务行在 `configs/eval/readpoint_jobs_R18_snapshot.txt`，可直接取用。
3. 模型表：在 `scripts/cmap/cm_models.txt` 里要有该模型键一行。
4. 运行一个任务：`scripts/evaluate/evq_one.sh <任务 id> <显卡号>`（从 `jobs.txt` 取行）或读点工作进程 `d1_worker.sh`。核心命令：

   ```bash
   cd <工作区>/code/gram_w
   export <任务行第 5 列的全部变量> W_OUT=<输出前缀> W_MODES=<任务行第 7 列>
   python -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl --id_context default \
       --load_run <运行目录名> --run_name <任意> --logger tensorboard --device cuda:0 --headless --seed 1 \
       --num_envs <第 4 列> <第 6 列，如 --checkpoint model_10000.pt>
   ```

   输出 `<前缀>.json`（汇总）与 `<前缀>.npz`（逐机器人数组）。
5. 判定：同一台机器上与原 `.npz` 用 `scripts/evaluate/cmp_npz.py` 逐位比较；其他机器看差值。

## 3 层级 A：从评测输出到表

- 单个模型的开发集读数：`python scripts/cmap/g29_read.py show <模型键>`（读 `results/ca/G1W_<键>_<块>.npz`）。成功的定义在 `g29_read.py` 的 `rob()`。
- 全部表格与报告：`bash tmp/g35/readout/run_readout.sh`。前置文件在 `configs/readout_inputs/`，按下表放好；`--verify` 用种子 1、2 的旧数据核对，`--check` 只做解封前检查。它引用的参照文件 `readout/ref/` 含结果数字，未放入本包。
- 精简数据：`python tmp/g35/extract.py old|new|evalq` 把评测 `.npz` 抽成只含判读字段的小文件，并校验"由抽取文件算出的读数与由原文件算出的逐位相同"。发布层级 A 的数据时用它的输出。
- 作图：在包根目录运行，数据在 `scripts/plot/fig_data.json`；`FIG_OUT` 指向包外已建好的目录，不设时图片会写进包内。前缀的含义见 `scripts/plot/README.md`。

  ```bash
  mkdir -p ../figs_out
  FIG_OUT=../figs_out python scripts/plot/make_ch345_figs.py fig1-1 fig3-1 fig3-2 fig3-3 fig3-4 fig4 fig5-1 fig5-3 fig5-7 fig5-8
  ```

读数程序的前置文件：

| 本包 `configs/readout_inputs/` | 放到工作区 | 用途 |
|---|---|---|
| `RULES_FROZEN.txt` | `tmp/g35/` | 判读规则已冻结、允许读数的标记；没有它 `run_readout.sh` 拒绝运行 |
| `VALIDITY_LOG.txt` | `tmp/g35/` | 各训练运行的有效性判定记录 |
| `DRIFT_CHECK.txt` | `tmp/g35/` | 代码偏移核对结论 |
| `MANUAL_ITEMS.txt` | `tmp/g35/readout/` | 解封前人工确认项 |
| `P2_FINAL_REPORT.txt`、`M2_REPORT.txt` | `tmp/g35/b4_patch/` | 失效标志评测任务的日志核对结论 |

另需 `configs/train_queue.txt` 放为 `tmp/g35/queue.txt`，积压评测的输出放在 `tmp/g35/evalq/out/`，主评测的输出放在 `results/ca/`。

## 4 换仿真器

`scripts/sim2sim/README.md`。模型由 `build_model.py` 从训练用 URDF 生成；权重由 `server/` 下的导出脚本从检查点导出为 `.npz`；正式评测 `run_formal.py`，判读 `analyze.py`。方案文件在毕业设计仓库 `05_experiments/sim2sim_mujoco_2026-12-22/SIM2SIM_PLAN.md`。

## 5 未随包提供的内容

| 内容 | 说明 |
|---|---|
| 检查点（每个约 12 MB） | 未放入；`configs/eval/checkpoint_registry.tsv` 登记了 md5 |
| 评测逐机器人数据或精简抽取数据 | 未放入；读数结果见毕业设计仓库 `05_experiments/final_results` |
| 机器人网格与 USD | 未放入（URDF 已在包内），获取方式见 `README.md` 第 4 节 |
| 训练环境 | 按 `README.md` 第 3 节安装；包与版本列表见 `configs/environment/train_env_packages.txt` |
| 工作区目录 | 布置目录、替换占位路径的命令见 `README.md` 第 4 节 |
