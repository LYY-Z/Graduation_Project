"""12-12 P1 batch 1 (§7.54): models on the 10 teacher combinations (5 lines 'combo;mirror' x 1000 robots, W cell, dep; P1TW_<k>_<KEY>,
base = P1GW_<k>_BBASEX of §7.53.12 -> same robots). Metric as p1_gap.py (strict cont = up & driving on; up also reported).
Usage (from gram_innov): p1tc.py <KEY_A> <KEY_B> [--boot 2000] [--out f]   -> per combo A, B, A - B and the mean over the 10 combos
(each combo weighted equally); 95 % interval of the mean difference by paired bootstrap over robots within each combo.
Also checks every log has the mirror-pair line with max abs diff jpos 0.0 and z 0.0."""
import argparse, json, os, re
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("A"); ap.add_argument("B"); ap.add_argument("--boot", type=int, default=2000)
ap.add_argument("--rd", default="results/ca"); ap.add_argument("--out", default=""); a = ap.parse_args()
rng = np.random.default_rng(0)
CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
jid = lambda k, K: f"P1GW_{k}_BBASEX" if K == "BBASEX" else f"P1TW_{k}_{K}"
def load(j):
    f = os.path.join(a.rd, j)
    if not os.path.exists(f + ".json"):
        return None
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    lg = open(f"logs_console/ca/{j}.log", errors="replace").read()
    mp = re.search(r"mirror pair check dep: pairs (\d+) K 1 \| max abs diff (.*)", lg)
    return {"cont": up & ((cm < 0.2) | (al >= 0.5 * cm)), "up": up, "grp": np.asarray(z["fgrp"]),
            "ck": json.load(open(f + ".json"))["checkpoint"], "mp": mp.group(0)[:160] if mp else None}
res = {"A": a.A, "B": a.B, "combos": []}; dA, dB = {"cont": [], "up": []}, {"cont": [], "up": []}
for k, c, mc in CASES:
    X, Y = load(jid(k, a.A)), load(jid(k, a.B))
    if X is None or Y is None:
        print("missing", k); res["missing"] = True; continue
    assert (X["grp"] == Y["grp"]).all()
    for g, name in ((0, c), (1, mc)):
        s = X["grp"] == g; e = {"combo": name, "teacher": k, "side": "own" if g == 0 else "mirror", "ck": [X["ck"], Y["ck"]], "mirror_line": [X["mp"], Y["mp"]]}
        for met in ("cont", "up"):
            e[met] = [float(X[met][s].mean()), float(Y[met][s].mean()), float(X[met][s].mean() - Y[met][s].mean())]
            dA[met].append(X[met][s]); dB[met].append(Y[met][s])
        res["combos"].append(e)
        print(f"{name:10s} ({k:3s} {e['side']:6s}) cont {a.A} {e['cont'][0]:.3f} {a.B} {e['cont'][1]:.3f} diff {e['cont'][2]:+.3f} | up diff {e['up'][2]:+.3f}")
for met in ("cont", "up"):
    if len(dA[met]) == 10:
        m = float(np.mean([x.mean() - y.mean() for x, y in zip(dA[met], dB[met])]))
        bs = []
        for _ in range(a.boot):
            t = 0.0
            for x, y in zip(dA[met], dB[met]):
                i = rng.integers(0, len(x), len(x)); t += x[i].mean() - y[i].mean()
            bs.append(t / 10)
        res[f"mean_{met}"] = {"A": float(np.mean([x.mean() for x in dA[met]])), "B": float(np.mean([y.mean() for y in dB[met]])), "d": m,
                              "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5))}
        r = res[f"mean_{met}"]; print(f"MEAN over 10 combos {met}: {a.A} {r['A']:.3f} {a.B} {r['B']:.3f} diff {r['d']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]")
bad = [e["combo"] for e in res["combos"] for l in e["mirror_line"] if not l or "'jpos': 0.0," not in l or "'z': 0.0," not in l]
print("mirror-pair lines ok" if not bad else f"MIRROR LINE PROBLEM {bad}")
if a.out:
    json.dump(res, open(a.out, "w"), indent=1)
