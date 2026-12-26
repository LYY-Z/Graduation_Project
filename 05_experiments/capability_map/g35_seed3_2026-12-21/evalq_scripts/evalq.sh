#!/bin/bash
# evalq.sh -- low-priority "backlog eval" runner for the g35 closing experiments (written 2026-12-21; does not touch qctl.sh / queue.txt / any training).  # 运行前需自行设置：把占位符 /path/to/ws、SERVER_USER、gram_py311_env 换成自己的值
#   evalq.sh run            runner loop (start with: setsid nohup bash tmp/g35/evalq/evalq.sh run > tmp/g35/evalq/runner.out 2>&1 < /dev/null &)
#   evalq.sh add <file>     append job lines (dedupe by id; rejects lines whose model key / checkpoint is unknown)
#   evalq.sh status         one-screen status (no results are ever shown)
# Job line (jobs.txt): id|ca|model_key|num_envs|envs|args|modes|prio|tag    (lower prio first, default 50; same order = file order)
# Rules the runner enforces before it starts ONE job (all must hold, re-checked under the same per-GPU flock the training launcher and the
# d1 eval workers use):
#   1. no other eval process of ours (source.ca_eval / ca_rl_eval) is running anywhere  -> at most one eval slot
#   2. no new read-point eval line is waiting in scripts/cmap/ca_jobs_d1c.txt (id not done, not failed twice; ids listed in the curated, normally empty file baseline_stale.txt are ignored)  -> read-point evals always go first; a backlog job is short (one dev-set block, ~1.5-8 min)
#   3. results/ca/P1HOLD absent (a training launch has priority)
#   4. a GPU with < 2 of our GPU processes (training + eval) and < 88 % memory used
# Control files in tmp/g35/evalq: STOP (runner exits after the current job), PAUSE (no new job starts). Events: events.txt, status: status.txt.
set -u
I=/path/to/ws/gram_innov
Q=${EVALQ_DIR:-$I/tmp/g35/evalq}; JF=${EVALQ_JF:-$I/scripts/cmap/ca_jobs_d1c.txt}; RD=$I/results/ca; CM=$I/scripts/cmap/cm_models.txt
RUNS=$I/runs/unitree_go2w_custom
mkdir -p $Q/out $Q/logs $Q/state $Q/fail; touch $Q/jobs.txt $Q/events.txt
ev() { echo "$(date -Is) $*" >> $Q/events.txt; }
ours() {   # as scripts/cmap/d1_worker.sh: GPU processes of ours (source.train / source.ca_eval / ca_rl_eval) on GPU $1
  if [ -n "${EVALQ_FAKE_OURS:-}" ]; then echo "$EVALQ_FAKE_OURS" | tr ',' '\n' | awk -F: -v g=$1 '$1 == g {print $2}'; return; fi
  local n=0 p; for p in $(ps -u SERVER_USER -o pid=,args= | awk '$2 ~ /gram_py311_env\/bin\/python$/ && /source\.train|source\.ca_eval|ca_rl_eval/ {print $1}'); do
    tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "CUDA_VISIBLE_DEVICES=$1" && n=$((n+1)); done; echo $n; }
n_evals() { [ -n "${EVALQ_FAKE_EVALS:-}" ] && { echo $EVALQ_FAKE_EVALS; return; }
  ps -u SERVER_USER -o args= | awk '$2 ~ /gram_py311_env\/bin\/python$/ && /source\.ca_eval|ca_rl_eval/' | wc -l; }
gpu_mem_ok() { [ -n "${EVALQ_FAKE_OURS:-}" ] && return 0; local u t; read u t < <(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits -i $1 | tr -d ','); [ $(( 100 * u / t )) -le 88 ]; }
declare -A BASE
load_base() { [ -f $Q/baseline_stale.txt ] || { : > $Q/baseline_stale.txt; ev "BASELINE file created empty (curated list of permanently-stale ids of $(basename $JF); normally empty)"; }
  BASE=(); while read -r id; do [ -n "$id" ] && BASE[$id]=1; done < $Q/baseline_stale.txt; }
