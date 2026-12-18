"""12-13 plan item 15 readout (rules fixed before results: master_plan_v3 item 15 + "审稿后改定" + "启动前核对后的修改" + its review result
+ coordinator 14:3x on (ii)). Single seed; numbers + literal readings. Metric: W cell, dep, strict cont; teacher-combo lines 'combo;mirror'
x 1000 (G15W_<p>_<model>; 15-A teachers on the identical G15AW_<p>_<key> lines); dev set = 9 G1W blocks, classes = mirror classes.
Points (method vs same-point control): N26 = N26M vs N26C; N90 (main) = N90M20 vs N90C20 at +1500 (model_15996); N90@3000 = N90M20X vs N90C20X;
N90-40 = N90M40 vs N90C40 (only for (vi), others listed).
 (i)  per point: sum over the point's teachers (minus (v) not-enough ones) of (student - control) / sum of (teacher - control) on the teacher
      combos (own + mirror pooled) = main closure; per-teacher closure listed; "被老师拖累" = # teachers with student - control <= -0.05.
      >= 0.7 "装得进"; <= 0.4 "被稀释"; else as is.
 (ii) k2 layer (N90 main): class-equal mean over the 49 dev k2 classes, method - control >= +0.05 "整层提高", < +0.02 "整层没提高", else as is;
      if the available advantage (results/p0/g15_adv.json adv_15a) < 0.07: 49-class caliber "老师余量不足，读不出", read only the 24 classes
      with control <= 0.80 (same thresholds; conclusion worded "坏 2 个里对照 ≤ 0.80 的类"). Absolute values and PLAIN-CONT 0.783
      (robot-weighted) listed.
 (iii) within the pair: [dev k3 classes that are supersets of a k2 teacher class of the point (mirror-aware) and are not teacher classes]
      (m - c) minus [the other non-teacher dev k3 classes] (m - c): >= +0.04 "带动", within +-0.02 "没带动", else 读不出; k3 big class listed.
 (iv) none, k1, k4 big classes, untaught dev k2 classes pooled (class-equal), k3 big class: m - c >= -0.03 ok; [-0.045, -0.03) 读不出; else 代价.
 (v)  final [TEACH-PERT] distance (sample-weighted direct / mirror) > 1.2 -> "不够量" (excluded from (i)); N90 20 %: if more than half are
      not enough, the main reading moves to +3000 (written).
 (vi) N90: closure(40 %) - closure(20 %) >= 0.15 and (iv) of 40 % not violated -> "稀释可以用提高抽样份额补回"; else as is.
12-13 21:10 revision of (v) for N90 (plan item 15 "(v) 够量检查的修订"; written after seeing N26, reviewed; N26 not re-judged):
 N90: (i) over ALL teachers (no exclusion), per-teacher distance and # not enough printed; (v) only blocks negative conclusions
 ("被稀释" / below 0.7 is read only on the enough teachers). Reading points: main +1500; >= 0.7 (and (iv) / dragged ok at the same
 checkpoint) -> "装得进", +3000 listed, "不稳定" if +3000 < 0.7; +1500 not met and not-enough > half -> read +3000; +3000 still not met and
 still not enough > half -> "读不出". Any (iv) "代价" or a dragged teacher at that checkpoint voids a positive reading. 1.2 / 0.7 / 0.4 unchanged.
 N26 output unchanged plus one fixed-wording line with the all-teacher observation (no verdict).
Usage (from gram_innov): g15_read.py [--out results/p0/g15_read.json]"""
import json, os, re, sys
import numpy as np
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
canon = lambda c: c if c == "none" else min(c, mir(c), key=lambda s: [int(x) for x in s.split("+")])
P = lambda c: c.replace("+", "p")
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
CM = [l.rstrip("\n").split("|") for l in open("scripts/cmap/cm_models.txt") if l.count("|") >= 4]
MIS = []


def rob(jid, ck):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): MIS.append(jid); return None
    c = json.load(open(f + ".json"))["checkpoint"]; assert c.endswith(ck), (jid, c)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


def line_mean(jid, ck):
    r = rob(jid, ck)
    return None if r is None else float(r[0].mean())


def dev(K, ck):
    pc = {}
    for b in BL:
        r = rob(f"G1W_{K}_{b}", ck)
        if r is None: return None
        g = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
        cls = np.array([canon(g[x]) if g[x] else "none" for x in r[1]])
        for c in np.unique(cls): pc.setdefault(c, []).append(r[0][cls == c])
    return {c: (float(np.concatenate(v).mean()), int(sum(len(x) for x in v))) for c, v in pc.items()}


