"""12-18 G34 probe: folds A (甲) / B (乙) of the 256 three-leg-one-each dead triples, reviewer's rule
(04_research/novelty/motivation_survey_2026-12-14/00_main.CN.md §3.2, fold() == 0 -> A, 1 -> B). Actuator a = type * 4 + leg
(type 0 hip, 1 thigh, 2 calf, 3 wheel; leg 0 FL, 1 FR, 2 RL, 3 RR; = [FF] actuators line of the training log).
Usage (from gram_innov): p34_folds.py <out_dir>  -> writes p34_fold{A,B}.txt (all 128, one "a+b+c" per line, sorted) and
p34_fold{A,B}_primary.txt (the 64 whose 4 position counterparts are all in the same fold), prints the checks; exit 1 on a failed check.
Training on fold A = GRAM_FF_HOLDOUT=<out_dir>/p34_foldB.txt (fold B held out)."""
import sys
from collections import Counter
from itertools import combinations, product


def fold(ids):
    legs = {i % 4 for i in ids}
    front = next(l for l in (0, 1) if l in legs and l + 2 in legs)
    bits = [i // 8 if i % 4 == front else (i // 4) % 2 for i in ids]
    return (sum(bits) + len(legs & {0, 1})) % 2


def transform(ids, code):   # 1 left-right, 2 front-rear, 3 both (leg index xor)
    return tuple(sorted(i ^ code for i in ids))


def types_of(ids):
    return tuple(sorted(i // 4 for i in ids))


def build():
    groups = [set(), set()]
    for legs in combinations(range(4), 3):
        for types in product(range(4), repeat=3):
            ids = tuple(sorted(4 * t + l for t, l in zip(types, legs)))
            groups[fold(ids)].add(ids)
    return groups


def checks(groups):
    out = []
    ok = lambda name, c: out.append((name, bool(c)))
    ok("disjoint", groups[0].isdisjoint(groups[1]))
    ok("union = 256 three-leg triples", len(groups[0] | groups[1]) == 256)
    ok("same motor-type histogram in A and B", Counter(map(types_of, groups[0])) == Counter(map(types_of, groups[1])))
    prim = []
    for g, pool in zip("AB", groups):
        ok(f"{g}: 128 triples, 20 type combinations", len(pool) == 128 and len(set(map(types_of, pool))) == 20)
        ok(f"{g}: left-right mirror in the same fold", all(transform(x, 1) in pool for x in pool))
        ok(f"{g}: each motor 24 times", Counter(i for x in pool for i in x) == {i: 24 for i in range(16)})
        pairs = Counter(p for x in pool for p in combinations(x, 2))
        ok(f"{g}: 96 cross-leg motor pairs, each 4 times", len(pairs) == 96 and set(pairs.values()) == {4})
        ok(f"{g}: 0/1/2/3 wheel faults = 54/54/18/2", Counter(sum(i >= 12 for i in x) for x in pool) == {0: 54, 1: 54, 2: 18, 3: 2})
        main = {x for x in pool if all(transform(x, j) in pool for j in range(4))}
        ok(f"{g}: 64 without front-rear counterpart in the other fold (64 with)", len(main) == 64)
        ok(f"{g}: front-rear counterpart in the other fold for the other 64", all(transform(x, 2) not in pool for x in pool - main))
        ok(f"{g}: primary: 12 type combinations, each motor 12 times", len(set(map(types_of, main))) == 12
           and Counter(i for x in main for i in x) == {i: 12 for i in range(16)})
        prim.append(main)
    ok("reviewer examples: 0+10+13 primary B, 0+9+14 non-primary B", (0, 10, 13) in prim[1] and (0, 9, 14) in groups[1] - prim[1])
    return out, prim


if __name__ == "__main__":
    od = sys.argv[1]
    groups = build()
    res, prim = checks(groups)
    for n, c in res:
        print(("PASS " if c else "FAIL ") + n)
    for g, pool, main in zip("AB", groups, prim):
        key = lambda x: x
        with open(f"{od}/p34_fold{g}.txt", "w") as f:
            f.write("".join("+".join(map(str, x)) + "\n" for x in sorted(pool)))
        with open(f"{od}/p34_fold{g}_primary.txt", "w") as f:
            f.write("".join("+".join(map(str, x)) + "\n" for x in sorted(main)))
    print("ALL PASS" if all(c for _, c in res) else "SOME FAILED")
    sys.exit(0 if all(c for _, c in res) else 1)
