"""Predictions of the quasi-static force-feasibility model (go2w_model.py) for every fault condition that was simulated (12-05).
No simulation outcome is read here.  Output: JSON with, per condition, the standing margin, per-cell margins on the 5x6 command
grid of the capability map, the summary margin M_A and the minimum friction for leg-load compensation.

PRE-REGISTERED SETTINGS (fixed before computing any test statistic; see doc section 9):
  MU = 0.6 (dynamic, wheel 0.6 x ground 1.0); EPS = 0.01 m contact-position tolerance across each dead joint axis;
  base height searched in HB_GRID; faulted-leg foot x-offset searched (the "exists a posture" criterion);
  healthy legs at the default stance (thigh 0.8 / calf -1.5 re-solved to the base height, foot under the hip);
  dead-hip leg: hip angle = passive hanging equilibrium (leg COM under the hip axis), no active lateral foot placement;
  lateral motion requires stepping (wheels cannot roll sideways): to sustain |vy| the stance must be able to put the ZMP
  |vy|/omega ahead of the CoM (LIPM capture offset, omega = sqrt(g/z_com)), i.e. sustain a lateral acceleration omega*|vy|
  pointing against the motion, while every leg with a working hip may place its foot R_Y = 0.15 m towards the motion
  (R_Y = sqrt(2) x hip-angle std 0.27 rad x 0.40 m from the HEALTHY capability-map runs);
  forward motion needs no catching (wheels roll; variant A).  Variant B (secondary): geometric 2-D capture point
  c + (vx, vy)/omega must lie inside the contact polygon.
Usage: python mech_predict.py out.json [--quick]
"""
import json
import math
import os
import sys
import time

import numpy as np

from go2w_model import G, LEGS, Model, Robot, Stance, robust_shifts

MU = float(os.environ.get("MP_MU", "0.6"))          # sensitivity runs override through env; defaults = pre-registered
EPS = float(os.environ.get("MP_EPS", "0.01"))
HIP_MODE = os.environ.get("MP_HIP", "hang")          # hang | zero (dead-hip foot kept at the nominal place)
FIXED = os.environ.get("MP_FIXED", "0") == "1"       # 1: no posture search (default stance, base 0.40)
EXTRA = os.environ.get("MP_EXTRA", "1") in ("1", "only")   # friction and mu_min parts ("only": skip the condition list)
ONLY = [c for c in os.environ.get("MP_CONDS", "").split(",") if c]
HB_GRID = [0.34, 0.40, 0.46]
XG1 = np.round(np.arange(-0.24, 0.2401, 0.02), 3)
XG2 = np.round(np.arange(-0.24, 0.2401, 0.04), 3)
X_DEF = -0.007
R_Y = 0.15
LAM_CAP = 20.0
GVX = [-1, -0.5, 0, 0.5, 1]
GVY = [-1, -0.6, -0.2, 0.2, 0.6, 1]
DIRS8 = [(math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)) for k in range(8)]

rob = Robot()
_ik = {}


def ik(L, xo, hb, alpha=0.0, ysh=0.0):
    key = (L, round(xo, 4), hb, round(alpha, 4), round(ysh, 4))
    if key not in _ik:
        _ik[key] = rob.leg_ik(L, xo, hb, alpha, y_shift=ysh)
    return _ik[key]


_hang = {}


def hang_alpha(L, xo, hb):
    key = (L, xo, hb)
    if key not in _hang:
        q0 = ik(L, xo, hb)
        if q0 is None:
            _hang[key] = None
        else:
            a = rob.hanging_alpha(L, q0, hb)
            q1 = ik(L, xo, hb, round(a, 4))
            _hang[key] = None if q1 is None else round(rob.hanging_alpha(L, q1, hb), 4)   # one fixed-point iteration
    return _hang[key]


def build(dead, xo, hb, ysign=0, hip_mode="hang"):
    """xo: dict leg -> foot x offset for faulted legs. ysign: lateral stepping direction for legs with a working hip."""
    q = {}
    for L in LEGS:
        x = xo.get(L, X_DEF)
        hipdead = (L, "hip") in dead
        alpha = 0.0
        if hipdead and hip_mode == "hang":
            alpha = hang_alpha(L, x, hb)
            if alpha is None:
                return None
        ysh = 0.0 if (hipdead or ysign == 0) else R_Y * ysign
        ql = ik(L, x, hb, alpha, ysh)
        if ql is None:
            return None
        q.update(ql)
    return Stance(rob, q, hb)


def standing_margin(m, st, dead, sh):
    d = m.deficit(st, dead, sh)
    if d > 1e-6:
        return -d
    caps = [m.capacity(st, dead, sh, u, LAM_CAP) for u in DIRS8]
    return min(c if c is not None else 0.0 for c in caps) / G


