# 入口五：换仿真器（MuJoCo）

把 Isaac 中训练的检查点原样放入 MuJoCo，在开发集的全部失效类上评测。方案、审查与已知局限在本仓库 `05_experiments/sim2sim_mujoco_2026-12-22/`（`SIM2SIM_PLAN.md` 等，未复制到本包）。

服务器 `sim2sim/code/` 下的 17 个文件与本仓库该目录的同名文件 md5 全部相同（2026-12-22 核对）；另有 6 个只在本仓库的文件一并放入，在 `MANIFEST.md` 中来源标为"本仓库"。

| 文件 | 作用 |
|---|---|
| `build_model.py`（本仓库） | 从训练用 URDF 生成 MuJoCo 模型 `model/go2w_train.xml` |
| `model/go2w_train.xml` | 生成的模型（运动学、惯量、基本碰撞体；无网格、无执行器，力矩由 `sim.py` 计算后施加） |
| `policy.py` | 三种网络确定性前向的 NumPy 实现 |
| `sim.py` | 仿真循环：观测、PD 与直流电机限幅、失效、被动阻力、成功判定 |
| `run_eval.py` | 并行评测一个模型（可续跑） |
| `run_formal.py` | 正式评测的驱动：`models.json` × 各阶段 |
| `analyze.py`、`test_analyze.py` | 判读规则及其单元测试 |
| `check_policy.py`、`check_interface.py`、`check_prerun.py`、`check_blind.py` | 前向一致性、接口、运行前、盲态检查 |
| `models.json`、`dev_classes.txt` | 模型清单（11 个）、开发集失效类清单 |
| `render.py`、`run_healthy.sh`（本仓库） | 渲染无失效录像、无失效评测的启动脚本 |
| `server/export_ref.py`、`dump_usd.py`、`isaac_healthy.py`（本仓库） | 在服务器上从检查点导出推理权重与参考动作、读 USD 参数、Isaac 侧无失效对照 |
| `server/server_start.sh`、`server_stop.sh`、`server_status.sh`、`server_watch.sh`、`spd.sh`、`ckspeed.sh` | 服务器上启动、停止、查看正式评测 |

依赖（服务器虚拟环境中读到的版本）：Python 3.13.12、mujoco 4.2.0、numpy 2.5.5、glfw 2.11.1、PyOpenGL 4.0.0。

## 怎么用

```bash
python build_model.py <go2w_description.urdf> model/go2w_train.xml
python check_policy.py ...                                        # 与原代码的参考动作比较
python run_formal.py --weights <权重目录> --logs <日志目录> --stage healthy   # 无失效 + 有效性门槛
python run_formal.py --weights <权重目录> --logs <日志目录> --stage all       # 全部阶段
python analyze.py <结果目录> --isaac isaac_h1.json
```

权重 `.npz`（每个约 1.3 MB）未放入本包。
