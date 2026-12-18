"""12-13 plan item 13 eval-queue order (13-S mirror check > exam-1 baseline evals > 13-S arm evals > 13-B > 13-A > S3 > 12-A > BLN):
insert the lines of a file into the jobs file right after the LAST line whose id matches <regex> (e.g. the exam-1 baseline lines);
if no line matches, insert at the top. Run under the jobs-file lock.
Usage: jobs_insert_after.py <lines file> <jobs file> <regex>"""
import re, sys
new = open(sys.argv[1]).read().splitlines(); L = open(sys.argv[2]).read().splitlines(); rx = re.compile(sys.argv[3])
# 12-13 coordinator eval order (SUPW > 13-S evals > exam-1 > 13-R > ...): lines of the 13-S arms (keys P13SS / P13SL / P13SC) go right
# after the SUPW / SUPW2 / G13M2 lines, whatever regex the caller passed (g13s.sh was started with the older order)
if new and all(l.split("|")[2] in ("P13SS", "P13SL", "P13SC") for l in new if "|" in l):
    rx = re.compile(r"^SUPW_|^SUPW2_|^G13M2_")
# 12-13 13:3x: 13-R arm evals (keys P13R1 / P13R0) go before the re-queued exam-1 BPAVX / PAV100 lines (coordinator: those after 13-R)
if new and all(l.split("|")[2] in ("P13R1", "P13R0", "P13R2") for l in new if "|" in l):
    rx = re.compile(r"^SUPW_|^SUPW2_|^G13M2_|^G13W_")
idx = [j for j, l in enumerate(L) if rx.search(l.split("|")[0])]
i = idx[-1] + 1 if idx else 0
open(sys.argv[2], "w").write("\n".join(L[:i] + new + L[i:]) + "\n"); print("inserted", len(new), "at", i + 1)
