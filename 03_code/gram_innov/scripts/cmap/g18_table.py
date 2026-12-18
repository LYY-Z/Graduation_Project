"""12-14 item 18 side-by-side table, rewritten for master_plan_v3 item 24 (final list; coordinator 04:49). Old version kept as
g18_table.py.bak_20261214v24 (R18PH / AUG / MLO list). Facts only, single seed, description, no rule.
"Ours" rows: R18LS (official behaviour = original gram_ppo clipping, only the first minibatch clipped) and R18LSC (same + GRAM_CLIP_FIX=1,
every minibatch clipped, max norm 1.0); reference: R18PHC (plain net, CLIP_FIX). All from scratch under the new conditions.
Metric: dev big classes (none, k1..k4; 9 blocks G1W_<KEY>_<blk>, W cell, dep, strict cont; dev() of p1_a3d_read.py, paired with
D1W_BBASEX_*xa) and tc = mean of the 10 teacher combinations (P1TW_<k>_<KEY>, 5 lines x direct / mirror; BBASEX = P1GW_<k>_BBASEX,
tcm() as bl_new_read.py). Every line's json checkpoint is checked to be model_<n>.pt of the key's point.
Points: R18LS / R18LSC 1000 2500 5000 10000 13000 14499; R18PHC 5000 9999. Literature arms: placeholder rows only.
Missing values: "queued" = some line in ca_jobs_d1c.txt / some json present but not all; "not queued" = no eval line at all.
12-14 §7.75 ruling 4: end-segment gains and the continuation rule (backup .bak_20261214seg).
Usage (from gram_innov): g18_table.py [--out f] [--selftest]"""
import json, os, sys
import numpy as np
sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])
sys.argv = sys.argv_
CL = ("none", "k1", "k2", "k3", "k4")
QTXT = open("scripts/cmap/ca_jobs_d1c.txt").read() if os.path.exists("scripts/cmap/ca_jobs_d1c.txt") else ""
# 12-14 reviewer item 4: literature arms (g24lit.sh). (key, point, plain net?, label). Reference = R18PHC for plain-net arms, R18LSC for
# shared-leg arms; base = R18LSC (main base). Point pairs: 4999 -> R18PHC5000 / R18LSC5000; 5000 -> 5000; 9999 -> R18PHC9999 / R18LSC10000.
LIT = [("R18AUG", 4999, True, "Mittal 等，只增广（镜像损失 0）"), ("R18MML", 4999, True, "只加镜像损失（rsl_rl，系数 4）"),
       ("R18YU", 4999, True, "Yu 等 2018 完整（镜像损失 + 助力课程）"), ("R18PANC", 4999, False, "TOPPO 的两个组件（共用腿）"),
       ("R18RJMm", 5000, True, "Kim 等 +Masking（按论文描述实现）"), ("R18RJMm", 9999, True, "Kim 等 +Masking（按论文描述实现）"),
       ("R18PLRC", 5000, False, "PLR（集合间均匀；先验与基础不同，仅附注）"), ("R18PLRC", 9999, False, "PLR（集合间均匀；先验与基础不同，仅附注）"),
       ("R18PLRK", 5000, False, "PLR（按坏电机个数分层，共用腿）"), ("R18PLRK", 9999, False, "PLR（按坏电机个数分层，共用腿）")]   # 12-14 22:3x coordinator: R18PLRK rows; R18PLRC relabelled
NOREAD = 0.05   # |difference| < 0.05 -> "读不出"
# 12-14 §7.75 reviewer ruling 4: end-segment gain (last two checkpoints) per method next to ours (R18LSC) over the same iterations, and the
# continuation rule fixed in advance. Segments: 5000-it arms 2500 -> 4999 (2499 it); 10000-it arms 5000 -> 9999 (4999 it); ours R18LSC
# 2500 -> 5000 / 5000 -> 10000. Gains are scaled to "per 2500 it" (x 2500 / segment length). Rule (coordinator / reviewer 14:3x), per quantity q in k1..k4 only (none and tc listed only, never trigger):
# continue the method to the base's total iterations iff for some q: gain_q > 0.02 per 2500 it AND (R18LSC - method)_q at the same
# (last) point < 0.10; otherwise report only.
SEG = {"R18AUG": (2500, 4999), "R18MML": (2500, 4999), "R18YU": (2500, 4999), "R18PANC": (2500, 4999), "R18RJMm": (5000, 9999), "R18PLRC": (5000, 9999), "R18PLRK": (5000, 9999)}
OURSEG = {4999: (2500, 5000), 9999: (5000, 10000)}
GTHR, DTHR, QS = 0.02, 0.10, ("none", "k1", "k2", "k3", "k4", "tc")
RULEQ = ("k1", "k2", "k3", "k4")   # gap = ours (R18LSC same iteration) - method < 0.10, method ahead included


