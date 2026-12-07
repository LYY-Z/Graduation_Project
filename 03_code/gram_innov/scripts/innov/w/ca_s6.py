"""12-08 step 6 tables (upright = survived 20 s and upright at the end; tracking = no-fault robots after 5 s).
Usage: python ca_s6.py results/ca results/ca/groups_B2.json"""
import json
import os
import sys

import numpy as np

RD = sys.argv[1]
gcls = np.array(json.load(open(sys.argv[2]))["class"])
C1 = ["1_hip", "1_thigh", "1_calf", "1_wheel"]
C2 = ["2_sameleg_joints", "2_sameleg_joint+wheel", "2_diagonal", "2_mirrored", "2_sameside"]
SPG = [("a", 5, "FL thigh+knee"), ("b", 9, "FL knee+wheel"), ("c", 10, "diag knees FL+RR"), ("d", 11, "thighs FL+FR"),
       ("e", 1, "whole leg FL"), ("f", 12, "FL thigh+knee + RR knee"), ("g", 13, "4 dead")]
L = []; P = L.append


def ld(f):
    p = os.path.join(RD, f + ".npz")
    return np.load(p) if os.path.exists(p) else None


def upk(d, m):
    return [k for k in d.files if k.startswith(m + "_up") and k[len(m) + 3:].isdigit() and int(k[len(m) + 3:]) > 900][0]


def m3(d, m, sel):
    s = d[m + "_surv"].astype(float); u = s * d[upk(d, m)]; tr = d[m + "_sum_trk_orig"].astype(float) / (15.0 * 1.5)
    return s[sel].mean(), u[sel].mean(), tr[sel].mean()


def sysrow(b2, s3, m):
    b, s = ld(b2), ld(s3)
    if b is None or s is None or m + "_surv" not in b.files:
        return None
    c = gcls[b["fgrp"]]
    r = {"1 dead": np.mean([m3(b, m, c == k)[1] for k in C1]), "2 dead (leg joints)": np.mean([m3(b, m, c == k)[1] for k in C2]),
         "2 wheels": m3(b, m, c == "2_two_wheels")[1], "3 dead": m3(b, m, c == "3_random")[1], "4 dead": m3(b, m, c == "4_random")[1],
         "whole leg": m3(s, m, np.isin(s["fgrp"], [1, 2, 3, 4]))[1], "tracking (no fault)": m3(b, m, c == "none")[2]}
    for k in C2:
        r[k] = m3(b, m, c == k)[1]
    return r


COLS = ["1 dead", "2 dead (leg joints)", "2 wheels", "3 dead", "4 dead", "whole leg", "tracking (no fault)"]
SYS = [("M4 s1 deployed (old best)", "B2_M4s1", "S3_M4s1", "gram"), ("P2 no-info PPO + kdead", "B2_NF", "S3_NF", "gram"),
        ("P3 GRAM + kdead (deployed)", "B2_GK", "S3_GK", "gram"), ("P3 GRAM + kdead, latent zero", "B2_GK", "S3_GK", "zero"),
       ("P3 GRAM + kdead, teacher (true context)", "B2_GK", "S3_GK", "full"),
       ("EXP-P + DAgger round-3 classifier", "DG3_B2", "DG3_S3", "xc"),
       ("P5 h1: fallback P2 for 0.3 s after detection", "HY_B2", "HY_S3", "xch03"), ("P5 h1: fallback 1.0 s", "HY_B2", "HY_S3", "xch10"),
       ("P5 h2: P2 while unsure", "HY_B2", "HY_S3", "xchu"), ("P5 h3: P2 after detection (detection only)", "HY_B2", "HY_S3", "xchd"),
       ("EXP-P true info, 10000 it", "B2_PP", "S3_PP", "full"), ("EXP-P true info, resumed 15000 it", "B2_P20a", "S3_P20a", "full"),
       ("EXP-P true info, resumed 20000 it", "B2_P20b", "S3_P20b", "full"),
       ("EXP-P true info, 2x wider, 5000 it", "B2_PW5k", "S3_PW5k", "full"), ("EXP-P true info, 2x wider, 10000 it", "B2_PW10k", "S3_PW10k", "full"),
       ("EXP-P true info, 2x wider, 15000 it", "B2_PW15k", "S3_PW15k", "full"),
       ("P4 EXP-P hard-case distribution, true info", "B2_PH", "S3_PH", "full")]
