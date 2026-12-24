# 逐位一致的核对步骤：发布包代码与原代码树

本文件给出在训练服务器上逐位核对本包代码的步骤，供需要时使用；已完成的核对范围见 `README.md` 第 9 节。V0–V2 不用显卡，V3、V4 用显卡。

目的：核对"论文结果是由本包里的代码产生的"。分两层：文件层（本包文件还原后与服务器代码树逐字节相同）和运行层（用同一检查点、同一任务行，发布包代码的评测输出与原输出逐位相同）。

## 0 约定

- 在训练服务器上做（逐位一致只对同一台机器、同一驱动与软件版本成立）。
- 不改动任何现有文件：所有新文件写到 `<工作区>/tmp/release_verify/`（下称 `$V`），原代码树、`results/`、`runs/` 只读。
- 以下 `<...>` 是要填的真实值；真实的账号名、路径只在命令行上出现，不写进仓库。
- 记录：每一步的命令与输出存到 `$V/log/`，结论写进 `docs/VERIFY_RESULT.md`（新建），不含服务器地址与账号。

## V0 文件层：还原脱敏并核对 md5（CPU，约 1 分钟）

把本包复制到服务器 `$V/pkg/`，然后：

```bash
cd $V/pkg
python tools/desanitize.py --user <账号名> --data /<数据盘> --ws <工作区目录名> --env <环境名> --host <主机名> --check
# 期望: "N files checked, 0 differ"（还原后的 md5 等于 MANIFEST 的"原始 md5"）
python tools/desanitize.py --user ... --out $V/restored      # 写出还原后的整包
```

再与**现在的**服务器代码树比较（实验期间代码树不应再变；若有文件变了，这里会查出来）：

```bash
cd <工作区>
diff -rq code/gram_wfam/source $V/restored/src/train_tree/source -x '*.bak*' -x '__pycache__' -x '*.v1_eqtested'
diff -rq code/gram_w/source    $V/restored/src/eval_tree/source  -x '*.bak*' -x '__pycache__' -x '*.v1_eqtested'
cmp code/gram_wfam_c/source/algs/gram/gram_actor_critic.py $V/restored/src/variants/a1_fair_control_train/source/algs/gram/gram_actor_critic.py
cmp code/gram_w_b4p/source/ca_eval.py   $V/restored/src/variants/b4_flag_error_eval/source/ca_eval.py
cmp code/gram_w_b4p/source/flag_edit.py $V/restored/src/variants/b4_flag_error_eval/source/flag_edit.py
```

通过标准：`diff -rq` 无输出，`cmp` 无输出。若某文件不同：查该文件的修改时间与事件日志，判断是取回之后的合法改动（则重新取回该文件并更新 MANIFEST）还是取回有误。

## V1 搭建发布包代码树（CPU，约 1 分钟）

```bash
mkdir -p $V/code/rel_train $V/code/rel_eval $V/code/rel_train_a1 $V/code/rel_eval_b4 $V/runs
cp -r $V/restored/src/train_tree/source $V/code/rel_train/
cp -r $V/restored/src/eval_tree/source  $V/code/rel_eval/
cp -r $V/code/rel_train/source $V/code/rel_train_a1/ && cp $V/restored/src/variants/a1_fair_control_train/source/algs/gram/gram_actor_critic.py $V/code/rel_train_a1/source/algs/gram/
cp -r $V/code/rel_eval/source  $V/code/rel_eval_b4/  && cp $V/restored/src/variants/b4_flag_error_eval/source/*.py $V/code/rel_eval_b4/source/
ln -s <工作区>/runs $V/code/rel_eval/logs;  ln -s <工作区>/runs $V/code/rel_eval_b4/logs     # 评测只读原运行目录里的检查点
ln -s $V/runs $V/code/rel_train/logs;       ln -s $V/runs $V/code/rel_train_a1/logs          # 训练输出写到 $V/runs，不进原 runs/
```

说明：发布包只含 `source/`，原代码树根目录下还有上游的 `README.md` 等非代码文件和 `logs` 链接；Python 只导入 `source/`，所以只需补 `logs` 链接。

## V2 单元测试（CPU，约 5 分钟）

在发布包代码树上运行服务器已有的测试（脚本里的代码树路径改为 `$V/code/...`，改的是测试脚本的副本）：

