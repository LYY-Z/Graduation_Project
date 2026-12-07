"""12-07 B2 main table: dead-motor configuration class x model/mode -> survival / upright / post-fault tracking.
Reads results/ca/B2_*.npz (ca_eval.py / ca_rl_eval.py, W_DMASK=grp:..., onset step 250) and results/ca/groups_B2.json.
survival = no fall-rule contact (base/hip/thigh/head) in 20 s; upright = survived AND tilt < 30 deg AND height > 0.25 m at 19.96 s;
track = tracking reward after onset / (15 s * 1.5) (0..1, 0 after a fall; random vx, vy in +-1 with heading control).
Cell = mean over robots of the class; n robots per class in the header. One training seed per model unless stated.
Usage: python ca_b2_table.py results/ca results/ca/groups_B2.json > b2_table.md (also writes b2_table.csv next to it)"""
import glob
import json
import os
import sys

import numpy as np

RD, GJ = sys.argv[1], sys.argv[2]
G = json.load(open(GJ)); gcls = np.array(G["class"])
ORDER = ["none", "1_hip", "1_thigh", "1_calf", "1_wheel", "2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored",
         "2_sameside", "2_two_wheels", "3_random", "4_random"]
LABEL = {"none": "no fault (nominal)", "1_hip": "1 hip", "1_thigh": "1 thigh", "1_calf": "1 calf (knee)", "1_wheel": "1 wheel",
         "2_sameleg_joints": "2: same leg, joint+joint", "2_sameleg_joint+wheel": "2: same leg, joint+wheel", "2_diagonal": "2: diagonal joints",
         "2_mirrored": "2: mirrored joints (left-right)", "2_sameside": "2: same side joints (front-rear)", "2_two_wheels": "2: two wheels",
         "3_random": "3 (random)", "4_random": "4 (random)"}
cols = []   # (label, file, mode prefix)
ROWS = [("K1 gram", "B2_M1", "gram"), ("K1 zero", "B2_M1", "zero"), ("K1 teacher", "B2_M1", "full"),
        ("K1 gram+deadleg0", "B2_M1", "gramPdeadleg0"), ("K1 gram+legs0", "B2_M1", "gramPlegs0"), ("K1 zero action", "B2_M1", "gramPlegs0w0"),
        ("fallback legs default", "B2_M1", "fb_def"), ("fallback legs crouch", "B2_M1", "fb_crouch"),
        ("K1s2 gram", "B2_M1s2", "gram"), ("K1s2 teacher", "B2_M1s2", "full"),
        ("M0 s1", "B2_M0", "gram"), ("M0 s2", "B2_M0s2", "gram"),
        ("K2", "B2_RLf1", "gram"), ("K2+deadleg0", "B2_RLf1_deadleg0", "gram"), ("K2+legs0", "B2_RLf1_legs0", "gram"), ("K2 zero action", "B2_RLf1_legs0w0", "gram"),
        ("M2 s1 (fault-trained)", "B2_M2s1", "gram"), ("M2 s2", "B2_M2s2", "gram"), ("M2 s4", "B2_M2s4", "gram"), ("M2 s1 teacher", "B2_M2s1", "full"),
        ("M3 (DR+fault)", "B2_M3", "gram"),
        ("M4 s1 (wider fault family)", "B2_M4s1", "gram"), ("M4 s2", "B2_M4s2", "gram"), ("M4 s1 teacher", "B2_M4s1", "full")]
cache, out, csv = {}, {}, ["row,class,n,surv,upright,track"]
for lab, f, m in ROWS:
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        continue
    if p not in cache:
        cache[p] = np.load(p)
    d = cache[p]
    if m + "_surv" not in d.files:
        continue
    g = d["fgrp"]; c = gcls[g]
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900]
    s = d[m + "_surv"].astype(float); up = d[upk[0]].astype(float) * s if upk else np.full_like(s, np.nan)
    tr = d[m + "_sum_trk_orig"].astype(float) / (15.0 * 1.5)
    out[lab] = {}
    for cl in ORDER:
        sel = c == cl
        if sel.any():
            out[lab][cl] = (int(sel.sum()), s[sel].mean(), up[sel].mean(), tr[sel].mean())
            csv.append(f"{lab},{cl},{sel.sum()},{s[sel].mean():.4f},{up[sel].mean():.4f},{tr[sel].mean():.4f}")
