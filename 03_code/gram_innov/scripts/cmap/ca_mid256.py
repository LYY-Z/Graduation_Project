"""12-08 §7.9 readout (also usable for the §7.7 keys). Per key: set A (64), A2 (64 of the 192 new combinations of mid256), B (64),
B split into mirrors-of-T (T = the 256 trained by mid256) / others; fault at 5 s and from t=0; no-fault tracking (MIDN).
Each cell upright / upright-and-driving (same definitions as ca_mid.py). Group of robot = fgrp (W_DMASK grp order).
Usage: ca_mid256.py results/ca KEY [KEY ...]"""
import os, sys
import numpy as np
RD = sys.argv[1]; keys = sys.argv[2:]
P = open(os.path.join(RD, "mid256_pick.txt")).read().splitlines()
get = lambda k: next(l.split("=", 1)[1] for l in P if l.startswith(k + "=")).split(";")
B = get("B_LIST"); BMT = set(get("B_MIRROR_OF_T")); bm = np.array([b in BMT for b in B])


def per_grp(f, n):
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        return None
    d = np.load(p); m = "full"; g = d["fgrp"]
    up = d[m + "_surv"] * d[m + "_up998"]
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = (up > 0.5) & ((along >= 0.5 * c) | (c < 0.2))
    return np.array([up[g == k].mean() for k in range(n)]), np.array([drv[g == k].mean() for k in range(n)])


def f(x, sel=None):
    if x is None:
        return "–"
    sel = np.ones(len(x[0]), bool) if sel is None else sel
    return f"{x[0][sel].mean():.2f} / {x[1][sel].mean():.2f}"


def trk(key):
    p = os.path.join(RD, f"MIDN_{key}.npz")
    return f"{(np.load(p)['full_sum_trk_orig'] / 22.5).mean():.2f}" if os.path.exists(p) else "–"


print(f"| model | A 5 s | A t=0 | A2 5 s | A2 t=0 | B 5 s | B t=0 | B mirrors of T ({bm.sum()}), 5 s | B others ({(~bm).sum()}), 5 s | no-fault tracking |")
print("|---|---|---|---|---|---|---|---|---|---|")
for key in keys:
    r = {s: per_grp(f"MID{s}_{key}", 64) for s in ("A", "At0", "A2", "A2t0", "B", "Bt0")}
    print(f"| {key} | {f(r['A'])} | {f(r['At0'])} | {f(r['A2'])} | {f(r['A2t0'])} | {f(r['B'])} | {f(r['Bt0'])} | {f(r['B'], bm)} | {f(r['B'], ~bm)} | {trk(key)} |")
print("\n(each cell: upright / upright and driving)")
