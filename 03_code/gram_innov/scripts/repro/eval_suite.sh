#!/bin/bash
# Usage: eval_suite.sh <gpu_id> <alg_name> <id_context> <train_run_folder> <short_name>
# Runs the 9 Table III scenarios one after another (ID, near OOD x4, far OOD x4) via run_eval.sh.
# Launch detached:  setsid nohup eval_suite.sh ... > /dev/null 2>&1 &
set -u
GPU=$1; ALG=$2; CTX=$3; RUN=$4; NAME=$5
R=/data3/robotic_dog/lyy_ws/gram_repro
E=$R/scripts/run_eval.sh
STATUS=$R/runs/_console/evalsuite_$NAME.status
echo "start $(date -Is) run=$RUN" > $STATUS
declare -a SC=(
  "id|"
  "mass6|--base_mass_min 6 --base_mass_max 6"
  "slope5|--terrain_slope_degrees 5"
  "rough5|--terrain_roughness_cm 5"
  "backhip|--action_mult_indices 2 --action_mult_indices 3"
  "mass9|--base_mass_min 9 --base_mass_max 9"
  "slope10|--terrain_slope_degrees 10"
  "rough10|--terrain_roughness_cm 10"
  "frozenall|--frozen_joint_type all"
)
for item in "${SC[@]}"; do
  tag=${item%%|*}; args=${item#*|}
  $E $GPU ${NAME}_$tag $RUN --alg_name $ALG --id_context $CTX --seed 1 $args > /dev/null 2>&1
  echo "$tag exit=$? $(date -Is)" >> $STATUS
done
echo "done $(date -Is)" >> $STATUS