def qv(K, q):
    r = P.get(K)
    if not r: return None
    if q == "tc": return r["tc"]
    return r["dev"][q] if r["dev"] else None


def endseg(k):
    """per quantity: (method gain per 2500, ours gain per 2500, R18LSC - method at last point); and the rule verdict"""
    a, b = SEG[k]; oa, ob = OURSEG[b]; rows, cont, pend = {}, False, False
    for q in QS:
        m0, m1, o0, o1 = qv(f"{k}{a}", q), qv(f"{k}{b}", q), qv(f"R18LSC{oa}", q), qv(f"R18LSC{ob}", q)
        if None in (m0, m1, o0, o1): rows[q] = None; pend = True; continue
        g = (m1 - m0) * 2500 / (b - a); go = (o1 - o0) * 2500 / (ob - oa); d = o1 - m1
        rows[q] = (g, go, d); cont |= (q in RULEQ and round(g, 3) > GTHR and round(d, 3) < DTHR)
    return rows, ("continue to the base total" if cont else ("pending" if pend else "report only"))
LITPT = lambda n: 10000 if n == 9999 else 5000


def ref_of(n, plain):
    return f"R18PHC{9999 if n == 9999 else 5000}" if plain else f"R18LSC{LITPT(n)}"


def dif2(a, b):
    """a - b per class with the 0.05 rule; None parts -> pending"""
    A, B = P.get(a), P.get(b)
    if not A or not B: return "(missing)"
    f = lambda x: f"{x:+.3f}" + ("(读不出)" if abs(round(x, 3)) < NOREAD else "")
    s = " ".join(f"{c} {f(A['dev'][c] - B['dev'][c])}" for c in CL) if A["dev"] and B["dev"] else "dev (pending)"
    t = f"tc {f(A['tc'] - B['tc'])}" if A["tc"] is not None and B["tc"] is not None else "tc (pending)"
    return f"{s} | {t}"


def ck_ok(f, n):
    return f"model_{n}.pt" in json.load(open(f + ".json")).get("checkpoint", "")


def state(ids):
    have = sum(os.path.exists(f"results/ca/{i}.json") for i in ids)
    if have == len(ids): return "done"
    if have or any(f"\n{i}|" in "\n" + QTXT for i in ids): return f"queued ({have}/{len(ids)} done)"
    return "not queued"


def devk(K, n):
    ids = [f"G1W_{K}_{b}" for b in BL]; s = state(ids)
    if s != "done": return None, s
    for i in ids: assert ck_ok(f"results/ca/{i}", n), i
    return dev(K, 1500), s


def tck(K, n):
    if K == "BBASEX":
        ids = [f"P1GW_{k}_BBASEX" for k, _, _ in CASES]
    else:
        ids = [f"P1TW_{k}_{K}" for k, _, _ in CASES]
    s = state(ids)
    if s != "done": return None, s
    v = []
    for i in ids:
        f = f"results/ca/{i}"
        if K != "BBASEX": assert ck_ok(f, n), i
        cont, g = rob(f); v += [float(cont[g == 0].mean()), float(cont[g == 1].mean())]
    return float(np.mean(v)), s


P = {}
bd = dev("BBASEX", 1500)   # D1W_BBASEX_<blk>xa (model_14497)
bt, _ = tck("BBASEX", 14497)
P["BBASEX"] = dict(dev=bd, tc=bt, sd="done", st="done" if bt is not None else "missing")
PTS = [("R18LS", n) for n in (1000, 2500, 5000, 10000, 13000, 14499)] + [("R18LSC", n) for n in (1000, 2500, 5000, 10000, 13000, 14499)] + \
      [("R18PHC", n) for n in (5000, 9999)]
