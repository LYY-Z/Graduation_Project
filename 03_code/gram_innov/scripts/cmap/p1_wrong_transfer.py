"""12-12 §7.55.2 (existing files only): on non-teacher dev combinations, is A3-d's post-fault behaviour closer to its behaviour on the
teacher combination with the largest motor overlap than the control's is?
Signature per (model, combination) = mean over robots (all robots of the combination; each robot's values are its own post-onset
means over its alive steps) of: jpos[12] (leg joint angles, FL/FR/RL/RR x hip/thigh/calf), foot_fz[4] (clamped >= 0), foot_duty[4]
(fz > 1 N), wheel_speed[4] (|joint vel|), wheel_tau[4] (|applied torque|), height, gx, gy (signed projected gravity), along speed
(p0_w0_along / window length, steps 300-999), power. 36 quantities.
Mirror teacher combinations: the teacher-combination files hold the mirror combination's robots as their own group (fgrp 1),
evaluated directly in their own frame -> no transformation is applied; each combination is compared in the robot's own frame.
Distance = RMS over the 36 quantities of the difference of z-scores (z per quantity over all (model, combination) signatures here).
d1 = A3-d(C) vs A3-d(T); d2 = ctrl(C) vs ctrl(T) (ctrl = mean signature of control s1, s2); d3 = A3-d(C) vs ctrl(C);
d4 = A3-d(C) vs specialist(T) (specialist on its own line). T = teacher combination(s) with the largest motor overlap (ties: mean).
Usage (from gram_innov): p1_wrong_transfer.py [--out f]"""
import json, re, sys
import numpy as np
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
TPL = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
TEACH = [x for _, a, b in CASES for x in (a, b)]; TS = {t: set(map(int, t.split("+"))) for t in TEACH}
SPEC = {"bFL": "P1SbFL", "aFL": "P1SaFL", "g": "P1Sg", "m": "P1Sm", "f": "P1Sf"}
LEG = ["FL", "FR", "RL", "RR"]
QN = [f"jpos_{l}{j}" for j in ("hip", "thigh", "calf") for l in LEG] + [f"fz_{l}" for l in LEG] + [f"duty_{l}" for l in LEG] + \
     [f"wspd_{l}" for l in LEG] + [f"wtau_{l}" for l in LEG] + ["height", "gx", "gy", "along", "power"]
def robots(f):
    z = np.load(f + ".npz"); m = "dep"
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0])
    X = np.concatenate([z[m + "_jpos"], z[m + "_foot_fz"], z[m + "_foot_duty"], z[m + "_wheel_speed"], z[m + "_wheel_tau"],
                        np.stack([z[m + "_height"], z[m + "_gx"], z[m + "_gy"], z[m + "_p0_w0_along"] / Lw, z[m + "_power"]], 1)], 1)
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
    return X, up, cont, z["fgrp"], cm, z[m + "_steps"]
def dev(K):
    out = {}
    for b in BL:
        f = f"results/ca/D1W_BBASEX_{b}xa" if K == "BBASEX" else f"results/ca/G1W_{K}_{b}"
        X, up, cont, g, cm, st = robots(f); groups = re.search(r"W_DMASK=grp:(\S*)", TPL[b][4]).group(1).split(";")
        cls = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cls):
            s = cls == c; o = out.setdefault(c, [[], [], [], [], []])
            for i, v in enumerate((X[s], up[s], cont[s], cm[s], st[s])): o[i].append(v)
    return {c: [np.concatenate(v) for v in o] for c, o in out.items()}
def tcf(K, spec=False):
    out = {}
    for k, a, b in CASES:
        X, up, cont, g, cm, st = robots(f"results/ca/P1GW_{k}_{SPEC[k]}" if spec else f"results/ca/P1TW_{k}_{K}")
        for gi, c in ((0, a), (1, b)):
            s = g == gi; out[c] = [X[s], up[s], cont[s], cm[s], st[s]]
    return out
DV = {K: dev(K) for K in ("P1A3D", "P1C1", "P1C2")}
TC = {"P1A3D": tcf("P1A3D"), "P1C1": tcf("P1C1"), "P1C2": tcf("P1C2"), "SPEC": tcf(None, True)}
combos = [c for c in DV["P1A3D"] if c != "none" and c not in TEACH]
sig = lambda r: r[0].mean(0)
S = {}
for c in combos:
    S[("A3D", c)] = sig(DV["P1A3D"][c]); S[("ctrl", c)] = (sig(DV["P1C1"][c]) + sig(DV["P1C2"][c])) / 2
