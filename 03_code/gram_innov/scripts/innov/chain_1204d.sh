#!/bin/bash
# 7.24 B2: less over-fitted encoders (2 epochs) + mechanism probe; then closed-loop eval of B2 encoders after 1204c.
I=/data3/robotic_dog/lyy_ws/gram_innov; P=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
D=$I/results/enc/gram_fault_s1; RUN=2026-11-28_11-09-29_gram_fault_s1; CK=$I/runs/unitree_go2_custom/$RUN/model_14999.pt
L=$I/logs_console/chain_1204d.log; echo "wait $(date -Is)" > $L
while ! grep -q '^done' $I/logs_console/collect_gram_fault_s1_test.status 2>/dev/null; do sleep 60; done
while ! grep -q 'encoders done' $I/logs_console/chain_1204c.log 2>/dev/null; do sleep 60; done
mkdir -p $D/enc2; export CUDA_VISIBLE_DEVICES=1
train() { $P -u $I/scripts/train_enc.py $CK $D/enc2/$1.pt 2 "${@:2}" > $D/enc2/$1.log 2>&1; echo "enc2 $1 exit=$? $(tail -2 $D/enc2/$1.log | head -1 | cut -c1-300)" >> $L; }
train E_base $D/base.npz
train E_h    $D/base.npz $D/wh.npz
train E_v    $D/base.npz $D/wv.npz
train E_t    $D/base.npz $D/wt.npz
train E_all  $D/base.npz $D/wh.npz $D/wv.npz $D/wt.npz
$P -u $I/scripts/probe_enc.py $CK $D/base.npz $I/results/enc/gram_fault_s1_test $D/enc $D/probe_enc.json > $D/probe_enc.log 2>&1
$P -u $I/scripts/probe_enc.py $CK $D/base.npz $I/results/enc/gram_fault_s1_test $D/enc2 $D/probe_enc2.json > $D/probe_enc2.log 2>&1
echo "probes done $(date -Is)" >> $L
while ! grep -q 'all done' $I/logs_console/chain_1204c.log 2>/dev/null; do sleep 60; done
SC=$I/scripts/x/sc_body.txt
( for e in E_base E_h E_v; do $I/scripts/evalx.sh 0 gram $RUN encB2_$e student_raw $SC 2048 $D/enc2/$e.pt; done ) &
( for e in E_t E_all; do $I/scripts/evalx.sh 1 gram $RUN encB2_$e student_raw $SC 2048 $D/enc2/$e.pt; done ) &
wait; echo "all done $(date -Is)" >> $L
