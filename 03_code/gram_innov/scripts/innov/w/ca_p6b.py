"""12-08 P6b (go2w_p6b2_s1) read-out: upright per fault class (B2 + whole leg from S3, fault at 5 s), true info and closed loop.
'2 dead (6 classes)' = mean of the 5 leg-joint pair classes + two wheels (the definition of the P6 / P6b rule);
'2 dead (5 classes)' = leg-joint pairs only (the step-6 summary table).
Usage: python ca_p6b.py results/ca results/ca/groups_B2.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
gcls = np.array(json.load(open(sys.argv[2]))["class"])
C1 = ["1_hip", "1_thigh", "1_calf", "1_wheel"]
C2 = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]


def ld(f):
    p = os.path.join(RD, f + ".npz")
    return np.load(p) if os.path.exists(p) else None


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def m3(d, m, sel):
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]; tr = d[m + "_sum_trk_orig"].astype(float) / (15.0 * 1.5)
    return u[sel].mean(), tr[sel].mean()


ROWS = [("EXP-P true info (10000 it)", "B2_PP", "S3_PP", "full"), ("EXP-P + MLP round-3 classifier", "DG3_B2", "DG3_S3", "xc"),
        ("P3 GRAM + kdead deployed", "B2_GK", "S3_GK", "gram"),
        ("P6b true info", "B2_P6bT", "S3_P6bT", "full"),
        ("P6b + n1 classifier, probabilities (xcp)", "P6bC_B2", "P6bC_S3", "xcp"), ("P6b + n1 classifier, threshold (xc)", "P6bC_B2", "P6bC_S3", "xc"),
        ("P6b + DAgger round on P6b, probabilities (xcp)", "P6bD_B2", "P6bD_S3", "xcp"), ("P6b + DAgger round on P6b, threshold (xc)", "P6bD_B2", "P6bD_S3", "xc")]
print("| system | 1 dead | 2 dead (6 classes) | 2 dead (5 leg classes) | 2 wheels | 3 dead | 4 dead | whole leg | tracking (no fault) |")
print("|---|---|---|---|---|---|---|---|---|")
for nm, b2, s3, m in ROWS:
    b, s = ld(b2), ld(s3)
    if b is None or s is None or m + "_surv" not in b.files:
        print(f"| {nm} | not available |"); continue
    c = gcls[b["fgrp"]]
    two5 = np.mean([m3(b, m, c == k)[0] for k in C2]); tw = m3(b, m, c == "2_two_wheels")[0]
    two6 = np.mean([m3(b, m, c == k)[0] for k in C2 + ["2_two_wheels"]])
    r = [np.mean([m3(b, m, c == k)[0] for k in C1]), two6, two5, tw, m3(b, m, c == "3_random")[0], m3(b, m, c == "4_random")[0],
         m3(s, m, np.isin(s["fgrp"], [1, 2, 3, 4]))[0], m3(b, m, c == "none")[1]]
    print(f"| {nm} | " + " | ".join(f"{x:.2f}" for x in r) + " |")
