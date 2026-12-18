#!/bin/bash
# 12-14 23:1x: g24lit3.sh (running, not editable) queues R18RJMm<n> eval lines without --no_robust_use_latent_critic (RJMm trains with
# domain_rand + that flag: robust critic input 53, not 61 -> state_dict size mismatch). This loop patches every |R18RJMm9999| line in
# ca_jobs_d1c.txt within 5 s of its appearance (under the same flock as evq), clears a .fail counter a too-early claim may have left,
# logs to PAUSED, and exits when all 14 are patched. Usage: fix_rjm_lines.sh <key, e.g. R18RJMm9999> <ckpt, e.g. model_9999.pt>
set -u
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; JF=scripts/cmap/ca_jobs_d1c.txt; RD=results/ca; K=$1; CK=$2; PL=logs_console/PAUSED_FOR_USER.txt
while true; do
  n=$(grep -c "|$K|.*|--checkpoint $CK|" $JF)
  if [ "$n" -gt 0 ]; then
    ( flock 8; sed -i "/|$K|/ s/|--checkpoint $CK|/|--no_robust_use_latent_critic --checkpoint $CK|/" $JF ) 8>$JF.vrlock
    for i in $(grep "|$K|" $JF | cut -d"|" -f1); do [ -f $RD/$i.json ] || rm -f $RD/.fail/$i; done
    echo "$(date -Is) fix_rjm_lines: patched $n $K eval line(s) with --no_robust_use_latent_critic" >> $PL; fi
  [ "$(grep -c "|$K|.*|--no_robust_use_latent_critic --checkpoint $CK|" $JF)" -ge 14 ] && { echo "$(date -Is) fix_rjm_lines: all 14 $K lines patched, exit" >> $PL; exit 0; }
  sleep 5; done