for m, n in PTS + [(k, n) for k, n, _, _ in LIT] + [(k, v[0]) for k, v in SEG.items() if (k, v[0]) not in [(x, y) for x, y, _, _ in LIT]]:
    K = f"{m}{n}"; d, sd = devk(K, n); t, st = tck(K, n); P[K] = dict(dev=d, tc=t, sd=sd, st=st)


def fmt(r):
    a = " ".join(f"{r['dev'][c]:.3f}" for c in CL) if r["dev"] else f"dev {r['sd']}"
    b = f"tc {r['tc']:.3f}" if r["tc"] is not None else f"tc {r['st']}"
    return f"{a} | {b}"


def dif(a, b):
    A, B = P.get(a), P.get(b)
    if not A or not B: return "(missing)"
    s = " ".join(f"{c} {A['dev'][c] - B['dev'][c]:+.3f}" for c in CL) if A["dev"] and B["dev"] else "dev (pending)"
    t = f"tc {A['tc'] - B['tc']:+.3f}" if A["tc"] is not None and B["tc"] is not None else "tc (pending)"
    return f"{s} | {t}"


def main():
    print("== absolute (dev none k1 k2 k3 k4 | tc of 10 teacher combinations); W dep strict cont; single seed")
    print(f"{'BBASEX':12s} {fmt(P['BBASEX'])}")
    for m, n in PTS: print(f"{m + str(n):12s} {fmt(P[m + str(n)])}")
    print("   note R18LS (observation only, cause not verified): training reward collapsed at it 10600-11300 (100-it mean 11.1 -> 2.2, back to"
          " ~10 by 11500) and declined again from ~13000 (9.9 -> 4.3 at 14499); paper reading at 14499, 13000 listed")
    print("== ours: R18LSC (clip fixed) - R18LS (official behaviour), same iteration")
    for n in (1000, 2500, 5000, 10000, 13000, 14499): print(f"  @{n:<6d} {dif(f'R18LSC{n}', f'R18LS{n}')}")
    print("== each - BBASEX (description; BBASEX = old 10000 + new 4500 it, not from scratch)")
    for m, n in PTS: print(f"  {m + str(n):12s} {dif(m + str(n), 'BBASEX')}")
    print("== reference R18PHC (plain net, clip fixed): R18LSC - R18PHC, R18LS - R18PHC")
    for n, nn in ((5000, 5000), (10000, 9999)):
        print(f"  R18LSC{n} - R18PHC{nn}: {dif(f'R18LSC{n}', f'R18PHC{nn}')}")
        print(f"  R18LS{n}  - R18PHC{nn}: {dif(f'R18LS{n}', f'R18PHC{nn}')}")
    print("== literature arms (g24lit.sh; from scratch, new conditions, CLIP_FIX); |d| < 0.05 -> 读不出; single seed")
    for k, n, plain, lab in LIT:
        K = f"{k}{n}"; r = ref_of(n, plain); b = f"R18LSC{LITPT(n)}"
        print(f"  {K:12s} {lab}: {fmt(P[K])}")
        print(f"     方法 - 其参照 ({K} - {r}): {dif2(K, r)}")
        print(f"     我们的基础 - 它 ({b} - {K}): {dif2(b, K)}")
    print(f"== end-segment gain per 2500 it (method | ours R18LSC same iterations) and R18LSC - method at the last point; continuation rule: "
          f"some q in k1..k4 with gain > {GTHR} AND gap (ours - method) < {DTHR} on the same q; tc description only")
    for k in SEG:
        a, b = SEG[k]; oa, ob = OURSEG[b]; rows, v = endseg(k)
        print(f"  {k} {a}->{b} (ours {oa}->{ob}): " + " ".join(
            f"{q} " + (f"{r[0]:+.3f}|{r[1]:+.3f} gap {r[2]:+.3f}" if r else "(pending)") for q, r in rows.items()) + f"  => {v}")
    if "--out" in sys.argv: json.dump(P, open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1)


