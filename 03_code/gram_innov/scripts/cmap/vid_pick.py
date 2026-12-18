"""12-14 video class pick (read-only; coordinator rule fixed before recording):
 median of round(LSC10000 - PHC9999, 2) over the big class (even count: both middle values; all classes with a median value are tied)
 -> dead motors on >= 2 different legs -> LSC success nearest the big-class (class-equal) LSC mean -> lexicographically smallest label.
 k4 also needs both success >= 0.15 (filter applied to the tied set; none left -> skip V4).
Then: block holding the class, and the 4 smallest env indices of that class in that block (outcomes NOT read here)."""
import json, re, sys
import numpy as np
exec(open("scripts/cmap/vid_cls.py").read().split("A = devcls")[0])
A = devcls("R18LSC10000"); B = devcls("R18PHC9999")
LEG = lambda a: ["FL", "FR", "RL", "RR"][a % 4]
out = {}
for k in (1, 2, 3, 4):
    cs = sorted(c for c in A if c != "none" and len(c.split("+")) == k)
    d = {c: round(A[c][0] - B[c][0], 2) for c in cs}
    v = sorted(d.values()); m = len(v); meds = {v[(m - 1) // 2]} if m % 2 else {v[m // 2 - 1], v[m // 2]}
    tied = [c for c in cs if d[c] in meds]
    mean = float(np.mean([A[c][0] for c in cs]))
    step1 = tied
    step2 = step1 if k == 1 else ([c for c in step1 if len({LEG(int(a)) for a in c.split("+")}) >= 2] or step1)   # legs step n/a for k1
    if k == 4:
        step2 = [c for c in step2 if A[c][0] >= 0.15 and B[c][0] >= 0.15]
    if not step2:
        out[f"k{k}"] = dict(skip=True, tied=tied); print(f"k{k}: no qualifying class -> skip"); continue
    best = min(abs(A[c][0] - mean) for c in step2)
    step3 = sorted(c for c in step2 if abs(abs(A[c][0] - mean) - best) < 1e-9)
    pick = step3[0]
    out[f"k{k}"] = dict(median_values=sorted(meds), big_mean_lsc=mean, tied=[(c, A[c][0], B[c][0], d[c]) for c in tied],
                        after_legs=step2, after_nearest=step3, pick=pick, lsc=A[pick][0], phc=B[pick][0], n=A[pick][1])
    print(f"k{k}: median {sorted(meds)}; big-class LSC mean {mean:.3f}; tied {len(tied)}: " + ", ".join(f"{c}({A[c][0]:.2f}/{B[c][0]:.2f})" for c in tied))
    print(f"    >=2 legs{' and both >=0.15' if k == 4 else ''}: {step2}; nearest mean: {step3}; PICK {pick} LSC {A[pick][0]:.3f} PHC {B[pick][0]:.3f} n {A[pick][1]}")
out["none"] = dict(pick="none", lsc=A["none"][0], phc=B["none"][0], n=A["none"][1])
# env indices: block holding the class, 4 smallest env indices (same block / same job line for both models)
for key, o in out.items():
    if o.get("skip"): continue
    c = o["pick"]
    for b in BL:
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        lab = [g if g else "none" for g in groups]
        if c in lab:
            gA = np.asarray(np.load(f"results/ca/G1W_R18LSC10000_{b}.npz")["fgrp"]); gB = np.asarray(np.load(f"results/ca/G1W_R18PHC9999_{b}.npz")["fgrp"])
            ids = [i for i in range(len(gA)) if lab[gA[i]] == c][:4]
            o.update(block=b, envs=ids, same_fgrp=bool((gA == gB).all()), n_envs=len(gA))
            print(f"{key}: class {c} in block {b} ({len(gA)} envs); 4 smallest env indices {ids}; fgrp identical in both models' npz: {o['same_fgrp']}")
            break
json.dump(out, open("tmp/vid_pick.json", "w"), indent=1)
