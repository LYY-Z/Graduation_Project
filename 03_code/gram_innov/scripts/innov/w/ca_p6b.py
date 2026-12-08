# -*- coding: utf-8 -*-
"""12-08 P6b step 1 read-out: round-3 classifier watching frozen EXP-P (true context drives, mode xcv) with noise-free vs
sampled actions. Per file: fault-free robots with any false flag during the run (xc_tff >= 0) and flagged at the end (xc_fin),
per-actuator recall at the end of the run (dead actuators flagged / dead actuators; all robots, final alive step), share of
faulted robots fully correct at the end, median time to fully correct, and upright (to show how much the noise itself hurts).
Usage: python ca_p6b.py results/ca results/ca/groups_B2.json P6B1_det P6B1_smp [...]"""
import json
import sys

import numpy as np

RD = sys.argv[1]; gcls = np.array(json.load(open(sys.argv[2]))["class"])
print("| run | upright, no fault / faulted | fault-free: any false flag during run | fault-free: flagged at end | recall of dead actuators at end | faulted: fully correct at end | median time to fully correct (s) |")
print("|---|---|---|---|---|---|---|")
for f in sys.argv[3:]:
    d = np.load(f"{RD}/{f}.npz"); m = "xcv"
    c = gcls[d["fgrp"]]; nf = c == "none"
    up = d[m + "_surv"] * d[[k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]]
    tff = d[m + "_xc_tff"]; fin = d[m + "_xc_fin"].astype(bool); dead = d["fmask"].astype(bool); tc = d[m + "_xc_tc"].astype(float)
    rec = (fin & dead).sum() / max(dead.sum(), 1)
    full = (fin == dead).all(-1)[~nf].mean()
    tc2 = tc[~nf]; tc2[tc2 < 0] = np.inf
    print(f"| {f} | {up[nf].mean():.2f} / {up[~nf].mean():.2f} | {(tff[nf] >= 0).mean():.3f} | {fin[nf].any(-1).mean():.3f} | {rec:.2f} | {full:.2f} | {np.median(tc2) * 0.02:.2f} |")
