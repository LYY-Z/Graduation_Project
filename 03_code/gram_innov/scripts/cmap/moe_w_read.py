"""12-13 S7.70 item 6: MOE200 on the new caliber (dev set, 9 blocks, W cell) vs BBASEX dep.
MOE200 lines MOEW_MOE200_<blk> (scripts/cmap/moe_jobs_w_dev.txt, source.ca_eval_moe, mode moe -> npz keys moe_*);
BBASEX lines D1W_BBASEX_<blk>xa (ca_jobs_g1_template.txt, mode dep). rob() / dev() copied from e2_phs_read.py (caliber of
p1_a3d_read / bl_new_read): strict cont = upright & (|cmd| < 0.2 or along >= 0.5 |cmd|) in P0 window w0; upright = surv & up998
& no eval-rule contact (tb_tevalfall < 0 when present); big classes none, k1..k4 = class-equal mean over raw groups.
MOE200 numbers are PRIVILEGED-INPUT readings (特权输入下的读数: true lin vel + true failure mask, no GRAM context).
Usage (from gram_innov): python moe_w_read.py [--out f]"""
import json, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
J = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
MJ = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open("scripts/cmap/moe_jobs_w_dev.txt") if l.count("|") >= 3}
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"


def rob(f, m):
    z = np.load("results/ca/" + f + ".npz")
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    tb = m + "_tb_tevalfall" in z
    if tb: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), up, np.asarray(z["fgrp"]), tb


def dev(pre, m, envfield):
    pc, pu, grp, tbs = {}, {}, {}, []
    for b in BL:
        f = pre.format(b); g = re.search(r"W_DMASK=grp:(\S*)", envfield(f)).group(1).split(";"); grp[b] = g
        c, u, fg, tb = rob(f, m); tbs.append(tb); cls = np.array([g[x] if g[x] else "none" for x in fg])
        for k in np.unique(cls): pc.setdefault(k, []).append(c[cls == k]); pu.setdefault(k, []).append(u[cls == k])
    pc = {k: float(np.concatenate(v).mean()) for k, v in pc.items()}; pu = {k: float(np.concatenate(v).mean()) for k, v in pu.items()}
    big = lambda d: {k: float(np.mean([x for c, x in d.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}
    return big(pc), big(pu), grp, all(tbs)


M = dev("MOEW_MOE200_{}", "moe", lambda f: MJ[f][2]); B = dev("D1W_BBASEX_{}xa", "dep", lambda f: J[f][4])
assert M[2] == B[2], "block groups differ"
print("tb_tevalfall present: MOE200", M[3], "BBASEX", B[3])
out = dict(note="MOE200 = privileged-input readings (特权输入下的读数); BBASEX = dep (deployable input)",
           MOE200_moe=dict(cont=M[0], up=M[1]), BBASEX_dep=dict(cont=B[0], up=B[1]),
           diff_cont={k: M[0][k] - B[0][k] for k in M[0]}, diff_up={k: M[1][k] - B[1][k] for k in M[1]})
try:
    e2 = json.load(open("results/p0/e2_phs_read.json"))["BBASEX_dep"]
    print("BBASEX dep equal to results/p0/e2_phs_read.json:", all(abs(e2[n][k] - out["BBASEX_dep"][n][k]) < 1e-12 for n in ("cont", "up") for k in e2[n]))
except Exception as ex:
    print("e2_phs_read.json compare failed:", ex)
for n in ("cont", "up"):
    print(n, " ".join(f"{k}: MOE200 moe {out['MOE200_moe'][n][k]:.3f} BBASEX dep {out['BBASEX_dep'][n][k]:.3f} diff {out['diff_' + n][k]:+.3f} |" for k in M[0]))
if "--out" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)
