#!/usr/bin/env python3
"""m2_check.py (code_review_b4 M2) -- mechanical log check of the B4 phase-2 jobs (wrong-flag switches).  Reads ONLY: the job lines, the evalq logs (lines starting [FLAGEDIT]), 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
the fault MASKS (array fmask) of the old, un-sealed dev-set files G1W_<key>_<block>.npz and the existence of out/<id>.json.  It prints / writes counts and PASS/FAIL per job,
never a success rate.  Usage (from gram_innov):  python tmp/g35/b4_patch/m2_check.py classes   -> writes mirror_collision_classes.txt (expected 4 classes with 2 dead motors, 17 with 3)
                                                 python tmp/g35/b4_patch/m2_check.py check [tag ...]  -> M2_REPORT.txt, M2_RERUN.txt (ids to be re-run unchanged)"""
import os, re, sys, collections
import numpy as np
I = "/path/to/ws/gram_innov"; Q = f"{I}/tmp/g35/evalq"; B = f"{I}/tmp/g35/b4_patch"; os.chdir(I)
ML = [1, 0, 3, 2]
def exp_edit(mask, kind):
    """independent reference: per robot (row of dead motors) -> (changed?, flags before, flags after); motor id a = 4*type + leg"""
    nb = na = ch = 0; res = []
    for r in mask:
        fl = [a for a in range(16) if r[a]]
        if not fl: res.append((0, 0, 0)); continue
        a = fl[0]; t, l = divmod(a, 4); new = set(fl) - {a}; changed = 1
        if kind == "drop": pass
        elif kind == "leg":
            for k in (1, 2, 3):
                tg = 4 * ((t + k) % 4) + l
                if tg not in fl: new.add(tg); break
            else: new.add(a); changed = 0
        elif kind == "mirror": new.add(4 * t + ML[l])
        res.append((changed if kind != "mirror" else int(set(fl) != new), len(fl), len(new)))
    x = np.array(res, float); return x[:, 0].mean(), x[:, 1].mean(), x[:, 2].mean()
def cls_name(row): return "+".join(str(a) for a in range(16) if row[a])
def collisions(mask):
    out = {}
    for row in np.unique(mask, axis=0):
        fl = [a for a in range(16) if row[a]]
        if fl: a = fl[0]; t, l = divmod(a, 4); out["+".join(map(str, fl))] = (4 * t + ML[l]) in fl
    return out
K13 = ["fa0", "fb0", "k10", "main0", "main1", "main2", "w20"]
def jobs():
    d = {}
    for l in open(f"{Q}/jobs.txt", errors="replace"):
        f = l.rstrip("\n").split("|")
        if len(f) >= 9: d[f[0]] = f
    return d
def classes():
    seen = {}
    for b in K13:
        m = np.load(f"results/ca/G1W_R18PHC9999_{b}.npz")["fmask"]; seen.update(collisions(m))
    col = sorted((k for k, v in seen.items() if v), key=lambda s: (len(s.split("+")), [int(x) for x in s.split("+")]))
    byk = collections.Counter(len(c.split("+")) for c in col); tot = collections.Counter(len(c.split("+")) for c in seen)
    txt = f"dev-set classes with k=1..3 over blocks {' '.join(K13)} (de-duplicated): {dict(sorted(tot.items()))}\nmirror-flag collision classes (target motor already flagged -> flags merge): {dict(sorted(byk.items()))}  (review expectation: k2 4, k3 17)\n" + "\n".join(col) + "\n"
    open(f"{B}/mirror_collision_classes.txt", "w", newline="\n").write(txt); print(txt.split("\n")[0]); print(txt.split("\n")[1])
    return byk.get(2) == 4 and byk.get(3) == 17 and byk.get(1, 0) == 0
def check(tags):
    J = jobs(); rep = []; rerun = []; n = ok = 0
    for i, f in J.items():
        env = f[4]; sw = re.search(r"W_FLAG_(DROP=1|SWAP=(leg|mirror))", env)
        if not sw or (tags and f[8] not in tags): continue
        n += 1; kind = "drop" if sw.group(1) == "DROP=1" else sw.group(2); blk = i.rsplit("_", 1)[1] if "_main" not in i else i.split("_")[-1]
        key = f[2]; blk = re.search(r"_(fa0|fb0|k10|main\d|w20)$", i).group(1)
        why = []; out = f"{Q}/out/{i}.json"; log = f"{Q}/logs/{i}.log"
        if not os.path.exists(out): continue          # not finished yet
        L = [l for l in open(log, errors="replace").read().splitlines()] if os.path.exists(log) else []
        if sum("Traceback" in l for l in L): why.append("Traceback")
        head = [l for l in L if l.startswith("[FLAGEDIT] W_FLAG_DROP=")]
        want = f"W_FLAG_DROP={1 if kind == 'drop' else 0} W_FLAG_SWAP={'off' if kind == 'drop' else kind}"
        if len(head) != 1 or not head[0].startswith(f"[FLAGEDIT] {want}:"): why.append(f"header line ({len(head)} found, want {want})")
        if f"code/gram_w_b4p" not in env: why.append("EVQ_CODE is not the copy tree")
        m = np.load(f"results/ca/G1W_{key}_{blk}.npz")["fmask"]; ec, eb, ea = exp_edit(m, kind)
        pat = re.compile(r"\[FLAGEDIT\] (\S+) t=(\d+): robots with a changed flag vector ([\d.]+) \| flags per robot before/after ([\d.]+)/([\d.]+)")
        got = {int(g[1]): (g[0], float(g[2]), float(g[3]), float(g[4])) for g in (pat.match(l).groups() for l in L if pat.match(l))}
        for t in (249, 251, 300):
            if t not in got: why.append(f"no line t={t}"); continue
            mode, c, b, a = got[t]
            if mode != "deto:0": why.append(f"t={t} mode {mode}")
            exp = (0.0, 0.0, 0.0) if t == 249 else (ec, eb, ea)
            if abs(c - exp[0]) > 6e-5 or abs(b - exp[1]) > 6e-4 or abs(a - exp[2]) > 6e-4: why.append(f"t={t} counts {c:.4f}/{b:.3f}/{a:.3f} != expected {exp[0]:.4f}/{exp[1]:.3f}/{exp[2]:.3f}")
        if "W_P0_MAVG_DEP=1" in env and not any("W_P0_MAVG_DEP" in l or "mirror-average" in l.lower() or "[MA" in l for l in L): why.append("MSYM: no mirror-average line in the log")
        rep.append(f"{'PASS' if not why else 'FAIL'} {i} {'; '.join(why)}"); ok += (not why)
        if why: rerun.append(i)
    open(f"{B}/M2_REPORT.txt", "w", newline="\n").write(f"M2 check: {n} flag jobs known, {len(rep)} finished, {ok} pass, {len(rep) - ok} fail\n" + "\n".join(rep) + "\n")
    open(f"{B}/M2_RERUN.txt", "w", newline="\n").write("\n".join(rerun) + ("\n" if rerun else ""))
    print(f"M2: {n} flag jobs, finished {len(rep)}, pass {ok}, fail {len(rep) - ok}; fail ids -> {B}/M2_RERUN.txt")
    return not rerun
if __name__ == "__main__":
    if sys.argv[1] == "classes": sys.exit(0 if classes() else 3)
    else: sys.exit(0 if check(sys.argv[2:]) else 3)
