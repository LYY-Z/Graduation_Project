"""12-08 S2 extra read-out: single-actuator faults (group 0 none, group 1+i = actuator i alone; actuator i = joint type i // 4
(hip, thigh, knee, wheel) of leg i % 4 (FL, FR, RL, RR)), upright, true info.
Usage: python ca_s1a.py results/ca LABEL:KEY [...]   (files S1A_<KEY>.npz = fault at 5 s, S1At0_<KEY>.npz = from t=0)"""
import os
import sys

import numpy as np

RD = sys.argv[1]
LEGS, TYP = ["FL", "FR", "RL", "RR"], ["hip", "thigh", "knee", "wheel"]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


print("| system | fault at | " + " | ".join(f"{l} {t}" for l in LEGS for t in TYP) + " | none |")
print("|---|---|" + "---|" * 17)
for spec in sys.argv[2:]:
    lab, key = spec.split(":")
    for on, pre in (("5 s", "S1A_"), ("t=0", "S1At0_")):
        p = os.path.join(RD, pre + key + ".npz")
        if not os.path.exists(p):
            print(f"| {lab} | {on} | not available |"); continue
        d = np.load(p); m = "full"
        u = d[m + "_surv"].astype(float) * d[upk(d, m)]; f = d["fgrp"]
        cell = lambda g: f"{u[f == g].mean():.2f}"
        print(f"| {lab} | {on} | " + " | ".join(cell(1 + T * 4 + L) for L in range(4) for T in range(4)) + f" | {cell(0)} |")
d = np.load(os.path.join(RD, "S1A_" + sys.argv[2].split(":")[1] + ".npz"))
print(f"\nrobots per group: min {min((d['fgrp'] == g).sum() for g in range(17))}, max {max((d['fgrp'] == g).sum() for g in range(17))}")
