# -*- coding: utf-8 -*-
"""12-08 P8 read-out: symmetry wrapper (evaluation only). Files results/ca/P8_<model>_<S3|S3t0>.npz, modes full / mll / mlr / mfb / mlrfb.
S3 groups: 0 none, 1-4 whole leg FL/FR/RL/RR, 5-8 thigh+knee FL/FR/RL/RR. Upright = survived x upright at the end;
tracking = sum_trk_orig / (seconds x 1.5) over the post-onset window (15 s for onset 5 s, 20 s for onset 0), +- = standard error.
Usage: python ca_p8.py results/ca"""
import os
import sys

import numpy as np

RD = sys.argv[1]
G = {0: "no fault", 1: "FL whole leg", 2: "FR whole leg", 3: "RL whole leg", 4: "RR whole leg",
     5: "FL thigh+knee", 6: "FR thigh+knee", 7: "RL thigh+knee", 8: "RR thigh+knee"}
MODES = [("full", "plain"), ("mll", "double left-right mirror (identity)"), ("mlr", "left-right mirror"),
         ("mfb", "front-rear map"), ("mlrfb", "left-right + front-rear")]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


for mdl in ("MG10k", "PP"):
    for sp, sec in (("S3", 15.0), ("S3t0", 20.0)):
        p = os.path.join(RD, f"P8_{mdl}_{sp}.npz")
        if not os.path.exists(p):
            continue
        d = np.load(p); g = d["fgrp"]
        print(f"\n## {mdl} {'fault at 5 s' if sp == 'S3' else 'fault from t=0'}: upright (and tracking for no fault)\n")
        ms = [(m, n) for m, n in MODES if m + "_surv" in d.files]
        print("| group | " + " | ".join(n for _, n in ms) + " |"); print("|---" * (len(ms) + 1) + "|")
        for k, nm in G.items():
            sel = g == k; cells = []
            for m, _ in ms:
                u = d[m + "_surv"].astype(float) * d[upk(d, m)]
                c = f"{u[sel].mean():.2f}"
                if k == 0:
                    tr = d[m + "_sum_trk_orig"][sel] / (sec * 1.5)
                    c += f" (trk {tr.mean():.3f} +- {tr.std() / np.sqrt(sel.sum()):.3f}; up +- {u[sel].std() / np.sqrt(sel.sum()):.3f})"
                cells.append(c)
            print(f"| {nm} (n {sel.sum()}) | " + " | ".join(cells) + " |")