def search(m, dead, xg, hip_mode="hang", hbs=HB_GRID, fixed=False):
    sh = robust_shifts(dead, m.eps)
    fl = sorted({L for L, k in dead if k != "wheel"})
    best = (-9, None, None)
    if fixed:
        combos = [dict()]; hbs = [0.40]
    else:
        combos = [dict(zip(fl, v)) for v in __import__("itertools").product(xg, repeat=len(fl))]
    for hb in hbs:
        for xo in combos:
            st = build(dead, xo, hb, 0, hip_mode)
            if st is None:
                continue
            d0 = standing_margin(m, st, dead, sh)
            if d0 > best[0] + 1e-9:
                best = (d0, xo, hb)
    return best


def cells(m, dead, xo, hb, hip_mode="hang"):
    sh = robust_shifts(dead, m.eps)
    out = {}
    for sg in (-1, 1):
        st = build(dead, xo, hb, sg, hip_mode)
        st0 = build(dead, xo, hb, 0, hip_mode)
        if st is None:
            st = st0
        om = math.sqrt(G / st.c[2])
        dfc = m.deficit(st, dead, sh)
        lam = m.capacity(st, dead, sh, (0.0, -float(sg)), LAM_CAP) if dfc < 1e-6 else None
        P = np.array([st.p[L][:2] for L in LEGS])
        for vx in GVX:
            for vy in GVY:
                if np.sign(vy) != sg:
                    continue
                areq = om * abs(vy)
                mA = (min(lam / areq, 2.0) if lam is not None else -dfc)
                cp = st.c[:2] + np.array([vx, vy]) / om
                mB = signed_dist(cp, P) if dfc < 1e-6 else -1.0 - dfc
                out[f"{vx:+.1f},{vy:+.1f}"] = {"mA": mA, "mB": mB, "omega": om, "lam": lam, "def": dfc}
    return out


def signed_dist(pt, P):
    """signed distance of pt to the convex hull of points P (positive inside)."""
    from scipy.spatial import ConvexHull
    h = ConvexHull(P)
    d = [-(eq[:2] @ pt + eq[2]) for eq in h.equations]   # equations: n.x + b <= 0 inside, |n| = 1
    return min(d)


def leg_cond(kind_pairs, base):
    """kind_pairs: list of (leg_relation, kind); leg_relation in self/same/diag/side/axle."""
    rel = {"self": [0, 1, 2, 3], "diag": [3, 2, 1, 0], "side": [2, 3, 0, 1], "axle": [1, 0, 3, 2]}
    return frozenset((LEGS[rel[r][base]], k) for r, k in kind_pairs)


CONDS = {
    "hip": [("self", "hip")], "thigh": [("self", "thigh")], "calf": [("self", "calf")], "wheel": [("self", "wheel")],
    "same_wheel+hip": [("self", "hip"), ("self", "wheel")], "same_wheel+thigh": [("self", "thigh"), ("self", "wheel")],
    "same_wheel+calf": [("self", "calf"), ("self", "wheel")],
    "diag_wheel+hip": [("self", "hip"), ("diag", "wheel")], "diag_wheel+thigh": [("self", "thigh"), ("diag", "wheel")],
    "diag_wheel+calf": [("self", "calf"), ("diag", "wheel")],
}
for rel in ("diag", "side", "axle"):
    for k in ("hip", "thigh", "calf", "wheel"):
        CONDS[f"two_{rel}_{k}"] = [("self", k), (rel, k)]


def predict_condition(m, name, quick=False, hip_mode="hang", fixed=False):
    res = {"variants": {}}
    seen = {}
    for base in (0, 2):   # FL, RL computed; FR, RR are their left-right mirror images (cells mirrored in vy)
        dead = leg_cond(CONDS[name], base)
        if dead in seen:
            res["variants"][LEGS[base]] = seen[dead]; continue
        nfl = len({L for L, k in dead if k != "wheel"})
        xg = XG1 if nfl <= 1 else XG2
        if quick:
            xg = xg[::2]
        d0, xo, hb = search(m, set(dead), xg, hip_mode, fixed=fixed)
        r = {"d0": d0, "xo": xo, "hb": hb}
        if xo is not None:
            c = cells(m, set(dead), xo, hb, hip_mode)
            r["cells"] = c
            mA = np.array([v["mA"] for v in c.values()])
            r["M_A"] = float(np.mean(np.clip(mA, -1, 1))); r["F_A"] = float(np.mean(mA >= 1))
            mB = np.array([v["mB"] for v in c.values()])
            r["M_B"] = float(np.mean(np.clip(mB / 0.05, -1, 1))); r["F_B"] = float(np.mean(mB >= 0))
        else:
            r.update({"M_A": -1.0, "F_A": 0.0, "M_B": -1.0, "F_B": 0.0})
        seen[dead] = r
        res["variants"][LEGS[base]] = r
        mr = dict(r)
        if "cells" in r:
            mr["cells"] = {f"{k.split(',')[0]},{-float(k.split(',')[1]):+.1f}": v for k, v in r["cells"].items()}
        mr["mirror_of"] = LEGS[base]
        res["variants"][LEGS[base + 1]] = mr
    for k in ("d0", "M_A", "F_A", "M_B", "F_B"):
        res[k] = float(np.mean([v[k] for v in res["variants"].values()]))
    return res


