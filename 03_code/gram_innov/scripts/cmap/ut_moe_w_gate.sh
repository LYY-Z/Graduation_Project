#!/bin/bash
# 12-13 S7.70 v2: test of the park / restore steps of moe_w_gate.sh on a COPY of ca_jobs_d1c.txt (real queue untouched).
# Builds a test script from moe_w_gate.sh with Q / PK / QS / PL pointed into a scratch dir, waits removed, MoE runs removed.
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws/moe_ft/w1213/gate_ut; rm -rf $W; mkdir -p $W/tmp
cd $I
cp scripts/cmap/ca_jobs_d1c.txt $W/q.txt; md0=$(md5sum < $W/q.txt)
sed -e "s#^cd \$I; PL=.*#cd $I; PL=$W/pl.txt; QS=$W/qs.txt; Q=$W/q.txt; PK=$W/tmp/parked.txt#" \
    -e '/^until grep/d' -e '/^while true; do$/,/^done$/d' -e '/^log "G18 condition/d' -e '/^log "19-B eval/d' \
    -e '/^bash scripts\/cmap\/moe_w_run.sh/d' -e 's#^( unset PYTHONPATH.*moe_b2_chk.*#(exit 1)#' -e '/^  ( unset PYTHONPATH/d' \
    scripts/cmap/moe_w_gate.sh > $W/gate_t.sh
grep -n "moe_w_run\|until grep\|q.txt" $W/gate_t.sh | cut -c1-120
bash $W/gate_t.sh; echo "test gate exit $?"
cat $W/pl.txt | cut -c1-160
n_bln_pend=$(grep "^BLN_" scripts/cmap/ca_jobs_d1c.txt | cut -d'|' -f1 | while read id; do [ -f results/ca/$id.json ] || [ -d results/ca/.lock/$id ] || echo $id; done | wc -l)
echo "pending BLN in real queue (expected parked) $n_bln_pend | parked $(grep -c . $W/tmp/parked.txt.restored)"
echo "after restore: same line set as original: $(diff <(sort scripts/cmap/ca_jobs_d1c.txt) <(sort $W/q.txt) > /dev/null && echo yes || echo no) | real queue md5 unchanged: $([ "$(md5sum < scripts/cmap/ca_jobs_d1c.txt)" = "$md0" ] && echo yes || echo 'changed by others meanwhile')"
