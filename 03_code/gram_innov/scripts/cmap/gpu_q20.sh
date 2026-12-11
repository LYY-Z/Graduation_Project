#!/bin/bash
# 12-10 ~20:40 coordinator, S7.43 step 1: MoE-FT port, two 300-it runs side by side (priority 69: after X1/X2, before PLR).
#   A = the port exactly as moeft2_s1 (run_moe_ft.sh: kdead, no head penalty, authors' agent.yaml, adapter guard on)
#   B = A + MOEFT_ACT_CLIP=3.0 (the authors' env clamps the policy action to +-3 before use: fault_locomotion_env.py
#       _pre_physics_step, desired_clip_actions = 3.0 in go2_env_cfg.py and the released policy's env.yaml; our port missed it)
# 4096 envs, seed 1, 300 it, MOEFT_SAVE_EVERY=100. Launch lock held until the process shows on the GPU (nvidia-smi), because the
# other launchers' ps count only sees source.train. 240 s after launch the log must show the rsl_rl 5.5.1 path, the adapter line,
# (B) the [MOEFT] MOEFT_ACT_CLIP=3.0 line, and no Traceback, else stop (SIGINT) and report. Readout at the end:
# x742.py 100,200,299 on the run dir -> results/ca/x743_<N>.md. Status S70_*.
# Usage: gpu_q20.sh A|B [run]
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log; Q=$I/tmp/q13
PL=logs_console/PAUSED_FOR_USER.txt; PY=/data3/robotic_dog/lyy_ws/gram_compatibility/envs/lyy_gram_smoke_py311/bin/python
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
N=$1
case $N in
  A) T=moeft_x743a_s1; EXT="MOEFT_SAVE_EVERY=100";;
  B) T=moeft_x743b_s1; EXT="MOEFT_SAVE_EVERY=100 MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LEG_SCALE=0.5 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4";;   # 21:55 published policy: 4 experts (classes 4/5 -> expert 0); 12-10 21:00 full author pipeline; 21:10 + true base lin vel (authors' obs)
  *) echo "usage: gpu_q20.sh A|B [run]"; exit 1;;
esac
[ "${2:-}" = run ] || { echo "$N T=$T env=$EXT cnt0=$(cnt 0) cnt1=$(cnt 1) prio_ok70=$(prio_ok 70 && echo y || echo n)"; exit 0; }
M=$Q/70_MOE$N; L=$W/console/$T.log
stop1() { echo "S70_STOPPED $N: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q20 $N stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
alive $T && stop1 "$T already running"
touch $M.wait; echo "S70_Q20_START 70 MoE-$N $T ($EXT) $(date +%m-%d_%H:%M)" >> $ST
G=
while [ -z "$G" ]; do
  if prio_ok 70; then for g in 0 1; do
    LK=$I/tmp/g${g}_launch.lock
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt $g)" -le 1 ] && prio_ok 70; then
        ( export $EXT MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $g $T 2 --num_envs 4096 --max_iterations 300 >> $ST )
        t0=$(date +%s); until [ "$(onx $g $T)" -ge 1 ] || [ $(( $(date +%s) - t0 )) -gt 240 ]; do sleep 5; done; rmdir $LK; G=$g; break
      fi
      rmdir $LK; fi
  done; fi
  [ -z "$G" ] && sleep 30
done
touch $M.started
echo "$(date -Is) started $T (S7.43 step 1 MoE-$N, $EXT, 300 it, GPU$G)" >> $PL; echo "S70_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 60; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 120
rs=$(grep -a -c "rsl_rl from .*moe_ws/pylib" $L); ad=$(grep -a -c "\[MOEFT\] adapter" $L); tb=$(grep -a -c Traceback $L)
cl=$(grep -a -c "author action pipeline: MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8" $L); lsc=$(grep -a -c "joint_pos scale per joint \[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5\]" $L)
pck=$(grep -a "pipeline check" $L | head -1 | cut -c1-200); [ $N = B ] && { [ "$lsc" = 0 ] || [ -z "$pck" ] || ! grep -a -q "(+linvel True)" $L; } && cl=0
envl=$(grep -a -E "^(GRAM_|MOEFT_)" $L | tr '\n' ' ')
ne=$(grep -h "num_experts:" $W/logs/moe_ft_go2w/*_$T/params/agent.yaml 2>/dev/null | head -1 | tr -d " ")
echo "S70_CHECK $T rsl551 $rs adapter $ad pipeline $cl legscale05 $lsc tb $tb $ne | $pck | $(grep -a 'joint_pos scale per joint' $L | head -1 | cut -c1-160) | env: $envl| $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
ok=1; [ "$rs" = 0 ] && ok=0; [ "$ad" = 0 ] && ok=0; [ "$tb" != 0 ] && ok=0
[ $N = B ] && [ "$cl" = 0 ] && ok=0; [ $N = B ] && [ "$ne" != "num_experts:4" ] && ok=0; [ $N = A ] && [ "$cl" != 0 ] && ok=0
[ $ok = 1 ] || { sigint $T "S7.43 start check failed"; stop1 "start check failed"; }
while alive $T; do sleep 60; done; sleep 20
d=$(ls -d $W/logs/moe_ft_go2w/*_$T | tail -1)
echo "S70_TRAINED $T $(ls $d | grep -c '^model_') ckpts tb=$(grep -a -c Traceback $L) guard_total=$(tail -1 $W/console/${T}_guard.log 2>/dev/null | awk '{print $3}') $(date +%m-%d_%H:%M)" >> $ST
$PY $I/scripts/cmap/x742.py 100,200,299 "$d" > $I/results/ca/x743_$N.md 2>&1
echo "S70_READ $N $(grep '| 299 |' $I/results/ca/x743_$N.md | head -1) $(date +%m-%d_%H:%M)" >> $ST
