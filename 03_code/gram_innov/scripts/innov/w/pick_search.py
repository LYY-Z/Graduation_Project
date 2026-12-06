"""Pick concrete G6 random scenarios for videos (12-07). Usage: python pick_search.py <results/cmap> <scen_out> <table_out>
Picks from K1 s1 (M1) G6 npz: categories found by cm_search.py (failure clusters, interactions, gram-vs-zero pairs).
Writes a w_play scenario file (one line per pick) and a markdown table with the scenario and its eval outcome.
w_play differences (stated in the table): constant force in heading frame (eval: body frame, same when upright);
push = force for 0.2 s (N = dv * 19.5 kg / 0.2 s, axis-aligned to the larger component); a fall resets in w_play."""
import glob
import sys

import numpy as np

RD, SCEN, TAB = sys.argv[1:4]
NAMES = ["FL_hip", "FR_hip", "RL_hip", "RR_hip", "FL_thigh", "FR_thigh", "RL_thigh", "RR_thigh", "FL_calf", "FR_calf", "RL_calf",
         "RR_calf", "FL_wheel", "FR_wheel", "RL_wheel", "RR_wheel"]
rows = []
for f in sorted(glob.glob(f"{RD}/M1/G6_random_search/rs*.npz")):
    z = np.load(f)
    n = len(z["rs_cmd"])
    for i in range(n):
        rows.append(dict(job=f.split("/")[-1][:-4], i=i, cmd=z["rs_cmd"][i], F=z["rs_force"][i], fon=int(z["rs_force_on"][i]),
                         P=z["rs_push"][i], pt=int(z["rs_push_t"][i]), dead=np.nonzero(z["fmask"][i])[0].tolist(),
                         m=float(z["rs_mass_add"][i]), mu=float(z["rs_mu_static"][i]) / 0.8,
                         g=float(z["gram_surv"][i]), zr=float(z["zero_surv"][i]), fu=float(z["full_surv"][i]),
                         tf=int(z["gram_tfall"][i]) if "gram_tfall" in z else -1))
print("scenarios", len(rows))
fN = lambda r: float(np.linalg.norm(r["F"])); pN = lambda r: float(np.linalg.norm(r["P"]))
sp = lambda r: float(np.hypot(r["cmd"][0], r["cmd"][1])); wz = lambda r: abs(float(r["cmd"][2]))
CAT = [
    ("A_gram_falls_zero_ok_lateral", "只有部署摔（z=0 没摔）：侧向恒力", lambda r: r["g"] < .5 <= r["zr"] and abs(r["F"][1]) >= 40 and not r["dead"] and pN(r) == 0, 2),
    ("B_zero_falls_gram_ok_ice", "只有 z=0 摔（部署没摔）：低摩擦", lambda r: r["zr"] < .5 <= r["g"] and r["mu"] < 0.2 and not r["dead"], 2),
    ("C_heavy_on_ice", "交互最强：9–12 kg 负载 × 摩擦 < 0.2", lambda r: r["g"] < .5 and r["m"] >= 9 and r["mu"] < 0.2 and not r["dead"] and fN(r) == 0 and pN(r) == 0, 1),
    ("D_foreforce_plus_dead", "交互：向前 / 向后恒力 ≥ 40 N × 坏 1 个电机", lambda r: r["g"] < .5 and abs(r["F"][0]) >= 40 and len(r["dead"]) == 1 and pN(r) == 0, 1),
    ("E_push_heavy", "交互：冲击 ≥ 2 m/s × 9–12 kg", lambda r: r["g"] < .5 and pN(r) >= 2 and r["m"] >= 9 and not r["dead"] and fN(r) == 0, 1),
    ("F_force60_lowfric", "无坏电机里最常见的失败：≥ 60 N 恒力 × 摩擦 0.2–0.5", lambda r: r["g"] < .5 and fN(r) >= 60 and 0.2 <= r["mu"] < 0.5 and not r["dead"] and pN(r) == 0, 1),
    ("G_fast_turn_nodist", "训练范围外指令、无扰动也摔", lambda r: r["g"] < .5 and sp(r) > 1.0 and wz(r) > 1.0 and not r["dead"] and fN(r) == 0 and pN(r) == 0 and r["m"] < 6 and r["mu"] > 0.5, 1),
]
L = ["| 片段 | 类别 | 指令 vx vy wz | 恒力 N（开始 s） | 冲击 m/s（时刻 s） | 第 5 秒坏的电机 | 加质量 kg | 摩擦倍数 | 评估结果 部署 / z=0 / 教师（1 = 没摔） | 来源 |",
     "|---|---|---|---|---|---|---|---|---|---|"]
S = ["# 12-07 G6 picks (pick_search.py): name | seconds | commands | what"]
rng = np.random.default_rng(7)
for key, desc, cond, k in CAT:
    cands = [r for r in rows if cond(r)]
    if not cands:
        L.append(f"| — | {desc} | 没有符合的场景 | | | | | | | |"); continue
    cands.sort(key=lambda r: (r["m"] if "heavy" in key else 0) + abs(r["F"][1]) * ("lateral" in key) - r["mu"] * ("ice" in key))
    pick = [cands[j] for j in rng.choice(len(cands), size=min(k, len(cands)), replace=False)]
    for j, r in enumerate(pick):
        nm = f"{key}_{j + 1}"
        c = r["cmd"]; ev = [f"0: mass {r['m']:.1f}", f"0: fric {r['mu']:.2f}", f"0: cmd {c[0]:.2f} {c[1]:.2f} {c[2]:.2f}"]
        if fN(r) > 0:
            ev.append(f"{r['fon'] * 0.02:.1f}: force {r['F'][0]:.0f} {r['F'][1]:.0f} 0")
        if pN(r) > 0:
            ax = 0 if abs(r["P"][0]) >= abs(r["P"][1]) else 1
            d = ("x" if ax == 0 else "y") if r["P"][ax] > 0 else ("-x" if ax == 0 else "-y")
            ev.append(f"{r['pt'] * 0.02:.1f}: push {d} {abs(r['P'][ax]) * 19.5 / 0.2:.0f} 0.2")
        if r["dead"]:
            ev.append("5: kill " + " ".join(NAMES[a] for a in r["dead"]))
        ev.sort(key=lambda e: float(e.split(":")[0]))
        S.append(f"{nm} | 20 | {' ; '.join(ev)} | {desc}")
        L.append(f"| {nm} | {desc} | {c[0]:.2f} {c[1]:.2f} {c[2]:.2f} | {fN(r):.0f}（{r['fon'] * 0.02:.1f}） | {pN(r):.1f}（{r['pt'] * 0.02:.1f}） | "
                 f"{' '.join(NAMES[a] for a in r['dead']) or '无'} | {r['m']:.1f} | {r['mu']:.2f} | {r['g']:.0f} / {r['zr']:.0f} / {r['fu']:.0f} | {r['job']} 第 {r['i']} 只 |")
    L.append(f"| | （该类共 {len(cands)} 个场景） | | | | | | | | |")
open(SCEN, "w").write("\n".join(S) + "\n")
open(TAB, "w").write("\n".join(L) + "\n")
print("\n".join(S))
