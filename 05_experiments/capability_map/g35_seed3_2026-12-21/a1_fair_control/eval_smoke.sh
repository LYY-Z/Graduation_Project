#!/bin/bash
# A1 evaluation smoke: minimal ca_eval run from the copy eval tree gram_w_c on the 20-iteration smoke checkpoint. Output goes to tmp/g35/a1/eval_smoke_out (NOT results/ca). The success rate is not looked at.  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
# usage: eval_smoke.sh <gpu> [tree: gram_w_c | gram_w]
I=/path/to/ws/gram_innov; C=/path/to/ws/gram_compatibility; PY=$C/envs/gram_py311_env/bin/python
GPU=$1; TREE=${2:-gram_w_c}; RUNS=$I/runs/unitree_go2w_custom; RUN=$(ls $RUNS | grep "_go2w_a1_smoke_u6$" | tail -1)
OUT=$I/tmp/g35/a1/eval_smoke_out; mkdir -p $OUT; KD=$I/cache/kit/a1_smoke_eval; mkdir -p $KD
KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
cd $I/code/$TREE
for e in GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 W_P0_PASSIVE=0.2,0.5 W_DET=1 W_DET_STAT=cusum W_DET_H=20 W_DET_NOISE=0.05 W_DET_LAG=2 W_DET_MLAG=2 W_DET_SIGMA=0.05 W_DET_SEED=1 W_P0_DEPDET=1 "W_DMASK=grp:0;10;12;14;2;4;6;8"; do export "$e"; done
export W_OUT=$OUT/a1smoke W_MODES=dep
timeout --signal=INT --kill-after=60 25m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl \
  --id_context default --load_run "$RUN" --run_name a1_smoke_eval --logger tensorboard --device cuda:0 --headless --seed 1 \
  --num_envs 64 --checkpoint model_19.pt --kit_args "$KIT" > $OUT/a1smoke_$TREE.log 2>&1 < /dev/null
echo "exit $? ; json: $(ls $OUT/*.json 2>/dev/null)"
