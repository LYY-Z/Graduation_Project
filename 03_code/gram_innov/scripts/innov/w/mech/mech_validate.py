"""Validate the force-feasibility model (mech_predict.py output) against the simulation results (12-05).
Usage: python mech_validate.py <pred.json> <results/w dir> [--mech]
Pre-registered decision rules (doc section 9):
  T1 ranking : Spearman(M_A, retention) over the 22 single/double conditions, per seed; pass if rho >= 0.7 on both seeds.
               retention = deploy-mode score / healthy score of the same seed (seed 1: 0.885, seed 2: 0.894 read from nominal.json).
  T2 direction: capability map, dead FL hip + dead RR hip pooled (60 cells minus the 4 cells vx=0,|vy|=0.2);
               measured bad cell = survival < 0.9 or progress < 0.6 x healthy progress of the same cell and seed;
               score = -m_A (cell margin); pass if AUC >= 0.75 on both seeds.
  T3 friction: model mu_min (smallest mu at which a dead thigh/calf leg can still carry >= 0.8 x M g / 4 robustly) must lie
               between the dynamic friction of the 0.3x level (0.18) and of the normal level (0.6) -> pass.
  T4 two faults: 18 double-fault conditions; measured unrecoverable = seed-mean retention < 0.5; predicted = M_A < 0.5;
               pass if accuracy >= 0.8.
"""
import glob
import json
import os
import sys

import numpy as np
from scipy.stats import rankdata, spearmanr

pred = json.load(open(sys.argv[1]))
D = sys.argv[2]
P = pred["cond"]
EP = 20.0


def J(p):
    return json.load(open(os.path.join(D, p)))


def bk(p, mode="gram"):
    return {k: v["ret"] for k, v in J(p)["modes"][mode]["by_kind"].items()}


SEEDS = {1: dict(nom="w_fault_s1/nominal.json", dead="w_fault_s1/dead.json", mech="wmech_fault_s1", multi="wmulti_fault_s1", cap="wcap_s1"),
         2: dict(nom="wmain_wfault_s2/nominal.json", dead="wmain_wfault_s2/dead.json", mech="wmech_wfault_s2", multi="wmulti_wfault_s2", cap="wcap_s2")}


def measured(seed):
    s = SEEDS[seed]; h = J(s["nom"])["modes"]["gram"]["norm_return_mean"]
    r = {}
    for k, v in bk(s["dead"]).items():
        r[k] = v / h
    for ex, tag in (("same", "legdead_samewheel"), ("diag", "legdead_otherwheel")):
        for k, v in bk(f"{s['mech']}/{tag}.json").items():
            r[f"{ex}_wheel+{k}"] = v / h
    for rel in ("diag", "side", "axle"):
        for k, v in bk(f"{s['multi']}/two_{rel}.json").items():
            r[f"two_{rel}_{k}"] = v / h
    return r, h


