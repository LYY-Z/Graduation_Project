#!/bin/bash
# U1 driver: dumps from live tree and copy tree (CPU), then compares  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
C=/path/to/ws/gram_innov/code
PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
O=/path/to/ws/gram_innov/tmp/g35/a1/u1; mkdir -p $O
export CUDA_VISIBLE_DEVICES= PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
for t in gram_wfam gram_wfam_c gram_w gram_w_c; do for n in plain msym lsc; do
  ( cd $C/$t && $PY $C/gram_a1_tests/ut_dump.py $n $O/${t}_$n.pt 2>&1 | grep -a "^dumped\|Error\|Traceback" ); done; done
$PY $C/gram_a1_tests/ut_cmp.py $O gram_wfam gram_wfam_c
$PY $C/gram_a1_tests/ut_cmp.py $O gram_w gram_w_c
echo U1_DONE
