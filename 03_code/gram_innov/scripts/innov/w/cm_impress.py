"""Evaluation design v2 axes (12-07): G1 combined commands, G1b transitions, G2 standing / long horizon, G3 per-configuration
motor-off chains, G4 disturbance x command, G5 disturbance removal. Usage: python cm_impress.py <results/cmap> <out_dir>
Writes <out_dir>/v2_axes.md. Run by cm_daemon.sh after each summary."""
import json
import os
import sys

import numpy as np

RD, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cm_gen import axes, chains, CHAIN_KIND  # noqa: E402

S, _ = axes()
FAM = [("K1", ["M1", "M1s2", "M1s3"]), ("M0", ["M0", "M0s2", "M0s3"]), ("M2s1", ["M2s1"]),
       ("K2平地", ["RLf1", "RLf2"]), ("K2粗糙", ["RLr1", "RLr2"])]
NAMES = ["FL_hip", "FR_hip", "RL_hip", "RR_hip", "FL_thigh", "FR_thigh", "RL_thigh", "RR_thigh", "FL_calf", "FR_calf", "RL_calf",
         "RR_calf", "FL_wheel", "FR_wheel", "RL_wheel", "RR_wheel"]


def J(m, suite, tag):
    f = f"{RD}/{m}/{suite}/{tag}.json"
    try:
        return json.load(open(f))["modes"]
    except Exception:
        return None


def agg(mem, suite, tag, key, mode="gram"):
    v = []
    for m in mem:
        md = J(m, suite, tag)
        if md is None or mode not in md:
            continue
        x = md[mode]
        if key == "surv":
            v.append(x["survival_rate"])
        elif key == "ret":
            v.append(x["norm_return_mean"])
        elif "extra" in x and key in x["extra"]:
            v.append(x["extra"][key])
    return v


def c(v, fmt="{:.2f}"):
    return "—" if not v else (fmt.format(np.mean(v)) + ("" if len(v) == 1 else f"（{len(v)}）"))


L = ["# 评估设计 v2 新轴的结果（自动生成，cm_impress.py）", "",
     "格子默认 = 部署模式，已有种子的平均，括号 = 种子数（无括号 = 1 个种子）。K2 = robot_lab 策略；M2s1 = 学生手动试的'fault'模型（GRAM + 单电机故障训练）。", ""]
fams = [(n, mem) for n, mem in FAM if any(os.path.isdir(f"{RD}/{m}/G1_cmd_combo") or os.path.isdir(f"{RD}/{m}/G3_motor_chain") for m in mem)]

# ---- G1 / G1b / G4 / G5: compact tables
for suite, title, keys in (("G1_cmd_combo", "G1 组合指令（边走边转、斜着走）", ["surv", "ret", "ex", "ey", "ez", "roll_rate_rms", "pitch_rate_rms", "power_surv"]),
                           ("G1b_cmd_transition", "G1b 指令切换与遥控式随机指令", ["surv", "ret", "ex", "ez", "act_rate", "sat_frac"]),
                           ("G4_dist_x_cmd", "G4 扰动 × 指令", ["surv", "ret"]),
                           ("G5_removal", "G5 扰动撤除后能否回到正常", ["surv", "ret", "jdev"])):
    if suite not in S or not any(os.path.isdir(f"{RD}/{m}/{suite}") for _, mem in fams for m in mem):
        continue
    L += [f"## {title}", "", "列：" + "、".join(keys) + "（ex/ey/ez = 各分量平均绝对跟踪误差，m/s、m/s、rad/s；roll/pitch_rate_rms = 横滚 / 俯仰角速度均方根 rad/s；"
          "power_surv = 存活个体平均机械功率 W；act_rate = 相邻两步动作差；sat_frac = 腿关节力矩饱和步的比例；jdev = 腿关节离默认姿态的平均偏差 rad）", ""]
    L.append("| 条件 | " + " | ".join(f"{n} {k}" for n, _ in fams for k in keys[:3]) + " |")
    L.append("|---|" + "---|" * (3 * len(fams)))
    for tag, *_ in S[suite]:
        L.append(f"| {tag} | " + " | ".join(c(agg(mem, suite, tag, k)) for _, mem in fams for k in keys[:3]) + " |")
    if len(keys) > 3:
        L += ["", "其余指标：", "", "| 条件 | " + " | ".join(f"{n} {k}" for n, _ in fams for k in keys[3:]) + " |", "|---|" + "---|" * (len(keys[3:]) * len(fams))]
        for tag, *_ in S[suite]:
            L.append(f"| {tag} | " + " | ".join(c(agg(mem, suite, tag, k), "{:.3f}") for _, mem in fams for k in keys[3:]) + " |")
    if suite in ("G1_cmd_combo", "G4_dist_x_cmd", "G5_removal"):
        L += ["", "K1 的 zero / 教师（存活）：", "", "| 条件 | gram | zero | 教师 |", "|---|---|---|---|"]
        for tag, *_ in S[suite]:
            L.append(f"| {tag} | " + " | ".join(c(agg(["M1", "M1s2", "M1s3"], suite, tag, "surv", md)) for md in ("gram", "zero", "full")) + " |")
    L.append("")

