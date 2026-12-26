#!/bin/bash
# B1: run all 14 A1 eval lines (from ev_a1.txt, A1S1 / model_9999 -> smoke60 run / model_59) with 64 envs from the COPY eval tree gram_w_c; outputs in tmp/g35/a1/eval14_out (not results/ca). Sequential, one at a time. usage: eval14.sh <gpu>  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
I=/path/to/ws/gram_innov; C=/path/to/ws/gram_compatibility; PY=$C/envs/gram_py311_env/bin/python
GPU=$1; TREE=${TREE:-gram_w_c}; RUNS=$I/runs/unitree_go2w_custom; RUN=$(ls $RUNS | grep "_go2w_a1_smoke60$" | tail -1)
OUT=$I/tmp/g35/a1/eval14_out; mkdir -p $OUT; SUM=$OUT/SUMMARY.txt; : > $SUM
while IFS='|' read -r id kind model ne envs args modes; do
  [ -z "$id" ] && continue
  KD=$I/cache/kit/a1_e14; mkdir -p $KD
  KIT="--/app/userConfigPath=$KD/u.json --/app/userDataPath=$KD/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$KD/kit.log"
  ( export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
    export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
    unset PYTHONPATH PYTHONHOME; cd $I/code/$TREE
    for e in $envs; do export "$e"; done; export W_OUT=$OUT/$id W_MODES=$modes
    timeout --signal=INT --kill-after=60 25m $PY -u -m source.ca_eval --task Isaac-Velocity-Custom-Unitree-Go2W-v0 --alg_name contextual_rl --id_context default \
      --load_run "$RUN" --run_name a1_e14 --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 64 ${args/model_9999.pt/model_59.pt} --kit_args "$KIT" > $OUT/$id.log 2>&1 < /dev/null )
  ex=$?; L=$OUT/$id.log
  echo "$id exit=$ex json=$([ -f $OUT/$id.json ] && echo yes || echo NO) traceback=$(grep -a -c Traceback $L) RAW30=$(grep -a -c '^\[RAW30\]' $L) STYPE=$(grep -a -c '^\[STYPE\]' $L) in83=$(grep -a -c 'in_features=83' $L) madep_lines=$(grep -a -c 'W_P0_MAVG_DEP t=' $L) noraw=$(grep -a -c 'no raw context' $L)" >> $SUM
done < $I/tmp/g35/a1/ev_a1.txt
echo EVAL14_DONE >> $SUM
