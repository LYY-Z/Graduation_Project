"""12-13 plan item 13-S: P1-12 mirror check of the 13-S teachers, from EXISTING eval lines (no new evals unless a teacher exceeds 0.03).
All lines used are W cell, dep mode, W_P0_MIRPAIR=1 with groups '<own>;<mirror>' (1000 robots each; robot i + 1000 = mirror of robot i:
mirrored startup state and command), i.e. exactly the P1-12 / P0-2 rule-② setup used in §7.53.12.
Teachers: short = go2w_s1c_<x> model_14700 (+203; lines S1CW14700_<x>_S1C<x>); long = P1-5 specialists P15S1-3 model_15996
(lines P15W_<combo>_P15S<i>); long bFL / g (P1SbFL, P1Sg) already passed in §7.53.12 (re-read here from P1GW_<k>_P1S<k>).
Rule: |mirror - own| <= 0.03 -> passes (mirror side may teach); otherwise re-evaluate with another eval seed and 4000 robots, and only if
still > 0.03 the teacher fails (-> report; that combination's mirror side is not used). Base BBASEX mirror - own reported as reference.
Usage (from gram_innov): g13_mir.py [--out results/p0/g13_mir.json]"""
import json, os, sys
import numpy as np
rng = np.random.default_rng(0)
CK = {"S1C": "model_14700.pt", "P15S": "model_15996.pt", "P1S": "model_15996.pt", "BBASEX": "model_14497.pt"}
LINES = [("short", "2+6+8+13", "S1CW14700_s1_S1Cs1", "S1C"), ("short", "0+1+4+14", "S1CW14700_s2_S1Cs2", "S1C"),
         ("short", "0+5+8+14", "S1CW14700_s3_S1Cs3", "S1C"), ("short", "8+12", "S1CW14700_bFL_S1CbFL", "S1C"),
         ("short", "3+4+6+11", "S1CW14700_g_S1Cg", "S1C"),
         ("long", "2+6+8+13", "P15W_2p6p8p13_P15S1", "P15S"), ("long", "0+1+4+14", "P15W_0p1p4p14_P15S2", "P15S"),
         ("long", "0+5+8+14", "P15W_0p5p8p14_P15S3", "P15S"), ("long", "8+12", "P1GW_bFL_P1SbFL", "P1S"),
         ("long", "3+4+6+11", "P1GW_g_P1Sg", "P1S"),
         ("base", "2+6+8+13", "P15W_2p6p8p13_BBASEX", "BBASEX"), ("base", "0+1+4+14", "P15W_0p1p4p14_BBASEX", "BBASEX"),
         ("base", "0+5+8+14", "P15W_0p5p8p14_BBASEX", "BBASEX"), ("base", "8+12", "P1GW_bFL_BBASEX", "BBASEX"),
         ("base", "3+4+6+11", "P1GW_g_BBASEX", "BBASEX")]
out = {}
for kind, combo, jid, fam in LINES:
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"):
        out[f"{kind}|{combo}"] = dict(line=jid, status="missing"); print(f"{kind:5s} {combo:10s} {jid}: MISSING"); continue
    ck = json.load(open(f + ".json"))["checkpoint"]; assert ck.endswith(CK[fam]), (jid, ck)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm)); g = np.asarray(z["fgrp"])
    o, r = cont[g == 0], cont[g == 1]
    bs = [r[rng.integers(0, len(r), len(r))].mean() - o[rng.integers(0, len(o), len(o))].mean() for _ in range(2000)]
    d = float(r.mean() - o.mean())
    e = dict(line=jid, ckpt=ck.split("/")[-2] + "/" + ck.split("/")[-1], own=float(o.mean()), mirror=float(r.mean()), d=d,
             lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), n=[int(len(o)), int(len(r))])
    if kind != "base": e["status"] = "pass" if abs(d) <= 0.03 else "over 0.03 -> re-eval 4000 robots, new eval seed"
    out[f"{kind}|{combo}"] = e
    print(f"{kind:5s} {combo:10s} own {e['own']:.3f} mirror {e['mirror']:.3f} d {d:+.3f} [{e['lo']:+.3f}, {e['hi']:+.3f}] n {e['n']} {e.get('status', '(reference)')}  {e['ckpt']}")
# re-evaluations (rule ②: other eval seed, 4000 robots per side) for teachers over 0.03: lines G13M2_<x>_<KEY>
REV = {("short", "0+5+8+14"): ("G13M2_s3_S1Cs3", "S1C")}
final = {}
for k, e in out.items():
    kind, combo = k.split("|")
    if kind == "base": continue
    if e.get("status") == "pass": final[k] = "pass"; continue
    if e.get("status") == "missing": final[k] = "pending (line missing)"; continue
    rv = REV.get((kind, combo))
    if rv is None or not os.path.exists(f"results/ca/{rv[0]}.json"): final[k] = "pending (re-eval not done)"; continue
    ck = json.load(open(f"results/ca/{rv[0]}.json"))["checkpoint"]; assert ck.endswith(CK[rv[1]]), (rv, ck)
    z = np.load(f"results/ca/{rv[0]}.npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    cont = up & ((cm < 0.2) | (al >= 0.5 * cm)); g = np.asarray(z["fgrp"]); o, r = cont[g == 0], cont[g == 1]
    d = float(r.mean() - o.mean())
    e["reeval"] = dict(line=rv[0], own=float(o.mean()), mirror=float(r.mean()), d=d, n=[int(len(o)), int(len(r))])
    final[k] = "pass (re-eval)" if abs(d) <= 0.03 else "FAIL (re-eval > 0.03)"
    print(f"re-eval {k}: own {o.mean():.3f} mirror {r.mean():.3f} d {d:+.3f} n {len(o)}/{len(r)} -> {final[k]}")
out["final"] = final
print("final:", final)
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(out, open(sys.argv[2], "w"), indent=1)
