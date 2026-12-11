"""P0-2 (master_plan_v3 §6.2): evaluation sets, built deterministically.

Usage:  python p0_sets.py <out.json>        (pure python + numpy; same output on any machine)

Definitions (all from master_plan_v3_2026-12-11.CN.md §6.2, P0-2):
  actuator id a = type*4 + leg, type 0 hip / 1 thigh / 2 calf / 3 wheel, leg 0 FL / 1 FR / 2 RL / 3 RR
      (checked against the '[W] actuators:' line of ca_eval logs).
  combination   = set of 1-4 dead actuators (2516).
  mirror        = left-right: FL<->FR, RL<->RR, same joint type.   mirror class = {c, M(c)}.
  representative of a class = the existing specialist's own combination if the class holds one, else the
      lexicographically smallest sorted tuple of the two members (fixed, independent of any result).
  structure-group key = (k; leg type; number of dead wheels). leg type of the set of legs with >= 1 dead actuator:
      1F one front leg, 1R one rear leg, 2F both front, 2R both rear, 2S same side, 2D diagonal,
      3mF three legs missing a front leg, 3mR three legs missing a rear leg, 4 four legs.
  existing-specialist combinations (written before the draw): bFL 8+12, aFL 4+8, bRL 10+14, f 4+8+11,
      g 3+4+6+11, e 0+4+8+12, m 1+6+13 (and their mirrors).
Draw order (as written): groups over all combinations -> held-out groups -> development set -> test set ->
  merge structure groups by their development-set class count.
  held-out: among groups with >= 20 mirror classes over ALL combinations, excluding groups that contain an
      existing-specialist combination: 2 groups with k = 3 and 2 with k = 4.
  development: k = 1 all classes; k = 2 all classes minus the 15 that go to the test set; k = 3 and k = 4:
      150 classes each from non-held-out groups, the existing-specialist classes forced in (counted in the 150).
  test: k = 2 the 15 classes (never an existing-specialist class); k = 3 at most 100, k = 4 at most 150 classes
      from non-held-out groups, disjoint from the development set.
  merge: a group with < 5 development classes merges into the adjacent group (same k and leg type, dead-wheel
      count +-1; when both exist the one with one wheel fewer); 'exists' = a non-held-out group with >= 1
      development class. Groups processed in increasing wheel count, each with its current (already merged)
      count; a group still < 5 after merging goes to 'other_k<k>' (descriptive only).
  mirror check pairs (P0-2): 20 non-self-mirror classes, 5 per k = 1..4, fixed seed.
Seeds: one numpy Generator per draw, seeds below; fixed here and recorded in the output.
"""
import itertools
import json
import sys

import numpy as np

SEEDS = {"heldout": 20261211, "dev": 20261212, "test": 20261213, "mircheck": 20261214}
LEGS = ["FL", "FR", "RL", "RR"]
TYPES = ["hip", "thigh", "calf", "wheel"]
SPECIALISTS = {"bFL": (8, 12), "aFL": (4, 8), "bRL": (10, 14), "f": (4, 8, 11), "g": (3, 4, 6, 11),
               "e": (0, 4, 8, 12), "m": (1, 6, 13)}
N_TEST_K2 = 15
N_DEV_K34 = 150
N_TEST_MAX = {3: 100, 4: 150}
MIN_DEV_PER_GROUP = 5
MIN_ALL_FOR_HELDOUT = 20
LEG_MIRROR = [1, 0, 3, 2]


def leg(a):
    return a % 4


def atype(a):
    return a // 4


def mirror(c):
    return tuple(sorted(atype(a) * 4 + LEG_MIRROR[leg(a)] for a in c))


def legtype(c):
    ls = sorted({leg(a) for a in c})
    s = set(ls)
    if len(ls) == 1:
        return "1F" if ls[0] < 2 else "1R"
    if len(ls) == 2:
        if s == {0, 1}:
            return "2F"
        if s == {2, 3}:
            return "2R"
        if s in ({0, 2}, {1, 3}):
            return "2S"
        return "2D"
    if len(ls) == 3:
        missing = ({0, 1, 2, 3} - s).pop()
        return "3mF" if missing < 2 else "3mR"
    return "4"


def nwheels(c):
    return sum(1 for a in c if atype(a) == 3)


def gkey(c):
    return f"k{len(c)}_{legtype(c)}_w{nwheels(c)}"


