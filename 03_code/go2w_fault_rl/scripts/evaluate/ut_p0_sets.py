"""Unit test for p0_sets.py (P0-2). Usage: python ut_p0_sets.py <p0_sets.json>   -> prints PASS lines, exits 1 on failure.
Checks: deterministic regeneration (byte-identical), class counts per k, counts per set, no overlap between
dev / test / held-out, exclusions (specialist classes only in dev; held-out groups contain no specialist and are
not in dev / test), held-out eligibility (>= 20 classes over all combinations), mirror closure of every class,
group keys mirror-invariant, k = 3 / k = 4 dev counts 150, test caps, merged groups >= 5 dev classes."""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p0_sets as P  # noqa: E402

fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


o = json.load(open(sys.argv[1]))
o2 = P.build()
check(json.dumps(o, sort_keys=True) == json.dumps(json.loads(json.dumps(o2)), sort_keys=True), "regeneration identical to the file")
cl = {c["id"]: c for c in o["classes"]}
# class structure
allc = [c for k in range(1, 5) for c in itertools.combinations(range(16), k)]
mem = [tuple(m) for c in o["classes"] for m in c["members"]]
check(len(mem) == 2516 and len(set(mem)) == 2516 and set(mem) == set(allc), "classes partition all 2516 combinations")
check(all(sorted({tuple(m) for m in c["members"]}) == sorted({tuple(m) for m in c["members"]} | {P.mirror(tuple(m)) for m in c["members"]}) for c in o["classes"]),
      "mirror closure: every class contains the mirror of each member")
check(all(P.mirror(P.mirror(c)) == c for c in allc), "mirror is an involution")
check(all(P.gkey(c) == P.gkey(P.mirror(c)) for c in allc), "structure-group key is mirror-invariant")
nk = {k: sum(1 for c in o["classes"] if c["k"] == k) for k in range(1, 5)}
check(nk == {1: 8, 2: 64, 3: 280, 4: 924}, f"mirror classes per k {nk} == 8 / 64 / 280 / 924")
check(all(tuple(c["rep"]) in {tuple(m) for m in c["members"]} for c in o["classes"]), "representative is a member")
# sets
dev, test = set(o["dev"]), set(o["test"])
ho = set(o["heldout_groups"])
hoc = {c["id"] for c in o["classes"] if c["group"] in ho}
check(not (dev & test) and not (dev & hoc) and not (test & hoc), "dev / test / held-out disjoint")
check(len(o["dev"]) == len(dev) and len(o["test"]) == len(test), "no duplicates in dev / test lists")
cnt = o["counts"]
check(cnt["dev"]["1"] == 8 and cnt["dev"]["2"] == 64 - 15 and cnt["test"]["2"] == 15, "k1 all dev; k2 dev = all - 15, test = 15")
check(cnt["dev"]["3"] == 150 and cnt["dev"]["4"] == 150, "dev k3 = k4 = 150")
check(cnt["test"]["3"] <= 100 and cnt["test"]["4"] <= 150, "test caps k3 <= 100, k4 <= 150")
nonho3 = sum(1 for c in o["classes"] if c["k"] == 3 and c["group"] not in ho)
check(cnt["test"]["3"] == min(100, nonho3 - 150), f"test k3 = min(100, non-held-out k3 {nonho3} - 150)")
check(sum(1 for g in o["heldout_groups"] if g.startswith("k3_")) == 2 and sum(1 for g in o["heldout_groups"] if g.startswith("k4_")) == 2,
      "held-out: 2 groups k3, 2 groups k4")
gall = {g["group"]: g for g in o["groups"]}
check(all(gall[g]["n_classes_all"] >= 20 for g in ho), "held-out groups have >= 20 classes over all combinations")
spec_cls = {c["id"] for c in o["classes"] if c["specialist"]}
check(len(spec_cls) == 7, f"7 existing-specialist classes ({sorted(spec_cls)})")
check(spec_cls <= dev, "existing-specialist classes forced into dev")
check(not any(gall[g]["has_specialist"] for g in ho), "held-out groups contain no existing-specialist combination")
check(not (spec_cls & test), "test contains no existing-specialist class")
for nm, c in P.SPECIALISTS.items():
    check(cl["+".join(map(str, c))]["specialist"] == nm, f"specialist {nm} {c} is the representative of its class")
# merging
fg = {}
for c in o["classes"]:
    if c["set"] == "dev":
        fg[c["final_group"]] = fg.get(c["final_group"], 0) + 1
check(all(v >= 5 for g, v in fg.items() if not g.startswith("other")), f"every merged (non-other) group has >= 5 dev classes")
check(all(gall[g]["merged_into"].split("_")[0] == g.split("_")[0] for g in gall if not gall[g]["heldout"] and not gall[g]["merged_into"].startswith("other")),
      "merging stays within the same k")
check(all(gall[g]["merged_into"].split("_")[1] == g.split("_")[1] for g in gall if not gall[g]["heldout"] and not gall[g]["merged_into"].startswith("other")),
      "merging stays within the same leg type")
mp = o["mirror_check_pairs"]
check(len(mp) == 20 and all(not cl[i]["self_mirror"] for i in mp) and [sum(1 for i in mp if cl[i]["k"] == k) for k in range(1, 5)] == [5, 5, 5, 5],
      "mirror check: 20 non-self-mirror pairs, 5 per k")
print("ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
