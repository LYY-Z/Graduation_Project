#!/bin/bash
# 12-12 P1 first training batch under branch B (coordinator GO 12-12 ~06:00 + rulings on 5 questions; settings table cause_analysis §7.54).
# Base go2w_bbasex_s1 model_14497; 1500 its each; switches of the base continuation (deployable input + passive resistance, no flag delay).
# Usage: gpu_q45_p1b.sh smoke   110-it smoke of the P1-1 method (UPW counts print once at it~100), checks, run dir deleted
#        gpu_q45_p1b.sh run     the 10 runs in the coordinator's order, max 2 of ours per GPU; P1HOLD set until the last one started
# Slots / flock / health / status lines as gpu_q44b_p1.sh (status S98_*). Never stops anything except the smoke's own python.
set -u
MODE=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap
ST=logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom; RD=$I/results/ca; NIT=1500
SRC=2026-12-12_02-01-13_go2w_bbasex_s1; BCK=model_14497.pt; B0=14497; LAST=model_$((B0 + NIT - 1)).pt
[ -f $RUNS/$SRC/$BCK ] || { echo "no base"; exit 1; }
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
TS="8+12;4+8;3+4+6+11;1+6+13;4+8+11"
UPW="GRAM_FF_MODE=kdead GRAM_TEACH_SETS=$TS GRAM_TEACH_UPW=0.20"
TCH="GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500"
S1="2+6+8+13"; S2="0+1+4+14"; S3="0+5+8+14"
T8="2+6+8+13;0+1+4+14;0+5+8+14;0+5+8+15;4+8+9+15;0+9+11+13;0+5+11+13;0+4+11+13"
TG=$(/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python -c "import json;print(';'.join(json.load(open('$I/results/p0/p1_5_draw.json'))['TG']))")
[ $(echo "$TG" | tr ';' '\n' | wc -l) = 32 ] || { echo "TG not 32"; exit 1; }
declare -A EX=(
 [go2w_p1m_s1]="$UPW $TCH GRAM_SAVE_EVERY=500"
 [go2w_p1c_s1]="$UPW GRAM_SAVE_EVERY=100"
 [go2w_p1x_s1]="$UPW GRAM_SAVE_EVERY=100 GRAM_NOISE_RESET=1"
 [go2w_p1m_s2]="$UPW $TCH GRAM_SAVE_EVERY=500"
 [go2w_p1m_s3]="$UPW $TCH GRAM_SAVE_EVERY=500"
 [go2w_p15s1_s1]="GRAM_FF_MODE=sets GRAM_FF_SETS=$S1 GRAM_SAVE_EVERY=500"
 [go2w_p15s2_s1]="GRAM_FF_MODE=sets GRAM_FF_SETS=$S2 GRAM_SAVE_EVERY=500"
 [go2w_p15s3_s1]="GRAM_FF_MODE=sets GRAM_FF_SETS=$S3 GRAM_SAVE_EVERY=500"
 [go2w_p15t8_s1]="GRAM_FF_MODE=sets GRAM_FF_SETS=$T8 GRAM_SAVE_EVERY=500"
 [go2w_p15tg_s1]="GRAM_FF_MODE=sets GRAM_FF_SETS=$TG GRAM_SAVE_EVERY=500")
ORDER="go2w_p1m_s1 go2w_p1c_s1 go2w_p1x_s1 go2w_p1m_s2 go2w_p1m_s3 go2w_p15s1_s1 go2w_p15s2_s1 go2w_p15s3_s1 go2w_p15t8_s1 go2w_p15tg_s1"
declare -A KEY=([go2w_p1m_s1]=P1M1 [go2w_p1c_s1]=P1C1 [go2w_p1x_s1]=P1X1 [go2w_p1m_s2]=P1M2 [go2w_p1m_s3]=P1M3
 [go2w_p15s1_s1]=P15S1 [go2w_p15s2_s1]=P15S2 [go2w_p15s3_s1]=P15S3 [go2w_p15t8_s1]=P15T8 [go2w_p15tg_s1]=P15TG)
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
launch() {   # launch <tag> <env> <its> <seed> <gpu>
  local T=$1 E=$2 N=$3 SD=$4 G=$5
  ( exec 9>$RD/.slot_gpu$G; flock 9
    while [ $(ours $G) -ge 2 ]; do sleep 30; done
    ( exec 9>&-; export $BASE $E; AR=$(sed "s/--max_iterations 10000/--max_iterations $N/; s/--seed 1 /--seed $SD /" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR --load_run $SRC --checkpoint $BCK >> $ST )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) P1 batch 1 (§7.54) started $T seed $SD $N it GPU$G from $SRC/$BCK ($BASE $E); our GPU processes on GPU$G now $(ours $G)" >> $PL
    echo "S98_START $T seed $SD gpu$G $(date +%m-%d_%H:%M)" >> $ST ); }
