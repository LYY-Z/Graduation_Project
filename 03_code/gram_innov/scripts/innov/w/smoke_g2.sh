#!/bin/bash
# 12-07 smoke of the v2 w_eval options (module source.w_eval13 = candidate w_eval.py), 64 envs, K1 s1, GPU $1
GPU=$1
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
RUN=2026-12-04_16-51-18_go2w_gram_nofault_s1; OUT=$I/results/cmap/SMG2; mkdir -p $OUT; KD=$I/cache/kit/smg2; mkdir -p $KD
cd $I/code/gram_w
while IFS='|' read -r tag envs ARGS; do
  echo "=== $tag $(date +%T)"
  ( for e in $envs; do export "$e"; done; export W_OUT=$OUT/$tag W_MODES=gram,zero
    timeout 1500 $PY -u -m source.w_eval13 --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name gram --id_context default \
      --load_run "$RUN" --run_name smg --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 64 $ARGS \
      --kit_args "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log" \
      < /dev/null 2>&1 | grep -E "^\[CM\]|^\[W\] (gram|zero)|Error|Traceback" | grep -v "omni\." | cut -c1-400 )
  echo "=== $tag json=$([ -f $OUT/$tag.json ] && echo yes || echo NO)"
done <<'LIST'
stop2|W_CMDSET=1,0,0 W_CMDSTOP=250 W_ONSET=250 W_EPLEN=25 W_TSERIES=1|
seq|W_CMDSEQ=0:0,0,0;250:1,0,0;500:1,0,1|
teleop|W_CMDRAND=50|
doff|W_BWRENCH=0,60,0,0,0,0 W_DOFF=250 W_DMASK=rand:1:all|
rs|W_RANDSCEN=1 W_DMASK=mix:0.6,0.25,0.15 W_ONSET=250|--base_mass_min -1 --base_mass_max 12 --friction_mult_min 0.05 --friction_mult_max 1.5
LIST
echo SMG2_DONE
