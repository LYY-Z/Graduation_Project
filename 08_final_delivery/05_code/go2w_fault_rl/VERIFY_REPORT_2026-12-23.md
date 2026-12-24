# 代码提交包核对报告（2026-12-23）

服务器端只读核对，时间约 20:52–21:10（服务器时间），全部训练和评测已结束。路径均相对服务器工作区 `gram_innov/`、本包根目录或本仓库根目录。除新增本报告外，没有改动包内任何文件，没有做 git 操作。

## 1 结论

**核心代码一致，包没有跟上最后一天的实验，现状还不适合直接提交。**

- 训练树、评测树、公平对照副本树、失效标志出错副本树的全部 `.py`，与服务器当前文件逐字节一致，且没有多出或缺少文件。最终读数所用的两个主程序也与包内版本一致。
- 与服务器现状不同的有 7 个服务器文件：3 个是任务行和登记表快照（取回后又追加），4 个是录像脚本（取回后又修改）。另有 1 个来自本仓库的作图脚本过期。它们都不参与训练和评测计算。
- 公平对照 a1、消融 lscfix 和 lscnobit 的代码与开关都在包内，并与实际启动日志相符。缺的是它们完成后的运行记录、测试集任务行和少量脚本。
- 未发现口令、密钥、服务器地址、账号、姓名、学号、邮箱、学校名、权重或缓存。
- README 能让人看懂目录，但不足以让没接触过项目的老师复现主结果：缺数据与检查点，评测命令不完整，没有预期数字。

本次是文件层核对和静态检查，**没有运行仿真、训练或评测**，不能代替 `docs/VERIFY_PLAN.md` 的 V3、V4（输出逐位一致）。

## 2 一致性核对

### 2.1 汇总

| 核对项 | 文件数 | 通过 | 做法 |
|---|---|---|---|
| 包内文件与 `MANIFEST.md` 的本机 md5 | 278 | 278 | `tools/check_package.py`，写入本报告之前运行，问题数 0 |
| 脱敏可还原（还原后 md5 等于清单"原始 md5"） | 250 | 250 | `tools/desanitize.py --check` |
| 服务器文件：现在的 md5 等于清单"原始 md5" | 213 | 206 | 服务器端 `md5sum`；7 个不同，见 2.3 |
| 服务器命令输出（`gen/`） | 30 | 30 | 配置、差异文本比 md5；18 份启动日志开头逐行比对；读点任务行快照是现文件的前缀；2 份 git 状态和上游文件列表内容相同（git 状态文件首行另加了提交号） |
| 来自本仓库的文件 | 7 | 6 | 与原位置比 md5；1 个不同，见 2.3 |

### 2.2 代码树整树比对（包内还原 md5 与服务器现有 `source/` 下全部 `.py`）

| 服务器代码树 | 用途 | 文件数 | 结果 |
|---|---|---|---|
| `code/gram_wfam` | 训练：三种网络和消融 | 41 | 全部一致 |
| `code/gram_wfam_c` | 训练：公平对照 | 41 | 全部一致 |
| `code/gram_w` | 评测 | 40 | 全部一致 |
| `code/gram_w_b4p` | 评测：失效标志出错等 | 41 | 全部一致 |
| `tmp/g35/video/gram_w_vid` | 录像 | 41 | 仅 `vid_hooks.py` 不同 |

读数程序：最终读数 `readout_2026-12-23d` 的 `RUN_INFO.txt` 记录了 `ro_lib.py`、`ro_readout.py` 的 md5，与清单中的原始 md5 相同。

### 2.3 不一致清单

