# -*- coding: utf-8 -*-
"""从解封读数表更新 defense_fig_data.json（只读读数目录，不改其中任何文件）。

用法：python read_readout.py [读数目录]
默认目录：05_experiments/final_results/LATEST.txt 所指的读数目录
更新的节：main（T01、T02）、survival_split（T05、T05b）、k4_outcomes（T05d）、
checks.b_delay 与 flag_checks（T12、T12b）。其余节（公平对照、消融、换仿真器等）读数表尚无数据，不动。
所有数字原样取自读数表，只做四舍五入与同一网络各种子的算术平均（T05d 的三种结局）。
"""
import csv, io, json, os, sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.normpath(os.path.join(HERE, "..", "..", "..", "05_experiments", "final_results"))
# 默认读 LATEST.txt 所指的读数目录；也可把目录作为参数传入
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FR, io.open(os.path.join(FR, "LATEST.txt"), encoding="utf-8-sig").read().strip())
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

# ======================================================================== 第 1 版新增的节
# ---- flag_means：各失效信号条件下三种网络的均值（T12b 的“前者均值/后者均值”，种子 1、2）
fm = OrderedDict(_source=REL + "/T12b_b4_compare.csv（前者均值=共享网络，后者均值=对照；种子 1、2）")
for key, cond in FC.items():
    e = OrderedDict()
    for k in ("k2", "k3"):
        a = [x for x in t12b if x["比较"] == "共用 − 普通加对称" and x["条件/读点"] == cond and x["k"] == k][0]
        b = [x for x in t12b if x["比较"] == "共用 − 普通网络" and x["条件/读点"] == cond and x["k"] == k][0]
        e[k] = OrderedDict(leg=r3(a["前者均值"]), sym=r3(a["后者均值"]), plain=r3(b["后者均值"]),
                           diff_plain=sd(b["差"]), cat_plain=CAT.get(b["类别"], b["类别"]))
    fm[key] = e
D["flag_means"] = fm
dd = rows("T12d_b4_detector_delay.csv")
D["detector"] = OrderedDict(_source=REL + "/T12d_b4_detector_delay.csv",
                            delay_median_s=sorted(set("%.2f" % float(r["延迟中位(s)"]) for r in dd)),
                            detected=[[NET[r["网络"]], int(r["种子"]), int(r["检出电机数"])] for r in dd])

# ---- longrun：各读点的逐种子值、均值与判定（T03、T03b）
t03 = [r for r in rows("T03_long_values.csv") if r["指标"] == "D0.5"]
t03b = [r for r in rows("T03b_long_compare.csv") if r["指标"] == "D0.5"]
RP = ["5000", "10000", "14500", "19000", "23499"]
lr = OrderedDict(_source=REL + "/T03_long_values.csv、T03b_long_compare.csv；seeds 为各读点有评测值的有效种子，各读点种子组成不同",
                 iters=[int(x) for x in RP], nets=OrderedDict(), compare=OrderedDict())
ckpt = 0
for zh, net in NET.items():
    e = OrderedDict(k2=OrderedDict(mean=[], seeds=[]), k3=OrderedDict(mean=[], seeds=[]), seed_ids=[])
    for rp in RP:
        ss = [r for r in t03 if r["网络"] == zh and r["读点"] == rp and r["种子"].isdigit() and r["k2"] != ""]
        ckpt += len(ss)
        e["seed_ids"].append([int(r["种子"]) for r in ss])
        for k in ("k2", "k3"):
            e[k]["seeds"].append([r3(r[k]) for r in ss])
            e[k]["mean"].append(round(sum(float(r[k]) for r in ss) / len(ss), 3) if ss else None)
    lr["nets"][net] = e
catcol = [c for c in t03b[0] if c.startswith("类别")][0]
for rp in RP:
    e = OrderedDict()
    for k in ("k2", "k3"):
        r = [x for x in t03b if x["读点"] == rp and x["k"] == k]
        if r and r[0]["b=共用−较好对照"] != "":
            e[k] = OrderedDict(diff=sd(r[0]["b=共用−较好对照"]), pairs=r[0]["正配对/总数"], cat=CAT.get(r[0][catcol], r[0][catcol]))
        else:
            e[k] = None
    lr["compare"][rp] = e
D["longrun"] = lr

