# GRAM 复现与创新实验代码（我们写的部分）

GRAM 原代码（merlresearch/gram，BSD-3-Clause）不在这里复制。本目录只保存**我们对它的修改**（git 补丁）和**服务器上的脚本**，用于备份、审阅和复盘。完整可运行的代码在服务器个人工作区（`/data3/robotic_dog/lyy_ws/gram_repro`、`/data3/robotic_dog/lyy_ws/gram_innov`）。

## 补丁（`patches/`）

按顺序应用到官方 release 1.2.1（提交 `ea3f26c`）之上：

| 目录 | 分支 | 内容 | 说明文档 |
|---|---|---|---|
| `repro/` | 复现 | ① Isaac Lab 2.3.2 命名空间与接口移植；② 恢复论文所用 Isaac Lab v1.0 的三处默认值 | [复现记录](../../05_experiments/gram_reproduction.CN.md) |
| `innov/` | `innov` | 快筛与故障评估脚本（v2：错误信息/信息移除对照、部分与中途故障、每步 α 与奖励曲线）；"隐藏电机信息"开关 | [创新验证记录](../../99_archive/05_experiments/innovation_validation.CN.md) |
| `go2w/` | `go2w`（基于 `innov`） | Go2-W 轮足移植：12 腿 + 4 轮、30 维上下文、腿与轮故障注入 | [Go2-W 移植记录](../../05_experiments/go2w_port.CN.md) |
| `group/` | `group`（基于 `innov`） | 分组不确定性原型 `gram_group`：分组编码器、分组 epinet 不确定性、部分可信训练 | 创新验证记录 7.8 节 |

应用方法（在官方仓库 `ea3f26c` 上）：

```bash
git am patches/repro/*.patch            # 复现版本
git checkout -b innov && git am patches/innov/*.patch
git checkout -b group && git am patches/group/*.patch   # 或 go2w
```

> `repro/0001` 体积较大，主要是换行符变化；实质改动是命名空间与接口（见复现记录第 3 节）。

## 脚本（`scripts/`）

| 目录 | 内容 |
|---|---|
| `repro/` | `run_gram.sh` 训练、`run_eval.sh` / `eval_suite.sh` 表 III 评估、`collect_eval.py` 汇总、`parity_patch.py` |
| `innov/` | `run_innov*.sh` / `run_group.sh` 训练；`fault_eval_v2.sh`、`fault_eval_group.sh`、`misattr_suite.sh`、`go2w_eval3.sh` 评估；`summ*.py`、`trace.py`、`curve.py` 汇总；`queue_1130.sh` 服务器端任务队列；`*_patch.py` 生成补丁的脚本 |

脚本里只有服务器路径，没有账号密码。
