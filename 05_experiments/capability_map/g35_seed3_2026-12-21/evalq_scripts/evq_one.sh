#!/bin/bash
# evq_one.sh <job id> <gpu>   -- runs ONE backlog eval job from tmp/g35/evalq/jobs.txt (launched by evalq.sh, setsid, survives the runner).  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
# Same launch recipe as scripts/cmap/d1_worker.sh (kind ca): env block, cwd code/gram_w, python -m source.ca_eval ... Output goes to
# tmp/g35/evalq/out/<id>.{json,npz}; log tmp/g35/evalq/logs/<id>.log (never grep results out of it: backlog evals are sealed).
# Job line (jobs.txt): id|ca|model_key|num_envs|envs|args|modes|prio|tag     (first 7 fields = ca_jobs_d1c.txt format)
# EVALQ_DRY=1: no simulator, the job just sleeps (scheduler test).
set -u
ID=$1; GPU=$2
I=/path/to/ws/gram_innov; C=/path/to/ws/gram_compatibility; PY=$C/envs/gram_py311_env/bin/python
Q=${EVALQ_DIR:-$I/tmp/g35/evalq}; RUNS=$I/runs/unitree_go2w_custom
line=$(grep -m1 "^$ID|" $Q/jobs.txt) || { echo "no such job $ID" >&2; exit 3; }
IFS='|' read -r id kind model ne envs args modes prio tag <<< "$line"
out=$Q/out/$ID; LOG=$Q/logs/$ID.log; mkdir -p $Q/out $Q/logs
if [ "${EVALQ_DRY:-0}" = 1 ]; then echo "dry job $ID gpu $GPU $(date -Is)" > $LOG; sleep ${EVALQ_DRY_SLEEP:-8}; echo '{}' > $out.json; exit 0; fi
l=$(grep -m1 "^$model|" $I/scripts/cmap/cm_models.txt); IFS='|' read -r _k suf ALG _m ck <<< "$l"
RUN=$(ls $RUNS | grep "_${suf}\$" | tail -1)
CODE=$I/code/gram_w; for e in $envs; do case "$e" in EVQ_CODE=*) CODE=${e#EVQ_CODE=};; esac; done
KD=$I/cache/kit/ca_wevq; mkdir -p $KD
KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
cd $CODE || exit 4
for e in $envs; do case "$e" in EVQ_CODE=*) ;; *) export "$e";; esac; done
export W_OUT=$out W_MODES=$modes
timeout --signal=INT --kill-after=60 ${EVALQ_TIMEOUT_MIN:-60}m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name $ALG \
  --id_context default --load_run "$RUN" --run_name ca_wevq --logger tensorboard --device cuda:0 --headless --seed 1 \
  --num_envs $ne $args --kit_args "$KIT" > $LOG 2>&1 < /dev/null
exit $?
