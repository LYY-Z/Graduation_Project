#!/bin/bash
I=/path/to/ws/gram_innov; cd $I; T=go2w_r18lscnobit_smoke_s1
[ -e runs/_console/$T.log ] && { echo exists; exit 1; }
CF="GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1"; NB="GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1"; FB="GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1"
E="$FB GRAM_LEGSHARE=1 GRAM_SAVE_EVERY=500 $NB $CF GRAM_LS_NOBIT=1"
ARGS=$(sed "s/--max_iterations 10000/--max_iterations 20/" tmp/pp_args.txt)
( exec 6>&-; export $E; bash scripts/run_wfam.sh 1 $T 1 $ARGS )
echo "$(date -Is) g35 smoke: started $T (20 it, GPU1, GRAM_LS_NOBIT=1)" >> logs_console/PAUSED_FOR_USER.txt
