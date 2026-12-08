"""12-08 §7.9 go2w_mid256_s1: trained set T = the 64 combinations of set A (mid64_pick.txt) + 192 more 3-dead combinations drawn
uniformly (seed 20261209) from the 560 - 64 (A) - 64 (B) = 432 that are in neither A nor B. A2 = 64 of the 192 new ones
(same generator, drawn after). B unchanged; B mirrors recomputed against all 256 trained. Writes results/ca/mid256_pick.txt."""
import itertools
import numpy as np
P = open("results/ca/mid64_pick.txt").read().splitlines()
get = lambda k: [tuple(int(x) for x in c.split("+")) for c in next(l.split("=", 1)[1] for l in P if l.startswith(k + "=")).split(";")]
A, B = get("A_LIST"), get("B_LIST")
MIR = [1, 0, 3, 2]
mir = lambda c: tuple(sorted((a // 4) * 4 + MIR[a % 4] for a in c))
s = lambda c: "+".join(map(str, c))
nleg = lambda c: len({a % 4 for a in c})
allc = list(itertools.combinations(range(16), 3))
rest = [c for c in allc if c not in set(A) and c not in set(B)]
rng = np.random.default_rng(20261209)
NEW = sorted(rest[i] for i in rng.choice(len(rest), 192, replace=False))
A2 = sorted(NEW[i] for i in rng.choice(len(NEW), 64, replace=False))
T = sorted(A + NEW); Ts = set(T)
assert len(Ts) == 256 and not (Ts & set(B)) and set(A2) <= set(NEW)
summ = [f"rest (not in A or B): {len(rest)}; NEW: {len(NEW)}; T: {len(T)}",
        "T legs 1/2/3 = " + "/".join(str(sum(nleg(c) == k for c in T)) for k in (1, 2, 3)),
        "A2 legs 1/2/3 = " + "/".join(str(sum(nleg(c) == k for c in A2)) for k in (1, 2, 3)),
        f"B: mirror of a trained (T) combination: {sum(mir(c) in Ts for c in B)} (was {sum(mir(c) in set(A) for c in B)} for A)",
        "T_LIST=" + ";".join(s(c) for c in T), "NEW_LIST=" + ";".join(s(c) for c in NEW),
        "A_LIST=" + ";".join(s(c) for c in A), "A2_LIST=" + ";".join(s(c) for c in A2), "B_LIST=" + ";".join(s(c) for c in B),
        "B_MIRROR_OF_T=" + ";".join(s(c) for c in B if mir(c) in Ts)]
open("results/ca/mid256_pick.txt", "w").write("\n".join(summ) + "\n")
print("\n".join(summ[:4]))
