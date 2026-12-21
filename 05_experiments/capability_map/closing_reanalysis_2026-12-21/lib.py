"""逐回合评测数据读取（只读 npz；仅种子 1、2 及更早数据）。口径照 03_code/gram_innov/scripts/cmap/g29_read.py 的 rob()。
类别按 fmask（16 个电机失效标记）识别；k = 失效电机个数；无失效 = 'none'。"""
import os, glob
import numpy as np

RD = r"D:/LYY/Graduation_Project/05_experiments/capability_map/p34_results_2026-12-18/large_not_in_git/r18_evals_and_logs/results/ca"
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
KS = ("none", "k1", "k2", "k3", "k4")
MOTORS = ["FL_hip", "FR_hip", "RL_hip", "RR_hip", "FL_thigh", "FR_thigh", "RL_thigh", "RR_thigh",
          "FL_calf", "FR_calf", "RL_calf", "RR_calf", "FL_foot", "FR_foot", "RL_foot", "RR_foot"]
NETS = {"LSC": "四腿共用", "MSYM": "对称普通", "PHC": "普通"}
# (网络, 种子) -> {读点: 键}。键名即文件名 G1W_<键>_<块>.npz
KEYS = {
 ("LSC", 1): {1000: "R18LSC1000", 2500: "R18LSC2500", 5000: "R18LSC5000", 10000: "R18LSC10000", 13000: "R18LSC13000", 14499: "R18LSC14499"},
 ("LSC", 2): {5000: "R18LSCS25000", 10000: "R18LSCS210000", 14500: "R18LSCS214500", 19000: "R18LSCS219000", 23499: "R18LSCS223499"},
 ("MSYM", 1): {5000: "R18MSYM5000", 7500: "R18MSYM7500", 10000: "R18MSYM10000"},
 ("MSYM", 2): {5000: "R18MSYMS25000", 7500: "R18MSYMS27500", 10000: "R18MSYMS210000", 14499: "R18MSYMS214499"},
 ("PHC", 1): {5000: "R18PHC5000", 9999: "R18PHC9999"},
 ("PHC", 2): {5000: "R18PHCS25000", 9999: "R18PHCS29999"},
 # 不间断长训练（种子 1，对称普通 / 普通）
 ("MSYML", 1): {5000: "R18MSYML5000", 10000: "R18MSYML10000", 14500: "R18MSYML14500", 19000: "R18MSYML19000", 23499: "R18MSYML23499"},
 ("PHCL", 1): {5000: "R18PHCL5000", 10000: "R18PHCL10000", 14500: "R18PHCL14500", 19000: "R18PHCL19000", 23499: "R18PHCL23499"},
}
FIELDS = ["surv", "up998", "tb_tevalfall", "p0_w0_along", "p0_w0_cmd", "p0_w0_cwz", "cmd_orig", "cmd", "tfall", "fall_link", "steps", "up250", "up500"]


def exists(key):
    return all(os.path.exists(f"{RD}/G1W_{key}_{b}.npz") for b in BL)


def load(key):
    """返回字典，所有回合（9 个块拼接）。"""
    out = {k: [] for k in ["up", "al", "cm", "cwz", "cmdn", "cmdx", "cmdy", "cmdwz", "fm", "tfall", "fall_link", "surv", "up998", "tev", "blk", "steps", "up500", "up250"]}
    for bi, b in enumerate(BL):
        z = np.load(f"{RD}/G1W_{key}_{b}.npz")
        up = (z["dep_surv"] > 0.5) & (z["dep_up998"] > 0.5) & (z["dep_tb_tevalfall"] < 0)
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0])
        co = z["dep_cmd_orig"]
        n = len(up)
        out["up"].append(up); out["al"].append(z["dep_p0_w0_along"] / Lw); out["cm"].append(z["dep_p0_w0_cmd"] / Lw)
        out["cwz"].append(z["dep_p0_w0_cwz"] / Lw)
        out["cmdn"].append(np.linalg.norm(co[:, :2], axis=1)); out["cmdx"].append(co[:, 0]); out["cmdy"].append(co[:, 1]); out["cmdwz"].append(co[:, 2])
        out["fm"].append(z["fmask"]); out["tfall"].append(z["dep_tfall"]); out["fall_link"].append(z["dep_fall_link"])
        out["surv"].append(z["dep_surv"] > 0.5); out["up998"].append(z["dep_up998"] > 0.5); out["tev"].append(z["dep_tb_tevalfall"])
        out["steps"].append(z["dep_steps"]); out["up500"].append(z["dep_up500"] > 0.5); out["up250"].append(z["dep_up250"] > 0.5)
        out["blk"].append(np.full(n, bi))
    d = {k: np.concatenate(v) for k, v in out.items()}
    d["k"] = d["fm"].sum(1)
    d["cls"] = np.array([fm.tobytes() for fm in d["fm"]])  # 类标识（bytes）
    return d


def drv(d, thr=0.5, exempt=0.2):
    """行驶成功：存活 且 (cm<exempt 或 al>=thr*cm)  —— rob() 的口径（thr=0.5, exempt=0.2）"""
    return d["up"] & ((d["cm"] < exempt) | (d["al"] >= thr * d["cm"]))


def klabel(k):
    return "none" if k == 0 else f"k{k}"


def class_mean(d, x):
    """先按类（跨块合并回合）求均值，再对同一 k 的类取算术平均。返回 {none,k1..k4: 值}。"""
    x = x.astype(float)
    cls = d["cls"]
    u, inv = np.unique(cls, return_inverse=True)
    s = np.bincount(inv, weights=x); n = np.bincount(inv)
    cm = s / n
    kk = np.array([int(np.frombuffer(c, dtype=bool).sum()) for c in u])
    return {klabel(k): float(cm[kk == k].mean()) for k in range(5) if (kk == k).any()}, {klabel(k): int((kk == k).sum()) for k in range(5)}
