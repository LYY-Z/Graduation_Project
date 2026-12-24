# 入口三：读数与有效性判定

| 文件 | 服务器原位置 | 作用 |
|---|---|---|
| `g29_read.py` | `scripts/cmap/` | 单个模型的开发集读数：`g29_read.py show <模型键>...`。其中 `rob()` 是逐机器人"成功"的定义（存活、末尾直立、未触发评测触地判负、速度条件） |
| `p0_metric.py` | `scripts/cmap/` | 分窗速度指标的计算 |
| `validity.py`、`vloop.sh`、`ut_validity_health.py` | `tmp/g35/validity/` | 训练运行的有效性判定（无故障类成功率的相对与绝对条件、训练健康检查），结果写入日志 |
| `diag_phc_s3.py` | `tmp/g35/` | 对一个被判无效的运行做的描述性诊断 |
| `final_readout/run_readout.sh` | `tmp/g35/readout/` | **一条命令出全部表格**；未解封时拒绝运行，`--verify` 只用旧数据核对，`--check` 只做解封前检查 |
| `final_readout/ro_readout.py`、`ro_lib.py` | 同上 | 读数主程序与公共函数（判读规则按冻结方案实现） |
| `final_readout/ro_test.py`、`ro_verify.py`、`preunseal_check.py` | 同上 | 读数程序的自测、与已有表格的核对、解封前检查 |
| `final_readout/indep_h1.py`、`indep_h1_full.py`、`indep_h2.py` | 同上 | 第 10000 次迭代主结论、第 23499 次迭代长训练结论的独立复算（不调用 `ro_lib.py`） |
| `final_readout/rerun_watch.py`、`p2_final_watch.py`、`test_out/keys.py` | 同上 | 重跑与收尾核对的辅助脚本 |

读数需要的前置文件（规则冻结标记、有效性记录等）在 `configs/readout_inputs/`，放置位置见 `docs/REPRODUCE.md` 第 3 节。

未放入：`tmp/g35/readout/ref/`（参照表格，含结果数字）、`out_*`（输出）、各种日志。

## 怎么用

```bash
cd <工作区>
python scripts/cmap/g29_read.py show R18LSC10000          # 读 results/ca/G1W_R18LSC10000_<块>.npz
bash tmp/g35/readout/run_readout.sh --check               # 解封前检查
bash tmp/g35/readout/run_readout.sh                       # 解封后：全部表格 + 报告
```
