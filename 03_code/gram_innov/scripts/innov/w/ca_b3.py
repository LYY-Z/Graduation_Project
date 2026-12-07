"""12-07 B3 (gate): paired gram / zero / gram2 rollouts, K1 s1, results/ca/B3_*.npz.
Question: would a per-robot switch between the adaptive mode (gram) and the robust mode (zero) be worth building?
Rule (fixed before the run): if the paired per-robot oracle gain over the best single mode is < 0.05 (survival), the gate is dropped
as a main line. The gram-vs-gram2 oracle gain (same mode run twice; GPU physics noise) is the noise floor of the per-robot oracle.
Signals for a real gate (measured in the window [onset, onset+1 s) under gram): alpha, tracking error, |roll rate|, |pitch rate|,
tilt, torque saturation, value estimate, |a(gram)-a(zero)|. AUC for predicting 'zero survives, gram falls' among robots alive at window end.
Usage: python ca_b3.py results/ca > b3.md"""
import glob
import os
import sys

import numpy as np


def auc(score, y):
    y = y.astype(bool)
    if y.sum() == 0 or (~y).sum() == 0:
        return np.nan
    r = np.argsort(np.argsort(score)) + 1.0
    return (r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


RD = sys.argv[1]
SIG = ["alpha", "terr", "wx", "wy", "tilt", "sat", "val", "adiff"]
rows, pool = [], {"g": [], "z": [], "g2": [], "y": [], "sig": {s: [] for s in SIG}}
nom = None
for p in sorted(glob.glob(os.path.join(RD, "B3_*.npz"))):
    tag = os.path.basename(p)[3:-4]; d = np.load(p)
    g, z, g2 = (d[m + "_surv"].astype(float) for m in ("gram", "zero", "gram2"))
    trk = {m: d[m + "_sum_trk_orig"].astype(float).mean() / (20 * 1.5) for m in ("gram", "zero")}
    if tag == "nominal":
        nom = trk
    best = max(g.mean(), z.mean())
    orc = np.maximum(g, z).mean(); orc_n = np.maximum(g, g2).mean() - g.mean()
    alive = d["gram_win2_cnt"] >= 49 if "gram_win2_cnt" in d.files else np.ones_like(g, bool)
    y = (z > g)
    a = {s: auc((-1 if s in ("alpha", "val") else 1) * d["gram_win2_" + s].astype(float)[alive], y[alive]) if "gram_win2_" + s in d.files else np.nan for s in SIG}
    rows.append((tag, len(g), g.mean(), z.mean(), g2.mean(), orc - best, orc_n, (g != g2).mean(), y.mean(), (g > z).mean(), trk, a))
    if tag != "nominal":
        pool["g"].append(g); pool["z"].append(z); pool["g2"].append(g2); pool["y"].append(y[alive])
        for s in SIG:
            if "gram_win2_" + s in d.files:
                pool["sig"][s].append((-1 if s in ("alpha", "val") else 1) * d["gram_win2_" + s].astype(float)[alive])
print("# B3 paired gram / zero (K1 s1, one training seed; n = robots per condition)\n")
print("| condition | n | gram | zero | gram re-run | oracle - best single | noise floor (gram vs re-run oracle gain) | robots whose outcome flips between the two gram runs | zero survives & gram falls | gram survives & zero falls | " + " | ".join("AUC " + s for s in SIG) + " |")
print("|---|" + "---|" * (9 + len(SIG)))
for r in rows:
    print(f"| {r[0]} | {r[1]} | {r[2]:.3f} | {r[3]:.3f} | {r[4]:.3f} | {r[5]:.3f} | {r[6]:.3f} | {r[7]:.3f} | {r[8]:.3f} | {r[9]:.3f} | " + " | ".join(f"{r[11][s]:.2f}" for s in SIG) + " |")
if pool["g"]:
    G = np.concatenate(pool["g"]); Z = np.concatenate(pool["z"]); G2 = np.concatenate(pool["g2"])
    per_cond_best = np.mean([max(r[2], r[3]) for r in rows if r[0] != "nominal"])
    print(f"\npooled over {len(pool['g'])} disturbed conditions: gram {G.mean():.3f}, zero {Z.mean():.3f}, best single mode overall {max(G.mean(), Z.mean()):.3f}, "
          f"best mode per condition {per_cond_best:.3f}, per-robot oracle {np.maximum(G, Z).mean():.3f}; oracle gain vs best single {np.maximum(G, Z).mean() - max(G.mean(), Z.mean()):.3f}, "
          f"vs per-condition best {np.maximum(G, Z).mean() - per_cond_best:.3f}; noise floor (gram vs gram re-run) {np.maximum(G, G2).mean() - G.mean():.3f}")
    Y = np.concatenate(pool["y"])
    print("pooled AUC (predict 'zero survives & gram falls' from the 1 s window): " + ", ".join(f"{s} {auc(np.concatenate(pool['sig'][s]), Y):.2f}" for s in SIG if pool["sig"][s]))
if nom:
    ood = {m: np.mean([r[2] if m == "gram" else r[3] for r in rows if r[0] != "nominal"]) for m in ("gram", "zero")}
    print(f"\nnominal tracking (0-1) vs mean OOD survival: gram {nom['gram']:.3f} / {ood['gram']:.3f}; zero {nom['zero']:.3f} / {ood['zero']:.3f}")
