#!/bin/bash
# 12-12 §7.56 (coordinator decision 1): structural baselines on the new footing, "matched history": own old 10000-it checkpoint
# + 3000 + 1500 its with exactly the bbasex switches (DEP_TRAIN, PASSIVE_RAND 0.2,0.5, CORNER 0.30, kdead, HEAD_PEN, NORM_RESUME_COUNT,
# SAVE_EVERY 500; no UPW, no teachers), architecture switches as the old run. Usage: bl_train.sh <B> smoke|run   B = PHP | RJA | PAV
set -u
B=$1; MODE=$2
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; ST=logs_console/sp_status.log
RUNS=runs/unitree_go2w_custom
COMMON="GRAM_DEP_TRAIN=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_NORM_RESUME_COUNT=1 GRAM_PASSIVE_CORNER=0.30 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_SAVE_EVERY=500"
case $B in
  PHP) SRC=$(basename $(ls -d $RUNS/*_go2w_pphp_s1)); ARCH=""; ALG="contextual_rl"; XA=""; T1=go2w_bphp_s1; T2=go2w_bphpx_s1; KEY=BPHPX;;
  RJA) SRC=$(basename $(ls -d $RUNS/*_go2w_rjam_s1)); ARCH="GRAM_FF_MASK_ACTION=1"; ALG="domain_rand"; XA="--no_robust_use_latent_critic"; T1=go2w_brja_s1; T2=go2w_brjax_s1; KEY=BRJAX;;
  PAV) SRC=$(basename $(ls -d $RUNS/*_go2w_pphpavg_s1)); ARCH="GRAM_MIRROR_AVG=1"; ALG="contextual_rl"; XA=""; T1=go2w_bpav_s1; T2=go2w_bpavx_s1; KEY=BPAVX;;
  *) exit 1;;
esac
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
launch() {   # launch <tag> <its> <load_run> <ckpt>
  local T=$1 N=$2 LR=$3 CK=$4 G=""
  while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break; sleep 30; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&-; export $COMMON $ARCH; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/; s/--alg_name contextual_rl/--alg_name $ALG/" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR $XA --load_run $LR --checkpoint $CK >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) §7.56 baseline $B started $T $N it GPU$G from $LR/$CK ($COMMON $ARCH; alg $ALG $XA); ours on GPU$G now $(ours $G)" >> $PL
    echo "S98_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST ); }
if [ "$MODE" = smoke ]; then
  T=go2w_${B,,}_blsmoke; launch $T 20 $SRC model_9999.pt; L=runs/_console/$T.log
  sleep 60; while alive $T; do sleep 20; done; sleep 10
  { echo "== §7.56 smoke $B $(date -Is)"; echo "tb $(grep -a -c Traceback $L)"; grep -a -m1 "Loading model checkpoint" $L
    head -80 $L | grep -a -o "^GRAM_[A-Z_0-9]*=[^ ]*" | sort | tr "\n" " "; echo; grep -a -m1 "^cmd:" $L | sed "s/--motor_fault_indices -*[0-9]* //g" | cut -c1-500
    grep -a -m2 "\[D1\]\|PASSIVE\|\[MAVG\]\|MASK_ACTION\|mask" $L | cut -c1-300; grep -a "Learning iteration" $L | tail -1 | tr -s " "; } > logs_console/bl_smoke_$B.txt
  rm -rf $RUNS/*_$T $I/cache/kit/$T; echo "$(date -Is) §7.56 smoke $B done (logs_console/bl_smoke_$B.txt), run dir deleted" >> $PL; exit 0; fi
[ "$MODE" = run ] || exit 1
launch $T1 3000 $SRC model_9999.pt; sleep 120; while alive $T1; do sleep 120; done; sleep 30
d1=$(basename $(ls -d $RUNS/*_$T1 | tail -1)); ck1=$(ls $RUNS/$d1 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S98_TRAINED $T1 $ck1 (expected model_12998.pt) tb=$(grep -a -c Traceback runs/_console/$T1.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck1" = model_12998.pt ] || { echo "$(date -Is) §7.56 $B stage 1 ended at $ck1, not model_12998.pt: stage 2 NOT started" >> $PL; exit 1; }
launch $T2 1500 $d1 model_12998.pt; sleep 120; while alive $T2; do sleep 120; done; sleep 30
d2=$(basename $(ls -d $RUNS/*_$T2 | tail -1)); ck2=$(ls $RUNS/$d2 | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1)
echo "S98_TRAINED $T2 $ck2 (expected model_14497.pt) tb=$(grep -a -c Traceback runs/_console/$T2.log) $(date +%m-%d_%H:%M)" >> $ST
[ "$ck2" = model_14497.pt ] && { grep -q "^$KEY|" $SC/cm_models.txt || echo "$KEY|$T2|$ALG|full|model_14497.pt" >> $SC/cm_models.txt; }
echo "$(date -Is) §7.56 $B finished: $T2 $ck2" >> $PL
