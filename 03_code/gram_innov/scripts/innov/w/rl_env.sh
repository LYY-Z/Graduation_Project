# sourced by rl_train.sh / rl_worker.sh (12-06): robot_lab v2.3.2 on our Isaac Lab 2.3.2 env WITHOUT changing that env:
# robot_lab source and rsl-rl-lib 3.1.2 (pip --target) are put first on PYTHONPATH.
W=/data3/robotic_dog/lyy_ws/robot_lab_ws; RL=$W/robot_lab; I=/data3/robotic_dog/lyy_ws/gram_innov
C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
export CONDA_PKGS_DIRS=$C/cache/conda PIP_CACHE_DIR=$C/cache/pip XDG_CACHE_HOME=$C/cache/xdg
export CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$W/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache
export ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 MKL_NUM_THREADS=8
unset PYTHONHOME
export PYTHONPATH=$W/pylib:$RL/source/robot_lab
mkdir -p $W/tmp $W/console
