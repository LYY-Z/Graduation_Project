"""12-12 P1 batch 1 (§7.54): development-set readout, W cell, dep, strict cont (and up). Same per-robot definitions, classes and
paired bootstrap as d1_metric.py (copied functions). Model lines G1W_<KEY>_<block>; base lines D1W_BBASEX_<block>xa (same robots).
Big classes (G1 (iii), P1-10 validity): none, k1, k2, k3, k4 (class = mean over dev-set combos, each combo once).
Usage (from gram_innov): g1_dev.py <A> <B> [--boot 1000] [--out f]   A, B = model keys (B may be BBASEX)"""
import argparse, json, os, re
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("A"); ap.add_argument("B"); ap.add_argument("--rd", default="results/ca")
ap.add_argument("--boot", type=int, default=1000); ap.add_argument("--out", default=""); ap.add_argument("--which", type=int, default=0)
ap.add_argument("--preA", default="G1W"); ap.add_argument("--preB", default="G1W")   # 12-12: e.g. G1D15000W (diagnostic checkpoints)
a = ap.parse_args(); rng = np.random.default_rng(0)
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
jid = lambda K, b, pre: f"D1W_BBASEX_{b}xa" if K == "BBASEX" else f"{pre}_{K}_{b}"
def load(K, pre):
    out, ck, miss = {}, set(), []
    for b in BL:
        f = os.path.join(a.rd, jid(K, b, pre))
        if not os.path.exists(f + ".json"):
            miss.append(b); continue
        z = np.load(f + ".npz"); m = "dep"; ck.add(json.load(open(f + ".json"))["checkpoint"])
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z:
            up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            s = cls == c; out[(b, c)] = (cont[s], up[s])
    return out, sorted(ck), miss
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
def stats(cells, idx=None, which=0):
    pc = {}
    for (b, c) in cells:
        pc.setdefault(c, []).append(cells[(b, c)][which][idx[(b, c)]] if idx is not None else cells[(b, c)][which])
    pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
    return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}
A, ckA, mA = load(a.A, a.preA); B, ckB, mB = load(a.B, a.preB)
print(f"{a.A} checkpoints {ckA} missing {mA} | {a.B} checkpoints {ckB} missing {mB}")
ks = sorted(set(A) & set(B)); assert all(len(A[k][0]) == len(B[k][0]) for k in ks), "unpaired"
print(f"robots paired: {sum(len(A[k][0]) for k in ks)}")
res = {}
for which, nm in ((0, "cont"), (1, "up")):
    a0, b0 = stats({k: A[k] for k in ks}, None, which), stats({k: B[k] for k in ks}, None, which); bs = []
    for _ in range(a.boot):
        idx = {k: rng.integers(0, len(A[k][0]), len(A[k][0])) for k in ks}
        sa, sb = stats({k: A[k] for k in ks}, idx, which), stats({k: B[k] for k in ks}, idx, which); bs.append({c: sa[c] - sb[c] for c in sa})
    res[nm] = {c: {"a": a0[c], "b": b0[c], "d": a0[c] - b0[c], "lo": float(np.percentile([x[c] for x in bs], 2.5)),
                   "hi": float(np.percentile([x[c] for x in bs], 97.5))} for c in a0}
    print(nm + ": " + " | ".join(f"{c} {r['a']:.3f}-{r['b']:.3f}={r['d']:+.3f} [{r['lo']:+.3f},{r['hi']:+.3f}]" for c, r in res[nm].items()))
res["ck"] = [ckA, ckB]; res["missing"] = [mA, mB]
if a.out:
    json.dump(res, open(a.out, "w"), indent=1)