# ---- 速度阈值 0.3 / 0.7（T05b）与失效时刻第 1 步（T13b）
t05b_all = rows("T05b_b1_compare.csv")
sp = OrderedDict(_source=REL + "/T05b_b1_compare.csv（第 10000 次迭代，四个种子）")
for ind in ("D0.3", "D0.5", "D0.7"):
    e = OrderedDict()
    for k in ("k2", "k3"):
        r = [x for x in t05b_all if x["读点"] == "10000" and x["指标"] == ind and x["k"] == k][0]
        cc = [c for c in r if c.startswith("类别")][0]
        e[k] = OrderedDict(diff=sd(r["b=共用−较好对照"]), cat=CAT.get(r[cc], r[cc]))
    sp[ind] = e
D["speed_threshold"] = sp
t13b = rows("T13b_b5_compare.csv")
on = OrderedDict(_source=REL + "/T13b_b5_compare.csv（失效时刻第 1 步；种子 1、2）")
for k in ("k2", "k3"):
    r = [x for x in t13b if x["比较"] == "共用 − 普通加对称" and x["条件/读点"] == "失驱时刻 第1步" and x["k"] == k][0]
    on[k] = OrderedDict(diff=sd(r["差"]), cat=CAT.get(r["类别"], r["类别"]))
D["onset_step1"] = on
D["b5_pending"] = sorted(set(x["条件/读点"] for x in t13b if x["类别"] == "待数据"))

# ---- 只用新种子 3、4 的复核（T04）
t04 = rows("T04_seeds12_vs_new.csv")
c0 = list(t04[0].keys())[0]
ns = OrderedDict(_source=REL + "/T04_seeds12_vs_new.csv（仅种子 3、4；整机网络仅种子 4）")
for k in ("k2", "k3"):
    r = [x for x in t04 if x[c0].startswith("仅种子3、4") and x["指标"] == "D0.5" and x["k"] == k][0]
    ns[k] = sd(r["b=共用−较好对照"])
D["new_seeds_only"] = ns

# ---- “共享网络每一次训练都高于两种对照的每一次”是否成立（k=2、3，第 10000 次迭代）
ap = OrderedDict()
for i, k in ((2, "k2"), (3, "k3")):
    lo = min(m["seeds"]["leg"][i]); hi = max(m["seeds"]["sym"][i] + m["seeds"]["plain"][i])
    raw_lo = min(float(r[k]) for r in t01 if r["网络"] == "四腿共用" and r["种子"].isdigit())
    raw_hi = max(float(r[k]) for r in t01 if r["网络"] != "四腿共用" and r["种子"].isdigit())
    ap[k] = OrderedDict(leg_min=round(raw_lo, 3), ctrl_max=round(raw_hi, 3), holds=bool(raw_lo > raw_hi))
D["all_pairs"] = ap
m["pp"] = OrderedDict((k, int(round(float(t02[k]["b=共用−较好对照"]) * 100))) for k in ("k2", "k3"))   # 百分点，取整

# ---- 工作量（T00 清单与 T03）
t00 = rows("T00_manifest.csv")
MAIN = ("LSC", "MSYM", "PHC")
runs_main = sorted(set((r["臂"], r["运行"]) for r in t00 if r["臂"] in MAIN))
runs_bad = sorted(set((r["臂"], r["运行"]) for r in t00 if r["臂"] in MAIN and r["状态"] == "invalid"))
other = OrderedDict((arm, len(set(r["运行"] for r in t00 if r["臂"] == arm))) for arm in ("A1", "FIX", "NOBIT"))
files_opened = [l for l in io.open(os.path.join(SRC, "RUN_INFO.txt"), encoding="utf-8") if l.startswith("files opened")]
D["workload"] = OrderedDict(
    _source=REL + "/T00_manifest.csv（训练次数）、T03_long_values.csv（有评测值的有效检查点）、RUN_INFO.txt；每个检查点的评测回合数取 combos.episodes_per_model",
    fault_cases=D["combos"]["total"], main_runs=len(runs_main), main_runs_valid=len(runs_main) - len(runs_bad),
    main_runs_by_net=OrderedDict((NET_ARM, len([1 for a, _ in runs_main if a == arm])) for arm, NET_ARM in (("LSC", "leg"), ("MSYM", "sym"), ("PHC", "plain"))),
    checkpoints=ckpt, episodes_per_checkpoint=D["combos"]["episodes_per_model"], episodes_total=ckpt * D["combos"]["episodes_per_model"],
    other_runs=other, eval_files_opened=int(files_opened[0].split()[-1]) if files_opened else None)

