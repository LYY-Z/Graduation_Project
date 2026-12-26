#!/usr/bin/env python3
"""watchdog.py -- keeps the g35 closing-experiment machinery running without the local session (12-21 evening, main-thread order).  Loop: full pass every 5 min, notes pointer every minute (`watchdog.py loop`, single instance by flock; `once` = one pass). 【运行前需自行设置：把占位符 /path/to/ws、/path/to/datadisk、gram_py311_env、/path/to/home 换成自己的值】
A. loops / processes (restart = the documented restart command; never twice the same, max 3 restarts per component and hour, then ALARM only; never restarted when its STOP file exists):
     AUTO-RESTART : controller (qctl.sh ctl; safe: running tasks are recognised by state/<run>.started + live monitor/training, a run dir that exists is never overwritten), backlog eval runner (evalq.sh run; adopts a live job),
                    validity watcher (vloop.sh), auto-appender (autoadd.py loop), backup loop (bk30.sh loop), replacement loop (subst.py loop), switch-check loop (swcheck.py loop), B4 gate (p2_auto.py, only while its state is A or B)
     ALARM ONLY   : training monitors (qctl.sh mon <run>: a restart would re-launch the training), stalled training logs (no output for 20 min), the 15-min local-driven bk35 copy, disk (system disk < 150 GB, data disk < 50 GB)
B. technical training crash (plan 3.2b: "same seed re-run"): events.txt shows FAILED ...: model_N.pt not written / ended without model / LOST for a queue run that was NOT stopped on purpose (subst.py or swcheck.py) -> if no read-point
   evaluation line of the run was queued yet and it was not re-run before: run directory and console log are renamed *.crash1 (never deleted), state/<run>.* markers are removed, so the controller starts it again from scratch
   (same row = same seed).  A second crash, or a crash after read points were queued (the monitor would skip re-queuing them) -> ALARM only.
Log: tmp/g35/WATCHDOG_LOG.txt (+ logs_console/PAUSED_FOR_USER.txt for alarms and restarts).  Heartbeat: tmp/g35/watchdog_heartbeat.txt.  Stop: touch tmp/g35/watchdog.STOP.  Test hooks: WD_G, WD_RUNS, WD_CONS, WD_QS, WD_DRY."""
import os, re, sys, time, json, glob, fcntl, subprocess, shutil
I = "/path/to/ws/gram_innov"; G = os.environ.get("WD_G", f"{I}/tmp/g35"); RUNS = os.environ.get("WD_RUNS", f"{I}/runs/unitree_go2w_custom"); CONS = os.environ.get("WD_CONS", f"{I}/runs/_console")
QS = os.environ.get("WD_QS", f"{I}/results/p0/QUEUE_STATUS.txt"); DRY = os.environ.get("WD_DRY") == "1"; TEST = bool(os.environ.get("WD_G"))
PY = "/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python"
LOGF = f"{G}/WATCHDOG_LOG.txt"; ST = f"{G}/watchdog_state.json"; PL = f"{I}/logs_console/PAUSED_FOR_USER.txt" if not TEST else f"{G}/PAUSED_test.txt"; EV = f"{G}/events.txt"
def now(): return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def log(s, pl=False, alarm=False):
    line = f"{now()} {'ALARM ' if alarm else ''}{s}\n"; open(LOGF, "a").write(line)
    if pl or alarm: open(PL, "a").write(f"{now()} [watchdog] {'ALARM ' if alarm else ''}{s}\n")
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True, cwd=I)
def load():
    try: return json.load(open(ST))
    except Exception: return {"restarts": {}, "events_seen": 0, "rerun": {}, "alarmed": {}}
def save(s): json.dump(s, open(ST, "w"))
def ps_lines(): return [l.strip() for l in sh("ps -u $(id -un) -o pid=,args=").stdout.splitlines()]
def alive_needle(needle): return [l for l in ps_lines() if needle in l and "watchdog.py" not in l and " grep " not in l and "bash -c" not in l]
def pid_ok(pidfile, needle):
    try: p = int(open(pidfile).read().strip().split()[0]); return needle in open(f"/proc/{p}/cmdline").read().replace("\0", " ")
    except Exception: return False
