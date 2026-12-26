#!/usr/bin/env python3
"""cmp_npz.py <old.npz> <new.npz> <old_prefix> <new_prefix>  -- bitwise comparison of the per-robot arrays of one mode (old_prefix_* vs new_prefix_*) plus the mode-independent
arrays (fmask, fgrp, ctx0, geom_*). Prints ONLY counts and key names (identical / differing), never values. For sealed evals: no success rate is computed."""
import sys, numpy as np
a, b, pa, pb = sys.argv[1:5]; za, zb = np.load(a), np.load(b)
ka = sorted(k for k in za.files if k.startswith(pa + "_")); same = diff = 0; bad = []
for k in ka:
    k2 = pb + k[len(pa):]
    if k2 not in zb.files: bad.append(k2 + "(missing)"); diff += 1; continue
    if np.array_equal(za[k], zb[k2], equal_nan=True) if za[k].dtype.kind == "f" else np.array_equal(za[k], zb[k2]): same += 1
    else: diff += 1; bad.append(k2)
ind = [k for k in za.files if not k.startswith("dep_") and k in zb.files and not k.startswith(("deto", "det_", "fa_"))]
isame = sum(1 for k in ind if (np.array_equal(za[k], zb[k], equal_nan=True) if za[k].dtype.kind == "f" else np.array_equal(za[k], zb[k])))
print(f"mode arrays {pa}_* vs {pb}_*: {same} identical, {diff} differ {bad[:12]}; mode-independent arrays: {isame}/{len(ind)} identical {[k for k in ind if not (np.array_equal(za[k], zb[k], equal_nan=True) if za[k].dtype.kind == 'f' else np.array_equal(za[k], zb[k]))][:8]}")
