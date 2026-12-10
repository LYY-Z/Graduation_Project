#!/bin/bash
# 12-10 S7.41: append the eval-only jobs to the main eval queue (ca_jobs_ppshare.txt, ca_worker pshw1): (1) SWAP pairs on bFL then
# aFL (W_SWAP_CK = policy B's checkpoint; A = the job's model), (2) healthy posture runs (no fault, W_CMDSET=0.8,0,0, 10 s).
# All with W_TRACE (results/ca/trace/SW_* / HP_*). Idempotent (add() skips ids already in the file).
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; J=$SC/ca_jobs_ppshare.txt; RUNS=$I/runs/unitree_go2w_custom; TD=$I/results/ca/trace
cd $I
ck() { local l=$(grep "^$1|" $SC/cm_models.txt | head -1); local tag=$(echo "$l" | cut -d'|' -f2) c=$(echo "$l" | cut -d'|' -f5)
       echo "$RUNS/$(ls $RUNS | grep "_${tag}$" | tail -1)/$c"; }
add() { grep -q "^${1%%|*}|" $J || { echo "$1" >> $J; echo "added ${1%%|*}"; }; }
for k in PHS100 TCHg15 SPCbFL SPCaFL M0 PP PHP100 PAV100 TCHj15 SPK4_15; do p=$(ck $k); [ -f "$p" ] || { echo "MISSING $k $p"; exit 1; }; echo "$k $p"; done
for pr in "bFL 8+12 SPCbFL" "aFL 4+8 SPCaFL"; do set -- $pr; S=$1; G=$2; SP=$3
  for ab in "PHS100 PHS100" "TCHg15 TCHg15" "PHS100 TCHg15" "TCHg15 PHS100" "PHS100 $SP" "$SP PHS100" "TCHg15 $SP"; do set -- $ab
    add "SW_${S}_$1to$2|ca|$1|1024|GRAM_LEGSHARE=1 W_DMASK=grp:$G W_ONSET=250 W_MASK_SEED=11 W_SWAP_CK=$(ck $2) W_TRACE=$TD/SW_${S}_$1to$2.npz||full"
  done
done
for km in "M0 gram -" "PP full -" "PHP100 full -" "PHS100 full GRAM_LEGSHARE=1" "PAV100 full GRAM_MIRROR_AVG=1" "TCHj15 full GRAM_LEGSHARE=1" \
          "TCHg15 full GRAM_LEGSHARE=1" "SPK4_15 full GRAM_LEGSHARE=1" "SPCbFL full GRAM_LEGSHARE=1"; do set -- $km
  pf=""; [ "$3" != - ] && pf="$3 "
  add "HP_$1|ca|$1|1024|${pf}W_CMDSET=0.8,0.0,0.0 W_EPLEN=10 W_MASK_SEED=11 W_TRACE=$TD/HP_$1.npz||$2"
done
