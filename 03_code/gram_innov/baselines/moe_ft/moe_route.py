"""12-11 §7.47 item 1 (no training): which expert each robot of a MoE eval was routed to after the fault, from the eval's own
per-robot dead mask (fmask, 16 actuators 0-11 legs hip/thigh/calf x FL FR RL RR, 12-15 wheels) and the authors' rule as used in
training and in moe_eval (moe_ft_env.expert_index, MOEFT_NUM_EXPERTS=4: classes same-side / diagonal -> expert 0).
Usage: moe_route.py <npz> <groups_B2.json>
Prints (a) per B2 class and per number dead: share of robots per expert + upright per expert;
(b) every expert-0 case separately: n, upright, upright-and-driving, tracking (sum_trk_orig / 22.5, the ca_tch.py B2 definition).
Upright / driving definitions copied from tmp/ca_tch_any2.py pr()."""
import json, sys
import numpy as np

d = np.load(sys.argv[1]); gcls = np.array(json.load(open(sys.argv[2]))["class"])
m = "moe" if any(k.startswith("moe_") for k in d.files) else "full"
fm = d["fmask"].astype(bool)
legs = np.stack([fm[:, [L, 4 + L, 8 + L, 12 + L]].any(1) for L in range(4)], 1)   # FL FR RL RR down
nd = legs.sum(1)
idx = np.zeros(len(fm), int)
idx[(legs[:, 0] | legs[:, 1]) & (nd == 1)] = 1
idx[(legs[:, 2] | legs[:, 3]) & (nd == 1)] = 2
idx[legs[:, 2] & legs[:, 3] & (nd == 2)] = 3
case = np.array(["no fault"] * len(fm), dtype=object)
case[nd == 1] = "one leg"
case[(nd == 2) & legs[:, 0] & legs[:, 1]] = "both front (FL+FR)"
case[(nd == 2) & legs[:, 2] & legs[:, 3]] = "both rear"
case[(nd == 2) & ((legs[:, 0] & legs[:, 2]) | (legs[:, 1] & legs[:, 3]))] = "same side"
case[(nd == 2) & ((legs[:, 0] & legs[:, 3]) | (legs[:, 1] & legs[:, 2]))] = "diagonal"
case[nd == 3] = "3 legs"
case[nd == 4] = "4 legs"
upk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
up = (d[m + "_surv"] * d[upk]) > 0.5
along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
drv = up & ((along >= 0.5 * c) | (c < 0.2))
trk = d[m + "_sum_trk_orig"].astype(float) / 22.5
g = gcls[d["fgrp"]]
ndead = fm.sum(1)
print(f"file {sys.argv[1]}; robots {len(fm)}; mode {m}\n")
print("(a) routing after the fault: share of robots per expert (upright of those robots)\n")
print("| group | n | expert 0 | expert 1 (one front) | expert 2 (one rear) | expert 3 (both rear) |")
print("|---|---|---|---|---|---|")
rows = [("B2 class " + k, g == k) for k in sorted(set(g))] + [(f"{k} dead (any class)", ndead == k) for k in range(5)]
for nm, s in rows:
    if s.sum() == 0:
        continue
    cells = []
    for e in range(4):
        se = s & (idx == e)
        cells.append(f"{se.sum() / s.sum():.3f} ({up[se].mean():.3f})" if se.any() else "0.000")
    print(f"| {nm} | {s.sum()} | " + " | ".join(cells) + " |")
print("\n(b) expert-0 cases (legs down after the fault; a leg is down if any of its 4 actuators is dead)\n")
print("| case | dead actuators | n | upright | upright & driving | tracking (sum_trk_orig/22.5) |")
print("|---|---|---|---|---|---|")
for cs in ["no fault", "both front (FL+FR)", "same side", "diagonal", "3 legs", "4 legs"]:
    s = (idx == 0) & (case == cs)
    if s.any():
        print(f"| {cs} | {sorted(set(ndead[s].tolist()))} | {s.sum()} | {up[s].mean():.3f} | {drv[s].mean():.3f} | {trk[s].mean():.3f} |")
print("\n(c) routed to experts 1-3, for comparison\n")
for e in (1, 2, 3):
    s = idx == e
    if s.any():
        print(f"expert {e}: n {s.sum()}, upright {up[s].mean():.3f}, driving {drv[s].mean():.3f}, tracking {trk[s].mean():.3f}")
