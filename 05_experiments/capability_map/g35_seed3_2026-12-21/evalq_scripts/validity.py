#!/usr/bin/env python3
"""validity.py -- mechanical validity verdict of every NEW g35 training at its 10000-iteration read point (plan v3.1, 3.2 / 3.2b). 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Run from /path/to/ws/gram_innov with the project python:   python tmp/g35/validity/validity.py scan | dry | selftest

What it decides (once per run, append-only log tmp/g35/VALIDITY_LOG.txt, flock-protected; a run that already has a VERDICT line is never judged again):
  read point  = 9999 if the queue row's READS contain 9999 (10000-iteration ablation runs), else 10000 (23500-iteration runs)  -> key <KEY><rp>
  when        = all 9 dev-set blocks G1W_<KEY><rp>_{fa0,fb0,k10,main0..main4,w20} have .json + .npz, none is locked, newest file >= 25 s old
  cond. REL   (3.2 item 1, the 12-15 clause) |none-class success of the run  -  mean none-class success of the VALID plain networks (PHC) at their own
              10000 read point (other runs only; PHC seeds 1, 2 = R18PHC9999 / R18PHCS29999 count as valid by the old rule; new PHC runs count once they
              have a VALID verdict in this log; only one reference -> that value)|  <= 0.05
  cond. ABS   (3.2 item 2) none-class success >= 0.90
  cond. HEALTH(3.1, read only) events.txt has HEALTH <run> 500 / 1000 / 2500 ok, the training log has 0 Traceback and contains [CLIPFIX] and [GRADNORM] lines
  VALID iff all three hold.  The success definition is scripts/cmap/g29_read.rob (surv & up998 & tb_tevalfall<0 & (cmd<0.2 | along >= 0.5 cmd)).
Output fields allowed by the plan: verdict, none-class success (one number), the reference mean, difference, which condition failed.
THIS SCRIPT NEVER COMPUTES OR PRINTS k1..k4 VALUES: only robots whose fault group is empty (no-fault class) are read from the arrays.
"""
import os, re, sys, glob, json, time, fcntl, hashlib, datetime
import numpy as np
I = "/path/to/ws/gram_innov"; os.chdir(I)
G = f"{I}/tmp/g35"; LOG = f"{G}/VALIDITY_LOG.txt"; DRY = f"{G}/validity/VALIDITY_DRYRUN.txt"
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
OLD_PHC = {"go2w_r18phc_s1": "R18PHC9999", "go2w_r18phc_s2": "R18PHCS29999"}      # plan 3.5: PHC seeds 1, 2 read model_9999
TEMPLATE = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
NONE_GROUPS = np.array(re.search(r"W_DMASK=grp:(\S*)", TEMPLATE["main0"][4]).group(1).split(";"))
THRESH_REL, THRESH_ABS = 0.05, 0.90

def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
def rob_none(K, res=None):
    """no-fault-class success of key K (block main0 only; the only block with empty groups) -- same formula as g29_read.rob."""
    f = f"results/ca/G1W_{K}_main0"; z = np.load(f + ".npz"); m = "dep"
    g = np.asarray(z["fgrp"]); sel = NONE_GROUPS[g] == ""
    up = (z[m + "_surv"][sel] > 0.5) & (z[m + "_up998"][sel] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"][sel] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"][sel] / Lw, z[f"{m}_p0_w0_cmd"][sel] / Lw
    ok = up & ((cm < 0.2) | (al >= 0.5 * cm))
    return float(ok.mean()), int(sel.sum())
def rows():
    out = []
    for l in open(f"{G}/queue.txt"):
        l = l.strip()
        if not l or l.startswith("#"): continue
        f = l.split("|"); f += [""] * (8 - len(f)); run, net, seed, iters, key, xenv, reads, prio = f[:8]
        rp = 9999 if "9999" in reads.split() else 10000
        out.append(dict(run=run, net=net, seed=int(seed), iters=int(iters), key=key, rp=rp, K=f"{key}{rp}"))
    return out
