# -*- coding: utf-8 -*-
"""从解封读数表更新 defense_fig_data.json（只读读数目录，不改其中任何文件）。

用法：python read_readout.py [读数目录]
默认目录：05_experiments/final_results/readout_2026-12-22a
更新的节：main（T01、T02）、survival_split（T05、T05b）、k4_outcomes（T05d）、
checks.b_delay 与 flag_checks（T12、T12b）。其余节（公平对照、消融、换仿真器等）读数表尚无数据，不动。
所有数字原样取自读数表，只做四舍五入与同一网络各种子的算术平均（T05d 的三种结局）。
"""
import csv, io, json, os, sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(
    os.path.join(HERE, "..", "..", "..", "05_experiments", "final_results", "readout_2026-12-22a"))
JS = os.path.join(HERE, "defense_fig_data.json")
NET = {"四腿共用": "leg", "普通加对称": "sym", "普通网络": "plain"}
COLS = ["none", "k1", "k2", "k3", "k4"]
CAT = {"更高": "高于", "读不出差别": "未超过阈值", "更低": "低于"}


def rows(name):
    with io.open(os.path.join(SRC, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def r3(v):
    return round(float(v) + 1e-12, 3)


def s3(v):
    return "%.3f" % r3(v)


def sd(v):
    return "%+.3f" % r3(v)


D = json.load(io.open(JS, encoding="utf-8"), object_pairs_hook=OrderedDict)
REL = os.path.relpath(SRC, os.path.join(HERE, "..", "..", "..")).replace("\\", "/")

# ---- main：T01 逐种子与均值，T02 判定
m = D["main"]
t01 = [r for r in rows("T01_main10000_values.csv") if r["读点"] == "10000" and r["指标"] == "D0.5"]
for zh, net in NET.items():
    seeds = [r for r in t01 if r["网络"] == zh and r["种子"].isdigit()]
    mean = [r for r in t01 if r["网络"] == zh and r["种子"] == "均值"][0]
    m["n_seeds"][net] = len(seeds)
    m["mean"][net] = [s3(mean[c]) for c in COLS]
    m["seeds"][net] = [[r3(r[c]) for r in seeds] for c in COLS]
    m.setdefault("seed_ids", OrderedDict())[net] = [int(r["种子"]) for r in seeds]
t02 = {r["k"]: r for r in rows("T02_main10000_compare.csv") if r["读点"] == "10000" and r["指标"] == "D0.5"}
catcol = [c for c in t02["k2"] if c.startswith("类别")][0]
for k in ("k2", "k3"):
    r = t02[k]
    m["judge"][k] = OrderedDict(diff=sd(r["b=共用−较好对照"]), threshold="%.2f" % float(r["h"]),
                                pairs=r["正配对/总数"], cat=CAT.get(r[catcol], r[catcol]),
                                better="sym" if r["较好对照"] == "普通加对称" else "plain")
m["placeholder"] = False
m["_source"] = REL + "/T01_main10000_values.csv（逐种子与均值）、T02_main10000_compare.csv（判定）；第 10000 次迭代，开发集 357 类，列依次为无失效、k=1..4"

# ---- survival_split：T05 存活率 S，T05b 判定
t05 = [r for r in rows("T05_b1_values.csv") if r["读点"] == "10000" and r["指标"] == "S"]
sv = OrderedDict(mean=OrderedDict(), seeds=OrderedDict())
for zh, net in NET.items():
    seen, seeds = set(), []
    for r in t05:
        if r["网络"] == zh and r["种子"].isdigit() and r["种子"] not in seen:   # 表里逐种子行重复出现两次
            seen.add(r["种子"]); seeds.append(r)
    mean = [r for r in t05 if r["网络"] == zh and r["种子"] == "均值"][0]
    sv["mean"][net] = [s3(mean[c]) for c in COLS]
    sv["seeds"][net] = [[r3(r[c]) for r in seeds] for c in COLS]
t05b = {r["k"]: r for r in rows("T05b_b1_compare.csv") if r["读点"] == "10000" and r["指标"] == "S"}
catcol = [c for c in t05b["k2"] if c.startswith("类别")][0]
sv["judge"] = OrderedDict((k, OrderedDict(diff=sd(t05b[k]["b=共用−较好对照"]), threshold="%.2f" % float(t05b[k]["h"]),
                                          cat=CAT.get(t05b[k][catcol], t05b[k][catcol]))) for k in ("k2", "k3"))
D["survival_split"] = OrderedDict(_source=REL + "/T05_b1_values.csv（指标 S）、T05b_b1_compare.csv；行驶成功率取 main 节",
                                  pending=False, survival=sv)

# ---- k4_outcomes：T05d，各网络对有效种子取平均
t05d = [r for r in rows("T05d_b1_outcomes.csv") if r["读点"] == "10000" and r["k"] == "k4"]
out = []
for zh, net in (("四腿共用", "leg"), ("普通加对称", "sym"), ("普通网络", "plain")):
    rs = [r for r in t05d if r["网络"] == zh]
    avg = lambda c: round(sum(float(r[c]) for r in rs) / len(rs), 3)
    out.append([net, len(rs), avg("成功D(0.5)"), avg("存活未达标"), avg("摔倒")])
D["k4_outcomes"] = OrderedDict(_source=REL + "/T05d_b1_outcomes.csv（第 10000 次迭代，k4）；每行为该网络各有效种子的平均：网络、种子数、行驶成功、存活但速度不达标、摔倒",
                               placeholder=False, rows=out)

# ---- 失效标志检验：T12（逐种子值）、T12b（共用 − 对照，种子 1、2）
COND = OrderedDict([("无变化(d=0，即主评测)", ("d0", 0.0)), ("标志晚 2 步(0.04 s)", ("d004", 0.04)),
                    ("晚 5 步(0.1 s)", ("d010", 0.10)), ("晚 10 步(0.2 s)", ("d020", 0.20))])
t12 = rows("T12_b4_values.csv")
bd = OrderedDict(pending=False, _source=REL + "/T12_b4_values.csv（种子 1、2，第 10000 次迭代，k2）",
                 delay_s=[v[1] for v in COND.values()], k2=OrderedDict())
for zh, net in NET.items():
    per = [[r3(r["k2"]) for r in t12 if r["条件"] == c and r["网络"] == zh] for c in COND]
    bd["k2"][net] = OrderedDict(seeds=per, mean=[round(sum(float(r["k2"]) for r in t12 if r["条件"] == c and r["网络"] == zh) / len(p), 3)
                                                 for c, p in zip(COND, per)])
D["checks"]["b_delay"] = bd
D["checks"]["pending"] = True          # (a)(c) 仍无数据
D["checks"]["a_fair"]["pending"] = True
D["checks"]["c_sim"]["pending"] = True
t12b = rows("T12b_b4_compare.csv")
FC = OrderedDict([("d0", "无变化(d=0，即主评测)"), ("d004", "标志晚 2 步(0.04 s)"), ("d010", "晚 5 步(0.1 s)"),
                  ("d020", "晚 10 步(0.2 s)"), ("false_alarm", "误报"), ("miss", "漏报(最小编号)"),
                  ("same_leg", "同腿错位"), ("mirror", "镜像错位(不撞车类)"), ("detector", "检测器闭环(CUSUM)")])
fc = OrderedDict(_source=REL + "/T12b_b4_compare.csv（共用 − 普通加对称，种子 1、2，2×2 交叉配对；只作描述）")
for key, cond in FC.items():
    e = OrderedDict()
    for k in ("k2", "k3"):
        r = [x for x in t12b if x["比较"] == "共用 − 普通加对称" and x["条件/读点"] == cond and x["k"] == k][0]
        e[k] = OrderedDict(diff=sd(r["差"]), threshold="%.3f" % float(r["h"]), pairs=r["正配对/总数"], cat=CAT.get(r["类别"], r["类别"]))
    fc[key] = e
D["flag_checks"] = fc

with io.open(JS, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(D, ensure_ascii=False, indent=1))
print("updated", JS, "from", SRC)
print("main mean", json.dumps(m["mean"]), "judge", json.dumps(m["judge"], ensure_ascii=False))
print("survival judge", json.dumps(sv["judge"], ensure_ascii=False))
print("k4", out)
print("flag", json.dumps({k: v for k, v in fc.items() if k != "_source"}, ensure_ascii=False))