def auc(score, label):
    score, label = np.asarray(score, float), np.asarray(label, bool)
    if label.all() or (~label).all():
        return float("nan")
    rk = rankdata(score); n1 = label.sum(); n0 = (~label).sum()
    return float((rk[label].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def capmap(seed, tag):
    d = os.path.join(D, SEEDS[seed]["cap"]); z = np.load(f"{d}/{tag}.npz"); j = json.load(open(f"{d}/{tag}.json"))
    g = z["grid_cmd"]; T = EP - j["onset"] * 0.02; c = np.linalg.norm(g, axis=1)
    surv = z["gram_surv"]; prog = z["gram_sum_prog"] / T / c
    out = {}
    for vx in (-1, -0.5, 0, 0.5, 1):
        for vy in (-1, -0.6, -0.2, 0.2, 0.6, 1):
            m = (np.abs(g[:, 0] - vx) < 1e-3) & (np.abs(g[:, 1] - vy) < 1e-3)
            out[f"{vx:+.1f},{vy:+.1f}"] = (surv[m].mean(), prog[m].mean(), m.sum())
    return out


print("## T1 ranking")
names = [n for n in P if n != "healthy"]
rows = []
meas = {s: measured(s) for s in SEEDS}
for n in names:
    rows.append((n, P[n]["M_A"], P[n]["d0"], P[n].get("M_B", np.nan), meas[1][0].get(n), meas[2][0].get(n)))
print(f"healthy score: seed1 {meas[1][1]:.3f}, seed2 {meas[2][1]:.3f}; model healthy M_A {P['healthy']['M_A']:.3f} d0 {P['healthy']['d0']:.3f}")
print("| condition | M_A | d0 [g] | M_B | retention s1 | retention s2 |\n|---|---|---|---|---|---|")
for r in sorted(rows, key=lambda r: -r[1]):
    print(f"| {r[0]} | {r[1]:+.3f} | {r[2]:+.3f} | {r[3]:+.3f} | {r[4]:.3f} | {r[5]:.3f} |")
T1 = {}
for s in SEEDS:
    for key, idx in (("M_A", 1), ("d0", 2), ("M_B", 3)):
        x = [r[idx] for r in rows]; y = [r[3 + s] for r in rows]
        T1[(s, key)] = spearmanr(x, y).correlation
    print(f"seed {s}: Spearman M_A {T1[(s, 'M_A')]:+.3f} | d0 {T1[(s, 'd0')]:+.3f} | M_B {T1[(s, 'M_B')]:+.3f}  (n={len(rows)})")
print("T1 PASS" if all(T1[(s, "M_A")] >= 0.7 for s in SEEDS) else "T1 FAIL")

print("\n## T2 direction (dead hip capability map)")
for s in SEEDS:
    H = capmap(s, "healthy")
    sc = {"mA": [], "mB": []}; lab = []; per = {}
    for tag, leg in (("hipFL", "FL"), ("hipRR", "RR")):
        M = capmap(s, tag); cells = P["hip"]["variants"][leg]["cells"]
        ls, sa, sb = [], [], []
        for k, (sv, pv, n) in M.items():
            vx, vy = map(float, k.split(","))
            if vx == 0 and abs(vy) == 0.2:
                continue
            bad = (sv < 0.9) or (pv < 0.6 * H[k][1])
            ls.append(bad); sa.append(-cells[k]["mA"]); sb.append(-cells[k]["mB"])
        per[tag] = (auc(sa, ls), auc(sb, ls), int(np.sum(ls)), len(ls))
        lab += ls; sc["mA"] += sa; sc["mB"] += sb
    a, b = auc(sc["mA"], lab), auc(sc["mB"], lab)
    # controls (added after the pre-registered test, reported as diagnostics): a direction-blind score (healthy model cell
    # margin = |vy| only) and the same AUC restricted to |vy| >= 0.6 cells (only direction / vx can discriminate there)
    hc = P["healthy"]["cells"]; base, keep = [], []
    for tag in ("hipFL", "hipRR"):
        for k in capmap(s, tag):
            vx, vy = map(float, k.split(","))
            if vx == 0 and abs(vy) == 0.2:
                continue
            base.append(-hc[k]["mA"]); keep.append(abs(vy) >= 0.6)
    keep = np.array(keep); la = np.array(lab)
    print(f"seed {s}: control AUC of the direction-blind healthy margin {auc(base, lab):.3f}; "
          f"|vy|>=0.6 cells only: m_A {auc(np.array(sc['mA'])[keep], la[keep]):.3f}, m_B {auc(np.array(sc['mB'])[keep], la[keep]):.3f} "
          f"(bad {int(la[keep].sum())}/{int(keep.sum())})")
    print(f"seed {s}: pooled AUC m_A {a:.3f}, m_B {b:.3f} (bad {int(np.sum(lab))}/{len(lab)}); per map " +
          "; ".join(f"{t}: AUC_A {v[0]:.3f} AUC_B {v[1]:.3f} bad {v[2]}/{v[3]}" for t, v in per.items()))
    T1[(s, "T2")] = a
print("T2 PASS" if all(T1[(s, "T2")] >= 0.75 for s in SEEDS) else "T2 FAIL")
for leg in ("FL", "RR"):
    c = P["hip"]["variants"][leg]["cells"]
    print(f"model cell margin m_A, dead {leg} hip (rows vx, cols vy -1..1):")
    for vx in (-1, -0.5, 0, 0.5, 1):
        print("  ", " ".join(f"{c[f'{vx:+.1f},{vy:+.1f}']['mA']:+.2f}" for vy in (-1, -0.6, -0.2, 0.2, 0.6, 1)),
              "| m_B", " ".join(f"{c[f'{vx:+.1f},{vy:+.1f}']['mB']:+.3f}" for vy in (-1, -0.6, -0.2, 0.2, 0.6, 1)))
# other maps: model F_A / measured survival
for tag, cn in (("thigh", "thigh"), ("calf", "calf"), ("calf_diag", "two_diag_calf")):
    for s in SEEDS:
        M = capmap(s, tag)
        print(f"map {tag} seed {s}: measured mean surv {np.mean([v[0] for v in M.values()]):.3f}, bad cells "
              f"{sum((v[0] < 0.9) for v in M.values())}/30; model M_A {P[cn]['M_A']:+.3f} F_A {P[cn]['F_A']:.2f}")

print("\n## T3 friction")
for s in SEEDS:
    m = SEEDS[s]["mech"]
    for lvl, tl, tn in (("1.0", "legdead", None), ("0.3", "legdead_fric03", "nom_fric03"), ("0.1", "legdead_fric01", "nom_fric01")):
        h = J(f"{m}/{tn}.json")["modes"]["gram"]["norm_return_mean"] if tn else measured(s)[1]
        b = bk(f"{m}/{tl}.json")
        sv = {k: v["surv"] for k, v in J(f"{m}/{tl}.json")["modes"]["gram"]["by_kind"].items()}
        print(f"seed {s} friction x{lvl}: healthy {h:.3f}; retention " + ", ".join(f"{k} {v / h:.3f} (surv {sv[k]:.2f})" for k, v in b.items()))
if "mu_min" in pred:
    print("model mu_min (FL, RL):", json.dumps(pred["mu_min"]))
    for k in ("thigh", "calf"):
        for mode in ("free", "nominal"):
            v = [x for x in pred["mu_min"][k][mode].values()]
            ok = all(x is not None and 0.18 < x <= 0.6 for x in v)
            print(f"  {k} {mode}: {v} -> {'consistent' if ok else 'inconsistent'} with loss between 0.3x and 1.0x")
if "sens" in pred:
    for mu, r in pred["sens"].items():
        hh = r["healthy"]["M_A"]
        print(f"model {mu}: healthy M_A {hh:+.3f} d0 {r['healthy']['d0']:+.3f}; " +
              ", ".join(f"{k} M_A {v['M_A']:+.3f} d0 {v['d0']:+.3f}" for k, v in r.items() if k not in ("healthy", "healthy_cells")))

print("\n## T4 two faults")
dbl = [n for n in names if n.startswith(("same_", "diag_", "two_"))]
cor = 0
print("| condition | M_A | pred unrecoverable | retention mean | measured unrecoverable |\n|---|---|---|---|---|")
for n in dbl:
    rm = (meas[1][0][n] + meas[2][0][n]) / 2
    pu, mu_ = P[n]["M_A"] < 0.5, rm < 0.5
    cor += pu == mu_
    print(f"| {n} | {P[n]['M_A']:+.3f} | {'yes' if pu else 'no'} | {rm:.3f} | {'yes' if mu_ else 'no'} |")
print(f"T4 accuracy {cor}/{len(dbl)} = {cor / len(dbl):.2f} ->", "PASS" if cor / len(dbl) >= 0.8 else "FAIL")
