#!/bin/bash
# 12-09 revised overnight plan, GPU0 (coordinator 20:55), in this order:
#  1. go2w_mid64hpaug_s1 (running via mid64hpaug_run.sh; its fix only if it collapses)        - not started here
#  2. the four specialists (§7.25, spec_run.sh run; two side by side)
#  3. teacher-guidance fine-tunes (§7.27) - only after a decision file: tmp/teach_go (written by me after the §7.27 condition on the
#     specialist evaluations and the unit tests are checked) -> scripts/cmap/teach_run.sh run; tmp/teach_skip -> skipped (reason in §7.27)
#  4. go2w_mid64hpavg_s1 (§7.23), then go2w_mid64hpml_s1 (§7.24, coefficient in tmp/ml_coeff.txt)
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log
cd $I
alive_sh() { ps -u robotic_dog -o args= | grep -v grep | grep -q "$1"; }
echo "S42_G0_PLAN_START $(date +%m-%d_%H:%M)" >> $ST
until grep -q "S35_MAUG_TRAINED" $ST && ! alive_sh "mid64hpaug_run.sh"; do sleep 120; done
bash $SC/spec_run.sh run
echo "S42_G0 specialists ended $(date +%m-%d_%H:%M)" >> $ST
until [ -f tmp/teach_go ] || [ -f tmp/teach_skip ]; do sleep 60; done
if [ -f tmp/teach_go ]; then bash $SC/teach_run.sh run; echo "S42_G0 teacher stage ended $(date +%m-%d_%H:%M)" >> $ST
else echo "S42_G0 teacher stage skipped: $(head -1 tmp/teach_skip) $(date +%m-%d_%H:%M)" >> $ST; fi
# avg and ml side by side (coordinator 21:00)
grep "go2w_mid64hpavg_smoke" $ST | grep "^S37_VAR_SMOKE" | tail -1 | grep -q "^S37_VAR_SMOKE " && \
  ( bash $SC/mid64var_run.sh run go2w_mid64hpavg_s1 MAV "GRAM_MIRROR_AVG=1" "\[MAVG\] GRAM_MIRROR_AVG=1" "GRAM_MIRROR_AVG=1"
    echo "S42_G0 avg stage ended $(date +%m-%d_%H:%M)" >> $ST ) &
sleep 420
CF=$(head -1 tmp/ml_coeff.txt | tr -d ' \n')
bash $SC/mid64var_run.sh smoke go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS=" && \
  WAIT_MAX=1 bash $SC/mid64var_run.sh run go2w_mid64hpml_s1 MML "GRAM_MIRROR_LOSS=$CF" "\[MLOSS\] GRAM_MIRROR_LOSS="
wait
echo "S42_G0_PLAN_DONE $(date +%m-%d_%H:%M)" >> $ST
