"""12-18 G34 probe, pre-registered reading (v2, referee review referee_review_probe_unseen_2026-12-18.md B3/B4; mechanical part).
Usage (from gram_innov):
  p34_read.py ref      -> all-seen references (R18LSC / R18MSYM 10000, seeds 1 and 2) on the 4 fold lines: per fold and set success,
                          fold difficulty D0 = fold A - fold B, seed-to-seed spread, bound (B3). exit 2 = data missing
  p34_read.py batch1   -> first batch (P34ALIA, P34ALIB, P34MSYMA): validity, cross-over gap d_X (ali), cost of not seeing c_ref and
                          D0-corrected gap d_D0 (msym), outcome class. exit 2 = data missing
  p34_read.py selftest
Class value = g29_read / p1_a3d_read rule (dep mode, upright to the end and tracking), 100 robots per triple; set value = mean over triples.
Sets: "all" = the triples of the set in question (256 for the cross-over, 128 for one fold); "prim" = those whose 4 positional images
(identity, left-right, front-rear, both) are all in the same fold (64 per fold; 16 orbits of 4).
Symbols (probe; NOT the protocol's G, which is a difference of gaps between fixed and aligned):
  d_X   (ali cross-over gap)  = mean over triples of [success when seen - success when unseen]; seen / unseen from the two ali runs
                                (trained on A, trained on B); composition cancels.
  c_ref (msym, one fold)      = R18MSYM10000 two-seed mean on fold B - U_msym(fold B)      (cost of not seeing, same triples)
  d_D0  (msym, one fold)      = [V_msym(A) - U_msym(B)] - D0_MSYM, D0_MSYM = two-seed mean of R18MSYM10000 [succ(A) - succ(B)]
  spread(arch, set)           = root mean square over the two folds of [seed 1 - seed 2] of the all-seen arm on that fold's set
  bound(arch, set)            = max(0.05, 2 x spread)
Validity of a probe run: health / exposure lines ok in QUEUE_STATUS (HEALTH 2500 and EXPOSURE, no FAILED / STOPPED) and dev none / k1 / k2
within 0.05 of its all-seen reference at 10000 (ali: R18LSC10000, msym: R18MSYM10000; both seed 1 like the probe).
Outcome (each statistic on "all" and on "prim"):
  NO-GO (no room)  : all runs valid; d_X <= bound_LSC and c_ref <= bound_MSYM and d_D0 <= bound_MSYM, on both sets.
  GO               : on "prim": d_X > bound_LSC (both ali runs valid), or msym counts (c_ref and d_D0 both > bound_MSYM, msym run valid).
                     A gap for msym but not for ali is a "go" of a different kind (sharing would help composition); reported as such.
  UNDETERMINED     : anything else (incl. invalid runs, msym views disagreeing); next run = msym trained on B."""
import os, sys
import numpy as np
sys.path.insert(0, "scripts/cmap")
FL = {}


def fold_list(g):
    if g not in FL:
        FL[g] = [l.strip() for l in open(f"tmp/p34/p34_fold{g}.txt") if l.strip()]
    return FL[g]


def prim_set(g):
    return {l.strip() for l in open(f"tmp/p34/p34_fold{g}_primary.txt") if l.strip()}


def classes(key, g):
    from g29_read import rob
    out = {}
    for h in range(2):
        f = f"results/ca/P34F_{g}{h}_{key}"
        if not os.path.exists(f + ".json"):
            return None
        ok, grp = rob(f)
        for i, c in enumerate(fold_list(g)[64 * h: 64 * h + 64]):
            m = grp == i
            assert m.sum() == 100, (f, i, int(m.sum()))
            out[c] = float(ok[m].mean())
    return out


# ---------------------------------------------------------------- pure statistics (selftest)
def setmean(d, sel=None):
    return float(np.mean([v for c, v in d.items() if sel is None or c in sel]))


def spread(s1, s2):
    """s1, s2: {fold: value} of the two all-seen seeds -> RMS over folds of the seed difference."""
    return float(np.sqrt(np.mean([(s1[f] - s2[f]) ** 2 for f in s1])))