for t in TEACH:
    S[("A3D", t)] = sig(TC["P1A3D"][t]); S[("ctrl", t)] = (sig(TC["P1C1"][t]) + sig(TC["P1C2"][t])) / 2; S[("SPEC", t)] = sig(TC["SPEC"][t])
A = np.stack(list(S.values())); mu, sd = A.mean(0), A.std(0) + 1e-9
Z = {k: (v - mu) / sd for k, v in S.items()}
dist = lambda a, b: float(np.sqrt(np.mean((Z[a] - Z[b]) ** 2)))
contr = lambda K, c: float(DV[K][c][2].mean())
dcont = {c: contr("P1A3D", c) - (contr("P1C1", c) + contr("P1C2", c)) / 2 for c in combos}
def group(c):
    s = set(map(int, c.split("+"))); T_ = list(TS.values())
    if any(s > t for t in T_): return "G1"
    if any(s < t for t in T_): return "G2"
    lg = lambda x, l: {a for a in x if a % 4 == l}
    if any(lg(s, l) and lg(s, l) == lg(t, l) for t in T_ for l in range(4)): return "G3"
    return "G4" if any(s & t for t in T_) else "G5"
R = {}
for c in combos:
    s = set(map(int, c.split("+"))); ov = {t: len(s & TS[t]) for t in TEACH}; mx = max(ov.values())
    best = [t for t in TEACH if ov[t] == mx] if mx > 0 else []
    if not best:
        R[c] = dict(best=[], overlap=0, group=group(c), k=len(s), dcont=dcont[c], d3=dist(("A3D", c), ("ctrl", c))); continue
    d = {n: float(np.mean([f(t) for t in best])) for n, f in (("d1", lambda t: dist(("A3D", c), ("A3D", t))), ("d2", lambda t: dist(("ctrl", c), ("ctrl", t))),
                                                               ("d4", lambda t: dist(("A3D", c), ("SPEC", t))))}
    R[c] = dict(best=best, overlap=mx, group=group(c), k=len(s), dcont=dcont[c], d3=dist(("A3D", c), ("ctrl", c)), **d)
