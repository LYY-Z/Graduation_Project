"""12-13 coordinator (no GPU): dev-set tiers for planning the overnight scale experiment. Existing evals only; W cell, dep, strict cont
(same robot-level metric as p1_a3d_read / p1_reach_nb). Mirror = left-right map used everywhere (4 * (a // 4) + {0:1,1:0,2:3,3:2}[a % 4]).
a) every mirror class with 1 or 2 dead motors (universe = all subsets of the 16 actuators): representative combo, robots on the dev set,
   BBASEX, control mean (P1C1-4), PLAIN-CONT (BPLC), G1b student mean (P1G03S2-4); coverage = classes in the universe vs on the dev set.
   A class's score pools all its robots on the dev set (both orientations and every block that holds it).
b) k1 / k2 classes with control mean <= 0.70 / 0.80 / 0.85: count and the plain mean over those classes of each model's score.
c) failure share over the whole dev set by number of dead motors (k1-k4): failed robots = n * (1 - cont) summed per class, share of
   the k1-k4 total; once with BPLC, once with the control mean (no-fault failures listed separately).
d) S3 specialists already trained (6+9+14, 0+1+4, 6+14+15): own-combo eval S3W_<c>_S3C<c> vs S3W_<c>_BBASEX (own + mirror, 1000 robots each).
Usage (from gram_innov): p1_tier_read.py [--out results/p0/p1_tier.json]"""
import itertools, json, os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
canon = lambda c: c if c == "none" else min(c, mir(c), key=lambda s: [int(x) for x in s.split("+")])
CTRL = ["P1C1", "P1C2", "P1C3", "P1C4"]; METH = ["P1G03S2", "P1G03S3", "P1G03S4"]
MODELS = ["BBASEX", "BPLC"] + CTRL + METH


def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


def load(K):
    pc = {}
    for b in BL:
        f = "results/ca/" + (f"D1W_BBASEX_{b}xa" if K == "BBASEX" else f"G1W_{K}_{b}")
        ck = json.load(open(f + ".json"))["checkpoint"]
        assert ck.endswith("model_14497.pt" if K == "BBASEX" else "model_15996.pt"), (f, ck)
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cont, g = rob(f)
        cls = np.array([canon(groups[x]) if groups[x] else "none" for x in g])
        for c in np.unique(cls): pc.setdefault(c, []).append(cont[cls == c])
    return {c: np.concatenate(v) for c, v in pc.items()}


R = {K: load(K) for K in MODELS}
ns = {c: len(v) for c, v in R["BBASEX"].items()}
for K in MODELS: assert {c: len(v) for c, v in R[K].items()} == ns, K
S = {c: dict(n=ns[c], k=0 if c == "none" else len(c.split("+")), BBASEX=float(R["BBASEX"][c].mean()), BPLC=float(R["BPLC"][c].mean()),
             ctrl=float(np.mean([R[K][c].mean() for K in CTRL])), g1b=float(np.mean([R[K][c].mean() for K in METH]))) for c in ns}
out = {}
for k in (1, 2):
    uni = {canon("+".join(map(str, s))) for s in itertools.combinations(range(16), k)}
    dev = sorted((c for c in S if S[c]["k"] == k), key=lambda c: S[c]["ctrl"])
    out[f"k{k}"] = dict(universe_classes=len(uni), dev_classes=len(dev), missing=sorted(uni - set(dev)), classes={c: S[c] for c in dev})
    print(f"== k{k}: mirror classes in universe {len(uni)}, on dev set {len(dev)}; missing {len(uni - set(dev))}")
    print("  class (rep) | n | BBASEX | ctrl mean | BPLC | G1b mean   (sorted by ctrl mean)")
    for c in dev:
        s = S[c]; print(f"  {c:7s} {mir(c):7s} | {s['n']:4d} | {s['BBASEX']:.3f} | {s['ctrl']:.3f} | {s['BPLC']:.3f} | {s['g1b']:.3f}")
    out[f"k{k}"]["thresholds"] = {}
    for th in (0.70, 0.80, 0.85):
        sel = [c for c in dev if S[c]["ctrl"] <= th]
        r = dict(count=len(sel), robots=int(sum(S[c]["n"] for c in sel)),
                 **{m: (float(np.mean([S[c][m] for c in sel])) if sel else None) for m in ("BBASEX", "ctrl", "BPLC", "g1b")})
        out[f"k{k}"]["thresholds"][th] = r
        print(f"  ctrl <= {th:.2f}: {r['count']} classes ({r['robots']} robots); mean BBASEX {r['BBASEX']}, ctrl {r['ctrl']}, BPLC {r['BPLC']}, G1b {r['g1b']}")
fs = {}
for m in ("BPLC", "ctrl"):
    fail = {k: sum(S[c]["n"] * (1 - S[c][m]) for c in S if S[c]["k"] == k) for k in range(5)}
    tot = sum(fail[k] for k in range(1, 5))
    fs[m] = dict(failed={k: float(v) for k, v in fail.items()}, share_k1_4={k: float(fail[k] / tot) for k in range(1, 5)},
                 robots={k: int(sum(S[c]["n"] for c in S if S[c]["k"] == k)) for k in range(5)})
    print(f"== failure share ({m}): " + " ".join(f"k{k} {fs[m]['share_k1_4'][k]:.3f} ({fail[k]:.0f} of {fs[m]['robots'][k]})" for k in range(1, 5))
          + f" | none failed {fail[0]:.0f} of {fs[m]['robots'][0]}")
out["failure_share"] = fs
d = {}
for c in ("6+9+14", "0+1+4", "6+14+15"):
    p = c.replace("+", "p"); a, b = f"results/ca/S3W_{p}_S3C{p}", f"results/ca/S3W_{p}_BBASEX"
    if not (os.path.exists(a + ".json") and os.path.exists(b + ".json")):
        d[c] = "not evaluated"; print(f"== S3 {c}: not evaluated"); continue
    assert json.load(open(a + ".json"))["checkpoint"].endswith("model_15996.pt") and json.load(open(b + ".json"))["checkpoint"].endswith("model_14497.pt")
    (ca, ga), (cb, gb) = rob(a), rob(b)
    r = {o: dict(spec=float(ca[ga == i].mean()), base=float(cb[gb == i].mean()), n=int((ga == i).sum())) for i, o in enumerate(("own", "mirror"))}
    r["merged"] = dict(spec=float(ca.mean()), base=float(cb.mean()), diff=float(ca.mean() - cb.mean()))
    d[c] = r
    print(f"== S3 {c}: own spec {r['own']['spec']:.3f} base {r['own']['base']:.3f} | mirror spec {r['mirror']['spec']:.3f} base {r['mirror']['base']:.3f}"
          f" | merged spec - BBASEX {r['merged']['diff']:+.3f}")
out["s3"] = d
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
