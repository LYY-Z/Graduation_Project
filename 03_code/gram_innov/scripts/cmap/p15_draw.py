# 12-12 P1-5 draw (coordinator ruling, master_plan_v3 branch-B supplement item 7): G = k4_3mR_w1 dev mirror classes,
# sorted by canonical key = rep as a sorted integer tuple (the order of p0_sets json), numpy default_rng(20261215).permutation;
# first 8 = T8 classes, first 3 = S1-S3; TG = all 32 reps. Units are class representatives; mirrors are not trained.
import json, sys, numpy as np
o = json.load(open(sys.argv[1]))
G = sorted([c for c in o["classes"] if c["set"] == "dev" and c["final_group"] == "k4_3mR_w1"], key=lambda c: tuple(c["rep"]))
assert len(G) == 32 and not any(c["self_mirror"] for c in G)
p = np.random.default_rng(20261215).permutation(len(G))
rep = lambda c: "+".join(map(str, c["rep"]))
mir = lambda c: "+".join(map(str, [m for m in map(sorted, c["members"]) if m != c["rep"]][0]))
out = {"seed": 20261215, "group": "k4_3mR_w1", "order": [rep(G[i]) for i in p], "mirror_of_order": [mir(G[i]) for i in p],
       "S1_S3": [rep(G[i]) for i in p[:3]], "T8": [rep(G[i]) for i in p[:8]], "TG": [rep(c) for c in G]}
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps({k: out[k] for k in ("S1_S3", "T8")}))
