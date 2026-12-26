#!/usr/bin/env python3
"""p2_auto.py -- B4 phase-2 gate (code_review_b4 M1 / M4 / M2).  Loop every 120 s, one instance.  It 【运行前需自行设置：把占位符 /path/to/ws、gram_py311_env 换成自己的值】
  A. waits until the 16 simulation test jobs (EQP2_OFF_*, EQP2_D0_MSYM_fa0, EQM1_*) are finished; a job that failed twice stops everything (note written, nothing queued);
  B. runs m1_check.py (bitwise, counts only): any FAIL -> stop, NOT queued; all pass -> M4 re-check (diff of the two trees = exactly ca_eval.py + flag_edit.py, md5 list of the copy unchanged);
  C. then adds the 140 phase-2 jobs (b4_phase2_draft_jobs.txt, all EVQ_CODE = copy tree) to the evalq queue;
  D. when all 140 are finished: M4 diff again + m2_check.py check; writes tmp/g35/b4_patch/P2_FINAL_REPORT.txt; jobs that fail M2 are listed in M2_RERUN.txt (to be re-run unchanged).
Everything is logged in tmp/g35/b4_patch/p2_auto.log and in logs_console/PAUSED_FOR_USER.txt.  Stop: touch tmp/g35/b4_patch/p2_auto.STOP.  No success rate is ever read."""
import os, sys, time, subprocess, fcntl, hashlib
I = "/path/to/ws/gram_innov"; B = f"{I}/tmp/g35/b4_patch"; Q = f"{I}/tmp/g35/evalq"; PY = "/path/to/ws/gram_compatibility/envs/gram_py311_env/bin/python"
os.chdir(I); LOGP = f"{B}/p2_auto.log"; PAUSE = f"{I}/logs_console/PAUSED_FOR_USER.txt"
lk = open(f"{B}/p2_auto.lock", "w")
try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit(0)
def log(s):
    t = time.strftime("%Y-%m-%dT%H:%M:%S%z"); open(LOGP, "a").write(f"{t} {s}\n"); open(PAUSE, "a").write(f"{t} [p2_auto] {s}\n")
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True, cwd=I)
def done(i): return os.path.exists(f"{Q}/out/{i}.json")
def failed(i):
    try: return int(open(f"{Q}/fail/{i}").read().strip() or 0) >= 2
    except Exception: return False
def ids(prefixes):
    return [l.split("|")[0] for l in open(f"{Q}/jobs.txt") if l.split("|")[0].startswith(prefixes)]
def m4():
    d = sh("cd code && diff -rq -x __pycache__ -x '*.bak*' gram_w gram_w_b4p").stdout.strip().splitlines()
    exp = ["Files gram_w/source/ca_eval.py and gram_w_b4p/source/ca_eval.py differ", "Only in gram_w_b4p/source: flag_edit.py"]
    cur = sh("cd code && find gram_w_b4p -name '*.py' ! -path '*__pycache__*' | sort | xargs md5sum").stdout
    ref = open(f"{B}/COPYTREE_PY_MD5.txt").read()
    ok = sorted(d) == sorted(exp) and cur == ref
    return ok, f"diff lines {len(d)} (expected 2, only ca_eval.py + flag_edit.py), copy-tree .py md5 list {'unchanged' if cur == ref else 'CHANGED'}"
def main():
    st = f"{B}/p2_auto.state"; s = open(st).read().strip() if os.path.exists(st) else "A"
    log(f"start, state {s}")
    while not os.path.exists(f"{B}/p2_auto.STOP"):
        if s == "A":
            T = ids(("EQP2_OFF_", "EQP2_D0_", "EQM1_")); 
            if any(failed(i) for i in T): log(f"STOP: test job failed twice: {[i for i in T if failed(i)]}; nothing queued"); s = "HALT"
            elif T and all(done(i) for i in T) and len(T) == 16:
                r = sh(f"{PY} -I {B}/m1_check.py"); log("M1 check output: " + " || ".join(x.strip() for x in r.stdout.splitlines() if x.strip().startswith(("PASS", "FAIL", "RESULT"))))
                ok4, t4 = m4(); log(f"M4 re-check: {t4}")
                if r.returncode == 0 and ok4:
                    log("M1 and M4 pass -> adding the 140 phase-2 jobs"); log(sh(f"bash {Q}/evalq.sh add {B}/b4_phase2_draft_jobs.txt").stdout.strip()); s = "B"
                else: log("M1 or M4 NOT passed -> phase-2 jobs NOT queued; waiting for the main thread"); s = "HALT"
        elif s == "B":
            T = ids(("EQ_B4P_",))
            if len(T) >= 140 and all(done(i) or failed(i) for i in T):
                ok4, t4 = m4(); r = sh(f"{PY} -I {B}/m2_check.py check B4P_flags"); log(f"all phase-2 jobs finished. M4 re-check: {t4}. M2: {r.stdout.strip()}")
                nf = [i for i in T if failed(i)]
                open(f"{B}/P2_FINAL_REPORT.txt", "w").write(f"phase 2 finished {time.strftime('%F %T')}\nM4: {t4}\nM2: {r.stdout.strip()}\nfailed-twice jobs: {nf}\nsee M2_REPORT.txt, M2_RERUN.txt, P2_SIM_TESTS.txt\n"); s = "DONE"
        open(st, "w").write(s)
        if s in ("HALT", "DONE"): break
        time.sleep(120)
    log(f"exit, state {s}")
main()
