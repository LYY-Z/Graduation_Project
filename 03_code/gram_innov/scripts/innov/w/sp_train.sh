#!/bin/bash
# 12-07 step 4: specialist policies (feasibility upper bounds). One fixed dead-motor configuration per policy, dead from t=0 in every env
# (--motor_fault_indices with ONE option), plain PPO (alg domain_rand = M3's algorithm), warm-started from M3 (go2w_dr_fault_s1,
# model_9999.pt), 1500 more iterations, 4096 envs. Configuration is constant, so no privileged input is needed.
# Slots: at most 2 per GPU; GPU0 only after the K1 s3r training has ended; a slot starts only if the GPU's memory is < 80 %.
# Resumable: a specialist with a finished run (final model file) or a running process is skipped. Status: logs_console/sp_status.log
# Stop: touch results/ca/STOP_SP (running trainings are not touched).
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
ST=$I/logs_console/sp_status.log; RUNS=$I/runs/unitree_go2w_custom; M3RUN=2026-12-04_18-04-40_go2w_dr_fault_s1; NIT=1500
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8
unset PYTHONPATH PYTHONHOME
SPECS="a:4,8 b:8,12 c:8,11 d:4,5 e:0,4,8,12 f:4,8,11 g:3,4,6,11"
echo "sp_train start $(date -Is)" >> $ST
running() { ps -u robotic_dog -o args= | grep -v grep | grep -c -- "--run_name go2w_sp_$1 "; }
on_gpu() { local c=0 p; for p in $(ps -u robotic_dog -o pid=,args= | grep -v grep | grep -- "-m source.train --run_name go2w_sp_" | grep -v " timeout " | awk '{print $1}'); do
  tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "CUDA_VISIBLE_DEVICES=$1" && c=$((c + 1)); done; echo $c; }
done_() { ls $RUNS/*_go2w_sp_$1/model_*.pt 2>/dev/null | sed 's/.*model_//;s/.pt//' | sort -n | tail -1 | awk -v t=$((9999 + NIT - 1)) 'END{exit !(NR > 0 && $1 >= t)}'; }
memok() { read u t < <(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits -i $1 | tr -d ','); [ $((100 * u / t)) -lt 80 ]; }
while true; do
  [ -f $I/results/ca/STOP_SP ] && { echo "STOP_SP seen $(date -Is)" >> $ST; exit 0; }
  left=0
  for sp in $SPECS; do
    k=${sp%%:*}; idx=${sp#*:}
    done_ $k && continue
    left=1; [ $(running $k) -gt 0 ] && continue
    for g in 1 0; do
      if [ $g = 0 ] && ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name go2w_gram_nofault_s3r "; then continue; fi
      [ $(on_gpu $g) -ge 2 ] && continue
      memok $g || continue
      tag=go2w_sp_$k; KD=$I/cache/kit/$tag; mkdir -p $KD; LOG=$I/runs/_console/$tag.log
      KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
      echo "TRAIN_START $tag gpu$g dead=[$idx] $(date +%m-%d_%H:%M)" >> $ST
      ( cd $I/code/gram_w; export CUDA_VISIBLE_DEVICES=$g
        timeout --signal=INT --kill-after=120 6h $PY -u -m source.train --run_name $tag --logger tensorboard --device cuda:0 --headless \
          --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name domain_rand --id_context default --num_envs 4096 --seed 1 \
          --load_run $M3RUN --checkpoint model_9999.pt --max_iterations $NIT --motor_fault_indices ${idx//,/ } \
          --kit_args "$KIT" >> $LOG 2>&1 < /dev/null
        echo "TRAIN_END $tag gpu$g exit=$? $(date +%m-%d_%H:%M) last=$(ls $RUNS/*_$tag/ | grep model_ | sort -V | tail -1)" >> $ST ) &
      sleep 120; break
    done
  done
  [ $left = 0 ] && { echo "sp_train all done $(date -Is)" >> $ST; exit 0; }
  sleep 120
done
