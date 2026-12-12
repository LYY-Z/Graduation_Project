"""12-12 §7.60 eval priority (coordinator): stable re-order of the jobs file by tier: 0 G1b (P1G03S*, P1C3, P1C4, P1V01, P1LR1),
1 baseline validity checks (VAL_*), 2 S1 / S2 (S1OW*, S1CW*, *_BPLC*, *_BS2RW*), 3 spec reach (G1W_P1S*), 4 everything else.
Order inside a tier unchanged. Usage: jobs_reorder.py <jobs file> (run under the jobs-file lock)."""
import re, sys
f = sys.argv[1]; L = open(f).read().splitlines()
def tier(l):
    i = l.split("|")[0]
    if re.search(r"_(P1G03S\d|P1C3|P1C4|P1V01|P1LR1)(_|$)", i): return 0
    if i.startswith("VAL_"): return 1
    if i.startswith(("S1OW", "S1CW")) or re.search(r"_(BPLC|BS2RW)(_|$)", i): return 2
    if i.startswith("G1W_P1S"): return 3
    return 4
N = sorted(L, key=tier)
assert sorted(N) == sorted(L)
open(f, "w").write("\n".join(N) + "\n")
from collections import Counter
print(Counter(tier(l) for l in L))
