"""12-11 P0-2 mirror check (master_plan_v3 B1 two-level rule) from a p0_metric.py --out json of the W_P0_MIRPAIR jobs.
Usage: p0_mirror.py <p0_sets.json> <p0_metric_out.json> [--metric cont_strict]
For each of the 20 pairs: value of member A, value of member M(A), signed difference A - M(A).
Rule (1): |mean of the 20 signed differences| <= 0.01.  Rule (2): pairs with |difference| > 0.03 -> re-evaluate with another
evaluation seed and 4000 robots; still > 0.03 -> that pair fails.  (1) fails or >= 2 pairs fail -> check the code."""
import argparse
import json

import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("sets"); ap.add_argument("met"); ap.add_argument("--metric", default="cont_strict")
a = ap.parse_args()
o = json.load(open(a.sets)); m = json.load(open(a.met))
cl = {c["id"]: c for c in o["classes"]}
pc = m["per_class"][a.metric]; nrob = m["robots_per_class"]
d = []
for i in o["mirror_check_pairs"]:
    A, B = ("+".join(map(str, x)) for x in cl[i]["members"][:2])
    va, vb = pc[A], pc[B]; d.append(va - vb)
    print(f"{A:>14} {va:.3f} ({nrob[A]})  {B:>14} {vb:.3f} ({nrob[B]})  diff {va - vb:+.3f}{'  > 0.03 -> re-evaluate' if abs(va - vb) > 0.03 else ''}")
d = np.array(d)
print(f"metric {a.metric}; checkpoints {m['checkpoints']}; pairs {len(d)}; mean signed diff {d.mean():+.4f} "
      f"-> rule (1) {'PASS' if abs(d.mean()) <= 0.01 else 'FAIL'}; pairs over 0.03: {int((np.abs(d) > 0.03).sum())}; "
      f"mean |diff| {np.abs(d).mean():.4f}")
