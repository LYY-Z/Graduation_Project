#!/bin/bash
# Runs every A1 unit test on CPU and writes tmp/g35/a1/UT_RESULT.txt  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
I=/path/to/ws/gram_innov; C=$I/code; A=$I/tmp/g35/a1; O=$A/UT_RESULT.txt
PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
export CUDA_VISIBLE_DEVICES= PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1
F='^PASS\|^FAIL\|^INFO\|^RESULT\|^U1 RESULT\|Traceback\|Error'
{
echo "A1 fair-control unit tests, run $(date -Is) on CPU (no GPU used by the unit tests)"
echo "code trees: live gram_wfam / gram_w (untouched) vs copies gram_wfam_c / gram_w_c; only gram_actor_critic.py differs (see DIFF.patch)"
echo "md5 gram_wfam_c AC: $(md5sum < $C/gram_wfam_c/source/algs/gram/gram_actor_critic.py | cut -c1-32)   gram_w_c AC: $(md5sum < $C/gram_w_c/source/algs/gram/gram_actor_critic.py | cut -c1-32)"
echo "md5 live gram_wfam AC: $(md5sum < $C/gram_wfam/source/algs/gram/gram_actor_critic.py | cut -c1-32)   live gram_w AC: $(md5sum < $C/gram_w/source/algs/gram/gram_actor_critic.py | cut -c1-32)"
echo; echo "==== U1: switches off, live tree vs copy tree (bitwise): dumps built on CPU for plain / MSYM (mirror avg + SIGMA_TIE) / LSC, 30 PPO-style steps each ===="
bash $C/gram_a1_tests/u1_run.sh 2>&1 | grep -a "$F\|dumped"
echo; echo "==== U2 U3 U4 U5 U7 U9 + INPUT + ROBUST (copy training tree gram_wfam_c) ===="
( cd $C/gram_wfam_c && $PY $C/gram_a1_tests/ut_a1.py 2>&1 | grep -a "$F" )
echo; echo "==== same tests on the copy EVAL tree gram_w_c (its AC file has the same patch) ===="
( cd $C/gram_w_c && $PY $C/gram_a1_tests/ut_a1.py 2>&1 | grep -a "^RESULT\|^FAIL\|Traceback" )
echo; echo "==== checkpoint of the 20-iteration smoke training ===="
( cd $C/gram_wfam_c && PYTHONPATH=$C/gram_a1_tests $PY $C/gram_a1_tests/ut_ckpt.py 2>&1 | grep -a "$F" )
} > $O 2>&1
echo UT_DONE >> $O
