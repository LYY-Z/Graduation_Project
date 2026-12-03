"""Summarize results/x/<name>/<scenario>.json into markdown tables. Usage: python summ_x.py <results/x> [prefix ...]"""
import json
import os
import sys

B = sys.argv[1]; pref = sys.argv[2:] or [""]
ORDER = ["nominal", "fault0", "mass6", "mass9", "fz60", "fz90", "fy40", "fxm40", "offc", "slope10", "fric002"]
for name in sorted(os.listdir(B)):
    if not any(name.startswith(p) for p in pref):
        continue
    d = os.path.join(B, name); rows = {}
    for f in os.listdir(d):
        if f.endswith(".json"):
            j = json.load(open(os.path.join(d, f)))
            rows[f[:-5]] = {m: (v["norm_return_mean"], v["survival_rate"]) for m, v in j["modes"].items()}
    modes = sorted({m for r in rows.values() for m in r})
    print(f"\n### {name}\n\n| scenario | " + " | ".join(modes) + " |\n|---|" + "---|" * len(modes))
    for sc in ORDER + sorted(set(rows) - set(ORDER)):
        if sc in rows:
            print(f"| {sc} | " + " | ".join(f"{rows[sc][m][0]:.3f} ({rows[sc][m][1]*100:.0f}%)" if m in rows[sc] else "-" for m in modes) + " |")
