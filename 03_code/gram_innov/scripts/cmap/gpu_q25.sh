#!/bin/bash
# 12-10 ~21:45 coordinator: MOE100 in the slot MoE B frees, only if B passes its it-299 gate (S7.43 (iii)):
#   B ep len >= 815 and track lin >= 0.279 and both above A (moeft2_s1: 711 / 0.226), read from results/ca/x743_B.md.
# MOE100 = B's switches (author action pipeline, linvel, 4 experts) + GRAM_HEAD_PEN=1 (standard env: kdead + head penalty),
# 4096 envs, seed 1, 10000 it from scratch, save every 2500. Priority 71 (right after MoE B 70): the .wait marker is set at
# once so no lower-priority launcher takes B's slot while the gate is read. Gate fail -> marker released, nothing started.
# Evals (six, moe_eval.py) are queued separately once moe_eval.py parity (4 experts, clamp, EMA, scale, clamped last action,
# linvel) is unit-checked. 240 s check: rsl 5.5.1 path, adapter, pipeline, 4 experts, [HEADPEN], no Traceback. Status S75_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log; Q=$I/tmp/q13
PL=logs_console/PAUSED_FOR_USER.txt
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
prio_ok() { local me=$1 w b; for w in $Q/*.wait; do [ -e "$w" ] || continue; b=$(basename $w .wait)
    [ "${b%%_*}" -lt "$me" ] && [ ! -e $Q/$b.started ] && return 1; done; return 0; }
onx() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q -- "--run_name $2 " && echo x; done | wc -l; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "train_moe_ft.py --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
T=moeft_moe100_s1; L=$W/console/$T.log; M=$Q/71_MOE100; R=$I/results/ca/x743_B.md
EXT="MOEFT_SAVE_EVERY=2500 MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LEG_SCALE=0.5 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4 GRAM_HEAD_PEN=1"
[ "${1:-}" = run ] || { echo "T=$T env=$EXT cnt0=$(cnt 0) cnt1=$(cnt 1) gate file $(ls $R 2>/dev/null)"; exit 0; }
stop1() { echo "S75_STOPPED MOE100: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q25 MOE100 stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
alive $T && stop1 "$T already running"
touch $M.wait; echo "S75_Q25_START 71 MOE100 waiting for MoE B's it-299 gate $(date +%m-%d_%H:%M)" >> $ST
until grep -q "| 299 |" $R 2>/dev/null || grep -a -q "S70_STOPPED B" $ST; do sleep 30; done; sleep 5
row=$(grep "| 299 |" $R | head -1); el=$(echo "$row" | awk -F'|' '{gsub(/[ ~]/,"",$4); print $4}'); tl=$(echo "$row" | awk -F'|' '{gsub(/[ ~]/,"",$5); print $5}')
pass=$(awk -v e="${el:-0}" -v t="${tl:-0}" 'BEGIN{print (e >= 815 && t >= 0.279 && e > 711 && t > 0.226) ? 1 : 0}')
echo "S75_GATE MoE B it 299: ep len ${el:-none} track lin ${tl:-none} (need >= 815 / >= 0.279, above 711 / 0.226) -> pass $pass $(date +%m-%d_%H:%M)" >> $ST
[ "$pass" = 1 ] || stop1 "MoE B gate not passed (ep len ${el:-none}, track lin ${tl:-none}); slot left to the queue"
G=
while [ -z "$G" ]; do
  if prio_ok 71; then for g in 0 1; do
    LK=$I/tmp/g${g}_launch.lock
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt $g)" -le 1 ] && prio_ok 71; then
        ( export $EXT MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $g $T 20 --num_envs 4096 --max_iterations 10000 >> $ST )
        t0=$(date +%s); until [ "$(onx $g $T)" -ge 1 ] || [ $(( $(date +%s) - t0 )) -gt 240 ]; do sleep 5; done; rmdir $LK; G=$g; break
      fi
      rmdir $LK; fi
  done; fi
  [ -z "$G" ] && sleep 30
done
touch $M.started
echo "$(date -Is) started $T (S7.43 MOE100, $EXT, 10000 it, GPU$G)" >> $PL; echo "S75_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 60; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 180
rs=$(grep -a -c "rsl_rl from .*moe_ws/pylib" $L); ad=$(grep -a -c "\[MOEFT\] adapter" $L); tb=$(grep -a -c Traceback $L); hp=$(grep -a -c "\[HEADPEN\]" $L)
cl=$(grep -a -c "author action pipeline: MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8" $L); lsc=$(grep -a -c "joint_pos scale per joint \[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5\]" $L)
lv=$(grep -a -c "(+linvel True)" $L); ne=$(grep -h "num_experts:" $W/logs/moe_ft_go2w/*_$T/params/agent.yaml 2>/dev/null | head -1 | tr -d " ")
echo "S75_CHECK $T rsl551 $rs adapter $ad pipeline $cl legscale05 $lsc linvel $lv headpen $hp tb $tb $ne | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$rs" = 0 ] || [ "$ad" = 0 ] || [ "$cl" = 0 ] || [ "$lsc" = 0 ] || [ "$lv" = 0 ] || [ "$hp" = 0 ] || [ "$tb" != 0 ] || [ "$ne" != "num_experts:4" ]; then
  sigint $T "S7.43 MOE100 start check failed"; stop1 "start check failed"; fi
while alive $T; do sleep 120; done; sleep 30
d=$(ls -d $W/logs/moe_ft_go2w/*_$T | tail -1)
echo "S75_TRAINED $T $(ls $d | grep '^model_' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) $(date +%m-%d_%H:%M)" >> $ST
