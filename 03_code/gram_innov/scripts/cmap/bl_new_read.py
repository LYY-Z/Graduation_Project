"""12-13 baselines on the new footing (draft table for the coordinator; facts only, single seed each). For each trained model: dev big
classes (W dep strict cont, G1W_<KEY>_<blk>, dev() of p1_a3d_read.py) and the 10 teacher combinations (P1TW_<k>_<KEY>, mean), and the
differences to PLAIN-CONT (BPLC) and to BBASEX; MAS / MML (from BPHPX + 1500) also vs PHP-CONT (BPHPC, same start, plain continuation).
Teacher combinations of BBASEX = P1GW_<k>_BBASEX. The G1b method (3-seed mean, P1G03S2-4) is listed for orientation.
S2 (BS2RW) has dev lines only (tc NA). Checkpoint of each line checked against cm_models. Usage (from gram_innov): bl_new_read.py [--out results/p0/bl_new_read.json]"""
import json, os, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
CM = {l.split("|")[0]: l.strip().split("|") for l in open("scripts/cmap/cm_models.txt") if "|" in l}
def tcm(K):
    v = []
    for k, c, mc in CASES:
        f = f"results/ca/P1GW_{k}_BBASEX" if K == "BBASEX" else f"results/ca/P1TW_{k}_{K}"
        if not os.path.exists(f + ".json"): return None
        if K != "BBASEX": assert CM[K][4] in json.load(open(f + ".json"))["checkpoint"], f
        cont, g = rob(f); v += [float(cont[g == 0].mean()), float(cont[g == 1].mean())]
    return float(np.mean(v))
M = [("BBASEX", "new base (bbasex 14497)"), ("BPLC", "PLAIN-CONT (bbasex + 1500)"), ("BPLR", "PLR + 1500 from bbasex"), ("BPAN", "PAN + 1500 from bbasex"),
     ("BPKS", "Parkour-style distill + RL from bbasex"), ("BGSL", "GSL + 1500 from bbasex"), ("BS2RW", "S2 redistribution (no teacher)"),
     ("BPHPX", "PHP plain net, new footing +4500"), ("BRJAX", "RJA, new footing +4500"), ("BPAVX", "PAV, new footing +4500"),
     ("BPHPC", "PHP-CONT (BPHPX + 1500)"), ("BMAS", "MAS (BPHPX + 1500)"), ("BMML", "MML (BPHPX + 1500)")]
R = {}
for K, lab in M:
    d = dev(K, 1500); t = tcm(K)
    R[K] = dict(label=lab, dev=d, tc=t, ckpt=CM.get(K, ["", "", "", "", "model_14497.pt"])[4])
g = [dev(k, 1500) for k in ("P1G03S2", "P1G03S3", "P1G03S4")]; gt = [tcm(k) for k in ("P1G03S2", "P1G03S3", "P1G03S4")]
if all(g) and all(gt):
    R["G1B_M"] = dict(label="G1b method rho 0.3 (3-seed mean)", dev={c: float(np.mean([x[c] for x in g])) for c in g[0]}, tc=float(np.mean(gt)), ckpt="model_15996.pt")
CL = ["none", "k1", "k2", "k3", "k4"]
print(f"{'key':7s} {'ckpt':15s} " + " ".join(f"{c:>6s}" for c in CL) + "     tc | vs PLAIN-CONT (none..k4; tc) | vs BBASEX (none..k4; tc)")
for K, r in R.items():
    if not r["dev"]: print(f"{K:7s} evals incomplete"); continue
    s = f"{K:7s} {r['ckpt']:15s} " + " ".join(f"{r['dev'][c]:6.3f}" for c in CL) + (f" {r['tc']:6.3f}" if r["tc"] is not None else "     NA")
    for ref in ("BPLC", "BBASEX") + (("BPHPC",) if K in ("BMAS", "BMML") else ()):
        q = R.get(ref)
        if q and q["dev"]:
            dd = {c: r["dev"][c] - q["dev"][c] for c in CL}; dt = r["tc"] - q["tc"] if r["tc"] is not None and q["tc"] is not None else None
            r.setdefault("diff", {})[ref] = dict(dev=dd, tc=dt)
            s += f" | {ref}: " + " ".join(f"{dd[c]:+.3f}" for c in CL) + (f"; {dt:+.3f}" if dt is not None else "; NA")
    print(s)
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1)