| 包内文件 | 差异 | 影响 |
|---|---|---|
| `configs/eval/evalq_jobs_snapshot.txt` | 包内 693 行，现 892 行；只有追加。新增含测试集与附加评测集（B7）168 行 | 查不到测试集确认评测的实际任务行 |
| `configs/eval/cm_models.txt` | 377 行，现 394 行；只有追加 | 缺 a1、消融等的最终模型键，对应任务无法启动 |
| `configs/eval/checkpoint_registry.tsv` | 63 行，现 81 行；另有 1 行状态由"待判定"改为"有效" | 缺最终检查点的 md5 |
| `scripts/video/run_all.sh` | 取回后修改 | 只影响录像 |
| `scripts/video/vid_hooks.py` | 167 行，现 253 行 | 只影响录像 |
| `src/variants/video_eval/source/vid_hooks.py` | 与上一行是同一内容 | 只影响录像 |
| `scripts/video/vidpipe.py` | 338 行，现 526 行 | 只影响录像 |
| `scripts/plot/make_ch345_figs.py` | 本仓库原件在 12-22 晚修改（图例术语、版式、评测集划分图的分类） | 画不出论文现用的插图 |

另外，`configs/eval/readpoint_jobs_R18_snapshot.txt` 是正确的快照，但现文件已由 1218 行增至 1456 行，缺 a1 和消融最终读点的任务行。

### 2.4 运行时版本与现版本的关系

md5 一致说明"包等于服务器现在的代码"，不自动说明"等于每次运行当时的代码"：

- 种子 1、2 的训练（含种子 1 的 23500 次迭代长训练）启动于 12-14 至 12-15。训练树的 `legshare.py`、`fault_family.py` 在 12-18 又加了默认关闭的开关。服务器记录 `tmp/g35/DRIFT_CHECK.txt` 写明：用后来的代码重跑共享网络种子 1，第 500 次迭代的 177 个张量逐位相同。整机网络、对称网络没有做过同样的重跑。
- 评测树的 `gram_actor_critic.py` 在 12-21 装入公平对照补丁，种子 1、2 的开发集评测早于这次替换。对应的逐位核对是 `docs/VERIFY_PLAN.md` 的 V3，尚未执行。
- 12-21 之后启动的训练（种子 3 及以后、a1、消融）晚于训练树的最后一次修改，不存在此问题。

## 3 新增实验代码与缺失清单

### 3.1 已在包内并核对

| 实验 | 训练代码与开关 | 核对结果 |
|---|---|---|
| a1 | `src/variants/a1_fair_control_train/`、`configs/networks/mirror_fair.env` | 3 个运行的启动日志 `GRAM_*` 与配置相同；评测前缀与任务行相同 |
| lscfix | `legshare.py`（`GRAM_LS_FIXED`）、`configs/networks/unaligned.env` | 3 个运行相同；评测前缀相同 |
| lscnobit | `legshare.py`（`GRAM_LS_NOBIT`）、`configs/networks/no_indicator.env` | 2 个运行相同；评测前缀相同 |
| lsckp（未进论文） | `GRAM_FF_KP`，见 `docs/SWITCHES.md`、`configs/train_queue.txt` | 1 个运行相同；没有单独的 `.env` |
| MuJoCo 正式评测 | `scripts/sim2sim/` | 包内对应文件与本地目录逐字节一致 |

### 3.2 缺失文件（未拷贝）

"必补"指论文结果或包内说明直接依赖；"可选"指辅助。

