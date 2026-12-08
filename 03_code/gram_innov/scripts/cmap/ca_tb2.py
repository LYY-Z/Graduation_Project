"""12-09 §7.13 (1b): which bodies touch the ground (> 1 N, contact-history max) for files TB2_<id> (W_TERMBASE=1 + per-body logging),
share of the faulted alive time, mean over robots. Rows: eval-fallen survivors (survive base-only, touched hip/thigh/head once)
vs upright survivors (our metric at 19.96 s). Legs FL FR RL RR. Usage: ca_tb2.py results/ca results/ca/groups_B2.json"""
import json, os, sys
import numpy as np
RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"])
ZERO8 = ["4+7+12", "1+8+12", "5+8+9", "1+4+12", "4+5+9", "3+5+9", "4+12+14", "5+6+9"]
f = lambda a: "/".join(f"{x:.2f}" for x in a)
print("| job | group | robots | n | wheel (foot) FL/FR/RL/RR | calf | thigh | hip | head |")
print("|---|---|---|---|---|---|---|---|---|")
for job, kind in (("MIDA_MID10k", "A"), ("MIDAt0_MID10k", "A"), ("B2_PP", "B2")):
    p = os.path.join(RD, "TB2_" + job + ".npz")
    if not os.path.exists(p):
        print(f"| {job} | missing |" + " |" * 7); continue
    d = np.load(p); m = "full"
    if kind == "A":
        names = json.load(open(os.path.join(RD, "TB2_" + job + ".json")))["cmap_env"]["W_DMASK"].split(":", 1)[1].split(";")
        z = np.isin(np.array(names)[d["fgrp"]], ZERO8); G = [("the 8 'zero'", z), ("other 56", ~z)]
    else:
        g = gcls[d["fgrp"]]; G = [("3 dead", g == "3_random"), ("4 dead", g == "4_random")]
    sv = d[m + "_surv"].astype(bool); ef = d[m + "_tb_tevalfall"] >= 0
    upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
    up = sv & (d[upk] > 0)
    for gn, s in G:
        for rn, r in (("eval-fallen survivors, not upright", s & sv & ef & ~up), ("upright survivors", s & up)):
            if not r.any():
                print(f"| {job} | {gn} | {rn} | 0 |" + " |" * 5); continue
            print(f"| {job} | {gn} | {rn} | {int(r.sum())} | {f(d[m + '_tb_footc'][r].mean(0))} | {f(d[m + '_tb_calfc'][r].mean(0))} | "
                  f"{f(d[m + '_tb_thighc'][r].mean(0))} | {f(d[m + '_tb_hipc'][r].mean(0))} | {d[m + '_tb_headc'][r].mean():.2f} |")
