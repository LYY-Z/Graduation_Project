"""12-13 21:3x no-passive cell baseline table (coordinator: after the restored BLN lines are evaluated). Same metric and class rules as
bl_read.py (dev set 9 blocks, per robot up / cont on window w0, class = dev combination, big class = mean over combinations), but the
no-passive cell: models BLN_<KEY>_<blk> (val_jobs.py bln: the BLW line minus W_P0_PASSIVE / W_DET* / W_P0_DEPDET; RJA / RJM from the
BLWm line, i.e. with W_MASK_ACTION=1), modes dep and full; reference BBASEX = D1N_BBASEX_<blk> (dep). Single seed, facts only.
Usage (from gram_innov): bln_read.py [--out results/p0/bln_read.json]"""
import json, os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
MODE = "dep"
KEYS = ["TCHw15", "TCHx00", "TCHx10", "RJAm100", "RJMm100", "PLR100", "MML5k", "MAS5k", "PAN50", "PAV100", "PHP100"]
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
def path(K, b):
    if K == "BBASEX": return [f"results/ca/D1N_BBASEX_{b}"]
    return [f"results/ca/BLN_{K}_{b}"]
def load(K, m):
    global MODE; MODE = m
    per, ck, n = {}, set(), 0
    for b in BL:
        f = next((p for p in path(K, b) if os.path.exists(p + ".json")), None)
        if f is None: continue
        z = np.load(f + ".npz")
        if m + "_surv" not in z: return None, 0, None, False
        n += 1; ck.add(json.load(open(f + ".json")).get("checkpoint"))
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
        win = f"{m}_p0_w0_along" in z
        if not win: return None, n, sorted(ck), False
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            s = cls == c; per.setdefault(c, [[], []]); per[c][0].append(cont[s]); per[c][1].append(up[s])
    if n < len(BL): return None, n, sorted(ck), True
    pc = {c: (float(np.concatenate(v[0]).mean()), float(np.concatenate(v[1]).mean())) for c, v in per.items()}
    r = {}
    for w, wn in ((0, "cont"), (1, "up")):
        for k in ("none", "k1", "k2", "k3", "k4"):
            r[f"{wn}_{k}"] = float(np.mean([x[w] for c, x in pc.items() if kind(c) == k]))
        r[f"{wn}_fb"] = pc["8+12"][w]; r[f"{wn}_fa"] = pc["4+8"][w]
    return r, n, sorted(ck), True
out = {}; done = 0
COLS = ["none", "k1", "k2", "k3", "k4", "fb", "fa"]
for wn in ("cont", "up"):
    print(f"== {wn}: model mode | " + " ".join(f"{c:>6s}" for c in COLS) + " | blocks ck")
    for K in ["BBASEX"] + KEYS:
        for m in ("dep", "full"):
            if K == "BBASEX" and m == "full": continue
            r, n, ck, win = load(K, m)
            if wn == "cont" and K in KEYS and m == "dep": done += n
            out.setdefault(K, {})[m] = dict(r=r, blocks=n, ck=ck, windows=win)
            s = " ".join(f"{r[f'{wn}_{c}']:6.3f}" for c in COLS) if r else " (incomplete / mode absent)".ljust(48)
            print(f"{K:8s} {m:4s} | {s} | {n}/9 {ck}{'' if win else ' NO WINDOW FIELDS'}")
print(f"BLN lines done (dep present): {done} of {9 * len(KEYS)}")
out["bln_done"] = done
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