names = lambda c: ",".join(LEG[a % 4] + ["hip", "thigh", "calf", "wheel"][a // 4] for a in map(int, c.split("+")))
srt = sorted(combos, key=lambda c: dcont[c])
print(f"{len(combos)} non-teacher faulted dev combos; 36 quantities; z over {len(S)} signatures")
for lab, cs in (("15 largest LOSS", srt[:15]), ("15 largest GAIN", srt[::-1][:15])):
    print(f"== {lab}: combo | dead | grp k | dcont | best-overlap teacher(s) (overlap) | d1 A3D(C)-A3D(T) | d2 ctrl(C)-ctrl(T) | d2-d1 | d3 A3D-ctrl on C | d4 A3D(C)-spec(T)")
    for c in cs:
        r = R[c]
        print(f"  {c:12s} {names(c):36s} {r['group']} {r['k']} {r['dcont']:+.3f} | {','.join(r['best'])} ({r['overlap']}) | "
              + (f"{r['d1']:.3f} | {r['d2']:.3f} | {r['d2'] - r['d1']:+.3f} | {r['d3']:.3f} | {r['d4']:.3f}" if r['best'] else f"- | - | - | {r['d3']:.3f} | -"))
def corr(cs):
    cs = [c for c in cs if R[c]["best"]]
    if len(cs) < 5: return None
    x = np.array([R[c]["dcont"] for c in cs]); y = np.array([R[c]["d2"] - R[c]["d1"] for c in cs])
    rk = lambda v: np.argsort(np.argsort(v)).astype(float)
    return dict(n=len(cs), pearson=float(np.corrcoef(x, y)[0, 1]), spearman=float(np.corrcoef(rk(x), rk(y))[0, 1]),
                mean_d1=float(np.mean([R[c]["d1"] for c in cs])), mean_d2=float(np.mean([R[c]["d2"] for c in cs])),
                mean_d3=float(np.mean([R[c]["d3"] for c in cs])), mean_d4=float(np.mean([R[c]["d4"] for c in cs])),
                frac_d1_lt_d2=float(np.mean([R[c]["d1"] < R[c]["d2"] for c in cs])))
C = {"all": corr(combos)}
for g in ("G1", "G2", "G3", "G4"): C[g] = corr([c for c in combos if R[c]["group"] == g])
for k in (1, 2, 3, 4): C[f"k{k}"] = corr([c for c in combos if R[c]["k"] == k])
C["15 loss"] = corr(srt[:15]); C["15 gain"] = corr(srt[::-1][:15])
print("== (c) corr(A3D - ctrl cont, d2 - d1) and mean distances")
for n, v in C.items():
    if v: print(f"  {n:8s} n={v['n']:3d} pearson {v['pearson']:+.3f} spearman {v['spearman']:+.3f} | mean d1 {v['mean_d1']:.3f} d2 {v['mean_d2']:.3f} d3 {v['mean_d3']:.3f} d4 {v['mean_d4']:.3f} | share d1<d2 {v['frac_d1_lt_d2']:.2f}")
RAW = ["fz_", "duty_", "wspd_", "wtau_"]
def raw(lbl, key):
    v = S[key]; return f"    {lbl:22s} " + " | ".join(" ".join(f"{v[QN.index(p + l)]:7.2f}" for l in LEG) for p in RAW) + f" | along {v[QN.index('along')]:.3f} h {v[QN.index('height')]:.3f} gx {v[QN.index('gx')]:+.3f} gy {v[QN.index('gy')]:+.3f}"
print("== raw cases: foot fz (N) FL FR RL RR | duty | wheel |speed| (rad/s) | wheel |tau| (Nm) | along (m/s) height gx gy")
for c, ts in (("8+13", ["8+12", "9+13"]), ("8+9", ["8+12", "9+13", "4+8"])):
    print(f"  {c} ({names(c)}): A3D cont {contr('P1A3D', c):.3f}, ctrl {(contr('P1C1', c) + contr('P1C2', c)) / 2:.3f}")
    print(raw(f"A3D on {c}", ("A3D", c))); print(raw(f"ctrl on {c}", ("ctrl", c)))
    for t in ts:
        print(raw(f"A3D on {t}", ("A3D", t))); print(raw(f"ctrl on {t}", ("ctrl", t))); print(raw(f"spec on {t}", ("SPEC", t)))
        print(f"      d(A3D {c}, A3D {t}) {dist(('A3D', c), ('A3D', t)):.3f}  d(ctrl {c}, ctrl {t}) {dist(('ctrl', c), ('ctrl', t)):.3f}  d(A3D {c}, spec {t}) {dist(('A3D', c), ('SPEC', t)):.3f}")
# k2: robots upright but failing the driving criterion
print("== k2 non-teacher combos: robots with up & not cont (pooled); A3D vs control s1+s2")
K2 = [c for c in combos if R[c]["k"] == 2]; K2out = {}
for lab, Ks in (("A3D", ["P1A3D"]), ("ctrl", ["P1C1", "P1C2"])):
    Xs, n_all, cms = [], 0, []
    for K in Ks:
        for c in K2:
            X, up, cont, cm, st = DV[K][c]; s = up & ~cont; Xs.append(X[s]); cms.append(cm[s]); n_all += len(up)
    X = np.concatenate(Xs); cm = np.concatenate(cms); fz = X[:, 12:16]; share = fz / fz.sum(1, keepdims=True).clip(min=1e-6)
    e = dict(frac=len(X) / n_all, n=len(X), along=float(X[:, QN.index("along")].mean()), cmd=float(cm.mean()),
             wspd=X[:, 24:28].mean(0).tolist(), fzshare=share.mean(0).tolist(), duty=X[:, 16:20].mean(0).tolist(), height=float(X[:, QN.index("height")].mean()))
    K2out[lab] = e
    print(f"  {lab}: {e['n']} robots = {e['frac']:.3f} of all robots on the {len(K2)} k2 combos | along {e['along']:.3f} m/s vs commanded {e['cmd']:.3f} | "
          f"wheel |speed| {' '.join(f'{x:.2f}' for x in e['wspd'])} | fz share {' '.join(f'{x:.2f}' for x in e['fzshare'])} | duty {' '.join(f'{x:.2f}' for x in e['duty'])} | h {e['height']:.3f}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(dict(quantities=QN, per_combo=R, corr=C, k2=K2out, signatures={f"{a}|{b}": v.tolist() for (a, b), v in S.items()}), open(sys.argv[2], "w"), indent=1)
