"""12-13 plan item 13-A, superset part brought forward (coordinator): all one-motor-more supersets of the 4 teachers with <= 3 dead motors,
own side only. Teachers P1SbFL 8+12, P1SaFL 4+8, P1Sm 1+6+13, P1Sf 4+8+11 (model_15996). 14 + 14 + 13 + 13 = 54 combinations.
Eval lines (one per teacher x model; every combination 500 robots in the same line; W cell, dep mode, true fault flags = the dev-set
eval env of ca_jobs_g1_template.txt): SUPW_<t>_<KEY>, models: the teacher, BBASEX (model_14497), control P1C1, G1b method P1G03S2.
Same line except the model -> same robots.
Readout per combination: n, cont of each model, teacher - BBASEX, teacher - control (mean of P1C1-4), teacher - method (mean of
P1G03S2-4), method - control, binomial SEs. Lists L / L* mechanically (plan item 14, 审稿后改定 B3 + 复审补充). Numbers only.
Usage (from gram_innov): p1_reach_sup.py jobs              -> job lines on stdout
                         p1_reach_sup.py [--out results/p0/p1_reach_sup.json]"""
import json, os, sys
import numpy as np
TE = {"bFL": ("P1SbFL", "8+12"), "aFL": ("P1SaFL", "4+8"), "m": ("P1Sm", "1+6+13"), "f": ("P1Sf", "4+8+11")}
CK = {"BBASEX": "model_14497.pt"}
ENV = ("GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 W_P0_PASSIVE=0.2,0.5 W_DET=1 W_DET_STAT=cusum W_DET_H=20 "
       "W_DET_NOISE=0.05 W_DET_LAG=2 W_DET_MLAG=2 W_DET_SIGMA=0.05 W_DET_SEED=1 W_P0_DEPDET=1")
NPER = 500
sup = lambda c: ["+".join(str(x) for x in sorted(set(map(int, c.split("+"))) | {m})) for m in range(16) if m not in set(map(int, c.split("+")))]
CTRL = ["P1C1", "P1C2", "P1C3", "P1C4"]; METH = ["P1G03S2", "P1G03S3", "P1G03S4"]
models = lambda t: [TE[t][0], "BBASEX"] + CTRL + METH
EXTRA = ["P1C2", "P1C3", "P1C4", "P1G03S3", "P1G03S4"]   # added 12-13 (coordinator item 14 step 1)
if len(sys.argv) > 1 and sys.argv[1] in ("jobs", "jobs_extra"):
    for t, (K, c) in TE.items():
        S = sup(c)
        for M in (models(t) if sys.argv[1] == "jobs" else EXTRA):
            print(f"SUPW_{t}_{M}|ca|{M}|{NPER * len(S)}|{ENV} W_DMASK=grp:{';'.join(S)}|--checkpoint {CK.get(M, 'model_15996.pt')}|dep")
    sys.exit(0)


def load(jid, M):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): return None
    ck = json.load(open(f + ".json"))["checkpoint"]; assert ck.endswith(CK.get(M, "model_15996.pt")), (jid, ck)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"]), ck.split("/")[-2]


v = lambda p, n: p * (1 - p) / n
# 12-13 plan item 14 (审稿后改定 B3 + 复审补充): ctrl = mean of P1C1-4, meth = mean of P1G03S2-4 (same robots). SE of a mean of m models
# = sqrt(sum var_j) / m (binomial var_j = p_j (1 - p_j) / n). L = supersets with teacher - ctrl >= +0.10; L* = those of L with
# teacher - meth >= +0.10. A superset that is another teacher's own combination (any of the 5 teachers, incl. 3+4+6+11) or its mirror
# goes to that teacher and is not listed; a superset reached by two teachers goes to the one with the larger teacher - ctrl.
OWN5 = {"8+12", "4+8", "3+4+6+11", "1+6+13", "4+8+11"}
MIRM = {0: 1, 1: 0, 2: 3, 3: 2}
mirc = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIRM[a % 4] for a in map(int, c.split("+"))))
OWNM = OWN5 | {mirc(c) for c in OWN5}
out, miss = {}, []
for t, (K, c) in TE.items():
    S = sup(c); D = {}
    for M in models(t):
        r = load(f"SUPW_{t}_{M}", M)
        if r is None: miss.append(f"SUPW_{t}_{M}"); continue
        D[M] = r
    if len(D) < len(models(t)): continue
    rows = {}
    for i, s in enumerate(S):
        n = int((D[K][1] == i).sum()); assert all(int((D[M][1] == i).sum()) == n for M in D), (t, s)
        p = {M: float(D[M][0][D[M][1] == i].mean()) for M in D}
        pc, pm = float(np.mean([p[M] for M in CTRL])), float(np.mean([p[M] for M in METH]))
        sc = float(np.sqrt(sum(v(p[M], n) for M in CTRL)) / len(CTRL)); sm = float(np.sqrt(sum(v(p[M], n) for M in METH)) / len(METH))
        rows[s] = dict(n=n, teacher=p[K], bbasex=p["BBASEX"], ctrl=pc, meth=pm, per_model=p,
                       t_b=p[K] - p["BBASEX"], se_t_b=float(np.sqrt(v(p[K], n) + v(p["BBASEX"], n))),
                       t_c=p[K] - pc, se_t_c=float(np.sqrt(v(p[K], n) + sc ** 2)),
                       t_m=p[K] - pm, se_t_m=float(np.sqrt(v(p[K], n) + sm ** 2)),
                       m_c=pm - pc, se_m_c=float(np.sqrt(sm ** 2 + sc ** 2)), other_teacher=s in OWNM)
    out[t] = dict(teacher=K, own=c, rundirs={M: D[M][2] for M in D}, combos=rows, n_combos=len(rows))
