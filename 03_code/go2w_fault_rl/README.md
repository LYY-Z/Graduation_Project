# go2w_fault_rl：Go2-W 轮足机器人电机失效下的强化学习控制（毕业设计代码提交包）

本目录是毕业设计"机器人自适应运动控制方法研究与实现"的代码提交包：把训练服务器上**实际运行过的代码**取回后整理而成。只整理、不重构；参与训练和评测计算的代码与服务器逐字节一致，或只因脱敏替换了路径字符串（逐处记录在 `MANIFEST.md`）。

- 第一次取回 2026-12-22；第二次在全部训练、评测和读数结束后进行（服务器时间 2026-12-24），全部文件更新到最终读数时的版本。
- 想先看懂：读第 1–3 节。想复现一个结果：读第 4、5 节。想从论文图表找到代码：读第 7 节。
- **检查点与原始评测数据未随包提供**，读数结果见毕业设计仓库的 `05_experiments/final_results`；用本包复现需从头训练（第 5 节）。核对范围见第 9 节。
- 许可证：本项目自己的代码为 MIT（`LICENSE`），第三方内容保留原许可证（`THIRD_PARTY_NOTICES.md`）。

## 1 这是什么

课题：Unitree Go2-W（12 个腿电机 + 4 个轮电机）在 1–4 个电机力矩为零（电机失效）时的运动控制。仿真为 Isaac Lab，算法为 PPO。代码在开源项目 GRAM（release 1.2.1，BSD-3-Clause）上改造，Go2-W 的机器人描述与参考设置取自 robot_lab（Apache-2.0）。出处、版本、许可证见 `THIRD_PARTY_NOTICES.md` 与 `THIRD_PARTY.md`。

| 论文术语 | 含义 | 内部代号 | 运行名 | 开关文件 |
|---|---|---|---|---|
| 整机网络 | 一个网络读全身观测、输出 16 个电机动作 | phc | `go2w_r18phc_s<种子>` | `configs/networks/whole_body.env` |
| 对称网络 | 整机网络，动作取原输入与左右镜像输入两次前向的平均 | msym | `go2w_r18msym_s<种子>` | `configs/networks/mirror.env` |
| 共享网络 | 四条腿共用一个腿网络，每条腿的观测先换到同一视角（左右镜像 + 后腿前后换位） | lsc、legshare | `go2w_r18lsc_s<种子>` | `configs/networks/leg_shared.env` |
| 统一输入对称网络 | 对称网络，但输入路径和探索噪声参数化改成与共享网络相同；代码和运行记录中称 A1、`mirror_fair`、公平对照 | a1 | `go2w_r18a1_s<种子>` | `configs/networks/mirror_fair.env` |
| 无前后换位（消融） | 共享网络，**只取消后腿的前后换位**；左右镜像和前后腿标志位都保留 | lscfix、FIXED | `go2w_r18lscfix_s<种子>` | `configs/networks/unaligned.env` |
| 无前后腿标志位（消融，论文未列） | 共享网络，前后腿标志位恒为 0；前后换位保留 | lscnobit、NOBIT | `go2w_r18lscnobit_s<种子>` | `configs/networks/no_indicator.env` |

指标"行驶成功率"：机身、髋、大腿和头部在回合中未触地，回合末保持直立，且失效 1 秒后至回合末沿指令方向的平均速度不低于指令的一半（平均指令速度小于 0.2 m/s 时不要求速度），满足以上条件的回合所占比例。k 表示同时失效的电机个数；每个 k 内各失效组合等权平均。实现见 `scripts/readout/g29_read.py` 的 `rob()` 和 `dev()`。

## 2 目录结构与用途