# ---- G2 standing time series
if any(os.path.isdir(f"{RD}/{m}/G2_standing") for _, mem in fams for m in mem):
    L += ["## G2 长时间站立 / 停车后", "", "每 5 秒一个快照（只算存活个体）：位移 m / 偏航漂移 rad / 腿关节离默认姿态 rad / 机身高度 m / 四轮平均累计转角 rad（轮子蠕动；从开始计时时刻起，绝对值）/ 当时的平均轮速 / 部署模式下历史估计的隐变量与开始时刻相比的漂移和门控 α（12-07 起的任务才有后三项）。腿变形（姿态偏差）和轮子滚动（轮速、位移）分开看。", ""]
    for tag, *_ in S["G2_standing"]:
        L += [f"**{tag}**", "", "| 模型 | 存活 | 位移 m | 偏航漂移 rad | 姿态偏差 rad | 高度 m | 轮子累计转角 rad | 轮速 rad/s | 隐变量漂移 ‖z−z0‖ | α |", "|---|---|---|---|---|---|---|---|---|---|"]
        for n, mem in fams:
            for m in mem:
                md = J(m, "G2_standing", tag)
                if md is None:
                    continue
                for mode in ("gram", "zero", "full"):
                    if mode not in md or "tseries" not in md[mode]:
                        continue
                    ts = md[mode]["tseries"]
                    pick = lambda k: " → ".join(f"{x:.2f}" for x in ts[k][::max(1, len(ts[k]) // 6)])
                    L.append(f"| {m} {mode} | {md[mode]['survival_rate']:.2f} | {pick('disp')} | {pick('yaw')} | {pick('jdev')} | {pick('h')} | {pick('wcreep') if 'wcreep' in ts else '—'} | {pick('wvel') if 'wvel' in ts else '—'} | {pick('zdrift') if 'zdrift' in ts and mode == 'gram' else '—'} | {pick('alpha') if 'alpha' in ts and mode == 'gram' else '—'} |")
        L.append("")

# ---- G3 chains
if any(os.path.isdir(f"{RD}/{m}/G3_motor_chain") for _, mem in fams for m in mem):
    C = chains()
    L += ["## G3 关电机个数：逐个配置（64 条嵌套链，配置 k = 该链前 k 个电机，第 5 秒同时关掉；每个配置 32 只）", ""]
    for n, mem in fams:
        for m in mem:
            P = np.full((64, 9), np.nan)
            for k in range(1, 9):
                f = f"{RD}/{m}/G3_motor_chain/chain_k{k}.npz"
                if not os.path.isfile(f):
                    continue
                z = np.load(f)
                if "fgrp" not in z or "gram_surv" not in z:
                    continue
                g = z["fgrp"]; s = z["gram_surv"]
                for ci in range(64):
                    P[ci, k] = s[g == ci].mean()
            if np.all(np.isnan(P)):
                continue
            L += [f"### {m}（部署）", "", "| k | 平均 | 各配置的最小 / 25 % / 中位 / 75 % / 最大 | random | legs_only | wheels_first | leg_by_leg | mirror_pairs |",
                  "|---|---|---|---|---|---|---|---|"]
            kinds = np.array(CHAIN_KIND)
            for k in range(1, 9):
                col = P[:, k]
                if np.all(np.isnan(col)):
                    continue
                q = np.nanpercentile(col, [0, 25, 50, 75, 100])
                L.append(f"| {k} | {np.nanmean(col):.2f} | " + " / ".join(f"{x:.2f}" for x in q) + " | "
                         + " | ".join(f"{np.nanmean(col[kinds == kk]):.2f}" for kk in ("random", "legs_only", "wheels_first", "leg_by_leg", "mirror_pairs")) + " |")
            # non-monotone steps: config k+1 (superset) survives better than config k by >= 0.25 (32 robots each: SE ~0.09)
            nm = []
            for ci in range(64):
                for k in range(1, 8):
                    a, b = P[ci, k], P[ci, k + 1]
                    if not np.isnan(a) and not np.isnan(b) and b - a >= 0.25:
                        nm.append((b - a, ci, k, a, b))
            nm.sort(reverse=True)
            L += ["", f"关得更多反而更好（同一条链，k+1 比 k 高 ≥ 0.25；每格 32 只，噪声约 ±0.09）：{len(nm)} 处。前 10："]
            for dlt, ci, k, a, b in nm[:10]:
                L.append(f"- 链 {ci}（{CHAIN_KIND[ci]}）：k={k} {a:.2f}（关 {', '.join(NAMES[x] for x in C[ci][:k])}）→ k={k + 1} {b:.2f}（再关 {NAMES[C[ci][k]]}）")
            # symmetry check at k = 2, 4: mirror-pair chains vs random
            L.append("")
open(f"{OUT}/v2_axes.md", "w").write("\n".join(L) + "\n")
print("wrote", f"{OUT}/v2_axes.md")
