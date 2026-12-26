# 收尾实验（2026-12-21）的补丁、测试与读数脚本

这里是收尾实验期间在服务器上使用的脚本和记录。冻结方案、代码审查（`04_research/method_design/closing_plan_reviews/`）引用的就是这些文件。

| 目录 | 内容 |
|---|---|
| `a1_fair_control/` | 统一输入对称网络（旧称公平对照、A1）的补丁、单元测试、启动说明与部署核对 |
| `b4_patch/` | 失效标志出错评测的补丁、测试与任务行 |
| `evalq_scripts/` | 评测排队、有效性判定、看守与备份脚本 |
| `readout/` | 最终读数程序与解封前核对；`ref/` 是核对用的参考值。`*out*/` 为试运行输出，不入库 |

`server_snapshot/`、`large_not_in_git/`、`extract_old/` 和 `BACKUP_LOG.txt` 只在本机保存，不入库。审查文档提到的 `server_snapshot/tmp/g35/qctl.sh`，见代码包的 `scripts/queue_control/qctl.sh`。

## 路径占位符

入库前已把服务器路径、账号名和环境名换成占位符，规则与代码包的 [脱敏记录](../../../03_code/go2w_fault_rl/docs/SANITIZATION.md) 相同。运行前需自行设置 `/path/to/ws`（工作区根目录）、`/path/to/home_ws`（系统盘工作区）、`/path/to/home`（账号主目录）、`/path/to/datadisk`（数据盘）、`SERVER_USER`（账号名）和 `gram_py311_env`（conda 环境名）。

- 含占位符的脚本在文件头的现有注释行末尾加了提示，没有增删行，审查文档引用的行号仍然有效。除占位符和这句提示外，脚本内容未改。
- 文档和记录里写的 md5 是脱敏前原件的值。原件与代码包中同名文件的对应关系见 [MANIFEST](../../../03_code/go2w_fault_rl/MANIFEST.md)。
- 复现请用代码包 [`03_code/go2w_fault_rl/`](../../../03_code/go2w_fault_rl/README.md)，这里只作过程记录。
