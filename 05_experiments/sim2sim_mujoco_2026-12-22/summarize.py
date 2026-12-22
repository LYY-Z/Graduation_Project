"""Markdown tables of RESULTS_sim2sim.CN.md from results/analysis/report.json and the per-run files.
usage: python summarize.py"""
import glob
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = dict(lsc="共享网络", msym="对称网络", phc="整机网络")
ORDER = ("lsc", "msym", "phc")
with open(os.path.join(HERE, "results", "analysis", "report.json"), encoding="utf-8") as f:
    R = json.load(f)
T = {(r["k"], r["net"]): r for r in R["table"]}
KS = ("无失效", "$k=1$", "$k=2$", "$k=3$", "$k=4$")
print("### 分层均值\n\n| 网络 | 仿真器 | " + " | ".join(KS) + " |\n|---" * 1 + "|---" * 6 + "|")
for n in ORDER:
    for who, lab in (("isaac", "Isaac Lab"), ("mujoco", "MuJoCo")):
        print(f"| {NAME[n]} | {lab} | " + " | ".join("%.3f" % T[(k, n)][who] for k in range(5)) + " |")
    print(f"| {NAME[n]} | 差（MuJoCo − Isaac） | " + " | ".join("%+.3f" % T[(k, n)]["diff"] for k in range(5)) + " |")
print("\n### 各种子（k=2 / k=3）\n\n| 网络 | 种子 | 无失效 MuJoCo | Isaac k=2 / k=3 | MuJoCo k=2 / k=3 |\n|---|---|---|---|---|")
for n in ORDER:
    for s in T[(2, n)]["mujoco_seeds"]:
        g = lambda k, w: T[(k, n)][w][s]
        print(f"| {NAME[n]} | {s} | {g(0, 'mujoco_seeds'):.3f} | {g(2, 'isaac_seeds'):.3f} / {g(3, 'isaac_seeds'):.3f} | "
              f"{g(2, 'mujoco_seeds'):.3f} / {g(3, 'mujoco_seeds'):.3f} |")
print("\n### 判定行\n\n| 条件 | k | 差 b（共享 − 对称） | 界 h | 16 个配对差 最小 / 最大 | 类别 |\n|---|---|---|---|---|---|")
for lab, pk, v in (("Isaac Lab（H1）", R["isaac"]["per_k"], R["isaac"]["verdict"]),
                   ("MuJoCo 主设置", R["mujoco"]["per_k"], R["mujoco"]["verdict"]),
                   ("MuJoCo 动摩擦", R["dynamic_friction_arm"]["per_k"], R["dynamic_friction_arm"]["verdict"]),
                   ("MuJoCo 只用种子 1、2（4 个配对，描述）", R["seeds_1_2_only"]["per_k"], R["seeds_1_2_only"]["verdict"])):
    for k in ("2", "3"):
        x = pk[k]
        assert x["control"] == "msym"
        print(f"| {lab} | {k} | {x['delta']:+.3f} | {x['bound']:.3f} | {x['pair_min']:+.3f} / {x['pair_max']:+.3f} | {v} |")
print("\n### 另两对均值差（只描述）\n\n| 对 | 仿真器 | $k=2$ | $k=3$ |\n|---|---|---|---|")
for a, b in (("lsc", "phc"), ("msym", "phc")):
    for who, lab in (("isaac", "Isaac Lab"), ("mujoco", "MuJoCo")):
        print(f"| {NAME[a]} − {NAME[b]} | {lab} | " + " | ".join("%+.3f" % (T[(k, a)][who] - T[(k, b)][who]) for k in (2, 3)) + " |")
tot = dict(n=0, diverged=0, warn=0)
for f in glob.glob(os.path.join(HERE, "results", "formal", "*.json")):
    a = json.load(open(f, encoding="utf-8"))["all"]
    tot["n"] += a["n"]; tot["diverged"] += a["diverged"]; tot["warn"] += sum(a["warnings"])
print("\n回合总数 %(n)d，发散 %(diverged)d，MuJoCo 仿真状态告警计数 %(warn)d" % tot)
