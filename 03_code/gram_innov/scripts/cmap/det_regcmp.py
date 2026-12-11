# -*- coding: utf-8 -*-
"""12-11 S7.50 switch-off regression: compare a re-run (patched ca_eval.py, W_DET unset) with the stored result of the same job.
Usage: det_regcmp.py results/ca NEW OLD   -> per npz key: identical / max |diff|; json summary numbers; ca_tch-style upright / driving."""
import json, os, sys

import numpy as np

RD, new, old = sys.argv[1:4]
a, b = np.load(os.path.join(RD, new + ".npz")), np.load(os.path.join(RD, old + ".npz"))
ka, kb = set(a.files), set(b.files)
print("keys only in new:", sorted(ka - kb)[:10], "| only in old:", sorted(kb - ka)[:10])
same = 0; diff = []
for k in sorted(ka & kb):
    x, y = a[k], b[k]
    if x.shape != y.shape:
        diff.append((k, "shape", x.shape, y.shape)); continue
    if x.dtype.kind in "fc":
        eq = np.array_equal(x, y, equal_nan=True)
        md = float(np.nanmax(np.abs(x.astype(float) - y.astype(float)))) if x.size else 0.0
    else:
        eq = np.array_equal(x, y); md = 0.0 if eq else float(np.sum(x != y))
    if eq:
        same += 1
    else:
        diff.append((k, md))
print(f"identical arrays {same} / {len(ka & kb)}; differing: {len(diff)}")
for d in diff[:40]:
    print("  ", d)
ja, jb = json.load(open(os.path.join(RD, new + ".json"))), json.load(open(os.path.join(RD, old + ".json")))
for m in jb["modes"]:
    for k in ("survival_rate", "norm_return_mean", "post_return_mean"):
        print(f"json {m} {k}: new {ja['modes'][m][k]:.6f} old {jb['modes'][m][k]:.6f}")
print("checkpoints:", os.path.basename(ja["checkpoint"]), os.path.basename(jb["checkpoint"]))
m = "full"
for nm, d in (("new", a), ("old", b)):
    up = (d[m + "_surv"] * d[m + "_up998"]) > 0.5
    along = d[m + "_win_prog_5_20"] / np.maximum(d[m + "_win_upfrac"] * 0.02, 1e-6); c = np.linalg.norm(d[m + "_cmd"][:, :2], axis=-1)
    drv = up & ((along >= 0.5 * c) | (c < 0.2)); g = d["fgrp"]
    print(f"{nm}: front-leg upright {np.mean([up[g == L].mean() for L in (0, 1)]):.4f} driving {np.mean([drv[g == L].mean() for L in (0, 1)]):.4f}")
