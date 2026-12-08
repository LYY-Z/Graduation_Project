#!/bin/bash
# 12-08 P6b restart (go2w_p6b2_s1). The first run go2w_p6b_s1 was stopped at it 500 by a wrongly chosen reference
# (P0's true-info curve; coordinator's rule, corrected 12-08 ~10:00). Same settings, full +3000 it on GPU0:
#  EXP-P go2w_pp_s1 model_9999; actor context from classifier xi_clf_H16_n1 (probabilities), critic TRUE context.
#  New stop rule (checked continuously):
#   - at it 10500, 11000, 11500, 12000, 12500: mean reward over the previous 100 it more than 2 BELOW P6b2's own
#     first-100-it mean (it 10000-10099) -> stop;
#   - any 100-it classifier window with healthy-robot false flags ("fault-free env-steps with any p>0.5") > 0.10 -> stop.
#  Then: P6bT (true info, full), closed-loop dumps P6b2 + n1 (xcp), P6bC (n1; xcp, xc), one DAgger round
#  (xi_clf_H16_p6b on f,d1,d2,d3,n,p6b dumps), P6bD (DAgger clf; xcp, xc). On B2 + S3.
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; X=$I/results/xi; ST=$I/logs_console/sp_status.log
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; J=$SC/ca_jobs_p6b2.txt; T=go2w_p6b2_s1
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
A=$(cat tmp/pp_args.txt | sed "s/--max_iterations 10000/--max_iterations 3000/")
GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_XC_TRAIN_CLF=$X/xi_clf_H16_n1.pt GRAM_XC_CRITIC_TRUE=1 \
  bash scripts/run_wfam.sh 0 $T 8 $A --load_run 2026-12-07_16-49-01_go2w_pp_s1 --checkpoint model_9999.pt >> $ST
echo "S6_TRAIN_START p6b2 gpu0 $(date +%m-%d_%H:%M)" >> $ST
L=runs/_console/$T.log
mrew() { awk -v a=$2 -v b=$3 '/Learning iteration/ {split($0,x,"iteration "); split(x[2],y,"/"); it=y[1]+0} /Mean reward:/ && it>=a && it<=b {s+=$3; n++} END {if (n) printf "%.2f", s/n; else print "nan"}' $1; }
stop6() { bash scripts/stopjob.sh "run_name $T" >> $ST 2>&1
  echo "$(date -Is) $T stopped by the corrected P6b rule: $1" >> logs_console/PAUSED_FOR_USER.txt
  echo "S6_P6B2_ABORTED $1 $(date +%m-%d_%H:%M)" >> $ST; exit 0; }
r0=""; next=10500
while alive $T; do
  ff=$(grep -a "fault-free env-steps with any p>0.5" $L | awk '{for(i=1;i<=NF;i++) if($i=="p>0.5") v=$(i+1); if (v+0 > 0.10) {print $3, v; exit}}')
  [ -n "$ff" ] && stop6 "false flags > 0.10 (it, rate: $ff)"
  if [ -z "$r0" ] && grep -a -q "Learning iteration 10100/" $L; then
    r0=$(mrew $L 10000 10099); echo "S6_P6B2_FIRST100 $r0 $(date +%m-%d_%H:%M)" >> $ST; fi
  if [ -n "$r0" ] && [ $next -le 12500 ] && grep -a -q "Learning iteration $next/" $L; then
    r=$(mrew $L $((next-100)) $((next-1)))
    echo "S6_P6B2_CHECK $next reward $r vs own first-100 $r0 $(date +%m-%d_%H:%M)" >> $ST
    { [ "$r" = nan ] || [ "$(awk -v a=$r -v b=$r0 'BEGIN {print (a < b - 2) ? 1 : 0}')" = 1 ]; } && stop6 "it $next reward $r < first-100 $r0 - 2"
    next=$((next+500)); fi
  sleep 60
done; sleep 60
d=$(ls -d $RUNS/*_$T | tail -1); ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
grep -q "^P6b|" $SC/cm_models.txt || echo "P6b|$T|contextual_rl|full|$ck" >> $SC/cm_models.txt
echo "S6_P6B2_TRAINED $ck $(date +%m-%d_%H:%M)" >> $ST
b2=$(grep -h "^B2_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5); s3=$(grep -h "^S3_M4s1|" $SC/*.txt | head -1 | cut -d'|' -f5)
P="W_ONSET=250 W_DUMP_PRE=250 W_DUMP_POST=250"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"; CN=$X/xi_clf_H16_n1.pt
{ echo "B2_P6bT|ca|P6b|4096|$b2||full"; echo "S3_P6bT|ca|P6b|4096|$s3||full"
  echo "XI_PPp6b_mix21|ca|P6b|4096|W_DMASK=$MIX W_MASK_SEED=21 $P W_DUMP=$X/XI_PPp6b_mix21.npz W_XC_CLF=$CN||xcp"
  echo "XI_PPp6b_mix22|ca|P6b|4096|W_DMASK=$MIX W_MASK_SEED=22 $P W_DUMP=$X/XI_PPp6b_mix22.npz W_XC_CLF=$CN||xcp"
  echo "XI_PPp6b_leg|ca|P6b|4096|W_DMASK=$LEG W_MASK_SEED=21 $P W_DUMP=$X/XI_PPp6b_leg.npz W_XC_CLF=$CN||xcp"
  echo "P6bC_B2|ca|P6b|4096|$b2 W_XC_CLF=$CN||xcp,xc"; echo "P6bC_S3|ca|P6b|4096|$s3 W_XC_CLF=$CN||xcp,xc"; } > $J
wk() { for g in 0 1; do ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $g p6bw$g " || \
         setsid nohup bash $SC/ca_worker.sh $g p6bw$g $J > /dev/null 2>&1 < /dev/null & done; }
wk
until [ -f $X/XI_PPp6b_mix21.npz ] && [ -f $X/XI_PPp6b_mix22.npz ] && [ -f $X/XI_PPp6b_leg.npz ]; do sleep 60; done; sleep 30
D=""; for t in f d1 d2 d3 n p6b; do for r in mix21 mix22 leg; do D="$D,XI_PP${t}_$r"; done; done; D=${D#,}
( cd $X && CUDA_VISIBLE_DEVICES=1 PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_T0=16 XI_TRAIN=$D XI_TEST2=none XI_TAG=_p6b $PY -u $SC/ca_xi.py . 16 > ca_xi_p6b.md 2> ca_xi_p6b.err )
echo "S6_P6B2_CLF $(date +%m-%d_%H:%M) $(ls $X/xi_clf_H16_p6b.pt 2>&1 | cut -c1-80)" >> $ST
{ echo "P6bD_B2|ca|P6b|4096|$b2 W_XC_CLF=$X/xi_clf_H16_p6b.pt||xcp,xc"; echo "P6bD_S3|ca|P6b|4096|$s3 W_XC_CLF=$X/xi_clf_H16_p6b.pt||xcp,xc"; } >> $J
wk
until [ -f $I/results/ca/P6bD_S3.json ] && [ -f $I/results/ca/P6bD_B2.json ] && [ -f $I/results/ca/P6bC_B2.json ] && [ -f $I/results/ca/P6bC_S3.json ] \
      && [ -f $I/results/ca/B2_P6bT.json ] && [ -f $I/results/ca/S3_P6bT.json ]; do
  [ "$(cat $I/results/ca/.fail/P6bD_S3 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S6_P6B2_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