C = lambda *a: " ".join(a)
COMP = [  # name, pidfile (or None), needle, stopfile, restart command, auto
    ("controller", f"{G}/ctl.pid", "qctl.sh ctl", f"{G}/STOP", f"cd {I}; setsid nohup bash tmp/g35/qctl.sh ctl > logs_console/g35ctl.out 2>&1 < /dev/null &", True),
    ("evalq-runner", f"{G}/evalq/runner.pid", "evalq.sh run", f"{G}/evalq/STOP", f"cd {I}; setsid nohup bash tmp/g35/evalq/evalq.sh run > tmp/g35/evalq/runner.out 2>&1 < /dev/null &", True),
    ("validity-watcher", f"{G}/validity/vloop.pid", "vloop.sh", f"{G}/validity/STOP", f"cd {I}; setsid nohup bash tmp/g35/validity/vloop.sh > tmp/g35/validity/vloop.out 2>&1 < /dev/null &", True),
    ("auto-appender", None, "evalq/autoadd.py loop", f"{G}/evalq/STOP_AUTOADD", f"cd {I}; setsid nohup {PY} tmp/g35/evalq/autoadd.py loop > tmp/g35/evalq/autoadd.out 2>&1 < /dev/null &", True),
    ("backup-30min", f"{G}/bk30/bk30.pid", "bk30.sh loop", f"{G}/bk30/STOP", f"cd {I}; setsid nohup bash tmp/g35/bk30/bk30.sh loop > tmp/g35/bk30/bk30.out 2>&1 < /dev/null &", True),
    ("replacement-loop", f"{G}/subst/subst.pid", "subst.py loop", f"{G}/subst/STOP", f"cd {I}; setsid nohup {PY} tmp/g35/subst.py loop > tmp/g35/subst/loop.out 2>&1 < /dev/null &", True),
    ("switch-check", f"{G}/swcheck/swcheck.pid", "swcheck.py loop", f"{G}/swcheck/STOP", f"cd {I}; setsid nohup {PY} tmp/g35/swcheck.py loop > tmp/g35/swcheck.out 2>&1 < /dev/null &", True),
]
def components(s):
    if TEST: return   # test trees never touch the real components
    t = time.time()
    for name, pf, needle, stopf, cmd, auto in COMP:
        if (pf and pid_ok(pf, needle)) or alive_needle(needle): s["alarmed"].pop(name, None); continue
        if os.path.exists(stopf): continue    # stopped on purpose
        rs = [x for x in s["restarts"].get(name, []) if t - x < 3600]
        if len(rs) >= 3: 
            if not s["alarmed"].get(name): log(f"{name} is DOWN and was already restarted 3 times in the last hour: NOT restarting", alarm=True); s["alarmed"][name] = 1
            continue
        if DRY: log(f"DRY: {name} down, would run: {cmd}"); continue
        r = sh(cmd); time.sleep(4); rs.append(t); s["restarts"][name] = rs
        ok = bool((pf and pid_ok(pf, needle)) or alive_needle(needle)); log(f"{name} was DOWN -> restarted ({'now alive' if ok else 'STILL NOT ALIVE'}): {cmd.split('; ')[-1][:120]}", pl=True, alarm=not ok)
    # B4 gate: only while waiting
    stt = f"{G}/b4_patch/p2_auto.state"
    if os.path.exists(stt) and open(stt).read().strip() in ("A", "B") and not alive_needle("p2_auto.py") and not os.path.exists(f"{G}/b4_patch/p2_auto.STOP"):
        if not DRY: sh(f"cd {I}; setsid nohup {PY} tmp/g35/b4_patch/p2_auto.py > tmp/g35/b4_patch/p2_auto.out 2>&1 < /dev/null &")
        log("B4 gate (p2_auto.py) was down while waiting: restarted", pl=True)
def queue_rows():
    out = []
    for l in open(f"{G}/queue.txt"):
        l = l.rstrip("\n")
        if l and not l.startswith("#"): out.append(l.split("|"))
    return out
def alarms_only(s):
    for f in queue_rows():
        run = f[0]; stt = f"{G}/state/{run}"
        if not os.path.exists(stt + ".started") or any(os.path.exists(stt + e) for e in (".done", ".failed", ".skipped")): continue
        tr = [l for l in alive_needle(f"--run_name {run} ") if "source.train" in l and "timeout" not in l.split(" ", 1)[1][:8]]
        mon_ok = pid_ok(stt + ".mon", f"qctl.sh mon {run} ")
        if tr and not mon_ok and not s["alarmed"].get("mon_" + run): log(f"training {run} is running but its monitor (qctl.sh mon {run}) is gone: health / read-point queueing for it has STOPPED; a restart would relaunch the training -> manual decision needed", alarm=True); s["alarmed"]["mon_" + run] = 1
        L = f"{CONS}/{run}.log"
        if tr and os.path.exists(L) and time.time() - os.path.getmtime(L) > 1200 and not s["alarmed"].get("stall_" + run): log(f"training {run}: console log not written for {int((time.time() - os.path.getmtime(L)) / 60)} min (stalled?)", alarm=True); s["alarmed"]["stall_" + run] = 1
        if tr and os.path.exists(L) and time.time() - os.path.getmtime(L) < 600: s["alarmed"].pop("stall_" + run, None)
    for path, lim, nm in ((I, 150, "system/data disk of the work tree"), ("/path/to/home", 150, "system disk"), ("/path/to/datadisk", 50, "data disk")):
        try:
            fr = shutil.disk_usage(path).free / 1e9
            if fr < lim and not s["alarmed"].get("disk_" + path): log(f"{nm} ({path}) has only {fr:.0f} GB free (limit {lim})", alarm=True); s["alarmed"]["disk_" + path] = 1
            if fr >= lim + 10: s["alarmed"].pop("disk_" + path, None)
        except Exception: pass
