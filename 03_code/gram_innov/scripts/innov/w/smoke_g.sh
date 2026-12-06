#!/bin/bash
# 12-07 smoke of the new w_eval options (module source.w_eval12 = candidate w_eval.py), 64 envs, K1 s1, GPU $1
GPU=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
RUN=2026-12-04_16-51-18_go2w_gram_nofault_s1; OUT=$I/results/cmap/SMG; mkdir -p $OUT; KD=$I/cache/kit/smg; mkdir -p $KD
CH3=$(cd $I/scripts/cmap && $PY -c "import cm_gen;print(cm_gen.chain_spec(3))")
cd $I/code/gram_w
while IFS='|' read -r tag envs; do
  echo "=== $tag $(date +%T)"
  ( for e in $envs; do export "$e"; done; export W_OUT=$OUT/$tag W_MODES=gram,zero
    timeout 1500 $PY -u -m source.w_eval12 --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default \
      --load_run "$RUN" --run_name smg --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 64 \
      --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
      < /dev/null 2>&1 | grep -E "^\[CM\]|^\[W\]|Error|Traceback" | grep -v "omni\." | cut -c1-400 )
  echo "=== $tag json=$([ -f $OUT/$tag.json ] && echo yes || echo NO)"
done <<LIST
combo|W_CMDSET=1.0,0,1.0
stop|W_CMDSET=1,0,0 W_CMDSTOP=250 W_ONSET=250 W_EPLEN=25 W_TSERIES=1
chain3|W_DMASK=$CH3 W_ONSET=250
LIST
echo SMG_DONE
