"""12-12 §7.60 S3 draw (master plan v3, branch-B supplement item 11 + "复审后补定"), done before any S1 result exists.
Eligible: dev mirror classes with k = 3 or 4 whose base (BBASEX, W dep strict cont, results/p0/p1_fail_classes.json) cont <= 0.70,
excluding the classes of the 10 teacher combinations (8+12, 4+8, 3+4+6+11, 1+6+13, 4+8+11 and mirrors) and the 8 T8 classes
(results/p0/p1_5_draw.json). Structure group = p0_sets 'final_group' (the "other_k3" / "other_k4" groups are included as groups).
Weighting: group failure share = p13_BBASEX.json fail_share of the whole group (all its dev classes); each eligible class gets
weight = (its group's share) / (number of eligible classes of that group in the same k), so a draw lands in a group with probability
proportional to the group's failure share and is uniform inside the group; weights normalized within k.
Draw: candidates of each k sorted by the representative as an integer tuple; rng = numpy default_rng(20261213); first k3:
rng.choice(n3, 4, replace=False, p=w3), then (same rng) k4: rng.choice(n4, 4, replace=False, p=w4) (numpy draws without replacement
by successive renormalized weighted picks).
Usage (from gram_innov): s3_draw.py -> results/p0/s3_draw.json"""
import json
import numpy as np
o = json.load(open("results/p0/p0_sets.json"))
F = {r["class"]: r for r in json.load(open("results/p0/p1_fail_classes.json"))["rows"]}
GS = {r["group"]: r["fail_share"] for r in json.load(open("results/p0/p13_BBASEX.json"))["rows"]}
T8 = set(json.load(open("results/p0/p1_5_draw.json"))["T8"])
TEACH = {"8+12", "4+8", "3+4+6+11", "1+6+13", "4+8+11"}
rep = lambda c: "+".join(map(str, c["rep"]))
mem = lambda c: {"+".join(map(str, sorted(m))) for m in c["members"]}
dev = [c for c in o["classes"] if c["set"] == "dev"]
tcls = [rep(c) for c in dev if mem(c) & TEACH]
assert len(tcls) == 5, tcls
assert T8 <= {rep(c) for c in dev}
rng = np.random.default_rng(20261213); out = {"seed": 20261213, "rules": __doc__, "excluded_teacher_classes": tcls, "excluded_T8": sorted(T8)}
for k in (3, 4):
    C = sorted([c for c in dev if c["k"] == k and F[rep(c)]["cont"] <= 0.70 and rep(c) not in tcls and rep(c) not in T8],
               key=lambda c: tuple(c["rep"]))
    ng = {}
    for c in C: ng[c["final_group"]] = ng.get(c["final_group"], 0) + 1
    w = np.array([GS[c["final_group"]] / ng[c["final_group"]] for c in C]); w = w / w.sum()
    idx = rng.choice(len(C), 4, replace=False, p=w)
    out[f"k{k}"] = dict(n_eligible=len(C), n_dev_k=sum(1 for c in dev if c["k"] == k), groups={g: dict(n_eligible=n, group_share=GS[g]) for g, n in ng.items()},
                       drawn=[dict(rep=rep(C[i]), mirror=sorted(mem(C[i]) - {rep(C[i])}), group=C[i]["final_group"], base_cont=F[rep(C[i])]["cont"],
                                   weight=float(w[i])) for i in idx])
    print(f"k{k}: {len(C)} eligible of {out[f'k{k}']['n_dev_k']} dev classes in {len(ng)} groups")
    for d in out[f"k{k}"]["drawn"]:
        print(f"  {d['rep']:12s} mirror {d['mirror']} {d['group']:14s} base cont {d['base_cont']:.3f} weight {d['weight']:.4f}")
json.dump(out, open("results/p0/s3_draw.json", "w"), indent=1)
