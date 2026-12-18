"""12-13 14:3x (coordinator "启动 15-A"): one-off jobs-file edit under the lock. (1) drop the not-yet-run control lines of the 10 classes
removed by revision (b); (2) move the 13-B chain-1 lines (G13B*W_c1_P13B1) right after the S3 control lines; (3) park all pending BLN_ lines
in scripts/cmap/ca_jobs_bln_parked.txt (overnight; restored later in their original order). Prints a summary."""
import json, os
JF = "scripts/cmap/ca_jobs_d1c.txt"; L = open(JF).read().splitlines()
drop = [c.replace("+", "p") for c in json.load(open("results/p0/g15_list.json"))["dropped_080_085"]]
done = lambda l: os.path.exists(f"results/ca/{l.split('|')[0]}.json")
ids = lambda l: l.split("|")[0]
d1 = [l for l in L if any(ids(l).startswith(f"G15AW_{p}_P1C") for p in drop)]
assert not any(done(l) for l in d1) and len(d1) == 40, len(d1)
L = [l for l in L if l not in d1]
c1 = [l for l in L if ids(l).startswith("G13B") and ids(l).endswith("_c1_P13B1") and not done(l)]
L = [l for l in L if l not in c1]
i = max(j for j, l in enumerate(L) if ids(l).startswith("S3W_") and ids(l)[-4:-1] == "P1C") + 1
L = L[:i] + c1 + L[i:]
bln = [l for l in L if ids(l).startswith("BLN_") and not done(l)]
open("scripts/cmap/ca_jobs_bln_parked.txt", "a").write("\n".join(bln) + "\n")
L = [l for l in L if l not in bln]
open(JF, "w").write("\n".join(L) + "\n")
pend = [ids(l) for l in L if "|" in l and not done(l)]
import collections, re
print("dropped", len(d1), "| c1 moved", len(c1), "to line", i + 1, "| BLN parked", len(bln))
print("pending now", len(pend), collections.Counter(re.sub(r"_.*", "", p) for p in pend))
