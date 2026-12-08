#!/bin/bash
# 12-08 P6b step 3 (unattended). Start when the wide run go2w_ppw15_s1 has ended (GPU1, max 2 of ours per GPU):
#  go2w_p6b_s1 = EXP-P go2w_pp_s1 model_9999 + 3000 it; actor context from classifier xi_clf_H16_n1 (probabilities, noise-aware
#  round), critic TRUE context (GRAM_XC_CRITIC_TRUE=1); classifier stats on the training rollouts every 100 it.
#  Abort: mean reward over it 10400-10499 more than 3 below P0 (go2w_pp20_s1, same start, true info) over the same window.
#  Then: closed-loop dumps of P6b + n1 (mode xcp) -> one DAgger round (xi_clf_H16_p6b) -> evaluations on B2 + S3:
#  P6bT (true info, full), P6bC (n1; xcp, xc), P6bD (DAgger round; xcp, xc).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; X=$I/results/xi; ST=$I/logs_console/sp_status.log
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python; J=$SC/ca_jobs_p6b2.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
# 09:25: P3 ended, GPU0 has one of ours (P4) -> start on GPU0 now instead of waiting for the wide run on GPU1
A=$(cat tmp/pp_args.txt | sed "s/--max_iterations 10000/--max_iterations 3000/")
GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_XC_TRAIN_CLF=$X/xi_clf_H16_n1.pt GRAM_XC_CRITIC_TRUE=1 \
  bash scripts/run_wfam.sh 0 go2w_p6b_s1 8 $A --load_run 2026-12-07_16-49-01_go2w_pp_s1 --checkpoint model_9999.pt >> $ST
echo "S6_TRAIN_START p6b gpu0 $(date +%m-%d_%H:%M)" >> $ST
L=runs/_console/go2w_p6b_s1.log
mrew() { awk -v a=$2 -v b=$3 '/Learning iteration/ {split($0,x,"iteration "); split(x[2],y,"/"); it=y[1]+0} /Mean reward:/ && it>=a && it<=b {s+=$3; n++} END {if (n) printf "%.2f", s/n; else print "nan"}' $1; }
until grep -a -q "Learning iteration 10500/" $L || ! alive go2w_p6b_s1; do sleep 120; done
r6=$(mrew $L 10400 10499); r0=$(mrew runs/_console/go2w_pp20_s1.log 10400 10499)
echo "S6_P6B_CHECK500 p6b $r6 vs P0 $r0 $(date +%m-%d_%H:%M)" >> $ST
if [ "$r6" = nan ] || [ "$(awk -v a=$r6 -v b=$r0 'BEGIN {print (a < b - 3) ? 1 : 0}')" = 1 ]; then
  bash scripts/stopjob.sh "run_name go2w_p6b_s1" >> $ST 2>&1
  echo "$(date -Is) go2w_p6b_s1 aborted by the 500-it rule (reward $r6 vs P0 $r0)" >> logs_console/PAUSED_FOR_USER.txt
  echo "S6_P6B_ABORTED $(date +%m-%d_%H:%M)" >> $ST; exit 0
fi
while alive go2w_p6b_s1; do sleep 300; done; sleep 60
d=$(ls -d $RUNS/*_go2w_p6b_s1 | tail -1); ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
grep -q "^P6b|" $SC/cm_models.txt || echo "P6b|go2w_p6b_s1|contextual_rl|full|$ck" >> $SC/cm_models.txt
echo "S6_P6B_TRAINED $ck $(date +%m-%d_%H:%M)" >> $ST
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
echo "S6_P6B_CLF $(date +%m-%d_%H:%M) $(ls $X/xi_clf_H16_p6b.pt 2>&1 | cut -c1-80)" >> $ST
{ echo "P6bD_B2|ca|P6b|4096|$b2 W_XC_CLF=$X/xi_clf_H16_p6b.pt||xcp,xc"; echo "P6bD_S3|ca|P6b|4096|$s3 W_XC_CLF=$X/xi_clf_H16_p6b.pt||xcp,xc"; } >> $J
wk
until [ -f $I/results/ca/P6bD_S3.json ] && [ -f $I/results/ca/P6bD_B2.json ] && [ -f $I/results/ca/P6bC_B2.json ] && [ -f $I/results/ca/P6bC_S3.json ] \
      && [ -f $I/results/ca/B2_P6bT.json ] && [ -f $I/results/ca/S3_P6bT.json ]; do
  [ "$(cat $I/results/ca/.fail/P6bD_S3 2>/dev/null || echo 0)" -ge 2 ] && break; sleep 120; done
echo "S6_P6B_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
