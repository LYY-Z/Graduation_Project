"""12-13 §7.61 12-A readout (plan item 12, "审稿后改定" + "复审后再改定"; rules written before the results). Single seed.
Arms: fixed beta, no cap: P1FBL / P1FBM / P1FBH = beta x s~/3, s~, 3 s~ (s~ = 0.1093). Control = mean of control seeds 1-4 (P1C1..P1C4)
at it 1500, as the G1b side arms. gain = teacher-combination mean - control; dev big classes none / k1..k4 minus control.
Per arm: gain < 0.144 -> "not usable (gain insufficient)"; else worst class >= -0.03 -> "usable"; worst in [-0.045, -0.03) ->
"unreadable" (not counted in k); worst < -0.045 -> "not usable (cost)". k = number of usable arms, m = unreadable.
Conclusion: k = 3 -> "fixed small beta is equally usable; the cap is a tuning-free implementation"; k <= 1 -> "the usable window of fixed
beta is narrower than that of the cap (only for these three values)"; k = 2 -> as is; "of which m arms unreadable" appended.
Reference (stated in the plan): the cap is usable at rho 0.1 and 0.3. Usage (from gram_innov): g12a_read.py [--out results/p0/g12a_read.json]"""
import json, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
mean = lambda d: float(np.mean(list(d.values())))
C = [(tc(k, 1500), dev(k, 1500)) for k in ("P1C1", "P1C2", "P1C3", "P1C4")]
ct = float(np.mean([mean(t) for t, _ in C])); cd = {c: float(np.mean([d[c] for _, d in C])) for c in C[0][1]}
out = {"rules": __doc__, "control": dict(tc=ct, dev=cd), "arms": {}}; k = m = 0; miss = []
for K, beta in (("P1FBL", 0.03643), ("P1FBM", 0.1093), ("P1FBH", 0.3279)):
    t, d = tc(K, 1500), dev(K, 1500)
    if not (t and d): miss.append(K); continue
    g = mean(t) - ct; dd = {c: d[c] - cd[c] for c in d}; w = min(dd.values())
    lab = ("not usable (gain insufficient)" if g < 0.144 else "usable" if w >= -0.03 else "unreadable" if w >= -0.045 else "not usable (cost)")
    k += lab == "usable"; m += lab == "unreadable"
    out["arms"][K] = dict(beta=beta, gain=g, dev_minus_ctrl=dd, worst=w, label=lab)
    print(f"{K} beta {beta:<7} gain {g:+.3f} | " + " ".join(f"{c} {v:+.3f}" for c, v in dd.items()) + f" | {lab}")
if miss: print("evals incomplete:", miss)
else:
    r = ("fixed small beta is equally usable; the cap is a tuning-free implementation" if k == 3 else
         "the usable window of fixed beta is narrower than that of the cap (only for these three values)" if k <= 1 else "k = 2: reported as is")
    out.update(k=k, m=m, conclusion=r + (f"; of which {m} arm(s) unreadable" if m else "")); print(f"k = {k}, m = {m} -> {out['conclusion']}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
