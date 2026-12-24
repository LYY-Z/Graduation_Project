# -*- coding: utf-8 -*-
"""从解封读数表更新 defense_fig_data.json（只读读数目录，不改其中任何文件）。

用法：python read_readout.py [读数目录]
默认目录：05_experiments/final_results/LATEST.txt 所指的读数目录
更新的节：main（T01、T02）、survival_split（T05、T05b）、k4_outcomes（T05d）、
checks.b_delay 与 flag_checks（T12、T12b）；fair、ablation、test_set（T06、T06b、T07、T08、T14、T14b），
mujoco（05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json），文件末尾逐项断言核对。
所有数字原样取自读数表，只做四舍五入与同一网络各种子的算术平均（T05d 的三种结局）。
"""
import csv, io, json, os, sys
from fractions import Fraction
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
for _k in ("pending", "a_fair", "c_sim"):      # 旧的空位；第 2.3 版起改用 fair、ablation、mujoco 三节
    D["checks"].pop(_k, None)
D["checks"]["_source"] = REL + "/T12_b4_values.csv"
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
on2 = OrderedDict(_source=REL + "/T13b_b5_compare.csv（失效时刻第 500 步，即第 10 s；种子 1、2）")
for k in ("k2", "k3"):
    r = [x for x in t13b if x["比较"] == "共用 − 普通加对称" and x["条件/读点"] == "失驱时刻 第500步" and x["k"] == k][0]
    on2[k] = OrderedDict(diff=sd(r["差"]), cat=CAT.get(r["类别"], r["类别"]))
D["onset_step500"] = on2
CD = OrderedDict([("tq075", "力矩上限×0.75"), ("tq150", "力矩上限×1.5"), ("res0", "被动阻力(0,0)"), ("res2", "被动阻力(0.4,1.0)"), ("grid", "固定指令网格")])
cd = OrderedDict(_source=REL + "/T13b_b5_compare.csv（共用 − 普通加对称，种子 1、2，第 10000 次迭代）")
for key, cond in CD.items():
    cd[key] = OrderedDict()
    for k in ("k2", "k3"):
        r = [x for x in t13b if x["比较"] == "共用 − 普通加对称" and x["条件/读点"] == cond and x["k"] == k][0]
        cd[key][k] = OrderedDict(diff=sd(r["差"]), threshold="%.3f" % float(r["h"]), over=float(r["差"]) > float(r["h"]), pairs=r["正配对/总数"])
D["other_conditions"] = cd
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

D.pop("probe", None)          # 未见失效组合：读数目录与论文第 5 版均无，第 2.4 版删除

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


# ================= 第 2.3 版新增：公平对照、结构消融、测试集、换仿真器 =================
KS = ("k2", "k3")


def seeds_mean(table, zh, keep):
    """某网络在第 10000 次迭代的逐种子值与未舍入均值；均值由逐种子值重算。"""
    rs = [r for r in table if r["网络"] == zh and r["读点"] == "10000" and r["指标"] == "D0.5" and r["种子"].isdigit() and r["k2"] != ""]
    raw = OrderedDict((k, [float(r[k]) for r in rs]) for k in keep)
    return OrderedDict(n=len(rs), seeds=OrderedDict((k, [r3(v) for v in raw[k]]) for k in keep),
                       mean=OrderedDict((k, s3(sum(raw[k]) / len(rs))) for k in keep)), raw


def cmp_row(table, name, cond, k):
    r = [x for x in table if x["比较"].startswith(name) and x["条件/读点"].startswith(cond) and x["k"] == k][0]
    return OrderedDict(diff=sd(r["差"]), threshold="%.2f" % float(r["h"]), over=float(r["差"]) > float(r["h"]),
                       pairs=r["正配对/总数"], cat=CAT.get(r["类别"], r["类别"]))


t06, t06b = rows("T06_t3_values.csv"), rows("T06b_t3_compare.csv")
t07, t08 = rows("T07_ablation_values.csv"), rows("T08_t4_compare.csv")
t14, t14b = rows("T14_b7_test_values.csv"), rows("T14b_b7_compare.csv")
RAW = {}
fair = OrderedDict(_source=REL + "/T06_t3_values.csv、T06b_t3_compare.csv（开发集，第 10000 次迭代）", nets=OrderedDict())
for zh, net in (("普通加对称", "sym"), ("公平对照A1", "fair"), ("四腿共用", "leg")):
    fair["nets"][net], RAW["fair", net] = seeds_mean(t06, zh, KS)