| 测试 | 命令（在 `$V` 下的副本中运行） | 通过标准 |
|---|---|---|
| 统一输入对照补丁 | `scripts/tests/a1_fair_control/unit/run_all_ut.sh` | 输出中无 `FAIL`、`Traceback` |
| 失效标志补丁 | `python scripts/tests/b4_flag_error/ut_b4flags.py plain|msym|lsc`（在 `rel_eval_b4` 下） | 三次均 `ALL PASS` |
| 评测集定义 | `python scripts/evaluate/ut_p0_sets.py <p0_sets.py 的输出>` | 通过 |
| 读数程序 | `python scripts/readout/final_readout/ro_test.py` | 通过 |
| 换仿真器判读 | `python scripts/sim2sim/test_analyze.py` | 通过 |

## V3 固定检查点评测逐位一致（显卡）

**做法**：用积压评测的单任务启动脚本 `evq_one.sh`，它支持在任务行的环境变量里写 `EVQ_CODE=<代码树>` 来指定代码树。对同一条历史任务行跑两次：一次用原代码树（重复性基线），一次用发布包代码树；再与历史输出比较。

为什么要基线：服务器上已有的重复性测试显示，同一代码重复运行时除个别接触力诊断数组外逐位相同（`FREEZE_RECORD_2026-12-21.md` 12-21 22:33 条）。先用基线确定哪些数组本身不可重复，再判断发布包代码。

**任务行**（放在 `$V/evalq/jobs.txt`，用 `EVALQ_DIR=$V/evalq` 让输出写到 `$V/evalq/out/`）：从 `configs/eval/readpoint_jobs_R18_snapshot.txt` 原样取下列历史行，每行复制两份，id 分别加后缀 `_ORIG`、`_REL`，`_REL` 的环境变量里加 `EVQ_CODE=$V/code/rel_eval`（b4 行用 `rel_eval_b4`）。

| # | 网络 | 历史任务行 | 机器人数 | 模式 | 代码树 |
|---|---|---|---|---|---|
| 1 | 整机 | `G1W_R18PHC9999_fa0` | 4000 | `dep` | rel_eval |
| 2 | 对称 | `G1W_R18MSYM10000_fa0` | 4000 | `dep` | rel_eval |
| 3 | 共享 | `G1W_R18LSC10000_fa0` | 4000 | `dep` | rel_eval |
| 4 | 共享 | `G1W_R18LSC10000_main0`（80 个失效类） | 8000 | `dep` | rel_eval |
| 5 | 统一输入对照 | `G1W_R18A1S15000_fa0`（也可换成 9999 读点的同块 `G1W_R18A1S19999_fa0`） | 4000 | `dep` | rel_eval |
| 6 | 共享 | `EQ_B4_R18LSC10000_fa0`（积压行） | 4000 | `deto:2,deto:5,deto:10,fa,det` | rel_eval |
| 7 | 对称 | `EQ_B4P_DROP_R18MSYM10000_fa0`（积压行，标签 `B4P_flags`） | 4000 | `deto:0` | rel_eval_b4 |

**命令**（一次只跑一个任务）：

```bash
EVALQ_DIR=$V/evalq bash <工作区>/tmp/g35/evalq/evq_one.sh <id> <显卡号>      # 输出 $V/evalq/out/<id>.{json,npz}
python <工作区>/tmp/g35/evalq/cmp_npz.py results/ca/<历史 id>.npz $V/evalq/out/<id>_ORIG.npz dep dep    # 基线：历史 vs 原代码树重跑
python <工作区>/tmp/g35/evalq/cmp_npz.py results/ca/<历史 id>.npz $V/evalq/out/<id>_REL.npz  dep dep    # 发布包 vs 历史
python <工作区>/tmp/g35/evalq/cmp_npz.py $V/evalq/out/<id>_ORIG.npz $V/evalq/out/<id>_REL.npz dep dep   # 发布包 vs 基线
```

第 6、7 行的历史输出在 `tmp/g35/evalq/out/`，逐模式比较（`cmp_npz.py` 的后两个参数换成各模式前缀，`deto:2` 的前缀写作 `deto_2`）。`cmp_npz.py` 只打印相同与不同的数组个数和名字，不打印数值。

**通过标准**：
- 主标准：`_REL` 与历史输出的全部共有数组逐位相同。
- 若基线 `_ORIG` 与历史输出本身就有数组不同（不可重复的诊断量）：这些数组名单列出，`_REL` 只允许在同一名单内不同，且判读用到的字段（`surv`、`up998`、`tb_tevalfall`、`fall_link`、`cmd`、`p0_w*`，即 `scripts/evaluate/extract.py` 文件头列出的字段）必须全部逐位相同。
- 任一判读字段不同 → 不通过：停下，先用 V0 的 `diff` 确认代码树确实相同，再查环境（驱动、Isaac 版本、是否有并行进程影响），不改标准。