```text
go2w_fault_rl/
├── README.md                 本文件
├── MANIFEST.md               每个文件的来源、原始与本机 md5、改动
├── LICENSE                   本项目代码的 MIT 许可证
├── THIRD_PARTY_NOTICES.md    第三方组件、许可证类型、在包内的位置
├── THIRD_PARTY.md            第三方出处、版本与改动的详细说明
├── assets/go2w_description/  训练所用的 Go2-W URDF（来自 robot_lab，附其许可证；不含网格）
├── src/
│   ├── train_tree/source/    训练代码树（入口 train.py）
│   ├── eval_tree/source/     评测代码树（入口 ca_eval.py）
│   └── variants/             三处副本树中与上面两棵树不同的文件
│       ├── a1_fair_control_train/   统一输入对称网络训练：gram_actor_critic.py
│       ├── b4_flag_error_eval/      失效标志出错评测：ca_eval.py、flag_edit.py
│       └── video_eval/              录像：ca_eval.py、vid_hooks.py
├── scripts/
│   ├── train/                训练启动脚本、代码偏移核对
│   ├── evaluate/             评测集生成、任务行生成、评测启动与排队、测试集放行
│   ├── readout/              有效性判定、单模型读数、全部表格（final_readout/）、独立复算
│   ├── plot/                 论文插图脚本、数据 fig_data.json
│   ├── sim2sim/              换仿真器（MuJoCo）：建模、评测、判读、结果表
│   ├── video/                录像与展示视频
│   ├── queue_control/        服务器排队、看守、开关核对（非复现所必需）
│   └── tests/                统一输入对照补丁、失效标志补丁等的测试
├── configs/
│   ├── networks/             六种网络的训练开关与评测前缀
│   ├── train_args.txt        训练命令行参数；train_queue.txt 训练队列原文
│   ├── eval/                 实际用过的全部评测任务行、模型键表、检查点登记表（含 md5）
│   ├── readout_inputs/       读数程序的前置文件（有效性判定记录、规则冻结标记、核对报告）
│   ├── environment/          训练环境的软件包与版本列表
│   ├── run_samples/          落盘的训练配置（agent_*.yaml、env.yaml）和 24 个训练的启动日志开头
│   └── asset_urdf_to_usd_config.yaml   URDF 转 USD 的参数
├── docs/                     见下表
├── upstream/                 上游出处、许可证、相对上游提交的补丁
└── tools/                    check_package.py（自检）、desanitize.py（还原脱敏以核对 md5）
```

每个 `scripts/` 子目录都有 `README.md` 逐文件说明；全部文件逐个列在 `MANIFEST.md`。

| 文档 | 内容 |
|---|---|
| `docs/REPRODUCE.md` | 三个层级（从头训练、从检查点、从评测数据）的步骤 |
| `docs/RESULTS_MAP.md` | 论文图表、运行名、模型键、任务行、读数表的完整对应 |
| `docs/SWITCHES.md` | 全部环境变量开关：取值、默认、代码位置、含义 |
| `docs/CODE_TREES.md` | 各代码树的关系与差异，训练和评测各用哪棵 |
| `docs/detector_facts.md` | 失效检测器与延迟、误报等评测模式 |
| `docs/SANITIZATION.md` | 脱敏规则与统计 |
| `docs/VERIFY_PLAN.md` | 在训练服务器上做逐位一致核对的步骤 |
| `docs/as_run_notes/` | 服务器上原有的说明，是运行过程的记录，复现时不必阅读 |

文档中以 `07_thesis/`、`04_research/`、`05_experiments/`、`06_reports/` 开头的路径，以及 `REPO_CLEANUP_PLAN.CN.md`、`FREEZE_RECORD_2026-12-21.md`，指毕业设计仓库里的其他文件，不在本包内，只作出处记录。

## 3 环境

**训练与评测（服务器）**，取自训练环境的包列表 `configs/environment/train_env_packages.txt` 和启动日志：

| 项目 | 版本 |
|---|---|
| Python | 3.11.18 |
| Isaac Sim | 5.1.0 |
| Isaac Lab | 2.3.2（包 `isaaclab` 0.54.2） |
| rsl_rl | 2.0.0 |
| PyTorch | 2.7.0+cu128 |
| NumPy / SciPy | 1.26.0 / 1.15.3 |
| gymnasium | 1.2.1 |
| TensorBoard | 2.21.0 |
| 显卡、驱动 | NVIDIA RTX PRO 5000 Blackwell（约 48 GB）×2，驱动 580.178.04 |
| 操作系统 | Linux |

**换仿真器（MuJoCo，独立虚拟环境）**：Python 3.13.12，mujoco 4.2.0，numpy 2.5.5，glfw 2.11.1，PyOpenGL 4.0.0。`render.py`、`render_video.py` 另需 imageio、imageio-ffmpeg、pillow。

**作图**：matplotlib ≥ 3.6，字体宋体（SimSun）与 Times New Roman；入包时用 matplotlib 3.9.4 试跑过 `scripts/plot/README.md` 的命令，12 张图全部生成。

安装：Isaac Sim 5.1.0 与 Isaac Lab 2.3.2 按各自官方说明安装，其余包按列表对齐版本。上游的 `upstream/original_meta/environment.upstream.yaml` 是 GRAM 原来的环境（Isaac Lab 1.0），**不要用它建本课题的环境**。

## 4 准备工作区

脚本按固定的目录布局编写，并含占位路径。先把需要的文件拷成下面的布局，**只在拷贝上**替换占位符，不要改本包。以下只搭第 5 节示例所需的部分；其余文件的原位置见 `MANIFEST.md` 的"来源"列（相对 `$I`）。

