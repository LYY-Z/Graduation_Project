#!/bin/bash
# 12-11 §7.47 E2: deployment check of TCHg15 with ESTIMATED motor health = §5.4 DAgger identifier (dag.sh) re-done on TCHg15.
# Policy frozen; only the classifier is trained (ca_xi.py, H = 16 MLP, 20000 it, samples from step 16 on).
#   round F : true-info rollouts of TCHg15 (mode full)                            -> xi_clf_H16_tgF.pt
#   round k : closed-loop rollouts with classifier k-1 (mode xc, W_XC_LS=1), labels = true health; dataset = all previous + new
#             -> xi_clf_H16_tgd<k>.pt, k = 1..3
#   rollouts per round: kdead-like mix 0.30/0.25/0.25/0.10/0.10 seeds 21, 22 + whole legs; 4096 envs; onset 250; steps 0..499.
# Evals: every classifier on B2 (mode xc, no latch); the last (d3) also S3, D720b, D720a -> ids TGX<k>_<spec>.
# Load guard (coordinator: alongside the trainings only if they slow by <= 10 %): one worker on GPU $G; s/it of every running
# training of ours measured over 10 min before and over the first 10 min of the first job; > 10 % slower -> stop our worker and
# wait until gpu_q32's chain ends, then go on. Status S85_*. Usage: e2_dag.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; ST=$I/logs_console/sp_status.log; X=$I/results/xi; SC=$I/scripts/cmap; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
cd $I
G=${2:-0}; PF="GRAM_LEGSHARE=1 W_XC_LS=1"
b2=$(grep -rh "^TCHg15_B2|" $SC/*.txt | head -1 | cut -d'|' -f5 | sed 's/GRAM_LEGSHARE=1 //')
s3=$(grep -rh "^TCHg15_S3|" $SC/*.txt | head -1 | cut -d'|' -f5 | sed 's/GRAM_LEGSHARE=1 //')
db=$(grep -rh "^TCHg15_D720b|" $SC/*.txt | head -1 | cut -d'|' -f5 | sed 's/GRAM_LEGSHARE=1 //')
da=$(grep -rh "^TCHg15_D720a|" $SC/*.txt | head -1 | cut -d'|' -f5 | sed 's/GRAM_LEGSHARE=1 //')
P="W_ONSET=250 W_DUMP_PRE=250 W_DUMP_POST=250"; MIX="mix:0.30,0.25,0.25,0.10,0.10"; LEG="grp:0+4+8+12;1+5+9+13;2+6+10+14;3+7+11+15"
[ "${1:-}" = run ] || { echo "dry: b2 ${#b2} s3 ${#s3} db ${#db} da ${#da} chars"; exit 0; }
[ -n "$b2" ] && [ -n "$s3" ] && [ -n "$db" ] && [ -n "$da" ] || { echo "S85_FAILED missing TCHg15 eval args" >> $ST; exit 1; }
rates() {   # "<run>:<it>" for every running training of ours (gram runs/_console and moe console logs)
  for r in $(ps -u robotic_dog -o args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "max_iterations 0" | sed 's/.*--run_name \([^ ]*\).*/\1/' | sort -u); do
    L=runs/_console/$r.log; [ -f $L ] || L=/data3/robotic_dog/lyy_ws/moe_ws/console/$r.log
    echo -n "$r:$(grep -a 'Learning iteration' $L | tail -1 | grep -o '[0-9]*/' | tr -d /) "; done; }
