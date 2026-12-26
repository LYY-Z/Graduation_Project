#!/usr/bin/env python3
"""diag_phc_s3.py -- descriptive diagnosis of the plain-network seed-3 run (INVALID by the validity script).  Reads ONLY: training console logs (reward, episode length, action noise), 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
the NO-FAULT class (robots whose fault group is empty) of the 9 dev-set blocks of the 10000 read point, the JF eval lines and logs of file health.  Never computes k1-k4 values.
Seed 1 / 2 old read points (R18PHC9999, R18PHCS29999) are un-sealed old data."""
import os, re, sys, json, glob
import numpy as np
I = "/path/to/ws/gram_innov"; os.chdir(I); out = []
def P(s=""): out.append(s); print(s)
BL = ["fa0", "fb0", "k10", "main0", "main1", "main2", "main3", "main4", "w20"]
RUNS = [("go2w_r18phc_s1", "R18PHC9999"), ("go2w_r18phc_s2", "R18PHCS29999"), ("go2w_r18phc23_s1", "R18PHCL10000"), ("go2w_r18phc_s3", "R18PHCS310000")]
def series(run):
    its = []; cur = None; d = {}
    for l in open(f"runs/_console/{run}.log", errors="replace"):
        m = re.search(r"Learning iteration (\d+)/", l)
        if m: cur = int(m.group(1)); continue
        if cur is None: continue
        for k in ("Mean reward", "Mean episode length", "Mean action noise std"):
            if l.strip().startswith(k + ":"):
                try: d.setdefault(cur, {})[k] = float(l.split(":")[1].split()[0])
                except Exception: pass
    return d
def hv(d, c, k):
    v = [d[i][k] for i in range(c - 5, c + 6) if i in d and k in d[i]]; return sum(v) / len(v) if v else float("nan")
P("== 1. training-log comparison (mean over iterations c-5..c+5 of the console log; descriptive)")
S = {r: series(r) for r, _ in RUNS}
for k in ("Mean reward", "Mean episode length", "Mean action noise std"):
    P(f"{k}:"); P("   run                 " + "  ".join(f"{c:>8d}" for c in (500, 1000, 2500, 5000, 7500, 10000)))
    for r, _ in RUNS: P(f"   {r:20s}" + "  ".join(f"{hv(S[r], c, k):8.2f}" for c in (500, 1000, 2500, 5000, 7500, 10000)))
def rob_parts(f):
    z = np.load(f + ".npz"); m = "dep"; ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0])
    surv = z[m + "_surv"] > 0.5; up = z[m + "_up998"] > 0.5; tb = z[m + "_tb_tevalfall"] < 0
    al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw; vel = (cm < 0.2) | (al >= 0.5 * cm)
    return surv, up, tb, vel, np.asarray(z["fgrp"]), z[m + "_fall_link"] if m + "_fall_link" in z else None
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
P(); P("== 2. composition of the no-fault class at the 10000 read point (n = number of no-fault robots; counts of robots; no other class is read)")
for r, K in RUNS:
    tot = fell = notup = tbf = vf = ok = 0; vf_only = 0; both = 0; nfl = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".npz"): continue
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); surv, up, tb, vel, g, fl = rob_parts(f)
        none = np.array([groups[x] == "" for x in g]); n = int(none.sum()); tot += n
        s, u, t, v = surv[none], up[none], tb[none], vel[none]
        fell += int((~s).sum()); notup += int((s & ~u).sum()); tbf += int((s & u & ~t).sum()); vf += int((s & u & t & ~v).sum()); ok += int((s & u & t & v).sum())
    P(f"   {r:18s} key {K:14s} no-fault robots {tot}: fell (surv<=0.5) {fell} | survived but up998<=0.5 {notup} | survived, up, but tb_tevalfall>=0 {tbf} | survived, up, tb ok, velocity criterion not met {vf} | success {ok}  (success fraction {ok / max(tot, 1):.4f})")
P(); P("== 3. the 9 dev blocks of the evaluation themselves")
JF = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_d1c.txt")}
for r, K in RUNS:
    miss = []; sizes = []; tb = 0
    for b in BL:
        for e in (".json", ".npz"):
            f = f"results/ca/G1W_{K}_{b}{e}"
            if not os.path.exists(f): miss.append(os.path.basename(f))
        if os.path.exists(f"results/ca/G1W_{K}_{b}.npz"): sizes.append(os.path.getsize(f"results/ca/G1W_{K}_{b}.npz") // 1000)
        for lg in glob.glob(f"logs_console/ca/G1W_{K}_{b}.log*"):
            try: tb += open(lg, errors="replace").read().count("Traceback")
            except Exception: pass
    P(f"   {r:18s} files missing {len(miss)} {miss[:3]}; npz sizes (kB) {sizes}; Traceback lines in eval logs {tb}")
ref = "R18PHC9999"; ref2 = "R18PHCL10000"
P("   eval command, field by field, for each block: seed-3 line vs seed-1 line (R18PHC9999) and vs the 23500-iteration seed-1 line (R18PHCL10000); key and checkpoint name replaced")
for b in BL:
    a = JF.get(f"G1W_R18PHCS310000_{b}"); 
    for rk in (ref, ref2):
        c = JF.get(f"G1W_{rk}_{b}")
        if a is None or c is None: P(f"   {b} vs {rk}: line missing"); continue
        norm = lambda f, k: [x.replace(k, "KEY") for x in f[1:]]
        na, nc = norm(a, "R18PHCS310000"), norm(c, rk); dif = [i for i in range(len(na)) if na[i] != nc[i]]
        P(f"   {b} vs {rk}: fields differing {len(dif)}" + ("" if not dif else " -> " + "; ".join(f"field{i}: {na[i][:60]} <> {nc[i][:60]}" for i in dif)))
open(f"{I}/tmp/g35/diag_phc_s3_out.txt", "w", newline="\n").write("\n".join(out) + "\n")
