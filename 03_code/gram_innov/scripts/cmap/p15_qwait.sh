#!/bin/bash
# 12-12 P1-5 (§7.54): put the P1-5 eval lines (p1b_jobs.py p15; W cell, dep, 'rep;mirror' x 1000, MIRPAIR) at the top of the D1 job
# file: the base (BBASEX) on the 8 drawn reps at once; S1-S3 on their own rep, T8 / TG on all 8 as each is registered in cm_models.
# The D1 eval workers claim them after P1HOLD is gone (G1 first). Checks every 2 min; ends when all 6 models are in.
# Usage: bash p15_qwait.sh <jobs_file>
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; J=$1; PL=logs_console/PAUSED_FOR_USER.txt
PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
T8=$($PY -c "import json;print(','.join(json.load(open('results/p0/p1_5_draw.json'))['T8']))")
S1=$(echo $T8 | cut -d, -f1); S2=$(echo $T8 | cut -d, -f2); S3=$(echo $T8 | cut -d, -f3)
declare -A R=([BBASEX]=$T8 [P15S1]=$S1 [P15S2]=$S2 [P15S3]=$S3 [P15T8]=$T8 [P15TG]=$T8)
declare -A C=([BBASEX]=model_14497.pt [P15S1]=model_15996.pt [P15S2]=model_15996.pt [P15S3]=model_15996.pt [P15T8]=model_15996.pt [P15TG]=model_15996.pt)
done_=""
for i in $(seq 1 360); do
  for k in BBASEX P15S1 P15S2 P15S3 P15T8 P15TG; do
    case " $done_ " in *" $k "*) continue;; esac
    grep -q "^$k|.*|${C[$k]}$" scripts/cmap/cm_models.txt || continue
    $PY scripts/cmap/p1b_jobs.py p15 $k ${C[$k]} ${R[$k]} > tmp/p15q_$k.txt
    grep -v -F -f <(cut -d'|' -f1 tmp/p15q_$k.txt | sed 's/$/|/') $J > tmp/p15q_rest.txt
    cat tmp/p15q_$k.txt tmp/p15q_rest.txt > tmp/p15q_new.txt; mv tmp/p15q_new.txt $J
    echo "$(date -Is) P1-5 queued $(wc -l < tmp/p15q_$k.txt) eval lines of $k at the top of $J" >> $PL
    done_="$done_ $k"
  done
  [ $(echo $done_ | wc -w) -ge 6 ] && break
  sleep 120
done
echo "$(date -Is) p15_qwait.sh ended (queued:$done_)" >> $PL
