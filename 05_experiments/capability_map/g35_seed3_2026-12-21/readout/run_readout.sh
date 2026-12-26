#!/bin/bash
# one command:  bash tmp/g35/readout/run_readout.sh               (after tmp/g35/RULES_FROZEN.txt has been written: all tables + report)  # 运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值
#               bash tmp/g35/readout/run_readout.sh --verify      (while sealed: seed-1/2 data only, checks against thesis table 5-1)
#               bash tmp/g35/readout/run_readout.sh --check       (pre-unseal check list only)
cd /path/to/ws/gram_innov || exit 1
PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python
R=tmp/g35/readout
case "${1:-}" in
  --check) exec $PY -I $R/preunseal_check.py ;;
  --verify) $PY -I $R/ro_test.py && $PY -I $R/ro_readout.py --old-only --seeds 1,2 --out $R/out_verify \
            && exec $PY -I $R/ro_verify.py $R/out_verify $R/ref/table5-1.md $R/ref/b1_all.json ;;
  *) [ -f tmp/g35/RULES_FROZEN.txt ] || { echo "REFUSED: tmp/g35/RULES_FROZEN.txt does not exist (sealed). Use --check or --verify."; exit 3; }
     $PY -I $R/ro_test.py && $PY -I $R/preunseal_check.py && exec $PY -I $R/ro_readout.py "$@" ;;
esac