labs = list(out)
print("# B2 main table (auto, ca_b2_table.py): survival / upright / tracking per dead-motor class\n")
print("onset 5 s, 15 s after; unified fall rule; upright = survived and upright at 19.96 s; tracking 0-1 after onset. One cell = mean over the robots of that class (n in brackets, from the K1 run; same configuration list for every model). Seeds: 1 per row unless the row says s2/s4.\n")
for metric, idx in (("survival", 1), ("upright", 2), ("tracking", 3)):
    print(f"\n## {metric}\n")
    print("| class (n) | " + " | ".join(labs) + " |")
    print("|---|" + "---|" * len(labs))
    for cl in ORDER:
        n_ = next((out[l][cl][0] for l in labs if cl in out[l]), 0)
        print(f"| {LABEL[cl]} ({n_}) | " + " | ".join(f"{out[l][cl][idx]:.2f}" if cl in out[l] else "-" for l in labs) + " |")
open(os.path.join(RD, "b2_table.csv"), "w").write("\n".join(csv) + "\n")
# ---- K1 gram: how it falls, and what alpha / z do after the fault (time series every 10 steps)
p = os.path.join(RD, "B2_M1.npz")
if os.path.exists(p):
    d = cache.get(p) or np.load(p); g = d["fgrp"]; c = gcls[g]
    nm = list(d["fall_link_names"]); st = d["ts_steps"]
    print("\n## K1 gram after the fault: time to fall, first link on the ground, alpha and z (s1)\n")
    print("| class | fell | median s to fall after onset | most common fall link | alpha 4-5 s (before) | alpha 0.2-1 s after | alpha 1-3 s after | rel. err z_base vs teacher, before | 0.2-1 s after | cos(alpha z, teacher z) after | rel. err with teacher z of a healthy robot (z_teacher before) |")
    print("|---|" + "---|" * 10)
    tf = d["gram_tfall"]; fl = d["gram_fall_link"]
    al = d["gram_ts_alpha"].astype(float)[..., 0]; zb = d["gram_ts_zb"].astype(float); zt = d["gram_ts_zt"].astype(float)
    up = d["gram_ts_up"].astype(float)[..., 0] > 0
    W = lambda a, b: (st >= a) & (st < b)   # noqa: E731
    pre, p1, p2 = W(200, 250), W(260, 300), W(300, 400)
    re = lambda a, b: np.linalg.norm(a - b, axis=-1) / (np.linalg.norm(b, axis=-1) + 1e-9)   # noqa: E731
    for cl in ORDER:
        s = c == cl
        if not s.any():
            continue
        fe = s & (tf >= 0)
        dt = (tf[fe] - 250) * 0.02 if fe.any() else np.array([np.nan])
        links = fl[fe]; top = nm[np.bincount(links[links >= 0]).argmax()] if (links >= 0).any() else "-"
        m_ = lambda arr, w: np.nanmean(np.where(up[s][:, w], arr[s][:, w], np.nan))   # noqa: E731
        e_pre = re(zb, zt); za = al[..., None] * zb
        cs = (za * zt).sum(-1) / (np.linalg.norm(za, axis=-1) * np.linalg.norm(zt, axis=-1) + 1e-9)
        zt_pre = zt[:, pre].mean(1, keepdims=True)
        e_h = re(zt, np.broadcast_to(zt_pre, zt.shape))
        print(f"| {LABEL[cl]} | {fe.sum() / s.sum():.2f} | {np.median(dt):.2f} | {top} | {m_(al, pre):.2f} | {m_(al, p1):.2f} | {m_(al, p2):.2f} | "
              f"{m_(e_pre, pre):.2f} | {m_(e_pre, p1):.2f} | {m_(cs, p1):.2f} | {m_(e_h, p1):.2f} |")
