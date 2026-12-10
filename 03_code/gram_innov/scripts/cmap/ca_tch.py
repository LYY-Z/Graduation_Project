"""12-10 §7.27 readout (teacher guidance). ca_d720.py expects files D720{b,a}[TB]_<KEY>, but teach_run.sh names the jobs
<KEY>_D720{b,a}[TB] and <KEY>_B2 / <KEY>_S3; this script reads either naming (KEY_xxx first, then xxx_KEY).
Definitions copied from ca_d720.py base() / ca_pbal.py pr(): upright = surv * up998 > 0.5 (normal eval rule);
upright-and-driving = upright and (along-command speed >= 0.5 |cmd| or |cmd| < 0.2); groups = fgrp in W_DMASK order FL, FR, RL, RR.
TB files (W_TERMBASE=1): survived (full_surv), upright, upright-and-driving.
Usage: ca_tch.py results/ca results/ca/groups_B2.json KEY [KEY ...]"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"]); keys = sys.argv[3:]
LEGS = ["FL", "FR", "RL", "RR"]
C = [("1 dead", ["1_hip", "1_thigh", "1_calf", "1_wheel"]),
     ("2 dead (leg joints)", ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]),
     ("2 wheels", ["2_two_wheels"]), ("3 dead", ["3_random"]), ("4 dead", ["4_random"])]
S3 = [("whole leg", [1, 2, 3, 4]), ("a FL th+kn", [5]), ("b FL kn+wh", [9]), ("c", [10]), ("d", [11]), ("e FL whole", [1]),
      ("f", [12]), ("g 4 dead", [13])]


def ld(key, s):
    for f in (f"{key}_{s}", f"{s}_{key}"):
        p = os.path.join(RD, f + ".npz")
        if os.path.exists(p):
            return np.load(p)
    return None


def pr(d):
    m = "full"
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = (d[m + "_surv"] * d[upk]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = up & ((along >= 0.5 * c) | (c < 0.2))
    return up, drv, d[m + "_surv"] > 0.5


print("D720 per leg: upright / upright-and-driving (TB: survived / upright / upright-and-driving); front = mean of FL, FR\n")
print("| key | case | FL | FR | RL | RR | front upright | front driving |"); print("|---|---|---|---|---|---|---|---|")
for k in keys:
    for case in ("b", "a", "bTB", "aTB"):
        d = ld(k, f"D720{case}")
        if d is None:
            print(f"| {k} | {case} | missing |||||| "); continue
        up, drv, sv = pr(d); g = d["fgrp"]
        cells = []
        for L in range(4):
            s = g == L
            cells.append((f"{sv[s].mean():.3f} / " if "TB" in case else "") + f"{up[s].mean():.3f} / {drv[s].mean():.3f}")
        fu = np.mean([up[g == L].mean() for L in (0, 1)]); fd = np.mean([drv[g == L].mean() for L in (0, 1)])
        print(f"| {k} | {case} | " + " | ".join(cells) + f" | {fu:.3f} | {fd:.3f} |")
print("\nB2 / S3 (fault at 5 s): upright / upright-and-driving; tracking = sum_trk_orig / 22.5 over B2 no-fault groups\n")
rows = {}
for k in keys:
    r = {}; d = ld(k, "B2")
    if d is not None:
        up, drv, _ = pr(d); g = gcls[d["fgrp"]]
        for nm, cl in C:
            s = np.isin(g, cl); r["B2 " + nm] = f"{up[s].mean():.3f} / {drv[s].mean():.3f}"
        r["B2 tracking"] = f"{(d['full_sum_trk_orig'].astype(float) / 22.5)[g == 'none'].mean():.3f}"
    d = ld(k, "S3")
    if d is not None:
        up, drv, _ = pr(d)
        for nm, gs in S3:
            s = np.isin(d["fgrp"], gs); r["S3 " + nm] = f"{up[s].mean():.3f} / {drv[s].mean():.3f}"
    rows[k] = r
cols = []
for k in keys:
    cols += [c for c in rows[k] if c not in cols]
print("| quantity | " + " | ".join(keys) + " |"); print("|---|" + "---|" * len(keys))
for c in cols:
    print(f"| {c} | " + " | ".join(rows[k].get(c, "–") for k in keys) + " |")
