"""12-12 §7.60 S1 readout (master plan v3 branch-B supplement item 11 + "复审后补定"; rules written before the results).
Curves on the own combination (representative; mirror listed, not used for decisions - as P1-5), W dep strict cont, 1000 robots each:
it 0 = base BBASEX (P15W_<r>_BBASEX / P1GW_<k>_BBASEX), retrained run go2w_s1c_<key> (settings = the original specialist, seed 1,
GRAM_SAVE_EVERY 50, 500 its) at model_14550/14600/14650/14700/14800/14996 = +53/+103/+153/+203/+303/+499 its (checkpoints are saved
at absolute multiples of 50, so each is 3 its later than the nominal +50..+300; the last one is the end of the 500-it run),
then the original specialist at model_15500 (+1003) and model_15996 (+1499, "final").
Validity: |retrained +499 - original model_15000 (+503)| <= 0.03 (own), else the curve is not used.
L90 / L50 = earliest curve point whose gain over base >= 90 % / 50 % of the final gain. S3 iteration count = the earliest point reached
(L90) by at least 4 of the 5 valid curves (fewer than 5 valid: by at least 4 of them if >= 4 valid), else 1500.
Sharing (S1-S3 only): T8 own (P15W_<r>_P15T8) - specialist interpolated linearly to 188 its between +153 and +203 (data-amount match,
not update-step match: T8 made 1500 updates); mean of the 3: within +-0.05 -> "set by per-combination data amount, no sharing
measurable"; > +0.05 -> sharing; < -0.05 -> interference; sharing / interference only if all 3 differences have the same sign, else
"not measurable". TG (P15W_<r>_P15TG) vs the +53 point the same way.
Usage (from gram_innov): s1_read.py [--out results/p0/s1_read.json]"""
import json, os, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("def tc(")[0])   # rob()
sys.argv = sys.argv_
C = {"s1": ("2+6+8+13", "P15S1", "P15W_2p6p8p13_{}"), "s2": ("0+1+4+14", "P15S2", "P15W_0p1p4p14_{}"), "s3": ("0+5+8+14", "P15S3", "P15W_0p5p8p14_{}"),
     "bFL": ("8+12", "P1SbFL", "P1GW_bFL_{}"), "g": ("3+4+6+11", "P1Sg", "P1GW_g_{}")}
NEW = [(14550, 53), (14600, 103), (14650, 153), (14700, 203), (14800, 303), (14996, 499)]
def om(f, ck):
    p = f"results/ca/{f}"
    if not os.path.exists(p + ".json"): return None
    assert f"model_{ck}.pt" in json.load(open(p + ".json"))["checkpoint"], (f, ck)
    cont, g = rob(p); return float(cont[g == 0].mean()), float(cont[g == 1].mean())
out = {"rules": __doc__, "curves": {}}; miss = []
for k, (c, K, tpl) in C.items():
    base, o15, o155, fin = om(tpl.format("BBASEX"), 14497), om(f"S1OW15000_{k}_{K}", 15000), om(f"S1OW15500_{k}_{K}", 15500), om(tpl.format(K), 15996)
    pts = [(0, base)] + [(d, om(f"S1CW{ck}_{k}_S1C{k}", ck)) for ck, d in NEW] + [(1003, o155), (1499, fin)]
    if any(v is None for _, v in pts) or o15 is None:
        miss.append(k); continue
    gain = fin[0] - base[0]; d500 = pts[6][1][0] - o15[0]
    reach = lambda x: next((d for d, v in pts if v[0] - base[0] >= x * gain), None)
    e = dict(combo=c, points={d: dict(own=v[0], mirror=v[1]) for d, v in pts}, orig_503=dict(own=o15[0], mirror=o15[1]), final_gain=gain,
             valid_diff=d500, valid=abs(d500) <= 0.03, L90=reach(0.9), L50=reach(0.5),
             frac={d: (v[0] - base[0]) / gain for d, v in pts})
    e["at188"] = pts[3][1][0] + (188 - 153) / (203 - 153) * (pts[4][1][0] - pts[3][1][0])
    out["curves"][k] = e
    print(f"{k:3s} {c:9s} " + " ".join(f"+{d}:{v[0]:.3f}" for d, v in pts) + f" | orig +503 {o15[0]:.3f} retrained +499 {pts[6][1][0]:.3f} diff {d500:+.3f} "
          f"{'VALID' if e['valid'] else 'NOT VALID'} | gain {gain:+.3f} L50 +{e['L50']} L90 +{e['L90']}")
print("missing:", miss or "none")
V = {k: e for k, e in out["curves"].items() if e["valid"]}
if not miss:
    grid = [d for d, _ in [(0, 0)] + [(d, 0) for _, d in NEW] + [(1003, 0), (1499, 0)]]
    need = 4 if len(V) >= 4 else None
    s3 = next((d for d in grid if need and sum(1 for e in V.values() if e["L90"] is not None and e["L90"] <= d) >= need), None)
    out["S3_its"] = s3 if s3 is not None else 1500; out["n_valid"] = len(V)
    print(f"valid curves {len(V)} / 5; S3 iterations (L90 reached by >= 4 valid curves): {out['S3_its']}")
    for name, ref, lab in (("T8", "at188", "+188 (interp.)"), ("TG", None, "+53")):
        ds = []
        for k in ("s1", "s2", "s3"):
            if k not in V: continue
            t = om(C[k][2].format(f"P15{name}"), 15996)
            sp = V[k]["at188"] if ref else V[k]["points"][53]["own"]
            ds.append(t[0] - sp)
        if len(ds) == 3:
            m = float(np.mean(ds)); same = all(x > 0 for x in ds) or all(x < 0 for x in ds)
            r = ("set by per-combination data amount, no sharing measurable" if abs(m) <= 0.05 else
                 ("sharing" if m > 0 else "interference") if same else "not measurable (signs differ)")
            out[name] = dict(diffs=ds, mean=m, reading=r)
            print(f"{name} - specialist {lab}: {np.round(ds, 3)} mean {m:+.3f} -> {r}")
        else:
            print(f"{name}: only {len(ds)} valid S1-S3 curves - no reading")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=str)
