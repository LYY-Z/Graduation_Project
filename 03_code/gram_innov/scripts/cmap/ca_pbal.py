"""12-09 §7.12 readout: B2 rule quantities per key (fault at 5 s, file B2_<key>; t=0 file B2t0_<key> if present):
upright and upright-and-driving for 3 dead / 4 dead (+ 1 dead, 2 dead leg joints, 2 wheels), nominal tracking of the no-fault
groups (ca_pp.py definition: sum_trk_orig / 22.5). Upright / driving as ca_drive2.py. S3 whole legs and a-g as ca_drive2.py
(file S3_<key>, S3t0_<key>). Usage: ca_pbal.py results/ca results/ca/groups_B2.json KEY [KEY ...]"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"]); keys = sys.argv[3:]
C = [("1 dead", ["1_hip", "1_thigh", "1_calf", "1_wheel"]),
     ("2 dead (leg joints)", ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]),
     ("2 wheels", ["2_two_wheels"]), ("3 dead", ["3_random"]), ("4 dead", ["4_random"])]
S3 = [("whole leg (all 4)", [1, 2, 3, 4]), ("a FL th+kn", [5]), ("b FL kn+wh", [9]), ("c", [10]), ("d", [11]), ("e FL whole", [1]),
      ("f", [12]), ("g 4 dead", [13])]


def ld(f):
    p = os.path.join(RD, f + ".npz"); return np.load(p) if os.path.exists(p) else None


def mode(d):
    return "full" if "full_surv" in d.files else d.files[0].split("_")[0]


def pr(d):
    m = mode(d)
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = d[m + "_surv"].astype(bool) & (d[upk] > 0)
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = up & ((along >= 0.5 * c) | (c < 0.2))
    return up, drv, d[m + "_sum_trk_orig"].astype(float) / 22.5


rows = {}
for k in keys:
    r = {}
    for tag, f in (("5s", f"B2_{k}"), ("t0", f"B2t0_{k}")):
        d = ld(f)
        if d is None:
            continue
        up, drv, tr = pr(d); g = gcls[d["fgrp"]]
        for nm, cl in C:
            s = np.isin(g, cl); r[(tag, nm)] = f"{up[s].mean():.2f} / {drv[s].mean():.2f}"
        r[(tag, "tracking")] = f"{tr[g == 'none'].mean():.2f}"
    for tag, f in (("S3 5s", f"S3_{k}"), ("S3 t0", f"S3t0_{k}")):
        d = ld(f)
        if d is None:
            continue
        up, drv, _ = pr(d)
        for nm, gs in S3:
            s = np.isin(d["fgrp"], gs); r[(tag, nm)] = f"{up[s].mean():.2f} / {drv[s].mean():.2f}"
    rows[k] = r
allc = []
for k in keys:
    for c in rows[k]:
        if c not in allc:
            allc.append(c)
print("Cell = upright / upright-and-driving (tracking: nominal tracking score, no-fault groups of B2).\n")
print("| quantity | " + " | ".join(keys) + " |"); print("|---|" + "---|" * len(keys))
for c in allc:
    print(f"| {c[0]} {c[1]} | " + " | ".join(rows[k].get(c, "–") for k in keys) + " |")
