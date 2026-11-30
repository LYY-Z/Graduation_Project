# GRAM 服务器兼容性测试计划与执行记录

日期：2026-11-26。状态：已完成隔离环境下 CUDA、物理步进、短训练与 checkpoint 重载评估。本轮依据用户“先出方案，再执行”的授权开展，不代表已经确定基础论文。

> 执行流程：使用 writing-plans / executing-plans 的分阶段计划与验证方式；本文件是本主题唯一主记录。不自动提交或推送代码。

## 1. 目标与边界

判断官方 GRAM 在当前 Blackwell 服务器上经过明确兼容适配后，能否完成 GPU 运算、无界面仿真、Go2 任务初始化与短训练。区分“原版直接运行”“兼容移植后运行”和“论文结果复现”。本轮不进行完整训练、Go2-W 迁移或实机操作。

只使用个人空间与独立 Conda 环境，不修改系统 Python、既有环境、其他项目与进程。不清理共享磁盘。密码只用于交互认证，不保存到脚本、日志或仓库。

## 2. 只读盘点结果

本次连接主机为 RTXPro5000x2。当前 `/` 可用约 224 GB（75% 使用），与用户此前磁盘已满情况有变化；仍不在系统盘放置软件与训练数据。`/data3` 可用约 3.4 TB、可写，选为本次工作盘。两个 RTX PRO 5000 Blackwell 各约 48 GB，本次未见计算进程；只使用一张卡、少量环境。

已有本项目环境 `~/.conda/envs/lyy_locoformer_go2w_py311` 约 18 GB，Python 3.11.18、Torch 2.7.0+cu128、Isaac Sim 5.1.0.0；已有 Isaac Lab/robot_lab 源码，可只读检查并复制。服务器本次可访问 GitHub、PyPI 与 NVIDIA 资产存储。原环境保留不变。

## 3. 工作空间与依赖方案

服务器根目录：`/data3/robotic_dog/lyy_ws/gram_compatibility/`。

```text
gram_compatibility/
├── envs/lyy_gram_smoke_py311/  独立 Conda 环境
├── upstream/                 固定版本官方源码，保留不修改
├── work/                     兼容性修改副本、独立 Lab 源码
├── scripts/                  本轮验证入口与局部缓存配置
├── logs/                     安装、仿真、训练日志
├── results/                  清单、兼容差异与短训练产物
└── cache/                    Conda、pip、临时目录、GPU/运行缓存
```

