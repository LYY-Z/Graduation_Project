"""12-08 §7.10 readout. The first 8 combinations of A (mid64_pick.txt order). mid8 keys (M8a/M8b/M8c/M8d): files MID8_/MID8t0_
(8 groups, ~512 robots each). Other keys (MID2k5, MID5k, PP, P20b): groups 0-7 of MIDA_/MIDAt0_ (~64 robots each, no new run).
Per combination upright at 5 s / t=0, and mean of the 8: upright / upright-and-driving (ca_mid.py definitions); no-fault tracking;
set B (5 s, t=0) where it exists. Usage: ca_mid8.py results/ca KEY [KEY ...]"""
import os, sys
import numpy as np
RD = sys.argv[1]; keys = [k for k in sys.argv[2:] if k != "--r"]
P = open(os.path.join(RD, "mid64_pick.txt")).read().splitlines()
AL = next(l.split("=", 1)[1] for l in P if l.startswith("A_LIST=")).split(";")
IDX = list(range(8))
if "--r" in sys.argv:   # go2w_mid8r_s1: 8 random combinations of A (mid8r_pick.txt IDX = A group numbers)
    IDX = [int(x) for x in next(l.split("=", 1)[1] for l in open(os.path.join(RD, "mid8r_pick.txt")).read().splitlines()
                                if l.startswith("IDX=")).split(";")]
A8 = [AL[i] for i in IDX]
NM = {l.split("|")[1]: l.split("|")[2] for l in P if l[:2] == "A|"}


def per_grp(f, n):
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        return None
    d = np.load(p); m = "full"; g = d["fgrp"]
    up = d[m + "_surv"] * d[m + "_up998"]
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = (up > 0.5) & ((along >= 0.5 * c) | (c < 0.2))
    return (np.array([up[g == k].mean() for k in range(n)]), np.array([drv[g == k].mean() for k in range(n)]),
            np.array([(g == k).sum() for k in range(n)]))


def get8(key, t0):
    s = "t0" if t0 else ""
    r = per_grp(f"MID8{s}_{key}", 8)
    if r is None:
        r = per_grp(f"MIDA{s}_{key}", 64)
        r = None if r is None else tuple(x[IDX] for x in r)
    return r


def trk(key):
    p = os.path.join(RD, f"MIDN_{key}.npz")
    return f"{(np.load(p)['full_sum_trk_orig'] / 22.5).mean():.2f}" if os.path.exists(p) else "–"


f = lambda x: "–" if x is None else f"{x[0].mean():.2f} / {x[1].mean():.2f}"
print("| model | 8 combos 5 s | 8 combos t=0 | robots per combo | B 5 s | B t=0 | no-fault tracking |")
print("|---|---|---|---|---|---|---|")
R = {}
for key in keys:
    r5, r0 = get8(key, False), get8(key, True); R[key] = (r5, r0)
    b5, b0 = per_grp(f"MIDB_{key}", 64), per_grp(f"MIDBt0_{key}", 64)
    print(f"| {key} | {f(r5)} | {f(r0)} | {'–' if r5 is None else int(r5[2].mean())} | {f(b5)} | {f(b0)} | {trk(key)} |")
print("\n(each cell: upright / upright and driving)\n")
print("Per combination, upright 5 s / t=0:\n")
print("| combination | " + " | ".join(keys) + " |")
print("|---|" + "---|" * len(keys))
for k, c in enumerate(A8):
    cells = []
    for key in keys:
        r5, r0 = R[key]
        cells.append("–" if r5 is None else f"{r5[0][k]:.2f} / {r0[0][k] if r0 is not None else float('nan'):.2f}")
    print(f"| {c} ({NM.get(c, '')}) | " + " | ".join(cells) + " |")