```bash
PKG=<本包的绝对路径>
WS=<工作区根目录的绝对路径>          # 对应占位符 /path/to/ws
I=$WS/gram_innov                     # 代码、运行与结果
# Python 解释器须位于 $WS/gram_compatibility/envs/gram_py311_env/bin/python（conda 环境名 gram_py311_env）

mkdir -p $I/code/gram_wfam $I/code/gram_wfam_c $I/code/gram_w $I/scripts/cmap $I/tmp $I/runs $I/assets
cp -r $PKG/assets/go2w_description $I/assets/
cp -r $PKG/src/train_tree/source $I/code/gram_wfam/
cp -r $PKG/src/eval_tree/source  $I/code/gram_w/
# 统一输入对称网络的训练树：训练树的副本，换入一个文件
cp -r $PKG/src/train_tree/source $I/code/gram_wfam_c/
cp $PKG/src/variants/a1_fair_control_train/source/algs/gram/gram_actor_critic.py $I/code/gram_wfam_c/source/algs/gram/
ln -s $I/runs $I/code/gram_wfam/logs         # 训练写 logs/，评测从 logs/ 找检查点，都指向同一处
ln -s $I/runs $I/code/gram_wfam_c/logs
ln -s $I/runs $I/code/gram_w/logs
cp $PKG/scripts/train/run_wfam.sh $PKG/scripts/train/run_wfam_c.sh $I/scripts/
cp $PKG/scripts/evaluate/d1_worker.sh $PKG/scripts/evaluate/p1b_jobs.py $PKG/scripts/readout/g29_read.py \
   $PKG/configs/eval/ca_jobs_g1_template.txt $PKG/configs/eval/cm_models.txt $I/scripts/cmap/
cp $PKG/configs/train_args.txt $I/tmp/pp_args.txt

# 在拷贝上替换占位符
grep -rlE '/path/to/ws|SERVER_USER' $I/code $I/scripts | xargs sed -i "s#/path/to/ws#$WS#g; s#SERVER_USER#$(id -un)#g"
```

机器人模型：URDF 已在包内（`assets/go2w_description/urdf/`），与训练所用文件的 md5 相同。还需两步：

1. 网格（约 30 MB，未随包提供）：从 robot_lab v2.3.2（`https://github.com/fan-ziqi/robot_lab`）的 `source/robot_lab/data/Robots/unitree/go2w_description/meshes/` 取得，放到 `$I/assets/go2w_description/meshes/`。
2. USD：用 Isaac Lab 的 URDF 转换器按 `configs/asset_urdf_to_usd_config.yaml` 的参数转换，放到 `$I/assets/go2w_usd/`。

以上是默认位置；放在别处时用环境变量 `GRAM_GO2W_URDF`（URDF 文件）和 `GRAM_GO2W_USD_DIR`（USD 目录）指定。

## 5 主结果示例：三种网络，第 10000 次迭代

对应论文表 5-1、图 5-1。命令由实际使用的脚本和参数组成。

### 5.1 训练

```bash
cd $I
train () {   # 用法: train <网络开关文件> <运行名> <种子> <显卡号> <迭代数> [启动脚本，默认 run_wfam.sh]
  ( export $(grep '^GRAM_' $PKG/configs/networks/$1.env | xargs)
    bash scripts/${6:-run_wfam.sh} $4 $2 48 $(sed "s/--seed 1 /--seed $3 /; s/--max_iterations 10000/--max_iterations $5/" tmp/pp_args.txt) )
}
train leg_shared  go2w_r18lsc_s1  1 0 10001                  # 共享网络，种子 1，显卡 0；种子 2–4 同样写法
train mirror      go2w_r18msym_s1 1 1 10001                  # 对称网络，种子 1，显卡 1；种子 2–4 同样写法
train whole_body  go2w_r18phc_s1  1 0 10000                  # 整机网络，种子 1；种子 2 同样用 10000
train whole_body  go2w_r18phc_s4  4 1 10001                  # 整机网络，种子 4
train mirror_fair go2w_r18a1_s1   1 0 10000 run_wfam_c.sh    # 统一输入对称网络，种子 1；种子 2、3 同样写法
```

**迭代数。** 存档间隔为 500；最后一次迭代另存一个检查点，编号是迭代数减 1。迭代数必须与模型键指向的检查点（`configs/eval/cm_models.txt` 最后一列）对应，否则评测找不到文件：

