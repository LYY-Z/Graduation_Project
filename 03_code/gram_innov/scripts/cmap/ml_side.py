# -*- coding: utf-8 -*-
"""12-11 §7.47 item 5 (a): mid64 evals split by fault side. Per key, sets A (trained) and B (unseen), fault at 5 s: mean upright
for combinations with dead motors only on the left (FL / RL = even actuator indices), only on the right (odd), on both sides;
and for A, combinations whose mirror is also in A vs not. Same upright definition as ca_mid.py (surv * up998).
Usage: ml_side.py results/ca KEY [KEY ...]"""
import os, sys
import numpy as np
RD = sys.argv[1]; keys = sys.argv[2:]
P = open(os.path.join(RD, "mid64_pick.txt")).read().splitlines()
get = lambda k: next(l.split("=", 1)[1] for l in P if l.startswith(k + "=")).split(";")
A, B = get("A_LIST"), get("B_LIST"); MA = {l.split("|")[1]: l.endswith("mirror_in_A=1") for l in P if l.startswith("A|")}


def side(c):
    m = [int(x) for x in c.split("+")]; L = sum(1 for x in m if x % 2 == 0); R = len(m) - L
    return "left only" if R == 0 else "right only" if L == 0 else "both sides"


def up(f, G):
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        return None
    d = np.load(p); g = d["fgrp"]; u = d["full_surv"] * d["full_up998"]
    return np.array([u[g == k].mean() for k in range(len(G))])


print("| key | set | left only | right only | both sides | A: mirror also in A | A: mirror not in A |")
print("|---|---|---|---|---|---|---|")
for k in keys:
    for s, G in (("A", A), ("B", B)):
        u = up(f"MID{s}_{k}", G)
        if u is None:
            print(f"| {k} | {s} | missing |||||"); continue
        sd = np.array([side(c) for c in G])
        cell = lambda sel: f"{u[sel].mean():.2f} (n={int(sel.sum())})" if sel.any() else "–"
        mi = np.array([MA.get(c, False) for c in G])
        print(f"| {k} | {s} | {cell(sd == 'left only')} | {cell(sd == 'right only')} | {cell(sd == 'both sides')} | "
              f"{cell(mi) if s == 'A' else '–'} | {cell(~mi) if s == 'A' else '–'} |")
