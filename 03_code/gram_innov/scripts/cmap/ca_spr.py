"""12-08 §6.11 readout (evaluation only). Specialists spr_1..8 vs a-g and EXP-P on the same combination.
Per file and mode: upright at 20 s (surv * up998, as ca_mid.py), upright-and-driving (ca_mid.py rule), fall-time histogram
(first termination step <mode>_tfall, -1 = never) relative to onset 250 (t0 files: onset 0): before onset / 0-0.5 s / 0.5-2 s / 2-5 s / 5-15 s after.
In *_sw files: mode "gram" = M3 alone for the whole episode, mode "sw" = M3 until onset, specialist from onset (takeover).
In *_t0 files: mode "gram" = the specialist alone, fault from step 0.
SPR_PP / SPRt0_PP (EXP-P, mode full): 8 combinations in spr_pick order, group = fgrp.
Usage: ca_spr.py results/ca"""
import os, sys
import numpy as np
RD = sys.argv[1]
ON = 250


def load(f):
    p = os.path.join(RD, f + ".npz")
    return np.load(p) if os.path.exists(p) else None


def stats(d, m, sel=None, onset=ON):
    sel = np.ones(len(d["fgrp"]), bool) if sel is None else sel
    up = (d[m + "_surv"] * d[m + "_up998"])[sel]
    along = (d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6))[sel]
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)[sel]
    drv = (up > 0.5) & ((along >= 0.5 * c) | (c < 0.2))
    tf = d[m + "_tfall"][sel]
    fell = tf >= 0   # first-termination step, -1 = never terminated
    t = tf[fell]
    h = [(t < onset).sum(), ((t >= onset) & (t < onset + 25)).sum(), ((t >= onset + 25) & (t < onset + 100)).sum(),
         ((t >= onset + 100) & (t < onset + 250)).sum(), (t >= onset + 250).sum()]
    return up.mean(), drv.mean(), sel.sum(), fell.sum(), h


def row(name, f, m, sel=None, onset=ON):
    d = load(f)
    if d is None or (m + "_surv") not in d.files:
        print(f"| {name} | {f}:{m} | – |"); return
    u, v, n, nf, h = stats(d, m, sel, onset)
    print(f"| {name} | {f}:{m} | {n} | {u:.2f} / {v:.2f} | {nf} | {' / '.join(str(x) for x in h)} |")


print("| case | file:mode | robots | upright / upright-and-driving | fell | fall time: before onset / 0-0.5 / 0.5-2 / 2-5 / 5-15 s after |")
print("|---|---|---|---|---|---|")
for k in "abcdefg":
    row(f"sp_{k} takeover", f"SP{k}_sw", "sw"); row(f"sp_{k} M3 alone", f"SP{k}_sw", "gram")
for k in range(1, 9):
    row(f"spr_{k} t0 (specialist)", f"SPR{k}_t0", "gram", onset=0)
    row(f"spr_{k} takeover", f"SPR{k}_sw", "sw"); row(f"spr_{k} M3 alone", f"SPR{k}_sw", "gram")
for f, on in (("SPR_PP", ON), ("SPRt0_PP", 0)):
    d = load(f)
    if d is None:
        continue
    for k in range(8):
        row(f"EXP-P spr_{k + 1}", f, "full", d["fgrp"] == k, onset=on)