| 迭代数 | 得到的检查点 | 用于 |
|---|---|---|
| 10000 | `model_9999.pt` | 整机网络种子 1、2（`R18PHC9999`、`R18PHCS29999`）；统一输入对称网络种子 1–3（`R18A1S19999` 等）；各消融（`R18LSCFXS*9999`、`R18LSCNBS*9999`、`R18LSCKPS19999`） |
| 10001 | `model_10000.pt` | 共享网络、对称网络种子 1–4（`R18LSC10000`、`R18MSYM10000` 等）；整机网络种子 4（`R18PHCS410000`） |
| 23500 | 途中各存档与 `model_23499.pt` | 长训练：`go2w_r18lsc_s2`–`s4`，`go2w_r18msym23_s1`、`go2w_r18msym_s3`、`s4`，`go2w_r18phc23_s1`、`go2w_r18phc_s4` |

**统一输入对称网络必须用 `run_wfam_c.sh`。** 它进入第 4 节建立的 `code/gram_wfam_c`。训练树 `code/gram_wfam` 不认识 `GRAM_ACT_RAW30`、`GRAM_SIGMA_TYPE`，误用 `run_wfam.sh` 不会报错，但训练出的不是这个网络。启动后日志中应有以 `[RAW30]` 和 `[STYPE]` 开头的两行。

- 脚本在后台启动后立即返回，日志在 `runs/_console/<运行名>.log`。先核对日志开头回显的 `GRAM_*` 行与 `configs/run_samples/launch_headers/<运行名>.head.txt` 一致；漏设开关不会报错。`go2w_r18msym_s1`、`go2w_r18msym_s2`、`go2w_r18phc_s1`、`go2w_r18phc_s2` 四份记录中 `GRAM_SAVE_EVERY` 为 2500（开关文件为 500），只影响存档间隔，其余各行应相同。
- 论文实际运行时设定的总迭代数：共享网络种子 1、对称网络种子 1 和 2 为 14500（其中对称网络种子 1 训练到第 10000 次为止），整机网络种子 1 和 2、统一输入对称网络与各消融为 10000，其余为 23500；表 5-1 取第 10000 次迭代的检查点（10000 次的训练取其最后一个检查点 `model_9999.pt`）。总迭代数不影响之前的迭代，依据是 `configs/readout_inputs/DRIFT_CHECK.txt`：501 次与 14500 次两个设置在第 500 次迭代的检查点逐位相同。
- 每个训练 4096 个并行环境；三个训练并排时，每个 10000 次迭代约 6.5 小时。上面的命令按显存分批启动，每块显卡同时不超过 2 个训练。工作区不是 git 仓库时，启动脚本会打印一行 `fatal: not a git repository`，只是取不到提交号，不影响训练。

各网络的规模，可与论文对照：

| 网络 | 策略网络输入维数 | 策略网络参数量 | 探索噪声参数个数 |
|---|---|---|---|
| 整机网络 | 61（53 维观测 + 8 维上下文编码） | 198032 | 16 |
| 对称网络 | 61 | 198032 | 8（左右成对共用） |
| 共享网络 | 84（53 维观测 + 30 维部署条件向量 + 1 位前后腿标志） | 208260 | 4 |
| 统一输入对称网络 | 83（53 维观测 + 30 维部署条件向量） | 209296 | 4 |

整机网络和对称网络另有上下文编码器 6664 个参数，不含在表内。

### 5.2 评测

开发集 357 个失效组合类分成 9 个任务，加上无失效回合，每个模型共 55100 个回合。直接取用当时的任务行：

```bash
cd $I
grep -E '^G1W_(R18LSC10000|R18MSYM10000)_' $PKG/configs/eval/readpoint_jobs_R18_snapshot.txt > tmp/main_jobs.txt     # 18 行
bash scripts/cmap/d1_worker.sh 0 1 $I/tmp/main_jobs.txt      # 参数: 显卡号 工作进程号 任务文件；逐行运行，已有结果的跳过
# 种子 2–4 的模型键: R18LSCS210000 R18LSCS310000 R18LSCS410000 R18MSYMS210000 R18MSYMS310000 R18MSYMS410000
# 整机网络的模型键: R18PHC9999 R18PHCS29999 R18PHCS410000；统一输入对称网络: R18A1S19999 R18A1S29999 R18A1S39999
```

每个任务最终执行的是（在 `code/gram_w` 下，环境变量取自任务行第 5 列）：

```bash
export <任务行第 5 列的全部变量> W_OUT=$I/results/ca/<任务 id> W_MODES=dep
python -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl --id_context default \
    --load_run <运行目录名> --run_name eval --logger tensorboard --device cuda:0 --headless --seed 1 \
    --num_envs <第 4 列> <第 6 列，即 --checkpoint model_10000.pt 或 model_9999.pt>
```

