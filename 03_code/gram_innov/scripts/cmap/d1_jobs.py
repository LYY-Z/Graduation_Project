"""12-12 D1 / branch B evaluation job lines (design §4 + §6 + §6.1). DRAFT: nothing is queued by this script.
Usage: d1_jobs.py <p0_sets.json> <model_key> <checkpoint> <id_prefix>   -> job lines on stdout (ca_worker format)
Per model, all with W_P0=1 (deployable input, seeded before env creation -> bitwise reproducible, paired across models):
  <P>W_*  worst damping cell W_P0_PASSIVE=0.2,0.5; modes dep (reference = flags at once), det (detector v2 closed loop:
          W_DET=1 W_DET_STAT=cusum W_DET_H=20, 5 % noise, lag 2), deto:3 / deto:5 / deto:10 (true flags 0.06 / 0.10 / 0.20 s late)
          -> NEEDS the eval switch W_P0_DEPDET=1 (det / deto start from the deployable context instead of the true one; not yet written)
  <P>N_*  no damping; mode dep only (reported alongside)
Robots (>= 4000 per decision class): main = development set k2 / k3 / k4 classes at 100 robots + 40 no-fault groups x 100;
  k1 = the 8 k1 classes at 500; w2 = the 3 two-wheel classes at 1400; fb / fa = front leg b (8+12) / a (4+8) at 4000 each.
Every line carries --checkpoint explicitly (ckcheck.py afterwards)."""
import json
import sys

sets, key, ck, P = sys.argv[1:5]
o = json.load(open(sets))
cl = {c["id"]: c for c in o["classes"]}
reps = ["+".join(map(str, cl[i]["rep"])) for i in o["dev"]]
k1 = [r for r in reps if "+" not in r]
w2 = [r for r in reps if r.count("+") == 1 and min(int(x) for x in r.split("+")) >= 12]
main = [r for r in reps if "+" in r]
BASE = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1"
DET = "W_DET=1 W_DET_STAT=cusum W_DET_H=20 W_DET_NOISE=0.05 W_DET_LAG=2 W_DET_MLAG=2 W_DET_SIGMA=0.05 W_DET_SEED=1 W_P0_DEPDET=1"   # = the V2C closed-loop lines of §7.50.2 + W_P0_DEPDET
blocks = [("main", 100, [""] * 40 + main, 80), ("k1", 500, k1, 8), ("w2", 1400, w2, 3), ("fb", 4000, ["8+12"], 1), ("fa", 4000, ["4+8"], 1)]
for cond, env, modes in (("W", "W_P0_PASSIVE=0.2,0.5 " + DET, "dep,det,deto:3,deto:5,deto:10"), ("N", "", "dep")):
    for name, per, grp, gpj in blocks:
        for j in range(0, len(grp), gpj):
            ch = grp[j:j + gpj]
            e = BASE + (" " + env if env else "")
            print(f"{P}{cond}_{key}_{name}{j // gpj}|ca|{key}|{per * len(ch)}|{e} W_DMASK=grp:{';'.join(ch)}|--checkpoint {ck}|{modes}")
