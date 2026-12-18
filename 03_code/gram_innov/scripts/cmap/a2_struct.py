"""12-15 PART A2 (coordinator, motivation): breakdown of (shared - plain) over the dev classes by fault structure, read-only.
Class value = success (p1_a3d_read.rob: dep mode, upright to the end, tracking), pooled over blocks, as p1_a3d_read.dev().
Models: plain R18PHC5000 / R18PHC9999, shared R18LSC5000 / R18LSC10000; noise reference = shared seed 2 minus seed 1 at the
same read point (R18LSCS25000 - R18LSC5000; R18LSCS210000 - R18LSC10000 if its 9 blocks exist).
Index map: motor a -> leg a % 4 (0 FL, 1 FR, 2 RL, 3 RR), type a // 4 (0 hip, 1 thigh, 2 calf, 3 wheel); left-right mirror leg [1,0,3,2].
Also: mirror-pair asymmetry |s(c) - s(M c)| over dev classes whose mirror partner is also in the dev set (different robots, so it
contains sampling noise; expected |diff| from binomial noise alone is printed next to it), and the teacher-combination
MIRPAIR lines P1TW_<x>_<K> (robot i + 1000 = mirror of robot i: mirrored start state and command).
Usage (from gram_innov): python scripts/cmap/a2_struct.py [--out results/p0/a2_struct.json]"""
import json, os, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
LM = [1, 0, 3, 2]; TN = ["hip", "thigh", "calf", "wheel"]; LN = ["FL", "FR", "RL", "RR"]


def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


