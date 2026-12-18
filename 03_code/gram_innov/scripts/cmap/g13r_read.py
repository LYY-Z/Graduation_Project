"""12-13 plan item 14 (13-R) readout; rules fixed before the results (item 14 text + 审稿后改定 + 复审补充). Single seed; numbers + literal readings.
Data (all W cell, dep, strict cont; model_15996 unless noted):
 supersets: SUPW_<t>_<KEY> (one line per teacher t, 500 robots per superset, own side; same robots for every model). Teacher scores and the
   old control mean (P1C1-4) from step 1 (results/p0/p1_reach_sup.json gives L, L*, owners). Closure denominators use the teacher re-evaluated
   with eval seed 2 (SUPW2_<t>_<teacher>, plan "已知局限"), with R0 from the same seed-1 lines as R1.
 original 10 combos: P1TW_<k>_<KEY> (5 mirror-pair lines); dev: G1W_<KEY>_<blk> (classes as p1_a3d_read.dev).
Rows are (teacher, combo); an L combo counts only under its owner teacher. Merging: first per teacher (mean over its combos), then mean over
teachers that have >= 3 combos in the list (teachers with fewer are listed, not counted).
 (i)  on L: R1 - R0 >= +0.10 and closure >= 0.5 -> "教得进一片"; R1 - R0 < +0.03 -> "教不进"; else as is. Closure per teacher =
      mean(R1 - R0) / mean(teacher2 - R0) over its L combos with teacher2 - R0 >= 0.05; the others are counted as "对照靠多抽样已追上老师".
 (ii) on L* (main) and L (reported): R1 - R2 >= +0.05 -> "扩大教学范围本身有用"; |R1 - R2| <= 0.02 -> "扩大范围没有额外作用"; else as is.
      L* < 8 combos -> "可教的余量太小，读不出".
      If only one teacher has >= 3 list combos: (i)(ii) are labelled "只对该老师".
 (iii) original 10 combos: R1 mean >= 0.83 -> "原组合保持" (G1b method mean 0.858); R1 - R2 >= -0.03 reported (teaching neighbours did not
      hurt the original combos); R1 - R0 and R2 - R0 reported.
 (iv) dev big classes: R1 - R0 and R2 - R0 >= -0.03 ok; [-0.045, -0.03) unreadable; < -0.045 cost.
 (v)  supersets not in L (excluding other teachers' own combos): merged R1 - R0 >= -0.05 -> no harm to other neighbours.
 (vi) per teacher: taught classes = 1 (own) + #L combos with R1 - R0 >= +0.10 (vs R0) and, second caliber, with R1 - R2 >= +0.10 (vs R2);
      >= 5 -> 达标, < 2 -> 不达标, else as is; mean over teachers; coverage multiple = #combos / 4 teachers. Only one teacher 达标 ->
      "只对该老师成立".
 (vii) enough: per arm (R1, R2) and teacher, final [TEACH-PERT] distance (sample-weighted direct / mirror) > 1.2 -> "不够量".
 (viii) single L combos with R1 - R0 <= -0.05: "被老师拖累", count and teacher.
 (ix) R0 - old control mean (P1C1-4, step 1) on L merged: what extra sampling alone does.
Usage (from gram_innov): g13r_read.py [--out results/p0/g13r_read.json]"""
import json, os, re, sys
import numpy as np
# 12-13 13:1x coordinator: R2 cancelled (L* = 6 < 8 -> (ii) "可教的余量太小，读不出" by the pre-written rule); all R2 parts removed
A = {"R1": "P13R1", "R0": "P13R0"}; TAG = {"R1": "go2w_p1ar_r1"}
SJ = json.load(open("results/p0/p1_reach_sup.json"))
TE = {t: (e["teacher"], e["own"]) for t, e in SJ.items() if t not in ("ALL", "missing")}
MIS = []


def cont_of(jid, ck):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): MIS.append(jid); return None
    c = json.load(open(f + ".json"))["checkpoint"]; assert c.endswith(ck), (jid, c)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


