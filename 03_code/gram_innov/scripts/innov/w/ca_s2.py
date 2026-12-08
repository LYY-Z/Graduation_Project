"""12-08 S2 read-out: shared-leg mini-generalist vs the MLP mini-generalist (P1), S3 groups, true info, upright.
S3 groups: 0 none | 1-4 whole leg FL FR RL RR | 5-8 thigh+knee FL FR RL RR | 9 b FL knee+wheel | 10 c diag knees |
11 d thighs FL+FR | 12 f FL thigh+knee + RR knee | 13 g 4 dead.  Trained configurations: a=5 b=9 c=10 d=11 e=1 f=12 g=13.
Usage: python ca_s2.py results/ca LABEL:KEY [...]   (files S3_<KEY>.npz and S3t0_<KEY>.npz, mode full)"""
import os
import sys

import numpy as np

RD = sys.argv[1]
SP = [("a", 5), ("b", 9), ("c", 10), ("d", 11), ("e", 1), ("f", 12), ("g", 13)]
UN = [("FL whole", 1), ("FR whole", 2), ("RL whole", 3), ("RR whole", 4), ("FL th+kn", 5), ("FR th+kn", 6), ("RL th+kn", 7), ("RR th+kn", 8)]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def grp(d, m="full"):
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]; tr = d[m + "_sum_trk_orig"].astype(float) / (15.0 * 1.5)
    f = d["fgrp"]
    return {g: u[f == g].mean() for g in range(14)}, tr[f == 0].mean(), {g: int((f == g).sum()) for g in range(14)}


R = {}
for spec in sys.argv[2:]:
    lab, key = spec.split(":")
    for on, pre in (("5 s", "S3_"), ("t=0", "S3t0_")):
        p = os.path.join(RD, pre + key + ".npz")
        if os.path.exists(p):
            R[(lab, on)] = grp(np.load(p))
print("## trained configurations a-g + no-fault tracking (upright)\n")
print("| system | onset | " + " | ".join(n for n, _ in SP) + " | mean a-f | tracking |")
print("|---|---|" + "---|" * (len(SP) + 2))
for (lab, on), (u, tr, n) in R.items():
    print(f"| {lab} | {on} | " + " | ".join(f"{u[g]:.2f}" for _, g in SP) + f" | {np.mean([u[g] for _, g in SP[:6]]):.2f} | {tr:.2f} |")
print("\n## unseen-leg table (only FL configurations were trained)\n")
print("| system | onset | " + " | ".join(n for n, _ in UN) + " |")
print("|---|---|" + "---|" * len(UN))
for (lab, on), (u, tr, n) in R.items():
    print(f"| {lab} | {on} | " + " | ".join(f"{u[g]:.2f}" for _, g in UN) + " |")
k0 = next(iter(R.values()))[2]
print(f"\nrobots per group (first system): {k0}")