ROWS = {}
P("## A. system x fault class (B2 160 configurations + 4 whole legs, fault at 5 s, 4096 robots; upright)\n")
P("| system | " + " | ".join(COLS) + " |"); P("|---|" + "---|" * len(COLS))
for nm, b2, s3, m in SYS:
    r = sysrow(b2, s3, m)
    if r is None:
        P(f"| {nm} | not available |"); continue
    ROWS[nm] = r
    P(f"| {nm} | " + " | ".join(f"{r[k]:.2f}" for k in COLS) + " |")
sp_t0 = [m3(ld(f"SP{l}_t0"), "gram", slice(None)) if ld(f"SP{l}_t0") is not None else (np.nan,) * 3 for l, _, _ in SPG]
sp_sw = [m3(ld(f"SP{l}_sw"), "sw", slice(None)) if ld(f"SP{l}_sw") is not None else (np.nan,) * 3 for l, _, _ in SPG]

P("\n## B. specialist configurations a-g (S3 groups; fault at 5 s unless stated): upright\n")
blk = [("specialist, switch at onset", None), ("specialist, fault from t=0", None),
       ("EXP-P true info 10000 it", ("S3_PP", "full")), ("EXP-P true info, fault from t=0", ("S3t0_PP", "full")),
       ("EXP-P resumed 20000 it", ("S3_P20b", "full")), ("EXP-P 2x wider 10000 it", ("S3_PW10k", "full")), ("EXP-P 2x wider 15000 it", ("S3_PW15k", "full")),
       ("mini-generalist 5000 it", ("S3_MG5k", "full")), ("mini-generalist 5000 it, fault from t=0", ("S3t0_MG5k", "full")),
       ("mini-generalist 10000 it", ("S3_MG10k", "full")), ("mini-generalist 10000 it, fault from t=0", ("S3t0_MG10k", "full"))]
P("| system | " + " | ".join(f"{l} {n}" for l, _, n in SPG) + " | tracking (no fault) |"); P("|---|" + "---|" * (len(SPG) + 1))
MG = {}
for nm, src in blk:
    if src is None:
        v = sp_sw if "switch" in nm else sp_t0
        P(f"| {nm} | " + " | ".join(f"{x[1]:.2f}" for x in v) + " | – |"); continue
    d = ld(src[0])
    if d is None:
        P(f"| {nm} | not available |"); continue
    v = [m3(d, src[1], d["fgrp"] == g) for _, g, _ in SPG]; MG[nm] = v
    P(f"| {nm} | " + " | ".join(f"{x[1]:.2f}" for x in v) + f" | {m3(d, src[1], d['fgrp'] == 0)[2] * (15.0 / 20.0 if 't0' in src[0] else 1.0):.2f} |")
for nm in ("mini-generalist 10000 it", "mini-generalist 10000 it, fault from t=0"):
    if nm in MG:
        d = ld("S3_MG10k" if "t=0" not in nm else "S3t0_MG10k")
        P(f"\n{nm}, survival / upright / tracking per configuration: " + "; ".join(
            f"{l} {x[0]:.2f}/{x[1]:.2f}/{x[2]:.2f}" for (l, _, _), x in zip(SPG, MG[nm])))
dmg = ld("S3_MG10k")
if dmg is not None:
    P("mini-generalist 10000 it on configurations it never trained on (fault at 5 s): whole legs FR/RL/RR " +
      " / ".join(f"{m3(dmg, 'full', dmg['fgrp'] == g)[1]:.2f}" for g in (2, 3, 4)) + "; thigh+knee FR/RL/RR " +
      " / ".join(f"{m3(dmg, 'full', dmg['fgrp'] == g)[1]:.2f}" for g in (6, 7, 8)))