官方 GRAM 固定 `ea3f26ce898d7fdae4cc51497b22e8361a1c3f02`。其原要求为 Isaac Lab 1.0 / Sim 4.1 / Torch 2.2.2 cu118，不直接在本次环境降级重建。先克隆已有 Blackwell 软件栈到数据盘，再使用本次独立 Isaac Lab 副本；所有 GRAM 适配仅发生在 `work/`。官方版本见[README](https://github.com/merlresearch/gram/tree/ea3f26ce898d7fdae4cc51497b22e8361a1c3f02)。

## 4. 执行步骤与通过条件

- [x] 只读检查磁盘、权限、GPU、进程、已有依赖及网络。
- [ ] 在数据盘建立空间、重定向下载与临时缓存，克隆独立 Conda 环境。
- [ ] 获取固定上游与独立代码副本，记录版本、依赖和修改。
- [ ] 测试 CUDA 张量及矩阵运算，确认 sm_120 可用。
- [ ] 启动无界面 Isaac Sim，创建物理场景并步进。
- [ ] 适配旧 `omni.isaac.lab` 等 API，初始化 GRAM 原 Go2 任务。
- [ ] 少量并行环境、少量更新，检查有限损失、梯度更新与 checkpoint；酌情测试适应模块阶段。
- [ ] 从短训练产物加载并做有限步评估，保存完整命令、退出码和日志。
- [ ] 汇总通过层级、失败条件、适配范围与剩余复现成本，更新 STATUS。

短测试单次限制在数分钟量级，起始 8–32 个环境和 2–5 次学习更新；实际参数以源码支持和观察到的资源为准。若发现失败，先定位并记录，再决定最小兼容修改。成功启动不等于训练已收敛；完整论文复现仍需原基线、ID/OOD 协议、长训练与重复试验。

## 5. 执行记录

### 5.1 实际结果

| 验证 | 结果与证据（服务器工作空间内） |
|---|---|
| CUDA | 通过；Torch 2.7.0+cu128，sm_120，矩阵计算和反向传播；`results/cuda.json` |
| 无界面物理仿真 | 通过；GPU 20 次步进，正常退出，8.838 秒；`results/simulation_v4_stage.json` |
| GRAM 短训练 | 通过；原 Go2 任务，16 环境，2 次 RL 更新＋1 次适应模块更新，共 1152 训练采样步，随后完成校准采样；进程总耗时 57.151 秒；`results/train_v5_stage.json` |
| 数值与更新 | 四类损失记录均有限；checkpoint 浮点状态均有限，迭代 0→2 有 56 个状态张量变化，覆盖 actor、critic、上下文、历史及鲁棒分支；`results/losses.json`、`checkpoint.json` |
| checkpoint 重载评估 | 通过；8 环境、载入 model_2.pt、正常结束，32.101 秒；`results/evaluate_v2_stage.json`，输出 `work/gram/logs/unitree_go2_custom/2026-11-26_16-59-53_compat16/eval/eval_reload8.pkl` |
| 原算法代码 | `source/algs` 下 7 个 Python 文件与固定官方快照一致；`results/algorithm_integrity.json` |
| 隔离 | 既有 Isaac Lab 源码树哈希前后一致；根盘仍可用约 224 GB，工作空间位于数据盘 |

最终 checkpoint：`work/gram/logs/unitree_go2_custom/2026-11-26_16-59-53_compat16/model_2.pt`，7,003,789 字节。仅用于兼容测试，不是训练收敛策略。训练 flags 中原版 `experiment_name` 未改变实际日志根，实际目录以上述路径为准。

### 5.2 环境与兼容改动

新 Conda prefix 为 `envs/lyy_gram_smoke_py311`。Isaac Lab 来自既有本项目 2.3.2 源码的独立副本（保存 Python 源码树哈希，并非完整 Git tag 验证）；GRAM 固定官方提交，RSL-RL 固定 v2.0.0。大包直下载较慢，改为复制已有源码；离线 Conda clone 因缺少包缓存失败，在线补齐后成功。原环境未修改。

兼容项：旧命名空间转新命名空间；Go2 配置模块路径重命名；parse_env_cfg 使用 device 参数；移除 AppLauncher 已有的重复 cpu 参数；保留 Lab 1.0 的 RSL tuple wrapper；将新版默认禁用的 PPO 配置项转换为 2.0 schema，非默认启用值会报错；恢复移除的 dump_pickle 输出助手。原算法文件未修改。补丁与版本在 `results/compatibility.patch`、`compatibility_changes.json`、`source_manifest.json`、`versions.json`、`pip-freeze.txt`。

物理步进后首次退出卡顿由停止回调引起；测试脚本关闭前清理回调和 SimulationContext 后重测通过，不使用强行退出伪装正常结束。曾出现 Kit 内部异常但进程返回 0，因此验证同时检查 traceback、结果产物和实际 checkpoint，不能只看退出码。

### 5.3 结论与边界

**当前服务器能在隔离环境及明确兼容适配后跑通 GRAM 原 Go2 的核心训练—适应—保存—重载评估链路。原版不能直接运行，完整论文复现与 Go2-W 迁移均未完成。**

完整 `pip check` 尚未通过：仍缺测试、IK/重定向、transformers 等声明依赖，warp 由仿真扩展提供但未有对应 pip distribution；另有 wheel/packaging 与 FastAPI/Starlette 版本告警。上述并未阻止本次 Go2 已验证路径，但不能声称整个 Isaac Lab 功能库或依赖图已验收。日志见 `logs/pip_check_final.log`。本轮没有安装系统软件、启动长训练或控制实机；证据与适配代码保留在服务器，尚未下载完整证据包或推送仓库。
