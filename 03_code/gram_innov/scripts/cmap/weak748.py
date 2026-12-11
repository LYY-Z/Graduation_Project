"""12-11 S7.48 (coordinator, read-only): where PHS100 and TCHg15 still fail, from EXISTING B2 / S3 evals (fault at 5 s, onset step 250).
Usage: weak748.py <resultsdir> <npzA> <npzB> [<labelA> <labelB>]   e.g. results/ca B2_PHS100 TCHg15_B2 PHS100 TCHg15
Per robot: fault set = fmask (16 actuators: 0-3 hip, 4-7 thigh, 8-11 calf, 12-15 wheel; leg = i % 4: 0 FL 1 FR 2 RL 3 RR).
upright = full_surv * full_up998 (as ca_mid.py); driving = upright and (progress along cmd >= 0.5 |cmd| or |cmd| < 0.2) (as ca_mid.py);
time of fall after onset = (full_tfall - 250) * 0.02 s (tfall = first termination step, -1 = none).
The two npz must have identical fmask (same job line and seed); checked.
"""
import sys, os, collections
import numpy as np

RD, FA, FB = sys.argv[1:4]
LA, LB = (sys.argv[4], sys.argv[5]) if len(sys.argv) > 5 else ("A", "B")
ON = 250; DT = 0.02


def load(f):
    d = np.load(os.path.join(RD, f + ".npz"))
    up = d["full_surv"] * d["full_up998"]
    along = d["full_win_prog_5_20"] / np.maximum(d["full_win_upfrac"] * DT, 1e-6)
    c = np.linalg.norm(d["full_cmd"][:, :2], axis=-1)
    drv = (up > 0.5) & ((along >= 0.5 * c) | (c < 0.2))
    tf = d["full_tfall"]; tfa = np.where(tf >= 0, (tf - ON) * DT, np.nan)
    return dict(fm=d["fmask"], up=up, drv=drv.astype(float), tfa=tfa, c=c, along=along, g=d["fgrp"],
                speed=np.linalg.norm(d["full_vel"][:, :2], axis=-1))


a, b = load(FA), load(FB)
assert (a["fm"] == b["fm"]).all(), "fault masks differ"
fm = a["fm"]; k = fm.sum(1)
leg = np.arange(16) % 4; typ = np.arange(16) // 4   # 0 hip 1 thigh 2 calf 3 wheel
LEGN = ["FL", "FR", "RL", "RR"]


def struct(m):
    legs = sorted(set(leg[m]))
    per = [int(m[leg == l].sum()) for l in range(4)]
    perleg_j = [int(m[(leg == l) & (typ < 3)].sum()) for l in range(4)]
    s = {}
    s["n legs"] = len(legs)
    s["max dead in one leg"] = max(per)
    s["wheels dead"] = int(m[typ == 3].sum())
    s["leg with >=2 dead leg joints"] = "yes" if max(perleg_j) >= 2 else "no"
    fr = {"front" if l < 2 else "rear" for l in legs}
    s["front/rear"] = "both" if len(fr) == 2 else (fr.pop() if fr else "none")
    if len(legs) == 2:
        l0, l1 = legs
        s["two-leg pair"] = {(0, 1): "front pair", (2, 3): "rear pair", (0, 2): "same side L", (1, 3): "same side R",
                             (0, 3): "diagonal", (1, 2): "diagonal"}[(l0, l1)]
    else:
        s["two-leg pair"] = "n/a (%d legs)" % len(legs)
    s["dead types h/t/c/w"] = "/".join(str(int(m[typ == t].sum())) for t in range(4))
    s["dead legs"] = "+".join(LEGN[l] for l in legs)
    return s


S = [struct(fm[i]) for i in range(len(fm))]
keys = ["n legs", "max dead in one leg", "wheels dead", "leg with >=2 dead leg joints", "front/rear", "two-leg pair",
        "dead types h/t/c/w"]


def row(sel):
    n = int(sel.sum())
    return n, a["up"][sel].mean(), b["up"][sel].mean(), a["drv"][sel].mean(), b["drv"][sel].mean()


print(f"# {FA} ({LA}) vs {FB} ({LB}); robots {len(fm)}; dead count histogram " +
      ", ".join(f"{x}:{int((k == x).sum())}" for x in range(0, 5)))
print("\n## (0) overall by number dead")
print(f"| dead | n | up {LA} | up {LB} | up&drive {LA} | up&drive {LB} |\n|---|---|---|---|---|---|")
for x in range(0, 5):
    sel = k == x
    if sel.any():
        n, u1, u2, d1, d2 = row(sel); print(f"| {x} | {n} | {u1:.2f} | {u2:.2f} | {d1:.2f} | {d2:.2f} |")

print("\n## (1) 3-dead and 4-dead by structure")
for kk in (3, 4):
    for key in keys:
        print(f"\n### {kk} dead, {key}\n| value | n | up {LA} | up {LB} | up&drive {LA} | up&drive {LB} |\n|---|---|---|---|---|---|")
        vals = collections.Counter(S[i][key] for i in range(len(fm)) if k[i] == kk)
        for v in sorted(vals, key=str):
            sel = np.array([k[i] == kk and S[i][key] == v for i in range(len(fm))])
            n, u1, u2, d1, d2 = row(sel); print(f"| {v} | {n} | {u1:.2f} | {u2:.2f} | {d1:.2f} | {d2:.2f} |")

