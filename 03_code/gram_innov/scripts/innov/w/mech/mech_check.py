"""Mechanism cross-checks of go2w_model against the W_MECH logs (12-05).
(1) residual line-of-action distance of a dead thigh/knee: predicted from the leg's own gravity moment, |g_j| / |F|,
    at each env's mean joint angles and mean contact force, vs the measured miss distance (doc 4.3: 0.071 / 0.057 m).
(2) dead-hip leg: measured mean hip angle in the capability-map runs vs the model's passive hanging angle.
Usage: python mech_check.py <results/w dir> [pred.json]"""
import json
import os
import sys

import numpy as np

from go2w_model import LEGS, Robot

D = sys.argv[1]
rob = Robot()
for tag in ("wmech3_fault_s1/legdead", "wmech_wfault_s2/legdead"):
    p = os.path.join(D, tag)
    if not os.path.exists(p + ".npz"):
        continue
    z = np.load(p + ".npz"); js = json.load(open(p + ".json"))
    names, kind = js["actuators"], js["kind"]
    if "gram_m_c" not in z.files:
        print(tag, "no mechanism sums"); continue
    fact, aleg = z["fact"], z["act_leg"]; surv = z["gram_surv"] > 0.5
    c = z["gram_m_c"]; jp = z["gram_jpos"]; hb = z["gram_height"]
    fx = z["gram_m_fx_c"] / np.maximum(c, 1); fz = z["gram_m_fz_c"] / np.maximum(c, 1)
    mt = z["gram_m_miss_t"] / np.maximum(c, 1); mc = z["gram_m_miss_c"] / np.maximum(c, 1)
    print(f"== {tag}")
    for K, jidx, miss in (("thigh", 1, mt), ("calf", 2, mc)):
        E = [e for e in np.where(np.array(kind)[fact] == K)[0] if surv[e] and c[e, aleg[fact[e]]] > 50]
        pr, me, gm, ff = [], [], [], []
        for e in E[:400]:
            L = LEGS[aleg[fact[e]]]
            q = {n: jp[e, i] for i, n in enumerate(names[:12])}
            T, Jn = rob.fk(q, float(hb[e]))
            pc, _ = rob.contact(T, L)
            terms = rob.leg_terms(T, Jn, L, pc)
            g = terms[K][1]
            li = LEGS.index(L); F = np.hypot(fx[e, li], fz[e, li])
            pr.append(abs(g) / F); me.append(miss[e, li]); gm.append(g); ff.append(F)
        pr, me = np.array(pr), np.array(me)
        print(f" dead {K}: n={len(pr)} gravity moment {np.mean(gm):+.2f} Nm, |F| {np.mean(ff):.1f} N; predicted residual "
              f"{pr.mean():.4f} m (p50 {np.median(pr):.4f}); measured {me.mean():.4f} m (p50 {np.median(me):.4f}); corr {np.corrcoef(pr, me)[0, 1]:+.2f}")
# dead hip angle
for s in ("wcap_s1", "wcap_s2"):
    for tag, L in (("hipFL", "FL"), ("hipRR", "RR")):
        p = os.path.join(D, s, tag)
        z = np.load(p + ".npz"); js = json.load(open(p + ".json")); names = js["actuators"]
        i = names.index(f"{L}_hip_joint"); jp = z["gram_jpos"][:, i]; sq = z["gram_jpos_sq"][:, i]
        sv = z["gram_surv"] > 0.5
        hp = os.path.join(D, s, "healthy"); zh = np.load(hp + ".npz")
        sd = np.sqrt(np.maximum(sq - jp ** 2, 0))
        print(f"{s} {tag}: dead {L} hip mean angle {jp[sv].mean():+.3f} rad (within-episode std {sd[sv].mean():.3f}); healthy same joint "
              f"{zh['gram_jpos'][:, i].mean():+.3f}; model hanging angle at base 0.40: {'-0.563' if L[1] == 'L' else '+0.563'} "
              f"(negative = foot inward for a left leg)")