输出 `results/ca/G1W_<模型键>_<分块>.json` 和 `.npz`；失败记录在 `logs_console/ca_status.log`。任务行已带各网络的开关（共享网络 `GRAM_LEGSHARE=1`；对称网络 `GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1`；整机网络不带；统一输入对称网络见第 6 节）。自己写任务行时不要漏：对称网络漏掉时检查点照样能加载、不报错，但会按整机网络前向，读数是错的。

### 5.3 读数

```bash
cd $I
$WS/gram_compatibility/envs/gram_py311_env/bin/python scripts/cmap/g29_read.py show R18LSC10000 R18MSYM10000
```

每个模型输出一行，依次为无失效、k=1、k=2、k=3、k=4 的行驶成功率，保留 3 位小数（5.4 节的表为 4 位）。程序不求种子均值：把同一网络各种子的数值逐列平均即可，或用 `final_readout/run_readout.sh` 一次生成全部表格（第 6 节末）。

### 5.4 预期数值

来自最终读数（2026-12-23），逐种子数值与 `scripts/sim2sim/isaac_h1.json` 相同。用原检查点评测应得到这些数：

| 模型键 | 网络、种子 | 无失效 | k=1 | k=2 | k=3 | k=4 |
|---|---|---|---|---|---|---|
| `R18LSC10000` | 共享，1 | 0.9742 | 0.9450 | 0.8388 | 0.5401 | 0.2562 |
| `R18LSCS210000` | 共享，2 | 0.9485 | 0.9180 | 0.7978 | 0.5225 | 0.2461 |
| `R18LSCS310000` | 共享，3 | 0.9802 | 0.9405 | 0.8195 | 0.5206 | 0.2303 |
| `R18LSCS410000` | 共享，4 | 0.9722 | 0.9227 | 0.8020 | 0.5283 | 0.2429 |
| **共享网络均值** | 4 个种子 | 0.9688 | 0.9316 | **0.8145** | **0.5279** | 0.2439 |
| `R18MSYM10000` | 对称，1 | 0.9785 | 0.9025 | 0.7391 | 0.4431 | 0.1808 |
| `R18MSYMS210000` | 对称，2 | 0.9828 | 0.8972 | 0.7315 | 0.3944 | 0.1491 |
| `R18MSYMS310000` | 对称，3 | 0.9828 | 0.8940 | 0.7401 | 0.4420 | 0.1800 |
| `R18MSYMS410000` | 对称，4 | 0.9710 | 0.8972 | 0.7296 | 0.4339 | 0.1795 |
| **对称网络均值** | 4 个种子 | 0.9788 | 0.8978 | **0.7351** | **0.4283** | 0.1723 |
| `R18PHC9999` | 整机，1 | 0.9683 | 0.8632 | 0.6113 | 0.2845 | 0.1055 |
| `R18PHCS29999` | 整机，2 | 0.9715 | 0.8648 | 0.6275 | 0.3143 | 0.1162 |
| `R18PHCS410000` | 整机，4 | 0.9640 | 0.8705 | 0.6493 | 0.3187 | 0.1316 |
| **整机网络均值** | 3 个种子 | 0.9679 | 0.8662 | **0.6294** | **0.3058** | 0.1178 |

从头训练时（不同显卡或软件版本不会逐位相同），看下面三点是否成立：

1. 单个种子落在上表各种子范围附近：共享网络 k=2 为 0.798–0.839、k=3 为 0.521–0.540；对称网络 k=2 为 0.730–0.740、k=3 为 0.394–0.443。这是 4 次训练的实测范围，不是保证的上下限。
2. 共享网络均值高于对称网络，差值约 +0.079（k=2）和 +0.100（k=3），超过判别阈值 0.05；原实验 4×4=16 组种子间两两比较全部为正。
3. 无失效时两者相近，每个种子的行驶成功率均不低于 0.948。

### 5.5 结果摘要

与论文第 5 章一致，数字均为行驶成功率。

- **主结果（第 10000 次迭代，开发集）**：共享网络在 k=2、k=3 时比对称网络高 0.079 和 0.100；以对称网络均值为基准，k=2、3、4 的相对提升为 10.8%、23.2%、41.5%，16 组种子间两两比较全部为正。测试集、划分前单独留出的 216 类以及 MuJoCo 中的差距方向相同。
- **训练效率**：共享网络第 5000 次迭代达到的水平，对称网络约需 3.4 至 3.9 倍的迭代次数才能达到（在相邻评测点之间线性插值估计）；整机网络训练至第 23499 次迭代仍未达到。训练至约 23500 次迭代时，对称网络的行驶成功率与共享网络相近。
- **统一输入对照**：统一输入路径与探索噪声参数化后，共享网络仍比统一输入对称网络高，k=2、k=3 的差值为 0.040 和 0.051，12 组两两比较全部为正。

