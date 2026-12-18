"""12-13 item 18 (coordinator): 'privileged training + privileged input' (PHS100, BLW lines, mode full) vs 'deploy training + deploy input'
(BBASEX, D1W_BBASEX_*xa lines, mode dep), dev set 9 blocks, W cell, strict cont and upright, big classes class-equal over raw groups
(caliber of p1_a3d_read / bl_new_read). Usage (from gram_innov): e2_phs_read.py [--out f]"""
import json, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
J = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_d1c.txt") if l.count("|") >= 5}
J.update({l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")})
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
def rob(f, m):
    z = np.load("results/ca/" + f + ".npz")
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), up, np.asarray(z["fgrp"])
def dev(pre, m):
    pc, pu, grp = {}, {}, {}
    for b in BL:
        f = pre.format(b); g = re.search(r"W_DMASK=grp:(\S*)", J[f][4]).group(1).split(";"); grp[b] = g
        c, u, fg = rob(f, m); cls = np.array([g[x] if g[x] else "none" for x in fg])
        for k in np.unique(cls): pc.setdefault(k, []).append(c[cls == k]); pu.setdefault(k, []).append(u[cls == k])
    pc = {k: float(np.concatenate(v).mean()) for k, v in pc.items()}; pu = {k: float(np.concatenate(v).mean()) for k, v in pu.items()}
    big = lambda d: {k: float(np.mean([x for c, x in d.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}
    return big(pc), big(pu), grp
P = dev("BLW_PHS100_{}", "full"); B = dev("D1W_BBASEX_{}xa", "dep")
assert P[2] == B[2], "block groups differ"
out = dict(PHS100_full=dict(cont=P[0], up=P[1]), BBASEX_dep=dict(cont=B[0], up=B[1]),
           diff_cont={k: P[0][k] - B[0][k] for k in P[0]}, diff_up={k: P[1][k] - B[1][k] for k in P[1]})
for n in ("cont", "up"):
    print(n, " ".join(f"{k}: PHS100 full {out['PHS100_full'][n][k]:.3f} BBASEX dep {out['BBASEX_dep'][n][k]:.3f} diff {out['diff_' + n][k]:+.3f} |" for k in P[0]))
if "--out" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
