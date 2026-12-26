#!/bin/bash
# STATUS_ONEPAGE.sh -- one command, whole picture of the g35 closing experiments.   Use:  cd /path/to/ws/gram_innov && bash tmp/g35/STATUS_ONEPAGE.sh   (add | less if long)  # 运行前需自行设置：把占位符 /path/to/ws、/path/to/datadisk、SERVER_USER、gram_py311_env 换成自己的值
# Prints no evaluation success rate of any class: only run states, counts, the no-fault-class verdict lines of validity.py, counts of the bitwise tests.
I=/path/to/ws/gram_innov; G=$I/tmp/g35; PY=/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python; cd $I
echo "=========== g35 STATUS $(date -Is) ==========="
echo; echo "--- 1. loops (alive = yes/NO)"
chk() { p=$(cat "$2" 2>/dev/null | awk '{print $1}'); if [ -n "$p" ] && [ -d /proc/$p ] && tr "\0" " " < /proc/$p/cmdline | grep -q "$3"; then echo "  $1: yes (pid $p)"; else n=$(ps -u SERVER_USER -o args= | grep -v "grep\|bash -c" | grep -c "$3"); [ "$n" -ge 1 ] && echo "  $1: yes (no pid file)" || echo "  $1: NO  <== $4"; fi; }
chk "controller qctl.sh ctl      " $G/ctl.pid "qctl.sh ctl" "restart: cd $I; setsid nohup bash tmp/g35/qctl.sh ctl > logs_console/g35ctl.out 2>&1 < /dev/null &"
chk "backlog eval runner         " $G/evalq/runner.pid "evalq.sh run" "see RESTART_NOTES_ALL.txt"
chk "validity watcher            " $G/validity/vloop.pid "vloop.sh" "see RESTART_NOTES_ALL.txt"
chk "auto-appender (B3)          " /nonexistent "evalq/autoadd.py loop" "see RESTART_NOTES_ALL.txt"
chk "backup 30 min               " $G/bk30/bk30.pid "bk30.sh loop" "see RESTART_NOTES_ALL.txt"
chk "replacement loop (subst)    " $G/subst/subst.pid "subst.py loop" "see RESTART_NOTES_ALL.txt"
chk "switch check (A1/ablations) " $G/swcheck/swcheck.pid "swcheck.py loop" "see RESTART_NOTES_ALL.txt"
chk "watchdog                    " $G/watchdog.pid "watchdog.py loop" "see RESTART_NOTES_ALL.txt"
echo "  watchdog heartbeat: $(cat $G/watchdog_heartbeat.txt 2>/dev/null)   B4 gate (p2_auto) state: $(cat $G/b4_patch/p2_auto.state 2>/dev/null)"
echo; echo "--- 2. trainings (watch.txt, written by the controller every 30 s)"; grep -v "^==" $G/watch.txt | sed 's/ reward=.*eplen=/ eplen=/; s/ tb=\([0-9]*\).*/ tb=\1/' | cut -c1-170
echo; echo "--- 3. training queue order and estimate (3 slots; speed = measured s/iteration of the running runs, 2.0 default)"
$PY - <<'P'
import os, re, time, datetime
G = "/path/to/ws/gram_innov/tmp/g35"; I = "/path/to/ws/gram_innov"; now = time.time()
rows = [l.rstrip("\n").split("|") for l in open(f"{G}/queue.txt") if l.strip() and not l.startswith("#")]
def st(r):
    for e, n in ((".done", "done"), (".failed", "failed"), (".skipped", "skipped"), (".started", "active")):
        if os.path.exists(f"{G}/state/{r}{e}"): return n
    return "queued"
def it(r):
    try:
        t = open(f"{I}/runs/_console/{r}.log", errors="replace").read()[-20000:]; m = re.findall(r"Learning iteration (\d+)/", t); return int(m[-1]) if m else 0
    except Exception: return 0
free = []; rates = []; q = []
for f in rows:
    r, it_n = f[0], int(f[3]); s = st(r); prio = int(f[7]) if len(f) > 7 and f[7] else 50
    if s == "active":
        i = it(r); t0 = os.path.getmtime(f"{G}/state/{r}.started"); el = now - t0; rate = el / max(i, 1); rates.append(rate)
        free.append((now + (it_n - i) * rate, r))
    elif s == "queued": q.append((prio, len(q), r, it_n))
