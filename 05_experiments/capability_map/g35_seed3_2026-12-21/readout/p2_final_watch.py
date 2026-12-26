#!/usr/bin/env python3
"""p2_final_watch.py -- B4 phase-2 wrap-up (the original gate p2_auto.py is at HALT, so its step D never runs). 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Waits until all 140 EQ_B4P_* backlog jobs are finished (or failed twice), then: (1) re-compares the copy tree with the live eval tree (same check as p2_auto.m4),
(2) runs the existing tmp/g35/b4_patch/m2_check.py on the flag jobs, (3) checks the logs of the 14 MSYM lag/false-alarm/detector jobs, and writes
tmp/g35/b4_patch/P2_FINAL_REPORT.txt.  No success rate is read or printed.  Single instance (flock).  Stop: touch tmp/g35/readout/p2_final.STOP"""
import os, sys, time, subprocess, fcntl, shutil
I = os.environ.get("RO_ROOT", "/path/to/ws/gram_innov"); os.chdir(I)
B = f"{I}/tmp/g35/b4_patch"; Q = f"{I}/tmp/g35/evalq"; R = f"{I}/tmp/g35/readout"; PY = sys.executable
lk = open(f"{R}/p2_final.lock", "w")
try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: print("another instance holds the lock"); sys.exit(0)
def log(s): print(time.strftime("%Y-%m-%dT%H:%M:%S%z"), s, flush=True)
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True, cwd=I)
def jobs():
    d = {}
    for l in open(f"{Q}/jobs.txt", errors="replace"):
        f = l.rstrip("\n").split("|")
        if len(f) >= 9 and f[0].startswith("EQ_B4P_"): d[f[0]] = f
    return d
def done(i): return os.path.exists(f"{Q}/out/{i}.json") and os.path.exists(f"{Q}/out/{i}.npz")
def failed(i):
    try: return int(open(f"{Q}/fail/{i}").read().strip() or 0) >= 2
    except Exception: return False
def m4():
    d = sh("cd code && diff -rq -x __pycache__ -x '*.bak*' gram_w gram_w_b4p").stdout.strip().splitlines()
    exp = ["Files gram_w/source/ca_eval.py and gram_w_b4p/source/ca_eval.py differ", "Only in gram_w_b4p/source: flag_edit.py"]
    cur = sh("cd code && find gram_w_b4p -name '*.py' ! -path '*__pycache__*' | sort | xargs md5sum").stdout
    ref = open(f"{B}/COPYTREE_PY_MD5.txt").read()
    ok = sorted(d) == sorted(exp) and cur == ref
    return ok, f"diff lines {len(d)} (expected 2: ca_eval.py differs + flag_edit.py only in copy); copy-tree .py md5 list {'unchanged' if cur == ref else 'CHANGED'}" + ("" if sorted(d) == sorted(exp) else " | diff: " + " ; ".join(d))
log("start")
while True:
    if os.path.exists(f"{R}/p2_final.STOP"): log("STOP file"); sys.exit(0)
    J = jobs(); nd = sum(done(i) for i in J); nf = [i for i in J if not done(i) and failed(i)]
    if len(J) >= 140 and nd + len(nf) == len(J): break
    log(f"waiting: {nd}/{len(J)} done, {len(nf)} failed twice"); time.sleep(120)
time.sleep(30)
ok4, t4 = m4(); log(f"M4: {t4}")
if os.path.exists(f"{B}/M2_REPORT.txt") and not os.path.exists(f"{R}/M2_REPORT.before_p2final.txt"): shutil.copy(f"{B}/M2_REPORT.txt", f"{R}/M2_REPORT.before_p2final.txt")
r = sh(f"{PY} -I {B}/m2_check.py check B4P_flags"); log(f"M2: {r.stdout.strip()} {r.stderr.strip()[-300:]}")
m2_ok = r.returncode == 0
bad = []; nm = 0
for i, f in J.items():
    if "_MSYM_R18" not in i or "W_FLAG_" in f[4]: continue
    nm += 1; p = f"{Q}/logs/{i}.log"
    if not done(i) or not os.path.exists(p): bad.append(f"{i}: output or log missing"); continue
    L = open(p, errors="replace").read()
    why = []
    if "Traceback" in L: why.append("Traceback")
    if f"code/gram_w_b4p" not in f[4]: why.append("not the copy tree")
    if "W_P0_MAVG_DEP=1" not in f[4]: why.append("job line lacks W_P0_MAVG_DEP=1")
    if why: bad.append(f"{i}: {', '.join(why)}")
nflag = sum("W_FLAG_" in f[4] for f in J.values())
verdict = "PASS" if (ok4 and m2_ok and not bad and not nf and nflag == 126 and nm == 14) else "NOT PASSED"
with open(f"{B}/P2_FINAL_REPORT.txt", "w") as fh:
    fh.write(f"phase 2 wrap-up {time.strftime('%F %T')} (written by tmp/g35/readout/p2_final_watch.py; no success rate read)\n"
             f"RESULT: {verdict}\njobs: {len(J)} (flag {nflag}, MSYM lag/fa/det {nm}); finished {nd}; failed twice {nf}\n"
             f"M4 (copy tree re-compare): {'PASS' if ok4 else 'FAIL'} - {t4}\nM2 (per-job log check, flag jobs): {r.stdout.strip()}\n"
             f"MSYM lag/fa/det log check: {nm - len(bad)}/{nm} ok {bad}\nsee also tmp/g35/b4_patch/M2_REPORT.txt and M2_RERUN.txt\n")
log(f"written P2_FINAL_REPORT.txt: {verdict}")
