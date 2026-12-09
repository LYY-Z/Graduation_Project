"""12-09 §7.13 per-class extras for B2_<key> (fault at 5 s): upright, upright-and-driving, share of upright robots that drive
(= driving / upright), share fallen (eval rule) and fall-time split after the fault onset (0-0.5 s / 0.5-2 s / later), as shares of
the fallen robots. Upright / driving as ca_pbal.py. Usage: ca_pclass.py results/ca results/ca/groups_B2.json KEY [KEY ...]"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"]); keys = sys.argv[3:]
C = [("1 dead", ["1_hip", "1_thigh", "1_calf", "1_wheel"]),
     ("2 dead (leg joints)", ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]),
     ("2 wheels", ["2_two_wheels"]), ("3 dead", ["3_random"]), ("4 dead", ["4_random"])]
print("| key | class | upright / driving | driving among upright | fallen (eval rule) | fall time after fault 0-0.5 / 0.5-2 / >2 s (of fallen) |")
print("|---|---|---|---|---|---|")
for k in keys:
    p = os.path.join(RD, f"B2_{k}.npz")
    if not os.path.exists(p):
        print(f"| {k} | missing |" + " |" * 4); continue
    d = np.load(p); m = "full"
    onset = int(json.load(open(os.path.join(RD, f"B2_{k}.json")))["cmap_env"].get("W_ONSET", "0"))
    upk = [x for x in d.files if x.startswith(m + "_up") and x[len(m) + 3:].isdigit() and int(x[len(m) + 3:]) > 900][0]
    up = d[m + "_surv"].astype(bool) & (d[upk] > 0)
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1); drv = up & ((along >= 0.5 * c) | (c < 0.2))
    tf = d[m + "_tfall"]; fell = tf >= 0; rel = (tf - onset) * 0.02
    g = gcls[d["fgrp"]]
    for nm, cl in C:
        s = np.isin(g, cl); fs = s & fell; n = max(int(fs.sum()), 1)
        sp = [((rel < 0.5) & fs).sum() / n, ((rel >= 0.5) & (rel < 2) & fs).sum() / n, ((rel >= 2) & fs).sum() / n]
        print(f"| {k} | {nm} | {up[s].mean():.2f} / {drv[s].mean():.2f} | {drv[s].sum() / max(up[s].sum(), 1):.2f} | {fs.sum() / s.sum():.2f} | "
              f"{sp[0]:.2f} / {sp[1]:.2f} / {sp[2]:.2f} |")