def bound(sp):
    return max(0.05, 2 * sp)


def crossover(runA, runB):
    """runA: {triple: success} of the model trained on A (seen = fold A triples), runB likewise; both cover all 256 triples.
    returns {triple: seen - unseen}: for a fold-A triple seen in runA, unseen in runB; for a fold-B triple the reverse."""
    A = set(fold_list("A"))
    return {c: (runA[c] - runB[c]) if c in A else (runB[c] - runA[c]) for c in runA}


def outcome(valid, dX, cref, dD0, bL, bM):
    """valid: {'aliA','aliB','msymA': bool}; dX, cref, dD0: {'all','prim': value}; bL, bM: {'all','prim': bound}. -> (class, notes)"""
    allv = all(valid.values())
    ali_v, msym_v = valid["aliA"] and valid["aliB"], valid["msymA"]
    if allv and all(dX[s] <= bL[s] and cref[s] <= bM[s] and dD0[s] <= bM[s] for s in ("all", "prim")):
        return "NO-GO", "no measurable seen/unseen gap on both sets for both architectures: the question has no room at this setting"
    ali_go = ali_v and dX["prim"] > bL["prim"]
    msym_go = msym_v and cref["prim"] > bM["prim"] and dD0["prim"] > bM["prim"]
    if ali_go and msym_go:
        return "GO", "gap on the primary set for the shared network (cross-over) and for msym (both views)"
    if ali_go:
        return "GO", "gap on the primary set for the shared network (cross-over)"
    if msym_go:
        return "GO", "gap on the primary set for msym only (both views agree): go of a different kind (sharing may help composition)"
    why = []
    if not allv:
        why.append("invalid run(s): " + ",".join(k for k, v in valid.items() if not v))
    if (cref["prim"] > bM["prim"]) != (dD0["prim"] > bM["prim"]) or np.sign(cref["prim"]) != np.sign(dD0["prim"]):
        why.append("msym views disagree")
    if not why:
        why.append("above the bound on 'all' only, or on some but not all statistics")
    return "UNDETERMINED", "; ".join(why) + " -> next run: msym trained on B"


def reftab():
    """all-seen references: per arch {seed: {fold: {set: value}}} and D0 / spread / bound"""
    R = {"LSC": ("R18LSC10000", "R18LSCS210000"), "MSYM": ("R18MSYM10000", "R18MSYMS210000")}
    out = {}
    for arch, keys in R.items():
        v = {}
        for sd, k in zip((1, 2), keys):
            v[sd] = {}
            for g in "AB":
                c = classes(k, g)
                if c is None:
                    return None
                v[sd][g] = {"all": setmean(c), "prim": setmean(c, prim_set(g)), "cls": c}
        D0 = {s: float(np.mean([v[sd]["A"][s] - v[sd]["B"][s] for sd in (1, 2)])) for s in ("all", "prim")}
        sp = {s: spread({g: v[1][g][s] for g in "AB"}, {g: v[2][g][s] for g in "AB"}) for s in ("all", "prim")}
        out[arch] = {"v": v, "D0": D0, "spread": sp, "bound": {s: bound(sp[s]) for s in sp}, "keys": keys}
    return out


