#!/bin/bash
# 12-07 decision A (unattended): (1) resume K1 s3 adaptive phase from model_10000.pt (the 20h slot timeout killed it at iter 12390;
# GRAM saves only model_10000 before the finetune phase), run name go2w_gram_nofault_s3r, GPU0, final model_14999.pt;
# (2) stop robot_lab rl_rough_s1 right after its next checkpoint (save every 100 it), so nothing is lost.
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
ST=$I/logs_console/cmap_status.log; PL=$I/logs_console/a_1207.log; P=$I/logs_console/PAUSED_FOR_USER.txt
S3=2026-12-06_15-59-28_go2w_gram_nofault_s3
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8
unset PYTHONPATH PYTHONHOME
log(){ echo "$(date +%F_%T) $*" >> $PL; }
if ! ls $I/runs/unitree_go2w_custom/*_go2w_gram_nofault_s3r/model_14999.pt >/dev/null 2>&1 && ! ps -u robotic_dog -o args= | grep -v grep | grep -q -- "--run_name go2w_gram_nofault_s3r "; then
  tag=go2w_gram_nofault_s3r; KD=$I/cache/kit/${tag}; mkdir -p $KD; LOG=$I/runs/_console/$tag.log
  KIT="--/app/userConfigPath=$KD/user.config.json --/app/userDataPath=$KD/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  echo "start: $(date -Is) gpu0 a_1207 resume of $S3 from model_10000.pt" >> $LOG
  echo "TRAIN_START $tag gpu0 a_1207 $(date +%m-%d_%H:%M) (resume adaptive phase of K1 s3 from model_10000.pt)" >> $ST
  ( cd $I/code/gram_go2w; export CUDA_VISIBLE_DEVICES=0
    timeout --signal=INT --kill-after=120 30h $PY -u -m source.train --run_name $tag --logger tensorboard --device cuda:0 --headless \
      --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --id_context default --num_envs 4096 --alg_name gram --seed 3 \
      --load_run $S3 --checkpoint model_10000.pt --max_iterations 0 --kit_args "$KIT" >> $LOG 2>&1 < /dev/null
    echo "TRAIN_END $tag gpu0 a_1207 $(date +%m-%d_%H:%M) exit=$?" >> $ST ) &
  log "launched s3r"
fi
D=/data3/robotic_dog/lyy_ws/robot_lab_ws/robot_lab/logs/rsl_rl/unitree_go2w_rough/2026-12-06_16-57-46_rl_rough_s1
for k in $(seq 90); do [ -f $D/model_9400.pt ] && break; sleep 10; done
sleep 20
last=$(ls $D | grep -E "^model_[0-9]+\.pt$" | sed "s/model_//;s/.pt//" | sort -n | tail -1)
bash $I/scripts/stopjob.sh "train.py --task RobotLab-Isaac-Velocity-Rough-Unitree-Go2W-v0" >> $PL 2>&1
echo "$(date +%m-%d_%H:%M) STOPPED rl_rough_s1 (decision A 12-07: terrain/tilt recovery out of scope for now). Last checkpoint model_${last}.pt in $D. rl_train.txt line commented #HOLD1207. Resume: robot_lab train.py --task RobotLab-Isaac-Velocity-Rough-Unitree-Go2W-v0 --resume --load_run 2026-12-06_16-57-46_rl_rough_s1 --checkpoint model_${last}.pt (same rl_env.sh env)" >> $P
echo "NOTE $(date +%m-%d_%H:%M) a_1207 stopped rl_rough_s1 at model_${last}.pt (held)" >> $ST
log "rl_rough_s1 stopped at $last"