def reruns(s):
    if not os.path.exists(EV): return
    lines = open(EV, errors="replace").read().splitlines(); n0 = s.get("events_seen", 0)
    if n0 == 0 and not s.get("init"): s["init"] = 1; s["events_seen"] = len(lines); return   # history before the first start is not re-judged
    new = lines[n0:]; s["events_seen"] = len(lines)
    skip = set()
    for f in (f"{G}/subst/state.txt",):
        if os.path.exists(f): skip |= {l.split()[1] for l in open(f) if l.startswith("PROCESSED ")}
    if os.path.exists(f"{G}/swcheck/failed.txt"): skip |= set(open(f"{G}/swcheck/failed.txt").read().split())
    rows = {f[0]: f for f in queue_rows()}
    for l in new:
        m = re.search(r" (FAILED|LOST) (\S+?):? (.*)", l)
        if not m: continue
        kind, run, rest = m.groups()
        if "[subst]" in l or "[watchdog]" in l or run not in rows: continue
        if not (kind == "LOST" or re.search(r"model_\d+\.pt not written|ended without", rest)): continue   # health / length / bad row: performance or config, not technical
        if run in skip: log(f"{run}: ended on purpose (replacement / switch check): no re-run"); continue
        stt = f"{G}/state/{run}"; key = rows[run][4]
        if re.search(rf"QUEUED G35 {key}\d", open(QS, errors="replace").read() if os.path.exists(QS) else ""):
            log(f"{run}: technical crash after read-point evaluations were queued (the monitor would skip re-queuing them): NO automatic re-run, manual decision (see qctl RESTART_NOTES)", alarm=True); continue
        if s["rerun"].get(run, 0) >= 1: log(f"{run}: crashed AGAIN after the one automatic same-seed re-run: ALARM only", alarm=True); continue
        if alive_needle(f"--run_name {run} "): continue
        dirs = glob.glob(f"{RUNS}/*_{run}"); old_log = f"{CONS}/{run}.log"
        if DRY: log(f"DRY: would re-run {run}: rename {dirs} and {old_log} to .crash1, remove {stt}.*"); continue
        for d in dirs: os.rename(d, d + ".crash1")
        if os.path.exists(old_log): os.rename(old_log, old_log + ".crash1")
        for e in (".started", ".failed", ".mon", ".done", ".skipped"):
            if os.path.exists(stt + e): os.remove(stt + e)
        s["rerun"][run] = 1
        log(f"{run}: technical crash ({rest[:70]}): ONE automatic same-seed re-run: run dir and console log renamed *.crash1, state markers removed; the controller starts it again from scratch when a slot is free", pl=True)
def notes_append():
    nf = f"{G}/RESTART_NOTES.txt"
    try:
        if "== EXTENDED RESTART INFO" not in open(nf).read(): open(nf, "a").write("\n== EXTENDED RESTART INFO (appended by watchdog.py): see tmp/g35/RESTART_NOTES_ALL.txt (all loops, restart commands, after-reboot steps), status in one command: bash tmp/g35/STATUS_ONEPAGE.sh\n")
    except Exception: pass
def once():
    s = load()
    for f in (components, alarms_only, reruns):
        try: f(s)
        except Exception as ex: log(f"exception in {f.__name__}: {ex!r}", alarm=True)
    notes_append(); save(s); open(f"{G}/watchdog_heartbeat.txt", "w").write(now() + "\n")
def loop():
    lk = open(f"{G}/watchdog.lock", "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("already running"); return
    open(f"{G}/watchdog.pid", "w").write(str(os.getpid())); log("watchdog started", pl=True)
    i = 0
    while not os.path.exists(f"{G}/watchdog.STOP"):
        if i % 5 == 0: once()
        else: notes_append()   # the controller rewrites RESTART_NOTES.txt every 5 min: keep the pointer to RESTART_NOTES_ALL.txt in it
        i += 1; time.sleep(60)
    log("STOP file: watchdog exits")
if __name__ == "__main__": (loop if sys.argv[1] == "loop" else once)()
