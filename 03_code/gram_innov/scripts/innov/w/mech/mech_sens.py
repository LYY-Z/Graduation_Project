"""Sensitivity summary (12-05): T1 Spearman, T2 AUC, T4 accuracy for several prediction files.
Files with only part of the conditions (e.g. the dead-hip variant) are merged into the primary file.
Usage: python mech_sens.py <results/w dir> <primary.json> label=file.json [label=file.json ...]"""
import json
import subprocess
import sys
import tempfile

D, prim = sys.argv[1], sys.argv[2]
base = json.load(open(prim))
for arg in [f"primary={prim}"] + sys.argv[3:]:
    lab, f = arg.split("=", 1)
    p = json.load(open(f))
    m = json.loads(json.dumps(base)); m["cond"].update(p["cond"])
    if "healthy" in p["cond"]:
        m["cond"]["healthy"] = p["cond"]["healthy"]
    tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(m, tf); tf.close()
    out = subprocess.run([sys.executable, "mech_validate.py", tf.name, D], capture_output=True, text=True).stdout
    keep = [l for l in out.splitlines() if l.startswith(("seed 1: Spearman", "seed 2: Spearman", "seed 1: pooled", "seed 2: pooled", "T4 accuracy", "T1 ", "T2 "))]
    print(f"### {lab} ({p['settings']})")
    print("\n".join(keep)); print()
