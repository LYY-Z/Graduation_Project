"""12-07 onset-state analysis: does survival after a sudden fault depend on the robot's state at the fault instant?
Reads the OS_* reruns (same jobs as B2 / S3 / SP<k>_sw, plus per-env state at the onset step, npz <mode>_onst (n, 29):
cmd vx vy wz | base lin vel body 3 | base ang vel body 3 | height | projected gravity 3 | 12 leg joints (actuator order) | wheel fz FL FR RL RR).
Robots used: B2 two-dead leg-involving classes (not two wheels) + S3 whole-leg groups 1-4; specialist runs a, e all robots.
Output: upright rate in 5 quantile bins per quantity per model; logistic fit (configuration fixed effects + standardized state),
held-out AUC with vs without state; K2 vs ours posture at onset (no-fault robots).
Usage: python ca_os.py results/ca results/ca/groups_B2.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
gcls = np.array(json.load(open(sys.argv[2]))["class"])
CL2 = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]
MODELS = [("M4 s1", [("OS_B2_M4s1", "gram", "b2"), ("OS_S3_M4s1", "gram", "s3")]),
          ("M3", [("OS_B2_M3", "gram", "b2"), ("OS_S3_M3", "gram", "s3")]),
          ("K2 (robot_lab)", [("OS_B2_RLf1", "gram", "b2"), ("OS_S3_RLf1", "gram", "s3")]),
          ("EXP-P true info", [("OS_B2_PP", "full", "b2"), ("OS_S3_PP", "full", "s3")]),
          ("specialist a+e (switch at onset)", [("OS_SPa_sw", "sw", "all"), ("OS_SPe_sw", "sw", "all")])]
LSIGN = np.array([1, -1, 1, -1])   # FL FR RL RR: +1 left
FSIGN = np.array([1, 1, -1, -1])   # +1 front


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def feats(o, mask):
    cmd, v, w, h, g, q, fz = o[:, 0:3], o[:, 3:6], o[:, 6:9], o[:, 9], o[:, 10:13], o[:, 13:25], o[:, 25:29]
    roll = np.degrees(np.arctan2(-g[:, 1], -g[:, 2])); pitch = np.degrees(np.arctan2(g[:, 0], -g[:, 2]))   # roll>0 left side up; pitch>0 nose down
    legdead = np.zeros((len(o), 4))
    for a in range(16):
        legdead[:, a % 4] += mask[:, a] * (1.0 if a < 12 else 0.5)          # joints count more than the wheel for the "primary" dead leg
    anyd = legdead > 0
    pl = legdead.argmax(1)
    lat = (anyd * LSIGN).sum(1) / np.maximum(anyd.sum(1), 1); lon = (anyd * FSIGN).sum(1) / np.maximum(anyd.sum(1), 1)
    r_ = np.arange(len(o))
    fzc = np.clip(fz, 0, None); share = (fzc * anyd).sum(1) / np.maximum(fzc.sum(1), 1e-6)
    F = {"cmd |vx|": np.abs(cmd[:, 0]), "cmd |vy|": np.abs(cmd[:, 1]), "cmd |wz| (turning)": np.abs(cmd[:, 2]),
         "actual |vx|": np.abs(v[:, 0]), "actual |vy|": np.abs(v[:, 1]), "actual |wz|": np.abs(w[:, 2]),
         "speed error |v-cmd|": np.linalg.norm(v[:, :2] - cmd[:, :2], axis=1),
         "base height": h, "lean toward dead side (roll, deg)": -roll * lat, "lean toward dead end (pitch, deg)": pitch * lon,
         "dead leg hip": q[r_, pl], "dead leg thigh": q[r_, 4 + pl], "dead leg calf": q[r_, 8 + pl],
         "dead legs' wheel load share": share}
    return F


def auc(y, s):
    u_, inv_, cnt_ = np.unique(s, return_inverse=True, return_counts=True)       # average ranks (ties)
    r = (np.cumsum(cnt_) - (cnt_ - 1) / 2.0)[inv_]
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / max(n1 * n0, 1)


def logit(X, y, l2=1e-2, it=50):
    b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        g = X.T @ (p - y) + l2 * b; H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(X.shape[1])
        b -= np.linalg.solve(H, g)
    return b


out = []; post = {}
P = lambda s="": out.append(s)
for name, files in MODELS:
    Fs, ys, gs = [], [], []
    for f, m, sel in files:
        p = os.path.join(RD, f + ".npz")
        if not os.path.exists(p):
            P(f"(missing {f})"); continue
        d = np.load(p)
        k = np.ones(len(d["fgrp"]), bool)
        if sel == "b2":
            k = np.isin(gcls[d["fgrp"]], CL2)
            nf = gcls[d["fgrp"]] == "none"; o = d[m + "_onst"][nf]
            post.setdefault(name, []).append(o)
        elif sel == "s3":
            k = np.isin(d["fgrp"], [1, 2, 3, 4])
        o = d[m + "_onst"][k]; mk = d["fmask"][k]
        up = (d[m + "_surv"].astype(float) * d[upk(d, m)])[k]
        po = os.path.join(RD, f[3:] + ".npz")                                       # original run, same robots / commands / configurations
        if os.path.exists(po) and m + "_surv" in np.load(po).files:
            d0 = np.load(po); up0 = (d0[m + "_surv"].astype(float) * d0[upk(d0, m)])[k]
            P(f"({f}: same robot upright in original run and rerun agree {np.mean(up0 == up):.2f}; upright {up0.mean():.2f} vs {up.mean():.2f})")
        Fs.append(feats(o, mk)); ys.append(up); gs.append(np.array([f + ":" + str(x) for x in d["fgrp"][k]]))
    if not Fs:
        continue
    keys = list(Fs[0]); F = {kk: np.concatenate([x[kk] for x in Fs]) for kk in keys}; y = np.concatenate(ys); g = np.concatenate(gs)
    P(f"### {name}: {len(y)} robots, upright {y.mean():.2f}\n")
    P("| quantity at onset | bin edges (20/40/60/80 %) | upright, bins 1-5 (low → high) | best − worst |"); P("|---|---|---|---|")
    rows = []
    for kk in keys:
        x = F[kk]; e = np.quantile(x, [0.2, 0.4, 0.6, 0.8]); b = np.digitize(x, e)
        r = [y[b == i].mean() if (b == i).sum() > 20 else np.nan for i in range(5)]
        rows.append((np.nanmax(r) - np.nanmin(r), kk, e, r))
        P(f"| {kk} | {' / '.join(f'{v:.2f}' for v in e)} | {' '.join(f'{v:.2f}' for v in r)} | {np.nanmax(r) - np.nanmin(r):.2f} |")
    # logistic: configuration fixed effects + standardized state; held-out AUC (even/odd split) with vs without state
    ug, gi = np.unique(g, return_inverse=True); G = np.eye(len(ug))[gi]
    Xs = np.stack([(F[kk] - F[kk].mean()) / (F[kk].std() + 1e-9) for kk in keys], 1)
    tr = np.random.default_rng(0).random(len(y)) < 0.5; te = ~tr                # random half split (robots are assigned to groups cyclically)
    b0 = logit(G[tr], y[tr]); b1 = logit(np.hstack([G, Xs])[tr], y[tr])
    a0 = auc(y[te], G[te] @ b0); a1 = auc(y[te], np.hstack([G, Xs])[te] @ b1)
    bf = logit(np.hstack([G, Xs]), y); cs = bf[len(ug):]
    top = np.argsort(-np.abs(cs))[:3]
    P(f"\nlogistic (configuration fixed effects + 14 standardized quantities): held-out AUC configuration only {a0:.3f} → with state {a1:.3f}. "
      "Largest effects (odds ratio per +1 SD): " + "; ".join(f"{keys[i]} {np.exp(cs[i]):.2f}" for i in top) + "\n")
P("### posture at onset, no-fault robots of B2 (mean over robots and the 4 legs; joint angles rad)\n")
P("| model | base height m | hip | thigh | calf | actual speed m/s | front / rear wheel load share |"); P("|---|---|---|---|---|---|---|")
for name, L in post.items():
    o = np.concatenate(L); q = o[:, 13:25]; fz = np.clip(o[:, 25:29], 0, None); s = fz.sum(1, keepdims=True) + 1e-6
    P(f"| {name} | {o[:, 9].mean():.3f} | {np.abs(q[:, 0:4]).mean():.2f} (abs) | {q[:, 4:8].mean():.2f} | {q[:, 8:12].mean():.2f} | "
      f"{np.linalg.norm(o[:, 3:5], axis=1).mean():.2f} | {(fz[:, :2] / s).sum(1).mean():.2f} / {(fz[:, 2:] / s).sum(1).mean():.2f} |")
print("\n".join(out))