kof = lambda c: 0 if c == "none" else len(c.split("+"))
big = lambda D, k: float(np.mean([v[0] for c, v in D.items() if kof(c) == k]))


def teachers(path):
    out = []
    for l in open(path):
        if l.startswith("#") or "|" not in l: continue
        c, p = l.strip().split("|"); run = os.path.basename(os.path.dirname(p)); ck = os.path.basename(p)
        suf = "go2w_" + run.split("_go2w_", 1)[1]
        key = [r[0] for r in CM if r[1] == suf and r[4] == ck]
        assert key, (c, suf, ck)
        out.append(dict(combo=c, key=key[0], ck=ck, tag=suf, a15=suf.startswith("go2w_15a")))
    return out


def teacher_val(t):
    if t["a15"]: return line_mean(f"G15AW_{P(t['combo'])}_{t['key']}", t["ck"])
    return line_mean(f"G15W_{P(t['combo'])}_{t['key']}", t["ck"])


def dist(tag):
    lg = f"runs/_console/{tag}.log"
    if not os.path.exists(lg): return None
    ls = [l for l in open(lg, errors="replace") if "[TEACH-PERT]" in l]
    if not ls: return None
    out = {}
    for c, x, y, nx, ny in re.findall(r"([0-9+]+) ([0-9.]+)/([0-9.]+) \((\d+)/(\d+)\)", ls[-1]):
        out[c] = (float(x) * int(nx) + float(y) * int(ny)) / max(int(nx) + int(ny), 1)
    return dict(it=int(re.search(r"it (\d+)", ls[-1]).group(1)), d=out, not_enough=[c for c, v in out.items() if v > 1.2])


def point(name, mk, ck_m, mtag, ck_c, tfile):
    if not os.path.exists(tfile): return dict(point=name, status="incomplete")
    TS = teachers(tfile); V = dict(point=name)
    M = {t["combo"]: line_mean(f"G15W_{P(t['combo'])}_{mk[0]}", ck_m) for t in TS}
    C = {t["combo"]: line_mean(f"G15W_{P(t['combo'])}_{mk[1]}", ck_c) for t in TS}
    TV = {t["combo"]: teacher_val(t) for t in TS}
    DM, DC = dev(mk[0], ck_m), dev(mk[1], ck_c)
    if None in list(M.values()) + list(C.values()) + list(TV.values()) or DM is None or DC is None:
        return dict(point=name, status="incomplete")
    ds = dist(mtag); ne = set(ds["not_enough"]) if ds else set()
    ne = {c for c in ne if c in M} | {canon(c) for c in ne if canon(c) in M}
    per = {c: dict(teacher=TV[c], student=M[c], control=C[c], t_c=TV[c] - C[c], s_c=M[c] - C[c],
                   closure=(M[c] - C[c]) / (TV[c] - C[c]) if abs(TV[c] - C[c]) > 1e-9 else None, not_enough=c in ne) for c in M}
    use = [c for c in per if not per[c]["not_enough"]]
    num, den = sum(per[c]["s_c"] for c in use), sum(per[c]["t_c"] for c in use)
    cl = num / den if den else None
    V["i"] = dict(closure_sum_ratio=cl, n_used=len(use), per_teacher=per, dragged=[c for c in per if per[c]["s_c"] <= -0.05],
                  reading=None if cl is None else ("装得进" if cl >= 0.7 else ("被稀释" if cl <= 0.4 else "其间，照实写")))
    V["v"] = dict(final=ds, not_enough=sorted(ne), n_not_enough=len(ne), n_teachers=len(per))
    # 12-13 21:10 revision: all-teacher closure (N90 main (i); N26 observation only) and the enough-only closure (negative readings)
    na, da = sum(per[c]["s_c"] for c in per), sum(per[c]["t_c"] for c in per)
    V["i_all"] = dict(closure_sum_ratio=na / da if da else None, num=na, den=da, n=len(per),
                      per_min=min((e["closure"] for e in per.values() if e["closure"] is not None), default=None),
                      per_max=max((e["closure"] for e in per.values() if e["closure"] is not None), default=None))
    V["i_enough"] = dict(closure_sum_ratio=cl, n=len(use))
    for c in per: per[c]["distance"] = (ds["d"].get(c, ds["d"].get(mir(c))) if ds else None)
    # dev
    tk2 = {canon(c) for c in per if kof(c) == 2}
    k2 = [c for c in DM if kof(c) == 2]; k3 = [c for c in DM if kof(c) == 3]
    tier = json.load(open("results/p0/g15_list.json"))["k2_le080_all"]
    d = lambda cs: float(np.mean([DM[c][0] - DC[c][0] for c in cs])) if cs else None
    absm = lambda D, cs: float(np.mean([D[c][0] for c in cs]))
    rw = lambda D, cs: float(sum(D[c][0] * D[c][1] for c in cs) / sum(D[c][1] for c in cs))
    V["ii_data"] = dict(d49=d(k2), d24=d([c for c in k2 if c in tier]), n24=len([c for c in k2 if c in tier]),
                        abs49=(absm(DM, k2), absm(DC, k2)), abs24=(absm(DM, [c for c in k2 if c in tier]), absm(DC, [c for c in k2 if c in tier])),
                        robot_weighted49=(rw(DM, k2), rw(DC, k2)), plain_cont_robot_weighted=0.783)
    sup = lambda c: any(set(map(int, t.split("+"))) <= set(map(int, c.split("+"))) or set(map(int, mir(t).split("+"))) <= set(map(int, c.split("+"))) for t in tk2)
    tset = {canon(c) for c in per}
    g1 = [c for c in k3 if c not in tset and sup(c)]; g2 = [c for c in k3 if c not in tset and not sup(c)]
    x = None if not g1 or not g2 else d(g1) - d(g2)
    V["iii"] = dict(diff=x, n_sup=len(g1), n_other=len(g2), d_sup=d(g1), d_other=d(g2), k3_big=big(DM, 3) - big(DC, 3),
                    reading=None if x is None else ("带动" if x >= 0.04 else ("没带动" if abs(x) <= 0.02 else "读不出")))
    rd = lambda v: "ok" if v >= -0.03 else ("读不出" if v >= -0.045 else "代价")
    iv = {k: big(DM, kk) - big(DC, kk) for k, kk in (("none", 0), ("k1", 1), ("k4", 4), ("k3", 3))}
    iv["k2_untaught"] = d([c for c in k2 if c not in tk2])
    V["iv"] = {k: dict(d=v, reading=rd(v)) for k, v in iv.items()}
    V["big"] = {k: (big(DM, kk), big(DC, kk)) for k, kk in (("none", 0), ("k1", 1), ("k2", 2), ("k3", 3), ("k4", 4))}
    V["positive_valid"] = not V["i"]["dragged"] and all(e["reading"] != "代价" for e in V["iv"].values())   # 21:10: same checkpoint
    return V


