"""12-13 coordinator (no GPU): how far the G1b student's gain spreads to the teachers' supersets. Data = results/p0/p1_reach_sup.json
(54 supersets of 8+12, 4+8, 1+6+13, 4+8+11; 500 robots each, same robots for every model; W cell, dep, strict cont).
d = m3 - c4 = mean(P1G03S2-4) - mean(P1C1-4) per superset, SE = sqrt(sum_j var_j / 9 + sum_k var_k / 16), var = p (1 - p) / n.
Reports: #, list of d >= +0.10 and of d <= -0.10; per teacher and pooled: mean of d (equal weight per superset; all n = 500) and its SE
= sqrt(sum SE^2) / count; split by group "teacher - c4 >= +0.10 (= reach, before the owner assignment)" vs the rest. Rows are
(teacher, superset): a superset that belongs to two teachers' lines (e.g. 4+8+12) is counted once per line. Numbers only.
Usage (from gram_innov): p1_spread_read.py [--out results/p0/p1_spread.json]"""
import json, sys
import numpy as np
J = json.load(open("results/p0/p1_reach_sup.json"))
C = ["P1C1", "P1C2", "P1C3", "P1C4"]; M = ["P1G03S2", "P1G03S3", "P1G03S4"]
rows = []
for t, e in J.items():
    if t in ("ALL", "missing"): continue
    for s, r in e["combos"].items():
        p, n = r["per_model"], r["n"]
        d = np.mean([p[k] for k in M]) - np.mean([p[k] for k in C])
        se = np.sqrt(sum(p[k] * (1 - p[k]) / n for k in M) / 9 + sum(p[k] * (1 - p[k]) / n for k in C) / 16)
        rows.append(dict(teacher=e["teacher"], own=e["own"], combo=s, d=float(d), se=float(se), reach=r["t_c"] >= 0.10))
agg = lambda rs: dict(n=len(rs), mean=float(np.mean([r["d"] for r in rs])), se=float(np.sqrt(sum(r["se"] ** 2 for r in rs)) / len(rs))) if rs else dict(n=0)
out = dict(n_rows=len(rows),
           ge_010=[(r["teacher"], r["combo"], round(r["d"], 3)) for r in rows if r["d"] >= 0.10],
           le_m010=[(r["teacher"], r["combo"], round(r["d"], 3)) for r in rows if r["d"] <= -0.10],
           per_teacher={T: agg([r for r in rows if r["teacher"] == T]) for T in dict.fromkeys(r["teacher"] for r in rows)},
           pooled=agg(rows),
           by_group={"reach (teacher - c4 >= +0.10)": agg([r for r in rows if r["reach"]]), "rest": agg([r for r in rows if not r["reach"]])},
           by_group_per_teacher={T: {"reach": agg([r for r in rows if r["teacher"] == T and r["reach"]]), "rest": agg([r for r in rows if r["teacher"] == T and not r["reach"]])}
                                 for T in dict.fromkeys(r["teacher"] for r in rows)},
           rows=rows)
print(f"rows {len(rows)}; m3 - c4 >= +0.10: {len(out['ge_010'])} {out['ge_010']}")
print(f"m3 - c4 <= -0.10: {len(out['le_m010'])} {out['le_m010']}")
for T, a in out["per_teacher"].items(): print(f"{T}: n {a['n']} mean {a['mean']:+.3f} (SE {a['se']:.3f}) | reach {out['by_group_per_teacher'][T]['reach']} | rest {out['by_group_per_teacher'][T]['rest']}")
print(f"pooled: {out['pooled']}"); print(f"by group: {out['by_group']}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