def cls_scores(K):
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"):
            return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); ok, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl):
            pc.setdefault(c, []).append(ok[cl == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}


def key(c):
    return () if c == "none" else tuple(sorted(int(x) for x in c.split("+")))


def mir(t):
    return tuple(sorted((a // 4) * 4 + LM[a % 4] for a in t))


def feats(t):
    k = len(t); legs = {a % 4 for a in t}; types = {a // 4 for a in t}
    fr = "front only" if legs <= {0, 1} else "rear only" if legs <= {2, 3} else "front+rear"
    lr = "left only" if legs <= {0, 2} else "right only" if legs <= {1, 3} else "left+right"
    if k == 1:
        jt = TN[t[0] // 4]
    else:
        jt = "wheels only" if types == {3} else "no wheel" if 3 not in types else "joints+wheel"
    return dict(k=f"k{k}", nlegs=f"{len(legs)} leg" + ("s" if len(legs) > 1 else ""), fr=fr, lr=lr, jt=jt,
                selfmir="self-mirror" if mir(t) == t else "not self-mirror")


M = {"P5": "R18PHC5000", "S5": "R18LSC5000", "N5": "R18LSCS25000", "P10": "R18PHC9999", "S10": "R18LSC10000", "N10": "R18LSCS210000"}
S = {n: cls_scores(K) for n, K in M.items()}
for n in M:
    print(f"{n:4s} {M[n]:14s} " + ("MISSING (not all 9 blocks)" if S[n] is None else f"{len(S[n])} classes"))
C = sorted(S["P5"], key=lambda c: (len(key(c)), key(c)))
assert all(S[n] is None or set(S[n]) == set(C) for n in M)
F = {c: feats(key(c)) for c in C if c != "none"}
print(f"dev classes {len(C)} (incl. none); per k: " + " ".join(f"k{k} {sum(1 for c in F if F[c]['k'] == f'k{k}')}" for k in range(1, 5)))
avg = lambda n, cs: float(np.mean([S[n][c][0] for c in cs])) if S[n] is not None else float("nan")
OUT = {"models": M, "class": {c: {n: S[n][c] if S[n] else None for n in M} for c in C}, "tables": {}}


def table(attr):
    print(f"\n== by {attr}: n classes | plain5000 shared5000 gain | seed2-seed1 @5000 || plain9999 shared10000 gain | seed2-seed1 @10000")
    rows = []
    for k in ("k1", "k2", "k3", "k4"):
        for v in sorted({F[c][attr] for c in F if F[c]["k"] == k}):
            cs = [c for c in F if F[c]["k"] == k and F[c][attr] == v]
            r = dict(k=k, v=v, n=len(cs), P5=avg("P5", cs), S5=avg("S5", cs), N5=avg("N5", cs) - avg("S5", cs),
                     P10=avg("P10", cs), S10=avg("S10", cs), N10=avg("N10", cs) - avg("S10", cs))
            rows.append(r)
            print(f"  {k} {v:16s} {r['n']:3d} | {r['P5']:.3f} {r['S5']:.3f} {r['S5'] - r['P5']:+.3f} | {r['N5']:+.3f} || "
                  f"{r['P10']:.3f} {r['S10']:.3f} {r['S10'] - r['P10']:+.3f} | {r['N10']:+.3f}")
    OUT["tables"][attr] = rows


for a in ("nlegs", "fr", "lr", "jt", "selfmir"):
    table(a)
# per-type participation (k >= 2): classes containing at least one motor of the type
print("\n== classes containing >= 1 motor of type (k2-k4 pooled per k): n | gain@5000 | noise@5000 || gain@10000 | noise@10000")
for k in ("k2", "k3", "k4"):
    for ti, tn in enumerate(TN):
        cs = [c for c in F if F[c]["k"] == k and any(a // 4 == ti for a in key(c))]
        print(f"  {k} has {tn:6s} {len(cs):3d} | {avg('S5', cs) - avg('P5', cs):+.3f} | {avg('N5', cs) - avg('S5', cs):+.3f} || "
              f"{avg('S10', cs) - avg('P10', cs):+.3f} | {avg('N10', cs) - avg('S10', cs):+.3f}")
# mirror asymmetry
print("\n== mirror-pair asymmetry over dev classes with the partner in the dev set (different robots): mean |s(c) - s(Mc)| "
      "| expected from binomial noise alone")
kc = {key(c): c for c in C}
pairs = sorted({tuple(sorted((key(c), mir(key(c))))) for c in F if mir(key(c)) in kc and mir(key(c)) != key(c)})
OUT["mirror_pairs"] = {}
for k in (1, 2, 3, 4):
    pk = [p for p in pairs if len(p[0]) == k]
    if not pk:
        print(f"  k{k}: 0 pairs"); continue
    line = f"  k{k}: {len(pk):3d} pairs |"
    for n in ("P5", "S5", "N5", "P10", "S10", "N10"):
        if S[n] is None:
            line += f" {n} -"; continue
        d = [abs(S[n][kc[a]][0] - S[n][kc[b]][0]) for a, b in pk]
        e = [np.sqrt(2 / np.pi) * np.sqrt(max(p_ * (1 - p_), 1e-9) * (1 / S[n][kc[a]][1] + 1 / S[n][kc[b]][1]))
             for a, b in pk for p_ in [(S[n][kc[a]][0] + S[n][kc[b]][0]) / 2]]
        line += f" {n} {np.mean(d):.3f} (noise {np.mean(e):.3f}, max {np.max(d):.3f})"
        OUT["mirror_pairs"][f"k{k}_{n}"] = dict(pairs=len(pk), mean_abs=float(np.mean(d)), noise=float(np.mean(e)), max=float(np.max(d)))
    print(line)
print(f"  pairs found {len(pairs)}; self-mirror classes {sum(1 for c in F if F[c]['selfmir'] == 'self-mirror')}; "
      f"classes whose partner is not in the dev set {sum(1 for c in F if mir(key(c)) not in kc)}")
# teacher-combination MIRPAIR lines (paired robots)
print("\n== teacher combinations, MIRPAIR lines (robot i + 1000 = mirror of robot i): own | mirror | |diff| | discordant pairs")
for x in ("bFL", "aFL", "g", "m", "f"):
    line = f"  {x:4s}"
    for n in ("P5", "S5", "P10", "S10"):
        f = f"results/ca/P1TW_{x}_{M[n]}"
        if not os.path.exists(f + ".json"):
            line += f" | {n} -"; continue
        ok, g = rob(f); a, b = ok[g == 0], ok[g == 1]
        line += f" | {n} {a.mean():.3f} {b.mean():.3f} {abs(a.mean() - b.mean()):.3f} {(a != b).mean():.3f}"
    print(line)
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(OUT, open(sys.argv[2], "w"), indent=1)