def complete(K):
    fs = [f"results/ca/G1W_{K}_{b}" for b in BL]
    if not all(os.path.exists(f + ".json") and os.path.exists(f + ".npz") for f in fs): return False, "files missing"
    if any(os.path.isdir(f"results/ca/.lock/G1W_{K}_{b}") for b in BL): return False, "locked"
    age = time.time() - max(os.path.getmtime(f + e) for f in fs for e in (".json", ".npz"))
    if age < 25: return False, "too fresh"
    if any(os.path.getsize(f + ".npz") < 100000 for f in fs): return False, "npz too small"
    return True, ""
def failed(K):
    return [b for b in BL if int(open(f"results/ca/.fail/G1W_{K}_{b}").read().strip() or 0) >= 2] if os.path.isdir("results/ca/.fail") and any(os.path.exists(f"results/ca/.fail/G1W_{K}_{b}") for b in BL) else []
def health(run, check_events=True):
    """returns (status, text); status is ok | fail | missing.  fail = an explicit not-ok HEALTH line, a Traceback, or an absent-by-evidence reading;
    missing = a HEALTH line / log marker could not be found (format change, restart, name mismatch): NEVER treated as a failure (code_review_b4 M5)."""
    ev = open(f"{G}/events.txt", errors="replace").read().splitlines() if check_events else []
    got = {}
    for n in (500, 1000, 2500):
        ls = [l for l in ev if f"HEALTH {run} {n} " in l]
        got[n] = "missing" if not ls else ("ok" if all((f"HEALTH {run} {n} ok" in l) for l in ls) else "fail")
    L = f"runs/_console/{run}.log"; tb = clip = grad = -1
    if os.path.exists(L):
        tb = clip = grad = 0
        with open(L, "rb") as fh:
            for line in fh:
                if b"Traceback" in line: tb += 1
                elif b"[CLIPFIX]" in line: clip += 1
                elif b"[GRADNORM]" in line: grad += 1
    vals = list(got.values()) if check_events else []
    if "fail" in vals or tb > 0: st = "fail"
    elif "missing" in vals or tb < 0 or clip <= 0 or grad <= 0: st = "missing"
    else: st = "ok"
    return st, f"events500/1000/2500={'/'.join(got[n] for n in got) if check_events else 'n/a'} traceback={tb} clipfix_lines={'>0' if clip > 0 else clip} gradnorm_lines={'>0' if grad > 0 else grad}"
def log_lines(path):
    return open(path, errors="replace").read().splitlines() if os.path.exists(path) else []
def valid_refs(exclude, logpath):
    refs = {r: K for r, K in OLD_PHC.items() if r != exclude}
    allr = {r["run"]: r for r in rows()}
    for l in log_lines(logpath):
        m = re.search(r" VERDICT (\S+) key=(\S+) .*=> VALID", l)
        if m and m.group(1) in allr and allr[m.group(1)]["net"] == "phc" and m.group(1) != exclude: refs[m.group(1)] = m.group(2)
    return refs
def decide(nr, ref, h_ok):
    """returns (rel_ok, abs_ok, failed condition names); the only place where the thresholds are applied"""
    rel, ab = abs(nr - ref) <= THRESH_REL + 1e-9, nr >= THRESH_ABS - 1e-12
    return rel, ab, [n for n, c in (("REL", rel), ("ABS", ab), ("HEALTH", h_ok)) if not c]
