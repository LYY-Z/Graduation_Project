#!/bin/bash
# 12-11 §7.47 item 1 (coordinator): MoE-FT budget. Continue moeft_moe100_s1 from its final checkpoint model_9999.pt to the
# authors' 20000 iterations (published agent.yaml max_iterations 20000; rsl_rl_ppo_cfg.py:75), identical settings:
# MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4 GRAM_HEAD_PEN=1 (our leg scale), 4096 envs, seed 1.
# Resume = runner.load (v5 checkpoint -> actor, critic incl. std, Adam state, lr from the optimizer, iteration 9999);
# learn(10001) runs it 9999..19999 -> saves model_10000/12500/15000/17500 (MOEFT_SAVE_EVERY=2500) and model_19999.
# Evals (moe_eval parity, mode moe): model_15000 -> B2 + D720b + D720a (export first); end -> six evals of exported/policy.pt.
# Keys MOE150_<spec>, MOE200_<spec>. GPU fixed by argument (slot plan). Status lines S78_*. Usage: gpu_q28.sh run <gpu>
I=/data3/robotic_dog/lyy_ws/gram_innov; W=/data3/robotic_dog/lyy_ws/moe_ws; ST=$I/logs_console/sp_status.log
PL=logs_console/PAUSED_FOR_USER.txt; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
cd $I
alive() { ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name $1 "; }
ours_ps() { local n=0; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "python -u (-m source.train|\S*train_moe_ft.py) --run_name" | grep -v "timeout" | grep -v "max_iterations 0" | awk '{print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -q "^CUDA_VISIBLE_DEVICES=$1$" && n=$((n+1)); done; echo $n; }
sigint() { for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -E "train_moe_ft.py --run_name $1 " | grep -v timeout | awk '{print $1}'); do
    kill -INT $p && echo "$(date -Is) SIGINT $1 python pid $p ($2; cmdline+owner checked by ps -u)" >> $PL; done; }
memfree() { nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | sort -t, -k2 -n | head -1 | cut -d, -f1; }
PAR="MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8 MOEFT_LINVEL=1 MOEFT_NUM_EXPERTS=4"
SRC=$(ls -d $W/logs/moe_ft_go2w/*_moeft_moe100_s1 | tail -1); CK=$SRC/model_9999.pt
T=moeft_moe100c_s1; L=$W/console/$T.log
spec() { case $1 in D720b) echo "W_DMASK=grp:8+12;9+13;10+14;11+15 W_ONSET=250 W_MASK_SEED=11";; D720a) echo "W_DMASK=grp:4+8;5+9;6+10;7+11 W_ONSET=250 W_MASK_SEED=11";;
  *) grep -h "^${1}_PP|" $I/scripts/cmap/*.txt | head -1 | cut -d'|' -f5;; esac; }
moev() {   # moev <policy.pt> <out id> <spec>  (identical to gpu_q27.sh moev)
  local g=$(memfree) RUN=$(ls $I/runs/unitree_go2w_custom | grep "_go2w_pp_s1$" | tail -1) KD=$W/cache/kit/moe_eval_$2
  [ -f $I/results/ca/$2.json ] && { echo "S78_EVAL_SKIP $2 exists" >> $ST; return; }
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
  if [ -f $I/results/ca/$2.json ]; then echo "S78_EVAL_OK $2 gpu$g $(grep -a -c '12-10 parity: experts 4, linvel True, action clip 3.0, EMA 0.8' $I/logs_console/ca/$2.log) parity-line $(date +%m-%d_%H:%M)" >> $ST
  else echo "S78_EVAL_FAILED $2 gpu$g tb=$(grep -a -c Traceback $I/logs_console/ca/$2.log) $(date +%m-%d_%H:%M)" >> $ST; fi; }
expo() {   # expo <ckpt path> <tag>: TorchScript export (no training), prints the policy path
  local g=$(memfree)
  ( export $PAR MOEFT_LOGROOT=$W/logs/moe_export; bash $W/moe_ft/run_moe_ft.sh $g $2 1 --num_envs 64 --max_iterations 0 --load_run $1 >> $ST )
  sleep 20; while alive $2; do sleep 15; done
  ls -d $W/logs/moe_export/*_$2/exported/policy.pt 2>/dev/null | tail -1; }
G=${2:-}
[ "${1:-}" = run ] && [ -n "$G" ] || { echo "dry: SRC=$SRC CK=$(ls -la $CK) cnt0=$(ours_ps 0) cnt1=$(ours_ps 1)"; for s in B2 D720b D720a S3 S3t0 B2t0; do echo "$s: $(spec $s | cut -c1-80)"; done; exit 0; }
stop1() { echo "S78_STOPPED $T: $1 $(date +%m-%d_%H:%M)" >> $ST; echo "$(date -Is) gpu_q28 $T stopped: $1 (no retry)" >> $PL; exit 1; }
alive $T && stop1 "$T already running"
[ -f $CK ] || stop1 "no $CK"
[ "$(ours_ps $G)" -le 1 ] || stop1 "GPU$G already has 2 of our trainings"
( export $PAR GRAM_HEAD_PEN=1 MOEFT_SAVE_EVERY=2500 MOEFT_GUARD_LOG=$W/console/${T}_guard.log; bash $W/moe_ft/run_moe_ft.sh $G $T 20 --num_envs 4096 --max_iterations 10001 --load_run $CK >> $ST )
echo "$(date -Is) started $T (§7.47 item 1: MOE100 continued from $CK to it 19999; $PAR GRAM_HEAD_PEN=1, GPU$G)" >> $PL; echo "S78_TRAIN_START $T gpu$G $(date +%m-%d_%H:%M)" >> $ST
sleep 60; [ "$(ours_ps $G)" -ge 3 ] && { sigint $T "GPU$G had 3 of our trainings"; stop1 "3 trainings on GPU$G"; }
sleep 240
rs=$(grep -a -c "rsl_rl from .*moe_ws/pylib" $L); ad=$(grep -a -c "\[MOEFT\] adapter" $L); tb=$(grep -a -c Traceback $L); hp=$(grep -a -c "\[HEADPEN\]" $L)
cl=$(grep -a -c "author action pipeline: MOEFT_ACT_CLIP=3.0 MOEFT_ACT_EMA=0.8" $L); lv=$(grep -a -c "(+linvel True)" $L); rz=$(grep -a -c "\[MOEFT\] resume from $CK" $L)
lsc=$(grep -a -c "MOEFT_LEG_SCALE" $L); ne=$(grep -h "num_experts:" $W/logs/moe_ft_go2w/*_$T/params/agent.yaml 2>/dev/null | head -1 | tr -d " ")
v3=$(grep -a -c "RSL-RL v3 checkpoint" $L); it1=$(grep -a -o "Learning iteration [0-9]*/[0-9]*" $L | head -1)
echo "S78_CHECK $T resume $rz v3warn $v3 first '$it1' rsl551 $rs adapter $ad pipeline $cl linvel $lv headpen $hp legscale-lines $lsc tb $tb $ne | $(grep -a 'joint_pos scale per joint' $L | head -1 | cut -c1-120) | $(grep -a 'Learning iteration' $L | tail -1 | tr -s ' ') $(date +%m-%d_%H:%M)" >> $ST
if [ "$rz" = 0 ] || [ "$v3" != 0 ] || [ "$it1" != "Learning iteration 9999/20000" ] || [ "$rs" = 0 ] || [ "$ad" = 0 ] || [ "$cl" = 0 ] || [ "$lv" = 0 ] || [ "$hp" = 0 ] || [ "$lsc" != 0 ] || [ "$tb" != 0 ] || [ "$ne" != "num_experts:4" ]; then
  sigint $T "§7.47 item 1 start check failed"; stop1 "start check failed"; fi
d=$(ls -d $W/logs/moe_ft_go2w/*_$T | tail -1)
until [ -f $d/model_15000.pt ] || ! alive $T; do sleep 300; done
if [ -f $d/model_15000.pt ]; then sleep 30; pp=$(expo $d/model_15000.pt moeft_moe100c_x15000)
  echo "S78_EXPORT model_15000 -> ${pp:-FAILED} $(date +%m-%d_%H:%M)" >> $ST
  [ -n "$pp" ] && for s in B2 D720b D720a; do moev $pp MOE150_$s $s; done; fi
while alive $T; do sleep 300; done; sleep 30
echo "S78_TRAINED $T $(ls $d | grep '^model_' | sort -t_ -k2 -n | tail -1) tb=$(grep -a -c Traceback $L) export $(ls $d/exported/policy.pt 2>/dev/null) $(date +%m-%d_%H:%M)" >> $ST
[ -f $d/exported/policy.pt ] || stop1 "no exported policy at the end"
for s in B2 D720b D720a S3 S3t0 B2t0; do moev $d/exported/policy.pt MOE200_$s $s; done
echo "S78_END $(date +%m-%d_%H:%M)" >> $ST