def n90_reading(a, b):   # 12-13 21:10 rule; a = +1500 point, b = +3000 point
    ok = lambda v: v.get("status") != "incomplete"
    if not ok(a): return dict(reading="incomplete")
    half = lambda v: v["v"]["n_not_enough"] > v["v"]["n_teachers"] / 2
    pos = lambda v: v["i_all"]["closure_sum_ratio"] is not None and v["i_all"]["closure_sum_ratio"] >= 0.7
    def neg(v):   # negative / in-between only on the enough teachers
        x = v["i_enough"]["closure_sum_ratio"]
        if not v["i_enough"]["n"] or x is None: return "读不出（无够量老师）"
        return "被稀释（够量老师上）" if x <= 0.4 else ("装得进（够量老师上）" if x >= 0.7 else "其间，照实写（够量老师上）")
    if pos(a):
        if not a["positive_valid"]: return dict(point=1500, reading="肯定性读数不成立（(iv) 代价或被老师拖累）")
        if ok(b): return dict(point=1500, reading="不稳定" if b["i_all"]["closure_sum_ratio"] < 0.7 else "装得进", at3000=b["i_all"]["closure_sum_ratio"])
        return dict(point=1500, reading="装得进", at3000="pending")
    if not half(a): return dict(point=1500, reading=neg(a))
    if not ok(b): return dict(point=3000, reading="pending (+1500 未达标且不够量过半，改读第 3000 轮)")
    if pos(b): return dict(point=3000, reading="装得进" if b["positive_valid"] else "肯定性读数不成立（(iv) 代价或被老师拖累）")
    if half(b): return dict(point=3000, reading="读不出")
    return dict(point=3000, reading=neg(b))