P("\n## C. rule verdicts\n")
# P0 / (b): budget or size
ref = sp_sw
def b_rule(key):
    d = ld(f"S3_{key}"); r = ROWS.get(NMK[key])
    if d is None or r is None:
        return None
    gaps = [ref[i][1] - m3(d, "full", d["fgrp"] == g)[1] for i, (l, g, _) in enumerate(SPG) if l in "abcd"]
    return max(gaps), r["3 dead"]
base = ROWS.get("EXP-P true info, 10000 it")
NMK = {"P20b": "EXP-P true info, resumed 20000 it", "PW10k": "EXP-P true info, 2x wider, 10000 it", "PW15k": "EXP-P true info, 2x wider, 15000 it"}
for key, nm in (("P20b", "resumed to 20000 it"), ("PW10k", "2x wider at 10000 it"), ("PW15k", "2x wider at 15000 it")):
    x = b_rule(key); r = ROWS.get(NMK[key])
    if x is None or base is None:
        P(f"- {nm}: not available"); continue
    g2 = r["2 dead (leg joints)"] - base["2 dead (leg joints)"]; g3 = r["3 dead"] - base["3 dead"]
    P(f"- {nm}: worst gap to the specialists on a-d {x[0]:.2f} (budget/size explains it needs <= 0.05) and B2 3 dead {x[1]:.2f} (needs >= 0.8);"
      f" gain over EXP-P 10000 it: 2 dead {g2:+.2f}, 3 dead {g3:+.2f} (flat = both < 0.03)")
# P1
for nm in ("mini-generalist 10000 it", "mini-generalist 5000 it"):
    if nm in MG:
        gaps = [ref[i][1] - MG[nm][i][1] for i in range(len(SPG))]
        P(f"- P1 {nm} (fault at 5 s) vs specialist switch: gaps " + ", ".join(f"{l} {g:+.2f}" for (l, _, _), g in zip(SPG, gaps)) +
          f" -> within 0.05 on {sum(g <= 0.05 for g in gaps)}/7, >= 0.1 below on {sum(g >= 0.1 for g in gaps)}/7")
    t0 = nm + ", fault from t=0"
    if t0 in MG:
        gaps = [sp_t0[i][1] - MG[t0][i][1] for i in range(len(SPG))]
        P(f"- P1 {t0} vs specialist t=0: gaps " + ", ".join(f"{l} {g:+.2f}" for (l, _, _), g in zip(SPG, gaps)) +
          f" -> within 0.05 on {sum(g <= 0.05 for g in gaps)}/7, >= 0.1 below on {sum(g >= 0.1 for g in gaps)}/7")
# P2 vs classifier-fed
a, b = ROWS.get("P2 no-info PPO + kdead"), ROWS.get("EXP-P + DAgger round-3 classifier")
if a and b:
    P("- P2 no-info minus EXP-P+classifier: " + ", ".join(f"{k} {a[k] - b[k]:+.2f}" for k in COLS))
# P5
hy = [k for k in ROWS if k.startswith("P5")]
if a and b and hy:
    best = max(hy, key=lambda k: ROWS[k]["2 dead (leg joints)"])
    P(f"- P5 best hybrid on 2 dead (leg joints): {best} {ROWS[best]['2 dead (leg joints)']:.2f} vs P2 {a['2 dead (leg joints)']:.2f}, "
      f"EXP-P+classifier {b['2 dead (leg joints)']:.2f} -> margin over the better parent {ROWS[best]['2 dead (leg joints)'] - max(a['2 dead (leg joints)'], b['2 dead (leg joints)']):+.2f} (gate has room needs >= +0.05)")
    for k in hy:
        d = ld("HY_B2"); mm = {"P5 h1: fallback P2 for 0.3 s after detection": "xch03", "P5 h1: fallback 1.0 s": "xch10",
                               "P5 h2: P2 while unsure": "xchu", "P5 h3: P2 after detection (detection only)": "xchd"}[k]
        if d is not None and mm + "_hy_frac" in d.files:
            c = gcls[d["fgrp"]]
            P(f"  - {k}: share of post-onset steps on P2: no fault {d[mm + '_hy_frac'][c == 'none'].mean():.2f}, 2 dead {d[mm + '_hy_frac'][np.isin(c, C2)].mean():.2f}")
print("\n".join(L))
