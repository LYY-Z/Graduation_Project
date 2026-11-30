"""Collect Table III-style normalized returns from eval logs.
Usage: python collect_eval.py <console_dir> <name> [<name> ...]   (name = eval suite short name, e.g. robust_rl_s1)
Normalized return = mean total reward / 30 (max 0.03 per step x 1000 steps)."""
import pathlib
import re
import sys

ID = ["id"]
NEAR = ["mass6", "slope5", "rough5", "backhip"]
FAR = ["mass9", "slope10", "rough10", "frozenall"]
pat = re.compile(r"Total rewards:\s*([-\d.]+)\s*\(([-\d.]+)\)")
apat = re.compile(r"Alpha:[\s\S]*?Mean:\s*([-\d.]+)")

d = pathlib.Path(sys.argv[1])
print("| 模型 | ID | 6 kg | 5° 坡 | 5 cm | 后髋 | 近 OOD 均值 | 9 kg | 10° 坡 | 10 cm | 随机冻结 | 远 OOD 均值 |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for name in sys.argv[2:]:
    vals, alphas = {}, {}
    for sc in ID + NEAR + FAR:
        f = d / f"eval_{name}_{sc}.log"
        if f.exists():
            t = f.read_text(errors="replace")
            m = pat.search(t)
            if m:
                vals[sc] = float(m.group(1)) / 30.0
            a = apat.search(t)
            if a:
                alphas[sc] = float(a.group(1))

    def cell(sc):
        return f"{vals[sc]:.2f}" if sc in vals else ""

    def mean(group):
        xs = [vals[s] for s in group if s in vals]
        return f"**{sum(xs) / len(xs):.2f}**" if len(xs) == len(group) else ""

    row = [name, cell("id")] + [cell(s) for s in NEAR] + [mean(NEAR)] + [cell(s) for s in FAR] + [mean(FAR)]
    print("| " + " | ".join(row) + " |")
    if alphas:
        print(f"<!-- {name} alpha mean: " + ", ".join(f"{k}={v:.3f}" for k, v in alphas.items()) + " -->")
