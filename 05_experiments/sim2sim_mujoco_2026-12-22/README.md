# sim2sim：Isaac Lab 训练的 Go2-W 策略在 MuJoCo 里评测

状态（2026-12-22）：正式评测已完成（服务器一轮，11 个模型），结果与判定见 `RESULTS_sim2sim.CN.md`；`SIM2SIM_PLAN.md` 冻结后未改。

| 文件 | 内容 |
|---|---|
| `RESULTS_sim2sim.CN.md` | 正式结果、判定类别、敏感性、告警与局限 |
| `summarize.py` | 由 `results/` 生成结果说明中的表 |
| `results/formal/`、`results/analysis/report.json` | 逐回合结果；`analyze.py` 的输出（论文填数读这个文件） |
| `record_episode.py` / `render_video.py` | 失效回合对比录像：按原评测重跑并核对逐位一致，再做运动学回放；选片规则见 `07_thesis/media/mujoco/` |
| `SIM2SIM_FEASIBILITY.md` | 环境、模型来源与差别、策略重建对照 |
| `NO_FAULT_VALIDATION.md` | 无故障验证数字与敏感性 |
| `SIM2SIM_PLAN.md` | 评测方案 v2（含事先写定的判读规则） |
| `REVIEW_sim2sim.md` | 独立审查意见 |
| `models.json` | 11 个模型的检查点与 md5 |
| `isaac_h1.json` | Isaac 主对比（H1）逐种子数值与类别，供 `analyze.py --isaac` |
| `run_formal.py` / `start_formal.ps1` | 正式评测的总控（可续跑）与脱离会话启动 |
| `check_prerun.py` / `check_blind.py` | 运行前检查（不读性能） |
| `server/server_{start,watch,stop,status}.sh` | 服务器（Linux）上的运行包装；正式结果以服务器一轮为准 |
| `build_model.py` → `model/go2w_train.xml` | 由训练用 URDF 生成 MuJoCo 模型 |
| `policy.py` / `check_policy.py` | 三种网络的 numpy 前向及与训练代码的对照 |
| `sim.py` / `run_eval.py` | 评测回合与多进程批量运行 |
| `check_interface.py` | 接口单元检查（力矩、观测、失效实现），不读性能 |
| `analyze.py` / `test_analyze.py` | 判读规则的实现与单元测试 |
| `render.py` → `media/` | 无故障视频与关键帧、关节轨迹 |
| `run_healthy.sh` | 复现全部无故障结果 |
| `dev_classes.txt` | 开发集 357 类 |
| `server/` | 服务器端只读脚本：导出权重与参考动作、读 Isaac 无故障结果、读 USD（需设 `GRAM_ROOT`） |

## 运行

仓库外需要：训练用 `go2w_description.urdf`（md5 30b2b6733f264b26b954849867742558）和导出的权重目录（`{网络}_s{种子}.npz`，见 `models.json`，不入库）。

```bash
pip install mujoco numpy imageio imageio-ffmpeg pillow
python build_model.py <go2w_description.urdf>
python check_policy.py <weights>
python check_interface.py
python check_prerun.py <g29_read.py>
python test_analyze.py
PY=python WEIGHTS=<weights> bash run_healthy.sh
python render.py --weights <weights>
```

检查点见 `models.json`。`run_eval.py` 不覆盖已有输出，复现前先移走 `results/` 中对应文件。
