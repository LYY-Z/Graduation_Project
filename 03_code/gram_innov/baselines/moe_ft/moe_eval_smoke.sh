#!/bin/bash
# MoE-FT evaluation (12-08): moe_eval.py (= ca_eval + modes moe / xcmoe), host GRAM run = EXP-P (bookkeeping only).
# Usage: moe_eval_smoke.sh <gpu> <moe run dir> <W_OUT prefix> [num_envs 256] [modes moe,xcmoe]
#   env: SPEC=B2 (default) | S3 (whole legs) = the job line B2_M4s1 / S3_M4s1 of scripts/cmap/*.txt (same masks, onset 250, seed 11 as EXP-P)
#        EVAL_TIMEOUT (9m)  W_XC_CLF (default DAgger round 3 of EXP-P: results/xi/xi_clf_H16_d3.pt)
set -u
GPU=$1; CKDIR=$2; OUT=$3; NE=${4:-256}; MODES=${5:-moe,xcmoe}
W=/data3/robotic_dog/lyy_ws/moe_ws; I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility
PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$W/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$W/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONHOME
export PYTHONPATH=$I/code/gram_w       # GRAM rsl_rl 2.0.0 only; the MoE policy is TorchScript
b2=$(grep -h "^${SPEC:-B2}_M4s1|" $I/scripts/cmap/*.txt | head -1 | cut -d'|' -f5)
for e in $b2; do export "$e"; done
export W_OUT=$OUT W_MODES=$MODES W_MOE_JIT=$CKDIR/exported/policy.pt W_XC_CLF=${W_XC_CLF:-$I/results/xi/xi_clf_H16_d3.pt}
mkdir -p $(dirname $OUT) $W/cache/kit/moe_eval
KIT="--/app/userConfigPath=$W/cache/kit/moe_eval/user.config.json --/app/userDataPath=$W/cache/kit/moe_eval/data --/app/userCachePath=$C/cache/kit/cache --/log/file=$W/cache/kit/moe_eval/kit.log"
cd $I/code/gram_w
RUN=$(ls $I/runs/unitree_go2w_custom | grep "_go2w_pp_s1$" | tail -1)
timeout --signal=INT --kill-after=60 ${EVAL_TIMEOUT:-9m} $PY -u $W/moe_ft/moe_eval.py --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl \
  --id_context default --load_run "$RUN" --checkpoint model_9999.pt --run_name moe_eval --logger tensorboard --device cuda:0 --headless --seed 1 \
  --num_envs $NE --kit_args "$KIT"
