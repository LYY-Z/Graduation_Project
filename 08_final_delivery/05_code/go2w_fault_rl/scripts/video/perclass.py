"""Per-class dev-set success of the OLD public seed 1 / 2 evaluations (G1W_<K>_<block>), same rule as scripts/cmap/g29_read.py.
Reads only the keys listed in KEYS (seed 1, 2; 10000-iteration checkpoints). CPU only."""
import os, re, sys, json
import numpy as np
I = "/path/to/ws/gram_innov"
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
KEYS = {"phc_s1": "R18PHC9999", "msym_s1": "R18MSYM10000", "lsc_s1": "R18LSC10000",
        "phc_s2": "R18PHCS29999", "msym_s2": "R18MSYMS210000", "lsc_s2": "R18LSCS210000"}
def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])
def perclass(K):
    T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open(I + "/scripts/cmap/ca_jobs_g1_template.txt")}
    pc = {}
    for b in BL:
        f = f"{I}/results/ca/G1W_{K}_{b}"
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); ok, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl):
            pc.setdefault(c, []).append(ok[cl == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}
R = {k: perclass(K) for k, K in KEYS.items()}
json.dump(R, open(I + "/tmp/g35/video/perclass_seed12.json", "w"), indent=0)
kind = lambda c: 0 if c == "none" else len(c.split("+"))
for k in KEYS:
    print(k, " ".join(f"k{j}={np.mean([v[0] for c, v in R[k].items() if kind(c) == j]):.3f}" for j in range(5)))
