"""12-15 R18MSYM (referee T1, pre-registered rule item 5 "late start"): mechanical part only.
Usage (from gram_innov):
  g29_read.py late <K_7500> <K_10000>   -> last-2500-iteration gain on k2 and k3 = dev(10000) - dev(7500).
                                           exit 10 = continue to 14500 (gain > 0.02 on k2 OR k3); exit 0 = stop at 10000; exit 2 = data missing
  g29_read.py show <K> [<K> ...]         -> dev none / k1..k4 rows (class value = success pooled over blocks, mean over classes per k)
  g29_read.py selftest
dev() = p1_a3d_read.dev / a2_struct.cls_scores (dep mode, upright to the end and tracking), over the 9 G1W_<K>_<block> lines."""
import os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
KS = ("none", "k1", "k2", "k3", "k4")


def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


def dev(K):
    T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"):
            return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); ok, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl):
            pc.setdefault(c, []).append(ok[cl == c])
    pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
    kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
    return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in KS}


def late(d75, d10):
    g = {k: round(d10[k] - d75[k], 9) for k in ("k2", "k3")}   # rounding: float noise at exactly 0.02
    return g, (g["k2"] > 0.02 or g["k3"] > 0.02)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "selftest":
        base = dict(none=.9, k1=.8, k2=.5, k3=.3, k4=.1)
        cases = [(dict(base), dict(base, k2=.52), False), (dict(base), dict(base, k2=.5201), True), (dict(base), dict(base, k3=.33), True),
                 (dict(base), dict(base, k1=.9, k4=.3), False), (dict(base), dict(base, k2=.45, k3=.25), False)]
        bad = [i for i, (x, y, e) in enumerate(cases) if late(x, y)[1] != e]
        print("selftest", "PASS" if not bad else f"FAIL {bad}"); sys.exit(1 if bad else 0)
    if a == "show":
        for K in sys.argv[2:]:
            d = dev(K); print(f"{K:16s} " + (" ".join(f"{d[k]:.3f}" for k in KS) if d else "missing"))
        sys.exit(0)
    if a == "late":
        d75, d10 = dev(sys.argv[2]), dev(sys.argv[3])
        if d75 is None or d10 is None:
            print("late: data missing"); sys.exit(2)
        g, cont = late(d75, d10)
        print(f"late start: dev {sys.argv[2]} " + " ".join(f"{d75[k]:.3f}" for k in KS) + f" | {sys.argv[3]} " + " ".join(f"{d10[k]:.3f}" for k in KS)
              + f" | gain k2 {g['k2']:+.3f} k3 {g['k3']:+.3f} -> " + ("CONTINUE to 14500 (gain > 0.02 on k2 or k3)" if cont else "STOP at 10000 (gain <= 0.02 on k2 and k3)"))
        sys.exit(10 if cont else 0)
