"""12-11 P0: job lines for ca_worker.sh from the frozen P0-2 sets.
Usage: p0_jobs.py <p0_sets.json> <set> <model_key> <checkpoint> <id_prefix> [--modes full,dep] [--per 100] [--nofault 10]
                  [--gpj 80] [--env "K=V ..."] [--args "..."]
  set = dev | test | heldout | mircheck (both members of the 20 pairs, --per robots each, --pairs K pairs per job,
        laid out for W_P0_MIRPAIR=K) | ids:a+b;c+d
  Each class is evaluated on its representative combination; env i gets group i % G with G groups per job and
  num_envs = per * G, so every group has exactly <per> robots. --nofault = number of extra no-fault groups (first job).
  Base env: GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 (strict and lax from one run, deployable mode).
  Every line carries --checkpoint explicitly (checked afterwards with ckcheck.py)."""
import argparse
import json

ap = argparse.ArgumentParser()
ap.add_argument("sets"); ap.add_argument("set"); ap.add_argument("model"); ap.add_argument("ck"); ap.add_argument("prefix")
ap.add_argument("--modes", default="full,dep"); ap.add_argument("--per", type=int, default=100); ap.add_argument("--nofault", type=int, default=10)
ap.add_argument("--gpj", type=int, default=80); ap.add_argument("--pairs", type=int, default=5); ap.add_argument("--env", default=""); ap.add_argument("--args", default="")
a = ap.parse_args()
o = json.load(open(a.sets))
cl = {c["id"]: c for c in o["classes"]}
if a.set in ("dev", "test"):
    combos = [cl[i]["rep"] for i in o[a.set]]
elif a.set == "heldout":
    combos = [c["rep"] for c in o["classes"] if c["set"] == "heldout"]
elif a.set == "mircheck":
    combos = [m for i in o["mirror_check_pairs"] for m in cl[i]["members"]]
elif a.set.startswith("ids:"):
    combos = [[int(x) for x in s.split("+")] for s in a.set[4:].split(";")]
else:
    raise SystemExit("unknown set " + a.set)
grp = ["+".join(map(str, c)) for c in combos]
chunks = [grp[i:i + a.gpj] for i in range(0, len(grp), a.gpj)]
if a.set == "mircheck":   # W_P0_MIRPAIR=K: per job [A_1..A_K, M(A_1)..M(A_K)]; env i (i % 2K < K) pairs with env i + K
    A = [cl[i]["members"][0] for i in o["mirror_check_pairs"]]; B = [cl[i]["members"][1] for i in o["mirror_check_pairs"]]
    chunks = []
    for s0 in range(0, len(A), a.pairs):
        aa, bb = A[s0:s0 + a.pairs], B[s0:s0 + a.pairs]
        chunks.append(["+".join(map(str, c)) for c in aa] + ["+".join(map(str, c)) for c in bb])
    a.nofault = 0
    a.env = (a.env + " " if a.env else "") + f"W_P0_MIRPAIR={a.pairs}"
if a.nofault:
    chunks[0] = [""] * a.nofault + chunks[0]
base = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1" + (" " + a.env if a.env else "")
for j, ch in enumerate(chunks):
    print(f"{a.prefix}_{j}|ca|{a.model}|{a.per * len(ch)}|{base} W_DMASK=grp:{';'.join(ch)}|--checkpoint {a.ck}{' ' + a.args if a.args else ''}|{a.modes}")
