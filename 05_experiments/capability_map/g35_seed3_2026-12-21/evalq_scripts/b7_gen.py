#!/usr/bin/env python3
"""b7_gen.py -- PREPARATION ONLY (B7 test set, plan v3.1 section 5 B7). Builds backlog-eval job lines for the TEST set (244 classes) and the HELD-OUT structure 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
group (216 classes) of one model read point. It queues nothing and runs nothing: the main thread orders the run after D3a.
Usage (gram_innov):  b7_gen.py <KEY> {test|holdout} {rep|mirror|both} > lines.txt
  KEY   a read-point key whose dev-set line  G1W_<KEY>_main0  exists in scripts/cmap/ca_jobs_d1c.txt (it supplies env block, checkpoint and model key)
  rep    = the representative combination of every class (as the dev set);  mirror = the mirrored combination (plain networks: BOTH sides are evaluated)
Class lists come from results/p0/p0_sets.json ('classes': set == test / heldout; rep + members).  100 robots per class, classes ordered by (k, id), blocks of
61 (test, 4 blocks) / 72 (holdout, 3 blocks) classes, same env, same W_MASK_SEED=11, same --seed as the dev lines, mode dep.
Job id: EQ_B7_<set>_<side>_<KEY>_<n>, prio 15 (above B3 20 / B4 30 / B5 40, below the read-point evals), tag B7.
Self-test: b7_gen.py --selftest   (checks counts 244 = 15/79/150 and 216 = 51/165, disjointness from the dev set, mirror closure)
"""
import json, re, sys, os
I = "/path/to/ws/gram_innov"
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mirc = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
def classes(which):
    d = json.load(open(f"{I}/results/p0/p0_sets.json")); out = []
    for c in d["classes"]:
        if c["set"] == which:
            rep = "+".join(map(str, c["rep"])); mem = ["+".join(map(str, m)) for m in c["members"]]
            other = [m for m in mem if m != rep]; out.append((c["k"], rep, other[0] if other else rep, c["self_mirror"]))
    return sorted(out, key=lambda x: (x[0], x[1]))
def lines(key, which, side, jf=f"{I}/scripts/cmap/ca_jobs_d1c.txt"):
    old = [l.rstrip("\n").split("|") for l in open(jf) if l.startswith(f"G1W_{key}_main0|")]
    assert len(old) == 1, f"dev line G1W_{key}_main0 not found"; f = old[0]
    cl = classes({"holdout": "heldout"}.get(which, which)); bs = 61 if which == "test" else 72; sides = ["rep", "mirror"] if side == "both" else [side]; out = []
    for sd in sides:
        combos = [c[1] if sd == "rep" else c[2] for c in cl]
        for n, i in enumerate(range(0, len(combos), bs)):
            blk = combos[i:i + bs]; env = re.sub(r"W_DMASK=grp:\S*", "W_DMASK=grp:" + ";".join(blk), f[4])
            out.append("|".join([f"EQ_B7_{which}_{sd}_{key}_{n}", "ca", f[2], str(100 * len(blk)), env, f[5], "dep", "15", "B7"]))
    return out
def selftest():
    import collections
    t, h = classes("test"), classes("heldout"); d = classes("dev")
    assert len(t) == 244 and collections.Counter(c[0] for c in t) == {2: 15, 3: 79, 4: 150}, collections.Counter(c[0] for c in t)
    assert len(h) == 216 and collections.Counter(c[0] for c in h) == {3: 51, 4: 165}
    combos = lambda L: {x for c in L for x in (c[1], c[2])}
    assert not (combos(t) & combos(d)) and not (combos(h) & combos(d)) and not (combos(t) & combos(h))
    assert all(mirc(c[1]) == c[2] for c in t + h), "member2 is not the mirror of the rep"
    print("selftest ok: test 244 (15/79/150), heldout 216 (51/165), disjoint from dev and from each other, mirrors consistent")
if __name__ == "__main__":
    if sys.argv[1] == "--selftest": selftest()
    else: print("\n".join(lines(sys.argv[1], sys.argv[2], sys.argv[3])))