def build():
    combos = [c for k in range(1, 5) for c in itertools.combinations(range(16), k)]
    assert len(combos) == 2516
    spec_of = {}
    for nm, c in SPECIALISTS.items():
        spec_of[tuple(sorted(c))] = nm
        spec_of[mirror(c)] = nm
    classes, seen = [], set()
    for c in combos:
        if c in seen:
            continue
        m = mirror(c)
        members = sorted({c, m})
        seen.update(members)
        own = [x for x in members if x in spec_of and SPECIALISTS[spec_of[x]] == x]
        rep = own[0] if own else members[0]
        assert gkey(c) == gkey(m)
        classes.append({"id": "+".join(map(str, rep)), "rep": list(rep), "members": [list(x) for x in members],
                        "self_mirror": len(members) == 1, "k": len(c), "legtype": legtype(c), "wheels": nwheels(c),
                        "group": gkey(c), "specialist": spec_of.get(c)})
    cid = {c["id"]: c for c in classes}
    # 1) structure groups over all combinations
    groups = {}
    for c in classes:
        groups.setdefault(c["group"], []).append(c["id"])
    gall = {g: {"n_classes_all": len(v), "n_combos_all": sum(len(cid[i]["members"]) for i in v)} for g, v in groups.items()}
    spec_groups = sorted({c["group"] for c in classes if c["specialist"]})
    # 2) held-out groups
    rng = np.random.default_rng(SEEDS["heldout"])
    heldout = []
    elig_ho = {}
    for k in (3, 4):
        el = sorted(g for g in groups if g.startswith(f"k{k}_") and gall[g]["n_classes_all"] >= MIN_ALL_FOR_HELDOUT
                    and g not in spec_groups)
        elig_ho[k] = el
        pick = rng.choice(len(el), size=2, replace=False)
        heldout += [el[i] for i in sorted(pick.tolist())]
    ho = set(heldout)
    # 3) development set
    rng = np.random.default_rng(SEEDS["dev"])
    dev, test = [], []
    by_k = {k: sorted((c for c in classes if c["k"] == k), key=lambda c: c["id"]) for k in range(1, 5)}
    dev += [c["id"] for c in by_k[1]]
    # k = 2: the 15 test classes are drawn here (dev = all minus those 15), never an existing-specialist class
    el2 = [c["id"] for c in by_k[2] if not c["specialist"]]
    t2 = sorted(el2[i] for i in rng.choice(len(el2), size=N_TEST_K2, replace=False).tolist())
    dev += [c["id"] for c in by_k[2] if c["id"] not in t2]
    for k in (3, 4):
        pool = [c for c in by_k[k] if c["group"] not in ho]
        forced = [c["id"] for c in pool if c["specialist"]]
        rest = [c["id"] for c in pool if not c["specialist"]]
        pick = rng.choice(len(rest), size=N_DEV_K34 - len(forced), replace=False)
        dev += forced + sorted(rest[i] for i in pick.tolist())
    devs = set(dev)
    # 4) test set
    rng = np.random.default_rng(SEEDS["test"])
    test += t2
    for k in (3, 4):
        rest = [c["id"] for c in by_k[k] if c["group"] not in ho and c["id"] not in devs and not c["specialist"]]
        if len(rest) <= N_TEST_MAX[k]:
            test += rest
        else:
            test += sorted(rest[i] for i in rng.choice(len(rest), size=N_TEST_MAX[k], replace=False).tolist())
    # 5) merge structure groups by development-set class count
    ndev = {g: sum(1 for i in v if i in devs) for g, v in groups.items()}
    merged = {g: g for g in groups if g not in ho}
    order = sorted(merged, key=lambda g: (g.split("_")[0], g.split("_")[1], int(g.split("_w")[1])))
    def cur(tg):
        return sum(ndev[x] for x in merged if merged[x] == tg)
    for g in order:
        if merged[g] != g or cur(g) >= MIN_DEV_PER_GROUP:   # already merged away, or large enough now
            continue
        k_, lt_, w_ = g.split("_")[0], g.split("_")[1], int(g.split("_w")[1])
        cands = [f"{k_}_{lt_}_w{w_ - 1}", f"{k_}_{lt_}_w{w_ + 1}"]
        cands = [x for x in cands if x in merged and ndev.get(x, 0) >= 1]
        if cands:
            tgt = merged[cands[0]]
            for x in merged:
                if merged[x] == merged[g]:
                    merged[x] = tgt
    mcount = {}
    for g, tg in merged.items():
        mcount[tg] = mcount.get(tg, 0) + ndev[g]
    final = {}
    for g, tg in merged.items():
        final[g] = tg if mcount[tg] >= MIN_DEV_PER_GROUP else f"other_k{g[1]}"
    # mirror-check pairs
    rng = np.random.default_rng(SEEDS["mircheck"])
    mir = []
    for k in range(1, 5):
        el = [c["id"] for c in by_k[k] if not c["self_mirror"]]
        mir += sorted(el[i] for i in rng.choice(len(el), size=5, replace=False).tolist())
    for c in classes:
        c["set"] = "heldout" if c["group"] in ho else "dev" if c["id"] in devs else "test" if c["id"] in test else "unused"
        c["final_group"] = final.get(c["group"], "heldout:" + c["group"])
    gtab = []
    for g in sorted(groups):
        gtab.append({"group": g, **gall[g], "heldout": g in ho, "has_specialist": g in spec_groups,
                     "n_dev": ndev[g], "n_test": sum(1 for i in groups[g] if i in set(test)),
                     "merged_into": final.get(g, "(held-out)")})
    out = {"plan": "master_plan_v3_2026-12-11.CN.md §6.2 / P0-2", "seeds": SEEDS, "actuator_id": "type*4+leg; legs FL FR RL RR",
           "specialists": {k: list(v) for k, v in SPECIALISTS.items()},
           "heldout_eligible": elig_ho, "heldout_groups": heldout,
           "dev": dev, "test": test, "mirror_check_pairs": mir,
           "counts": {s: {k: sum(1 for c in classes if c["set"] == s and c["k"] == k) for k in range(1, 5)}
                      for s in ("dev", "test", "heldout", "unused")},
           "groups": gtab, "classes": classes}
    return out


if __name__ == "__main__":
    o = build()
    json.dump(o, open(sys.argv[1], "w"), indent=1)
    print("counts", json.dumps(o["counts"]))
    print("heldout", o["heldout_groups"])
    print("mirror check", o["mirror_check_pairs"])