fair["leg_fair"] = OrderedDict((k, cmp_row(t06b, "(i)", "第10000轮", k)) for k in KS)
fair["fair_sym"] = OrderedDict((k, cmp_row(t06b, "(ii)", "第10000轮", k)) for k in KS)
D["fair"] = fair
abl = OrderedDict(_source=REL + "/T07_ablation_values.csv、T08_t4_compare.csv（开发集，第 10000 次迭代）、T09_t5a.csv", nets=OrderedDict())
for zh, net in (("共用-不对齐(T4)", "fix"), ("共用-去前后标志(T5a)", "nobit"), ("四腿共用", "leg")):
    abl["nets"][net], RAW["abl", net] = seeds_mean(t07, zh, ("none",) + KS)
abl["leg_fix"] = OrderedDict((k, cmp_row(t08, "共用 − 不对齐", "第10000轮", k)) for k in KS)
abl["leg_nobit"] = OrderedDict()            # T09 的方向是“去标志 − 共用”，这里换成“共用 − 去标志”
for k in KS:
    r = [x for x in rows("T09_t5a.csv") if x["条件/读点"] == "第10000轮" and x["k"] == k][0]
    pos, tot = [int(x) for x in r["正配对/总数"].split("/")]
    assert not any(float(x) == 0 for x in r["全部交叉配对差"].split())
    abl["leg_nobit"][k] = OrderedDict(diff=sd(-float(r["差"])), over=abs(float(r["差"])) > float(r["h"]), pairs="%d/%d" % (tot - pos, tot))
D["ablation"] = abl
tst = OrderedDict(_source=REL + "/T14_b7_test_values.csv、T14b_b7_compare.csv（测试集，第 10000 次迭代；判定事先定为只看 k=3，k=2 只报告）", nets=OrderedDict(), compare=OrderedDict())
for zh, net in NET.items():
    tst["nets"][net], RAW["test", net] = seeds_mean(t14, zh, KS + ("k4",))
for k in KS + ("k4",):
    r = [x for x in t14b if x["读点"] == "测试集10000" and x["指标"] == "D0.5" and x["k"] == k][0]
    tst["compare"][k] = OrderedDict(diff=sd(r["b=共用−较好对照"]), threshold="%.2f" % float(r["h"]), pairs=r["正配对/总数"])
# 测试集类数：论文第 3 章“失效组合数与镜像类数”表的合计行
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
tot = [l for l in io.open(os.path.join(ROOT, "07_thesis", "thesis_draft", "v5_staging", "ch3.md"), encoding="utf-8") if l.startswith("| 合计 |")][0]
tot = [int(x) for x in tot.strip().strip("|").split("|")[1:]]
assert tot[:3] == [D["combos"]["total"], D["combos"]["classes_total"], D["combos"]["dev_total"]], tot
D["combos"]["test_total"] = tot[3]
D["test_set"] = tst
# 换仿真器
MJ = os.path.join(ROOT, "05_experiments", "sim2sim_mujoco_2026-12-22", "results", "analysis", "report.json")
rep = json.load(io.open(MJ, encoding="utf-8"))
MN = {"phc": "plain", "msym": "sym", "lsc": "leg"}
mj = OrderedDict(_source="05_experiments/sim2sim_mujoco_2026-12-22/results/analysis/report.json（开发集，第 10000 次迭代，策略不重新训练）", mean=OrderedDict(), isaac=OrderedDict(), diff=OrderedDict(), isaac_diff=OrderedDict(), pairs=OrderedDict())
for e in rep["table"]:
    mj["mean"].setdefault(MN[e["net"]], []).append(s3(e["mujoco"]))
    mj["isaac"].setdefault(MN[e["net"]], []).append(s3(e["isaac"]))
for k in ("2", "3"):
    a, b = rep["mujoco"]["per_k"][k], rep["isaac"]["per_k"][k]
    assert a["control"] == b["control"] == "msym"
    mj["diff"]["k" + k] = sd(a["delta"]); mj["isaac_diff"]["k" + k] = sd(b["delta"])
    ps = [x - y for x in a["per_seed"]["lsc"].values() for y in a["per_seed"]["msym"].values()]
    assert len(ps) == a["n_pairs"]
    mj["pairs"]["k" + k] = "%d/%d" % (sum(v > 0 for v in ps), len(ps))
pick = json.load(io.open(os.path.join(ROOT, "07_thesis", "media", "mujoco", "pick.json"), encoding="utf-8"))
cv = pick["counts_vx"]                                # 键的顺序：整机/对称/共享
mj["clip"] = OrderedDict(_source="07_thesis/media/mujoco/pick.json", cmd="%.2f" % (sum(c * c for c in pick["cmd"]) ** 0.5), robot=pick["robot"],
                         rate=OrderedDict((MN[n], pick["class_success"][n]) for n in ("phc", "msym", "lsc")), n_vx=pick["n_vx"],
                         n_target=cv["slow/slow/ok"], n_all_ok=cv["ok/ok/ok"], n_leg_fail_ctrl_ok=sum(v for c, v in cv.items() if c.split("/")[2] != "ok" and "ok" in c.split("/")[:2]))
