#!/bin/bash
# 12-09 §7.20 (coordinator 19:45): evaluation-only diagnostic, lowest queue priority. Appends 8 job lines to the END of
# ca_jobs_ppshare.txt after the M2H evaluations are queued (or mid256hp_run.sh has exited), then makes sure worker pshw1 runs.
# Models PHS100 (pphpshare 10k, GRAM_LEGSHARE=1) and PP (EXP-P 10k). Cases b = knee+wheel of one leg, a = thigh+knee of one
# leg; 4 groups = FL, FR, RL, RR (1024 robots each); fault at 5 s (W_ONSET=250), commands / seed as the S3 lines.
# Two modes: normal eval rule, and W_TERMBASE=1 (base-only termination + per-body contact logging). W_CA_TS=1 for mode full:
# per-robot pitch / roll / height / velocity / command every 0.1 s. First eval-rule contact body = existing <mode>_fall_link.
I=/data3/robotic_dog/lyy_ws/gram_innov; SC=$I/scripts/cmap; ST=$I/logs_console/sp_status.log; J=$SC/ca_jobs_ppshare.txt
cd $I
wk() { ps -u robotic_dog -o args= | grep -v grep | grep -q "ca_worker.sh 1 pshw1 " || \
         setsid nohup bash $SC/ca_worker.sh 1 pshw1 $J > /dev/null 2>&1 < /dev/null & }
add() { grep -q "^${1%%|*}|" $J || echo "$1" >> $J; }
until grep -q "S33_M2H_QUEUED M2HS5k" $ST || ! ps -u robotic_dog -o args= | grep -v grep | grep -q "mid256hp_run.sh"; do sleep 120; done
B="8+12;9+13;10+14;11+15"; A="4+8;5+9;6+10;7+11"; X="W_ONSET=250 W_MASK_SEED=11 W_CA_TS=1 W_CA_TSMODES=full"
for m in PHS100:GRAM_LEGSHARE=1 PP:; do k=${m%%:*}; pf=${m#*:}; pf=${pf:+$pf }
  for c in b:$B a:$A; do cs=${c%%:*}; g=${c#*:}
    add "D720${cs}_$k|ca|$k|4096|${pf}W_DMASK=grp:$g $X||full"
    add "D720${cs}TB_$k|ca|$k|4096|${pf}W_DMASK=grp:$g $X W_TERMBASE=1||full"
  done; done
echo "S34_D720_QUEUED 8 jobs $(date +%m-%d_%H:%M)" >> $ST; wk
