#!/usr/bin/env python3
"""subst.py -- automatic replacement of performance-invalid runs by the fixed table of plan 3.2b (written 2026-12-21 evening on the main thread's order). 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Loop (every 120 s, single instance by flock); `subst.py once` = one pass; `subst.py loop`.  Inputs: tmp/g35/VALIDITY_LOG.txt (VERDICT ... => INVALID lines written by validity.py) and tmp/g35/events.txt
(lines "FAILED <run>: health ..." / "FAILED <run>: length ..." written by qctl.sh when the 3.1 health check kills a training).  Rules (fixed, from the plan table / main-thread order):
  * T1/T2 arm (net phc / msym / lsc, runs go2w_r18<net>_s3 and _s4): an invalid run is replaced by seed 5 of the same net, ONCE per arm; a second invalid run of the arm (also the replacement itself) -> log only.
  * T3 arm (fair control, runs go2w_r18a1_s1..s3): replaced by go2w_r18a1_s4, ONCE; later invalid -> log only.
  * T4 / T5 (ablations lscfix / lscnobit / lsckp and any other run) -> log only; nothing is stopped or appended.
  * Replacement row = the invalid run's queue row with only name / seed / eval key changed (reads, extra env, priority, iterations copied); before appending, `qctl.sh check` is run on both rows and the two reports must be
    identical after replacing name / seed / key (otherwise: NOT appended, alarm in the log).
  * The invalid run, if its training is still running, is stopped: kill -INT of exactly its own python pid (checked: our uid, cmdline has source.train and --run_name <run> ), state/<run>.failed is touched so the controller frees the
    slot and starts the next queued task; its checkpoints, console log, run directory and all evaluation outputs stay.  Its still-open backlog evaluation jobs (evalq) are marked skipped (fail counter 2) and the auto-appender does not add more.
Log: tmp/g35/subst/SUBST_LOG.txt, tmp/g35/events.txt, logs_console/PAUSED_FOR_USER.txt.  Stop the loop: touch tmp/g35/subst/STOP.  Test hooks (env): SUBST_G (tmp/g35 dir), SUBST_PREFIX, SUBST_DRY, SUBST_NOCHECK."""
import os, re, sys, time, subprocess, fcntl, glob
I = "/path/to/ws/gram_innov"; G = os.environ.get("SUBST_G", f"{I}/tmp/g35"); PFX = os.environ.get("SUBST_PREFIX", "go2w_r18")
DRY = os.environ.get("SUBST_DRY") == "1"; NOCHECK = os.environ.get("SUBST_NOCHECK") == "1"
SD = f"{G}/subst"; os.makedirs(SD, exist_ok=True); LOGF = f"{SD}/SUBST_LOG.txt"; STATE = f"{SD}/state.txt"; QF = f"{G}/queue.txt"; VL = f"{G}/VALIDITY_LOG.txt"; EV = f"{G}/events.txt"
PL = f"{I}/logs_console/PAUSED_FOR_USER.txt" if not os.environ.get("SUBST_G") else f"{G}/PAUSED_test.txt"
os.chdir(I)
def now(): return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def log(s):
    for f in (LOGF, EV, PL): open(f, "a").write(f"{now()} [subst] {s}\n")
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True, cwd=I)
T12 = re.compile(rf"^{PFX}(phc|msym|lsc)_s([34])$"); T3 = re.compile(rf"^{PFX}a1_s([123])$")
def state():
    return open(STATE).read().splitlines() if os.path.exists(STATE) else []
def rows():
    out = {}
    for l in open(QF):
        l = l.rstrip("\n")
        if l and not l.startswith("#"): out[l.split("|")[0]] = l
    return out
def new_row(row, seed_new):
    f = row.split("|"); f += [""] * (8 - len(f)); old_seed = f[2]
    f[0] = re.sub(r"_s\d+$", f"_s{seed_new}", f[0]); f[2] = str(seed_new); f[4] = re.sub(r"S\d+$", f"S{seed_new}", f[4])
    while f and f[-1] == "" and len(f) > 6: f.pop()
    return "|".join(f), old_seed
def norm_report(txt, run, seed, key):
    t = txt.replace(run, "RUN").replace(key, "KEY"); t = re.sub(rf"--seed {seed} ", "--seed S ", t); t = re.sub(rf"^> {seed}$", "> S", t, flags=re.M)
    t = re.sub(r"^exists already:.*$", "", t, flags=re.M); t = re.sub(r"### .*", "", t); return t.strip()
def selfcheck(orow, nrow):
    if NOCHECK: return True, "check skipped (test)"
    tmp = f"{SD}/check_rows.txt"; res = []
    for r in (orow, nrow):
        open(tmp, "w").write(r + "\n"); o = sh(f"G35_QF={tmp} timeout 110 bash {G}/qctl.sh check").stdout; res.append(o)
    f1, f2 = orow.split("|"), nrow.split("|")
    a = norm_report(res[0], f1[0], f1[2], f1[4]); b = norm_report(res[1], f2[0], f2[2], f2[4])
    return (a == b and "BAD ROW" not in a and len(a) > 50), ("identical after replacing run name / seed / key" if a == b else "reports DIFFER")
