#!/bin/bash
# all no-fault checks. usage: PY=<python> WEIGHTS=<dir> bash run_healthy.sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$(dirname "$0")"
run() { "$PY" run_eval.py --weights "$WEIGHTS" --n 1000 --chunk 10 --workers ${WORKERS:-20} "$@"; }
for s in 1 2; do for n in phc msym lsc; do run --net $n --seed $s --out results/healthy_${n}_s$s; done; done
for v in "friction_dynamic|--friction dynamic" "impratio10|--impratio 10" "novlimit|--no-vlimit" "nonoise|--no-noise" "nodr|--no-dr"; do
  for n in phc msym lsc; do run --net $n --seed 1 ${v#*|} --out results/sens_${v%%|*}_${n}_s1; done; done
echo DONE
