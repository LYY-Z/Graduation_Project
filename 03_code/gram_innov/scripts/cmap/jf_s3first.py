"""12-13 14:5x coordinator eval priority until 15:10: S3 controls (release N26) > PAV 23 > 13-R > 13-B c1 > 15-A controls.
Move the pending S3W_*_P1C<k> lines right before the first pending exam-1 PAV / BPAVX line. Run under the jobs-file lock."""
import os, re
JF = "scripts/cmap/ca_jobs_d1c.txt"; L = open(JF).read().splitlines()
ids = lambda l: l.split("|")[0]
s3 = [l for l in L if re.match(r"^S3W_.*_P1C[1-4]$", ids(l)) and not os.path.exists(f"results/ca/{ids(l)}.json")]
L = [l for l in L if l not in s3]
i = min(j for j, l in enumerate(L) if re.match(r"^(BLW_PAV100_|G1W_BPAVX_|P1TW_[a-zA-Z]+_BPAVX$)", ids(l)))
L = L[:i] + s3 + L[i:]; open(JF, "w").write("\n".join(L) + "\n"); print("moved", len(s3), "to line", i + 1)
