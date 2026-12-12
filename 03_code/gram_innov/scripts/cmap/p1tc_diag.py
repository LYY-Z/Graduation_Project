"""12-12 diagnostic (诊断，不参与 G1 判定): method s1 / control s1 on the 10 teacher combinations at model_15000 / model_15500 / final,
with the specialists (P1GW_<k>_P1S<k>) and the base for reference. Same metric as p1tc.py. Usage (from gram_innov): p1tc_diag.py [--out f]"""
import json, os, re, sys
import numpy as np
CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
def load(j):
    f = os.path.join("results/ca", j)
    if not os.path.exists(f + ".json"):
        return None
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z:
        up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm)); g = np.asarray(z["fgrp"])
    ck = json.load(open(f + ".json"))["checkpoint"]
    lg = open(f"logs_console/ca/{j}.log", errors="replace").read()
    ok = bool(re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg))
    return [float(cont[g == 0].mean()), float(cont[g == 1].mean()), ck, ok]
src = {"M_500": "P1TD15000_{k}_P1M1", "C_500": "P1TD15000_{k}_P1C1", "M_1000": "P1TD15500_{k}_P1M1", "C_1000": "P1TD15500_{k}_P1C1",
       "M_1500": "P1TW_{k}_P1M1", "C_1500": "P1TW_{k}_P1C1", "spec": "P1GW_{k}_P1S{k}", "base": "P1GW_{k}_BBASEX"}
R = {}
for n, p in src.items():
    R[n] = {k: load(p.format(k=k)) for k, _, _ in CASES}
bad = [(n, k) for n in R for k in R[n] if R[n][k] is None or not R[n][k][3]]
print("missing or mirror-line problem:", bad)
mean = lambda n, k: (R[n][k][0] + R[n][k][1]) / 2 if R[n][k] else float("nan")
print("teacher | " + " | ".join(f"it{t}: M C M-C" for t in (500, 1000, 1500)) + " | spec base")
for k, c, mc in CASES + [("MEAN", "", "")]:
    ks = [x[0] for x in CASES] if k == "MEAN" else [k]
    v = {n: float(np.mean([mean(n, kk) for kk in ks])) for n in R}
    print(f"{k:4s} " + " | ".join(f"{v['M_%d' % t]:.3f} {v['C_%d' % t]:.3f} {v['M_%d' % t] - v['C_%d' % t]:+.3f}" for t in (500, 1000, 1500))
          + f" | {v['spec']:.3f} {v['base']:.3f}")
for n in R:
    print(n, sorted({R[n][k][2].split("/")[-2] + "/" + R[n][k][2].split("/")[-1] for k in R[n] if R[n][k]}))
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1)
