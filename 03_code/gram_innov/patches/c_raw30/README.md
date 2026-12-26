# c_raw30：统一输入对称网络的补丁

冻结方案第 7 节指定的差异文件存放位置。为避免重复，补丁只保存在下面两处：

- 过程记录：[`a1_fair_control/`](../../../../05_experiments/capability_map/g35_seed3_2026-12-21/a1_fair_control/)，含 `DIFF.patch`、`apply_a1.py`、`qctl_a1.diff` 和单元测试。
- 代码提交包：[`a1_fair_control.DIFF.patch`](../../../go2w_fault_rl/upstream/patches/variants/a1_fair_control.DIFF.patch)，打过补丁的文件在 [`a1_fair_control_train/`](../../../go2w_fault_rl/src/variants/a1_fair_control_train/)。