| 级别 | 来源 | 用途 | 建议位置 |
|---|---|---|---|
| 必补 | `05_experiments/sim2sim_mujoco_2026-12-22/isaac_h1.json` | `analyze.py --isaac` 的输入；包内 `scripts/sim2sim/README.md` 的命令引用了它，现在会找不到文件。含结果数字 | `scripts/sim2sim/` |
| 必补 | `05_experiments/sim2sim_mujoco_2026-12-22/summarize.py` | 由判读结果生成 MuJoCo 结果表 | `scripts/sim2sim/` |
| 必补 | `tmp/g35/b7_build_valid.sh` | 测试集任务行实际使用的生成脚本。包内 `b7_build.sh` 的整机网络列表含无效种子 3，不是实际所用版本 | `scripts/evaluate/` |
| 必补 | `tmp/g35/d3a_auto.sh` | 主对比判定后放行测试集的程序，是"测试集只在判定后使用"的依据 | `scripts/evaluate/` |
| 必补 | `runs/_console/` 中 lscfix（3 个）、lscnobit（2 个）的日志开头 | 证明消融按所写开关运行 | `configs/run_samples/launch_headers/` |
| 必补 | `07_thesis/thesis_draft/figs/fig_data.json`、`SOURCES.md` | 作图脚本的数据与出处；没有数据则作图入口不能运行。`SOURCES.md` 放入前需脱敏 | `scripts/plot/` |
| 可选 | `tmp/g35/readout/indep_h2.py` | 长训练结论的独立复算 | `scripts/readout/final_readout/` |
| 可选 | 上述运行的 `params/agent.yaml`（各网络一份） | 落盘配置样例 | `configs/run_samples/` |
| 可选 | lsckp 的日志开头 | 未进论文，建议在 README 注明后保留或略去 | `configs/run_samples/launch_headers/` |
| 可选 | `05_experiments/sim2sim_mujoco_2026-12-22/record_episode.py`、`render_video.py` | MuJoCo 失效回合录像 | `scripts/sim2sim/` |
| 可选 | `tmp/g35/video/film.py`、`showcase.py`、`paircheck.py` | 展示视频与配对核对 | `scripts/video/` |
| 不建议 | 同目录 `start_formal.ps1`、`watch_formal.ps1`；`tmp/g35/video/` 的 `chain*.sh`、`pend.sh`、`sheet.sh`；`05_experiments/final_results/sync_readout.sh` | 本机或服务器的一次性运维脚本 | — |

2.3 中的 8 个过期文件也需要重新取回。

## 4 敏感内容检查

做法：对包内全部文本检索账号名、工作区名、本机用户名、系统路径、主机名、邮箱、IP、口令与密钥相关词、学校与个人信息相关词，并检查二进制、大文件和缓存。没有作者姓名、学号、学校名的确切写法可供匹配，这三项只按"大学、学院、学号、姓名、导师"等词检索，**建议作者用真实字样再查一次**（`tools/check_package.py --pattern-file`，该文件放在包外）。

| 类别 | 结果 |
|---|---|
| 口令、密钥、令牌 | 无。命中仅为规则说明和扫描正则 |
| 服务器地址、账号、主机名 | 无，均为占位符 |
| 姓名、学号、邮箱、学校 | 按上述词检索无命中 |
| 用户名绝对路径 | 无。命中仅为 `docs/SANITIZATION.md` 第 12–13 行的格式说明、`tools/desanitize.py` 第 20 行和 `tools/check_package.py` 第 7、10 行的规则 |
| IP 形式字符串 | `src/eval_tree/source/w_play.py` 第 8、69、211、213、234 行是本机回环地址；`upstream/original_meta/README.upstream.md` 第 30、38、40–45 行是软件版本号。均无需处理 |
| 权重、缓存、大文件 | 无。最大的文件约 0.6 MB |

公开前还需作者决定：本人代码的许可证未定（`LICENSE`、`THIRD_PARTY.md` 第 4 节）；`scripts/sim2sim/model/go2w_train.xml` 能否公开未核实。

第 3.2 节的服务器脚本和 2.3 节的更新文件在服务器上是未脱敏原文，放入前必须按 `docs/SANITIZATION.md` 替换。

## 5 README 缺口

目录结构、网络代号对照、代码树用途、限制说明写得清楚。以没接触过项目的老师为读者，缺口如下。

影响复现：

