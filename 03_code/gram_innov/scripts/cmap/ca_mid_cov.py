"""12-08 §7.7 item 4: per-combination tables for a mid key. For each B combination: legs involved, how many of its three single
faults (actuator = (leg, joint type)) occur in some trained combination, how many of its three pairs occur together in some
trained combination (0-3), whether its left-right mirror is trained; upright at 5 s / t=0 and upright-and-driving at 5 s.
Trained set = A of mid64_pick.txt (or T of mid256_pick.txt with --t256). Also means grouped by covered pairs.
Usage: ca_mid_cov.py results/ca KEY [--t256]"""
import os, sys, itertools
import numpy as np
RD, key = sys.argv[1], sys.argv[2]; t256 = "--t256" in sys.argv
P = open(os.path.join(RD, "mid64_pick.txt")).read().splitlines()
get = lambda L, k: [tuple(int(x) for x in c.split("+")) for c in next(l.split("=", 1)[1] for l in L if l.startswith(k + "=")).split(";")]
A, B = get(P, "A_LIST"), get(P, "B_LIST")
TR = get(open(os.path.join(RD, "mid256_pick.txt")).read().splitlines(), "T_LIST") if t256 else A
T_ = ["hip", "thigh", "knee", "wheel"]; L_ = ["FL", "FR", "RL", "RR"]; MIR = [1, 0, 3, 2]
mir = lambda c: tuple(sorted((a // 4) * 4 + MIR[a % 4] for a in c))
nm = lambda c: ", ".join(f"{L_[a % 4]} {T_[a // 4]}" for a in c)
singles = {a for c in TR for a in c}
pairs = {p for c in TR for p in itertools.combinations(c, 2)}
TRs = set(TR)


def per_grp(f, n):
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        return None
    d = np.load(p); m = "full"; g = d["fgrp"]
    up = d[m + "_surv"] * d[m + "_up998"]
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6)
    c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = (up > 0.5) & ((along >= 0.5 * c) | (c < 0.2))
    return np.array([up[g == k].mean() for k in range(n)]), np.array([drv[g == k].mean() for k in range(n)])


for S, nmS in ((A, "A"), (B, "B")):
    r5, r0 = per_grp(f"MID{nmS}_{key}", len(S)), per_grp(f"MID{nmS}t0_{key}", len(S))
    if r5 is None:
        continue
    print(f"### {key}, set {nmS} ({len(S)}), sorted by upright at 5 s; trained set = {'T (256)' if t256 else 'A (64)'}\n")
    print("| combination | legs | singles trained (0-3) | pairs trained (0-3) | mirror trained | upright 5 s | upright t=0 | upright-and-driving 5 s |")
    print("|---|---|---|---|---|---|---|---|")
    rows = []
    for k in np.argsort(r5[0]):
        c = S[k]
        ns = sum(a in singles for a in c); np_ = sum(p in pairs for p in itertools.combinations(c, 2))
        rows.append((len({a % 4 for a in c}), ns, np_, mir(c) in TRs, r5[0][k], r0[0][k] if r0 is not None else np.nan, r5[1][k]))
        print(f"| {'+'.join(map(str, c))} ({nm(c)}) | {rows[-1][0]} | {ns} | {np_} | {int(rows[-1][3])} | {r5[0][k]:.2f} | {rows[-1][5]:.2f} | {r5[1][k]:.2f} |")
    if nmS == "B":
        R = np.array([[x[0], x[1], x[2], x[3], x[4], x[5], x[6]] for x in rows], float)
        print("\nB grouped (mean upright 5 s / t=0 / upright-and-driving 5 s; n combinations):\n")
        for col, lab in ((2, "pairs trained"), (0, "legs"), (1, "singles trained"), (3, "mirror trained")):
            for v in np.unique(R[:, col]):
                s = R[:, col] == v
                print(f"- {lab} = {int(v)}: {R[s, 4].mean():.2f} / {R[s, 5].mean():.2f} / {R[s, 6].mean():.2f} (n={s.sum()})")
        nm_ = R[:, 3] == 0
        print("- B others only (mirror not trained), by pairs trained: " + "; ".join(
            f"{int(v)}: {R[nm_ & (R[:, 2] == v), 4].mean():.2f} (n={(nm_ & (R[:, 2] == v)).sum()})" for v in np.unique(R[nm_, 2])))
    print()