sup = lambda c: ["+".join(str(x) for x in sorted(set(map(int, c.split("+"))) | {m})) for m in range(16) if m not in set(map(int, c.split("+")))]
rows = []   # (t, combo, dict)
for t, (K, c) in TE.items():
    S = sup(c); D = {a: cont_of(f"SUPW_{t}_{k}", "model_15996.pt") for a, k in A.items()}
    T2 = cont_of(f"SUPW2_{t}_{K}", "model_15996.pt")
    if any(v is None for v in D.values()): continue
    for i, s in enumerate(S):
        e = dict(SJ[t]["combos"][s]); n = e["n"]
        for a in A: assert int((D[a][1] == i).sum()) == n; e[a] = float(D[a][0][D[a][1] == i].mean())
        e["teacher2"] = float(T2[0][T2[1] == i].mean()) if T2 is not None else None
        e["inL"] = s in SJ[t]["L"]; e["inLs"] = s in SJ[t]["Lstar"]
        e["L_other_owner"] = (not e["inL"]) and any(s in SJ[u]["L"] for u in TE if u != t)
        rows.append((t, s, e))
R = {"missing": MIS}
if MIS:
    print("MISSING (readout incomplete):", MIS)


def per_teacher(sel, f):
    out = {}
    for t in TE:
        v = [f(e) for (u, s, e) in rows if u == t and sel(e)]
        if v: out[t] = dict(n=len(v), mean=float(np.mean(v)))
    return out


def merged(pt):
    cnt = {t: x for t, x in pt.items() if x["n"] >= 3}
    return dict(per_teacher=pt, counted=list(cnt), mean=float(np.mean([x["mean"] for x in cnt.values()])) if cnt else None,
                only_one=len(cnt) == 1)


