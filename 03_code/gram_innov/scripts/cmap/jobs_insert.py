"""12-13 §7.60: insert the lines of a file into the jobs file before the first pending line of the lower-priority block (BLN_*,
no-passive cell) - i.e. after the priority baseline evals and the other pending lines; if there is no BLN_ line, append.
Usage: jobs_insert.py <lines file> <jobs file> (run under the jobs-file lock)."""
import sys
new = open(sys.argv[1]).read().splitlines(); L = open(sys.argv[2]).read().splitlines()
i = next((j for j, l in enumerate(L) if l.startswith("BLN_")), len(L))
open(sys.argv[2], "w").write("\n".join(L[:i] + new + L[i:]) + "\n"); print("inserted", len(new), "at", i + 1)
