#!/usr/bin/env python3
"""ro_readout.py -- after un-sealing, one command produces every table (Markdown + CSV) and READOUT_REPORT.CN.md.
usage: ro_readout.py [--old-only] [--seeds 1,2] [--manifest FILE] [--out DIR] [--no-boot]
  --old-only  open nothing but the seed-1/2 (and seed-1 literature) main readings; everything else prints 待数据.  REQUIRED while the seal is on.
  --seeds     verification only: restrict every main arm to these seeds (output is labelled 验证用, it is not a judgement of the plan)."""
import os, sys, csv, argparse, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ro_lib as L
from ro_lib import HI, NS, LO, UN, NAME, KS

PEND = "待数据"


class Run:
    def __init__(self, a):
        self.a = a
        self.old_only = a.old_only
        self.seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else None
        self.man = L.read_manifest(a.manifest) if a.manifest else L.build_manifest()
        self.cache, self.tables, self.why = {}, [], {}
        self.out = a.out
        os.makedirs(self.out, exist_ok=True)

    # ---------- data access
    def rows(self, arm, rp):
        """manifest rows of one arm at one read point that belong to the arm (invalid / cut ones excluded)"""
        r = [x for x in self.man if x["arm"] == arm and x["rp"] == rp and x["status"] not in ("invalid", "cut")]
        if self.seeds and arm in L.NETS:
            r = [x for x in r if x["seed"] in self.seeds]
        return r

    def read(self, row, cond="main", force=False):
        """Reading of one manifest row under one condition, or None (待数据)."""
        if row is None:
            return None
        ck = (row["key"], cond)
        if ck in self.cache:
            return self.cache[ck]
        r = self._read(row, cond, force)
        self.cache[ck] = r
        return r

    def _read(self, row, cond, force):
        key, run, arm = row["key"], row["run"], row["arm"]
        if row["status"] not in ("ok",) and not (force and row["status"] == "invalid"):
            return self._miss(key, cond, row["status"])
        old = key in L.OLD_KEYS
        if self.old_only and (cond != "main" or not old):
            return self._miss(key, cond, "封存(--old-only)")
        prefix, parts, want_cmd, m2 = "dep", [], False, None
        if cond == "main":
            parts = [f"{L.CA}/G1W_{key}_{b}" for b in L.BL]; want_cmd = True
        elif cond == "B3":
            parts = [f"{L.EQ}/EQ_B3_{key}_{b}" for b in L.BL]
        elif cond.startswith("B5:"):
            parts = [f"{L.EQ}/EQ_B5_{cond[3:]}_{key}_{b}" for b in L.BL]
        elif cond.startswith("B4:"):
            mode = cond[3:]
            if mode in ("deto_2", "deto_5", "deto_10", "fa", "det"):
                pre = "EQ_B4P_MSYM" if arm == "MSYM" else "EQ_B4"
                prefix = mode
            else:                                   # drop / leg / mirror: only jobs that passed the log check (S-B4-7)
                pre = "EQ_B4P_" + {"drop": "DROP", "leg": "SWAPleg", "mirror": "SWAPmirror"}[mode]
                prefix = "deto_0"; m2 = m2_pass()
            parts = [f"{L.EQ}/{pre}_{key}_{b}" for b in L.K13]
            if m2 is not None and not all(os.path.basename(p) in m2 for p in parts):
                return self._miss(key, cond, "日志核对(M2)未全部通过或未做")
        elif cond.startswith("B7:"):
            _, which, side = cond.split(":")
            n = 4 if which == "test" else 3
            sides = ["rep", "mirror"] if side == "both" else ["rep"]
            parts = [f"{L.EQ}/EQ_B7_{which}_{s}_{key}_{i}" for s in sides for i in range(n)]
        if not all(L.files_ready(p) for p in parts):
            return self._miss(key, cond, "评测文件未齐")
        rd = L.Reading()
        for p in parts:
            try:
                z = L.GATE.load(p + ".npz", key, run if run != "literature" else None)
                rd.add(z, prefix, want_cmd=want_cmd)
            except (zipfile.BadZipFile, EOFError):          # file still being written
                return self._miss(key, cond, "评测文件损坏或正在写")
        return rd.done()

    def _miss(self, key, cond, why):
        self.why[(key, cond)] = why
        return None

    def arm(self, arm, rp, cond="main"):
        """(rows, readings, complete?) of one arm"""
        rows = self.rows(arm, rp)
        R = [self.read(r, cond) for r in rows]
        return rows, R, bool(rows) and all(x is not None for x in R)

    def vals(self, arm, rp, metric="D0.5", cond="main", keep=None, readings=None):
        """{k: [per-seed values]} or None when the arm is incomplete (no judgement on partial seeds)"""
        if readings is None:
            rows, readings, ok = self.arm(arm, rp, cond)
            if not ok:
                return None
        kv = [r.kvals(metric, keep) for r in readings]
        return {k: [v[k] for v in kv] for k in KS if all(k in v for v in kv)}

    # ---------- output
    def table(self, name, title, head, body, note=""):
        self.tables.append((name, title, head, body, note))
        with open(f"{self.out}/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f); w.writerow(head)
            w.writerows([[f"{c:.6f}" if isinstance(c, float) else c for c in r] for r in body])
        with open(f"{self.out}/{name}.md", "w", encoding="utf-8", newline="\n") as f:
            f.write(md_table(title, head, body, note))


def md_table(title, head, body, note=""):
    fm = lambda c: (f"{c:.4f}" if isinstance(c, float) else str(c)).replace("|", "\\|")
    s = f"### {title}\n\n| " + " | ".join(map(fm, head)) + " |\n|" + "---|" * len(head) + "\n"
    s += "".join("| " + " | ".join(map(fm, r)) + " |\n" for r in body) if body else "| " + " | ".join([PEND] + [""] * (len(head) - 1)) + " |\n"
    return s + (f"\n{note}\n" if note else "")


def m2_pass():
    p = f"{L.G35}/b4_patch/M2_REPORT.txt"
    return {l.split()[1] for l in open(p, encoding="utf-8") if l.startswith("PASS ")} if os.path.exists(p) else set()


def sg(x):
    return f"{x:+.3f}"


def pairs_str(p):
    return " ".join(sg(x) for x in p)


def iv(x):
    return f"[{x[0]:+.3f}, {x[1]:+.3f}]" if x else "—"


# ---------------------------------------------------------------- value tables
def values_table(R, name, title, arms, rps, metrics=("D0.5",), cond="main", note=""):
    head = ["网络", "读点", "种子", "数据键", "指标", "状态"] + list(KS)
    body = []
    for arm in arms:
        for rp in rps:
            rows = R.rows(arm, rp)
            for m in metrics:
                got = []
                for x in rows:
                    r = R.read(x, cond)
                    if r is None:
                        body.append([NAME[arm], rp, x["seed"], x["key"], m, PEND + "：" + R.why.get((x["key"], cond), "")] + [""] * 5)
                    else:
                        v = r.kvals(m); got.append(v)
                        body.append([NAME[arm], rp, x["seed"], x["key"], m, "" if not x["replaces"] else f"替补种子{x['replaces']}"] + [v.get(k, "") for k in KS])
                if got and len(got) == len(rows):
                    body.append([NAME[arm], rp, "均值", f"n={len(got)}", m, ""] + [float(np.mean([v[k] for v in got])) if all(k in v for v in got) else "" for k in KS])
                    body.append([NAME[arm], rp, "范围", "", m, ""] + [f"{min(v[k] for v in got):.3f}–{max(v[k] for v in got):.3f}" if all(k in v for v in got) else "" for k in KS])
    R.table(name, title, head, body, note)


# ---------------------------------------------------------------- 4.1 main comparison (three networks)
def main_compare(R, rp, metric="D0.5", cond="main", phc_override=None, judge=("k2", "k3"), arms=None):
    """4.1.  Returns None (待数据) or dict with per-k means, b, h, s, pairs, category."""
    V = {}
    for a in L.NETS:
        rd = arms.get(a) if arms else None
        if arms:
            if rd is None:
                return None
            V[a] = R.vals(a, rp, metric, readings=rd)
        else:
            V[a] = phc_override if a == "PHC" and phc_override is not None else R.vals(a, rp, metric, cond)
        if V[a] is None:
            return None
    out = {"V": V, "rp": rp, "metric": metric, "k": {}}
    for k in KS:
        if not all(k in V[a] for a in L.NETS):
            continue
        l, m, p = V["LSC"][k], V["MSYM"][k], V["PHC"][k]
        ctl = "MSYM" if np.mean(m) >= np.mean(p) else "PHC"
        c = V[ctl][k]; s = L.pooled_s(l, m, p); df = sum(len(x) - 1 for x in (l, m, p) if len(x) > 1)
        out["k"][k] = dict(lsc=float(np.mean(l)), msym=float(np.mean(m)), phc=float(np.mean(p)), ctl=ctl, b=float(np.mean(l) - np.mean(c)), s=s, df=df,
                           h=L.h_main(l, m, p), pairs=L.cross(l, c), n=(len(l), len(m), len(p)), iv=L.intervals(l, c, s, df))
    j = [k for k in judge if k in out["k"]]
    if len(j) != len(judge):
        return None
    B, H, P = ({k: out["k"][k][f] for k in j} for f in ("b", "h", "pairs"))
    out["cat"] = L.category(B, H, P)
    out["why"] = L.why_undetermined(B, H, P) if out["cat"] == UN else ""
    return out


CMP_HEAD = ["读点", "指标", "k", "四腿共用均值", "普通加对称均值", "普通网络均值", "较好对照", "b=共用−较好对照", "s(三网络合并)", "h", "正配对/总数",
            "全部交叉配对差", "t95", "t90", "Welch95", "Welch90", "以Welch为准", "类别(k2,k3联合)"]


def cmp_rows(c, label=None):
    if c is None:
        return []
    rows = []
    for k, d in c["k"].items():
        v = d["iv"]
        rows.append([label or c["rp"], c["metric"], k, d["lsc"], d["msym"], d["phc"], NAME[d["ctl"]], d["b"], d["s"], d["h"],
                     f"{sum(L.R9(x) > 0 for x in d['pairs'])}/{len(d['pairs'])}", pairs_str(d["pairs"]), iv(v.get("t95")), iv(v.get("t90")),
                     iv(v.get("w95")), iv(v.get("w90")), "是" if v.get("welch_rules") else "否",
                     c["cat"] if k in ("k2", "k3") else "只描述"])
    return rows


def other_diffs(c):
    """LSC-PHC and LSC-MSYM separately (4.1, descriptive)"""
    return [[c["rp"], k, c["k"][k]["lsc"] - c["k"][k]["phc"], c["k"][k]["lsc"] - c["k"][k]["msym"]] for k in c["k"]]


def boot_rows(R, rp, c):
    """B9: bootstrap and number of classes with positive LSC - better-control difference"""
    rows = []
    for k in c["k"]:
        ctl = c["k"][k]["ctl"]
        M = {}
        for a in ("LSC", ctl):
            rd = R.arm(a, rp)[1]
            cl = sorted(x for x in rd[0].cls["D0.5"] if L.kname(x) == k)
            M[a] = np.array([[r.cls["D0.5"][x] for x in cl] for r in rd])
        diff = M["LSC"].mean(0) - M[ctl].mean(0)
        lo, hi = L.bootstrap(M["LSC"], M[ctl]) if not R.a.no_boot else (float("nan"), float("nan"))
        rows.append([rp, k, len(diff), int((diff > 0).sum()), float(diff.std(ddof=1)) if len(diff) > 1 else "", f"[{lo:+.3f}, {hi:+.3f}]"])
    return rows


# ---------------------------------------------------------------- generic two-arm comparison (4.0-5)
def pair_compare(R, a_vals, b_vals, hm, judge=("k2", "k3")):
    """a - b with h = max(0.05, 2s of the two arms, h_main of the read point).  hm = {k: h_main}"""
    if a_vals is None or b_vals is None or hm is None:
        return None
    out = {"k": {}}
    for k in KS:
        if k in a_vals and k in b_vals:
            a, b = a_vals[k], b_vals[k]
            s = L.pooled_s(a, b); df = sum(len(x) - 1 for x in (a, b) if len(x) > 1)
            out["k"][k] = dict(a=float(np.mean(a)), b_=float(np.mean(b)), b=float(np.mean(a) - np.mean(b)), s=s, h=L.h_pair(a, b, hm.get(k, 0.05)),
                               pairs=L.cross(a, b), n=(len(a), len(b)), iv=L.intervals(a, b, s, df))
    j = [k for k in judge if k in out["k"]]
    if len(j) != len(judge):
        return None
    B, H, P = ({k: out["k"][k][f] for k in j} for f in ("b", "h", "pairs"))
    out["cat"] = L.category(B, H, P); out["why"] = L.why_undetermined(B, H, P) if out["cat"] == UN else ""
    return out


PAIR_HEAD = ["比较", "条件/读点", "k", "前者均值", "后者均值", "差", "s(两臂)", "h", "正配对/总数", "全部交叉配对差", "t95", "Welch95", "类别"]


def pair_rows(label, cond, c, ks=KS):
    if c is None:
        return [[label, cond, "", "", "", "", "", "", "", "", "", "", PEND]]
    return [[label, cond, k, d["a"], d["b_"], d["b"], d["s"], d["h"], f"{sum(L.R9(x) > 0 for x in d['pairs'])}/{len(d['pairs'])}", pairs_str(d["pairs"]),
             iv(d["iv"].get("t95")), iv(d["iv"].get("w95")), c["cat"] if k in ("k2", "k3") else "只描述"] for k, d in c["k"].items() if k in ks]


def hmain_of(c):
    return None if c is None else {k: d["h"] for k, d in c["k"].items()}


# ---------------------------------------------------------------- sentences (plan 4.1 - 4.4)
BOUND = "（开发集，仿真平地，失驱位置已知）"


def nseeds(c, k="k2"):
    n = c["k"][k]["n"]
    return f"四腿共用 {n[0]} 个、普通加对称 {n[1]} 个、普通网络 {n[2]} 个种子"


def sent_41(c, rp):
    if c is None:
        return PEND
    x, y = c["k"]["k2"], c["k"]["k3"]
    ctl = NAME[x["ctl"]] if x["ctl"] == y["ctl"] else f"较好对照（k2 为{NAME[x['ctl']]}、k3 为{NAME[y['ctl']]}）"
    cv = lambda d: d[d["ctl"].lower()]
    head = f"第 {rp} 轮（{nseeds(c)}）"
    nums = f"差 {sg(x['b'])}、{sg(y['b'])}，界 {x['h']:.3f}、{y['h']:.3f}"
    npos = f"{len(x['pairs'])} 与 {len(y['pairs'])}" if len(x["pairs"]) != len(y["pairs"]) else str(len(x["pairs"]))
    if c["cat"] == HI:
        s = f"在{head}，四腿共用网络同时失驱 2 个、3 个电机的行驶成功率均值为 {x['lsc']:.3f}、{y['lsc']:.3f}，高于{ctl}的 {cv(x):.3f}、{cv(y):.3f}（{nums}，{npos} 个交叉配对差全为正）。"
    elif c["cat"] == NS:
        s = f"在{head}，四腿共用网络与{ctl}之差（{sg(x['b'])}、{sg(y['b'])}）未超过噪声界（{x['h']:.3f}、{y['h']:.3f}），本文读不出差别；这不等于两者相同。"
    elif c["cat"] == LO:
        s = f"在{head}，四腿共用网络同时失驱 2、3 个电机的行驶成功率低于{ctl}（{nums}）。"
    else:
        s = f"第 {rp} 轮读数未定：均值差为 {sg(x['b'])}、{sg(y['b'])}（界 {x['h']:.3f}、{y['h']:.3f}），但不满足事先写定的全部条件（{c['why']}）；配对差 k2：{pairs_str(x['pairs'])}；k3：{pairs_str(y['pairs'])}。"
    return s + BOUND


def sent_42(c, higher=()):
    if c is None:
        return PEND
    x, y = c["k"]["k2"], c["k"]["k3"]
    ctl = NAME[x["ctl"]] if x["ctl"] == y["ctl"] else "较好对照（按类取）"
    head = f"训练到第 23499 轮（{nseeds(c)}）"
    if c["cat"] == HI:
        s = f"{head}，四腿共用网络同时失驱 2、3 个电机的成功率仍高于{ctl}（差 {sg(x['b'])}、{sg(y['b'])}，界 {x['h']:.3f}、{y['h']:.3f}，{len(x['pairs'])} 个配对差全为正），差距在这一训练长度下没有消失。"
    elif c["cat"] == NS:
        ci = all(d["iv"].get("t90") and d["iv"]["t90"][0] >= -0.05 and d["iv"]["t90"][1] <= 0.05 for d in (x, y))
        s = f"{head}，两者之差（{sg(x['b'])}、{sg(y['b'])}）未超过噪声界（{x['h']:.3f}、{y['h']:.3f}），读不出差别。" + (f"本文只在第 {'、'.join(map(str, higher))} 轮读到更高；" if higher else "本文在任何读点都没有读到更高；") + "第 23499 轮读不出差别。" + ("差的 90% 区间在 ±0.05 以内。" if ci else "")
    elif c["cat"] == UN:
        s = f"第 23499 轮读数未定（{c['why']}）；配对差 k2：{pairs_str(x['pairs'])}；k3：{pairs_str(y['pairs'])}。"
    else:
        s = f"{head}，{ctl}更高（差 {sg(x['b'])}、{sg(y['b'])}，界 {x['h']:.3f}、{y['h']:.3f}）。"
    return s + BOUND


def sent_43(cell, h1):
    if h1 != HI:
        return "H1 不是“更高”：按 4.3，T3 只报告 (i)、(ii) 两个比较的类别和数字（见 T3 表），按 4.8 (b) 写。"
    return {"S1": "把对称普通网络改为直接读 30 维部署输入、探索噪声改为按关节类型 4 个（动作网络参数与四腿共用只差 0.5%）后，四腿共用网络在第 10000 轮仍高于它。输入路径与噪声参数化（两者合起来）因此不能解释这个差距；剩下的差别是四腿共用结构的组成部分，本文把它作为一个整体比较，不再拆分。",
            "S2": "改读 30 维输入并按类型设噪声后，对称普通网络与四腿共用网络读不出差别，并高于未改的对称普通网络。因此第 10000 轮的差距与输入路径和噪声参数化（两者合起来）相关联，不能归因于四腿共用结构本身。本文没有把两者分开。（论文主线按 4.8 (c) 改）",
            "S3": "改读 30 维输入并按类型设噪声后对称普通网络有所提高，但仍低于四腿共用网络。输入路径与噪声参数化（两者合起来）与一部分差距相关联，其余差距仍在。",
            "S4": "结果未定：见 T3 表并列数字。不作归因。",
            "S5": "A1 与四腿共用网络、与加左右对称的普通网络都读不出差别，本对照不能区分差距来自结构，还是来自输入路径与噪声参数化（两者合起来）。（论文主线按 4.8 (c′) 改）"}[cell]


def sent_44(c):
    if c is None:
        return PEND
    x, y = c["k"]["k2"], c["k"]["k3"]
    if c["cat"] == HI:
        return f"在完整训练分布下，后腿不做前后换位的版本在第 10000 轮低于对齐版本（差 {sg(x['b'])}、{sg(y['b'])}，{x['n'][0]} 个对 {x['n'][1]} 个种子），后腿做前后换位与较高成功率相关联；与此前留出设置下的读数方向是否一致由主线程如实填写。" + BOUND
    if c["cat"] == NS:
        return f"完整训练分布下对齐与不对齐读不出差别（差 {sg(x['b'])}、{sg(y['b'])}，界 {x['h']:.3f}、{y['h']:.3f}）：此前留出设置下对齐更高的读数在完整训练分布下没有重现。" + BOUND
    return f"读数{c['cat']}（LSC − FIXED：{sg(x['b'])}、{sg(y['b'])}，界 {x['h']:.3f}、{y['h']:.3f}；{c['why']}），照实写数。" + BOUND


# ---------------------------------------------------------------- sections
def sec_main(R):
    values_table(R, "T01_main10000_values", "主对比：第 10000 轮（普通网络种子 1、2 为第 9999 轮），行驶成功率 D(0.5)，逐种子值 / 均值 / 范围", L.NETS, [10000])
    c = main_compare(R, 10000)
    R.table("T02_main10000_compare", "主对比判定（4.1；k2、k3 判定，其余只描述）", CMP_HEAD, cmp_rows(c))
    R.table("T02b_main10000_separate", "四腿共用分别对两个对照的均值差（4.1，只描述）", ["读点", "k", "共用−普通网络", "共用−普通加对称"], other_diffs(c) if c else [])
    R.table("T02c_main10000_classes", "B9：逐类差与两层自助法 95% 区间（n=3–4 种子时区间偏窄，只作描述）", ["读点", "k", "类数", "差为正的类数", "类间标准差", "自助法95%"], boot_rows(R, 10000, c) if c else [])
    return c


def sec_long(R):
    values_table(R, "T03_long_values", "长训练读点表（4.2 清单）", L.NETS, L.RPS)
    C = {rp: main_compare(R, rp) for rp in L.RPS}
    R.table("T03b_long_compare", "长训练逐读点判定（4.2；每个读点单独算 s、h_main；H2 以 23499 为准）", CMP_HEAD, [r for rp in L.RPS for r in cmp_rows(C[rp])],
            "缺行的读点 = " + PEND + "：" + "、".join(str(r) for r in L.RPS if C[r] is None) if any(v is None for v in C.values()) else "")
    # S1: does the gap shrink (seeds present at both read points)
    body, sent = [], PEND
    inc = {}
    if C[10000] and C[23499]:
        for a in L.NETS:
            r10, r23 = R.arm(a, 10000), R.arm(a, 23499)
            both = [s for s in [x["seed"] for x in r23[0]] if s in [x["seed"] for x in r10[0]]]
            d = {k: [] for k in ("k2", "k3")}
            for s in both:
                v1 = r10[1][[x["seed"] for x in r10[0]].index(s)].kvals(); v2 = r23[1][[x["seed"] for x in r23[0]].index(s)].kvals()
                for k in d:
                    d[k].append(v2[k] - v1[k]); body.append([NAME[a], s, k, v1[k], v2[k], v2[k] - v1[k]])
            inc[a] = d
        hm = {k: max(C[10000]["k"][k]["h"], C[23499]["k"][k]["h"]) for k in ("k2", "k3")}
        diff = {k: float(np.mean(inc["MSYM"][k]) - np.mean(inc["LSC"][k])) for k in hm}
        shrink = all(L.R9(diff[k]) > L.R9(hm[k]) for k in hm)
        sent = (f"增量均值之差（普通加对称 − 四腿共用）k2 {sg(diff['k2'])}、k3 {sg(diff['k3'])}，界 {hm['k2']:.3f}、{hm['k3']:.3f}："
                + ("在这些种子上，对称普通网络的增量大于四腿共用，差距有所缩小。" if shrink else "未过界，只列表（不写差距缩小，也不写追平）。"))
    R.table("T03c_long_increments", "增量 = 第 23499 轮 − 第 10000 轮（4.2 S1，只用两个读点都有的种子）", ["网络", "种子", "k", "10000", "23499", "增量"], body, sent)
    return C


def sec_oldnew(R, cmain):
    """4.0-2: keep the two-seed result and report the replication on the new seeds only"""
    rows = []
    for label, seeds in (("仅种子1、2（旧结果，留附录）", [1, 2]), ("仅种子3、4（含替补；只用新种子的复现检查，描述）", [3, 4, 5])):
        arms = {}
        for a in L.NETS:
            rr, rd, _ = R.arm(a, 10000)
            sel = [x for x, s in zip(rd, rr) if s["seed"] in seeds]
            arms[a] = sel if sel and all(x is not None for x in sel) else None
        c = main_compare(R, 10000, arms=arms)
        rows += cmp_rows(c, label) or [[label] + [""] * (len(CMP_HEAD) - 2) + [PEND]]
    R.table("T04_seeds12_vs_new", "两种子旧结果与只用新种子的复现检查（4.0 第 2 条）", CMP_HEAD, rows)


def sec_b1(R):
    mets = ("S", "D0.3", "D0.5", "D0.7")
    values_table(R, "T05_b1_values", "B1 存活 S 与行驶 D(t)：第 10000、23499 轮", L.NETS, [10000, 23499], mets)
    C = {(rp, m): main_compare(R, rp, m) for rp in (10000, 23499) for m in mets}
    R.table("T05b_b1_compare", "B1 判定（4.6：S 与每个 D(t) 按 4.1；只有第 10000 轮的 S 与 D(0.5) 可进摘要）", CMP_HEAD, [r for k in C for r in cmp_rows(C[k])])
    # confirmation on new seeds
    rows, verdict = [], PEND
    sel = {}
    for a in ("LSC", "MSYM"):
        rr, rd, _ = R.arm(a, 10000)
        s = [x for x, m in zip(rd, rr) if m["seed"] >= 3]
        sel[a] = s if len(s) == 2 and all(x is not None for x in s) else None
    if sel["LSC"] and sel["MSYM"]:
        for m in ("S", "D0.5"):
            A, B = R.vals("LSC", 10000, m, readings=sel["LSC"]), R.vals("MSYM", 10000, m, readings=sel["MSYM"])
            for k in ("k2", "k3"):
                p = L.cross(A[k], B[k]); rows.append([m, k, pairs_str(p), "全部 <=0.05" if all(L.R9(abs(x)) <= 0.05 for x in p) else "有超过 0.05 的"])
        verdict = "在新种子 3、4 上确认（存活读不出差别）" if L.b1_confirm(R.vals("LSC", 10000, "S", readings=sel["LSC"]), R.vals("MSYM", 10000, "S", readings=sel["MSYM"])) else "在新种子上未确认"
    R.table("T05c_b1_confirm", "B1 确认检查（4.6 S8）：只用新种子，LSC − MSYM 的 2×2 交叉配对", ["指标", "k", "4个配对差", "是否全部在 0.05 内"], rows,
            "结论（按存活 S，k2 与 k3 都满足才算确认；D(0.5) 只描述）：" + verdict)
    # three outcomes
    body = []
    for rp in (10000, 23499):
        for a in L.NETS:
            for x in R.rows(a, rp):
                r = R.read(x)
                if r is None:
                    body.append([NAME[a], rp, x["seed"], "", "", "", PEND]); continue
                S, D = r.kvals("S"), r.kvals("D0.5")
                for k in ("k2", "k3", "k4"):
                    body.append([NAME[a], rp, x["seed"], k, D[k], S[k] - D[k], 1 - S[k]])
    R.table("T05d_b1_outcomes", "三种结局：成功 / 存活但速度不达标 / 摔倒（k4 为 B2-2 要求；描述）", ["网络", "读点", "种子", "k", "成功D(0.5)", "存活未达标", "摔倒"], body)
    # exemption line, windows, speed ratio
    values_table(R, "T05e_b1_exempt_windows", "指令豁免线 0.1/0.3 与窗口 w1/w2（只描述；默认豁免线 0.2、窗口 w0）", L.NETS, [10000], ("Dex0.1", "Dex0.3", "D_w1", "D_w2"))
    body = []
    for a in L.NETS:
        for x in R.rows(a, 10000):
            r = R.read(x)
            if r is None:
                body.append([NAME[a], x["seed"], PEND, "", "", ""]); continue
            for k in KS:
                v = np.concatenate(r.ratio[k]) if r.ratio.get(k) else np.array([])
                if len(v):
                    body.append([NAME[a], x["seed"], k, float(np.percentile(v, 25)), float(np.median(v)), float(np.percentile(v, 75))])
    R.table("T05f_b1_speed_ratio", "存活且指令>=0.2 的回合：沿指令速度/指令 的分布（机器人级，描述）", ["网络", "种子", "k", "p25", "中位", "p75"], body)
    # no-fault class, three networks, general rule
    rows = []
    for m in ("S", "D0.5"):
        hm = hmain_of(main_compare(R, 10000, m))
        for a, b in (("LSC", "MSYM"), ("LSC", "PHC"), ("MSYM", "PHC")):
            c = pair_compare(R, R.vals(a, 10000, m), R.vals(b, 10000, m), hm, judge=("none",))
            if c is None:
                rows.append([f"{NAME[a]} − {NAME[b]}", m] + [""] * 4 + [PEND])
            else:
                d = c["k"]["none"]; rows.append([f"{NAME[a]} − {NAME[b]}", m, d["a"], d["b_"], d["b"], d["h"], c["cat"]])
    R.table("T05g_b1_nofault", "无故障类三网络并列（4.6；通用规则）。本文没有在 R18 条件下训练不练故障的模型，故障训练对正常行驶的代价只有旧条件参照", ["比较", "指标", "前者", "后者", "差", "h", "类别"], rows)
    return C


def sec_t3(R, cmain, h1):
    values_table(R, "T06_t3_values", "T3 公平对照 A1（10000 列对 A1 是第 9999 轮）与两个对照", ("LSC", "A1", "MSYM"), [5000, 10000])
    rows, cell, sent = [], None, PEND
    res = {}
    for rp in (10000, 5000):
        hm = hmain_of(main_compare(R, rp))
        A = R.vals("A1", rp)
        res[rp] = (pair_compare(R, R.vals("LSC", rp), A, hm), pair_compare(R, A, R.vals("MSYM", rp), hm))
        lab = "第10000轮(判定)" if rp == 10000 else "第5000轮(描述)"
        rows += pair_rows("(i) 共用 − A1", lab, res[rp][0]) + pair_rows("(ii) A1 − 普通加对称", lab, res[rp][1])
    i, ii = res[10000]
    if i and ii:
        cell = L.T3CELL[(i["cat"], ii["cat"])]
        sent = f"(i)={i['cat']}，(ii)={ii['cat']} → 归属格 {cell}。" + sent_43(cell, h1)
    R.table("T06b_t3_compare", "T3 两个比较（4.3；通用规则）", PAIR_HEAD, rows, sent)
    grid = [[r] + [L.T3CELL[(r, c)] + (" ← 本次" if i and ii and (i["cat"], ii["cat"]) == (r, c) else "") for c in (HI, NS, LO, UN)] for r in (HI, NS, LO, UN)]
    R.table("T06c_t3_grid", "4.3 的 16 格归属表（行=(i)，列=(ii)）", ["(i)\\(ii)", HI, NS, LO, UN], grid)
    return dict(i=i, ii=ii, cell=cell)


def sec_t4t5(R):
    values_table(R, "T07_ablation_values", "消融（10000 列是第 9999 轮）与四腿共用", ("LSC", "FIX", "NOBIT", "KP"), [5000, 10000])
    hm = {rp: hmain_of(main_compare(R, rp)) for rp in (5000, 10000)}
    c4 = pair_compare(R, R.vals("LSC", 10000), R.vals("FIX", 10000), hm[10000])
    rows = pair_rows("共用 − 不对齐(FIXED)", "第10000轮(判定 H5)", c4) + pair_rows("共用 − 不对齐(FIXED)", "第5000轮(描述)", pair_compare(R, R.vals("LSC", 5000), R.vals("FIX", 5000), hm[5000]))
    R.table("T08_t4_compare", "T4（H5；4.4）", PAIR_HEAD, rows, sent_44(c4))
    paired = []
    for arm, tab in (("FIX", "T4"), ("NOBIT", "T5a"), ("KP", "T5b")):
        for rp in (5000, 10000):
            rr, rd, _ = R.arm(arm, rp); lr, ld, _ = R.arm("LSC", rp)
            for m, r in zip(rr, rd):
                j = [x["seed"] for x in lr].index(m["seed"]) if m["seed"] in [x["seed"] for x in lr] else None
                if r is not None and j is not None and ld[j] is not None:
                    a, b = r.kvals(), ld[j].kvals()
                    paired.append([tab, rp, m["seed"]] + [a[k] - b[k] for k in KS])
    R.table("T08b_ablation_sameseed", "同种子配对差（消融 − 共用，描述）", ["项", "读点", "种子"] + list(KS), paired)
    # T5a
    D, SD, H, ok, rows = {}, {}, {}, True, []
    for rp in (5000, 10000):
        A, B = R.vals("NOBIT", rp), R.vals("LSC", rp)
        c = pair_compare(R, A, B, hm[rp])
        rows += pair_rows("去前后标志 − 共用", f"第{rp}轮", c)
        if c is None:
            ok = False; continue
        D[rp] = {k: c["k"][k]["b"] for k in ("k2", "k3")}; H[rp] = {k: c["k"][k]["h"] for k in ("k2", "k3")}
        SD[rp] = {k: [x - float(np.mean(B[k])) for x in A[k]] for k in ("k2", "k3")}
    verdict, sent = None, PEND
    if ok:
        verdict = L.t5a_rule(D, SD, H)
        sent = {NS: "在两个种子上，去掉前后标志位后成功率读不出差别（不等于没有影响）。", "有差": "在两个种子上都读到有差（方向见表），作为较有依据的线索，仍不能写成因果。", UN: "未定，照实写数。"}[verdict]
    for r in rows:                                                  # ruling 2: also list the range of all cross-pair differences
        p = [float(x) for x in r[9].split()]
        r.append(f"{min(p):+.3f} 到 {max(p):+.3f}" if p else "")
    R.table("T09_t5a", "T5a（线索规则，4.4）", PAIR_HEAD + ["交叉配对差范围"], rows, f"规则结果：{verdict or PEND}。{sent}（判定：10000 轮过阈值、5000 轮只要求同向；每个种子的差 = 该种子 − 四腿共用各有效种子均值。）")
    # T5b
    rows, sent, which = [], PEND, None
    for m in ("D0.5", "S"):
        hmm = hmain_of(main_compare(R, 10000, m))
        A, B = R.vals("KP", 10000, m), R.vals("LSC", 10000, m)
        if A is None or B is None or hmm is None:
            rows.append([m] + [""] * 7 + [PEND]); continue
        for k in KS:
            s = L.pooled_s(A[k], B[k]); h = L.h_pair(A[k], B[k], hmm[k])
            d = A[k][0] - float(np.mean(B[k]))
            rows.append([m, k, A[k][0], float(np.mean(B[k])), f"{min(B[k]):.3f}–{max(B[k]):.3f}", d, s, h, "过界" if L.R9(abs(d)) > L.R9(h) else "界内(读不出差别)"])
    A, B = R.vals("KP", 10000), R.vals("LSC", 10000)
    if A and B:
        which = L.t5b_rule(A["k4"][0], B["k4"])
        d = A["k4"][0] - float(np.mean(B["k4"]))
        sent = {"S_UP": f"把 k=4 的抽样概率从 0.10 提到 0.25（同时 k0–k2 的抽样概率降低）后，k=4 成功率在一个种子上比 LSC 4 个种子的均值高 {d:.3f}，也高于其中最大值 {max(B['k4']):.3f}。这只是线索：采样比例可能是瓶颈之一。",
                "S_NONE": f"提高不超过 0.03（差 {d:+.3f}），单纯多采样在 10000 轮内没有作用。",
                "S_ASIS": f"照实写数：k4 差 {d:+.3f}（k0–k2 的采样同时降低）。"}[which]
    R.table("T10_t5b", "T5b（1 个种子，描述；4.4）。k0–k2 的采样同时降低", ["指标", "k", "T5b值", "共用4种子均值", "共用范围", "差", "s", "h(只描述)", "相对界"], rows, sent)
    return dict(t4=c4, t5a=verdict, t5b=which)


def b3_two_sided(R, rp):
    """two-sided PHC readings at rp (list) or None"""
    rr = R.rows("PHC", rp)
    out = []
    for x in rr:
        a, b = R.read(x), R.read(x, "B3")
        if a is None or b is None:
            return None
        out.append(L.mirrored_average(a, b))
    return out or None


def sec_b3(R, cmain, C_long):
    body, two = [], {}
    keys = [("PHC", 10000), ("PHC", 23499), ("LSC", 10000), ("MSYM", 10000)]
    for a, rp in keys:
        for x in R.rows(a, rp):
            if a != "PHC" and x["seed"] != 1:
                continue
            o, m = R.read(x), R.read(x, "B3")
            if o is None or m is None:
                body.append([NAME[a], rp, x["seed"], PEND, "", "", "", "", ""]); continue
            t = L.mirrored_average(o, m)
            own = lambda c: L.mirror_cls(c) != c
            d0, t0 = o.kvals(keep=own), t.kvals(keep=own)
            v, w = o.kvals(), t.kvals()
            for k in KS[1:]:
                mirrored = 2 * t0[k] - d0[k]
                gap = mirrored - d0[k]
                body.append([NAME[a], rp, x["seed"], k, v[k], mirrored, w[k], gap, ("超出 0.02：仿真不对称" if abs(gap) > 0.02 else "<=0.02") if a != "PHC" else "描述"])
    R.table("T11_b3_mirror", "B3 镜像一侧（镜像一侧与两侧差只在不自镜像的类上算）", ["网络", "读点", "种子", "k", "原侧(全部类)", "镜像侧(不自镜像类)", "两侧平均(全部类)", "镜像侧−原侧", "对称性检查(共用/加对称要求<=0.02)"], body)
    rows, note = [], []
    for rp, base in ((10000, cmain), (23499, C_long.get(23499))):
        t = b3_two_sided(R, rp)
        c = None if t is None else main_compare(R, rp, phc_override=R.vals("PHC", rp, readings=t))
        two[rp] = c
        rows += cmp_rows(c, f"{rp}(PHC两侧平均)")
        if c and base:
            note.append(f"第 {rp} 轮：原类别 {base['cat']}，PHC 换成两侧平均后 {c['cat']}" + ("（类别变化，论文写明）" if c["cat"] != base["cat"] else "（不变）"))
        else:
            note.append(f"第 {rp} 轮：{PEND}")
    R.table("T11b_b3_sensitivity", "4.1 敏感性：普通网络换成两侧平均后重算", CMP_HEAD, rows, "；".join(note))
    return two


B4C = [("d0", "无变化(d=0，即主评测)"), ("deto_2", "标志晚 2 步(0.04 s)"), ("deto_5", "晚 5 步(0.1 s)"), ("deto_10", "晚 10 步(0.2 s)"), ("fa", "误报"),
       ("det", "检测器闭环(CUSUM)"), ("drop", "漏报(最小编号)"), ("leg", "同腿错位"), ("mirror", "镜像错位(不撞车类)")]


def sec_b4(R, cmain):
    body, delays, cmp_, coll, summary = [], [], [], [], []
    hm = hmain_of(cmain)
    cats, base_nc = {}, {}
    for cond, label in B4C:
        vals = {}
        for a in L.NETS:
            rr = [x for x in R.rows(a, 10000) if x["seed"] in (1, 2)]
            got = []
            for x in rr:
                r = R.read(x, "main" if cond == "d0" else "B4:" + cond)
                if r is None:
                    body.append([label, NAME[a], x["seed"], PEND + "：" + R.why.get((x["key"], "B4:" + cond), ""), "", "", ""]); continue
                keep = L.b4_keep(cond)
                v = r.kvals(keep=keep); got.append(v)
                body.append([label, NAME[a], x["seed"]] + [v.get(k, "") for k in ("none", "k1", "k2", "k3")])
                if cond == "mirror":
                    vc = r.kvals(keep=L.collides)
                    for k in ("k2", "k3"):
                        n = sum(1 for c in r.cls["D0.5"] if L.collides(c) and L.kname(c) == k)
                        coll.append([NAME[a], x["seed"], k, n, vc.get(k, ""), "是" if n == {"k2": 4, "k3": 17}[k] else "否，停下核对"])
                if cond == "det" and r.delay:
                    d = np.concatenate(r.delay)
                    delays.append([NAME[a], x["seed"], len(d), float(np.median(d)) if len(d) else ""])
            vals[a] = {k: [v[k] for v in got] for k in ("none", "k1", "k2", "k3")} if len(got) == len(rr) == 2 else None
            if cond == "d0":                                        # baseline for the mirror condition (same class subset)
                rd = [R.read(x) for x in rr]
                nc = [r.kvals(keep=L.b4_keep("mirror")) for r in rd if r is not None]
                base_nc[a] = {k: [v[k] for v in nc] for k in ("none", "k1", "k2", "k3")} if len(nc) == len(rr) == 2 else None
                for x, v in zip(rr, nc if len(nc) == len(rr) else []):
                    body.append(["无变化(d=0，镜像对照子集：剔除撞车类)", NAME[a], x["seed"]] + [v[k] for k in ("none", "k1", "k2", "k3")])
        for o in ("MSYM", "PHC"):
            if cond == "d0":
                c0 = pair_compare(R, base_nc.get("LSC"), base_nc.get(o), hm)
                cats[("d0nc", o)] = None if c0 is None else c0["cat"]
                cmp_ += pair_rows(f"共用 − {NAME[o]}", "d=0 镜像对照子集(剔除撞车类)", c0, ks=("k1", "k2", "k3"))
            c = pair_compare(R, vals["LSC"], vals[o], hm)
            cats[(cond, o)] = None if c is None else c["cat"]
            cmp_ += pair_rows(f"共用 − {NAME[o]}", label, c, ks=("k1", "k2", "k3"))
    for cond, label in B4C[1:]:
        a, b = cats.get(("d0nc" if cond == "mirror" else "d0", "MSYM")), cats.get((cond, "MSYM"))
        summary.append(f"{label}：" + (PEND if a is None or b is None else (f"排序在该条件下改变（d=0 为{a}，此处{b}）" if a != b else f"与 d=0 类别相同（{b}）")))
    R.table("T12_b4_values", "B4 标志延迟/漏报/误报/错位/检测器闭环（种子 1、2，第 10000 轮，开发集 k0–k3 块；k1 与 k2、k3 分开报，不合并）", ["条件", "网络", "种子", "none", "k1", "k2", "k3"], body,
            "局限（S-B4-5）：坏 2 个及以上时被改的多为髋和大腿（坏 2 个时髋 22/49，坏 3 个时髋 84/150、轮 2/150），不是“任意一个标志出错”的平均影响；不同失驱个数之间的差别不能只归因于个数。漏报/错位只在延迟 0 下做。坏 1 个时漏报=没有标志，错位=唯一标志被移走。")
    R.table("T12b_b4_compare", "B4 各条件的 LSC 对两个对照（2 对 2，通用规则，只描述）", PAIR_HEAD, cmp_, "相对 d=0：" + "；".join(summary))
    R.table("T12c_b4_mirror_collision", "镜像错位撞车类别（=等同漏报，单列；事先算出 k2 4 类、k3 17 类）", ["网络", "种子", "k", "撞车类数", "D(0.5)", "类数与事先算出的一致"], coll)
    R.table("T12d_b4_detector_delay", "检测器闭环的检出延迟（失驱后检出的电机）", ["网络", "种子", "检出电机数", "延迟中位(s)"], delays)


B5C = [("ONS1", "失驱时刻 第1步"), ("ONS500", "失驱时刻 第500步"), ("TLIM075", "力矩上限×0.75"), ("TLIM150", "力矩上限×1.5"), ("PAS00", "被动阻力(0,0)"), ("PAS0410", "被动阻力(0.4,1.0)"), ("CGRID", "固定指令网格")]


def sec_b5(R, cmain):
    body, cmp_, cells, cats = [], [], [], {}
    hm = hmain_of(cmain)
    for cond, label in B5C:
        vals = {}
        for a in L.NETS:
            rr = [x for x in R.rows(a, 10000) if x["seed"] in (1, 2)]
            got = []
            for x in rr:
                r = R.read(x, "B5:" + cond)
                if r is None:
                    body.append([label, NAME[a], x["seed"], PEND] + [""] * 4); continue
                v = r.kvals(); got.append(v); body.append([label, NAME[a], x["seed"]] + [v.get(k, "") for k in KS])
                for (vx, vy, k), (sS, sD, n) in sorted(r.cells.items()):
                    zero = abs(vx) < 1e-9 and abs(vy) < 1e-9
                    cells.append([NAME[a], x["seed"], vx, vy, k, n, sS / n, "只看存活" if zero else sD / n])
            vals[a] = {k: [v[k] for v in got] for k in KS} if len(got) == len(rr) == 2 else None
        for o in ("MSYM", "PHC"):
            c = pair_compare(R, vals["LSC"], vals[o], hm)
            cats.setdefault(o, []).append(None if c is None else c["cat"])
            cmp_ += pair_rows(f"共用 − {NAME[o]}", label, c, ks=KS)
    note = "；".join(f"共用−{NAME[o]}：" + (PEND if None in v else ("各条件读法一致（" + v[0] + "）" if len(set(v)) == 1 else "读法不一致：" + "、".join(f"{B5C[i][1]}={x}" for i, x in enumerate(v)))) for o, v in cats.items())
    R.table("T13_b5_values", "B5 敏感性（种子 1、2，第 10000 轮）。窗口随失驱时刻平移：只比同一条件内的排序，不比不同条件的绝对值", ["条件", "网络", "种子"] + list(KS), body)
    R.table("T13b_b5_compare", "B5 各条件内排序（2 对 2，通用规则，只描述）", PAIR_HEAD, cmp_, note)
    R.table("T13c_b5_cmdgrid", "固定指令网格逐格（零指令格只看存活）", ["网络", "种子", "vx", "vy", "k", "机器人数", "S", "D(0.5)"], cells)
    # (a) offline stratification of the random commands in the main reading
    body = []
    for a in L.NETS:
        for x in R.rows(a, 10000):
            r = R.read(x)
            if r is None or not r.cmd:
                body.append([NAME[a], x["seed"], PEND] + [""] * 4); continue
            k, sp, d, S, D = (np.concatenate([t[i] for t in r.cmd]) for i in range(5))
            for kk in (1, 2, 3, 4):
                sel = k == kk
                for lab, m in [(f"|v| {lo}-{hi}", (sp >= lo) & (sp < hi)) for lo, hi in ((0, 0.2), (0.2, 0.5), (0.5, 0.8), (0.8, 9))] + [(n, d == n) for n in ("前进", "后退", "侧向")]:
                    s = sel & m
                    if s.any():
                        body.append([NAME[a], x["seed"], f"k{kk}", lab, int(s.sum()), float(S[s].mean()), float(D[s].mean())])
    R.table("T13d_cmd_strata", "现有随机指令按大小、方向离线分层（机器人级均值，描述）", ["网络", "种子", "k", "指令层", "机器人数", "S", "D(0.5)"], body)


def sec_b7(R, cmain, C_long):
    out = {}
    for which, lab in (("test", "测试集"), ("heldout", "留出结构组")):
        job = "test" if which == "test" else "holdout"
        body = []
        for rp in (10000, 23499):
            arms = {}
            for a in L.NETS:
                rr = R.rows(a, rp)
                got = []
                for x in rr:
                    r = R.read(x, f"B7:{job}:" + ("both" if a == "PHC" else "rep"))
                    if r is None:
                        body.append([NAME[a], rp, x["seed"], PEND, "", "", ""]); continue
                    if a == "PHC":
                        r = L.merge_sides(r)
                    got.append(r)
                    for m in ("D0.5", "S"):
                        v = r.kvals(m); body.append([NAME[a], rp, x["seed"], m] + [v.get(k, "") for k in ("k2", "k3", "k4")])
                arms[a] = got if rr and len(got) == len(rr) else None
            if which == "test":
                for m in ("D0.5", "S"):
                    out[(rp, m)] = main_compare(R, rp, m, judge=("k3",), arms=arms)
                    if out[(rp, m)]:
                        out[(rp, m, "k2")] = main_compare(R, rp, m, judge=("k2",), arms=arms)
        R.table("T14_b7_test_values" if which == "test" else "T14c_b7_heldout_values", f"B7 {lab}（普通网络两侧平均；每类 100 台；一次性评测）", ["网络", "读点", "种子", "指标", "k2", "k3", "k4"], body,
                "留出结构组只描述，不判定（训练中见过）。" if which != "test" else "测试集在训练中见过，只检验评测类选择，不称结构泛化。")
    rows = []
    for (rp, m, *k2), c in [(k, v) for k, v in out.items() if len(k) == 2]:
        if c:
            for r in cmp_rows(c, f"测试集{rp}"):
                r[-1] = c["cat"] if r[2] == "k3" else "只报告"; rows.append(r)
    R.table("T14b_b7_compare", "H6：测试集上按 4.1 在测试集自己的种子离散上重算 s、h；只用 k3 判定", CMP_HEAD, rows)
    return out


def sec_b6(R):
    """literature arms (needed for 4.8 (e)); arm values are old seed-1 readings, comparison is against the same-base seeds at the same read point"""
    body, panc = [], None
    for arm, rp, bases in [("PANC", 5000, ["LSC"]), ("PANCL", 10000, ["LSC"]), ("PANCL", 14500, ["LSC"]), ("PANCL", 19000, ["LSC"]), ("PANCL", 23499, ["LSC"]),
                           ("PLRK", 5000, ["LSC"]), ("PLRK", 10000, ["LSC"]), ("AUG", 5000, ["PHC", "MSYM"]), ("MML", 5000, ["PHC", "MSYM"])]:
        rows = [x for x in R.man if x["arm"] == arm and x["rp"] == rp]
        r = R.read(rows[0]) if rows else None
        for b in bases:
            B = R.vals(b, rp); hm = hmain_of(main_compare(R, rp))
            if r is None or B is None or hm is None:
                body.append([arm, rp, NAME[b], "", "", "", "", "", PEND]); continue
            v = r.kvals()
            flags = []
            for k in KS:
                h = L.h_pair([v[k]], B[k], hm[k]); d = v[k] - float(np.mean(B[k]))
                up = L.R9(v[k]) > L.R9(max(B[k])) and L.R9(d) > L.R9(h); dn = L.R9(v[k]) < L.R9(min(B[k])) and L.R9(-d) > L.R9(h)
                flags.append((k, up))
                body.append([arm, rp, NAME[b], k, v[k], float(np.mean(B[k])), f"{min(B[k]):.3f}–{max(B[k]):.3f}", d,
                             "在一个种子上高于，只能作线索" if up else ("在一个种子上低于，只能作线索" if dn else "落在范围内/读不出差别")])
            if arm == "PANCL" and rp == 23499:
                panc = [k for k, u in flags if u and k in ("k2", "k3")]
    R.table("T15_b6_literature", "B6 文献臂与同底座种子（单种子只作线索；不进摘要）", ["方法", "读点", "底座", "k", "该臂值", "底座均值", "底座范围", "差", "结论"], body)
    return panc


def sec_invalid(R):
    body, desc = [], []
    V = L.verdicts()
    inv = sorted({x["run"] for x in R.man if x["status"] == "invalid"})
    for run in inv:
        for x in [x for x in R.man if x["run"] == run and x["status"] == "invalid" and x["rp"] in (5000, 10000)]:
            r = R.read(x, force=True) if not R.old_only else None
            if r is None:
                body.append([run, x["rp"], x["key"], PEND] + [""] * 5)
            else:
                v = r.kvals(); body.append([run, x["rp"], x["key"], V.get(run, "")] + [v.get(k, "") for k in KS])
    log = f"{L.G35}/VALIDITY_LOG.txt"
    if os.path.exists(log):
        desc = [l.split(" VERDICT ")[1].split(" | ")[0].strip() for l in open(log, encoding="utf-8") if " VERDICT " in l and "=> INVALID" in l]
    R.table("T16_invalid_runs", "无效运行附录（不进入任何比较；3.2b 要求正文一句话 + 附录列读数）", ["运行", "读点", "数据键", "判定", *KS], body,
            "判定记录（只含无故障类）：" + (" ／ ".join(desc) if desc else "无"))


def sec_status(R):
    body = [[x["arm"], x["seed"], x["rp"], x["key"], x["run"], x["status"], x["replaces"]] for x in R.man]
    R.table("T00_manifest", "模型键清单（按 4.2 与冻结登记生成）", ["臂", "种子", "读点", "键", "运行", "状态", "替补原种子"], body)


# ---------------------------------------------------------------- H1-H6 and report
def hypotheses(R, cmain, C_long, t3, abl, b7):
    c23 = C_long.get(23499)
    c6 = b7.get((10000, "D0.5"))
    cat = lambda c: PEND if c is None else c["cat"]
    num = lambda c, ks=("k2", "k3"): "" if c is None else "；".join(f"{k} 差 {sg(c['k'][k]['b'])}，h {c['k'][k]['h']:.3f}，正配对 {sum(L.R9(p) > 0 for p in c['k'][k]['pairs'])}/{len(c['k'][k]['pairs'])}" for k in ks)
    s6 = PEND
    if c6:
        k2 = c6["k"]["k2"]; k3 = c6["k"]["k3"]
        agree = "同号，可写“与开发集一致”" if np.sign(k2["b"]) == np.sign(k3["b"]) else "不同号，不写“与开发集一致”"
        dev = cat(cmain)
        if dev == HI and c6["cat"] != HI:
            tail = "开发集上更高；在测试集上没有重现。以测试集为准，把“更高”限于开发集（4.8 (f)）。"
        elif dev == HI:
            tail = "在开发集与测试集上都更高。"
        elif c6["cat"] == HI:
            tail = "测试集上读到更高，开发集上读不出；分别报告，不合并。"
        else:
            tail = "如实并列。"
        s6 = f"测试集 k3 类别：{c6['cat']}；k2（只报告）{sg(k2['b'])}，与 k3 {agree}。{tail}"
    rows = [["H1", "4.0b, 4.1, 4.0-9", "第10000轮 LSC − 较好对照（开发集）", cat(cmain), num(cmain), sent_41(cmain, 10000)],
            ["H2", "4.0b, 4.2", "第23499轮 同一比较", cat(c23), num(c23), sent_42(c23, [r for r in L.RPS if C_long.get(r) and C_long[r]["cat"] == HI])],
            ["H3", "4.0b, 4.3, 4.0-5", "T3 (i) LSC − A1", cat(t3["i"]), num(t3["i"]), "归属格 " + str(t3["cell"] or PEND) + "；" + (sent_43(t3["cell"], cat(cmain)) if t3["cell"] else PEND)],
            ["H4", "4.0b, 4.3, 4.0-5", "T3 (ii) A1 − MSYM", cat(t3["ii"]), num(t3["ii"]), "同上（4.3 的 16 格表）"],
            ["H5", "4.0b, 4.4, 4.0-5", "T4 LSC − FIXED", cat(abl["t4"]), num(abl["t4"]), sent_44(abl["t4"])],
            ["H6", "4.0b, 4.1, B7", "测试集上重复 H1，只用 k3", cat(c6), num(c6, ("k3",)), s6]]
    R.table("H_summary", "确认性假设 H1–H6（只有这六个与 B1 第 10000 轮的 S、D(0.5) 可进摘要）", ["编号", "条款", "比较", "类别", "数字", "事先写定的句子"], rows)
    return rows, c23, c6


def rows48(cmain, c23, c6, t3, panc):
    out = []
    if cmain is None:
        return ["待数据：H1 未读出。"]
    h1, cell = cmain["cat"], t3["cell"]
    if h1 == HI:
        if cell in ("S1", "S3") and c6 and c6["cat"] == HI:
            out.append("(a) H1 更高、T3 为 S1/S3、H6 一致。")
        if cell == "S4":
            out.append("(a′) H1 更高、T3 为 S4：去掉“公平对照排除了输入路径与噪声参数化”，改为“公平对照结果未定”。")
        if c6 and c6["cat"] != HI:
            out.append("(f) H6 与 H1 不一致：以测试集为准，按 (b) 写并写明没有重现。")
    else:
        out.append(f"(b) H1 = {h1}：贡献在评测方法与受控比较，不写优势" + ("；较低：写“加左右对称的普通网络更高”。" if h1 == LO else "。"))
    if cell == "S2" and h1 == HI:
        out.append("(c) T3 为 S2。")
    if cell == "S5" and h1 == HI:
        out.append("(c′) T3 为 S5。")
    out.append("(d) H2 = " + (c23["cat"] if c23 else PEND) + "：结论范围限定在被检验的读点。")
    if panc is None:
        out.append("(e) PANC 对比：" + PEND)
    elif panc:
        out.append(f"(e) PANC 在 {'、'.join(panc)} 上高于四腿共用的种子范围且差 > h：正文如实列，写明四腿共用不是已知最好的变体。")
    else:
        out.append("(e) 不触发（PANC 23499 的 k2、k3 没有高于范围且差 > h）。")
    if h1 == HI and cell is None:
        out.append("(a)/(c) 类行待 T3 读出。")
    if h1 == HI and cell in ("S1", "S3") and c6 is None:
        out.append("(a) 待 H6（测试集）。")
    return out


QA = [("第 10000 轮，四腿共用是否高于两个对照？", "按 4.1：k2、k3，较好对照按类取，h=max(0.05,2s)，看全部交叉配对。", "T02_main10000_compare", "H1"),
      ("训练到第 23499 轮是否仍更高？", "逐读点原样套 4.1（4.2）。", "T03b_long_compare", "H2"),
      ("差距能否由输入路径与噪声参数化（两者合起来）解释？", "T3 两个比较，16 格归属（4.3）。", "T06b_t3_compare", "H3"),
      ("后腿前后换位在完整训练分布下有没有用？", "T4：LSC − FIXED（4.4）。", "T08_t4_compare", "H5"),
      ("测试集上是否重现？", "B7，只用 k3（H6）。", "T14b_b7_compare", "H6")]
LIMIT = "仿真平地；失驱位置已知（B4 之外）；种子 3–4 个或更少，h 是项目判断线不是显著性检验；区间只作描述。"


def report(R, H, lines48):
    T = {t[0]: t for t in R.tables}
    hs = {r[0]: r for r in H}
    s = f"# 解封读数报告（自动生成 {L.now()}）\n\n总问题：一个控制策略，让机器狗在行驶中任意 1 到 4 个电机突然没力时，还能站住并继续走。\n\n"
    if R.old_only or R.seeds:
        s += f"> **验证运行，不是方案的判读**：old-only={R.old_only}，seeds={R.seeds}。封存或缺失的数据一律写“待数据”。\n\n"
    for q, how, tab, h in QA:
        r = hs[h]
        t = T.get(tab)
        s += f"## {h}　{q}\n\n**问题**：{q}\n\n**做法**：{how}\n\n**数字**：{r[4] or PEND}（完整表 `{tab}.md`）\n\n**能推出什么**：类别 = {r[3]}。{r[5]}\n\n**限定条件**：{LIMIT}{'测试集在训练中见过。' if h == 'H6' else '开发集（也用于选网络和定规则）。'}\n\n"
        if h == "H3":
            s += f"H4（A1 − 普通加对称）：类别 = {hs['H4'][3]}。{hs['H4'][4]}\n\n"
    s += "## 存活与行驶（B1）\n\n**问题**：优势出在“不摔”还是“继续按指令走”？\n\n**做法**：S 与 D(0.3/0.5/0.7) 分别按 4.1 判定；新种子 3、4 做确认检查。\n\n**数字与类别**：\n\n"
    b1 = T["T05b_b1_compare"]
    s += md_table("第 10000 轮与 23499 轮（k2、k3）", ["读点", "指标", "k", "差", "h", "类别"], [[r[0], r[1], r[2], r[7], r[9], r[17]] for r in b1[3] if r[2] in ("k2", "k3")])
    g = lambda m: next((r[17] for r in b1[3] if r[0] == 10000 and r[1] == m and r[2] == "k2"), PEND)
    S, D = g("S"), g("D0.5")
    if S == NS and D == HI:
        sen = "四腿共用的领先体现在继续按指令行驶上；在不摔（存活）上读不出差别（第 10000 轮，开发集）。"
    elif S == HI and D == HI:
        sen = "领先既包括存活也包括行驶。"
    elif S == NS and D in (NS, UN):
        sen = f"存活与行驶上：{S} / {D}。"
    else:
        sen = f"S = {S}，D(0.5) = {D}，照实写数。" if PEND not in (S, D) else PEND
    same = [g(m) for m in ("D0.3", "D0.5", "D0.7")]
    s += f"\n**能推出什么**：{sen}速度线：" + (PEND if PEND in same else ("读法在 0.3、0.5、0.7 下一致。" if len(set(same)) == 1 else f"在 0.3/0.5/0.7 下分别为 {'/'.join(same)}。")) + f" {T['T05c_b1_confirm'][4]}\n\n**限定条件**：{LIMIT}绝对水平随速度线明显变化。2 个种子的存活读数是事后发现。\n\n"
    for q, tabs in (("T5a：前后标志位有没有用（线索）", ["T09_t5a"]), ("T5b：k=4 低是不是抽样太少（诊断）", ["T10_t5b"]), ("B3：普通网络两侧平均是否改变结论", ["T11b_b3_sensitivity"]),
                    ("B4：标志不完美时排序是否改变（描述）", ["T12b_b4_compare"]), ("B5：换失驱时刻/力矩/阻力/指令时排序是否改变（描述）", ["T13b_b5_compare"]), ("差距是否随训练缩小（描述）", ["T03c_long_increments"])):
        t = T[tabs[0]]
        s += f"## {q}\n\n**数字**：见 `{tabs[0]}.md`。\n\n**能推出什么**：{t[4] or PEND}\n\n**限定条件**：只作描述，不进摘要；{LIMIT}\n\n"
    s += "## 4.8 结局预案对应哪几行（机械匹配；默认口径已于 12-22 由作者表态接受，见冻结记录）\n\n" + "".join(f"- {x}\n" for x in lines48)
    s += "\n## 无效运行\n\n" + T["T16_invalid_runs"][4] + "\n\n## 数据状态\n\n"
    miss = {}
    for (k, c), w in R.why.items():
        miss.setdefault((c.split(":")[0], w), []).append(k)
    s += "".join(f"- {c}：{w}，{len(v)} 项（如 {', '.join(sorted(set(v))[:4])}）\n" for (c, w), v in sorted(miss.items())) or "全部到位。\n"
    open(f"{R.out}/READOUT_REPORT.CN.md", "w", encoding="utf-8", newline="\n").write(s)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--old-only", action="store_true"); ap.add_argument("--seeds", default=""); ap.add_argument("--manifest", default="")
    ap.add_argument("--out", default=""); ap.add_argument("--no-boot", action="store_true")
    a = ap.parse_args(argv)
    if not a.out:
        a.out = f"{L.G35}/readout/out_" + ("verify" if a.old_only else "unsealed")
    man = L.read_manifest(a.manifest) if a.manifest else L.build_manifest()
    if not L.marker():
        new = [x for x in man if x["key"] not in L.OLD_KEYS]
        if not a.old_only:
            print(f"REFUSED: tmp/g35/RULES_FROZEN.txt does not exist and the manifest contains {len(new)} non-old keys (e.g. {new[0]['key'] if new else '-'}).\n"
                  "Nothing was read.  Before un-sealing only --old-only is allowed.")
            return 3
    R = Run(a)
    sec_status(R)
    cmain = sec_main(R); C_long = sec_long(R); sec_oldnew(R, cmain); sec_b1(R)
    t3 = sec_t3(R, cmain, None if cmain is None else cmain["cat"])
    abl = sec_t4t5(R); sec_b3(R, cmain, C_long); sec_b4(R, cmain); sec_b5(R, cmain)
    b7 = sec_b7(R, cmain, C_long); panc = sec_b6(R); sec_invalid(R)
    H, c23, c6 = hypotheses(R, cmain, C_long, t3, abl, b7)
    l48 = rows48(cmain, c23, c6, t3, panc)
    report(R, H, l48)
    with open(f"{R.out}/ALL_TABLES.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md_table(t[1], t[2], t[3], t[4]) for t in R.tables))
    with open(f"{R.out}/RUN_INFO.txt", "w", encoding="utf-8", newline="\n") as f:
        here = os.path.dirname(os.path.abspath(__file__))
        f.write(f"time {L.now()}\nargv {sys.argv[1:]}\nmarker {L.marker()}\nfiles opened {len(L.GATE.opened)}\nnon-old files opened {sum(1 for p in L.GATE.opened if not any('G1W_' + k + '_' in p for k in L.OLD_KEYS))}\n"
                + "".join(f"md5 {n} {L.md5(os.path.join(here, n))}\n" for n in ("ro_lib.py", "ro_readout.py")))
    if L.marker():
        with open(f"{L.G35}/readout/READ_LOG.txt", "a", encoding="utf-8") as f:
            f.write(f"{L.now()} un-sealed readout run: marker md5 {L.md5(L.MARK)}, {len(L.GATE.opened)} evaluation files opened, out {R.out}\n")
    print(f"tables {len(R.tables)} -> {R.out}  (files opened: {len(L.GATE.opened)}; report: READOUT_REPORT.CN.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
