## 3. 部署步骤草稿（**审查通过后才做；现在不做**）

方案 A（推荐，现行树一字不动）：不部署。B4 第二阶段的作业行带 `EVQ_CODE=/path/to/ws/gram_innov/code/gram_w_b4p`，评测积压运行器会在该树里启动评测；草稿作业文件 `b4_phase2_draft_jobs.txt`（140 行：MSYM 的 d = 2、5、10、误报、检测器闭环 14 行；漏报、同腿错位、镜像错位 × 6 个模型 × 7 块 126 行）。只需审查通过后 `bash tmp/g35/evalq/evalq.sh add tmp/g35/b4_patch/b4_phase2_draft_jobs.txt`。

方案 B（原子替换现行树，仅当审查人要求）：
1. `touch tmp/g35/evalq/PAUSE`，等运行中的积压作业结束（`evalq.sh status`）；读点评测（d1 工作进程）也会读 `gram_w`，所以还要确认没有 `source.ca_eval` 进程（`ps -u SERVER_USER`），在两个读点评测之间的空档做。
2. 备份：`cp -p code/gram_w/source/ca_eval.py code/gram_w/source/ca_eval.py.bak_20261221c`，记 md5（`c2db88e0…`）。
3. 先放新文件 `source/flag_edit.py`，再用临时文件 + `mv` 替换 `ca_eval.py`（`gram_w_b4p/source/ca_eval.py`，md5 见 `MD5SUMS.txt`）。
4. 在 `code/gram_w` 下重跑三个 `ut_b4flags.py`，再用评测积压运行器重跑 `EQP2_OFF_*`（开关关闭、三种网络，必须与旧读数逐位相同）。
5. `rm tmp/g35/evalq/PAUSE`。

回滚：`mv ca_eval.py.bak_20261221c ca_eval.py`，删 `flag_edit.py`。