rate = (sum(rates) / len(rates)) if rates else 2.0
q.sort(); fin = sorted(x[0] for x in free)
while len(fin) < 3: fin.append(now)
print("  measured s/iteration of active runs: %s -> using %.2f" % (", ".join("%.2f" % x for x in rates), rate))
for r in sorted(free): print("  running  %-22s est. finish %s" % (r[1], datetime.datetime.fromtimestamp(r[0]).strftime("%m-%d %H:%M")))
last = now
for prio, _, r, n in q:
    fin.sort(); s0 = fin.pop(0); e = s0 + n * rate; fin.append(e); last = max(last, e)
    print("  queued   %-22s prio %3d start ~%s finish ~%s" % (r, prio, datetime.datetime.fromtimestamp(s0).strftime("%m-%d %H:%M"), datetime.datetime.fromtimestamp(e).strftime("%m-%d %H:%M")))
print("  ALL TRAININGS DONE (estimate, evaluation of the last read points ~1 h later): %s" % datetime.datetime.fromtimestamp(max([last] + [x[0] for x in free])).strftime("%Y-%m-%d %H:%M"))
P
echo; echo "--- 4. validity verdicts (VALIDITY_LOG.txt; no-fault class only) and replacements"
grep -a "VERDICT\|PENDING_MANUAL\|NO_VERDICT" $G/VALIDITY_LOG.txt | sed 's/^\([^ ]*\) \(VERDICT\|PENDING_MANUAL\|NO_VERDICT\) \(\S*\) key=\(\S*\).*none_class=\([0-9.]*\).*=> \(.*\) |.*/  \1 \2 \3 \4 none=\5 => \6/' | cut -c1-200
echo "  replacement log (subst/SUBST_LOG.txt):"; tail -6 $G/subst/SUBST_LOG.txt 2>/dev/null | cut -c1-220 | sed 's/^/    /'
echo "  switch checks:"; grep -a "SWITCHCHECK" $G/events.txt | cut -c1-200 | sed 's/^/    /'; echo "    (none yet = no A1 / ablation training has started)" | grep -q . && [ -z "$(grep -a SWITCHCHECK $G/events.txt)" ] && echo "    (none yet: no A1 / ablation training has started)"
echo; echo "--- 5. backlog evaluations (evalq) and gate"
bash $G/evalq/evalq.sh status 2>/dev/null | head -14 | cut -c1-200
echo "  jobs done $(ls $G/evalq/out/*.json 2>/dev/null | wc -l); last 3 events:"; grep -v "WAIT\|HOLD" $G/evalq/events.txt | tail -3 | cut -c1-140 | sed 's/^/    /'
echo "  B7 test-set gate: $([ -f $G/D3A_DONE ] && echo OPEN-D3A_DONE-exists || echo CLOSED-no-D3A_DONE)  | B4 simulation tests: $(grep -a RESULT $G/b4_patch/P2_SIM_TESTS.txt 2>/dev/null | tail -1) | corrected (d): $(grep -a RESULT $G/b4_patch/P2_M1D2_TESTS.txt 2>/dev/null | tail -1)"
echo; echo "--- 6. backup and disks"
tail -2 $G/bk30/BACKUP30_LOG.txt 2>/dev/null | cut -c1-200 | sed 's/^/  /'; echo "  free: system disk $(df -h /home | tail -1 | awk '{print $4}') (limit 150 GB), data disk $(df -h /path/to/datadisk | tail -1 | awk '{print $4}')"
echo; echo "--- 7. ALARMS (last 8 lines containing ALARM, watchdog + others today)"
grep -a "ALARM" $G/WATCHDOG_LOG.txt $G/swcheck/*.txt $G/subst/SUBST_LOG.txt 2>/dev/null | tail -8 | cut -c1-240 | sed 's/^/  /'; grep -a "ALARM" $I/logs_console/PAUSED_FOR_USER.txt | tail -4 | cut -c1-240 | sed 's/^/  /'
echo; echo "=========== end ==========="