def judge(run, K, logpath, check_events=True):
    nr, nn = rob_none(K); refs = valid_refs(run, logpath)
    rv = {r: rob_none(k)[0] for r, k in refs.items()}; ref = float(np.mean(list(rv.values()))); d = nr - ref
    h_st, h_txt = health(run, check_events); rel, ab, fail = decide(nr, ref, h_st != "fail")
    if h_st == "missing":   # no automatic verdict: wait for a manual check (the verdict line would be irreversible, 3.2b)
        return (f"PENDING_MANUAL {run} key={K}: HEALTH reading missing [{h_txt}]; no verdict written, no action taken, waiting for a manual check "
                f"(none_class={nr:.4f} ref_plain_mean={ref:.4f} REL={'PASS' if rel else 'FAIL'} ABS={'PASS' if ab else 'FAIL'})")
    return (f"VERDICT {run} key={K} none_class={nr:.4f} (n={nn}) ref_plain_mean={ref:.4f} (refs: {','.join(sorted(refs))}) diff={d:+.4f} "
            f"REL(|diff|<=0.05)={'PASS' if rel else 'FAIL'} ABS(>=0.90)={'PASS' if ab else 'FAIL'} HEALTH={'PASS' if h_st == 'ok' else 'FAIL'} [{h_txt}] "
            f"=> {'VALID' if not fail else 'INVALID (' + '+'.join(fail) + ')'}")
def append(path, text):
    with open(path + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        with open(path, "a") as fh: fh.write(f"{now()} {text}\n")
def scan():
    done = " ".join(log_lines(LOG))
    for r in rows():
        if f" VERDICT {r['run']} " in done or f" NO_VERDICT {r['run']} " in done: continue
        if not os.path.exists(f"runs/_console/{r['run']}.log"): continue
        fl = failed(r["K"])
        if fl: append(LOG, f"NO_VERDICT {r['run']} key={r['K']}: eval line(s) failed twice: {','.join(fl)} - re-run the same eval lines as they are; no training action, no verdict; this is not a technical invalidity of the training)"); continue
        ok, why = complete(r["K"])
        if not ok: continue
        K = r["K"]; newest = datetime.datetime.fromtimestamp(max(os.path.getmtime("results/ca/G1W_%s_%s.npz" % (K, b)) for b in BL)).isoformat(timespec="seconds")
        if f" PENDING_MANUAL {r['run']} " in done: continue
        append(LOG, judge(r["run"], K, LOG) + f" | script_md5={md5(__file__)[:8]} newest_eval_file_mtime={newest}")
def dry():
    """dry run on the already un-sealed seed-1 / seed-2 read points (output to a separate file; health condition uses the old console logs only)."""
    if os.path.exists(DRY): os.rename(DRY, DRY + f".{int(time.time())}")
    old = [("go2w_r18phc_s1", "R18PHC9999"), ("go2w_r18phc_s2", "R18PHCS29999"), ("go2w_r18msym_s1", "R18MSYM10000"), ("go2w_r18msym_s2", "R18MSYMS210000"),
           ("go2w_r18lsc_s1", "R18LSC10000"), ("go2w_r18lsc_s2", "R18LSCS210000")]
    for run, K in old:
        ok, why = complete(K); append(DRY, f"DRYRUN complete({K})={ok} {why}")
        txt = judge(run, K, DRY, check_events=False); append(DRY, "DRY" + txt)
    # logic checks of the decision branches on synthetic numbers
    print(open(DRY).read())
def selftest():
    T = [  # (none, plain ref, health, expected failed list)
        (0.969, 0.969, True, []), (0.919, 0.969, True, []), (0.9189, 0.969, True, ["REL"]), (0.90, 0.93, True, []), (0.8999, 0.93, True, ["ABS"]),
        (0.80, 0.969, True, ["REL", "ABS"]), (0.969, 0.969, False, ["HEALTH"]), (0.97, 0.90, True, ["REL"]) if False else (0.97, 0.919, True, ["REL"])]
    for nr, ref, h, exp in T:
        got = decide(nr, ref, h)[2]; assert got == exp, (nr, ref, h, got, exp)
    print("selftest ok (%d decision cases)" % len(T))
if __name__ == "__main__":
    {"scan": scan, "dry": dry, "selftest": selftest}[sys.argv[1]]()
