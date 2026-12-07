"""12-07 step 5.5 curve table: true-info generalist (EXP-P) vs training budget and network width, against the specialists.
B2_<key>/S3_<key>.npz, mode full (true context). Upright = survived 20 s and upright at the end; tracking = no-fault groups.
2 dead (leg) = mean of the 5 two-dead classes that involve a leg joint; whole leg = S3 groups 1-4.
Specialists = oracle switch at onset (SP<k>_sw, mode sw; another sample of 2048 robots).
Usage: python ca_pq.py results/ca results/ca/groups_B2.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
gcls = np.array(json.load(open(sys.argv[2]))["class"])
C1 = ["1_hip", "1_thigh", "1_calf", "1_wheel"]
C2 = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]
SPG = [("a", 5), ("b", 9), ("c", 10), ("d", 11), ("f", 12), ("g", 13), ("e", 1)]   # specialist letter, S3 group
ROWS = [("PP", "original EXP-P, 512-256-128, 10000 it"), ("PQ5k", "(a) 512-256-128, 5000 it"), ("PQ10k", "(a) 10000 it"), ("PQ15k", "(a) 15000 it"),
        ("PQ20k", "(a) 20000 it"), ("PQ25k", "(a) 25000 it"), ("PQ30k", "(a) 30000 it"),
        ("PW5k", "(b) 1024-512-256, 5000 it"), ("PW10k", "(b) 10000 it"), ("PW15k", "(b) 15000 it")]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def met(d, m, sel):
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]; tr = d[m + "_sum_trk_orig"].astype(float) / (15.0 * 1.5)
    return u[sel].mean(), tr[sel].mean()


print("| model | tracking (no fault) | 1 dead | 2 dead (leg, B2) | 3 dead (B2) | 4 dead (B2) | whole leg | " + " | ".join(f"spec. config {l}" for l, _ in SPG) + " |")
print("|---|" + "---|" * (6 + len(SPG)))
sp = []
for l, g in SPG:
    p = os.path.join(RD, f"SP{l}_sw.npz")
    sp.append(met(np.load(p), "sw", slice(None))[0] if os.path.exists(p) else np.nan)
print("| specialist (switch at onset) | – | – | – | – | – | – | " + " | ".join(f"{v:.2f}" for v in sp) + " |")
for key, name in ROWS:
    pb, ps = os.path.join(RD, f"B2_{key}.npz"), os.path.join(RD, f"S3_{key}.npz")
    if not (os.path.exists(pb) and os.path.exists(ps)):
        print(f"| {name} | (not evaluated) |"); continue
    b, s = np.load(pb), np.load(ps); c = gcls[b["fgrp"]]
    trk = met(b, "full", c == "none")[1]
    u1 = np.mean([met(b, "full", c == k)[0] for k in C1]); u2 = np.mean([met(b, "full", c == k)[0] for k in C2])
    u3 = met(b, "full", c == "3_random")[0]; u4 = met(b, "full", c == "4_random")[0]
    wl = met(s, "full", np.isin(s["fgrp"], [1, 2, 3, 4]))[0]
    spc = [met(s, "full", s["fgrp"] == g)[0] for _, g in SPG]
    print(f"| {name} | {trk:.2f} | {u1:.2f} | {u2:.2f} | {u3:.2f} | {u4:.2f} | {wl:.2f} | " + " | ".join(f"{v:.2f}" for v in spc) + " |")