def valid_run(K, refK):
    from g29_read import dev
    q = open("results/p0/QUEUE_STATUS.txt").read().splitlines()
    ok_h = any(f"HEALTH G34 {K} 2500" in l and " ok" in l for l in q) and any(f"EXPOSURE G34 {K} " in l and " ok" in l for l in q)
    bad = any((f"FAILED G34 {K}" in l or f"STOPPED G34 {K}" in l) for l in q)
    d, r = dev(K + "9999"), dev(refK)
    if d is None or r is None:
        return False, "dev missing"
    dd = {k: d[k] - r[k] for k in ("none", "k1", "k2")}
    okd = all(abs(x) <= 0.05 for x in dd.values())
    return (ok_h and not bad and okd), f"health/exposure {'ok' if ok_h and not bad else 'NOT ok'}; dev - {refK}: " + \
        " ".join(f"{k} {x:+.3f}" for k, x in dd.items()) + f" (k3 {d['k3'] - r['k3']:+.3f}, k4 {d['k4'] - r['k4']:+.3f}, not in the condition)"


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "selftest":
        FL["A"] = ["a1", "a2"]; FL["B"] = ["b1", "b2"]
        x = crossover({"a1": .8, "a2": .6, "b1": .5, "b2": .3}, {"a1": .7, "a2": .4, "b1": .6, "b2": .5})
        t = [x == {"a1": .8 - .7, "a2": .6 - .4, "b1": .6 - .5, "b2": .5 - .3},
             abs(spread({"A": .60, "B": .50}, {"A": .56, "B": .53}) - np.sqrt((.04 ** 2 + .03 ** 2) / 2)) < 1e-12,
             bound(0.01) == 0.05, abs(bound(0.04) - 0.08) < 1e-12]
        V = {"aliA": True, "aliB": True, "msymA": True}
        b = {"all": .05, "prim": .06}; z = {"all": .0, "prim": .0}
        t += [outcome(V, {"all": .05, "prim": .06}, {"all": .04, "prim": .02}, {"all": -.01, "prim": .06}, b, b)[0] == "NO-GO",
              outcome(V, {"all": .03, "prim": .061}, z, z, b, b)[0] == "GO",
              outcome(V, z, {"all": .0, "prim": .07}, {"all": .0, "prim": .08}, b, b)[1].startswith("gap on the primary set for msym only"),
              outcome(V, z, {"all": .0, "prim": .07}, {"all": .0, "prim": .03}, b, b)[0] == "UNDETERMINED",
              outcome(dict(V, aliB=False), z, z, z, b, b)[0] == "UNDETERMINED",
              outcome(dict(V, aliB=False), {"all": .2, "prim": .2}, z, z, b, b)[0] == "UNDETERMINED",
              outcome(V, {"all": .07, "prim": .0}, z, z, b, b)[0] == "UNDETERMINED"]
        print("selftest", "PASS" if all(t) else f"FAIL {[i for i, y in enumerate(t) if not y]}"); sys.exit(0 if all(t) else 1)
    ref = reftab()
    if ref is None:
        print("reference fold data missing"); sys.exit(2)
    for arch, r in ref.items():
        k1, k2 = r["keys"]
        for s in ("all", "prim"):
            n = len(prim_set("A")) if s == "prim" else 128
            print(f"{arch:4s} {s:4s} (n={n} per fold) | {k1}: A {r['v'][1]['A'][s]:.3f} B {r['v'][1]['B'][s]:.3f} A-B {r['v'][1]['A'][s] - r['v'][1]['B'][s]:+.3f}"
                  f" | {k2}: A {r['v'][2]['A'][s]:.3f} B {r['v'][2]['B'][s]:.3f} A-B {r['v'][2]['A'][s] - r['v'][2]['B'][s]:+.3f}"
                  f" | D0 {r['D0'][s]:+.3f} | seed diff A {r['v'][1]['A'][s] - r['v'][2]['A'][s]:+.3f} B {r['v'][1]['B'][s] - r['v'][2]['B'][s]:+.3f}"
                  f" | spread {r['spread'][s]:.4f} | bound {r['bound'][s]:.3f}")
    if a == "ref":
        sys.exit(0)
    assert a == "batch1"
    runs = {"aliA": ("P34ALIA", "R18LSC10000"), "aliB": ("P34ALIB", "R18LSC10000"), "msymA": ("P34MSYMA", "R18MSYM10000")}
    C, valid = {}, {}
    for r, (K, refK) in runs.items():
        C[r] = {**(classes(K + "9999", "A") or {}), **(classes(K + "9999", "B") or {})}
        if len(C[r]) != 256:
            print(f"fold data missing for {K}9999"); sys.exit(2)
        valid[r], msg = valid_run(K, refK); print(f"validity {r} {K}: {'VALID' if valid[r] else 'INVALID'} ({msg})")
    PA, PB = prim_set("A"), prim_set("B"); P = PA | PB
    for r in runs:
        tf = "A" if r.endswith("A") else "B"; uf = "B" if tf == "A" else "A"
        sA = {k: v for k, v in C[r].items() if k in set(fold_list(tf))}; sU = {k: v for k, v in C[r].items() if k in set(fold_list(uf))}
        print(f"raw {r} {runs[r][0]}9999 (trained on {tf}): seen {tf} all {setmean(sA):.3f} prim {setmean(sA, prim_set(tf)):.3f} | "
              f"unseen {uf} all {setmean(sU):.3f} prim {setmean(sU, prim_set(uf)):.3f}")
    x = crossover(C["aliA"], C["aliB"])
    dX = {"all": setmean(x), "prim": setmean(x, P)}
    print(f"ali cross-over d_X: all 256 {dX['all']:+.3f} (triples >0 {sum(v > 0 for v in x.values())}, <0 {sum(v < 0 for v in x.values())}) | "
          f"prim 128 {dX['prim']:+.3f} | fold-A triples {setmean(x, set(fold_list('A'))):+.3f}, fold-B triples {setmean(x, set(fold_list('B'))):+.3f}")
    # per-orbit breakdown of the primary set (orbit = 4 positional images)
    def orb(c):
        ids = tuple(sorted(map(int, c.split("+"))))
        return min(tuple(sorted(i ^ j for i in ids)) for j in range(4))
    ob = {}
    for c in P:
        ob.setdefault(orb(c), []).append(x[c])
    print(f"  primary orbits {len(ob)} (4 triples each): d_X per orbit " + " ".join(f"{np.mean(v):+.2f}" for _, v in sorted(ob.items())))
    rM, rL = ref["MSYM"], ref["LSC"]
    refB = {s: float(np.mean([rM["v"][sd]["B"][s] for sd in (1, 2)])) for s in ("all", "prim")}
    mA, mB = {k: v for k, v in C["msymA"].items() if k in set(fold_list("A"))}, {k: v for k, v in C["msymA"].items() if k in set(fold_list("B"))}
    V_ = {"all": setmean(mA), "prim": setmean(mA, PA)}; U_ = {"all": setmean(mB), "prim": setmean(mB, PB)}
    cref = {s: refB[s] - U_[s] for s in V_}; dD0 = {s: (V_[s] - U_[s]) - rM["D0"][s] for s in V_}
    print(f"msym (R18MSYM as is, encoded context) trained on A: V(A) all {V_['all']:.3f} prim {V_['prim']:.3f} | U(B) all {U_['all']:.3f} prim {U_['prim']:.3f}")
    print(f"  c_ref = R18MSYM10000 two-seed mean(B) - U: all {cref['all']:+.3f} prim {cref['prim']:+.3f} | d_D0 = (V - U) - D0: all {dD0['all']:+.3f} prim {dD0['prim']:+.3f}")
    print(f"bounds: LSC all {rL['bound']['all']:.3f} prim {rL['bound']['prim']:.3f} | MSYM all {rM['bound']['all']:.3f} prim {rM['bound']['prim']:.3f}")
    # referee re-check: V_msym(A) - reference(A); above the MSYM bound on either set -> msym arm undetermined (treated as not valid)
    refA = {s: float(np.mean([rM["v"][sd]["A"][s] for sd in (1, 2)])) for s in ("all", "prim")}
    vr = {s: V_[s] - refA[s] for s in V_}
    vbad = any(vr[s] > rM["bound"][s] for s in V_)
    print(f"  V_msym(A) - R18MSYM10000 two-seed mean(A): all {vr['all']:+.3f} prim {vr['prim']:+.3f} -> "
          + ("ABOVE the MSYM bound: msym arm UNDETERMINED" if vbad else "within the MSYM bound"))
    if vbad:
        valid = dict(valid, msymA=False)
    cl, note = outcome(valid, dX, cref, dD0, rL["bound"], rM["bound"])
    print(f"OUTCOME: {cl} ({note}). Regime: singles and pairs are seen in training; unseen = familiar elements in a new three-leg arrangement."
          + (" Qualifier: one seed, 10000 iterations, k4 training restricted to 620 sets." if cl == "NO-GO" else ""))
