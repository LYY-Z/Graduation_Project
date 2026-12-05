# sourced by play.sh / record.sh: environment of the GRAM eval jobs (same as weval.sh)
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8
unset PYTHONPATH PYTHONHOME
P=$I/play; mkdir -p $P/logs $P/videos $P/clips
# GPU: the one with less memory in use (override with GPU=0 or GPU=1)
if [ -z "${GPU:-}" ]; then
  GPU=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | sort -t, -k2 -n | head -1 | cut -d, -f1)
fi
export CUDA_VISIBLE_DEVICES=$GPU
kitargs() { KD=$I/cache/kit/play_$1; mkdir -p $KD; echo "--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"; }
