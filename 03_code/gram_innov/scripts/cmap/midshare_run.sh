#!/bin/bash
# 12-08 §7.8 (coordinator 21:40): PREPARED, launch only on the coordinator's go.
#   go2w_mid64share_s1 = exactly go2w_mid64_s1 (mid_run.sh: mini recipe tmp/mini_args.txt, contextual_rl, true 16-dim health,
#   GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets, the same 640-entry list: 64 fixed 3-dead combinations of results/ca/mid64_pick.txt
#   A_LIST x 7 + 192 empty, seed 1, 4096 envs, 5000 it, GRAM_SAVE_EVERY=2500) + shared-leg actor GRAM_LEGSHARE=1 with the
#   front/rear bit kept (GRAM_LS_NOBIT not set), as go2w_ppshare_s1 / go2w_minishare_s1.
# GPU1 ALONE: waits until go2w_spr_7 / go2w_spr_8 are not alive and GPU1 has none of our trainings.
# Evaluations: same five job lines as mid_run.sh (MIDA_/MIDAt0_/MIDN_/MIDB_/MIDBt0_) with GRAM_LEGSHARE=1 prepended, keys
#   MDS2k5 (model_2500) and MDS5k (final), in a separate job file ca_jobs_mds.txt run by a GPU0 worker (ca_worker.sh 0 mdsw0),
#   so that GPU1 keeps the training alone. Readout: python3 scripts/cmap/ca_mid.py results/ca MDS2k5 MID2k5 PP P20b --per MDS2k5
I=/data3/robotic_dog/lyy_ws/gram_innov; RUNS=$I/runs/unitree_go2w_custom; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_mds.txt
T=go2w_mid64share_s1; P=$I/results/ca/mid64_pick.txt; G=1
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 0 mdsw0 " || \
         setsid nohup bash $SC/ca_worker.sh 0 mdsw0 $J > /dev/null 2>&1 < /dev/null & }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
A=$(grep "^A_LIST=" $P | cut -d= -f2); B=$(grep "^B_LIST=" $P | cut -d= -f2)
q() {
  grep -q "^$1|" $SC/cm_models.txt || echo "$1|$T|contextual_rl|full|$2" >> $SC/cm_models.txt
  for l in "MIDA_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$A W_ONSET=250 W_MASK_SEED=11||full" \
           "MIDAt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$A W_ONSET=0 W_MASK_SEED=11||full" \
           "MIDN_$1|ca|$1|1024|GRAM_LEGSHARE=1 W_DMASK=grp:; W_ONSET=250 W_MASK_SEED=11||full" \
           "MIDB_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$B W_ONSET=250 W_MASK_SEED=11||full" \
           "MIDBt0_$1|ca|$1|4096|GRAM_LEGSHARE=1 W_DMASK=grp:$B W_ONSET=0 W_MASK_SEED=11||full"; do
    grep -q "^${l%%|*}|" $J || echo "$l" >> $J; done
  echo "S14_MDS_QUEUED $1 $2 $(date +%m-%d_%H:%M)" >> $ST; wk; }
touch $J
alive $T && exit 1
echo "S14_MDS_WAITING for GPU1 (spr_7/spr_8) $(date +%m-%d_%H:%M)" >> $ST
while alive go2w_spr_7 || alive go2w_spr_8 || [ "$(ours_gpu $G)" -gt 0 ]; do sleep 60; done
SETS=""; for c in ${A//;/ }; do for r in 1 2 3 4 5 6 7; do SETS="$SETS;$c"; done; done
for r in $(seq 192); do SETS="$SETS;"; done; SETS=${SETS#;}
export GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=sets GRAM_FF_SETS="$SETS" GRAM_LEGSHARE=1
AR=$(sed "s/--max_iterations 10000/--max_iterations 5000/" tmp/mini_args.txt)
GRAM_SAVE_EVERY=2500 bash scripts/run_wfam.sh $G $T 12 $AR >> $ST
echo "$(date -Is) started $T (§7.8, mid64 recipe + shared-leg actor, GPU$G alone)" >> logs_console/PAUSED_FOR_USER.txt
echo "S14_MDS_TRAIN_START gpu$G $(date +%m-%d_%H:%M)" >> $ST
unset GRAM_FF_MODE GRAM_FF_SETS GRAM_FAULT_FAMILY GRAM_LEGSHARE
sleep 120; d=$(ls -d $RUNS/*_$T | tail -1)
until [ -f $d/model_2500.pt ] || ! alive $T; do sleep 120; done
[ -f $d/model_2500.pt ] && { sleep 30; q MDS2k5 model_2500.pt; }
while alive $T; do sleep 120; done; sleep 30
ck=$(basename $(ls $d/model_*.pt | sort -t_ -k2 -n | tail -1))
echo "S14_MDS_TRAINED $ck tb=$(grep -a -c Traceback runs/_console/$T.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck" != model_2500.pt ] && q MDS5k $ck
