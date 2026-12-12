"""12-12 branch B readout for p1_jobs.py: (a) gap re-measure and (b) P1-12 mirror-teacher check.
Usage (from gram_innov): p1_gap.py [--rd results/ca] [--base BBASEX] [--boot 2000] [--out results/p0/p1_gap.json]
Per robot (same definitions as d1_metric.py / p0_metric.py): up = surv & up998 & no teval fall; cont = up & W0 pass (thr 0.5).
(a) gap = mean cont(specialist) - mean cont(base) on the specialist's own combo, W cell; paired bootstrap over robots (same job
    line except the model -> same robots). List rule (plan 分支 B 的执行补充 item 3): gap >= 0.15 -> enters the P1-1 list.
    Reported alongside: N cell, mirror combo, and up.
(b) P1-12: specialist, W cell: mirror combo - own combo (mirrored states); bootstrap over robots of each side separately.
    Rule (P0-2 ②): |diff| <= 0.03 passes; otherwise re-evaluate with another eval seed and 4000 robots."""
import argparse
import json
import os

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--rd", default="results/ca"); ap.add_argument("--base", default="BBASEX"); ap.add_argument("--boot", type=int, default=2000)
ap.add_argument("--out", default="results/p0/p1_gap.json")
a = ap.parse_args()
rng = np.random.default_rng(0)
CASES = ["bFL", "aFL", "g", "m", "f"]


def mkey(z, m="dep"):
    for c in (m, m.replace(":", "_")):
        if c + "_surv" in z:
            return c
    raise KeyError(m)


def per_robot(jid):
    f = os.path.join(a.rd, jid)
    if not os.path.exists(f + ".json"):
        return None
    z = np.load(f + ".npz"); m = mkey(z); ck = json.load(open(f + ".json"))["checkpoint"]
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0])
    al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
    return {"cont": cont, "up": up, "grp": np.asarray(z["fgrp"]), "ck": ck}


def paired(x, y):
    d = x.mean() - y.mean(); n = len(x)
    bs = [(x[i].mean() - y[i].mean()) for i in (rng.integers(0, n, n) for _ in range(a.boot))]
    return {"a": float(x.mean()), "b": float(y.mean()), "d": float(d), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)), "n": n}


def unpaired(x, y):
    bs = [x[rng.integers(0, len(x), len(x))].mean() - y[rng.integers(0, len(y), len(y))].mean() for _ in range(a.boot)]
    return {"a": float(x.mean()), "b": float(y.mean()), "d": float(x.mean() - y.mean()), "lo": float(np.percentile(bs, 2.5)),
            "hi": float(np.percentile(bs, 97.5)), "n": [len(x), len(y)]}


out = {}
for k in CASES:
    r = {}
    for cond in ("W", "N"):
        S, B = per_robot(f"P1G{cond}_{k}_P1S{k}"), per_robot(f"P1G{cond}_{k}_{a.base}")
        if S is None or B is None:
            r[cond] = "missing"; continue
        assert len(S["cont"]) == len(B["cont"]) and (S["grp"] == B["grp"]).all(), "unpaired"
        r[cond] = {"ck": [S["ck"], B["ck"]]}
        for side, g in (("own", 0), ("mirror", 1)):
            s = S["grp"] == g
            for met in ("cont", "up"):
                r[cond][f"gap_{side}_{met}"] = paired(S[met][s], B[met][s])
        for met in ("cont", "up"):
            r[cond][f"p112_spec_{met}"] = unpaired(S[met][S["grp"] == 1], S[met][S["grp"] == 0])
            r[cond][f"p112_base_{met}"] = unpaired(B[met][B["grp"] == 1], B[met][B["grp"] == 0])
    out[k] = r
    if isinstance(r.get("W"), dict):
        w = r["W"]; g = w["gap_own_cont"]; p = w["p112_spec_cont"]
        print(f"{k:4s} W own: spec {g['a']:.3f} base {g['b']:.3f} gap {g['d']:+.3f} [{g['lo']:+.3f}, {g['hi']:+.3f}] -> "
              f"{'LIST' if g['d'] >= 0.15 else 'not listed'} | mirror gap {w['gap_mirror_cont']['d']:+.3f} | "
              f"P1-12 spec mirror-own {p['d']:+.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] -> {'pass' if abs(p['d']) <= 0.03 else 'RE-EVAL 4000'} "
              f"(base mirror-own {w['p112_base_cont']['d']:+.3f})")
    if isinstance(r.get("N"), dict):
        g = r["N"]["gap_own_cont"]; print(f"{k:4s} N own gap {g['d']:+.3f} [{g['lo']:+.3f}, {g['hi']:+.3f}] (report only)")
os.makedirs(os.path.dirname(a.out), exist_ok=True)
json.dump(out, open(a.out, "w"), indent=1)