## 6 各实验的开关与脚本入口

训练都由 `scripts/train/run_wfam.sh`（统一输入对称网络用 `run_wfam_c.sh`）启动，开关取自 `configs/networks/`，命令与迭代数见 5.1 节。"任务行"指 `configs/eval/` 里实际用过的行，"读点"= `readpoint_jobs_R18_snapshot.txt`，"积压"= `evalq_jobs_snapshot.txt`。"读数表"是 `final_readout/ro_readout.py` 输出的文件名前缀。数字为 k=2 / k=3 行驶成功率。

| 实验 | 训练 | 评测任务行与开关 | 读数表 | 预期结果 |
|---|---|---|---|---|
| 主比较（第 10000 次） | `leg_shared`、`mirror` 各种子 1–4；`whole_body` 种子 1、2、4（3、5 无效） | 读点，`G1W_<模型键>_*`，模式 `dep` | T01、T02 | 共享 0.815/0.528，对称 0.735/0.428，整机 0.629/0.306 |
| 长训练 | `--max_iterations 23500`，运行名见 5.1 节的迭代数表 | 读点，第 5000、10000、14500、19000、23499 次的模型键 | T03 | 第 23499 次：共享 0.798/0.513，对称 0.807/0.534，整机 0.716/0.394 |
| 统一输入对称网络 a1 | `mirror_fair`，种子 1–3，10000 次迭代，`run_wfam_c.sh`；代码树为 `train_tree` 换入 `variants/a1_fair_control_train`（第 4 节） | 读点，`G1W_R18A1S*`，前缀 `GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1` | T06 | 0.775/0.477 |
| 消融：无前后换位（lscfix） | `unaligned`（`GRAM_LS_FIXED=1`），种子 1–3 | 读点，`G1W_R18LSCFXS*`，前缀带 `GRAM_LS_FIXED=1` | T07、T08 | 0.767/0.463 |
| 消融：无前后腿标志位（lscnobit，论文未列） | `no_indicator`（`GRAM_LS_NOBIT=1`），种子 1、2 | 读点，`G1W_R18LSCNBS*`，前缀带 `GRAM_LS_NOBIT=1` | T07、T09 | 0.803/0.503 |
| 标志延迟、误报、检测器闭环 | 不另训练；三种网络种子 1、2 | 积压，标签 `B4`、`B4P_msym`；模式 `deto:2,deto:5,deto:10,fa,det` | T12 | 共享，检测器闭环 0.807/0.514 |
| 标志漏报、错位（论文只在 6.2 节提及） | 同上 | 积压，标签 `B4P_flags`；`W_FLAG_DROP`、`W_FLAG_SWAP`，代码树 `eval_tree` 换入 `variants/b4_flag_error_eval` | T12 | 共享，漏报 0.468/0.304，同腿错位 0.462/0.267 |
| 敏感性 | 同上 | 积压，标签 `B5`；失效时刻 `W_ONSET=1/500`，力矩上限 ×0.75/×1.5，被动阻力 `W_P0_PASSIVE=0,0` 或 `0.4,1.0`，固定指令网格 | T13 | 共享 − 对称在各条件均为正，+0.038 至 +0.120 |
| 测试集 | 同主比较 | 积压，标签 `B7`，id 含 `_test_`；由 `scripts/evaluate/b7_build_valid.sh` 生成，`d3a_auto.sh` 在主比较与统一输入对照判定之后放行 | T14 | 共享 0.795/0.556，对称 0.715/0.426，整机 0.620/0.298 |
| 换仿真器 MuJoCo | 同主比较第 10000 次的 11 个模型 | `scripts/sim2sim/run_formal.py` → `analyze.py --isaac isaac_h1.json` → `summarize.py` | — | 共享 0.804/0.517，对称 0.737/0.426，整机 0.623/0.294 |
| 改变训练失效个数分布（lsckp，论文未采用） | 共享网络 + `GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25`，种子 1 | 读点，`G1W_R18LSCKPS1*` | T07、T10 | 0.681/0.384 |

全部读数表由 `scripts/readout/final_readout/run_readout.sh` 一次生成，需要全部运行的评测输出和 `configs/readout_inputs/` 的前置文件，放置位置见 `docs/REPRODUCE.md` 第 3 节。

## 7 论文图表与脚本、数据的对应

编号以论文第五版源稿为准。图由 `scripts/plot/make_ch345_figs.py <前缀>` 生成；**脚本里的前缀是历史文件名，与论文图号不同**。

