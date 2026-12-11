"""12-11 night: MOE200 readout (mode moe; same definitions as ca_tch.py) and KSZ/KSL readout. Read-only.
Usage: python final_read.py   (run in gram_innov)"""
import json, os
import numpy as np

cls = np.array(json.load(open("results/ca/groups_B2.json"))["class"])


def pr(d, m):
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = (d[m + "_surv"] * d[upk]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    ck = m + "_cmd" if m + "_cmd" in d.files else m + "_cmd_onset"
    c = np.linalg.norm(d[ck][:, :2], axis=-1)
    return up, up & ((along >= 0.5 * c) | (c < 0.2)), ck


def ld(n):
    p = "results/ca/" + n + ".npz"
    return np.load(p) if os.path.exists(p) else None


for k, m in (("MOE100_final", "moe"), ("MOE200", "moe")):
    d = ld(k + "_B2")
    up, dr, ck = pr(d, m)
    c = cls[d["fgrp"]]
    print(k, "cmdkey", ck)
    print("  B2", " ".join("%s %.3f/%.3f" % (cc, up[c == cc].mean(), dr[c == cc].mean()) for cc in sorted(set(c.tolist()))),
          "| trk %.3f" % (d[m + "_sum_trk_orig"][c == "none"] / 22.5).mean())
    for s in ("b", "a"):
        e = ld(k + "_D720" + s)
        u, r, _ = pr(e, m)
        g = e["fgrp"]
        print("  D720", s, "front %.3f/%.3f" % (u[g < 2].mean(), r[g < 2].mean()), "per leg", [round(float(u[g == i].mean()), 3) for i in range(4)])
    e = ld(k + "_S3")
    u, r, _ = pr(e, m)
    g = e["fgrp"]
    print("  S3 per grp upright", [round(float(u[g == i].mean()), 3) for i in np.unique(g)], "whole-leg grp1-4 %.3f" % u[(g >= 1) & (g <= 4)].mean())
e = ld("S3_PHS100")
if e is not None:
    u, _, _ = pr(e, "full")
    g = e["fgrp"]
    print("PHS100 S3 per grp upright", [round(float(u[g == i].mean()), 3) for i in np.unique(g)], "whole-leg grp1-4 %.3f" % u[(g >= 1) & (g <= 4)].mean())

for k in ("KSZ_RJMm100", "KSL_RJMm100"):
    d = ld(k)
    if d is None:
        print(k, "missing")
        continue
    fs = d.files
    print(k, "keys with err:", [x for x in fs if x.startswith("full_") and ("err" in x or x.endswith("_ex"))][:12])
    up, _, _ = pr(d, "full")
    g = d["fgrp"]
    for i in np.unique(g):
        s = g == i
        fm = d["fmask"][s][0]
        ex = " ".join("%s %.3f" % (x, d[x][s].mean()) for x in ("full_ex", "full_verr_orig", "full_vel_err") if x in fs)
        print("  grp", int(i), "dead", np.nonzero(fm)[0].tolist(), "n", int(s.sum()), "upright %.3f" % up[s].mean(), ex)
