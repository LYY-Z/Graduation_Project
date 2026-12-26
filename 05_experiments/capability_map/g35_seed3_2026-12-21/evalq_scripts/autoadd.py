#!/usr/bin/env python3
"""autoadd.py -- appends the B3 (mirror-side dev set) backlog jobs of the plain-network seed 3 / 4 read points to the evalq queue once the read point exists 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
(plan B3: PHC all seeds at 10000 (4) and 23499 (3)). 'Exists' = the key is registered in scripts/cmap/cm_models.txt (qctl.sh does that when the read point is queued, after
model_<n>.pt was written) AND all 9 dev lines G1W_<KEY>_<block> are in scripts/cmap/ca_jobs_d1c.txt AND the checkpoint file exists.  Idempotent (evalq add skips duplicate ids);
a state file keeps the keys already added.  Run from gram_innov:  python tmp/g35/evalq/autoadd.py once | loop
Pending list (the 'to be appended' list of the plan):  R18PHCS310000 R18PHCS410000 R18PHCS323499 R18PHCS423499   (B3).
Everything else is NOT appended by this script: B7 (main thread orders it after D3a), B4 phase 2 (after code review), B4/B5 seeds 3/4 (not in the plan: B4/B5 use seeds 1, 2)."""
import os, sys, time, subprocess, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/gen")
import gen_jobs as g
I = "/path/to/ws/gram_innov"; os.chdir(I); Q = f"{I}/tmp/g35/evalq"; JF = "scripts/cmap/ca_jobs_d1c.txt"
PENDING_B3 = ["R18PHCS410000", "R18PHCS510000", "R18PHCS423499", "R18PHCS523499"]   # 12-21 evening: plain seed 3 judged invalid (replaced by seed 5), seed 3 keys removed
def state():
    return set(open(f"{Q}/autoadd_done.txt").read().split()) if os.path.exists(f"{Q}/autoadd_done.txt") else set()
def once():
    done = state(); cm = open("scripts/cmap/cm_models.txt").read().splitlines()
    for K in PENDING_B3:
        if K in done: continue
        reg = [l.split("|") for l in cm if l.startswith(K + "|")]
        if not reg: continue
        lines = [l for l in open(JF) if l.startswith(f"G1W_{K}_")]
        if len(lines) < 9: continue
        tmp = f"{Q}/autoadd_{K}.txt"; open(tmp, "w", newline="\n").writelines(lines)
        old = g.load(tmp); out = []
        try:
            for b in g.BLOCKS:
                f = old[(K, b)]; e, _, _ = g.mirror_mask(f[4]); out.append(g.mk(f"EQ_B3_{K}_{b}", f, e, "dep", 20, "B3"))
        except KeyError as ex:
            print("incomplete", K, ex); continue
        jf = f"{Q}/autoadd_{K}_jobs.txt"; open(jf, "w", newline="\n").write("\n".join(out) + "\n")
        r = subprocess.run(["bash", f"{Q}/evalq.sh", "add", jf], capture_output=True, text=True); print(K, r.stdout.strip(), r.stderr.strip()[:200])
        if "REJECT" not in r.stdout: open(f"{Q}/autoadd_done.txt", "a").write(K + "\n")
if __name__ == "__main__":
    if sys.argv[1] == "once": once()
    else:
        while True:
            if os.path.exists(f"{Q}/STOP_AUTOADD"): break
            once(); time.sleep(300)