pick() { while true; do for g in 0 1; do [ $(ours $g) -lt 2 ] && { echo $g; return; }; done; sleep 60; done; }
health() { local T=$1 L=runs/_console/$1.log K=$2
  echo "S98_H$K $T $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ' | cut -c1-40) | ep_len last5 $(grep -a 'Mean episode length' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ')" \
       "| reward last5 $(grep -a 'Mean reward' $L | tail -5 | awk '{print $NF}' | tr '\n' ' ') | noise $(grep -a 'Mean action noise std' $L | tail -1 | awk '{print $NF}') | tb $(grep -a -c Traceback $L) nonfinite $(grep -a -c -i -w 'nan\|inf' $L)" \
       "| s/it last20 $(grep -a 'Iteration time' $L | tail -20 | awk '{s+=$3; n++} END{if(n) printf "%.2f", s/n}') $(date +%m-%d_%H:%M)" >> $ST; }
if [ "$MODE" = smoke ]; then
  SM=go2w_p1m_smoke; touch $RD/P1HOLD; echo "$(date -Is) P1HOLD set (P1-1 smoke needs a slot)" >> $PL
  G=$(pick); launch $SM "${EX[go2w_p1m_s1]} GRAM_TEACH_CHECKCTX=1" 110 1 $G; L=runs/_console/$SM.log; t0=$(date +%s)
  until grep -a -q "\[UPW\] it~100" $L || ! alive $SM || [ $(( $(date +%s) - t0 )) -gt 2400 ]; do sleep 15; done; sleep 30
  if alive $SM; then for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "source.train --run_name $SM " | grep -v timeout | awk '{print $1}'); do
      kill -INT $p && echo "$(date -Is) SIGINT $SM python pid $p (P1-1 smoke done; ours, checked with ps -u)" >> $PL; done; sleep 40; fi
  { echo "== S98 smoke $(date -Is)"; echo "tb $(grep -a -c Traceback $L)"; grep -a "Loading model checkpoint" $L | head -1
    grep -a "\[TEACH\]   teacher\|\[TEACH\] GRAM_TEACH=\|\[TEACH-DECAY\]\|\[TEACH-CTX\]\|\[TEACH\] first\|\[TEACH\] it\|\[UPW\]\|\[D1\]\|\[PASSIVE\]\|\[LS\] GRAM\|\[HEADPEN\]\|\[NORM-RESUME\]\|\[FF\] mode" $L | cut -c1-700
    grep -a "Mean episode length\|Mean reward\|Iteration time" $L | tail -6; } > logs_console/p1_smoke_q45.txt
  cp $L logs_console/p1_smoke_q45_full.log
  rm -rf $RUNS/*_$SM $I/cache/kit/$SM; echo "$(date -Is) deleted $SM run dir (P1-1 smoke; console log kept as logs_console/p1_smoke_q45_full.log)" >> $PL
  echo "S98_SMOKE_DONE see logs_console/p1_smoke_q45.txt $(date +%m-%d_%H:%M)" >> $ST; exit 0; fi
[ "$MODE" = run ] || exit 1
echo "S98_GO $(date +%m-%d_%H:%M)" >> $ST
touch $RD/P1HOLD; echo "$(date -Is) P1HOLD set (eval workers wait until all 10 batch-1 trainings have started)" >> $PL
NS=0
for T in $ORDER; do SD=${T##*_s}
  G=$(pick); launch $T "${EX[$T]}" $NIT $SD $G
  ( L=runs/_console/$T.log; sleep 240; grep -a -q Traceback $L && echo "S98_TB_AT_START $T $(date +%m-%d_%H:%M)" >> $ST
    until grep -a -q "Learning iteration $((B0 + 499))/" $L || ! alive $T; do sleep 120; done; health $T 500
    until grep -a -q "Learning iteration $((B0 + 1399))/" $L || ! alive $T; do sleep 120; done; health $T 1400
    while alive $T; do sleep 120; done; sleep 30
    d=$(ls -d $RUNS/*_$T | tail -1); ck=$(ls $d | grep "^model_[0-9]*.pt$" | sort -t_ -k2 -n | tail -1); health $T END
    echo "S98_TRAINED $T $ck (expected $LAST) dir $(basename $d) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
    [ "$ck" = $LAST ] && { grep -q "^${KEY[$T]}|" $SC/cm_models.txt || echo "${KEY[$T]}|$T|contextual_rl|full|$LAST" >> $SC/cm_models.txt; } ) &
  sleep 60; NS=$((NS + 1))
  [ $NS = 10 ] && { rm -f $RD/P1HOLD; echo "$(date -Is) P1HOLD removed (all 10 batch-1 trainings started)" >> $PL; }
done
wait
echo "S98_ALL_TRAINED $(date +%m-%d_%H:%M)" >> $ST
