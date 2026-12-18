"""12-18 G34 probe eval job lines (d1_worker format: id|ca|key|robots|env|args|modes). Usage (from gram_innov):
  p34_jobs.py <KEY> <ckpt> <arm: ali|fix|msym> [<robots per class>, default 100]
-> 9 dev lines G1W_<KEY>_<block> (= p1b_jobs.py dev, identical fields) + 4 fold lines P34F_<A0|A1|B0|B1>_<KEY>: the 128 + 128
   triples of tmp/p34/p34_fold{A,B}.txt, 64 per line (sorted order), <robots per class> x 64 robots, env field = the dev main0
   line's env with only W_DMASK replaced (same onset, seeds, passive resistance, detector, deployed context, mode dep).
Arm prefixes: ali = shared network as R18LSC (GRAM_LEGSHARE=1 kept); fix = + GRAM_LS_FIXED=1; msym = GRAM_LEGSHARE removed,
GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 prepended (as the R18MSYM lines)."""
import re, subprocess, sys
key, ck, arm = sys.argv[1:4]
rpc = int(sys.argv[4]) if len(sys.argv) > 4 else 100
PY = sys.executable
dev = subprocess.run([PY, "scripts/cmap/p1b_jobs.py", "dev", key, ck], capture_output=True, text=True, check=True).stdout.splitlines()
assert len(dev) == 9 and all(l.startswith(f"G1W_{key}_") for l in dev), dev
main0 = [l for l in dev if l.startswith(f"G1W_{key}_main0|")][0].split("|")
lines = list(dev)
for g in "AB":
    tri = [l.strip() for l in open(f"tmp/p34/p34_fold{g}.txt") if l.strip()]
    assert len(tri) == 128
    for h in range(2):
        env = re.sub(r"W_DMASK=grp:\S*", "W_DMASK=grp:" + ";".join(tri[64 * h: 64 * h + 64]), main0[4])
        lines.append("|".join([f"P34F_{g}{h}_{key}", "ca", key, str(64 * rpc), env, f"--checkpoint {ck}", "dep"]))
out = []
for l in lines:
    f = l.split("|")
    if arm == "fix":
        assert "GRAM_LEGSHARE=1 " in f[4]; f[4] = "GRAM_LS_FIXED=1 " + f[4]
    elif arm == "msym":
        f[4] = "GRAM_MIRROR_AVG=1 W_P0_MAVG_DEP=1 " + f[4].replace("GRAM_LEGSHARE=1 ", "")
    else:
        assert arm == "ali" and "GRAM_LEGSHARE=1 " in f[4]
    out.append("|".join(f))
print("\n".join(out))