# ---- 未见失效组合（不在读数目录里；取自论文 v4_staging/ch5.md 表“未见失效组合评测的交叉差值”，种子 1）
D["probe"] = OrderedDict(_source="论文 v4_staging/ch5.md 表 tbl:c5-unseen（256 种三腿组合；种子 1，10000 次迭代）",
                         leg=OrderedDict(seen="0.596", unseen="0.587", diff="+0.009", threshold="0.050"),
                         sym=OrderedDict(seen="0.478", unseen="0.469", diff="+0.009", threshold="0.065"),
                         fix=OrderedDict(seen="0.472", unseen="0.462", diff="+0.010", threshold="0.050"))

with io.open(JS, "w", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(D, ensure_ascii=False, indent=1))
print("updated", JS, "from", SRC)
print("main mean", json.dumps(m["mean"]), "judge", json.dumps(m["judge"], ensure_ascii=False))
print("survival judge", json.dumps(sv["judge"], ensure_ascii=False))
print("k4", out)
print("all_pairs", json.dumps(ap), "pp", json.dumps(m["pp"]))
print("workload", json.dumps(D["workload"], ensure_ascii=False))
print("longrun compare", json.dumps(lr["compare"], ensure_ascii=False))
print("speed", json.dumps(sp, ensure_ascii=False), "onset", json.dumps(on, ensure_ascii=False), "new", json.dumps(ns))
print("b5 pending", D["b5_pending"])


# ================= 第 2 版新增 =================
# ---- 相对整机网络的差（第 10000 次迭代；由 T01 未舍入的均值相减），以及正式页用的百分数
def _mean_raw(zh, k):
    v = [float(r[k]) for r in t01 if r["网络"] == zh and r["种子"].isdigit() and r[k] != ""]
    return sum(v) / len(v)
vp = OrderedDict(_source=REL + "/T01_main10000_values.csv（均值相减，未舍入）")
for k in ("k2", "k3"):
    d = _mean_raw("四腿共用", k) - _mean_raw("普通网络", k)
    vp[k] = OrderedDict(diff=sd(d), pp=int(round(d * 100)))
m["vs_plain"] = vp
m["min_pair"] = OrderedDict()
for k in ("k2", "k3"):
    pr = t02[k]["全部交叉配对差"].split()
    m["min_pair"][k] = sd(min(float(x) for x in pr))
m["threshold_rule"] = "阈值取 0.05 与 2 倍种子间标准差的较大者，且各次训练两两相比方向一致"

# ---- 速度标准 0.3 / 0.5 / 0.7 下各网络的均值（T05b，第 10000 次迭代，失效 2、3 个电机）
for ind in ("D0.3", "D0.5", "D0.7"):
    for k in ("k2", "k3"):
        r = [x for x in t05b_all if x["读点"] == "10000" and x["指标"] == ind and x["k"] == k][0]
        D["speed_threshold"][ind][k]["leg"] = r3(r["四腿共用均值"])
        D["speed_threshold"][ind][k]["sym"] = r3(r["普通加对称均值"])
        D["speed_threshold"][ind][k]["plain"] = r3(r["普通网络均值"])

# ---- 长训练：阈值与同一批种子的增量（T03b、T03c）
hcol = "h"
for rp in RP:
    for k in ("k2", "k3"):
        r = [x for x in t03b if x["读点"] == rp and x["k"] == k]
        if r and D["longrun"]["compare"][rp][k]:
            D["longrun"]["compare"][rp][k]["threshold"] = "%.3f" % r3(r[0][hcol])
t03c = rows("T03c_long_increments.csv")
inc = OrderedDict(_source=REL + "/T03c_long_increments.csv（同一种子从第 10000 到第 23499 次迭代）", rows=[])
for r in t03c:
    if r["网络"] in NET and r["种子"].isdigit() and r["增量"] != "":
        inc["rows"].append([NET[r["网络"]], int(r["种子"]), r["k"], s3(r["10000"]), s3(r["23499"]), sd(r["增量"])])
D["longrun"]["increments"] = inc

json.dump(D, io.open(JS, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("v2", json.dumps(m["vs_plain"], ensure_ascii=False), m["min_pair"], D["longrun"]["compare"]["23499"], len(inc["rows"]))
print("v2 speed", json.dumps(D["speed_threshold"], ensure_ascii=False))
print("v2 workload", D["workload"]["checkpoints"], D["workload"]["episodes_total"])
