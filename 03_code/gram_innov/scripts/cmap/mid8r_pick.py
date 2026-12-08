"""12-08 §7.10 go2w_mid8r_s1: 8 combinations drawn uniformly at random from set A (mid64_pick.txt A_LIST),
numpy default_rng(20261210).choice(64, 8, replace=False), kept in A order. Writes results/ca/mid8r_pick.txt:
IDX= (indices into A = MIDA_* group numbers), LIST=, and per combination: names, legs involved, front-leg thigh/knee dead (4, 5, 8, 9)."""
import numpy as np
P = open("results/ca/mid64_pick.txt").read().splitlines()
A = next(l.split("=", 1)[1] for l in P if l.startswith("A_LIST=")).split(";")
idx = sorted(np.random.default_rng(20261210).choice(64, 8, replace=False).tolist())
T = ["hip", "thigh", "knee", "wheel"]; L = ["FL", "FR", "RL", "RR"]
out = ["IDX=" + ";".join(map(str, idx)), "LIST=" + ";".join(A[i] for i in idx)]
for i in idx:
    c = [int(x) for x in A[i].split("+")]
    out.append(f"C|{i}|{A[i]}|{', '.join(f'{L[a % 4]} {T[a // 4]}' for a in c)}|legs={len({a % 4 for a in c})}"
               f"|front_thigh_knee={sum(a in (4, 5, 8, 9) for a in c)}")
open("results/ca/mid8r_pick.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
