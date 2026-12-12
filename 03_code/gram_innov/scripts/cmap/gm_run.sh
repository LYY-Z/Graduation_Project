#!/bin/bash
# 12-12 §7.55.3 Part B: gradient measurement runs (GRAM_GRADMEAS, no optimizer step, nothing saved). P1-1 method settings, teachers on,
# beta 1.0 (no decay); 50 warm-up rollouts without update, then one measured batch. Max 2 of ours per GPU. Run dirs deleted afterwards.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; SC=$I/scripts/cmap; RD=$I/results/ca; PL=logs_console/PAUSED_FOR_USER.txt; RUNS=runs/unitree_go2w_custom
BASE="GRAM_FAULT_FAMILY=1 GRAM_HEAD_PEN=1 GRAM_LEGSHARE=1 GRAM_NORM_RESUME_COUNT=1 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30"
E="GRAM_FF_MODE=kdead GRAM_TEACH_SETS=8+12;4+8;3+4+6+11;1+6+13;4+8+11 GRAM_TEACH_UPW=0.20 GRAM_TEACH=$I/tmp/teach_p1 GRAM_TEACH_BETA=1.0"
mkdir -p results/p0/gm
ours() { D1_OURS_ONLY=1 bash $SC/d1_worker.sh $1 count /dev/null; }
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
JOBS="BBASEX:2026-12-12_02-01-13_go2w_bbasex_s1:model_14497.pt M1:$(basename $(ls -d $RUNS/*_go2w_p1m_s1)):model_14500.pt M1:$(basename $(ls -d $RUNS/*_go2w_p1m_s1)):model_15000.pt A3D:$(basename $(ls -d $RUNS/*_go2w_p1a3d_s1)):model_15000.pt A3D:$(basename $(ls -d $RUNS/*_go2w_p1a3d_s1)):model_15996.pt C1:$(basename $(ls -d $RUNS/*_go2w_p1c_s1)):model_15996.pt"
for SD in 1 2 3; do for j in $JOBS; do
  K=${j%%:*}; R=$(echo $j | cut -d: -f2); CK=$(echo $j | cut -d: -f3); N=${CK#model_}; N=${N%.pt}
  T=go2w_gm_${K}_${N}_r$SD; OUT=$I/results/p0/gm/$T.json; [ -f $OUT ] && continue
  while true; do G=""; for g in 0 1; do [ $(ours $g) -lt 2 ] && { G=$g; break; }; done; [ -n "$G" ] && break; sleep 30; done
  ( exec 9>$RD/.slot_gpu$G; flock 9
    ( exec 9>&-; export $BASE $E GRAM_GRADMEAS=$OUT GRAM_GRADMEAS_WARM=50; AR=$(sed "s/--max_iterations 10000/--max_iterations 52/; s/--seed 1 /--seed $SD /" tmp/pp_args.txt)
      bash scripts/run_wfam.sh $G $T 8 $AR --load_run $R --checkpoint $CK >> logs_console/gm_status.log )
    for i in $(seq 1 60); do alive $T && break; sleep 5; done
    echo "$(date -Is) started $T (§7.55.3 gradient measurement, no update, GPU$G, $R/$CK, rollout seed $SD)" >> $PL )
  ( while alive $T; do sleep 30; done; sleep 10; rm -rf $RUNS/*_$T $I/cache/kit/$T
    echo "$(date -Is) $T ended ($( [ -f $OUT ] && echo json written || echo NO json)); run dir deleted" >> $PL ) &
  sleep 60
done; done
wait; echo "$(date -Is) gm_run.sh all jobs ended" >> $PL