R = {}
R["N26"] = point("N26", ("N26M", "N26C"), "model_15996.pt", "go2w_n26_m", "model_15996.pt", "tmp/teach_n26/teachers.txt")
if os.path.exists("tmp/teach_n90/teachers.txt"):
    R["N90"] = point("N90 20% +1500", ("N90M20", "N90C20"), "model_15996.pt", "go2w_n90_m20", "model_15996.pt", "tmp/teach_n90/teachers.txt")
    R["N90_3000"] = point("N90 20% +3000", ("N90M20X", "N90C20X"), "model_17496.pt", "go2w_n90_m20", "model_17496.pt", "tmp/teach_n90/teachers.txt")
    R["N90_40"] = point("N90 40%", ("N90M40", "N90C40"), "model_15996.pt", "go2w_n90_m40", "model_15996.pt", "tmp/teach_n90/teachers.txt")
    A = json.load(open("results/p0/g15_adv.json"))["adv"] if os.path.exists("results/p0/g15_adv.json") else None
    R["N90_reading"] = n90_reading(R["N90"], R["N90_3000"])
    main = R["N90_3000"] if R["N90_reading"].get("point") == 3000 else R["N90"]
    if main is R["N90_3000"]: R["main_moved_to_3000"] = True
    if main.get("status") != "incomplete" and A:
        dd = main["ii_data"]; th = lambda v: "整层提高" if v >= 0.05 else ("整层没提高" if v < 0.02 else "其间，照实写")
        if A["adv_15a"] < 0.07:
            R["ii"] = dict(adv=A["adv_15a"], caliber49="老师余量不足，读不出", caliber24=th(dd["d24"]).replace("整层", "对照 ≤ 0.80 的类"), d24=dd["d24"], d49=dd["d49"])
        else:
            R["ii"] = dict(adv=A["adv_15a"], caliber49=th(dd["d49"]), caliber24=th(dd["d24"]).replace("整层", "对照 ≤ 0.80 的类"), d24=dd["d24"], d49=dd["d49"])
    if R["N90_40"].get("status") != "incomplete" and main.get("status") != "incomplete":
        dcl = R["N90_40"]["i"]["closure_sum_ratio"] - main["i"]["closure_sum_ratio"]
        bad = any(v["reading"] != "ok" for v in R["N90_40"]["iv"].values())
        R["vi"] = dict(d_closure=dcl, iv40_ok=not bad, reading="稀释可以用提高抽样份额补回" if dcl >= 0.15 and not bad else "照实写")
R["missing"] = MIS
print("本规则在看到 N26 结果后修订（12-13 21:10）")
for k, v in R.items():
    if isinstance(v, dict) and "i" in v:
        p = lambda x: "-" if x is None else f"{x:+.3f}"
        print(f"== {v['point']}: (i) closure {p(v['i']['closure_sum_ratio'])} ({v['i']['n_used']} teachers) -> {v['i']['reading']}; dragged {v['i']['dragged']}")
        for c, e in v["i"]["per_teacher"].items():
            print(f"     {c:10s} T {e['teacher']:.3f} S {e['student']:.3f} C {e['control']:.3f} | T-C {e['t_c']:+.3f} S-C {e['s_c']:+.3f} closure {p(e['closure'])}{' NOT ENOUGH' if e['not_enough'] else ''}")
        print(f"   (ii data) k2 49: {p(v['ii_data']['d49'])}  24 (ctrl <= 0.80, n {v['ii_data']['n24']}): {p(v['ii_data']['d24'])}  abs49 {v['ii_data']['abs49']}")
        print(f"   (iii) {p(v['iii']['diff'])} (sup {v['iii']['n_sup']} {p(v['iii']['d_sup'])}, other {v['iii']['n_other']} {p(v['iii']['d_other'])}; k3 big {p(v['iii']['k3_big'])}) -> {v['iii']['reading']}")
        print("   (iv) " + " ".join(f"{k} {p(e['d'])}({e['reading']})" for k, e in v["iv"].items()))
        print(f"   (v) not enough {v['v']['n_not_enough']}/{v['v']['n_teachers']} {v['v']['not_enough']}")
        ia = v["i_all"]
        if k == "N26":   # 21:10: fixed wording, no verdict
            print(f"   距离未降到 1.2 时的观测值：学生拿到老师相对对照优势的 {ia['closure_sum_ratio']:.2f}（差的总和之比 {ia['num']:.2f} ÷ {ia['den']:.2f}，"
                  f"逐老师 {ia['per_min']:.2f}–{ia['per_max']:.2f}，单种子）；不触发任何事先写的判定。")
        else:
            print(f"   (i, 21:10 rule) all {ia['n']} teachers closure {p(ia['closure_sum_ratio'])} ({ia['num']:+.3f} / {ia['den']:+.3f}); enough-only "
                  f"{p(v['i_enough']['closure_sum_ratio'])} (n {v['i_enough']['n']}); positive valid at this checkpoint {v['positive_valid']}")
            print("   distances: " + " ".join(f"{c} {'-' if e['distance'] is None else round(e['distance'], 3)}" for c, e in v["i"]["per_teacher"].items()))
    elif isinstance(v, dict) and v.get("status") == "incomplete":
        print(f"== {v['point']}: incomplete")
for k in ("N90_reading", "ii", "vi", "main_moved_to_3000"):
    if k in R: print(k, R[k])
if MIS: print("MISSING:", len(MIS), MIS[:12])
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1, default=float)
