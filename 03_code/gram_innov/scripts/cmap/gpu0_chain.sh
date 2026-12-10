#!/bin/bash
# 12-09 overnight GPU0 queue (coordinator ~20:20 / ~20:50), one after another, each alone on GPU0 (specialists two at a time):
#   1. go2w_mid64hpaug_s1 (or its fix go2w_mid64hpaugfix_s1)   - started by mid64hpaug_run.sh (not by this script)
#   2. go2w_mid64hpavg_s1 (§7.23, GRAM_MIRROR_AVG=1)            - mid64var_run.sh run
#   3. go2w_mid64hpml_s1  (§7.24, GRAM_MIRROR_LOSS=<coeff>)      - waits for tmp/ml_coeff.txt (coefficient confirmed by the coordinator)
#   4. specialists (§7.25)                                       - spec_run.sh run
# Each stage that has a smoke test must have passed it (S37_VAR_SMOKE / S39_SPEC_SMOKE line without FAILED) or is smoked here first.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log
cd $I
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
echo "S40_GPU0_CHAIN_START $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S35_MAUG_TRAINED" $ST && ! alive_sh "mid64hpaug_run.sh"; do sleep 120; done
grep "go2w_mid64hpavg_smoke" $ST | grep "^S37_VAR_SMOKE" | tail -1 | grep -q "^S37_VAR_SMOKE " || \
  { echo "S40_GPU0_CHAIN stopped: last avg smoke not passed $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
bash $SC/mid64var_run.sh run go2w_mid64hpavg_s1 MAV "GRAM_MIRROR_AVG=1" "\[MAVG\] GRAM_MIRROR_AVG=1" "GRAM_MIRROR_AVG=1"
echo "S40_GPU0_CHAIN avg stage ended $(date +%m-%d_%H:%M)" >> $ST
until [ -s tmp/ml_coeff.txt ]; do sleep 120; done
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n')
bash $SC/mid64var_run.sh smoke go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS=" && \
  bash $SC/mid64var_run.sh run go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="
echo "S40_GPU0_CHAIN ml stage ended $(date +%m-%d_%H:%M)" >> $ST
grep -q "^S39_SPEC_SMOKE " $ST || bash $SC/spec_run.sh smoke
grep -q "S39_SPEC_SMOKE_FAILED" $ST && { echo "S40_GPU0_CHAIN stopped: spec smoke failed $(date +%m-%d_%H:%M)" >> $ST; exit 1; }
bash $SC/spec_run.sh run
echo "S40_GPU0_CHAIN_DONE $(date +%m-%d_%H:%M)" >> $ST