pending_rp() { local n=0 id rest f
  while IFS='|' read -r id rest; do [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac
    [ -n "${BASE[$id]:-}" ] && continue; [ -f $RD/$id.json ] && continue
    f=$(cat $RD/.fail/$id 2>/dev/null || echo 0); [ "$f" -ge 2 ] && continue; n=$((n+1)); done < $JF; echo $n; }
done_job() { [ -f $Q/out/$1.json ]; }
nfail() { cat $Q/fail/$1 2>/dev/null || echo 0; }
next_job() {   # lowest prio first, file order; skips done / failed twice
  awk -F'|' '$1 != "" && $1 !~ /^#/ {p = ($8 == "" ? 50 : $8); print p "\t" NR "\t" $1}' $Q/jobs.txt | sort -n -k1,1 -k2,2n | cut -f3 |
  while read -r id; do done_job $id && continue; [ "$(nfail $id)" -ge 2 ] && continue; echo $id; break; done; }
count_left() { local n=0 id; while IFS='|' read -r id rest; do [ -z "$id" ] && continue; case "$id" in \#*) continue;; esac; done_job $id && continue; [ "$(nfail $id)" -ge 2 ] && continue; n=$((n+1)); done < $Q/jobs.txt; echo $n; }
valid_line() {   # add-time check: 7+ fields, model key registered, checkpoint file exists
  local line=$1 id kind model ne envs args modes l suf ck run d
  IFS='|' read -r id kind model ne envs args modes <<< "$line"
  [ -n "$id" ] && [ "$kind" = ca ] && [ -n "$ne" ] && [ -n "$envs" ] && [ -n "$modes" ] || { echo "bad format"; return 1; }
  l=$(grep -m1 "^$model|" $CM) || { echo "model key $model not registered in cm_models.txt"; return 1; }
  IFS='|' read -r _k suf _a _m ck <<< "$l"; run=$(ls $RUNS | grep "_${suf}\$" | tail -1); [ -n "$run" ] || { echo "no run dir for $suf"; return 1; }
  c=$(echo "$args" | sed -n 's/.*--checkpoint \([^ ]*\).*/\1/p'); [ -f $RUNS/$run/${c:-$ck} ] || { echo "checkpoint $RUNS/$run/${c:-$ck} missing"; return 1; }; return 0; }
cmd_add() {
  ( flock 8; n=0; s=0; while IFS= read -r line; do [ -z "$line" ] && continue; case "$line" in \#*) continue;; esac
      id=${line%%|*}; if grep -q "^$id|" $Q/jobs.txt; then s=$((s+1)); continue; fi
      case "$id" in EQ_B7_*) if [ ! -f "${EVALQ_D3A:-$I/tmp/g35/D3A_DONE}" ]; then echo "REJECT $id: B7 test-set job refused, gate file tmp/g35/D3A_DONE does not exist (main thread creates it after D3a: dev-set readings and H1-H4 wording frozen)"; ev "REJECT $id: B7 gate (no D3A_DONE)"; continue; fi;; esac
      if [ "${EVALQ_NOCHECK:-0}" != 1 ]; then r=$(valid_line "$line") || { echo "REJECT $id: $r"; ev "REJECT $id: $r"; continue; }; fi
      echo "$line" >> $Q/jobs.txt; n=$((n+1)); done < $1
    echo "added $n, skipped (duplicate id) $s"; ev "ADD $(basename $1): $n new, $s duplicate" ) 8> $Q/jobs.lock; }
cmd_status() {
  echo "== evalq status $(date -Is)  runner pid $(cat $Q/runner.pid 2>/dev/null) alive=$([ -d /proc/$(cat $Q/runner.pid 2>/dev/null || echo 0) ] && echo yes || echo no)  STOP=$([ -f $Q/STOP ] && echo yes || echo no) PAUSE=$([ -f $Q/PAUSE ] && echo yes || echo no)"
  echo "jobs total $(grep -c '^[^#]' $Q/jobs.txt)  done $(ls $Q/out/*.json 2>/dev/null | wc -l)  failed-twice $(ls $Q/fail 2>/dev/null | while read f; do [ "$(nfail $f)" -ge 2 ] && echo $f; done | wc -l)  left $(count_left)"
  awk -F'|' '$1 != "" && $1 !~ /^#/ {t[$9]++} END {for (k in t) print "  tag " k ": " t[k]}' $Q/jobs.txt | sort
  echo "running: $(cat $Q/state/running 2>/dev/null || echo none)"; tail -5 $Q/events.txt; }
cmd_notes() { { echo "evalq RESTART NOTES (auto-written by evalq.sh run, last: $(date -Is))"
  echo "Runner: pid $(cat $Q/runner.pid 2>/dev/null); jobs file $Q/jobs.txt; left $(count_left); running $(cat $Q/state/running 2>/dev/null || echo none)"
  echo "Start (also after a reboot):  cd $I; setsid nohup bash tmp/g35/evalq/evalq.sh run > tmp/g35/evalq/runner.out 2>&1 < /dev/null &   (flock prevents a second copy; a job that was running is picked up or counted as one failure)"
  echo "Stop after the current job: touch $Q/STOP   | hold (no new job): touch $Q/PAUSE (rm to release)   | status: bash tmp/g35/evalq/evalq.sh status"
  echo "Stop the running eval itself: only its pid in $Q/state/running (check args with ps first), kill -INT <pid>."
  echo "Add jobs: bash tmp/g35/evalq/evalq.sh add <file with job lines>.  Outputs: $Q/out/<id>.json/.npz (SEALED if from a new training), logs $Q/logs/."; } > $Q/RESTART_NOTES.txt; }
cmd_run() {
  exec 6> $Q/runner.lock; flock -n 6 || { echo "runner already running"; exit 0; }
  echo $$ > $Q/runner.pid; ev "RUNNER start pid $$ dry=${EVALQ_DRY:-0}"; load_base; last_notes=0; lastwhy=""
  # a job left running by a previous runner (crash / restart)
  if [ -f $Q/state/running ]; then read rid rpid < $Q/state/running
    if [ -n "${rpid:-}" ] && [ -d /proc/$rpid ] && tr '\0' ' ' < /proc/$rpid/cmdline | grep -q "evq_one.sh $rid "; then ev "ADOPT running job $rid pid $rpid"
      while [ -d /proc/$rpid ]; do sleep 10; done; done_job $rid && ev "OK $rid (adopted)" || { echo $(( $(nfail $rid) + 1 )) > $Q/fail/$rid; ev "FAILED $rid (adopted, no json)"; }
    elif done_job $rid; then ev "OK $rid (finished while the runner was down)"
    else echo $(( $(nfail $rid) + 1 )) > $Q/fail/$rid; ev "LOST $rid (runner died with the job, pid gone, no json): counted as one failure"; fi; rm -f $Q/state/running; fi
  while true; do
    [ -f $Q/STOP ] && { ev "STOP file: runner exits"; rm -f $Q/runner.pid; exit 0; }
    now=$(date +%s); [ $((now - last_notes)) -ge 300 ] && { cmd_notes; last_notes=$now; }
    { echo "$(date -Is) left $(count_left) running none why-waiting: ${lastwhy:-none}"; } > $Q/status.txt
    id=$(next_job); [ -z "$id" ] && { lastwhy="queue empty"; sleep 60; continue; }
    [ -f $Q/PAUSE ] && { lastwhy="PAUSE file"; sleep 30; continue; }
    why=""
    [ "$(n_evals)" -ge 1 ] && why="another eval process is running"
    [ -z "$why" ] && [ -f $RD/P1HOLD ] && why="P1HOLD (training launch has priority)"
    [ -z "$why" ] && [ "$(pending_rp)" -ge 1 ] && why="read-point eval lines waiting"
    G=""; if [ -z "$why" ]; then for g in 0 1; do [ "$(ours $g)" -lt 2 ] && gpu_mem_ok $g && { G=$g; break; }; done; [ -z "$G" ] && why="no GPU with < 2 of our processes"; fi
    if [ -n "$why" ]; then [ "$why" != "$lastwhy" ] && ev "WAIT $why"; lastwhy=$why; sleep 30; continue; fi
    # start under the per-GPU slot lock, re-check
    exec 9> $RD/.slot_gpu$G; flock -w 20 9 || { exec 9>&-; continue; }
    if [ "$(ours $G)" -ge 2 ] || [ "$(n_evals)" -ge 1 ] || [ -f $RD/P1HOLD ]; then flock -u 9; exec 9>&-; sleep 10; continue; fi
    t0=$(date +%s); o0=$(ours $G); ( exec 9>&- 6>&-; EVALQ_DIR=$Q exec setsid nohup bash $Q/evq_one.sh $id $G > /dev/null 2>&1 < /dev/null ) &
    pid=$!; sleep 1   # S3: pid of the background subshell = the exec-ed evq_one.sh bash (setsid does not fork here); verify, else fall back to a ps search that ignores awk itself
    tr '\0' ' ' < /proc/$pid/cmdline 2>/dev/null | grep -q "evq_one.sh $id " || pid=$(ps -u SERVER_USER -o pid=,args= | awk -v i="evq_one.sh $id " '$0 !~ /awk/ && index($0, i) {print $1; exit}')
    echo "$id ${pid:-0}" > $Q/state/running
    ev "START $id gpu$G pid ${pid:-?} (left $(count_left))"; lastwhy=""
    # S2: keep the per-GPU slot lock until the new python process is counted by ours() (or the hold limit), instead of a fixed 42 s
    if [ -n "${EVALQ_FAKE_OURS:-}" ]; then sleep 2; else hmax=${EVALQ_HOLD_MAX:-180}; w=0
      while [ $w -lt $hmax ] && [ "$(ours $G)" -le "$o0" ] && [ -d /proc/${pid:-0} ]; do sleep 2; w=$((w+2)); done
      [ "$(ours $G)" -gt "$o0" ] && ev "HOLD released after ${w}s (python counted on gpu$G)" || ev "WARN HOLD released after ${w}s without a new python process on gpu$G (job ended or hold limit)"; fi
    flock -u 9; exec 9>&-
    while [ -n "${pid:-}" ] && [ -d /proc/$pid ]; do sleep 10; done
    dt=$(( $(date +%s) - t0 ))
    if done_job $id; then ev "OK $id ${dt}s gpu$G"; else echo $(( $(nfail $id) + 1 )) > $Q/fail/$id; ev "FAILED $id ${dt}s gpu$G tb=$(grep -a -c Traceback $Q/logs/$id.log 2>/dev/null) | $(grep -a -h 'Error' $Q/logs/$id.log 2>/dev/null | tail -1 | cut -c1-200)"; fi
    rm -f $Q/state/running; sleep 5
  done; }
case "${1:-}" in run) cmd_run;; add) cmd_add "$2";; status) cmd_status;; notes) cmd_notes;; *) echo "usage: evalq.sh run|add <file>|status";; esac