if "--selftest" in sys.argv:
    # (1) BBASEX values equal the recorded §7.69 row; (2) dev of R18LS1000 / R18LSC2500 equal gate_ls_read output (§7.70);
    # (3) differences are computed from the same dicts; (4) a key with no lines reports "not queued".
    exp = {"none": .958, "k1": .903, "k2": .749, "k3": .462, "k4": .219}
    ok = all(abs(P["BBASEX"]["dev"][c] - exp[c]) < 5e-4 for c in CL) and abs(P["BBASEX"]["tc"] - .449) < 5e-4; print("T1 BBASEX = §7.69", ok)
    g1 = {"none": .939, "k1": .791, "k2": .582, "k3": .309, "k4": .139}; g2 = {"none": .957, "k1": .894, "k2": .729, "k3": .436, "k4": .192}
    o2 = all(abs(P["R18LS1000"]["dev"][c] - g1[c]) < 5e-4 for c in CL) and all(abs(P["R18LSC2500"]["dev"][c] - g2[c]) < 5e-4 for c in CL); print("T2 gate values", o2)
    o3 = dif("R18LSC2500", "R18LS2500").startswith("none +0.021"); print("T3 diff", o3, dif("R18LSC2500", "R18LS2500"))
    o4 = state(["P1TW_bFL_ZZNOKEY"]) == "not queued"; print("T4 not queued", o4)
    # (5) reference mapping and the 0.05 rule
    o5 = ref_of(4999, True) == "R18PHC5000" and ref_of(9999, True) == "R18PHC9999" and ref_of(4999, False) == "R18LSC5000" and \
        ref_of(9999, False) == "R18LSC10000" and ref_of(5000, True) == "R18PHC5000"
    P["_A"] = dict(dev={c: .5 for c in CL}, tc=.5); P["_B"] = dict(dev={"none": .5, "k1": .45, "k2": .451, "k3": .56, "k4": .549}, tc=.3)
    d5 = dif2("_A", "_B"); o5 = o5 and d5 == "none +0.000(读不出) k1 +0.050 k2 +0.049(读不出) k3 -0.060 k4 -0.049(读不出) | tc +0.200"
    print("T5 reference map and 0.05 rule", o5, d5)
    # (6) end-segment gain and continuation rule on synthetic rows
    for K, v in (("R18AUG2500", .40), ("R18AUG4999", .43), ("R18MML2500", .40), ("R18MML4999", .41), ("R18RJMm5000", .30), ("R18RJMm9999", .35)):
        P[K] = dict(dev={c: v for c in CL}, tc=v)
    for K, v in (("R18LSC2500", .45), ("R18LSC5000", .50), ("R18LSC10000", .55)): P[K] = dict(dev={c: v for c in CL}, tc=v)
    r1, v1 = endseg("R18AUG"); r2, v2 = endseg("R18MML"); r3, v3 = endseg("R18RJMm")
    o6 = abs(r1["k1"][0] - .03 * 2500 / 2499) < 1e-9 and abs(r1["k1"][1] - .05) < 1e-9 and abs(r1["k1"][2] - .07) < 1e-9 and v1 == "continue to the base total"
    o6 = o6 and v2 == "report only" and abs(r3["tc"][0] - .05 * 2500 / 4999) < 1e-9 and abs(r3["tc"][1] - .025) < 1e-9 and abs(r3["tc"][2] - .20) < 1e-9 and v3 == "report only"
    P["R18PANC2500"] = dict(dev=None, tc=None); _, v4 = endseg("R18PANC"); o6 = o6 and v4 == "pending"
    # (7) tc alone does not trigger
    P["R18YU2500"] = dict(dev={c: .40 for c in CL}, tc=.30); P["R18YU4999"] = dict(dev={c: .40 for c in CL}, tc=.40)
    _, v7 = endseg("R18YU"); o6 = o6 and v7 == "report only"
    P["R18YU4999"] = dict(dev={"none": .45, "k1": .40, "k2": .40, "k3": .40, "k4": .40}, tc=.30); _, v8 = endseg("R18YU"); o6 = o6 and v8 == "report only"   # none alone
    print("T6 end-segment gain / rule (+ tc alone, none alone do not trigger)", o6, v1, v2, v3, v4, v7, v8)
    print("SELFTEST", "PASS" if ok and o2 and o3 and o4 and o5 and o6 else "FAIL")
else:
    main()
