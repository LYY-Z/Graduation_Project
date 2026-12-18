#!/bin/bash
# 12-18 writes tmp/RESTART_NOTES_2026-12-19.txt from the live state (read-only otherwise), then sync. Loop: notes.sh loop (every 5 min).
I=/data3/robotic_dog/lyy_ws/gram_innov; cd $I; R=runs/unitree_go2w_custom; QS=results/p0/QUEUE_STATUS.txt; O=tmp/RESTART_NOTES_2026-12-19.txt
one() { {
echo "RESTART NOTES for after the 12-19 power cut (G34 probe). Auto-written by tmp/p34/notes.sh every 5 min; last written $(date -Is)."
echo; echo "== Our processes at that time (ps -u robotic_dog; pgid = process group, stop with kill -INT -<pgid> only after checking it is ours):"
ps -u robotic_dog -o pid=,pgid=,etime=,args= | grep -v grep | grep -E "source.train|ca_eval|d1_worker|g34probe|b2chain|g34watch|notes.sh|bkinc" | cut -c1-150
echo; echo "== G34 runs: state, last iteration in the log, checkpoints on disk, eval files"
for x in "aliA go2w_p34ali_a_s1 P34ALIA" "aliB go2w_p34ali_b_s1 P34ALIB" "msymA go2w_p34msym_a_s1 P34MSYMA" "msymB go2w_p34msym_b_s1 P34MSYMB" "fixA go2w_p34fix_a_s1 P34FIXA" "fixB go2w_p34fix_b_s1 P34FIXB"; do
  set -- $x; d=$(ls -d $R/*_$2 2>/dev/null | tail -1); L=runs/_console/$2.log
  it=$(grep -a "Learning iteration" $L 2>/dev/null | tail -1 | sed 's/.*iteration \([0-9]*\)\/.*/\1/')
  st=$(grep -E "G34 $3( |$)|G34 ${3}9999 " $QS | tail -1 | cut -c27- | cut -c1-60)
  ck=$( [ -n "$d" ] && ls $d | grep "^model_.*pt$" | tr '\n' ' ')
  ne=$(ls results/ca/G1W_${3}9999_*.json results/ca/P34F_*_${3}9999.json 2>/dev/null | wc -l)
  echo "$1 ($2, key $3): last status line: ${st:-none} | log iteration ${it:-none} | checkpoints: ${ck:-none} | eval files $ne/13"; done
echo; echo "== Gates present:"; ls tmp/ | grep -E "_GO$|_ACCEPT$" | tr '\n' ' '; echo
echo; echo "== How to restart after power returns (decisions are the coordinator's; nothing restarts by itself):"
echo "1. Check: nvidia-smi; ps -u robotic_dog (nothing of ours should survive a power cut); df -h /data3."
echo "2. A G34 run is COMPLETE if its status shows TRAINED and 13/13 eval files exist. Results: results/ca/; reading: python scripts/cmap/p34_read.py batch1 | batch2."
echo "3. A run with model_9999.pt but fewer than 13 eval files: only evals are missing. Restart eval workers (step 5); the queued lines are in scripts/cmap/ca_jobs_d1c.txt."
echo "   If the run has model_9999.pt but no QUEUED line: python scripts/cmap/p34_jobs.py <KEY>9999 model_9999.pt <ali|fix|msym> > tmp/g34_ev_<KEY>9999.txt and append the lines not yet in ca_jobs_d1c.txt."
echo "4. A training cut before model_9999.pt: resume from a checkpoint is NOT a verified path here (g27panc_v2.sh header: GRAM_RESUME_LR failed its pre-fixed verification),"
echo "   so the clean option is a restart from scratch: move the old run dir and runs/_console/<run>.log aside (rename, do not delete), remove that run's RUNNING/HEALTH lines"
echo "   from results/p0/QUEUE_STATUS.txt into a dated copy, then: cd gram_innov; setsid nohup bash scripts/cmap/g34probe.sh <arm> run > logs_console/g34run_<arm>.out 2>&1 < /dev/null &"
echo "   (g34probe.sh adopts nothing after a cut; with an old RUNNING line and no live process it would NOT relaunch and would fail at the checkpoint wait.) Coordinator decides."
echo "5. Eval workers (as before the cut): for g in 0 1; do for x in 0 1; do setsid nohup bash scripts/cmap/d1_worker2.sh \$g d1u\${g}x\$x scripts/cmap/ca_jobs_d1c.txt > /dev/null 2>&1 < /dev/null & sleep 5; done; done"
echo "   Stale eval locks: results/ca/.lock/<id> dirs of jobs that were running at the cut must be removed first (their json is missing)."
echo "6. Monitor: setsid nohup bash tmp/p34/g34watch.sh > logs_console/g34watch.out 2>&1 < /dev/null & ; notes: setsid nohup bash tmp/p34/notes.sh loop > /dev/null 2>&1 < /dev/null &"
echo "7. Backups: local repo 05_experiments/capability_map/p34_results_2026-12-18/ (server_snapshot/, checkpoints/, r18 evals) - verified by MD5SUMS; see BACKUP_LOG.txt there."
} > $O.new; mv $O.new $O; sync; }
if [ "${1:-}" = loop ]; then while true; do one; sleep 300; done; else one; fi