| 论文图 | 题注 | 作图前缀 | 数据 |
|---|---|---|---|
| 图 1-1 | 技术路线 | `fig1-1` | 示意图 |
| 图 3-1 | Go2-W 的 16 个电机编号与失效组合示例 | `fig3-1` | `fig_data.json` 的 `fig3_1_fault_example` |
| 图 3-2 | 电机失效场景示意 | `fig3-4` | 示意图 |
| 图 3-3 | 失效镜像类在各评测集合中的分布 | `fig3-2` | `fig3_2_split`；集合由 `scripts/evaluate/p0_sets.py` 生成 |
| 图 3-4 | 单个评测回合的时间线 | `fig3-3` | 示意图 |
| 图 4-1 | 三种策略网络结构示意 | `fig4-1` | 示意图；实现见 `gram_actor_critic.py`、`legshare.py` |
| 图 4-2 | 观测对齐的视角重排与无前后换位对照 | `fig4-2` | 示意图；实现见 `legshare.py` |
| 图 4-3 | 系统总体框图 | `fig4-3` | 示意图 |
| 图 5-1 | 三种网络在开发集上按失效电机数分层的行驶成功率 | `fig5-1` | `fig5_1_capability` ← T01 |
| 图 5-2 | 存活率与行驶成功率的分解 | `fig5-7` | `fig5_7_survival` ← T05 |
| 图 5-3 | 失效前后三种网络的行为对比 | `fig5-9` | 录像关键帧与速度曲线（`scripts/video/`），素材未随包提供 |
| 图 5-4 | 行驶成功率随训练迭代次数的变化 | `fig5-3` | `fig5_3_longrun` ← T03 |
| 图 5-5 | 失效标志延迟下的行驶成功率变化 | `fig5-8` | `fig5_8_delay` ← T12 |

| 论文表 | 题注 | 脚本或数据来源 |
|---|---|---|
| 表 1-1 | 故障容错运动控制代表性工作的特征对比 | 文献整理，无脚本 |
| 表 2-1 | Go2-W 主要参数 | 产品资料，无脚本 |
| 表 3-1 | 仿真与控制主要参数 | `configs/run_samples/env.yaml`；`src/train_tree/source/envs/` 的 `go2w_assets.py`、`unitree_go2_custom_env.py` |
| 表 3-2 | 失效组合数与镜像类数 | `scripts/evaluate/p0_sets.py`（测试 `ut_p0_sets.py`） |
| 表 4-1 | 腿网络输入的组成 | `src/train_tree/source/algs/gram/legshare.py` |
| 表 4-2 | PPO 主要超参数 | `configs/run_samples/agent_*.yaml` |
| 表 4-3 | 奖励函数各项、公式及权重 | `configs/run_samples/env.yaml`；`unitree_go2_custom_env.py` |
| 表 5-1 | 开发集上按失效电机数分层的行驶成功率 | T01 |
| 表 5-2 | 测试集上的行驶成功率 | T14 |
| 表 5-3 | 统一输入对照实验结果 | T06 |
| 表 5-4 | 结构消融实验结果 | T07 |
| 表 5-5 | 失效标志不同条件下的行驶成功率 | T12（种子 1、2 的均值） |
| 表 5-6 | 不同条件下的行驶成功率 | T13（种子 1、2 的均值） |
| 表 5-7 | 两个仿真器中的行驶成功率 | Isaac Lab 各行为 T01；MuJoCo 各行为 `scripts/sim2sim/summarize.py` |

算法 4-1（训练流程）对应 `src/train_tree/source/algs/gram/gram_on_policy_runner.py`、`gram_ppo.py` 和 `src/train_tree/source/envs/fault_family.py`。运行名、模型键与任务行的逐项对应见 `docs/RESULTS_MAP.md`。

## 8 不随包提供的内容

检查点与原始评测数据未随包提供，读数结果见仓库 `05_experiments/final_results`（最终读数为其中的 `readout_2026-12-23d/`）。

| 内容 | 没有它不能做什么 | 说明 |
|---|---|---|
| 检查点（每个约 12 MB） | 不能跳过训练直接评测；MuJoCo 评测的权重也由检查点导出 | `configs/eval/checkpoint_registry.tsv` 登记了大小和 md5 |
| 原始评测数据（`.npz`） | 不能用 `run_readout.sh` 重算论文表格 | 表格结果见上述目录 |
| 机器人网格与 USD | 不能启动 Isaac Lab 仿真 | 获取方式见第 4 节；MuJoCo 模型 `scripts/sim2sim/model/go2w_train.xml` 已在包内，不需要网格 |
| 图 5-3 的录像关键帧 | 不能重画图 5-3 | 见仓库 `07_thesis/media/` |

## 9 核对范围与说明