**预计占用**：`gen_jobs.py` 记录 `fa0` 块每次约 90 秒，开发集一块 1.5–8 分钟（`evalq.sh` 文件头），另加每次启动仿真器的时间。7 行 × 2 次：约 12 次小块 + 2 次大块，合计约 **30–45 分钟、单块显卡、同时只有一个评测进程**，显存占用与平时一个评测任务相同。

## V4 短训练逐位一致（显卡）

**做法**：沿用冻结前做过的代码偏移核对（`scripts/train/drift_launch.sh`、`drift_cmp.py`：共享网络种子 1 重跑前 500 次迭代，与原训练的 `model_500.pt` 比较全部张量，当时 177 个张量逐位相等）。

```bash
cp <工作区>/scripts/run_wfam.sh $V/run_rel.sh && sed -i "s#cd \$R/code/gram_wfam#cd $V/code/rel_train#" $V/run_rel.sh    # 只改副本的 cd 一行
( export <configs/networks/leg_shared.env 的 GRAM_* 变量>
  bash $V/run_rel.sh <显卡号> go2w_relverify_lsc_s1 3 $(sed 's/--max_iterations 10000/--max_iterations 501/' <工作区>/tmp/pp_args.txt) )     # 501：与当时的核对相同，保证写出 model_500.pt
cp <工作区>/tmp/g35/drift_cmp.py $V/drift_cmp_rel.py     # 该脚本把两个运行目录写死在开头两行；在副本里把 new 改为 $V/runs/unitree_go2w_custom/*_go2w_relverify_lsc_s1
python $V/drift_cmp_rel.py
```

| # | 网络 | 代码树 | 参照 |
|---|---|---|---|
| 1 | 共享，种子 1 | rel_train | `go2w_r18lsc_s1` 的 `model_500.pt` |
| 2 | 整机，种子 3 或 4 | rel_train | 对应运行的 `model_500.pt`（`GRAM_SAVE_EVERY=500` 的运行才有） |
| 3 | 统一输入对照，种子 1 | rel_train_a1（启动脚本副本的 `cd` 指向它） | `go2w_r18a1_s1` 的 `model_500.pt` |

注意：`run_wfam.sh` 把启动日志写到 `<工作区>/runs/_console/<运行名>.log`、Kit 缓存写到 `<工作区>/cache/kit/<运行名>/`，这两处会新增文件（不改已有文件）；运行名用 `go2w_relverify_` 前缀以便事后清理。

**通过标准**：检查点内全部张量逐位相同，训练日志前 500 行的回报与回合长度逐行相同。

**预计占用**：主对比 10000 次迭代在三个训练并排时约 6.5 小时，按比例 500 次迭代约 20 分钟（单独跑更快）。三个运行依次做，合计约 **40–60 分钟、单块显卡**。

## V5 读数层（CPU）

实验结束、读数解封后：用 `scripts/evaluate/extract.py` 的精简数据，在普通电脑上运行读数程序，输出的各表与论文表格各位数字一致。这一步同时是层级 A 复现的验证，待数据发布方案确定后细化。

## V6 换仿真器（CPU）

`scripts/sim2sim/` 中 17 个服务器文件的 md5 与毕业设计仓库 `05_experiments/sim2sim_mujoco_2026-12-22/` 相同（已核对）。验证：用发布包里的脚本重跑一个无失效单元（一个模型 4000 回合），与原结果比较。冻结记录写明服务器与本机的无失效成功率"逐模型相差不超过 0.0015（不逐位相同）"，所以**同一台机器**上要求逐位相同，跨机器只要求在该幅度内。

## 总计与顺序

| 步骤 | 显卡 | 预计时间 |
|---|---|---|
| V0–V2 | 不用 | 约 10 分钟 |
| V3 | 一块，单进程 | 30–45 分钟 |
| V4 | 一块，单进程 | 40–60 分钟 |
| V5、V6 | 不用 | 视数据而定 |

显卡时间合计约 **1.2–1.8 小时**（一块显卡）。顺序 V0 → V1 → V2 → V3 → V4；V0 不过不做后面的。全部通过后在 `MANIFEST.md` 顶部登记验证日期与结论，并删除 `$V`。

## 说明

- 时间估计取自服务器脚本注释和冻结记录里的数字。
- 核对范围：文件层（V0）覆盖本包全部取回的文件；运行层（V3）为抽样，每种网络取一个种子、开发集的一到两块。
- 历史输出产生时的代码树版本：评测树的 `gram_actor_critic.py` 在 12-21 替换过一次（装入统一输入对照补丁）。第 1–4 行的历史输出若产生于替换之前，V3 同时检验了"替换前后输出不变"；若不通过，要用服务器上保留的 `.bak_20261221b` 版本另行区分原因。
