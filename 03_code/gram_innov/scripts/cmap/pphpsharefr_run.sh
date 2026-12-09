#!/bin/bash
# 12-09 S7.18 (coordinator 17:20): go2w_pphpsharefr_s1 = go2w_pphpshare_s1 exactly (pphpshare_run.sh: EXP-P recipe tmp/pp_args.txt,
# GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead, contextual_rl, seed 1, 4096 envs, 10000 it, save every 2500, GRAM_HEAD_PEN=1,
# GRAM_LEGSHARE=1 with front/rear bit) + GRAM_LEGSHARE_FR=1 (legshare.py, backup .bak_1209fr: hidden layers shared by the 4 legs,
# last layer duplicated = front-pair head FL/FR + rear-pair head RL/RR). GPU0 alone. Smoke 20 it: [HEADPEN], "[LS] ... + 1 bit" and
# "[LS-FR] ... Linear(128, 8)" lines. Evaluations (GPU1 worker pshw1): PSF25 / PSF50 / PSF75 / PSF100 = the pphp job lines with
# "GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 " prepended (B2, S3, S3t0; PSF50 / PSF100 also B2t0 and MIDA_/MIDAt0_/MIDB_/MIDBt0_/MIDN_).
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
T=go2w_pphpsharefr_s1; SM=go2w_pphpsharefr_smoke; P=$I/results/ca/mid64_pick.txt; G=0; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
q() {   # q <key> <ckpt> [mid]   (mid => also B2t0 and sets A / B)
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  for s in B2 S3 S3t0 ${3:+B2t0}; do
    src=${s/S3t0/S3}; l=$(grep -h "^${src}_PP|" $SC/*.txt | head -1)
    l=$(echo "$l" | awk -F'|' -v id="${s}_$1" -v m="$1" 'BEGIN{OFS="|"} {$1=id; $3=m; $5="GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 " $5; print}')
    [ $s = S3t0 ] && l=$(echo "$l" | sed "s/W_ONSET=250/W_ONSET=0/")
    add "$l"; done
  if [ -n "${3:-}" ]; then
    add "MIDA_$1|ca|$1|4096|GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDAt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDB_$1|ca|$1|4096|GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full"
    add "MIDBt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"
    add "MIDN_$1|ca|$1|1024|GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1 W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full"; fi
  echo "S32_PSFR_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
alive $T && exit 1
echo "S32_PSFR_WAITING for GPU$G free of our trainings $(date +%m-%d_%H:%M)" >> $ST
until [ "$(ours_gpu $G)" = 0 ]; do sleep 60; done
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_LEGSHARE_FR=1
AR=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt)
bash scripts/run_wfam.sh $G $SM 1 $AR >> $ST
echo "$(date -Is) started $SM (§7.18 smoke, 20 it, GPU$G)" >> $PL
SL=runs/_console/$SM.log; t0=$(date +%s)
until grep -a -q "Learning iteration 19/20" $SL || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 900 ]; do sleep 10; done; sleep 20
if alive $SM; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (smoke done / validation phase; cmdline+owner checked by ps -u)" >> $PL; done
  sleep 40; fi
tb=$(grep -a -c Traceback $SL); last=$(grep -a "Learning iteration" $SL | tail -1 | grep -o "[0-9]*/" | tr -d /)
bad=$(grep -a "Mean reward:" $SL | awk '{v=$NF} v=="nan" || v=="inf" || v=="-inf" {n++} END {print n+0}')
fb1=$(grep -a "\[HEADPEN\] GRAM_HEAD_PEN=1: undesired_contacts bodies -> " $SL | grep "Head_upper|Head_lower weight -1.0 threshold 1.0" | grep -E -c "termination bodies (base|\[.base.\])$")
fb2=$(grep -a "\[HEADPEN\]" $SL | head -1 | cut -c1-220); fb3=$(grep -a "Episode_Termination/base_contact" $SL | tail -1 | tr -s ' ')
ls1=$(grep -a -c "\[LS\] GRAM_LEGSHARE=1: shared-leg actor, 4 frames x .* + 1 bit) -> 4 actions" $SL)
fr1=$(grep -a -c "\[LS-FR\] GRAM_LEGSHARE_FR=1: shared trunk .* last layer Linear(128, 8) = front head 516 + rear head 516" $SL)
echo "S32_PSFR_SMOKE last_it $last tb $tb nonfinite $bad term_line $fb1 ls_line $ls1 fr_line $fr1 | $fb2 | last$fb3 $(date +%m-%d_%H:%M)" >> $ST
rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir" >> $PL
if [ "$tb" != 0 ] || [ "$last" != 19 ] || [ "$bad" != 0 ] || [ "$fb1" = 0 ] || [ "$ls1" = 0 ] || [ "$fr1" = 0 ]; then echo "S32_PSFR_SMOKE_FAILED $(date +%m-%d_%H:%M)" >> $ST; exit 1; fi
A_=$(cat tmp/pp_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 20 $A_ >> $ST
echo "$(date -Is) started $T (§7.18, EXP-P + GRAM_HEAD_PEN=1 + GRAM_LEGSHARE=1 + GRAM_LEGSHARE_FR=1, GPU$G alone)" >> $PL
echo "S32_PSFR_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FAULT_FAMILY GRAM_HEAD_PEN GRAM_LEGSHARE GRAM_LEGSHARE_FR
sleep 300; L=runs/_console/$T.log; d=$(ls -d $RUNS/*_$T | tail -1)
echo "S32_PSFR_CHECK $(grep -a '\[HEADPEN\]' $L | head -1 | cut -c1-200) | $(grep -a '\[LS\]' $L | head -1 | cut -c1-120) | $(grep -a '\[LS-FR\]' $L | head -1 | cut -c1-200) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') | last$(grep -a 'Episode_Termination/base_contact' $L | tail -1 | tr -s ' ') tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
for c in 2500:PSF25:: 5000:PSF50:m: 7500:PSF75::; do
  n=${c%%:*}; r=${c#*:}; k=${r%%:*}; r=${r#*:}; mm=${r%%:*}
  until [ -f $d/model_$n.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$n.pt ] && { sleep 60; q $k model_$n.pt $mm; }
done
while alive $T; do sleep 120; done; sleep 60
ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S32_PSFR_TRAINED $ck tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_7500.pt ] && q PSF100 $ck m
