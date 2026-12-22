# 第三方代码与资产：出处、版本、许可证、我们改了什么

核对方式：2026-12-22 在训练服务器上只读查看了代码树的 git 信息和许可证文件，并把许可证原文取回（`upstream/original_meta/`）。标"仓库记录"的条目来自本仓库已有文档，本轮没有重新核对。

## 1 GRAM（基础代码）

| 项目 | 内容 |
|---|---|
| 名称 | GRAM: Generalization in Deep RL with a Robust Adaptation Module（官方实现） |
| 来源 | `https://github.com/merlresearch/gram`（网址为仓库记录；服务器上的代码树是从本地克隆得到的，远端地址是服务器内的路径，本轮未联网核对网址） |
| 版本 | 提交 `ea3f26ce898d7fdae4cc51497b22e8361a1c3f02`，提交说明 "Create release 1.2.1"（服务器 git 历史的根提交，亲自查看） |
| 许可证 | BSD-3-Clause。原文：`upstream/original_meta/LICENSE.md`（Copyright (c) 2024-2025 Mitsubishi Electric Research Laboratories (MERL)）与 `upstream/original_meta/LICENSES/BSD-3-Clause.md`；REUSE 声明 `upstream/original_meta/reuse_dep5.txt`。两棵代码树里的这几个文件逐字节相同 |
| 上游内含的第三方代码 | 上游 README 声明部分文件改编自 Isaac Lab（BSD-3-Clause，The Isaac Lab Project Developers）和 rsl_rl（BSD-3-Clause，ETH Zurich / Nikita Rudin、NVIDIA），文件头保留了相应版权行 |

**是否整份放入**：放入了两棵代码树 `source/` 下的全部 `.py`（训练树 41 个文件约 0.47 MB，评测树 40 个文件约 0.99 MB），其中包含上游原文件（改过的和没改过的）。理由：BSD-3-Clause 允许再分发修改后的源码，条件是保留版权声明、许可条款和免责声明，本包已保留（文件头未动，许可证原文在 `LICENSE` 与 `upstream/original_meta/`）；体量小；整树保存才能用 md5 证明与实际运行的代码一致。没有放入上游的 `.github/`、`.vscode/`、`.pre-commit-config.yaml`、`.gitignore`。

同时按"上游版本 + 补丁"的方式给出改动范围：

- `upstream/patches/train_tree.vs_upstream_ea3f26c.tracked.diff`：训练树中 git 已跟踪文件相对 `ea3f26c` 的全部差异（`git diff ea3f26c -- source`，含已提交和未提交的改动）。
- `upstream/patches/eval_tree.vs_upstream_ea3f26c.tracked.diff`：评测树同上。
- 未被 git 跟踪的新文件不在 diff 里，直接以文件形式在 `src/` 中，清单见 `upstream/patches/*.git_state.txt`（`??` 行）。
- 上游在 `ea3f26c` 的文件列表：`upstream/upstream_ea3f26c_files.txt`（19 个 `source/*.py`）。

**我们改了什么**（逐文件的类别见 `MANIFEST.md` 的"类别"列；`upstream/UPSTREAM.md` 有提交历史）：

- 适配 Isaac Lab 2.3.2（`source/compat/`，以及对 `train.py`、`eval.py`、`cli_utils.py` 等的接口改动）。
- 增加 Go2-W 任务：`source/envs/go2w_assets.py`（新文件），`unitree_go2_custom_env.py`、`envs_utils.py`、`context_env_wrapper.py`、`cli_utils.py` 中按名字选关节、16 个执行器的强度与失效、轮的摩擦与上下文。
- 训练侧（训练树）：每回合抽取失效组合的采样器 `source/envs/fault_family.py`，被动阻力与部署条件向量 `source/algs/gram/d1_train.py`，四腿共用网络 `source/algs/gram/legshare.py`，梯度裁剪修正 `source/algs/gram/clipfix.py`，以及对 `gram_actor_critic.py`、`gram_on_policy_runner.py`、`gram_ppo.py`、`gram_rollout_storage.py` 的改动（全部在默认关闭的环境变量开关后面）。探索阶段的文献方法对照与诊断代码（`pan.py`、`yu_assist.py`、`plr_sampler.py`、`m736.py`、`vrho.py` 等）保留在树里，论文主结果不使用。
- 评测侧（评测树）：评测程序 `source/ca_eval.py`、部署条件与分窗统计 `source/p0_eval.py`、检测器 `source/det_rule.py`、外力工具 `source/wrench_util.py`，以及早期评测与采集脚本。

