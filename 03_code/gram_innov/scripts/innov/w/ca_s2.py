"""12-07 step 4 item 2: identification vs control for fault-trained GRAM models (results/ca/S2_<model>.npz, B2 configurations, onset step 250,
time series every 5 steps = 0.1 s of the deployed run: alpha, z_base (history estimate before alpha), z_teacher).
Outputs (markdown): (a) estimate error vs teacher over time after onset, per class; settle time; (b) nearest-centroid classification of the
configuration from the latent at 0.2/0.5/1/2 s; (c) survival given 'estimate converged by 0.5 s'; (d) teacher with delay (td_N modes).
Usage: python ca_s2.py results/ca results/ca/groups_B2.json S2_M4s1 [S2_M2s1 ...]"""
import json
import os
import sys

import numpy as np

RD, GJ = sys.argv[1], sys.argv[2]
G = json.load(open(GJ)); gcls = np.array(G["class"]); groups = [tuple(g) for g in G["groups"]]
TWO = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]
ORDER = ["none", "1_hip", "1_thigh", "1_calf", "1_wheel"] + TWO + ["2_two_wheels", "3_random", "4_random"]
ON = 250
for f in sys.argv[3:]:
    p = os.path.join(RD, f + ".npz")
    if not os.path.exists(p):
        print(f"\n({f}: not there yet)"); continue
    d = np.load(p); g = d["fgrp"]; c = gcls[g]; st = d["ts_steps"]
    al = d["gram_ts_alpha"].astype(float)[..., 0]; zb = d["gram_ts_zb"].astype(float); zt = d["gram_ts_zt"].astype(float)
    up = d["gram_ts_up"].astype(float)[..., 0] > 0
    za = al[..., None] * zb
    err = np.linalg.norm(za - zt, axis=-1) / (np.linalg.norm(zt, axis=-1) + 1e-9)          # deployed latent vs teacher
    errb = np.linalg.norm(zb - zt, axis=-1) / (np.linalg.norm(zt, axis=-1) + 1e-9)
    pre = (st >= ON - 50) & (st < ON)
    thr = 2 * np.median(err[:, pre][up[:, pre]])
    print(f"\n# {f}: identification after the fault (deployed run, n per class below; threshold for 'converged' = 2 x median pre-fault error = {thr:.2f})\n")
    taus = [0.2, 0.5, 1.0, 2.0, 4.0]
    ti = {tau: int(np.argmin(np.abs(st - (ON + tau / 0.02)))) for tau in taus}
    print("## (a) relative error of the deployed latent (alpha z) vs the teacher latent; alpha; settle time\n")
    print("| class | n | before | " + " | ".join(f"err {t} s" for t in taus) + " | alpha 0.5 s | alpha 2 s | converged by 0.5 s / 1 s / 2 s (alive robots) | median settle time s (stays below threshold for 0.5 s) |")
    print("|---|---|---|" + "---|" * len(taus) + "---|---|---|---|")
    post = st >= ON
    settle = np.full(len(g), np.inf)
    below = err < thr
    idx_post = np.where(post)[0]
    for e in range(len(g)):
        b = below[e, idx_post] & up[e, idx_post]
        for k in range(len(idx_post) - 5):
            if b[k:k + 5].all():
                settle[e] = (st[idx_post[k]] - ON) * 0.02; break
    for cl in ORDER:
        s = c == cl
        if not s.any():
            continue
        m_ = lambda arr, j: np.nanmean(np.where(up[s][:, j], arr[s][:, j], np.nan))   # noqa: E731
        conv = [(settle[s] <= t).sum() / max(up[s][:, ti[min(taus, key=lambda x: abs(x - t))]].sum(), 1) for t in (0.5, 1.0, 2.0)]
        fin = settle[s][np.isfinite(settle[s])]
        print(f"| {cl} | {s.sum()} | {np.nanmean(np.where(up[s][:, pre], err[s][:, pre], np.nan)):.2f} | " +
              " | ".join(f"{m_(err, ti[t]):.2f}" for t in taus) + f" | {m_(al, ti[0.5]):.2f} | {m_(al, ti[2.0]):.2f} | " +
              " / ".join(f"{x:.2f}" for x in conv) + f" | {np.median(fin) if len(fin) else float('nan'):.2f} (n {len(fin)}) |")
    # (b) nearest-centroid classification of the configuration (merged duplicate groups), among all configurations with <= 2 dead
    cfg = np.array([groups[i] for i in g], dtype=object)
    keys = sorted(set(groups[i] for i in range(len(groups)) if len(groups[i]) <= 2))
    kid = {k: j for j, k in enumerate(keys)}
    lab = np.array([kid.get(groups[i], -1) for i in g])
    late = (st >= ON + 50) & (st < ON + 150)
    print("\n## (b) which configuration is it? nearest centroid among the", len(keys), "configurations with <= 2 dead (centroids = mean teacher latent 1-3 s after onset over alive robots; chance =", f"{1 / len(keys):.3f})\n")
    cent = np.zeros((len(keys), zt.shape[-1])); ok = np.zeros(len(keys), bool)
    for j in range(len(keys)):
        s = lab == j
        v = zt[s][:, late][up[s][:, late]]
        if len(v):
            cent[j] = v.mean(0); ok[j] = True
    # estimate centroids at each tau: fit on half of the robots of each configuration, test on the other half
    print("| class | " + " | ".join(f"teacher z {t} s" for t in taus[:4]) + " | " + " | ".join(f"estimate alpha z {t} s" for t in taus[:4]) + " | " + " | ".join(f"estimate, own centroids {t} s" for t in taus[:4]) + " |")
    print("|---|" + "---|" * 12)
    res = {}
    for t in taus[:4]:
        j_ = ti[t]
        alive = up[:, j_] & (lab >= 0)
        def nc(Z, C):
            dd = ((Z[:, None, :] - C[None, :, :]) ** 2).sum(-1); dd[:, ~ok] = np.inf
            return dd.argmin(1)
        pt = nc(zt[:, j_], cent); pe = nc(za[:, j_], cent)
        ev = ((np.arange(len(g)) // G["G"]) % 2 == 0)   # split by repetition of the group list (env i has group i % G)
        C2 = np.zeros_like(cent); ok2 = np.zeros(len(keys), bool)
        for j in range(len(keys)):
            s = (lab == j) & alive & ev
            if s.any():
                C2[j] = za[s, j_].mean(0); ok2[j] = True
        dd = ((za[:, j_][:, None, :] - C2[None]) ** 2).sum(-1); dd[:, ~ok2] = np.inf; pe2 = dd.argmin(1)
        res[t] = (pt, pe, pe2, alive, ev)
    for cl in ORDER[:10]:
        s = c == cl
        row = []
        for which in (0, 1, 2):
            for t in taus[:4]:
                pt, pe, pe2, alive, ev = res[t]
                pr = (pt, pe, pe2)[which]
                sel = s & alive & ((~ev) if which == 2 else True)
                row.append(f"{(pr[sel] == lab[sel]).mean():.2f}" if sel.any() else "-")
        print(f"| {cl} | " + " | ".join(row) + " |")
    # (c) survival given converged by 0.5 s (robots alive at 0.5 s)
    print("\n## (c) survival / upright to 20 s, for robots alive 0.5 s after onset, split by 'estimate converged by 0.5 s'\n")
    upk = [k for k in d.files if k.startswith("gram_up") and k[7:].isdigit() and int(k[7:]) > 900][0]
    surv = d["gram_surv"].astype(float); upr = d[upk].astype(float) * surv
    print("| class | n converged | surv / upright converged | n not converged | surv / upright not converged |")
    print("|---|---|---|---|---|")
    a5 = up[:, ti[0.5]]
    for cl in ORDER:
        s = (c == cl) & a5
        if not s.any():
            continue
        cv = s & (settle <= 0.5); nv = s & ~(settle <= 0.5)
        f_ = lambda m: f"{surv[m].mean():.2f} / {upr[m].mean():.2f}" if m.any() else "-"   # noqa: E731
        print(f"| {cl} | {cv.sum()} | {f_(cv)} | {nv.sum()} | {f_(nv)} |")
    # (d) teacher with delay
    ms = [m for m in ("gram", "td_5", "td_15", "td_25", "td_50", "full") if m + "_surv" in d.files]
    print("\n## (d) teacher latent from onset + delay (td_N = N steps of 0.02 s; gram = never, full = from onset): survival / upright\n")
    print("| class | " + " | ".join({"gram": "deployed", "td_5": "0.1 s", "td_15": "0.3 s", "td_25": "0.5 s", "td_50": "1.0 s", "full": "teacher (0 s)"}[m] for m in ms) + " |")
    print("|---|" + "---|" * len(ms))
    for cl in ORDER:
        s = c == cl
        cells = []
        for m in ms:
            uk = [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]
            sv = d[m + "_surv"].astype(float)
            cells.append(f"{sv[s].mean():.2f} / {(sv * d[uk])[s].mean():.2f}")
        print(f"| {cl} | " + " | ".join(cells) + " |")
