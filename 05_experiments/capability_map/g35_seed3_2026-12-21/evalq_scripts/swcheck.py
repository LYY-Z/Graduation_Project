#!/usr/bin/env python3
"""swcheck.py -- automatic switch check of the A1 fair-control and ablation trainings (12-21 evening, main-thread order).  Loop every 60 s (single instance), `swcheck.py once` = one pass. 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
For every run in queue.txt whose console log already shows "Learning iteration" (model built, training running) and which has not been checked yet, the log must contain its required marker lines:
  go2w_r18a1_s*      : "[RAW30]" line, "[STYPE]" line, and in the "Context Actor MLP" print the first Linear with in_features=83   (A1 = mirror-average + raw 30-dim context + per-type sigma)
  go2w_r18lscfix_s*  : "[LSFIX] GRAM_LS_FIXED=1" line         go2w_r18lscnobit_s*: "[LS] GRAM_LS_NOBIT=1" line
  go2w_r18lsckp_s*   : echo line GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25 in the first 120 log lines (the training environment echo)
Result -> tmp/g35/events.txt "SWITCHCHECK <run> OK ..." ; any marker missing -> "SWITCHCHECK <run> FAIL missing: ..." and the training is stopped at once (kill -INT of its own python pid, name-checked, state/<run>.failed touched), alarm in
logs_console/PAUSED_FOR_USER.txt; the run is listed in tmp/g35/swcheck/failed.txt (watchdog.py never re-runs these, subst.py does not replace them).  Test hooks: SWC_G, SWC_CONS, SWC_DRY."""
import os, re, sys, time, fcntl, subprocess
I = "/path/to/ws/gram_innov"; G = os.environ.get("SWC_G", f"{I}/tmp/g35"); CONS = os.environ.get("SWC_CONS", f"{I}/runs/_console"); DRY = os.environ.get("SWC_DRY") == "1"
SD = f"{G}/swcheck"; os.makedirs(SD, exist_ok=True); STATE = f"{SD}/state.txt"; FAILED = f"{SD}/failed.txt"; EV = f"{G}/events.txt"
PL = f"{I}/logs_console/PAUSED_FOR_USER.txt" if not os.environ.get("SWC_G") else f"{G}/PAUSED_test.txt"
def now(): return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def say(s, pl=False):
    open(EV, "a").write(f"{now()} {s}\n")
    if pl: open(PL, "a").write(f"{now()} [swcheck] {s}\n")
def need(run, txt):
    """returns list of missing marker descriptions (empty = all present)"""
    head = "\n".join(txt.splitlines()[:120]); miss = []
    if re.match(r".*go2w_r18a1_s\d+$", run) or "r18a1_" in run:
        if not re.search(r"^\[RAW30\] GRAM_ACT_RAW30=1", txt, re.M): miss.append("[RAW30] line")
        if not re.search(r"^\[STYPE\] GRAM_SIGMA_TYPE=1", txt, re.M): miss.append("[STYPE] line")
        if not re.search(r"Context Actor MLP: Sequential\(\s*\n\s*\(0\): Linear\(in_features=83,", txt): miss.append("Context Actor MLP first Linear in_features=83")
    elif "r18lscfix_" in run:
        if not re.search(r"^\[LSFIX\] GRAM_LS_FIXED=1", txt, re.M): miss.append("[LSFIX] GRAM_LS_FIXED=1 line")
    elif "r18lscnobit_" in run:
        if not re.search(r"^\[LS\] GRAM_LS_NOBIT=1", txt, re.M): miss.append("[LS] GRAM_LS_NOBIT=1 line")
    elif "r18lsckp_" in run:
        if not re.search(r"^GRAM_FF_KP=0\.25,0\.20,0\.20,0\.10,0\.25$", head, re.M): miss.append("env echo GRAM_FF_KP=0.25,0.20,0.20,0.10,0.25")
    return miss
def stop_run(run):
    ps = subprocess.run("ps -u $(id -un) -o pid=,args=", shell=True, capture_output=True, text=True).stdout.splitlines(); pids = []
    for l in ps:
        p, _, a = l.strip().partition(" ")
        if "source.train" in a and f"--run_name {run} " in a and not a.startswith("timeout"): pids.append(int(p))
    if len(pids) != 1: return f"ALARM: {len(pids)} matching training pids {pids}, nothing killed"
    cmd = open(f"/proc/{pids[0]}/cmdline").read().replace("\0", " ")
    if f"--run_name {run} " not in cmd + " ": return "ALARM: cmdline check failed"
    if DRY: return f"DRY would kill -INT {pids[0]}"
    os.kill(pids[0], 2); os.makedirs(f"{G}/state", exist_ok=True); open(f"{G}/state/{run}.failed", "a").close(); return f"kill -INT {pids[0]} (own training) sent, state/{run}.failed touched"
def once():
    done = open(STATE).read().split() if os.path.exists(STATE) else []
    for l in open(f"{G}/queue.txt"):
        if not l.strip() or l.startswith("#"): continue
        run = l.split("|")[0]
        if run in done or not re.search(r"r18(a1|lscfix|lscnobit|lsckp)_", run): continue
        L = f"{CONS}/{run}.log"
        if not os.path.exists(L): continue
        txt = open(L, errors="replace").read()
        if "Learning iteration" not in txt: continue
        miss = need(run, txt); open(STATE, "a").write(run + "\n")
        if not miss: say(f"SWITCHCHECK {run} OK (all required switch markers found in the log)")
        else:
            open(FAILED, "a").write(run + "\n")
            say(f"SWITCHCHECK {run} FAIL missing: {'; '.join(miss)} -> training stopped: {stop_run(run)}", pl=True)
def loop():
    lk = open(f"{SD}/swcheck.lock", "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("already running"); return
    open(f"{SD}/swcheck.pid", "w").write(str(os.getpid()))
    while not os.path.exists(f"{SD}/STOP"):
        try: once()
        except Exception as ex: say(f"ALARM swcheck exception {ex!r}")
        time.sleep(60)
if __name__ == "__main__": (loop if sys.argv[1] == "loop" else once)()
