"""12-15 PART A3: R18PHC9999 with the P8 input/output mirror wrapper (modes full / mlr / mll; true context) on the 9 dev blocks
(A3M_R18PHC9999_<blk>). Success as p1_a3d_read.rob but per mode. Per class mlr - full; per k: mean, mean |diff|, and the mll - full
noise floor (mll = mirror twice = identity, same process, reseeded). Usage (from gram_innov): python scripts/cmap/a3_read.py"""
import re, numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
def ok(z, m):
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z.files: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm))
pc = {}
for b in BL:
    z = np.load(f"results/ca/A3M_R18PHC9999_{b}.npz"); g = np.asarray(z["fgrp"])
    groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cl = np.array([groups[x] if groups[x] else "none" for x in g])
    o = {m: ok(z, m) for m in ("full", "mlr", "mll")}
    for c in np.unique(cl):
        for m in o: pc.setdefault(c, {}).setdefault(m, []).append(o[m][cl == c])
S = {c: {m: float(np.concatenate(v).mean()) for m, v in d.items()} for c, d in pc.items()}
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
print("k     n | full  mlr   mll  | mean(mlr-full) mean|mlr-full| max|mlr-full| | mean|mll-full| (noise floor)")
for k in ("none", "k1", "k2", "k3", "k4"):
    cs = [c for c in S if kind(c) == k]; d = np.array([S[c]["mlr"] - S[c]["full"] for c in cs]); e = np.array([S[c]["mll"] - S[c]["full"] for c in cs])
    print(f"{k:4s} {len(cs):3d} | {np.mean([S[c]['full'] for c in cs]):.3f} {np.mean([S[c]['mlr'] for c in cs]):.3f} {np.mean([S[c]['mll'] for c in cs]):.3f} | "
          f"{d.mean():+.3f} {np.abs(d).mean():.3f} {np.abs(d).max():.3f} | {np.abs(e).mean():.3f}")
print("k1 classes (full -> mlr):", "; ".join(f"{c} {S[c]['full']:.3f}->{S[c]['mlr']:.3f}" for c in sorted(S, key=lambda c: (len(c), c)) if kind(c) == "k1"))
