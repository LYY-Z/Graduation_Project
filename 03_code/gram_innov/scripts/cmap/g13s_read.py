"""12-13 plan item 13-S readout (rules fixed before the results: master plan v3 item 13, "审稿后改定" + "复审后再改定").
Arms (1500 its from bbasex 14497, model_15996): short P13SS (teachers +203), long P13SL (teachers +1499), control P13SC (UPW only).
Per combination c of the 5 (own + mirror merged = mean over the 2000 robots of the mirror-pair line, W cell, dep, strict cont):
  student lines G13W_<c>_<KEY>; B = BBASEX (P15W_<c>_BBASEX / P1GW_<k>_BBASEX); T203 = S1CW14700_<x>_S1C<x>; T1500 = P15W_<c>_P15S<i> /
  P1GW_<k>_P1S<k>. All lines are the same mirror-pair job except the model (same robots).
(v)  enough: at the end of training (last [TEACH-PERT] line of the arm's log) a teacher whose imitation distance (sample-weighted mean of
     direct / mirror) > 1.2 is "不够量" and is not counted in (i) (reported for both teacher arms).
(i)  short-arm student >= T203 - 0.03 on >= 4 of the counted combos (of 5) -> "短老师装得进"; <= 2 -> "装不进"; else as is.
(ii) closure = (student - B) / (T1500 - B), mean over the 5 combos, per teacher arm. Valid only if the long arm's mean closure >= 0.6,
     else "(ii) 读不出" and separately "方法在最难组合上装不进 1500 轮老师". If valid: short / long >= 0.8 -> "短老师基本等价于 1500 轮老师，
     造老师的成本约降为 1/7"; <= 0.5 -> "短老师不够"; else the ratio. The long arm is an internal reference only (not compared with G1b's +0.215).
(iii) combos with short student >= T203 + 0.05 AND short student - control >= +0.05: >= 3 of 5 -> "学生超过短老师" (next step designed
     separately). Combos passing (i) but not (iii) are listed as "学生停在短老师水平".
(iv) cost: dev big classes (none, k1-k4; class = mean over its combos, as p1_a3d_read.dev) of each teacher arm - control arm >= -0.03 ok;
     [-0.045, -0.03) unreadable (single seed); < -0.045 cost.
(vi) combos with short student - control <= -0.05: "被短老师拖累", count reported.
The three arms are reported side by side on the 5 combos (control = "只靠多抽样"). Single seed.
Usage (from gram_innov): g13s_read.py [--out results/p0/g13s_read.json]"""
import json, os, re, sys
import numpy as np
C = [("2+6+8+13", "s1", "P15W_2p6p8p13_P15S1", "P15W_2p6p8p13_BBASEX"), ("0+1+4+14", "s2", "P15W_0p1p4p14_P15S2", "P15W_0p1p4p14_BBASEX"),
     ("0+5+8+14", "s3", "P15W_0p5p8p14_P15S3", "P15W_0p5p8p14_BBASEX"), ("8+12", "bFL", "P1GW_bFL_P1SbFL", "P1GW_bFL_BBASEX"),
     ("3+4+6+11", "g", "P1GW_g_P1Sg", "P1GW_g_BBASEX")]
ARM = {"short": "P13SS", "long": "P13SL", "ctrl": "P13SC"}; TAG = {"short": "go2w_p1st_short", "long": "go2w_p1st_long"}
CK = {"P13": "model_15996.pt", "S1C": "model_14700.pt", "P15S": "model_15996.pt", "P1S": "model_15996.pt", "BBASEX": "model_14497.pt"}


def rob(jid, ck):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): return None
    c = json.load(open(f + ".json"))["checkpoint"]; assert c.endswith(ck), (jid, c)
    lg = open(f"logs_console/ca/{jid}.log", errors="replace").read()
    assert re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg), jid
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return float((up & ((cm < 0.2) | (al >= 0.5 * cm))).mean())


BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"


def dev(K):
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"): return None
        assert json.load(open(f + ".json"))["checkpoint"].endswith("model_15996.pt"), f
        z = np.load(f + ".npz"); m = "dep"
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([groups[x] if groups[x] else "none" for x in np.asarray(z["fgrp"])])
        for c in np.unique(cls): pc.setdefault(c, []).append(cont[cls == c])
    pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
    return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}


def dist(arm):   # last [TEACH-PERT] line: per teacher set, sample-weighted mean of direct / mirror imitation distance
    lg = f"runs/_console/{TAG[arm]}.log"
    if not os.path.exists(lg): return None
    ls = [l for l in open(lg, errors="replace") if "[TEACH-PERT]" in l]
    if not ls: return None
    it = re.search(r"it (\d+)", ls[-1]).group(1); out = {}
    for c, a, b, na, nb in re.findall(r"([0-9+]+) ([0-9.]+)/([0-9.]+) \((\d+)/(\d+)\)", ls[-1]):
        out[c] = (float(a) * int(na) + float(b) * int(nb)) / max(int(na) + int(nb), 1)
    return dict(it=int(it), d=out)


