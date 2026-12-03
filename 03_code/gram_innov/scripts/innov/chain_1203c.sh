#!/bin/bash
# 7.21 (eval/analysis only), queued after chain_1203b on the same GPU. Usage: chain_1203c.sh gpu0|gpu1
I=/data3/robotic_dog/lyy_ws/gram_innov; C=/data3/robotic_dog/lyy_ws/gram_compatibility; PY=$C/envs/lyy_gram_smoke_py311/bin/python
LOG=$I/logs_console/chain_1203c.log
if [ "$1" = gpu0 ]; then GPU=0; SD=1; else GPU=1; SD=2; fi
while ps -eo args | grep -v grep | grep -q "chain_1203b.sh $GPU "; do sleep 120; done
export CONDA_PKGS_DIRS=$C/cache/conda XDG_CACHE_HOME=$C/cache/xdg CUDA_CACHE_PATH=$C/cache/cuda __GL_SHADER_DISK_CACHE_PATH=$C/cache/shaders
export TMPDIR=$I/tmp PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=$C/cache/pycache ISAACSIM_ACCEPT_EULA=Y OMNI_KIT_ACCEPT_EULA=YES WANDB_MODE=disabled OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=$GPU
unset PYTHONPATH PYTHONHOME
RUN=$(ls $I/runs/unitree_go2_custom | grep "_gram_group_s1$" | head -1)
[ -z "$RUN" ] && { echo "no run" >> $LOG; exit 1; }
ALLM=""; for m in $(seq 0 11); do ALLM="$ALLM --motor_fault_indices $m"; done
TWO="--motor_fault_indices 0 5 --motor_fault_indices 1 4 --motor_fault_indices 2 7 --motor_fault_indices 3 6 --motor_fault_indices 8 9 --motor_fault_indices 10 11"
KA() { echo "--/app/userConfigPath=$1/u.json --/app/userDataPath=$1/d --/app/userCachePath=$C/cache/kit/cache --/log/file=$1/kit.log"; }
cd $I/code/gram_group
if [ $GPU = 0 ]; then  # decoded explanations of confounders (student latent), gram_group s1
  OUT=$I/results/explain; mkdir -p $OUT
  for item in "0|mass9|0|--base_mass_min 9 --base_mass_max 9" "1|allweak062|0|--motor_strength_mult_min 0.62 --motor_strength_mult_max 0.62" \
              "2|allweak05|0|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5" "3|bias03|0|--joint_bias_min 0.3 --joint_bias_max 0.3" \
              "4|twofault|0|$TWO" "5|fric002|0|--friction_mult_min 0.02 --friction_mult_max 0.02" "6|slope10|0|--terrain_slope_degrees 10" "7|id|0|"; do
    IFS='|' read -r lab tag sev args <<< "$item"; KD=$I/cache/kit/expl_$tag; mkdir -p $KD
    TR_LABEL=$lab TR_SEVERITY=$sev TR_OUT=$OUT/$tag.npz timeout --signal=INT 7200 $PY -u -m source.collect_trans --alg_name gram_group --id_context default \
      --load_run "$RUN" --run_name expl_$tag --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 1024 $args --kit_args "$(KA $KD)" > $I/logs_console/expl_$tag.log 2>&1
    echo "expl $tag exit=$? tb=$(grep -c Traceback $I/logs_console/expl_$tag.log) $(date -Is)" >> $LOG
  done
  $PY $I/scripts/explain_conf.py $OUT $I/results/plaus/gate_s1.pt $I/results/explain/explain_s1.json > $I/logs_console/explain_conf.log 2>&1
  echo "explain analysis exit=$? $(date -Is)" >> $LOG
else  # observation-level equivalence (raw proprioceptive history), gram_group s1 policy
  OUT=$I/results/equiv; mkdir -p $OUT
  for item in "0|id|0|" "1|mass9|0|--base_mass_min 9 --base_mass_max 9" "2|allweak062|0|--motor_strength_mult_min 0.62 --motor_strength_mult_max 0.62" \
              "3|allweak05|0|--motor_strength_mult_min 0.5 --motor_strength_mult_max 0.5"; do
    IFS='|' read -r lab tag sev args <<< "$item"; KD=$I/cache/kit/equiv_$tag; mkdir -p $KD
    HIST_LABEL=$lab HIST_SEVERITY=$sev HIST_OUT=$OUT/$tag.npz timeout --signal=INT 7200 $PY -u -m source.collect_hist --alg_name gram_group --id_context default \
      --load_run "$RUN" --run_name equiv_$tag --logger tensorboard --device cuda:0 --headless --seed 1 --num_envs 1024 $args --kit_args "$(KA $KD)" > $I/logs_console/equiv_$tag.log 2>&1
    echo "equiv $tag exit=$? tb=$(grep -c Traceback $I/logs_console/equiv_$tag.log) $(date -Is)" >> $LOG
  done
  $PY $I/scripts/cls_equiv.py $OUT $OUT/cls_equiv.json > $I/logs_console/cls_equiv.log 2>&1
  echo "equiv cls exit=$? $(date -Is)" >> $LOG
fi
echo "chain_1203c $1 done $(date -Is)" >> $LOG