def mu_min(kind, mus, fixed=False, load_frac=0.8):
    """smallest mu (grid) at which a single dead `kind` leg (averaged over legs: max over legs reported) can carry
    >= load_frac x (M g / 4) robustly while the robot stands."""
    out = {}
    for L in ("FL", "RL"):
        dead = {(L, kind)}
        out[L] = None
        for mu in mus:
            m = Model(rob, mu=mu, eps=EPS)
            sh = robust_shifts(dead, EPS)
            ok = False
            hbs = [0.40] if fixed else HB_GRID
            xs = [X_DEF] if fixed else XG1
            for hb in hbs:
                for x in xs:
                    st = build(dead, {L: x}, hb, 0)
                    if st is None:
                        continue
                    if m.deficit(st, dead, sh) > 1e-6:
                        continue
                    if m.leg_load_max(st, dead, sh, L) >= load_frac * rob.M * G / 4:
                        ok = True; break
                if ok:
                    break
            if ok:
                out[L] = mu; break
    return out


def _pc(mu, name, quick):
    return predict_condition(Model(rob, mu=mu, eps=EPS), name, quick, HIP_MODE, FIXED)


if __name__ == "__main__":
    outp = sys.argv[1]
    quick = "--quick" in sys.argv
    t0 = time.time()
    R = {"settings": {"MU": MU, "EPS": EPS, "HIP_MODE": HIP_MODE, "FIXED": FIXED, "HB_GRID": HB_GRID, "R_Y": R_Y, "X_DEF": X_DEF, "M": rob.M}, "cond": {}, "sens": {}}
    m = Model(rob, mu=MU, eps=EPS)
    # healthy reference
    st = build(set(), {}, 0.40, 0)
    c = cells(m, set(), {}, 0.40)
    mA = np.array([v["mA"] for v in c.values()])
    R["cond"]["healthy"] = {"d0": standing_margin(m, st, set(), [{}]), "cells": c, "M_A": float(np.mean(np.clip(mA, -1, 1))),
                            "F_A": float(np.mean(mA >= 1)), "com": st.c.tolist()}
    print("healthy", R["cond"]["healthy"]["d0"], R["cond"]["healthy"]["M_A"], R["cond"]["healthy"]["F_A"], flush=True)
    from multiprocessing import Pool
    names = [] if os.environ.get("MP_EXTRA") == "only" else (ONLY or list(CONDS))
    with Pool(max(1, min(len(names), 16))) as pool:
        outs = pool.starmap(_pc, [(MU, n, quick) for n in names])
    for name, r in zip(names, outs):
        R["cond"][name] = r
        print(f"{name:20s} d0={r['d0']:+.3f} M_A={r['M_A']:+.3f} F_A={r['F_A']:.2f} M_B={r['M_B']:+.3f} "
              + " ".join(f"{L}:{v['d0']:+.2f}/{v['M_A']:+.2f}@{v['xo']},{v['hb']}" for L, v in r["variants"].items()),
              f"[{time.time() - t0:.0f}s]", flush=True)
    json.dump(R, open(outp, "w"), indent=1)
    if not EXTRA:
        print("done", time.time() - t0); sys.exit()
    # friction: per-mu summary margins for single faults and healthy, and mu_min for leg-load compensation
    for mu in (0.18, 0.06):
        mm = Model(rob, mu=mu, eps=EPS)
        R["sens"][f"mu{mu}"] = {}
        st = build(set(), {}, 0.40, 0); c = cells(mm, set(), {}, 0.40); mA = np.array([v["mA"] for v in c.values()])
        R["sens"][f"mu{mu}"]["healthy_cells"] = c
        R["sens"][f"mu{mu}"]["healthy"] = {"M_A": float(np.mean(np.clip(mA, -1, 1))), "d0": standing_margin(mm, st, set(), [{}])}
        with Pool(4) as pool:
            outs = pool.starmap(_pc, [(mu, n, quick) for n in ("hip", "thigh", "calf", "wheel")])
        for name, r in zip(("hip", "thigh", "calf", "wheel"), outs):
            R["sens"][f"mu{mu}"][name] = {k: r[k] for k in ("d0", "M_A", "F_A")}
        print("mu", mu, {k: (round(v["M_A"], 3), round(v["d0"], 3)) for k, v in R["sens"][f"mu{mu}"].items() if k != "healthy_cells"}, flush=True)
    mus = [round(x, 2) for x in np.arange(0.02, 0.801, 0.02)]
    R["mu_min"] = {}
    with Pool(6) as pool:
        outs = pool.starmap(mu_min, [(k, mus, fx) for k in ("thigh", "calf", "hip") for fx in (False, True)])
    for i, k in enumerate(("thigh", "calf", "hip")):
        R["mu_min"][k] = {"free": outs[2 * i], "nominal": outs[2 * i + 1]}
        print("mu_min", k, R["mu_min"][k], flush=True)
    json.dump(R, open(outp, "w"), indent=1)
    print("done", time.time() - t0)
