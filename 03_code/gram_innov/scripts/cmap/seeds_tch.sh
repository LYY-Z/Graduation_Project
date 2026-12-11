#!/bin/bash
# 12-11 §7.47 item 6 (PREPARED ONLY, not launched; needs the coordinator's / user's go): seeds 2 and 3 of TCHg, TCHj, TCHw.
# Each = exactly the seed-1 run's GRAM_* switches and command (copied from runs/_console/<seed-1 tag>.log header lines), only
# --seed and the run tag change: fine-tune 1500 it from PHS100 (2026-12-09_11-01-01_go2w_pphpshare_s1/model_9999.pt, itself seed 1).
#   TCHg = go2w_tchS2dec_s1 (teacher, beta 1 -> 0 over 500 it); TCHj = go2w_upwS2N_s1 (up-weighting only); TCHw = go2w_gslO_s1 (GSL official).
# Usage: seeds_tch.sh                 -> dry run: prints the 6 launch lines
#        seeds_tch.sh launch <v> <s> <gpu>  -> launches one (v = g|j|w, s = 2|3); refuses if the GPU already has 2 of our trainings.
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; PL=logs_console/PAUSED_FOR_USER.txt
cd $I
COM="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_SAVE_EVERY=500 GRAM_TEACH_SETS=8+12;4+8 GRAM_TEACH_UPW=0.10"
declare -A EX=([g]="GRAM_TEACH=$I/tmp/teach2 GRAM_TEACH_BETA=1.0 GRAM_TEACH_DECAY_ITS=500" [j]=""
               [w]="GRAM_GSL=$I/tmp/gsl/gsl_S.pt GRAM_GSL_BS=64 GRAM_GSL_COEF=0.5 GRAM_GSL_FREQ=4 GRAM_GSL_MAXSTD=1.5 GRAM_GSL_MINSTD=0.5 GRAM_GSL_RAWADV=1")
declare -A TG=([g]=go2w_tchS2dec [j]=go2w_upwS2N [w]=go2w_gslO)
args() { sed "s/--max_iterations 10000/--max_iterations 1500/; s/--seed 1 /--seed $1 /" tmp/pp_args.txt; echo "--load_run 2026-12-09_11-01-01_go2w_pphpshare_s1 --checkpoint model_9999.pt"; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
if [ "${1:-}" != launch ]; then
  for v in g j w; do for s in 2 3; do echo "${TG[$v]}_s$s : $COM ${EX[$v]} | $(args $s | tr '\n' ' ' | sed 's/--motor_fault_indices [-0-9]* //g')"; done; done; exit 0; fi
v=$2; s=$3; G=$4; T=${TG[$v]}_s$s
[ "$(ours_ps $G)" -le 1 ] || { echo "GPU$G has 2 of ours; not launched"; exit 1; }
( export $COM ${EX[$v]}; bash scripts/run_wfam.sh $G $T 24 $(args $s) >> $ST )
echo "$(date -Is) started $T (§7.47 item 6 seed $s of TCH$v, 1500 it from PHS100 model_9999, GPU$G)" >> $PL
