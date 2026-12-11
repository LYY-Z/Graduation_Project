"""12-11 P0-6: are two ca_eval runs of the same job (same checkpoint, set, seed) identical robot by robot?
Usage: p0_compare.py <results/ca/ID1> <results/ca/ID2>   (without .npz)
Prints, for every array present in both npz files: bitwise equal? max abs difference; share of robots that differ."""
import sys

import numpy as np

a, b = (np.load(p + ".npz") for p in sys.argv[1:3])
ka, kb = set(a.files), set(b.files)
print("only in first:", sorted(ka - kb)[:10], "| only in second:", sorted(kb - ka)[:10])
nbit = 0; rows = []
for k in sorted(ka & kb):
    x, y = a[k], b[k]
    if x.shape != y.shape:
        rows.append((k, "shape", str(x.shape), str(y.shape))); continue
    eq = np.array_equal(x, y, equal_nan=True) if x.dtype.kind == "f" else np.array_equal(x, y)
    nbit += eq
    if not eq:
        d = np.abs(x.astype(float) - y.astype(float))
        rob = (d.reshape(d.shape[0], -1) > 0).any(1).mean() if d.ndim else float(d > 0)
        rows.append((k, f"max|d| {np.nanmax(d):.3g}", f"robots differing {rob:.4f}", ""))
print(f"arrays bitwise identical: {nbit} / {len(ka & kb)}")
for r in rows:
    print("DIFF", *r)
