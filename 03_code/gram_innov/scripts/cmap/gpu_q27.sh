#!/bin/bash
# 12-10 ~23:35 coordinator: GO MOE100 on F (S7.43 (iv); F missed the pre-written gate on tracking only, decision recorded).
# MOE100 = F + head penalty: MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4 GRAM_HEAD_PEN=1 (our leg scale),
# 4096 envs, seed 1, 10000 it, save every 2500. Priority 93: X2's slot (MMLc already running). Evals with moe_eval.py
# (parity switches, mode moe = true health): at model_2500 / model_5000 B2 + D720b + D720a (TorchScript export first:
# train_moe_ft.py --load_run <ckpt> --max_iterations 0, 64 envs); at the end the run's own export, six evals
# (B2, S3, S3t0, B2t0, D720b, D720a). Outputs results/ca/MOE100_<ck>_<spec>. Status S77_*.
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log; Q=$I/tmp/q13
PL=logs_console/PAUSED_FOR_USER.txt; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
cd $I; mkdir -p $Q
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_gpu() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -E -q "lyy_ws.*(source.train|train_moe_ft)" && echo x; done | wc -l; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
cnt() { local a=$(ours_ps $1) b=$(ours_gpu $1); echo $(( a > b ? a : b )); }
prio_ok() { local me=$1 w b; for w in $Q/*.wait; do [ -e "$w" ] || continue; b=$(basename $w .wait)
    [ "${b%%_*}" -lt "$me" ] && [ ! -e $Q/$b.started ] && return 1; done; return 0; }
onx() { nvidia-smi --query-compute-apps=pid --format=csv,noheader -i $1 | while read -r p; do
      tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -q -- "--run_name $2 " && echo x; done | wc -l; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "train_moe_ft.py --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
memfree() { nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | sort -t, -k2 -n | head -1 | cut -d, -f1; }
PAR="MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4"
T=moeft_moe100_s1; L=$W/console/$T.log; M=$Q/93_MOE100
spec() { case $1 in D720b) echo "W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11";; D720a) echo "W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11";;
  *) grep -h "^${1}_PP|" $I/scripts/cmap/*.txt | head -1 | cut -d'|' -f5;; esac; }
moev() {   # moev <policy.pt> <out id> <spec>: one moe_eval run (mode moe, 4096 envs), waits until a GPU has memory
  local g=$(memfree) RUN=$(ls $I/runs/unitree_go2w_custom | grep "_go2w_pp_s1$" | tail -1) KD=$W/cache/kit/moe_eval_$2
  mkdir -p $KD $I/logs_console/ca
  ( export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$W/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$W/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$g
    unset PYTHONHOME; export PYTHONPATH=$I/code/gram_w
    for e in $(spec $3) $PAR; do export "$e"; done
    export W_OUT=$I/results/ca/$2 W_MODES=moe W_MOE_JIT=$1
    cd $I/code/gram_w
    timeout --signal=INT --kill-after=60 100m $PY -u $W/moe_ft/moe_eval.py --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl \
      --id_context default --load_run "$RUN" --checkpoint model_9999.pt --run_name moe_eval --logger tensorboard --device cuda:0 --headless --seed 1 \
      --num_envs 4096 --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" ) > $I/logs_console/ca/$2.log 2>&1 < /dev/null
  if [ -f $I/results/ca/$2.json ]; then echo "S77_EVAL_OK $2 gpu$g $(grep -a -c '12-10 parity: experts 4, linvel True, action clip 3.0, EMA 0.8' $I/logs_console/ca/$2.log) parity-line $(date +%m-%d_%H:%M)" >> $ST
  else echo "S77_EVAL_FAILED $2 gpu$g tb=$(grep -a -c Traceback $I/logs_console/ca/$2.log) $(date +%m-%d_%H:%M)" >> $ST; fi; }
expo() {   # expo <ckpt path> <tag>: TorchScript export of a checkpoint (no training), prints the policy path
  local g=$(memfree)
  ( export $PAR MOEFT_LOGROOT=$W/logs/moe_export; bash $W/moe_ft/run_moe_ft.sh $g $2 1 --num_envs 64 --max_iterations 0 --load_run $1 >> $ST )
  sleep 20; while alive $2; do sleep 15; done
  ls -d $W/logs/moe_export/*_$2/exported/policy.pt 2>/dev/null | tail -1; }
[ "${1:-}" = run ] || { echo "T=$T env=$PAR GRAM_HEAD_PEN=1 cnt0=$(cnt 0) cnt1=$(cnt 1) prio_ok93=$(prio_ok 93 && echo y || echo n) memfree gpu $(memfree)"; for s in B2 D720b D720a S3 S3t0 B2t0; do echo "$s: $(spec $s | cut -c1-80)"; done; exit 0; }
stop1() { echo "S77_STOPPED MOE100: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q27 MOE100 stopped: $1 (no retry)" >> $PL; touch $M.started; exit 1; }
alive $T && stop1 "$T already running"
touch $M.wait; echo "S77_Q27_START 93 MOE100 on F (coordinator override of the F gate) $(date +%m-%d_%H:%M)" >> $ST
G=
while [ -z "$G" ]; do
  if prio_ok 93; then for g in 1 0; do
    LK=$I/tmp/g${g}_launch.lock
    if mkdir $LK 2> /dev/null; then
      if [ "$(cnt $g)" -le 1 ] && prio_ok 93; then
        ( export $PAR GRAM_HEAD_PEN=1 MOEFT_SAVE_EVERY=2500 MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $g $T 20 --num_envs 4096 --max_iterations 10000 >> $ST )
        t0=$(date +%s); until [ "$(onx $g $T)" -ge 1 ] || [ $(( $(date +%s) - t0 )) -gt 240 ]; do sleep 5; done; rmdir $LK; G=$g; break
      fi
      rmdir $LK; fi
  done; fi
  [ -z "$G" ] && sleep 30
done
touch $M.started
echo "$(date -Is) started $T (S7.43 MOE100 on F, coordinator override; $PAR GRAM_HEAD_PEN=1, 10000 it, GPU$G)" >> $PL; echo "S77_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 60; [ "$(cnt $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 180
rs=$(grep -a -c "rsl_rl from .*moe_ws/pylib" $L); ad=$(grep -a -c "\[MOEFT\] adapter" $L); tb=$(grep -a -c Traceback $L); hp=$(grep -a -c "\[HEADPEN\]" $L)
cl=$(grep -a -c "author action pipeline: MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8" $L); lv=$(grep -a -c "(+linvel True)" $L)
lsc=$(grep -a -c "MOEFT_LEG_SCALE" $L); ne=$(grep -h "num_experts:" $W/logs/moe_ft_go2w/*_$T/params/agent.yaml 2>/dev/null | head -1 | tr -d " ")
echo "S77_CHECK $T rsl551 $rs adapter $ad pipeline $cl linvel $lv headpen $hp legscale-lines $lsc tb $tb $ne | $(grep -a 'joint_pos scale per joint' $L | head -1 | cut -c1-120) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$rs" = 0 ] || [ "$ad" = 0 ] || [ "$cl" = 0 ] || [ "$lv" = 0 ] || [ "$hp" = 0 ] || [ "$lsc" != 0 ] || [ "$tb" != 0 ] || [ "$ne" != "num_experts:4" ]; then
  sigint $T "S7.43 MOE100 start check failed"; stop1 "start check failed"; fi
d=$(ls -d $W/logs/moe_ft_go2w/*_$T | tail -1)
for ck in 2500 5000; do
  until [ -f $d/model_$ck.pt ] || ! alive $T; do sleep 120; done
  [ -f $d/model_$ck.pt ] || break
  sleep 30; pp=$(expo $d/model_$ck.pt moeft_moe100_x$ck)
  echo "S77_EXPORT model_$ck -> ${pp:-FAILED} $(date +%m-%d_%H:%M)" >> $ST
  [ -n "$pp" ] && for s in B2 D720b D720a; do moev $pp MOE100_${ck}_$s $s; done
done
while alive $T; do sleep 120; done; sleep 30
echo "S77_TRAINED $T $(ls $d | grep '^model_' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) export $(ls $d/exported/policy.pt 2>/dev/null) $(date +%m-%d_%H:%M)" >> $ST
[ -f $d/exported/policy.pt ] || stop1 "no exported policy at the end"
for s in B2 D720b D720a S3 S3t0 B2t0; do moev $d/exported/policy.pt MOE100_final_$s $s; done
echo "S77_END $(date +%m-%d_%H:%M)" >> $ST