## 2 robot_lab（Go2-W 的机器人描述与参考设置）

| 项目 | 内容 |
|---|---|
| 来源 | `https://github.com/fan-ziqi/robot_lab`（仓库记录） |
| 版本 | 仓库记录为标签 v2.3.2、提交 `09f6a9dfdf48f32f38bb851dfa3a7d44db32b270`（`05_experiments/capability_map.CN.md`，记录的是服务器上作为基线使用的那份 robot_lab）。训练用资产目录里没有版本标记，**它与该版本是否逐字节一致本轮未核对** |
| 许可证 | 代码注释（`src/*/source/envs/go2w_assets.py` 第 3–4 行）写明 Apache-2.0。**本轮没有取回 robot_lab 的许可证原文**：它不在允许读取的目录内，资产目录里也没有许可证文件 |
| 本包中的使用 | 没有复制 robot_lab 的源文件。`go2w_assets.py` 是我们写的新文件，其中的 Go2-W 关节初值、执行器分组、轮的速度控制设置参照 `UNITREE_GO2W_CFG` 与 `config/wheeled/unitree_go2w/rough_env_cfg.py` |

## 3 机器人模型资产（不在本包内）

| 资产 | 服务器位置（相对工作区） | 体积 | 说明 |
|---|---|---|---|
| Go2-W URDF 与网格 | `assets/go2w_description/`（`urdf/go2w_description.urdf`、`meshes/`） | 30 MB | 代码注释称取自 robot_lab；原始描述来自宇树。它与宇树官方发布版是否一致未核实（`FACT_CHECK_CODE.md` D6） |
| 由 URDF 转换的 USD | `assets/go2w_usd/` | 24 MB | 2026-11-27 用 Isaac Lab 的 URDF 转换器生成；转换参数原样保存在 `configs/asset_urdf_to_usd_config.yaml` |
| MuJoCo 模型 | `scripts/sim2sim/model/go2w_train.xml`（10 KB，**在本包内**） | — | 由 `scripts/sim2sim/build_model.py` 从同一份 URDF 生成，只含运动学、惯量和基本碰撞体，不含网格 |

获取方式：从 robot_lab 取得 `go2w_description`，用 Isaac Lab 的 URDF 转换器按 `configs/asset_urdf_to_usd_config.yaml` 的参数转换，再用 `GRAM_GO2W_URDF`、`GRAM_GO2W_USD_DIR` 指向它们。

**许可证未核实的两项**：URDF 与网格本身的许可证（宇树发布的描述文件有自己的许可证）；`go2w_train.xml` 作为该 URDF 的衍生文件是否可以公开。公开前需要核对，或把 `go2w_train.xml` 移出本包、只保留生成脚本。

## 4 本人代码的许可证

未定。`REPO_CLEANUP_PLAN.CN.md` 第 6 节第 7 条建议与 GRAM 一致采用 BSD-3-Clause，需作者确认学校或导师没有其他要求。在此之前：

- 带 MERL 版权头的文件及其修改按 BSD-3-Clause（上游许可证要求保留）。
- 本人新写的文件（`src/` 中没有上游版权头的文件、`scripts/`、`configs/`、`docs/`、`tools/`）暂不授予额外权利，`LICENSE` 文件开头有相应说明。

## 5 其他运行时依赖（未放入，只列名）

Isaac Sim、Isaac Lab、rsl_rl、PyTorch、MuJoCo、NumPy、Matplotlib 等按各自许可证使用，本包不含它们的代码。
