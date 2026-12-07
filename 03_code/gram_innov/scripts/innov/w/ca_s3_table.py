"""12-07 step 4 item 3: whole-leg-dead and one-leg thigh+knee (+ the specialist configurations b, c, d, f, g) on all existing models.
Reads results/ca/<prefix>_<model>.npz (prefix S3 = fault at 5 s, S3t0 = from t=0) and groups_B2S.json; optional specialist results
SP<x>_t0 / SP<x>_sw. Cell = survival / upright (and tracking, mean speed along the command after onset).
Usage: python ca_s3_table.py results/ca results/ca/groups_B2S.json"""
import json
import os
import sys

import numpy as np

RD, GJ = sys.argv[1], sys.argv[2]
G = json.load(open(GJ)); groups = G["groups"]
NAMES = ["none", "whole leg FL", "whole leg FR", "whole leg RL", "whole leg RR", "FL thigh+knee (a)", "FR thigh+knee", "RL thigh+knee", "RR thigh+knee",
         "FL knee+wheel (b)", "diag knees FL+RR (c)", "thighs FL+FR (d)", "FL thigh+knee + RR knee (f)", "RR hip, FL thigh, RL thigh, RR knee (g)"]
COLS = [("M1", "gram", "K1"), ("M1", "zero", "K1 z=0"), ("M1", "full", "K1 teacher"), ("M1s2", "gram", "K1 s2"), ("M0", "gram", "M0"), ("M0s2", "gram", "M0 s2"),
        ("RLf1", "gram", "K2"), ("M2s1", "gram", "M2 s1"), ("M2s2", "gram", "M2 s2"), ("M2s4", "gram", "M2 s4"), ("M3", "gram", "M3"),
        ("M4s1", "gram", "M4 s1"), ("M4s2", "gram", "M4 s2"), ("M2s1", "full", "M2 s1 teacher"), ("M4s1", "full", "M4 s1 teacher"), ("M4s2", "full", "M4 s2 teacher")]
SP = {5: "a", 9: "b", 10: "c", 11: "d", 1: "e", 12: "f", 13: "g"}
SPCFG = {"a": [4, 8], "b": [8, 12], "c": [8, 11], "d": [4, 5], "e": [0, 4, 8, 12], "f": [4, 8, 11], "g": [3, 4, 6, 11]}


def metr(d, m, sel, t_post):
    uk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    s = d[m + "_surv"].astype(float); u = s * d[uk]; tr = d[m + "_sum_trk_orig"].astype(float) / (t_post * 1.5)
    sp = d[m + "_sum_prog"].astype(float) / t_post if m + "_sum_prog" in d.files else np.full_like(s, np.nan)
    return s[sel].mean(), u[sel].mean(), tr[sel].mean(), sp[sel].mean(), int(sel.sum())


for pre, tp, title in (("S3", 15.0, "fault at 5 s while driving (4096 robots, n per configuration in the first column)"),
                       ("S3t0", 20.0, "fault from t=0 (2048 robots)")):
    D = {}
    for key, m, lab in COLS:
        p = os.path.join(RD, f"{pre}_{key}.npz")
        if os.path.exists(p):
            D.setdefault(key, np.load(p))
    labs = [lab for key, m, lab in COLS if key in D]
    print(f"\n## {title}: survival / upright\n")
    print("| configuration (n) | " + " | ".join(labs) + " | specialist |")
    print("|---|" + "---|" * (len(labs) + 1))
    for gi, nm in enumerate(NAMES):
        cells, n_ = [], 0
        for key, m, lab in COLS:
            if key not in D:
                continue
            d = D[key]; sel = d["fgrp"] == gi
            s, u, tr, sp, n_ = metr(d, m, sel, tp)
            cells.append(f"{s:.2f} / {u:.2f}")
        spc = "-"
        if gi in SP:
            f_ = os.path.join(RD, f"SP{SP[gi]}_{'sw' if pre == 'S3' else 't0'}.npz")
            if os.path.exists(f_):
                d = np.load(f_); sel = np.ones(len(d["fgrp"]), bool); m = "sw" if pre == "S3" else "gram"
                s, u, tr, sp, _ = metr(d, m, sel, tp)
                spc = f"**{s:.2f} / {u:.2f}** ({SP[gi]})"
        print(f"| {nm} ({n_}) | " + " | ".join(cells) + f" | {spc} |")
    print(f"\n## {title}: tracking (0-1) / mean speed along the command (m/s)\n")
    print("| configuration | " + " | ".join(labs) + " | specialist |")
    print("|---|" + "---|" * (len(labs) + 1))
    for gi, nm in enumerate(NAMES):
        cells = []
        for key, m, lab in COLS:
            if key not in D:
                continue
            d = D[key]; s, u, tr, sp, _ = metr(d, m, d["fgrp"] == gi, tp)
            cells.append(f"{tr:.2f} / {sp:.2f}")
        spc = "-"
        if gi in SP:
            f_ = os.path.join(RD, f"SP{SP[gi]}_{'sw' if pre == 'S3' else 't0'}.npz")
            if os.path.exists(f_):
                d = np.load(f_); m = "sw" if pre == "S3" else "gram"
                s, u, tr, sp, _ = metr(d, m, np.ones(len(d["fgrp"]), bool), tp)
                spc = f"{tr:.2f} / {sp:.2f}"
        print(f"| {nm} | " + " | ".join(cells) + f" | {spc} |")
# specialist detail: M3 alone vs M3 -> specialist at 5 s, and specialist from t=0
print("\n## specialists on their own configuration (2048 robots each)\n")
print("| specialist | dead | from t=0: surv / upright / track / speed | at 5 s, M3 alone | at 5 s, M3 then specialist (oracle switch) |")
print("|---|---|---|---|---|")
for k, cfg in SPCFG.items():
    a = os.path.join(RD, f"SP{k}_t0.npz"); b = os.path.join(RD, f"SP{k}_sw.npz")
    def fm(path, m, tp):
        if not os.path.exists(path):
            return "-"
        d = np.load(path); s, u, tr, sp, _ = metr(d, m, np.ones(len(d["fgrp"]), bool), tp)
        return f"{s:.2f} / {u:.2f} / {tr:.2f} / {sp:.2f}"
    print(f"| {k} | {cfg} | {fm(a, 'gram', 20.0)} | {fm(b, 'gram', 15.0)} | {fm(b, 'sw', 15.0)} |")