if rows and not MIS:
    V = {}
    inL = lambda e: e["inL"]; inLs = lambda e: e["inLs"]
    d10 = merged(per_teacher(inL, lambda e: e["R1"] - e["R0"]))
    clo = {}
    for t in TE:
        el = [e for (u, s, e) in rows if u == t and e["inL"] and e["teacher2"] - e["R0"] >= 0.05]
        caught = [s for (u, s, e) in rows if u == t and e["inL"] and e["teacher2"] - e["R0"] < 0.05]
        if any(u == t and e["inL"] for (u, s, e) in rows):
            clo[t] = dict(n_eligible=len(el), caught_up_by_sampling=caught,
                          closure=float(np.mean([e["R1"] - e["R0"] for e in el]) / np.mean([e["teacher2"] - e["R0"] for e in el])) if el else None)
    cc = [clo[t]["closure"] for t in d10["counted"] if clo.get(t, {}).get("closure") is not None]
    mc = float(np.mean(cc)) if cc else None
    m = d10["mean"]
    rd = None if m is None else ("教得进一片" if (m >= 0.10 and mc is not None and mc >= 0.5) else ("教不进" if m < 0.03 else "其间，照实写"))
    V["i"] = dict(R1_R0=d10, closure=clo, closure_mean=mc, reading=rd, only_teacher=d10["counted"][0] if d10["only_one"] else None)
    nLs = sum(1 for (u, s, e) in rows if e["inLs"])
    V["ii"] = dict(n_Lstar=nLs, reading="可教的余量太小，读不出（L* = %d < 8；R2 按事先规则取消）" % nLs)
    # (iii) original 10 combos
    CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
    orig = {}
    for a, k_ in A.items():
        v = []
        for k, c, mc_ in CASES:
            r = cont_of(f"P1TW_{k}_{k_}", "model_15996.pt")
            if r is None: break
            v += [float(r[0][r[1] == 0].mean()), float(r[0][r[1] == 1].mean())]
        orig[a] = float(np.mean(v)) if len(v) == 10 else None
    V["iii"] = dict(mean10=orig, R1_R0=None if None in orig.values() else orig["R1"] - orig["R0"],
                    reading=None if orig["R1"] is None else ("原组合保持" if orig["R1"] >= 0.83 else "份额减半后收益不足"))
    # (iv) dev
    BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
    T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}
    kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
    def dev(K):
        pc = {}
        for b in BL:
            r = cont_of(f"G1W_{K}_{b}", "model_15996.pt")
            if r is None: return None
            groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";")
            cls = np.array([groups[x] if groups[x] else "none" for x in r[1]])
            for c in np.unique(cls): pc.setdefault(c, []).append(r[0][cls == c])
        pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
        return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}
    dv = {a: dev(k) for a, k in A.items()}
    iv = {}
    if None not in dv.values():
        for a in ("R1",):
            for k in ("none", "k1", "k2", "k3", "k4"):
                d = dv[a][k] - dv["R0"][k]; iv[f"{a}:{k}"] = dict(d=d, reading="ok" if d >= -0.03 else ("读不出" if d >= -0.045 else "代价"))
    V["iv"] = dict(dev=dv, diffs=iv)
    # (v) non-L supersets (not another teacher's own combo, not in another teacher's L)
    nonL = lambda e: (not e["inL"]) and (not e["other_teacher"]) and (not e["L_other_owner"])
    v5 = merged(per_teacher(nonL, lambda e: e["R1"] - e["R0"]))
    allv = [e["R1"] - e["R0"] for (u, s, e) in rows if nonL(e)]
    V["v"] = dict(per_teacher=v5["per_teacher"], pooled=float(np.mean(allv)) if allv else None, n=len(allv),
                  reading=None if not allv else ("没有伤到别的邻居" if np.mean(allv) >= -0.05 else "伤到别的邻居（< -0.05）"))
    # (vi)
    vi = {}
    for t in TE:
        Lr = [e for (u, s, e) in rows if u == t and e["inL"]]
        a0 = 1 + sum(e["R1"] - e["R0"] >= 0.10 for e in Lr)
        f_ = lambda x: "达标" if x >= 5 else ("不达标" if x < 2 else "其间")
        vi[t] = dict(n_L=len(Lr), taught_vs_R0=a0, reading_vs_R0=f_(a0))
    ok0 = [t for t in vi if vi[t]["reading_vs_R0"] == "达标"]
    V["vi"] = dict(per_teacher=vi, mean_taught_vs_R0=float(np.mean([x["taught_vs_R0"] for x in vi.values()])),
                   coverage_multiple_vs_R0=sum(x["taught_vs_R0"] - 1 for x in vi.values()) / 4,
                   only_teacher=ok0[0] if len(ok0) == 1 else None, n_teachers_ok_vs_R0=len(ok0))
    # (vii)
    def dist(a):
        lg = f"runs/_console/{TAG[a]}.log"
        if not os.path.exists(lg): return None
        ls = [l for l in open(lg, errors="replace") if "[TEACH-PERT]" in l]
        if not ls: return None
        out = {}
        for c, x, y, nx, ny in re.findall(r"([0-9+]+) ([0-9.]+)/([0-9.]+) \((\d+)/(\d+)\)", ls[-1]):
            out[c] = (float(x) * int(nx) + float(y) * int(ny)) / max(int(nx) + int(ny), 1)
        return dict(it=int(re.search(r"it (\d+)", ls[-1]).group(1)), d=out, not_enough=[c for c, v in out.items() if v > 1.2])
    V["vii"] = {a: dist(a) for a in ("R1",)}
    # (viii), (ix)
    dr = [(u, s) for (u, s, e) in rows if e["inL"] and e["R1"] - e["R0"] <= -0.05]
    V["viii"] = dict(n=len(dr), combos=dr)
    V["ix"] = merged(per_teacher(inL, lambda e: e["R0"] - e["ctrl"]))
    R["verdicts"] = V; R["rows"] = [dict(e, teacher_tag=u, combo=s) for (u, s, e) in rows]   # 20:5x fix: e already holds "teacher" (score) from SJ
    p = lambda x: "-" if x is None else f"{x:+.3f}"
    print(f"(i)  L, R1 - R0 merged {p(m)} (teachers counted {d10['counted']}), closure mean {mc}; -> {rd}" + (f" [只对该老师 {V['i']['only_teacher']}]" if V['i']['only_teacher'] else ""))
    for t, x in d10["per_teacher"].items(): print(f"     {t}: n {x['n']} R1-R0 {x['mean']:+.3f} closure {clo[t]['closure']} caught-up {clo[t]['caught_up_by_sampling']}")
    print(f"(ii) {V['ii']['reading']}")
    print(f"(iii) orig 10: {orig}; R1-R0 {p(V['iii']['R1_R0'])} -> {V['iii']['reading']}")
    print("(iv) " + " ".join(f"{k} {e['d']:+.3f}({e['reading']})" for k, e in iv.items()))
    print(f"(v)  non-L supersets R1 - R0 pooled {p(V['v']['pooled'])} (n {V['v']['n']}) -> {V['v']['reading']}")
    print(f"(vi) " + " | ".join(f"{t}: vs R0 {x['taught_vs_R0']} {x['reading_vs_R0']}" for t, x in vi.items())
          + f"; coverage multiple vs R0 {V['vi']['coverage_multiple_vs_R0']:.2f}" + (f" [只对该老师成立 {V['vi']['only_teacher']}]" if V['vi']['only_teacher'] else ""))
    print(f"(vii) " + " | ".join(f"{a}: {'-' if x is None else x['not_enough']}" for a, x in V["vii"].items()))
    print(f"(viii) 被老师拖累: {len(dr)} {dr}")
    print(f"(ix) R0 - old ctrl on L merged {p(V['ix']['mean'])}")
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1, default=float)
