"""12-09 §7.15/§7.16: base-only-termination diagnostic on the 8 'zero' combinations, files TBZ_<key> (fault 5 s) / TBZt0_<key> (t=0)
(ca_eval W_TERMBASE=1). Per combination and all 8: survived 20 s (base-only), upright by our metric (alive, tilt < 30 deg, h > 0.25 m
at 19.96 s), eval-rule contact ever, and among survivors: mean contact share of the faulted time (> 1 N) of head / wheels / calves /
thighs / hips (legs averaged), height and tilt 8-20 s, along-command speed / |command| (5-20 s, commands >= 0.2 m/s).
Usage: ca_tbz.py results/ca KEY [KEY ...]"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; keys = sys.argv[2:]
Z8 = ["4+7+12", "1+8+12", "5+8+9", "1+4+12", "4+5+9", "3+5+9", "4+12+14", "5+6+9"]
print("| file | combination | survived | upright | ever eval-rule contact | survivors: head / wheel / calf / thigh / hip contact | "
      "height 8-20 s (m) | tilt 8-20 s (deg) | along-cmd speed / cmd |")
print("|---|---|---|---|---|---|---|---|---|")
for k in keys:
    for pre in ("TBZ_", "TBZt0_"):
        p = os.path.join(RD, pre + k + ".npz")
        if not os.path.exists(p):
            print(f"| {pre}{k} | missing |" + " |" * 7); continue
        d = np.load(p); m = "full"
        names = json.load(open(os.path.join(RD, pre + k + ".json")))["cmap_env"]["W_DMASK"].split(":", 1)[1].split(";")
        nm = np.array(names)[d["fgrp"]]
        sv = d[m + "_surv"].astype(bool)
        upk = [x for x in d.files if x.startswith(m + "_up") and x[len(m) + 3:].isdigit() and int(x[len(m) + 3:]) > 900][0]
        up = sv & (d[upk] > 0); ef = d[m + "_tb_tevalfall"] >= 0
        c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1); v = d[m + "_tb_v520"]
        for cb in Z8 + ["all 8"]:
            s = np.ones(len(nm), bool) if cb == "all 8" else nm == cb
            r = s & sv; rc = r & (c >= 0.2)
            f = lambda key, legs=True: (d[m + key][r].mean() if r.any() else float("nan"))
            cont = "/".join(f"{x:.2f}" for x in (f("_tb_headc"), f("_tb_footc"), f("_tb_calfc"), f("_tb_thighc"), f("_tb_hipc")))
            print(f"| {pre}{k} | {cb} | {sv[s].mean():.2f} | {up[s].mean():.2f} | {ef[s].mean():.2f} | {cont} | "
                  f"{d[m + '_tb_h820'][r].mean():.2f} | {d[m + '_tb_tilt820'][r].mean():.0f} | "
                  f"{(v[rc] / c[rc]).mean() if rc.any() else float('nan'):.2f} |")
