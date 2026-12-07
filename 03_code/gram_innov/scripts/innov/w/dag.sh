#!/bin/bash
# 12-07 step 5.4: DAgger + latch for the closed-loop identifier (EXP-P policy PP fixed, no policy training).
# Data window for all new dumps: steps 0..499 (onset 250). Classifiers H = 16, 20000 iterations, samples from step 16 on.
#  clf0 = xi_clf_H16_pp.pt (existing; true-info data, window onset-100..onset+60)
#  clfF = true-info data only, full window (control: coverage of the start-up)      -> xi_clf_H16_F.pt
#  clf1..3 = DAgger: true-info full-window data + closed-loop data of clf0..clf2 (labels = true health) -> xi_clf_H16_d<k>.pt
# Each classifier evaluated on B2 + S3 (whole legs) with modes xc (no latch), xcl3, xcl8.
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; X=$I/results/xi; SC=$I/scripts/cmap
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
P="W_ONSET=250 W_DUMP_PRE=250 W_DUMP_POST=250"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"
M="xc,xcl3,xcl8"

stage() {   # $1 = job file; run with 2 workers, wait until every job has a json or failed twice
  for g in 0 1; do setsid nohup bash $SC/ca_worker.sh $g dg$g $1 > /dev/null 2>&1 < /dev/null & sleep 20; done
  while true; do
    left=0
    while IFS='|' read -r id _; do
      [ -z "$id" ] && continue
      [ -f $I/results/ca/$id.json ] || [ "$(cat $I/results/ca/.fail/$id 2>/dev/null || echo 0)" -ge 2 ] || left=$((left + 1))
    done < $1
    [ $left = 0 ] && break; sleep 30
  done
  while ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh . dg. $1"; do sleep 10; done
}
dumps() {   # $1 = tag, $2 = classifier (empty = true info, mode full)
  for r in mix21 mix22 leg; do
    dm=$MIX; sd=21; [ $r = mix22 ] && sd=22; [ $r = leg ] && dm=$LEG
    if [ -z "$2" ]; then echo "XI_PP$1_$r|ca|PP|4096|W_DMASK=$dm W_MASK_SEED=$sd $P W_DUMP=$X/XI_PP$1_$r.npz||full"
    else echo "XI_PP$1_$r|ca|PP|4096|W_DMASK=$dm W_MASK_SEED=$sd $P W_DUMP=$X/XI_PP$1_$r.npz W_XC_CLF=$2||xc"; fi
  done
}
evals() { echo "DG$1_B2|ca|PP|4096|$b2 W_XC_CLF=$2||$M"; echo "DG$1_S3|ca|PP|4096|$s3 W_XC_CLF=$2||$M"; }
train() {   # $1 = tag, $2 = comma list of dumps, $3 = gpu (skipped if the classifier exists: resumable)
  [ -f $X/xi_clf_H16_$1.pt ] && return
  ( cd $X && CUDA_VISIBLE_DEVICES=$3 PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_T0=16 XI_TRAIN=$2 XI_TEST2=none XI_TAG=_$1 \
      $PY -u $SC/ca_xi.py . 16 > ca_xi_$1.md 2> ca_xi_$1.err )
  echo "DAG_TRAINED $1 $(date +%m-%d_%H:%M) $(ls -la $X/xi_clf_H16_$1.pt 2>&1 | cut -c1-60)" >> $ST
}
D0=XI_PPf_mix21,XI_PPf_mix22,XI_PPf_leg
d() { echo XI_PPd$1_mix21,XI_PPd$1_mix22,XI_PPd$1_leg; }

echo "DAG_START $(date +%m-%d_%H:%M)" >> $ST
J=$SC/ca_jobs_dag1.txt; { dumps f ""; evals 0 $X/xi_clf_H16_pp.pt; dumps d1 $X/xi_clf_H16_pp.pt; } > $J; stage $J
train F $D0 0 & train d1 $D0,$(d 1) 1; wait
J=$SC/ca_jobs_dag2.txt; { evals F $X/xi_clf_H16_F.pt; evals 1 $X/xi_clf_H16_d1.pt; dumps d2 $X/xi_clf_H16_d1.pt; } > $J; stage $J
train d2 $D0,$(d 1),$(d 2) 1
J=$SC/ca_jobs_dag3.txt; { evals 2 $X/xi_clf_H16_d2.pt; dumps d3 $X/xi_clf_H16_d2.pt; } > $J; stage $J
train d3 $D0,$(d 1),$(d 2),$(d 3) 1
J=$SC/ca_jobs_dag4.txt; evals 3 $X/xi_clf_H16_d3.pt > $J; stage $J
echo "DAG_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
