# 上游代码与补丁

| 项目 | 内容 |
|---|---|
| 上游 | GRAM 官方实现，release 1.2.1，提交 `ea3f26ce898d7fdae4cc51497b22e8361a1c3f02`（服务器 git 历史根提交） |
| 许可证 | BSD-3-Clause，原文在 `original_meta/LICENSE.md`、`original_meta/LICENSES/BSD-3-Clause.md` |
| 上游原始说明 | `original_meta/README.upstream.md`、`environment.upstream.yaml`、`CONTRIBUTING.upstream.md`、`reuse_dep5.txt`（原样保存，仅供出处核对；其中的安装步骤针对上游原环境，不适用于本课题） |
| 上游文件列表 | `upstream_ea3f26c_files.txt`（`git ls-tree -r --name-only ea3f26c`） |

## 补丁

| 文件 | 生成命令（服务器，只读） | 内容 |
|---|---|---|
| `patches/train_tree.vs_upstream_ea3f26c.tracked.diff` | 在 `code/gram_wfam` 执行 `git diff ea3f26c -- source` | 训练树已跟踪文件相对上游的全部差异（20 个文件），含未提交改动 |
| `patches/eval_tree.vs_upstream_ea3f26c.tracked.diff` | 在 `code/gram_w` 执行同一命令 | 评测树同上（22 个文件） |
| `patches/train_tree.git_state.txt`、`eval_tree.git_state.txt` | `git rev-parse HEAD; git status --porcelain` | HEAD 与未提交状态；`??` 行是未跟踪文件，其中带 `.bak` 的是历史备份，未取回 |
| `patches/variants/a1_fair_control.DIFF.patch`、`a1_qctl.diff` | 服务器上已有的文件 | 公平对照：网络文件补丁、启动脚本与队列控制器的差异 |
| `patches/variants/b4_flag_error.DIFF.patch` | 服务器上已有的文件 | 失效标志出错评测补丁 |

未跟踪的新文件不在 diff 里，以完整文件形式放在 `../src/`。

## 从上游还原代码树（未执行，步骤供参考）

1. 取得上游在 `ea3f26c` 的代码。
2. 在其根目录执行 `git apply <本目录>/patches/train_tree.vs_upstream_ea3f26c.tracked.diff`（评测树用另一份）。diff 里的路径字符串经过脱敏，先用 `tools/desanitize.py --out` 还原后的版本才能得到与服务器逐字节相同的文件。
3. 把 `../src/<树>/source/` 中 `MANIFEST.md` 类别为"新文件（未跟踪）"的文件复制进去。
4. 用 `MANIFEST.md` 的 md5 核对。

本包已经直接给出了完整的 `source/`，上面的步骤只在需要证明"改动范围就是这些"时才用。

## 从哪几个函数看起

| 想了解 | 文件与位置 |
|---|---|
| 失效如何采样、何时生效 | `src/train_tree/source/envs/fault_family.py`：`FaultFamily.__init__`（参数，第 142–149 行附近）、`_sample`、`post_step` |
| 被动阻力 | `src/train_tree/source/algs/gram/d1_train.py`：`PassiveRes` |
| 部署条件向量（策略读到的失效标志） | 同上 `deploy_context`；评测侧 `src/eval_tree/source/p0_eval.py`：`deploy_context` |
| 四腿共用网络 | `src/train_tree/source/algs/gram/legshare.py`：`LegShareActor` |
| 对称网络的镜像平均 | `src/train_tree/source/algs/gram/gram_actor_critic.py`：`_ma_mean` |
| 梯度裁剪修正 | `src/train_tree/source/algs/gram/clipfix.py` |
| 评测流程、成功判定用到的量 | `src/eval_tree/source/ca_eval.py` 文件头注释与主循环；`src/eval_tree/source/p0_eval.py`：`P0Rec` |
| 检测器 | `src/eval_tree/source/det_rule.py`：`Cusum`；说明见 `docs/detector_facts.md` |