1. **没有一个从头到尾的主结果示例。** 建议以"第 10000 次迭代、失效 2 个和 3 个电机、共享网络对对称网络"为例，依次写训练、评测、读数命令，并给出预期值（最终读数：0.8145 对 0.7351，0.5279 对 0.4283）。
2. **缺检查点和评测数据。** 层级 A、B 目前都不能执行，只剩从头训练。建议至少附精简读数数据，或写明获取方式。
3. **第 4 节"评测"没有可执行命令**，只有注释；完整命令在 `docs/REPRODUCE.md` 第 2 节。
4. **训练示例的路径混用。** 说明写"在工作区根目录"，但 `configs/`、`scripts/train/` 是包内路径，`run_wfam.sh` 又固定切换到占位的工作区路径。应写明先建目录布局、再替换占位符。
5. **没有替换占位路径的做法。** 35 个 shell 脚本和部分 Python 脚本含占位符，README 只说"要改回自己的路径"。
6. **读数的前置文件没有列出。** `run_readout.sh` 要求 `tmp/g35/RULES_FROZEN.txt`；读数还读取 `VALIDITY_LOG.txt`，解封前检查还读取 `MANUAL_ITEMS.txt`、`DRIFT_CHECK.txt`、`P2_FINAL_REPORT.txt`。这些都不在包内，文档只提到"解封标记文件"。
7. **没有环境清单**（`requirements` 或 conda 导出），也没有安装步骤。

影响理解：

8. **lscfix 的名称不准确。** README 与 `docs/RESULTS_MAP.md` 称"不做观测对齐"，论文称"无前后换位的共享网络"。代码只取消后腿的前后换位，左右镜像和前后腿标志位都保留。应改用论文的说法，`unaligned.env` 的注释同步修改。
9. `docs/RESULTS_MAP.md` 的论文表号全部是"待填"，无法由论文表格反查运行。
10. 状态过期：README 第 1、7 节，`docs/RESULTS_MAP.md`，两个消融 `.env` 仍写"训练仍在运行""尚未启动""尚未生成任务行"。
11. "读点""解封""冻结""B3–B7""T1–T5""积压评测"等内部用语没有集中解释。
12. 部分说明引用包外的仓库文档（`07_thesis/`、`04_research/`、`05_experiments/`、`REPO_CLEANUP_PLAN.CN.md`），单独提交本包时打不开。

## 6 静态检查

| 检查 | 结果 |
|---|---|
| `py_compile` 全部 `.py`（本机 Python 3.7） | 156 个，156 个通过，无警告 |
| `bash -n` 全部 `.sh` | 40 个，无语法错误 |
| JSON 解析 | 全部通过 |
| 包内 `source.*` 导入能否找到对应文件 | 两棵主树和三种副本组合均无缺失 |
| `scripts/sim2sim/test_analyze.py` | 未能运行：本机该 Python 没有 `mujoco`，按要求未安装 |
| 其他单元测试、仿真、训练、评测 | 未运行 |

没有留下 `__pycache__`。

## 7 建议的下一步

1. 重新取回 2.3 节的 8 个文件，并更新读点任务行快照；补入 3.2 节的必补项；脱敏后更新 `MANIFEST.md`。
2. 改 README：加入主结果的完整示例和预期值，改正 lscfix 名称，更新过期状态，填论文表号。
3. 决定是否随包提供精简读数数据和检查点。不提供则在 README 开头写明只能从头训练复现。
4. 执行 `docs/VERIFY_PLAN.md` 的 V3、V4（需占用显卡，应先经作者同意）。V3 同时能回答 2.4 节评测树替换前后是否一致；V4 建议加上对称网络和整机网络的种子 1。
5. 导出训练环境的包清单，把包外引用改为包内说明，补一张内部用语表。
6. 作者确认许可证和机器人模型文件能否公开，并用真实姓名、学号、学校名再扫描一次。

本报告没有登记进 `MANIFEST.md`，所以 `tools/check_package.py` 现在会报 1 项 `NOT IN MANIFEST`。更新清单时登记，或在提交前移出本包。
