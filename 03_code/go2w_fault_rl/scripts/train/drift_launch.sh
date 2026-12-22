#!/bin/bash
# g35 code-drift check: LSC seed 1 first 500 iterations from scratch with the current code, same env / args as go2w_r18lsc_s1 (only run name and max_iterations 501 differ)
I=/path/to/ws/gram_innov; cd $I
T=go2w_r18lsc_drift_s1
[ -e runs/_console/$T.log ] && { echo exists; exit 1; }
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"; NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"; FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF"
ARGS=$(sed "s/--max_iterations 10000/--max_iterations 501/; s/--seed 1 /--seed 1 /" tmp/pp_args.txt)
( exec 6>&-; export $E; bash scripts/run_wfam.sh 1 $T 3 $ARGS )
echo "$(date -Is) g35 drift check: started $T (500 it, seed 1, GPU1) env: $E" >> logs_console/PAUSED_FOR_USER.txt
