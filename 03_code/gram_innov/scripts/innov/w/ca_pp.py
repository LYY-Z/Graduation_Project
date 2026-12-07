"""12-07 EXP-P read-out: privileged generalist PP (true context, trained on 0-4 dead + whole leg) vs fault-trained M2/M4 (deployed,
teacher) vs M3 on the B2 classes (results/ca/B2_<key>.npz, same 4096 robots / commands / configurations), plus the closed loop
(B2_PPxc, mode xc = classifier output instead of the true motor entries), plus the S3 rows (whole legs, thigh+knee, specialist
configurations) next to the specialists (oracle switch at onset, SP<k>_sw, different robot sample of 2048).
Cell = survival / upright; nominal tracking = tracking score of the no-fault groups.
Usage: python ca_pp.py results/ca results/ca/groups_B2.json results/ca/groups_B2S.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
G = json.load(open(sys.argv[2])); gcls = np.array(G["class"])
ORDER = ["none", "1_hip", "1_thigh", "1_calf", "1_wheel", "2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored",
         "2_sameside", "2_two_wheels", "3_random", "4_random"]
COLS = [("B2_PP", "full", "PP (true info)"), ("B2_PPxc", "xc", "PP + classifier"), ("B2_M3", "gram", "M3"),
        ("B2_M2s1", "gram", "M2 s1"), ("B2_M2s2", "gram", "M2 s2"), ("B2_M4s1", "gram", "M4 s1"), ("B2_M4s2", "gram", "M4 s2"),
        ("B2_M2s1", "full", "M2 s1 teacher"), ("B2_M4s1", "full", "M4 s1 teacher"), ("B2_M4s2", "full", "M4 s2 teacher")]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def met(d, m, sel, tp=15.0):
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]; tr = d[m + "_sum_trk_orig"].astype(float) / (tp * 1.5)
    return s[sel].mean(), u[sel].mean(), tr[sel].mean(), int(sel.sum())


D = {}
for f, m, lab in COLS:
    p = os.path.join(RD, f + ".npz")
    if os.path.exists(p) and f not in D:
        D[f] = np.load(p)
cols = [(f, m, lab) for f, m, lab in COLS if f in D and m + "_surv" in D[f].files]
print("## EXP-P on B2 (fault at 5 s, 4096 robots, 160 configurations): survival / upright\n")
print("| class (n) | " + " | ".join(l for _, _, l in cols) + " |"); print("|---|" + "---|" * len(cols))
for cl in ORDER:
    cells = []; n = 0
    for f, m, lab in cols:
        d = D[f]; sel = gcls[d["fgrp"]] == cl
        s, u, tr, n = met(d, m, sel)
        cells.append(f"{s:.2f} / {u:.2f}")
    print(f"| {cl} ({n}) | " + " | ".join(cells) + " |")
print("\nnominal tracking (no-fault groups, after 5 s): " + ", ".join(f"{lab} {met(D[f], m, gcls[D[f]['fgrp']] == 'none')[2]:.2f}" for f, m, lab in cols))

G2 = json.load(open(sys.argv[3])); NAMES = ["none", "whole leg FL", "whole leg FR", "whole leg RL", "whole leg RR", "FL thigh+knee (a)", "FR thigh+knee",
                                            "RL thigh+knee", "RR thigh+knee", "FL knee+wheel (b)", "diag knees FL+RR (c)", "thighs FL+FR (d)",
                                            "FL thigh+knee + RR knee (f)", "4 dead (g)"]
SP = {5: "a", 9: "b", 10: "c", 11: "d", 1: "e", 12: "f", 13: "g"}
S3 = [("S3_PP", "full", "PP (true info)"), ("S3_M4s1", "gram", "M4 s1"), ("S3_M4s2", "gram", "M4 s2"), ("S3_M2s1", "gram", "M2 s1"),
      ("S3_M4s1", "full", "M4 s1 teacher"), ("S3_M4s2", "full", "M4 s2 teacher")]
D3 = {f: np.load(os.path.join(RD, f + ".npz")) for f, _, _ in S3 if os.path.exists(os.path.join(RD, f + ".npz"))}
c3 = [(f, m, l) for f, m, l in S3 if f in D3]
print("\n## EXP-P on the whole-leg / thigh+knee / specialist configurations (fault at 5 s, 4096 robots): survival / upright\n")
print("| configuration | " + " | ".join(l for _, _, l in c3) + " | specialist, switch at onset (2048 other robots) |")
print("|---|" + "---|" * (len(c3) + 1))
for gi, nm in enumerate(NAMES):
    cells = []
    for f, m, l in c3:
        d = D3[f]; s, u, tr, n = met(d, m, d["fgrp"] == gi); cells.append(f"{s:.2f} / {u:.2f}")
    spc = "-"
    if gi in SP and os.path.exists(os.path.join(RD, f"SP{SP[gi]}_sw.npz")):
        d = np.load(os.path.join(RD, f"SP{SP[gi]}_sw.npz")); s, u, tr, n = met(d, "sw", np.ones(len(d["fgrp"]), bool)); spc = f"{s:.2f} / {u:.2f}"
    print(f"| {nm} | " + " | ".join(cells) + f" | {spc} |")
