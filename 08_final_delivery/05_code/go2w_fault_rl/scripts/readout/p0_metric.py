"""12-11 P0: metrics of master_plan_v3 §6.1 from ca_eval W_P0=1 outputs (from gram_innov).
Usage: p0_metric.py <jobs_file> <id_prefix> <mode> [--out results/p0/<name>.json] [--thr 0.5]
Per robot (strict = no contact of base/hip/thigh/head ever, read from W_TERMBASE's tevalfall; lax = only base contact ends
the episode; both from the same run):
  upright      = survived & upright at 19.96 s (up998, same as ca_mid.py) [& no strict contact for 'strict']
  window pass  = mean |c_xy| over the window < 0.2, or mean (v_xy . c_xy/|c_xy|) >= thr * mean |c_xy|; means divide by the full
                 window length. Main window W0 = fault + 1 s to episode end (eval has no command resample, §7.51).
  continue     = upright & W0 pass.   Also: 'cont2' = upright & W1 (fault + 1-5 s) & W0 pass (reported only).
Per class: mean over its robots. Big classes: none (no-fault robots), k1..k4 = mean over the classes with that k.
Threshold curve thr = 0.3 .. 0.8 for the main metric. Old metric (ca_mid.py 'walking') for reference."""
import argparse
import json
import os
import re

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("jobs"); ap.add_argument("prefix"); ap.add_argument("mode")
ap.add_argument("--out", default=""); ap.add_argument("--thr", type=float, default=0.5)
ap.add_argument("--rd", default="results/ca")
a = ap.parse_args()
lines = [l.rstrip("\n").split("|") for l in open(a.jobs) if l.startswith(a.prefix + "_")]
lines = [p for p in lines if re.fullmatch(re.escape(a.prefix) + r"_\d+", p[0])]
rows = {"cls": [], "strict_up": [], "lax_up": [], "w1": [], "w0c": [], "w0a": [], "old_cond": [], "surv": []}
ckpts = set()
for p in sorted(lines, key=lambda p: int(p[0].rsplit("_", 1)[1])):
    f = os.path.join(a.rd, p[0])
    z = np.load(f + ".npz"); j = json.load(open(f + ".json"))
    ckpts.add(j["checkpoint"])
    groups = re.search(r"W_DMASK=grp:(\S*)", p[4]).group(1).split(";")
    m = a.mode
    fg = z["fgrp"]
    cls = np.array([groups[g] if groups[g] else "none" for g in fg])
    surv = z[m + "_surv"] > 0.5
    up = z[m + "_up998"] > 0.5
    lax = surv & up
    strict = lax & (z[m + "_tb_tevalfall"] < 0) if (m + "_tb_tevalfall") in z else lax
    wins = {}
    for w in ("w0", "w1"):
        ab = z[f"p0_{w}_ab"]; L = float(ab[1] - ab[0])
        wins[w] = (z[f"{m}_p0_{w}_along"] / L, z[f"{m}_p0_{w}_cmd"] / L)
    # old ca_mid.py definition (reference)
    upf = z[m + "_win_upfrac"]; along_old = z[m + "_win_prog_5_20"] / np.maximum(upf * 0.02, 1e-9)
    c_old = np.linalg.norm(z[m + "_cmd_orig"][:, :2], axis=-1)
    old = (along_old >= 0.5 * c_old) | (c_old < 0.2)
    rows["cls"].append(cls); rows["strict_up"].append(strict); rows["lax_up"].append(lax); rows["surv"].append(surv)
    rows["w0a"].append(wins["w0"][0]); rows["w0c"].append(wins["w0"][1])
    rows["w1"].append((wins["w1"][1] < 0.2) | (wins["w1"][0] >= a.thr * wins["w1"][1])); rows["old_cond"].append(old)
R = {k: np.concatenate(v) for k, v in rows.items() if v}


def wpass(thr):
    return (R["w0c"] < 0.2) | (R["w0a"] >= thr * R["w0c"])


def per_class(x):
    out = {}
    for c in np.unique(R["cls"]):
        s = R["cls"] == c
        out[c] = float(x[s].mean())
    return out


def big(pc):
    b = {"none": pc.get("none")}
    for k in range(1, 5):
        v = [val for c, val in pc.items() if c != "none" and len(c.split("+")) == k]
        b[f"k{k}"] = float(np.mean(v)) if v else None
        b[f"n_k{k}"] = len(v)
    return b


res = {"jobs": a.jobs, "prefix": a.prefix, "mode": a.mode, "checkpoints": sorted(ckpts), "n_robots": int(len(R["cls"])),
       "robots_per_class": {c: int((R["cls"] == c).sum()) for c in np.unique(R["cls"])}}
W = wpass(a.thr)
metrics = {"cont_strict": R["strict_up"] & W, "cont_lax": R["lax_up"] & W, "up_strict": R["strict_up"], "up_lax": R["lax_up"],
           "cont2_strict": R["strict_up"] & W & R["w1"], "old_walk_strict": R["strict_up"] & R["old_cond"], "old_walk_lax": R["lax_up"] & R["old_cond"]}
res["per_class"] = {k: per_class(v.astype(float)) for k, v in metrics.items()}
res["big"] = {k: big(v) for k, v in res["per_class"].items()}
res["thr_curve_strict"] = {f"{t:.1f}": big(per_class((R["strict_up"] & wpass(t)).astype(float))) for t in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8)}
res["cmd_mean_w0"] = float(R["w0c"].mean())
print(json.dumps({"prefix": a.prefix, "mode": a.mode, "checkpoints": res["checkpoints"], "n": res["n_robots"],
                  "big": {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in res["big"].items()}}, indent=1))
if a.out:
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)