slow() {   # slow <before-start> <before-end> <during-start> <during-end> <secs> -> max relative slowdown over common runs
  $PY - "$@" <<'EOF'
import sys
p = lambda s: dict((x.split(":")[0], int(x.split(":")[1])) for x in s.split() if x.split(":")[1])
b0, b1, d0, d1 = map(p, sys.argv[1:5]); worst = 0.0; out = []
for k in b0:
    if k in b1 and k in d0 and k in d1 and b1[k] > b0[k] and d1[k] > d0[k]:
        rb = (b1[k] - b0[k]); rd = (d1[k] - d0[k]); s = 1 - rd / rb; worst = max(worst, s); out.append(f"{k} {rb}->{rd} it/10min ({s:+.3f})")
print(f"{worst:.3f} | " + "; ".join(out))
EOF
}
stage() {   # $1 = job file; one worker on GPU $G; wait until every job has a json or failed twice
  ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $G e2w$G $1" || setsid nohup bash $SC/ca_worker.sh $G e2w$G $1 > /dev/null 2>&1 < /dev/null &
  while true; do
    left=0
    while IFS='|' read -r id _; do
      [ -z "$id" ] && continue
      [ -f $I/results/ca/$id.json ] || [ "$(cat $I/results/ca/.fail/$id 2>/dev/null || echo 0)" -ge 2 ] || left=$((left + 1))
    done < $1
    [ $left = 0 ] && break; sleep 60
  done
  while ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh $G e2w$G $1"; do sleep 10; done
}
dumps() {   # $1 = tag, $2 = classifier (empty = true info, mode full)
  for r in mix21 mix22 leg; do
    dm=$MIX; sd=21; [ $r = mix22 ] && sd=22; [ $r = leg ] && dm=$LEG
    if [ -z "$2" ]; then echo "XI_TG$1_$r|ca|TCHg15|4096|$PF W_DMASK=$dm W_MASK_SEED=$sd $P W_DUMP=$X/XI_TG$1_$r.npz||full"
    else echo "XI_TG$1_$r|ca|TCHg15|4096|$PF W_DMASK=$dm W_MASK_SEED=$sd $P W_DUMP=$X/XI_TG$1_$r.npz W_XC_CLF=$2||xc"; fi
  done
}
evals() {   # $1 = round tag, $2 = classifier, $3 = all (also S3 / D720)
  echo "TGX$1_B2|ca|TCHg15|4096|$PF $b2 W_XC_CLF=$2||xc"
  [ -n "${3:-}" ] && { echo "TGX$1_S3|ca|TCHg15|4096|$PF $s3 W_XC_CLF=$2||xc"; echo "TGX$1_D720b|ca|TCHg15|4096|$PF $db W_XC_CLF=$2||xc"
                       echo "TGX$1_D720a|ca|TCHg15|4096|$PF $da W_XC_CLF=$2||xc"; }
}
train() {   # $1 = tag, $2 = comma list of dumps
  [ -f $X/xi_clf_H16_$1.pt ] && return
  ( cd $X && CUDA_VISIBLE_DEVICES=$G PYTHONNOUSERSITE=1 XI_ITERS=20000 XI_T0=16 XI_TRAIN=$2 XI_TEST2=none XI_TAG=_$1 \
      $PY -u $SC/ca_xi.py . 16 > ca_xi_$1.md 2> ca_xi_$1.err )
  echo "S85_TRAINED $1 $(date +%m-%d_%H:%M) $(ls -la $X/xi_clf_H16_$1.pt 2>&1 | cut -c1-80)" >> $ST
}
D0=XI_TGf_mix21,XI_TGf_mix22,XI_TGf_leg
d() { echo XI_TGd$1_mix21,XI_TGd$1_mix22,XI_TGd$1_leg; }
echo "S85_START $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) started e2_dag.sh (§7.47 E2, evals + classifier training only, GPU$G)" >> $PL
# load guard
B0=$(rates); sleep 600; B1=$(rates)
J=$SC/ca_jobs_e2_1.txt; dumps f "" > $J
setsid nohup bash $SC/ca_worker.sh $G e2w$G $J > /dev/null 2>&1 < /dev/null &
sleep 60; D0r=$(rates); sleep 600; D1r=$(rates)
SL=$(slow "$B0" "$B1" "$D0r" "$D1r"); echo "S85_LOAD worst slowdown $SL $(date +%m-%d_%H:%M)" >> $ST
if [ "$($PY -c "print(int(float('${SL%% *}') > 0.10))")" = 1 ]; then
  for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep "ca_worker.sh $G e2w$G " | awk '{print $1}'); do
    kill $p && echo "$(date -Is) stopped our e2 worker pid $p (trainings slowed > 10 %: $SL)" >> $PL; done
  echo "S85_WAIT trainings slowed > 10 %, waiting for gpu_q32 chain $(date +%m-%d_%H:%M)" >> $ST
  while ps -u robotic_dog -o args= | grep -v grep | grep -q "gpu_q32.sh run"; do sleep 300; done
  sleep 120
fi
stage $J
train tgF $D0
J=$SC/ca_jobs_e2_2.txt; { evals F $X/xi_clf_H16_tgF.pt; dumps d1 $X/xi_clf_H16_tgF.pt; } > $J; stage $J
train tgd1 $D0,$(d 1)
J=$SC/ca_jobs_e2_3.txt; { evals 1 $X/xi_clf_H16_tgd1.pt; dumps d2 $X/xi_clf_H16_tgd1.pt; } > $J; stage $J
train tgd2 $D0,$(d 1),$(d 2)
J=$SC/ca_jobs_e2_4.txt; { evals 2 $X/xi_clf_H16_tgd2.pt; dumps d3 $X/xi_clf_H16_tgd2.pt; } > $J; stage $J
train tgd3 $D0,$(d 1),$(d 2),$(d 3)
J=$SC/ca_jobs_e2_5.txt; evals 3 $X/xi_clf_H16_tgd3.pt all > $J; stage $J
echo "S85_ALL_DONE $(date +%m-%d_%H:%M)" >> $ST
