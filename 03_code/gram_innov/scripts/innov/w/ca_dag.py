"""12-07 step 5.4 read-out: closed-loop identifier (EXP-P policy + classifier) after DAgger rounds, with / without latch.
Files results/ca/DG<tag>_B2.npz, DG<tag>_S3.npz (modes xc, xcl3, xcl8), references B2_PP/S3_PP (mode full = true info) and
B2_M4s1/S3_M4s1 (gram = M4 s1 deployed). Upright = survived 20 s and upright at the end.
Per-env logs from ca_eval: <mode>_xc_tc (steps from onset to first fully correct vector, -1 never), <mode>_xc_fin (prediction at the
last alive step), <mode>_xc_tff (first step with a false flag).
Usage: python ca_dag.py results/ca results/ca/groups_B2.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
gcls = np.array(json.load(open(sys.argv[2]))["class"])
C1 = ["1_hip", "1_thigh", "1_calf", "1_wheel"]
C2 = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside", "2_two_wheels"]
ORDER = ["none"] + C1 + C2 + ["3_random", "4_random", "whole leg"]
TAGS = [("0", "original (true-info data, onset −2 s … +1.2 s)"), ("F", "true-info data, whole run (control)"),
        ("1", "DAgger round 1"), ("2", "DAgger round 2"), ("3", "DAgger round 3")]
MODES = [("xc", "no latch"), ("xcl3", "latch N=3"), ("xcl8", "latch N=8")]


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def cls_of(d, which):
    if which == "B2":
        return gcls[d["fgrp"]]
    g = d["fgrp"]; return np.where(g == 0, "none_s3", np.where(np.isin(g, [1, 2, 3, 4]), "whole leg", "other"))


def load(b2, s3, m):
    out = {}
    for f, w in ((b2, "B2"), (s3, "S3")):
        p = os.path.join(RD, f + ".npz")
        if not os.path.exists(p):
            return None
        d = np.load(p)
        if m + "_surv" not in d.files:
            return None
        c = cls_of(d, w); up = d[m + "_surv"].astype(float) * d[upk(d, m)]
        dead = d["fmask"].astype(bool) if "fmask" in d.files else np.zeros((len(c), 16), bool)
        rec = {"c": c, "up": up, "dead": dead}
        if m + "_xc_tc" in d.files:
            rec.update(tc=d[m + "_xc_tc"], fin=d[m + "_xc_fin"].astype(bool), tff=d[m + "_xc_tff"])
        out[w] = rec
    return out


def ups(R):
    r = {}
    for cl in ORDER:
        if cl == "whole leg":
            k = R["S3"]["c"] == cl; r[cl] = R["S3"]["up"][k].mean()
        else:
            k = R["B2"]["c"] == cl; r[cl] = R["B2"]["up"][k].mean()
    return r


TRUE = ups(load("B2_PP", "S3_PP", "full")); M4 = ups(load("B2_M4s1", "S3_M4s1", "gram"))
L = []
P = L.append
P("## summary (upright rate; 1-dead = mean of the 4 one-dead classes, 2-dead = mean of the 6 two-dead classes)\n")
P("| classifier | latch | none | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | worst gap to true info, 1-/2-dead classes | false flag at 20 s, fault-free robots | median time to fully correct, 1 / 2 / 3 / 4 dead / whole leg (s) | rule met |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|")
row = lambda u: [u["none"], np.mean([u[c] for c in C1]), np.mean([u[c] for c in C2]), u["3_random"], u["4_random"], u["whole leg"]]
P("| true info (upper) | – | " + " | ".join(f"{v:.2f}" for v in row(TRUE)) + " | – | – | – | – |")
P("| M4 s1 deployed | – | " + " | ".join(f"{v:.2f}" for v in row(M4)) + " | – | – | – | – |")
DET = {}
for tg, tname in TAGS:
    for m, mname in MODES:
        R = load(f"DG{tg}_B2", f"DG{tg}_S3", m)
        if R is None:
            continue
        u = ups(R); DET[(tg, m)] = (u, R)
        gap = max(TRUE[c] - u[c] for c in C1 + C2)
        ffk = np.concatenate([R["B2"]["fin"][R["B2"]["c"] == "none"].any(-1), R["S3"]["fin"][R["S3"]["c"] == "none_s3"].any(-1)])
        ff = ffk.mean()
        med = []
        for kk in ("1_", "2_", "3_", "4_", "whole leg"):
            src = R["S3"] if kk == "whole leg" else R["B2"]
            k = (src["c"] == kk) if kk == "whole leg" else np.char.startswith(src["c"].astype(str), kk)
            tc = src["tc"][k].astype(float); tc[tc < 0] = np.inf
            md = np.median(tc); med.append("never" if not np.isfinite(md) else f"{md * 0.02:.2f}")
        ok = gap <= 0.05 and ff < 0.05
        P(f"| {tname} | {mname} | " + " | ".join(f"{v:.2f}" for v in row(u)) + f" | {gap:.2f} | {ff:.3f} | {' / '.join(med)} | {'yes' if ok else 'no'} |")
if DET:
    best = max(DET, key=lambda k: np.mean([DET[k][0][c] for c in C1 + C2]))
    u, R = DET[best]
    P(f"\n## per class, best closed loop ({dict(TAGS)[best[0]]}, {dict(MODES)[best[1]]}) — upright, and at the end of the run among survivors: "
      "any dead actuator missed / any healthy actuator flagged\n")
    P("| class | true info | closed loop | M4 s1 deployed | missed (survivors) | false flag (survivors) |"); P("|---|---|---|---|---|---|")
    for cl in ORDER:
        src = R["S3"] if cl == "whole leg" else R["B2"]
        k = (src["c"] == cl) & (src["up"] > 0)
        miss = (src["dead"][k] & ~src["fin"][k]).any(-1).mean() if k.any() else np.nan
        fal = (src["fin"][k] & ~src["dead"][k]).any(-1).mean() if k.any() else np.nan
        P(f"| {cl} | {TRUE[cl]:.2f} | {u[cl]:.2f} | {M4[cl]:.2f} | {miss:.2f} | {fal:.2f} |")
print("\n".join(L))
