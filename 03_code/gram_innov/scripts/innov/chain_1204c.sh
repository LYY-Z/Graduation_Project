#!/bin/bash
# 7.24 B: estimator-only re-training with nuisance-wrench exposure; policy frozen (gram_fault_s1). Leave-family-out eval.
I=/data3/robotic_dog/lyy_ws/gram_innov; P=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
D=$I/results/enc/gram_fault_s1; RUN=2026-11-28_11-09-29_gram_fault_s1; CK=$I/runs/unitree_go2_custom/$RUN/model_14999.pt
L=$I/logs_console/chain_1204c.log; echo "wait collect $(date -Is)" > $L
while ! grep -q '^done' $I/logs_console/collect_gram_fault_s1.status 2>/dev/null; do sleep 60; done
for t in base wh wv wt; do [ -f $D/$t.npz ] || { echo "missing $t.npz" >> $L; exit 1; }; done
echo "collect done $(date -Is)" >> $L
mkdir -p $D/enc
GPU=0; while pgrep -f "evalx.sh 0 " > /dev/null; do GPU=1; pgrep -f "evalx.sh 1 " > /dev/null || break; GPU=0; sleep 60; done
export CUDA_VISIBLE_DEVICES=$GPU
train() { $P -u $I/scripts/train_enc.py $CK $D/enc/$1.pt 20 "${@:2}" > $D/enc/$1.log 2>&1; echo "enc $1 exit=$? $(tail -2 $D/enc/$1.log | head -1 | cut -c1-300)" >> $L; }
train E_base $D/base.npz
train E_h    $D/base.npz $D/wh.npz
train E_v    $D/base.npz $D/wv.npz
train E_t    $D/base.npz $D/wt.npz
train E_all  $D/base.npz $D/wh.npz $D/wv.npz $D/wt.npz
echo "encoders done $(date -Is)" >> $L
SC=$I/scripts/x/sc_body.txt
( $I/scripts/evalx.sh 0 gram $RUN encB_orig student_raw $SC 2048
  for e in E_base E_h; do $I/scripts/evalx.sh 0 gram $RUN encB_$e student_raw $SC 2048 $D/enc/$e.pt; done
  echo "eval lane0 done $(date -Is)" >> $L ) &
( while pgrep -f "evalx.sh 1 " > /dev/null; do sleep 60; done
  for e in E_v E_t E_all; do $I/scripts/evalx.sh 1 gram $RUN encB_$e student_raw $SC 2048 $D/enc/$e.pt; done
  echo "eval lane1 done $(date -Is)" >> $L ) &
wait; echo "all done $(date -Is)" >> $L