R = {"combos": {}}
for c, x, tl, bl in C:
    cp = c.replace("+", "p")
    e = dict(B=rob(bl, CK["BBASEX"]), T203=rob(f"S1CW14700_{x}_S1C{x}", CK["S1C"]),
             T1500=rob(tl, CK["P15S"] if tl.startswith("P15W") else CK["P1S"]))
    for a, K in ARM.items(): e[a] = rob(f"G13W_{cp}_{K}", CK["P13"])
    R["combos"][c] = e
R["dist"] = {a: dist(a) for a in ("short", "long")}
R["dev"] = {a: dev(K) for a, K in ARM.items()}
miss = [f"{c}:{k}" for c, e in R["combos"].items() for k, v in e.items() if v is None] + [f"dev:{a}" for a, v in R["dev"].items() if v is None] + \
       [f"dist:{a}" for a, v in R["dist"].items() if v is None]
R["missing"] = miss
print("combo       B      T203   T1500 | short  long   ctrl  | dist short / long")
for c, e in R["combos"].items():
    f = lambda v: f"{v:.3f}" if v is not None else "  -  "
    ds = {a: (R["dist"][a]["d"].get(c) if R["dist"][a] else None) for a in ("short", "long")}
    print(f"{c:10s} {f(e['B'])}  {f(e['T203'])}  {f(e['T1500'])} | {f(e['short'])}  {f(e['long'])}  {f(e['ctrl'])} | {f(ds['short'])} / {f(ds['long'])}")
if miss:
    print("MISSING (readout incomplete):", miss)
else:
    E = R["combos"]; V = {}
    nev = {c: R["dist"]["short"]["d"].get(c, float("nan")) > 1.2 for c in E}
    V["v_short_not_enough"] = [c for c, b in nev.items() if b]
    V["v_long_not_enough"] = [c for c in E if R["dist"]["long"]["d"].get(c, float("nan")) > 1.2]
    cnt = [c for c in E if not nev[c]]
    i_pass = [c for c in cnt if E[c]["short"] >= E[c]["T203"] - 0.03]
    V["i"] = dict(counted=cnt, passed=i_pass, n=len(i_pass), of=len(cnt),
                  reading="短老师装得进" if len(i_pass) >= 4 else ("装不进" if len(i_pass) <= 2 else "其间，照实写"))
    clo = {a: {c: (E[c][a] - E[c]["B"]) / (E[c]["T1500"] - E[c]["B"]) for c in E} for a in ("short", "long")}
    ms, ml = float(np.mean(list(clo["short"].values()))), float(np.mean(list(clo["long"].values())))
    if ml >= 0.6:
        r = ms / ml
        rd = "短老师基本等价于 1500 轮老师，造老师的成本约降为 1/7" if r >= 0.8 else ("短老师不够" if r <= 0.5 else f"其间，倍数 {r:.2f}")
    else:
        r, rd = None, "(ii) 读不出；方法在最难组合上装不进 1500 轮老师"
    V["ii"] = dict(closure=clo, mean_short=ms, mean_long=ml, ratio=r, reading=rd)
    iii = [c for c in E if E[c]["short"] >= E[c]["T203"] + 0.05 and E[c]["short"] - E[c]["ctrl"] >= 0.05]
    V["iii"] = dict(passed=iii, n=len(iii), reading="学生超过短老师" if len(iii) >= 3 else "未达 3/5",
                    stuck_at_short_teacher=[c for c in i_pass if c not in iii])
    iv = {}
    for a in ("short", "long"):
        for k in ("none", "k1", "k2", "k3", "k4"):
            d = R["dev"][a][k] - R["dev"]["ctrl"][k]
            iv[f"{a}:{k}"] = dict(d=d, reading="ok" if d >= -0.03 else ("读不出（单种子）" if d >= -0.045 else "代价"))
    V["iv"] = iv
    vi = [c for c in E if E[c]["short"] - E[c]["ctrl"] <= -0.05]
    V["vi"] = dict(dragged=vi, n=len(vi))
    R["verdicts"] = V
    print(f"(v)  不够量 short {V['v_short_not_enough']} long {V['v_long_not_enough']} (dist it {R['dist']['short']['it']} / {R['dist']['long']['it']})")
    print(f"(i)  short >= T203 - 0.03: {len(i_pass)}/{len(cnt)} {i_pass} -> {V['i']['reading']}")
    print(f"(ii) closure mean short {ms:.3f} long {ml:.3f} ratio {r if r is None else round(r, 3)} -> {rd}")
    print("     per combo short " + " ".join(f"{c} {v:.2f}" for c, v in clo["short"].items()) + " | long " + " ".join(f"{c} {v:.2f}" for c, v in clo["long"].items()))
    print(f"(iii) short >= T203 + 0.05 and short - ctrl >= 0.05: {len(iii)}/5 {iii} -> {V['iii']['reading']}; 学生停在短老师水平: {V['iii']['stuck_at_short_teacher']}")
    print("(iv) dev class arm - ctrl: " + " ".join(f"{k} {e['d']:+.3f}({e['reading']})" for k, e in iv.items()))
    print(f"     dev: " + " | ".join(f"{a} " + " ".join(f"{k} {v:.3f}" for k, v in R['dev'][a].items()) for a in ARM))
    print(f"(vi) short - ctrl <= -0.05 (被短老师拖累): {len(vi)} {vi}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1, default=float)
