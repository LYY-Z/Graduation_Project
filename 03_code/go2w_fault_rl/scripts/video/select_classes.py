"""Class and model selection for the videos = STORYBOARD.md section 4.2 (rule fixed before any video was rendered).
usage: select_classes.py <perclass.json> <seeds: "1,2" or per network "phc:1,2,4;msym:1,2,3,4;lsc:1,2,3,4"> <out.json>
class (k = 2 -> V1, k = 3 -> V2): d(c) = sum over the three networks |r_net(c) - D_net(k)|, r = per-class driving success averaged
  over the seeds, D = mean of r over the classes of this k; smallest d whose order phc < msym < lsc equals the overall order; ties ->
  lexicographically smallest motor ids. The runner-up (second smallest d passing the same test) is kept as a spare second class.
model: per network the seed whose k-level success is nearest that network's seed mean; tie -> smaller seed.
V3 (k = 4): class whose shared-network success is nearest its k = 4 mean. E-success (not in the storyboard): class nearest the median
  of the k = 4 classes with shared-network success >= 0.5. B: the four motors of the left front leg (fixed, no selection)."""
import json, sys
import numpy as np
R = json.load(open(sys.argv[1])); NET = ["phc", "msym", "lsc"]
def parse_seeds(a):
    if ":" not in a:
        return {n: [int(x) for x in a.split(",")] for n in NET}
    return {p.split(":")[0]: [int(x) for x in p.split(":")[1].split(",")] for p in a.split(";")}
SD = parse_seeds(sys.argv[2])
kind = lambda c: 0 if c == "none" else len(c.split("+"))
key = lambda c: [int(a) for a in c.split("+")]
rs = {n: {s: {c: v[0] for c, v in R[f"{n}_s{s}"].items()} for s in SD[n]} for n in NET}
r = {n: {c: float(np.mean([rs[n][s][c] for s in SD[n]])) for c in rs[n][SD[n][0]]} for n in NET}
out = {"seeds": SD, "k": {}}
for k in (0, 1, 2, 3, 4):
    cl = sorted([c for c in r["lsc"] if kind(c) == k], key=lambda c: key(c) if c != "none" else [])
    D = {n: float(np.mean([r[n][c] for c in cl])) for n in NET}
    Ds = {n: {s: float(np.mean([rs[n][s][c] for c in cl])) for s in SD[n]} for n in NET}
    model = {n: min(SD[n], key=lambda s: (round(abs(Ds[n][s] - D[n]), 9), s)) for n in NET}
    d = {c: sum(abs(r[n][c] - D[n]) for n in NET) for c in cl}
    o = {"n_classes": len(cl), "D": D, "D_seed": Ds, "model_seed": model}
    if k in (2, 3):
        rank = sorted(cl, key=lambda c: (round(d[c], 9), key(c)))
        ok = [c for c in rank if (r["phc"][c] < r["msym"][c] < r["lsc"][c]) == (D["phc"] < D["msym"] < D["lsc"]) and
              (r["phc"][c] < r["msym"][c] < r["lsc"][c])]
        o["rank_head"] = [{"cls": c, "d": d[c], "r": {n: r[n][c] for n in NET}, "order_ok": c in ok} for c in rank[:6]]
        o["pick"] = [{"cls": c, "d": d[c], "r": {n: r[n][c] for n in NET}, "r_model": {n: rs[n][model[n]][c] for n in NET}} for c in ok[:2]]
    if k == 4:
        cf = min(cl, key=lambda c: (round(abs(r["lsc"][c] - D["lsc"]), 9), key(c)))
        hi = [c for c in cl if r["lsc"][c] >= 0.5]; o["n_hi"] = len(hi)
        o["v3"] = {"cls": cf, "r": r["lsc"][cf], "r_model": rs["lsc"][model["lsc"]][cf]}
        if hi:
            med = float(np.median([r["lsc"][c] for c in hi])); cs = min(hi, key=lambda c: (round(abs(r["lsc"][c] - med), 9), key(c)))
            o["e_succ"] = {"cls": cs, "r": r["lsc"][cs], "r_model": rs["lsc"][model["lsc"]][cs], "median_hi": med}
    if k == 1:
        o["b"] = [{"cls": c, "r": {n: r[n][c] for n in NET}, "r_model": rs["lsc"][model["lsc"]][c]} for c in ("0", "4", "8", "12")]
    if k == 0:
        o["a"] = {"r": {n: r[n]["none"] for n in NET}}
    out["k"][str(k)] = o
json.dump(out, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
for k, o in out["k"].items():
    print("k", k, "D", {n: round(v, 3) for n, v in o["D"].items()}, "model seed", o["model_seed"])
    for x in o.get("rank_head", []): print("   rank", x["cls"], round(x["d"], 4), {n: round(v, 3) for n, v in x["r"].items()}, x["order_ok"])
    for kk in ("pick", "v3", "e_succ"):
        if kk in o: print("  ", kk, json.dumps(o[kk]))