- **核对范围**：文件一致性、语法检查与不依赖仿真器的单元测试（见第 11 节）；训练与评测需按第 4 节布置目录后在装有 Isaac Lab 的机器上运行。
- **作图数据**：`fig_data.json` 中图 5-1、5-2、5-4、5-5 的数字已与最终读数的表格逐个比对，全部相符。
- **训练开关**：24 份启动日志开头的 `GRAM_*` 行与 `configs/networks/*.env` 逐项比对，除第 5.1 节说明的存档间隔和 `lsckp` 另设的 `GRAM_FF_KP` 外全部一致。
- **训练次数**：共享网络和对称网络各 4 次训练全部有效；整机网络训练 5 次，其中 3 次有效（种子 3、5 的无失效行驶成功率低于 0.90，按规则不进入比较）。判定程序为 `scripts/readout/validity.py`，记录在 `configs/readout_inputs/VALIDITY_LOG.txt`。
- **种子 1、2 的训练早于训练代码的最后一次修改**（之后加入的开关默认关闭）；共享网络种子 1 已核对前 500 次迭代逐位相同。
- **脚本与代码树**：脚本保持服务器上的原样，依赖第 4 节的目录布局；代码树含探索阶段的文件和分支，为保持与实际运行的代码一致而保留，`MANIFEST.md` 的"类别"列标明哪些文件在入口的导入范围内。

## 10 内部用语

| 用语 | 含义 |
|---|---|
| 读点 | 训练过程中取出检查点做评测的迭代次数，如 10000、23499 |
| 模型键，如 `R18LSCS210000` | 共享网络、种子 2、第 10000 次迭代；种子 1 省略 `S1`。`PHCL`、`MSYML` 是种子 1 的 23500 次长训练 |
| 分块 `fa0 fb0 k10 w20 main0–main4` | 开发集的 9 个评测任务 |
| 冻结、封存、解封 | 判读规则写定（冻结）之前不允许读新结果（封存）；写定后放行（解封）。标记文件 `RULES_FROZEN.txt` |
| 积压评测 | 显卡空闲时补跑的评测，由 `evalq.sh` 排队 |
| B1–B7 | 评测项目：B1 存活与行驶拆分，B3 镜像组合核对，B4 失效标志不完美，B5 敏感性，B6 文献方法，B7 测试集 |
| T3、T4、T5a、T5b | 训练项目：统一输入对照、无前后换位、无前后腿标志位、改变失效个数分布 |
| 公平对照、A1、`mirror_fair`、`a1_fair_control` | 统一输入对称网络及其对照实验的旧称，保留在代码、目录名和运行记录中 |
| T01–T16 | 读数程序输出的表格编号，与上一行无关 |
| 失驱、dead、`kdead` | 电机失效（力矩为零） |
| `W_DMASK=grp:4+8` | 失效组合。电机编号 = 4×类型 + 腿；类型 0 髋、1 大腿、2 小腿、3 轮；腿 0 左前、1 右前、2 左后、3 右后 |
| 普通网络、普通加对称、四腿共用 | 读数程序里对整机网络、对称网络、共享网络的叫法 |
| `dep`、`deto:D`、`fa`、`det` | 评测模式：真实失效标志、标志延迟 D 步（每步 0.02 s）、误报、检测器闭环 |
| 源码注释与运行记录中的 `12-08 S2`、`§7.50`、`coordinator`、`referee`、`reviewer`、`agent` 等 | 开发过程的内部标记：日期、工作笔记的章节号，以及开发中使用人工智能编程工具时的分工称呼；与代码功能无关，为保持与服务器版本逐字节一致而未改 |
| `configs/readout_inputs/MANUAL_ITEMS.txt` 中的"主线程、执行者" | 读数流程中的分工标记，含义同上一行：执行者负责执行并报告，主线程负责登记该文件 |

## 11 自检

```bash
python tools/check_package.py        # 文件清单、md5、敏感字样、大文件、缓存与空目录、.py 语法；退出码 0 为通过
```

以下测试不需要仿真器和显卡，装有 NumPy 的普通电脑即可在包根目录运行。`-B` 使 Python 不写缓存，`sets.json` 写到包外：

```bash
python -B scripts/evaluate/p0_sets.py ../sets.json       # 生成评测集：开发集 8/49/150/150 类，测试集 0/15/79/150 类，留出集 0/0/51/165 类（k=1–4）
python -B scripts/evaluate/ut_p0_sets.py ../sets.json    # 评测集的单元测试，应输出 ALL PASS
python -B scripts/readout/g29_read.py selftest           # 单模型读数程序，应输出 selftest PASS
python -B scripts/readout/final_readout/ro_test.py       # 全部表格的读数程序，应输出 ALL PASS
```

其余测试的运行条件见 `scripts/tests/README.md`。
