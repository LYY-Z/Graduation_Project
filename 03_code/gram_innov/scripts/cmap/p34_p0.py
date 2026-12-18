"""12-18 G34 probe, Part 0 (no training): existing dev evaluations on the three-leg-one-each triples.
Usage (from gram_innov): p34_p0.py  -> per-class table + summary (stdout)
Class value = p1_a3d_read / g29_read rule (dep mode, upright to the end and tracking), pooled over the dev blocks a class occurs in.
Three-leg-one-each = k3 class whose 3 motors lie on 3 different legs (motor a -> leg a % 4).
Fold: reviewer's rule (04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md §3.2), fold() == 0 -> 甲 (A), 1 -> 乙 (B);
primary = all 4 position counterparts (id, left-right, front-rear, both) in the same fold."""
import os, re, sys
import numpy as np
sys.path.insert(0, "scripts/cmap")
from g29_read import BL, rob

MIR = [1, 0, 3, 2]


def fold(ids):
    legs = {i % 4 for i in ids}
    front = next(l for l in (0, 1) if l in legs and l + 2 in legs)
    bits = [i // 8 if i % 4 == front else (i // 4) % 2 for i in ids]
    return (sum(bits) + len(legs & {0, 1})) % 2


def tr(ids, code):
    return tuple(sorted(i ^ code for i in ids))


def mirror(ids):
    return tuple(sorted(4 * (a // 4) + MIR[a % 4] for a in ids))


def percls(K):
    T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"):
            return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); ok, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl):
            pc.setdefault(c, []).append(ok[cl == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}


if __name__ == "__main__":
    PAIRS = [("10000 s1", "R18LSC10000", "R18MSYM10000", "R18PHC9999"),
             ("10000 s2", "R18LSCS210000", "R18MSYMS210000", "R18PHCS29999"),
             ("23499 s1/s2", "R18LSCS223499", "R18MSYML23499", "R18PHCL23499")]
    D = {k: percls(k) for p in PAIRS for k in p[1:]}
    miss = [k for k, v in D.items() if v is None]
    if miss:
        print("missing", miss); sys.exit(2)
    all_cls = set(D["R18LSC10000"])
    k3 = sorted([c for c in all_cls if c != "none" and len(c.split("+")) == 3], key=lambda c: tuple(map(int, c.split("+"))))
    tl = [c for c in k3 if len({int(a) % 4 for a in c.split("+")}) == 3]
    print(f"dev k3 classes {len(k3)}, three-leg-one-each {len(tl)}")
    allc = {tuple(map(int, c.split("+"))) for c in all_cls if c != "none"}
    tli = [tuple(map(int, c.split("+"))) for c in tl]
    mir_in = sum(mirror(x) in allc for x in tli); selfm = sum(mirror(x) == x for x in tli)
    print(f"mirror partner also a dev class: {mir_in} of {len(tl)} (self-mirror {selfm})")
    fd = {c: fold(x) for c, x in zip(tl, tli)}
    prim = {c: all(fold(tr(x, j)) == fold(x) for j in range(4)) for c, x in zip(tl, tli)}
    print(f"fold A (甲) {sum(v == 0 for v in fd.values())}, fold B (乙) {sum(v == 1 for v in fd.values())}; "
          f"primary (no front-rear counterpart in the other fold) {sum(prim.values())}")
    ns = sorted({D[k][c][1] for k in D for c in tl})
    print(f"episodes per class (pooled over blocks): {ns}")
    hdr = "class      fold prim | " + " | ".join(f"{p[0]}: LSC  MSYM  PHC  L-M    L-P" for p in PAIRS)
    print(hdr)
    for c in tl:
        row = f"{c:10s} {'AB'[fd[c]]:>4s} {int(prim[c]):>4d} | "
        row += " | ".join(f"{D[a][c][0]:.2f} {D[m][c][0]:.2f} {D[p][c][0]:.2f} {D[a][c][0] - D[m][c][0]:+.2f} {D[a][c][0] - D[p][c][0]:+.2f}"
                          for _, a, m, p in PAIRS)
        print(row)
    print("== summary (mean over classes; diff = shared - other)")
    subsets = [("all 60", tl), ("fold A", [c for c in tl if fd[c] == 0]), ("fold B", [c for c in tl if fd[c] == 1]),
               ("primary", [c for c in tl if prim[c]]), ("non-primary", [c for c in tl if not prim[c]])]
    for lab, a, m, p in PAIRS:
        for sn, cs in subsets:
            if not cs:
                continue
            la, ma, pa = (np.mean([D[k][c][0] for c in cs]) for k in (a, m, p))
            dm = np.array([D[a][c][0] - D[m][c][0] for c in cs]); dp = np.array([D[a][c][0] - D[p][c][0] for c in cs])
            print(f"{lab:12s} {sn:12s} n={len(cs):2d}  LSC {la:.3f} MSYM {ma:.3f} PHC {pa:.3f} | LSC-MSYM {dm.mean():+.3f} "
                  f"(classes >0: {int((dm > 0).sum())}, <0: {int((dm < 0).sum())}) | LSC-PHC {dp.mean():+.3f} (>0: {int((dp > 0).sum())}, <0: {int((dp < 0).sum())})")
    # both seeds at 10000: mean of the two seeds per arm
    print("== 10000, mean of seeds 1 and 2 per arm")
    for sn, cs in subsets:
        L = np.mean([(D["R18LSC10000"][c][0] + D["R18LSCS210000"][c][0]) / 2 for c in cs])
        M = np.mean([(D["R18MSYM10000"][c][0] + D["R18MSYMS210000"][c][0]) / 2 for c in cs])
        P = np.mean([(D["R18PHC9999"][c][0] + D["R18PHCS29999"][c][0]) / 2 for c in cs])
        print(f"{sn:12s} n={len(cs):2d}  LSC {L:.3f} MSYM {M:.3f} PHC {P:.3f} | LSC-MSYM {L - M:+.3f} | LSC-PHC {L - P:+.3f}")
