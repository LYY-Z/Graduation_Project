"""12-12 §7.57 specialist learning curves (coordinator; eval-only, lowest priority). For each of the 5 new specialists (P1-1 teachers,
bbasex 14497 + 1500, GRAM_SAVE_EVERY 500): the saved checkpoints model_14500 (+3 its), model_15000 (+503), model_15500 (+1003) - the
asked +100 / +200 / +300 do not exist (only every 500 its was saved) - on its own combination and its mirror only, with the existing
teacher-combination job line P1GW_<k>_<KEY> (W cell, dep, mirror-pair robots), only the id and --checkpoint changed:
P1SCW<it>_<k>_<KEY>. Base (it 0) = P1GW_<k>_BBASEX (model_14497), final = P1GW_<k>_<KEY> (model_15996). Metric = strict cont (rob() of
p1_a3d_read.py). Fraction of the final gain = (cont_ck - base) / (final - base), own, mirror, and on the mean of the two.
Usage (from gram_innov): p1_spec_curve.py jobs > lines | p1_spec_curve.py read [--out results/p0/p1_spec_curve.json]"""
import json, os, re, sys
import numpy as np
SP = [("bFL", "P1SbFL"), ("aFL", "P1SaFL"), ("g", "P1Sg"), ("m", "P1Sm"), ("f", "P1Sf")]
CK = [14500, 15000, 15500]
if sys.argv[1] == "jobs":
    L = {l.split("|")[0]: l.rstrip("\n") for l in open("scripts/cmap/ca_jobs_d1c.txt")}
    for k, K in SP:
        p = L[f"P1GW_{k}_{K}"].split("|"); assert "--checkpoint model_15996.pt" in p[5]
        for c in CK:
            q = list(p); q[0] = f"P1SCW{c}_{k}_{K}"; q[5] = p[5].replace("model_15996.pt", f"model_{c}.pt"); print("|".join(q))
    sys.exit()
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("def tc(")[0])   # rob()
sys.argv = sys.argv_
def own_mir(f, ck):
    if not os.path.exists(f"results/ca/{f}.json"): return None
    assert f"model_{ck}.pt" in json.load(open(f"results/ca/{f}.json"))["checkpoint"], f
    cont, g = rob(f"results/ca/{f}"); return float(cont[g == 0].mean()), float(cont[g == 1].mean())
out = {}
for k, K in SP:
    b, fi = own_mir(f"P1GW_{k}_BBASEX", 14497), own_mir(f"P1GW_{k}_{K}", 15996)
    e = {"base": b, "final": fi, "ck": {}}
    for c in CK:
        v = own_mir(f"P1SCW{c}_{k}_{K}", c)
        if v and b and fi:
            fr = [(v[i] - b[i]) / (fi[i] - b[i]) if fi[i] != b[i] else float("nan") for i in (0, 1)]
            mb, mf, mv = np.mean(b), np.mean(fi), np.mean(v)
            e["ck"][c] = dict(its=c - 14497, own=v[0], mirror=v[1], frac_own=fr[0], frac_mirror=fr[1], frac_mean=float((mv - mb) / (mf - mb)))
    out[K] = e
    print(f"{K:7s} base own/mir {b[0]:.3f}/{b[1]:.3f} | " + " | ".join(
        f"+{d['its']} {d['own']:.3f}/{d['mirror']:.3f} frac {d['frac_mean']:.2f}" for d in e["ck"].values()) +
        f" | final(+1499) {fi[0]:.3f}/{fi[1]:.3f}" + ("" if len(e["ck"]) == len(CK) else f"  [{len(CK) - len(e['ck'])} checkpoints not evaluated yet]"))
if len(sys.argv) > 3 and sys.argv[2] == "--out":
    json.dump(out, open(sys.argv[3], "w"), indent=1)