# lists
cand = {}
for t, e in out.items():
    for s, r in e["combos"].items():
        if r["t_c"] >= 0.10 and not r["other_teacher"]:
            cand.setdefault(s, []).append((r["t_c"], t))
owner = {s: max(v_)[1] for s, v_ in cand.items()}
for t, e in out.items():
    rows = e["combos"]
    L = [s for s in rows if owner.get(s) == t]
    Ls = [s for s in L if rows[s]["t_m"] >= 0.10]
    e.update(L=L, Lstar=Ls, reach_raw=[s for s, r in rows.items() if r["t_c"] >= 0.10],
             given_to_other=[s for s, r in rows.items() if r["t_c"] >= 0.10 and not r["other_teacher"] and owner.get(s) != t],
             other_teacher_combo=[s for s, r in rows.items() if r["other_teacher"]],
             worse_le_m010=[s for s, r in rows.items() if r["t_c"] <= -0.10],
             share_reach=sum(r["t_c"] >= 0.10 for r in rows.values()) / len(rows), share_worse=sum(r["t_c"] <= -0.10 for r in rows.values()) / len(rows))
    print(f"== {e['teacher']} ({e['own']}): {len(rows)} supersets; teacher - ctrl4 >= +0.10: {len(e['reach_raw'])} ({e['share_reach']:.2f}); "
          f"<= -0.10: {len(e['worse_le_m010'])} ({e['share_worse']:.2f})")
    print("   combo        n   teacher bbasex ctrl4  meth3 | t-b (SE)        t-c4 (SE)       t-m3 (SE)       m3-c4 (SE)")
    for s, r in rows.items():
        tag = " [other teacher's combo]" if r["other_teacher"] else (" [L*]" if s in Ls else (" [L]" if s in L else (" [to other teacher]" if s in e["given_to_other"] else "")))
        print(f"   {s:11s} {r['n']:4d}  {r['teacher']:.3f}  {r['bbasex']:.3f}  {r['ctrl']:.3f}  {r['meth']:.3f} | {r['t_b']:+.3f} ({r['se_t_b']:.3f})  "
              f"{r['t_c']:+.3f} ({r['se_t_c']:.3f})  {r['t_m']:+.3f} ({r['se_t_m']:.3f})  {r['m_c']:+.3f} ({r['se_m_c']:.3f}){tag}")
    print(f"   L ({len(L)}): {L}\n   L* ({len(Ls)}): {Ls}\n   given to another teacher: {e['given_to_other']}; other teacher's own combo: {e['other_teacher_combo']}")
if miss: print("MISSING:", miss)
if out:
    allL = [s for e in out.values() for s in e["L"]]; allLs = [s for e in out.values() for s in e["Lstar"]]
    # distinctness needed by GRAM_TEACH_LIST: no list combo may equal a teacher set / mirror or the mirror of another list combo
    clash = sorted({s for s in allL if mirc(s) in allL or s in OWNM})
    out["ALL"] = dict(n_L=len(allL), n_Lstar=len(allLs), L_ge_12=len(allL) >= 12, Lstar_ge_8=len(allLs) >= 8, clash=clash,
                      teach_list=";".join(f"{e['own']}=" + ",".join(e["L"]) for e in out.values() if e["L"]),
                      upw_list=";".join(allL))
    print("ALL:", {k: v_ for k, v_ in out["ALL"].items() if k not in ("teach_list", "upw_list")})
    print("GRAM_TEACH_LIST=" + out["ALL"]["teach_list"]); print("GRAM_TEACH_UPW_LIST=" + out["ALL"]["upw_list"])
out["missing"] = miss
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