def stop_run(run):
    ps = sh("ps -u $(id -un) -o pid=,args=").stdout.splitlines(); pids = []
    for l in ps:
        p, _, args = l.strip().partition(" ")
        if "source.train" in args and f"--run_name {run} " in args and not args.startswith("timeout") and "grep" not in args: pids.append(int(p))
    if not pids: return "training not running (nothing to stop)"
    if len(pids) != 1: return f"ALARM: {len(pids)} matching pids {pids}; not killing"
    p = pids[0]; cmd = open(f"/proc/{p}/cmdline").read().replace("\0", " ")
    if f"--run_name {run} " not in cmd + " ": return "ALARM: pid cmdline check failed"
    if DRY: return f"DRY: would kill -INT {p}"
    os.kill(p, 2); open(f"{G}/state/{run}.failed", "a").close(); return f"kill -INT {p} sent (own training, cmdline checked); state/{run}.failed touched"
def skip_evals(key, run):
    n = 0; Q = f"{G}/evalq"
    if not os.path.exists(f"{Q}/jobs.txt"): return 0
    for l in open(f"{Q}/jobs.txt"):
        i = l.split("|")[0]
        if re.search(rf"_{key}\d+_", i) and not os.path.exists(f"{Q}/out/{i}.json"):
            if not DRY: os.makedirs(f"{Q}/fail", exist_ok=True); open(f"{Q}/fail/{i}", "w").write("2\n")
            n += 1
    ad = f"{Q}/autoadd_done.txt"
    if not DRY:
        with open(ad, "a") as fh:
            for r in (5000, 10000, 14500, 19000, 23499): fh.write(f"{key}{r}\n")
    return n
def trigger_list():
    seen = []
    if os.path.exists(VL):
        for l in open(VL):
            m = re.search(r" VERDICT (\S+) key=(\S+) .*=> INVALID \(([^)]*)\)", l)
            if m: seen.append((m.group(1), "validity " + m.group(3)))
    if os.path.exists(EV):
        for l in open(EV):
            m = re.search(r" FAILED (\S+): (health|length)\b", l)
            if m: seen.append((m.group(1), "3.1 health check (" + m.group(2) + ")"))
    return seen
def once():
    st = state(); R = rows()
    for run, why in trigger_list():
        if any(l.startswith(f"PROCESSED {run} ") for l in st): continue
        m1, m3 = T12.match(run), T3.match(run)
        arm = (m1.group(1) if m1 else ("a1" if m3 else None))
        open(STATE, "a").write(f"PROCESSED {run} {now()}\n"); st = state()
        if arm is None: log(f"INVALID {run} ({why}): not a T1/T2/T3 run (ablation T4/T5, replacement run, other): log only, nothing stopped or appended"); continue
        if any(l.startswith(f"ARM {arm} ") for l in st): log(f"INVALID {run} ({why}): arm {arm} already had its one replacement: log only (the arm continues with one seed fewer, plan 3.2b)"); continue
        seed_new = 4 if arm == "a1" else 5
        if run not in R: log(f"ALARM {run}: no queue row found, nothing done"); continue
        nrow, old_seed = new_row(R[run], seed_new); nname = nrow.split("|")[0]
        if nname in R: log(f"ALARM {run}: replacement row {nname} already in queue.txt; arm marked done"); open(STATE, "a").write(f"ARM {arm} {run} -> {nname} {now()}\n"); continue
        ok, txt = selfcheck(R[run], nrow)
        if not ok: log(f"ALARM {run} ({why}): replacement {nname} NOT appended, self-check failed: {txt}"); open(STATE, "a").write(f"SELFCHECK_FAILED {run} {now()}\n"); continue
        if not DRY:
            with open(QF, "a") as fh: fh.write(nrow + "\n")
        open(STATE, "a").write(f"ARM {arm} {run} -> {nname} {now()}\n")
        log(f"INVALID {run} ({why}): replacement appended to queue.txt: {nrow} | self-check: {txt}" + (" [DRY: not written]" if DRY else ""))
        key = R[run].split("|")[4]; log(f"stop {run}: {stop_run(run)}; backlog eval jobs marked skipped: {skip_evals(key, run)}; checkpoints, console log and existing evaluation outputs are kept")
def loop():
    lk = open(f"{SD}/subst.lock", "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print("already running"); return
    open(f"{SD}/subst.pid", "w").write(str(os.getpid())); log("loop started")
    while not os.path.exists(f"{SD}/STOP"):
        try: once()
        except Exception as ex: log(f"ALARM exception in pass: {ex!r}")
        time.sleep(120)
if __name__ == "__main__": (loop if sys.argv[1] == "loop" else once)()