# 示例回合：失效电机取自类清单（跳过注释行），平均速度由逐步数据重算（第 6–20 s，沿指令方向）
_cl = [l.strip() for l in io.open(os.path.join(ROOT, "05_experiments", "sim2sim_mujoco_2026-12-22", "dev_classes.txt"), encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")]
import re
mj["clip"]["motors"] = "+".join(re.findall(r"\d+", _cl[pick["class_index"]]))
_st = [r for r in csv.DictReader(io.open(os.path.join(ROOT, "07_thesis", "media", "mujoco", "V1_k3main_mujoco_steps.csv"), encoding="utf-8-sig")) if float(r["time_s"]) >= 6.0]
mj["clip"]["speed"] = OrderedDict((MN[n], "%.2f" % (sum(float(r["v_along_cmd_%s_mps" % n]) for r in _st) / len(_st))) for n in ("phc", "msym", "lsc"))
D["mujoco"] = mj

# ---- 断言核对：任务书给出的数字与读数文件逐项一致；换了读数目录后若数字变动，这里会停下
N_CHECK = [0]


def chk(what, got, want):
    if got != want:
        raise AssertionError("%s：文件中为 %r，应为 %r" % (what, got, want))
    N_CHECK[0] += 1


for net, w in (("sym", ("0.735", "0.428")), ("fair", ("0.775", "0.477")), ("leg", ("0.815", "0.528"))):
    for k, v in zip(KS, w):
        chk("公平对照 %s %s" % (net, k), fair["nets"][net]["mean"][k], v)
for net, w in (("leg", ("0.795", "0.556")), ("sym", ("0.715", "0.426")), ("plain", ("0.620", "0.298"))):
    for k, v in zip(KS, w):
        chk("测试集 %s %s" % (net, k), tst["nets"][net]["mean"][k], v)
for net, w in (("leg", ("0.804", "0.517")), ("sym", ("0.737", "0.426")), ("plain", ("0.623", "0.294"))):
    for i, v in zip((2, 3), w):
        chk("MuJoCo %s k%d" % (net, i), mj["mean"][net][i], v)
for k, a, b, t, m1, m2, f in (("k2", "+0.040", "+0.040", "+0.080", "+0.068", "+0.079", "+0.048"), ("k3", "+0.051", "+0.049", "+0.130", "+0.090", "+0.100", "+0.064")):
    chk("共享−公平对照 " + k, fair["leg_fair"][k]["diff"], a)
    chk("公平对照−对称 " + k, fair["fair_sym"][k]["diff"], b)
    chk("测试集 共享−对称 " + k, tst["compare"][k]["diff"], t)
    chk("测试集 配对 " + k, tst["compare"][k]["pairs"], "16/16")
    chk("MuJoCo 共享−对称 " + k, mj["diff"][k], m1)
    chk("MuJoCo 配对 " + k, mj["pairs"][k], "16/16")
    chk("Isaac Lab 共享−对称 " + k, mj["isaac_diff"][k], m2)
    chk("消融 共享−无前后换位 " + k, abl["leg_fix"][k]["diff"], f)
    chk("消融 配对 " + k, abl["leg_fix"][k]["pairs"], "12/12")
    chk("消融均值 " + k, abl["nets"]["fix"]["mean"][k], {"k2": "0.767", "k3": "0.463"}[k])     # 任务书写 0.464；T07 均值行为 0.463467，按 0.463
    # 差值表与逐种子均值相减互相核对；report.json 里的 Isaac Lab 值与 T01 一致
    d = lambda A, B: sum(A[k]) / len(A[k]) - sum(B[k]) / len(B[k])
    chk("重算 " + k, sd(d(RAW["fair", "leg"], RAW["fair", "fair"])), a)
    chk("重算 " + k, sd(d(RAW["fair", "fair"], RAW["fair", "sym"])), b)
    chk("重算 " + k, sd(d(RAW["test", "leg"], RAW["test", "sym"])), t)
    chk("重算 " + k, sd(d(RAW["abl", "leg"], RAW["abl", "fix"])), f)
    chk("Isaac 与主表 " + k, [mj["isaac"][n][int(k[1])] for n in ("plain", "sym", "leg")], [m["mean"][n][int(k[1])] for n in ("plain", "sym", "leg")])
chk("消融种子数", abl["nets"]["fix"]["n"], 3)
chk("公平对照：k=2 两段均未超过阈值", (fair["leg_fair"]["k2"]["over"], fair["fair_sym"]["k2"]["over"]), (False, False))
# ---- 第 2.4 版：第 8 页图注的训练次数、同一批种子的差值、换仿真器的回合数
NT = OrderedDict((n, [len(x) for x in lr["nets"][n]["seed_ids"]]) for n in ("leg", "sym", "plain"))
chk("各读点训练次数", NT, OrderedDict([("leg", [4, 4, 4, 3, 3]), ("sym", [4, 4, 4, 3, 3]), ("plain", [3, 3, 2, 2, 2])]))
D["longrun"]["n_by_iter"] = NT
ss = OrderedDict(_source=REL + "/T03_long_values.csv；只用训练到第 23499 次的种子（共享 2、3、4，对称 1、3、4）")
for rp in RP[1:]:
    ss[rp] = OrderedDict()
    for k in KS:
        g = lambda zh, ids: [float(r[k]) for r in t03 if r["网络"] == zh and r["读点"] == rp and r["种子"] in ids]
        a, b = g("四腿共用", ("2", "3", "4")), g("普通加对称", ("1", "3", "4"))
        assert len(a) == len(b) == 3
        ss[rp][k] = sd(sum(a) / 3 - sum(b) / 3)
D["longrun"]["same_seeds"] = ss
chk("同种子差值 14500", (ss["14500"]["k2"], ss["14500"]["k3"]), ("+0.057", "+0.072"))
chk("检测器闭环", (fc["detector"]["k2"]["diff"], fc["detector"]["k3"]["diff"]), ("+0.079", "+0.106"))
# MuJoCo 正式评测的回合数与发散数：逐个运行单元累加，与结果文档的 581350、0 核对
import glob
import re
MD = os.path.join(ROOT, "05_experiments", "sim2sim_mujoco_2026-12-22")
doc = re.search(r"\*\*发散\*\*：(\d+) 个回合中 (\d+) 个", io.open(os.path.join(MD, "RESULTS_sim2sim.CN.md"), encoding="utf-8").read())
mj["episodes"], mj["diverged"] = int(doc.group(1)), int(doc.group(2))
c_ = D["combos"]["dev_per_k"]
main_n = 4000 + c_[0] * 500 + sum(c_[1:]) * 100                      # 主设置，每个模型
fric_n = (c_[1] + c_[2]) * 50                                       # 动摩擦设置，失效 2、3 个
chk("MuJoCo 回合数", mj["episodes"], (main_n + fric_n) * sum(len(v) for v in rep["seeds"].values()))
chk("MuJoCo 发散", (mj["diverged"], sum(rep["diverged_share"].values())), (0, 0.0))
# T15：分层优先级回放（PLRK）与共享网络各次训练的范围
t15 = [r for r in rows("T15_b6_literature.csv") if r["方法"] == "PLRK" and r["k"] in KS]
assert len(t15) == 4 and all(float(r["差"]) < 0 and abs(float(r["差"])) < 0.05 for r in t15)
D["plr"] = [[r["读点"], r["k"], r["该臂值"], r["底座范围"], sd(r["差"])] for r in t15]
chk("PLRK 低于共享网络各次最小值的读点数", sum(float(r["该臂值"]) < float(r["底座范围"].split("–")[0]) for r in t15), 3)
N_CHECK[0] += 1
# ---- 第 2.5 版
chk("读数目录", REL.rstrip("/").split("/")[-1], "readout_2026-12-23d")
chk("其他条件无空缺", D["b5_pending"], [])
nb = abl["nets"]["nobit"]
chk("无前后标志位 均值", (nb["n"], nb["mean"]["k2"], nb["mean"]["k3"]), (2, "0.803", "0.503"))
chk("共享−无前后标志位", [(abl["leg_nobit"][k]["diff"], abl["leg_nobit"][k]["over"]) for k in KS], [("+0.011", False), ("+0.025", False)])
for k in KS:
    chk("重算 共享−无前后标志位 " + k, sd(sum(RAW["abl", "leg"][k]) / 4 - sum(RAW["abl", "nobit"][k]) / 2), abl["leg_nobit"][k]["diff"])
for key, a, b in (("tq075", "+0.038", "+0.073"), ("tq150", "+0.089", "+0.120"), ("res0", "+0.058", "+0.054"), ("res2", "+0.088", "+0.112"), ("grid", "+0.043", "+0.073")):
    chk("其他条件 " + key, (cd[key]["k2"]["diff"], cd[key]["k3"]["diff"], cd[key]["k2"]["over"], cd[key]["k3"]["over"]), (a, b, key not in ("tq075", "grid"), True))
    chk("其他条件配对 " + key, [cd[key][k]["pairs"] for k in KS], ["4/4", "4/4"])
t10 = {r["k"]: r for r in rows("T10_t5b.csv") if r["指标"] == "D0.5"}
D["k4_sampling"] = OrderedDict((k, OrderedDict(value="%.3f" % float(t10[k]["T5b值"]), diff=sd(t10[k]["差"]))) for k in ("k2", "k3", "k4"))
# ---- 第 3.0 版：相对提升、逐类统计、训练效率的插值估计（均由读数表与逐类表重算，再与 favourable_analysis/out 核对）
FAV = os.path.join(ROOT, "05_experiments", "final_results", "favourable_analysis", "out")
FREL = "05_experiments/final_results/favourable_analysis/out"
fcsv = lambda n: list(csv.DictReader(io.open(os.path.join(FAV, n), encoding="utf-8-sig")))
raw = dict((net, [float([r for r in t01 if r["网络"] == zh and r["种子"] == "均值"][0][c]) for c in COLS]) for zh, net in NET.items())
a1 = dict(((r["k"], r["对照"]), r) for r in fcsv("a1_relative.csv") if r["集合"] == "开发集@10000")
rel = OrderedDict(_source=REL + "/T01_main10000_values.csv（均值之比）", vs_sym=OrderedDict(), vs_plain=OrderedDict())
for i in (1, 2, 3, 4):
    for zh, net in (("对称", "sym"), ("整机", "plain")):
        a, b = raw["leg"][i], raw[net][i]
        r = a1[(str(i), zh)]
        assert abs(a / b - 1 - float(r["相对提升"])) < 2e-5 and r["正配对"] == ("16/16" if net == "sym" else "12/12")
        rel["vs_" + net]["k%d" % i] = OrderedDict(diff=sd(a - b), gain="%.1f" % (100 * (a / b - 1)), ratio="%.2f" % (a / b), fail_cut="%.1f" % (100 * (1 - (1 - a) / (1 - b))))
D["relative"] = rel
chk("相对提升", [rel["vs_sym"][k]["gain"] for k in ("k2", "k3", "k4")], ["10.8", "23.2", "41.5"])
chk("失效 4 个为整机网络的倍数", rel["vs_plain"]["k4"]["ratio"], "2.07")
for i in (1, 2, 3, 4):
    chk("最低一次高于两种对照最高一次 k%d" % i, min(m["seeds"]["leg"][i]) > max(m["seeds"]["sym"][i] + m["seeds"]["plain"][i]), True)
pc_ = [r for r in fcsv("per_class_dev_10000.csv") if r["k"] != "0"]
chk("失效类数", len(pc_), D["combos"]["dev_total"])
# 逐类比较用整数回合计数（各次训练合计）交叉相乘，不用浮点均值；计数由 figs/export_class_counts.py 从逐回合文件统计
CC = OrderedDict((r["class"], dict((k_, int(v)) for k_, v in r.items() if k_ != "class")) for r in csv.DictReader(io.open(os.path.join(HERE, "class_counts_10000.csv"), encoding="utf-8")))
chk("计数表与逐类表同一批类", sorted(CC), sorted(r["类"].replace("_", "+") for r in pc_))
for r in pc_:
    c_ = CC[r["类"].replace("_", "+")]
    for zh, n in (("共享", "leg"), ("对称", "sym"), ("整机", "plain")):
        assert abs(c_[n + "_ok"] / float(c_[n + "_n"]) - float(r[zh])) < 6e-5, (r["类"], zh)
cls = OrderedDict(_source="figs/class_counts_10000.csv（整数回合计数）；与 " + FREL + "/per_class_dev_10000.csv 逐类核对", by_k=OrderedDict())
def _cmp(c, n):      # 成功率之差的分子、分母（整数）
    return c["leg_ok"] * c[n + "_n"] - c[n + "_ok"] * c["leg_n"], c["leg_n"] * c[n + "_n"]
def _med(v):
    v = sorted(v); n = len(v)
    return (v[(n - 1) // 2] + v[n // 2]) / 2
for key in ("k1", "k2", "k3", "k4", "all"):
    sel = [c for c in CC.values() if key == "all" or c["k"] == int(key[1])]
    a_, b_ = [_cmp(c, "sym") for c in sel], [_cmp(c, "plain") for c in sel]
    med = _med([Fraction(x, y) for x, y in a_]) * 1000
    med = (1 if med >= 0 else -1) * int(abs(med) + Fraction(1, 2)) / 10.0      # 百分点，四舍五入到 0.1
    cls["by_k"][key] = OrderedDict(n=len(sel), gt_sym=sum(x > 0 for x, y in a_), tie_sym=sum(x == 0 for x, y in a_), gt_plain=sum(x > 0 for x, y in b_),
                                   over01=sum(10 * x > y for x, y in a_), under01=sum(10 * x < -y for x, y in a_), med="%+.1f" % med)
    if key != "all":
        v = [float(r["共享"]) for r in pc_ if r["k"] == key[1]]
        chk("逐类均值与主表一致 " + key, s3(sum(v) / len(v)), m["mean"]["leg"][int(key[1])])
cls["points"] = [[int(r["k"]), r3(r["对称"]), r3(r["共享"])] for r in pc_]
al = cls["by_k"]["all"]
chk("逐类计数（整数比较）", (al["n"], al["gt_sym"], al["tie_sym"], al["gt_plain"], al["over01"], al["under01"]), (357, 296, 10, 343, 130, 1))
D["per_class"] = cls
def one(c):
    r = [x for x in pc_ if x["类"].replace("_", "+") == c][0]
    return OrderedDict(cls=c, motors=r["电机"], rate=OrderedDict((n, s3(r[z])) for z, n in (("整机", "plain"), ("对称", "sym"), ("共享", "leg"))),
                       mujoco=OrderedDict((n, s3(r["MuJoCo" + z])) for z, n in (("整机", "plain"), ("对称", "sym"), ("共享", "leg"))))
D["clip_class"], D["k4_example"] = one("0+8+10"), one("4+12+14+15")
chk("示例类种子均值", list(D["clip_class"]["rate"].values()), ["0.317", "0.413", "0.520"])
chk("失效 4 个示例类", list(D["k4_example"]["rate"].values()), ["0.033", "0.175", "0.505"])
# 备用页的三段示例回合（V6–V8）：类成功率取自逐类表，回合速度取自 picks_examples_v2.json（完整 20 s），
# 并与逐步数据 *_steps.csv（截到 19.96 s）的计算值互核，容差 0.002 m/s；再与选片说明 SELECTION_RULE_examples_v2.md 的数值核对
_med = os.path.join(HERE, "..", "..", "media", "isaac", "defense_v2")
D["examples"] = OrderedDict()
_picks = dict((i["id"], i) for i in json.load(io.open(os.path.join(_med, "picks_examples_v2.json"), encoding="utf-8"))["items"])
for key, stem, c, rate, cmd_, v3_ in (
        ("k4", "V6_k4_example", "4+12+14+15", ["0.033", "0.175", "0.505"], "0.74", ["0.23", "0.00", "0.46"]),
        ("k2", "V7_k2_example", "2+15", ["0.583", "0.653", "0.885"], "1.00", ["0.28", "0.24", "0.94"]),
        ("k3", "V8_k3_example", "2+6+15", ["0.437", "0.525", "0.773"], "1.12", ["0.38", "0.43", "0.78"])):
    e_ = one(c)
    chk(stem + " 类成功率", list(e_["rate"].values()), rate)
    st = list(csv.DictReader(io.open(os.path.join(_med, stem + "_steps.csv"), encoding="utf-8-sig")))
    sel = [r for r in st if 6 <= float(r["time_s"]) <= 20]
    cm = float(st[0]["cmd_speed_mps"])
    sp = OrderedDict((n, sum(float(r["v_along_cmd_%s_mps" % t]) for r in sel) / len(sel)) for n, t in (("plain", "phc"), ("sym", "msym"), ("leg", "lsc")))
    chk(stem + " 指令", "%.2f" % cm, cmd_)
    det = _picks[stem]["tried"][0]
    chk(stem + " 首选回合", (det["env"], det["ok"]), (_picks[stem]["env"], True))
    ref = OrderedDict((n, det["detail"][t]["mean_along_6_20s"]) for n, t in (("plain", "phc"), ("sym", "msym"), ("leg", "lsc")))
    chk(stem + " 速度与逐步数据一致", all(abs(ref[n] - sp[n]) < 0.002 for n in ref), True)
    sp = ref
    chk(stem + " 平均速度", ["%.2f" % v for v in sp.values()], v3_)
    chk(stem + " 结局", [v >= cm / 2 for v in sp.values()] + [r["terminated_lsc"] for r in st if r["terminated_lsc"] != "0"], [False, False, True])
    e_["cmd"], e_["speed"] = cmd_, OrderedDict(zip(sp, v3_))
    D["examples"][key] = e_
gw = [r for r in pc_ if r["k"] == "4" and sum(int(x) >= 12 for x in r["类"].replace("_", "+").split("+")) >= 2]
D["k4_wheel2"] = OrderedDict([("n", len(gw))] + [(n, s3(sum(float(r[z]) for r in gw) / len(gw))) for n, z in (("leg", "共享"), ("sym", "对称"), ("plain", "整机"))])
chk("至少 2 个轮电机", list(D["k4_wheel2"].values()), [39, "0.263", "0.125", "0.059"])
# 训练效率：对称网络达到共享网络第 5000 / 10000 次水平所需的迭代次数，相邻读点线性插值
IT = [5000, 10000, 14500, 19000, 23499]
ZN = {"leg": "四腿共用", "sym": "普通加对称", "plain": "普通网络"}
CS = {"leg": ("2", "3", "4"), "sym": ("1", "3", "4"), "plain": None}
def curve(net, k, common):
    out_ = []
    for it_ in IT:
        v = [float(r[k]) for r in t03 if r["网络"] == ZN[net] and r["读点"] == str(it_) and r["种子"].isdigit() and (not common or CS[net] is None or r["种子"] in CS[net])]
        out_.append(sum(v) / len(v))
    return out_
def reach(cv, y):
    for i in range(1, len(IT)):
        if cv[i - 1] < y <= cv[i]:
            return IT[i - 1] + (y - cv[i - 1]) / (cv[i] - cv[i - 1]) * (IT[i] - IT[i - 1])
    return None
eff = OrderedDict(_source=REL + "/T03_long_values.csv；同批训练 = 五个读点都有数据的种子（共享 2、3、4，对称 1、3、4）")
for nm, common in (("common", True), ("all", False)):
    eff[nm] = OrderedDict()
    for k in ("k1", "k2", "k3", "k4"):
        L_, S_, P_ = [curve(n, k, common) for n in ("leg", "sym", "plain")]
        assert max(P_) < L_[0]
        e = OrderedDict(level=s3(L_[0]))
        for t, i in ((5000, 0), (10000, 1)):
            x = reach(S_, L_[i])
            e["at%d" % t] = None if x is None else [int(round(x / 100.0)) * 100, "%.1f" % (x / t)]      # 估计值，取到百位
        eff[nm][k] = e
# 训练间范围：共享网络每个种子第 5000 次的值，与对称网络每个五点齐全的种子两两求达到所需迭代
rng = OrderedDict()
for k in ("k1", "k2", "k3", "k4"):
    lv = [float(r[k]) for r in t03 if r["网络"] == ZN["leg"] and r["读点"] == "5000" and r["种子"].isdigit()]
    xs = []
    for sd_ in CS["sym"]:
        cv = [float([r for r in t03 if r["网络"] == ZN["sym"] and r["读点"] == str(it_) and r["种子"] == sd_][0][k]) for it_ in IT]
        for y in lv:
            xs.append(1.0 * 5000 if y <= cv[0] else reach(cv, y))
    ok_ = [x / 5000 for x in xs if x is not None]
    rng[k] = OrderedDict(n=len(xs), miss=len(xs) - len(ok_), lo="%.1f" % min(ok_), hi="%.1f" % max(ok_))
eff["pair_range"] = rng
print("效率 两两范围", json.dumps(rng))
chk("效率 两两范围 k2、k3", [(rng[k]["n"], rng[k]["miss"], rng[k]["lo"], rng[k]["hi"]) for k in ("k2", "k3")], [(12, 0, "2.3", "4.7"), (12, 0, "2.7", "4.5")])
chk("效率 两两 k1 未达到数", (rng["k1"]["n"], rng["k1"]["miss"]), (12, 2))
D["efficiency"] = eff
chk("效率 同批", [eff["common"][k]["at5000"] for k in ("k1", "k2", "k3", "k4")], [[18100, "3.6"], [17000, "3.4"], [17300, "3.5"], [19300, "3.9"]])
chk("效率 全部", [eff["all"][k]["at5000"] for k in ("k1", "k2", "k3", "k4")], [[18800, "3.8"], [18100, "3.6"], [18400, "3.7"], [20000, "4.0"]])
chk("效率 第 10000 次水平 同批", [eff["common"][k]["at10000"][0] for k in ("k1", "k2", "k3", "k4")], [22600, 23400, 22500, 23500])
# ---- 第 3.9 版：三项补充分析（由读数表、逐类整数计数重算，再与 favourable_analysis/night_2026-12-24/out 核对）
NOUT = os.path.join(ROOT, "05_experiments", "final_results", "favourable_analysis", "night_2026-12-24", "out")
ntxt = lambda n: io.open(os.path.join(NOUT, n), encoding="utf-8").read()
n12, n4t, n3t, n5t = ntxt("n1_n2.txt"), ntxt("n4.txt"), ntxt("n3.txt"), ntxt("n5.txt")
# (1) 失效 1 个电机：髋（类 0、2，即左前髋、左后髋）与其余 6 类
rate1 = OrderedDict((n, OrderedDict((c, v[n + "_ok"] / float(v[n + "_n"])) for c, v in CC.items() if v["k"] == 1)) for n in ("leg", "sym", "plain"))
hip = OrderedDict((n, (rate1[n]["0"] + rate1[n]["2"]) / 2) for n in rate1)
rest = OrderedDict((n, [v for c, v in rate1[n].items() if c not in ("0", "2")]) for n in rate1)
h_ = re.search(r"^10000 髋 ([\d.]+) ([\d.]+) ([\d.]+) ", n4t, re.M).groups()
chk("髋电机两类均值与 n4 一致", all(abs(a - float(b)) < 1e-4 for a, b in zip(hip.values(), h_)), True)
D["hip"] = OrderedDict([("rate", OrderedDict((n, s3(v + 1e-9)) for n, v in hip.items())), ("rest_min", min(rest["leg"] + rest["sym"]))])
chk("髋电机两类均值", list(D["hip"]["rate"].values()), ["0.886", "0.736", "0.712"])
chk("其余 6 类共享与对称均不低于 0.94", (len(rest["leg"]), D["hip"]["rest_min"] >= 0.94), (6, True))
# (2) 共享网络第 10000 次，对称网络第 19000、23499 次（各自全部有效训练，不插值）
t03v = lambda net, it_, k: [float(r[k]) for r in t03 if r["网络"] == ZN[net] and r["读点"] == str(it_) and r["种子"].isdigit()]
D["early"] = OrderedDict()
for i in (1, 2, 3, 4):
    k = "k%d" % i
    a, b, c = t03v("leg", 10000, k), t03v("sym", 19000, k), t03v("sym", 23499, k)
    av = lambda v: sum(v) / len(v)
    D["early"][k] = OrderedDict(leg10000=s3(av(a)), sym19000=s3(av(b)), sym23499=s3(av(c)), d19000=sd(av(a) - av(b)), d23499=sd(av(a) - av(c)),
                                pairs19000="%d/%d" % (sum(x > y for x in a for y in b), len(a) * len(b)))
    sec = n12.split("共享@10000 对 对称@%s" % 23499)[1]
    g = re.search(r"  k %d ([\d.]+) vs ([\d.]+)" % i, sec).groups()
    chk("n1_n2 第 23499 次 " + k, abs(av(a) - float(g[0])) < 1e-4 and abs(av(c) - float(g[1])) < 1e-4, True)
    g = re.search(r"  k %d ([\d.]+) vs ([\d.]+) 差 \S+ 配对 (\S+)；" % i, n12.split("共享@10000 对 对称@19000")[1]).groups()
    chk("n1_n2 第 19000 次 " + k, (abs(av(b) - float(g[1])) < 1e-4, g[2]), (True, D["early"][k]["pairs19000"]))
    chk("第 10000 次与对称第 23499 次相差不超过 0.008 " + k, abs(av(a) - av(c)) <= 0.008, True)
chk("第 10000 次减对称第 19000 次", [(D["early"][k]["d19000"], D["early"][k]["pairs19000"]) for k in ("k2", "k3", "k4")], [("+0.034", "12/12"), ("+0.039", "12/12"), ("+0.033", "12/12")])
# (3) 只写进备注的几个数
g = re.search(r"^合计 357 共享全高 (\d+) 对称全高 (\d+)", n12, re.M).groups()
D["separated"] = [int(x) for x in g]; chk("四次训练全部更高的类数", D["separated"], [108, 1])
both = [(int(a), int(b)) for a, b in re.findall(r"两仿真器都是共享高 (\d+) 都是对称高 (\d+)", n3t)]
D["both_sims"] = [sum(x[0] for x in both), sum(x[1] for x in both)]; chk("两个仿真器逐类方向一致", (len(both), D["both_sims"]), (4, [258, 35]))
D["travel"] = OrderedDict()
for i in (3, 4):
    g = re.search(r"^距离 surv0 10000 k %d \{'共享': ([\d.]+), '对称': ([\d.]+), '整机': ([\d.]+)\}" % i, n4t, re.M).groups()
    D["travel"]["k%d" % i] = ["%.2f" % float(x) for x in g]
chk("平均行程", list(D["travel"].values()), [["5.44", "4.45", "3.29"], ["2.60", "1.73", "1.15"]])
nk2 = [c["leg_n"] // 4 for c in CC.values() if c["k"] == 2]
D["k2_episodes"] = [nk2.count(100), nk2.count(1500), nk2.count(4100)]; chk("失效 2 个各类回合数", (len(nk2), D["k2_episodes"]), (49, [44, 3, 2]))
D["n_checks"] = N_CHECK[0]
json.dump(D, io.open(JS, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("v3.9 断言核对通过：%d 项" % N_CHECK[0], "| 消融均值", json.dumps(abl["nets"]["fix"]["mean"]), "| 测试集类数", tot[3])
