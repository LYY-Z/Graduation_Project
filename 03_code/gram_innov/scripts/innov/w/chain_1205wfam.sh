#!/bin/bash
# 12-05: fine-tune go2w_gram_fault s1 / s2 with the extended fault family (code/gram_wfam, GRAM_FAULT_FAMILY=1),
# resume from model_14999.pt: 2500 policy-phase + 1500 adaptation-phase iterations (final model_18998.pt). GPU1.
# Order: ft s1 -> (ft s2 training  ||  evals of ft s1 + hardlock suite of original s2) -> evals of ft s2. Deployed mode only.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=$I/scripts/weval.sh; T=$I/scripts/run_wfam.sh; L=$I/logs_console/chain_1205wfam.log
R=$I/runs/unitree_go2w_custom; G=1; echo "start $(date -Is)" > $L
F=""; for i in $(seq 16); do F="$F --motor_fault_indices -1"; done; for i in $(seq 0 15); do F="$F --motor_fault_indices $i"; done
A="--task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default --num_envs 4096 --max_iterations 2500 --finetune_iterations 1500"
FINAL=model_18998.pt
declare -A SRC=([1]=2026-11-30_21-45-47_go2w_gram_fault_s1 [2]=2026-12-04_17-41-24_go2w_gram_fault_s2)
run_of() { ls $R | grep "_$1$" | tail -1; }
waitfor() {
  while [ ! -f "$R/$(run_of $1)/$FINAL" ]; do
    if grep -q Traceback $I/runs/_console/$1.log 2>/dev/null; then echo "$1 FAILED (Traceback) $(date -Is)" >> $L; return 1; fi
    sleep 120
  done; sleep 60; echo "$1 finished $(date -Is) run=$(run_of $1)" >> $L; }
train() { GRAM_FAULT_FAMILY=1 $T $G go2w_wfam_ft_s$1 6 $A --seed $1 $F --load_run ${SRC[$1]} --checkpoint model_14999.pt >> $L; }
evals() {
  for s in wmain wmech wmulti; do $W $G go2w $1 ${s}_$2 $I/scripts/w/sc_$s.txt 2048 gram; done
  W_HLOCK_MODE=both $W $G go2w $1 whlock_$2 $I/scripts/sc_whlock.txt 2048 gram
  W_CMDGRID=1 $W $G go2w $1 wcap_$2 $I/scripts/w/sc_wcap_ft.txt 4096 gram
  echo "evals $2 done $(date -Is)" >> $L; }
train 1; sleep 300; waitfor go2w_wfam_ft_s1 || exit 1
train 2; sleep 180
evals $(run_of go2w_wfam_ft_s1) wfam_s1
W_HLOCK_MODE=both $W $G go2w ${SRC[2]} whlock_wfault_s2 $I/scripts/sc_whlock.txt 2048 gram
waitfor go2w_wfam_ft_s2 || exit 1
evals $(run_of go2w_wfam_ft_s2) wfam_s2
echo "all done $(date -Is)" >> $L
