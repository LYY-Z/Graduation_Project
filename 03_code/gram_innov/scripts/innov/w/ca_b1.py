"""12-07 B1 (turning), reduced: results/ca/B1_*.npz (K1 s1 unless *_s2).
(i)  B1_traincmd: commanded yaw rate |wz| under the training command generator (heading +-pi, resample 10 s, 2 % standing).
(ii) z vs teacher z by yaw rate: cosine and relative error of the deploy latent alpha*z_base and of z_base vs the teacher latent.
(iii) alpha by yaw rate.  (iv) zero mode and teacher mode on the (vx, wz) grid.  B1_po: teacher latent copied in one dimension at a time.
Usage: python ca_b1.py results/ca > b1.md"""
import os
import sys

import numpy as np

RD = sys.argv[1]


def L(f):
    p = os.path.join(RD, f + ".npz")
    return np.load(p) if os.path.exists(p) else None


d = L("B1_traincmd")
if d is not None:
    st = d["ts_steps"]; c = d["gram_ts_cmd"].astype(float); up = d["gram_ts_up"].astype(float)[..., 0] > 0
    wz = np.abs(c[..., 2])[up]
    print("## (i) training command distribution (training generator, measured in the env)\n")
    edges = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.01]
    h = np.histogram(np.clip(wz, 0, 1.0), bins=edges)[0] / len(wz)
    print("| abs(wz) cmd | " + " | ".join(f"{edges[i]}-{edges[i+1]}" for i in range(len(edges) - 1)) + " |")
    print("|---|" + "---|" * (len(edges) - 1))
    print("| share of time | " + " | ".join(f"{x:.3f}" for x in h) + " |")
    print(f"\nshare of time with |wz| >= 0.9 (clip at 1.0): {(wz >= 0.9).mean():.3f}; |wz| = 1.0 exactly (saturated heading error): {(wz >= 0.999).mean():.3f}; mean |wz| {wz.mean():.3f}; samples {len(wz)}")
    for m in ("gram", "full"):
        print(f"{m}: survival {d[m + '_surv'].mean():.3f}, tracking {d[m + '_sum_trk_orig'].mean() / 30:.3f}")
for f in ("B1_grid", "B1_grid_s2"):
    d = L(f)
    if d is None:
        continue
    cells = d["cells"]; ce = d["cell"]; st = d["ts_steps"]
    print(f"\n## {f}: (vx, wz) grid, n per cell = {np.bincount(ce).min()}\n")
    print("| vx, wz | surv gram | zero | teacher | alpha=1 | track gram | zero | teacher | alpha=1 | mean alpha (gram) | cos(z_base, z_teacher) | cos(alpha z, z_teacher) | rel. err alpha z | rel. err z_base | norm alpha z / norm z_teacher |")
    print("|---|" + "---|" * 14)
    for i, cc in enumerate(cells):
        s = ce == i
        sv = [d[m + "_surv"][s].mean() for m in ("gram", "zero", "full", "a1")]
        tr = [d[m + "_sum_trk_orig"][s].mean() / 30 for m in ("gram", "zero", "full", "a1")]
        al = d["gram_ts_alpha"].astype(float)[s]; zb = d["gram_ts_zb"].astype(float)[s]; zt = d["gram_ts_zt"].astype(float)[s]
        up = d["gram_ts_up"].astype(float)[s][..., 0] > 0; late = (st >= 100)[None, :] & up
        al_, zb_, zt_ = al[..., 0][late] if al.ndim == 3 else al[late], zb[late], zt[late]
        za = al_[:, None] * zb_
        cs = lambda a, b: ((a * b).sum(-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1) + 1e-9)).mean()   # noqa: E731
        re = lambda a, b: (np.linalg.norm(a - b, axis=-1) / (np.linalg.norm(b, axis=-1) + 1e-9)).mean()   # noqa: E731
        print(f"| {cc[0]:g}, {cc[2]:g} | " + " | ".join(f"{x:.2f}" for x in sv) + " | " + " | ".join(f"{x:.2f}" for x in tr) +
              f" | {al_.mean():.2f} | {cs(zb_, zt_):.2f} | {cs(za, zt_):.2f} | {re(za, zt_):.2f} | {re(zb_, zt_):.2f} | {(np.linalg.norm(za, axis=-1) / (np.linalg.norm(zt_, axis=-1) + 1e-9)).mean():.2f} |")
d = L("B1_po")
if d is not None:
    ce = d["cell"]; cells = d["cells"]
    ms = ["gram", "full"] + [f"po_{i}" for i in range(8)]
    print("\n## B1_po: survival with the teacher latent copied in one dimension (rest from gram)\n")
    print("| vx, wz | " + " | ".join(ms) + " |")
    print("|---|" + "---|" * len(ms))
    for i, cc in enumerate(cells):
        s = ce == i
        print(f"| {cc[0]:g}, {cc[2]:g} | " + " | ".join(f"{d[m + '_surv'][s].mean():.2f}" for m in ms) + " |")