print("\n## (2) per fault set upright distribution (sets = fgrp; robots per set as below)")
for kk in (3, 4):
    gs = sorted(set(a["g"][k == kk]))
    for lab, d in ((LA, a), (LB, b)):
        r = np.array([d["up"][d["g"] == g].mean() for g in gs]); n = np.array([(d["g"] == g).sum() for g in gs])
        lost = (1 - r) * n
        bins = [(0, .2), (.2, .5), (.5, .8), (.8, 1.01)]
        txt = "; ".join(f"[{lo:.1f},{min(hi,1):.1f}{')' if hi < 1 else ']'}: {int(((r >= lo) & (r < hi)).sum())} sets, "
                        f"{lost[(r >= lo) & (r < hi)].sum() / max(lost.sum(), 1e-9):.2f} of failures" for lo, hi in bins)
        print(f"- {kk} dead, {lab}: {len(gs)} sets, robots per set {n.min()}-{n.max()}, mean up {r.mean():.2f}, "
              f"median {np.median(r):.2f} | {txt}")

NMIN = int(os.environ.get("NMIN", "25"))
print(f"\n## (3) worst fault sets (n >= {NMIN}; each B2 set has 25 robots, so a 'cell' is one set), 3-4 dead; name = dead motors (legs; types h/t/c/w)")
AN = ["FLh", "FRh", "RLh", "RRh", "FLt", "FRt", "RLt", "RRt", "FLc", "FRc", "RLc", "RRc", "FLw", "FRw", "RLw", "RRw"]
cell = np.array([f"{'+'.join(AN[j] for j in np.where(fm[i])[0])} ({S[i]['dead types h/t/c/w']})" if k[i] >= 3 else "" for i in range(len(fm))])
cs = [c for c, n in collections.Counter(cell).items() if c and n >= NMIN]
for lab, d, o, lo in ((LA, a, b, LB), (LB, b, a, LA)):
    rr = sorted(cs, key=lambda c: d["up"][cell == c].mean())[:10]
    print(f"\n### 10 worst for {lab}\n| cell | n | up {lab} | up {lo} | diff ({LB}-{LA}) |\n|---|---|---|---|---|")
    for c in rr:
        s = cell == c; print(f"| {c} | {int(s.sum())} | {d['up'][s].mean():.2f} | {o['up'][s].mean():.2f} | {b['up'][s].mean() - a['up'][s].mean():+.2f} |")
ds = sorted(cs, key=lambda c: -(b["up"][cell == c].mean() - a["up"][cell == c].mean()))
print(f"\n### sets (n>={NMIN}) with the largest {LB}-{LA} gain / loss\n| cell | n | up {LA} | up {LB} | diff |\n|---|---|---|---|---|")
for c in ds[:8] + ["…"] + ds[-5:]:
    if c == "…":
        print("| … | | | | |"); continue
    s = cell == c; print(f"| {c} | {int(s.sum())} | {a['up'][s].mean():.2f} | {b['up'][s].mean():.2f} | {b['up'][s].mean() - a['up'][s].mean():+.2f} |")

print("\n## (4) time of fall after onset, robots not upright (share of failures)")
print(f"| dead | model | failures | <0 s (before onset) | 0-1 s | 1-3 s | >3 s | no termination recorded |\n|---|---|---|---|---|---|---|---|")
for kk in (3, 4):
    for lab, d in ((LA, a), (LB, b)):
        f = (k == kk) & (d["up"] < 0.5); t = d["tfa"][f]; n = max(int(f.sum()), 1)
        print(f"| {kk} | {lab} | {int(f.sum())} | {np.sum(t < 0) / n:.2f} | {np.sum((t >= 0) & (t < 1)) / n:.2f} | "
              f"{np.sum((t >= 1) & (t < 3)) / n:.2f} | {np.sum(t >= 3) / n:.2f} | {np.isnan(t).sum() / n:.2f} |")

print("\n## (5) upright but not driving: speed vs command (|cmd| >= 0.2 only)")
print(f"| dead | model | n up-not-driving | share of upright | mean |cmd| | mean planar speed | mean progress along cmd (m/s) | progress/|cmd| |\n|---|---|---|---|---|---|---|---|")
for kk in (1, 2, 3, 4):
    for lab, d in ((LA, a), (LB, b)):
        s = (k == kk) & (d["up"] > 0.5) & (d["drv"] < 0.5) & (d["c"] >= 0.2); nu = max(int(((k == kk) & (d["up"] > 0.5)).sum()), 1)
        if s.sum() == 0:
            continue
        print(f"| {kk} | {lab} | {int(s.sum())} | {s.sum() / nu:.2f} | {d['c'][s].mean():.2f} | {d['speed'][s].mean():.2f} | "
              f"{d['along'][s].mean():.2f} | {np.mean(d['along'][s] / d['c'][s]):.2f} |")
for kk in (3, 4):
    print(f"\n### {kk} dead, up-not-driving by number of legs affected\n| n legs | model | n | progress/|cmd| | speed |\n|---|---|---|---|---|")
    for nl in (1, 2, 3, 4):
        for lab, d in ((LA, a), (LB, b)):
            s = (k == kk) & (d["up"] > 0.5) & (d["drv"] < 0.5) & (d["c"] >= 0.2) & np.array([S[i]["n legs"] == nl for i in range(len(fm))])
            if s.sum():
                print(f"| {nl} | {lab} | {int(s.sum())} | {np.mean(d['along'][s] / d['c'][s]):.2f} | {d['speed'][s].mean():.2f} |")
