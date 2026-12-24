"""只读：把开发集主评测（Isaac Lab）和 MuJoCo 正式评测的逐回合文件整理成数组。口径与 readout/ro_lib.py 的 robot_metrics 相同。
行驶成功 D = 存活 S 且（窗内平均指令 < 0.2 或 沿指令方向平均速度 >= 0.5 倍平均指令）。类均值 = 该类全部回合的平均；分层值 = 类均值再等权平均。"""
import csv, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
EXP = os.path.dirname(os.path.dirname(HERE))
RO = os.path.join(EXP, "final_results", "readout_2026-12-23d")
DIRS = [os.path.join(EXP, "capability_map", "g35_seed3_2026-12-21", "server_snapshot", "results", "ca"),
        os.path.join(EXP, "capability_map", "p34_results_2026-12-18", "large_not_in_git", "r18_evals_and_logs", "results", "ca")]
MJ = os.path.join(EXP, "sim2sim_mujoco_2026-12-22", "results", "formal")
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
NETS = ("LSC", "MSYM", "PHC")
CN = {"LSC": "共享", "MSYM": "对称", "PHC": "整机"}
TYPE, LEG = ("髋", "大腿", "小腿", "轮"), ("左前", "右前", "左后", "右后")


def name(c):
    return "、".join(LEG[a % 4] + TYPE[a // 4] for a in c)


def cid(c):
    return "+".join(map(str, c)) if c else "none"


def manifest():
    """{(臂, 读点): {种子: 键}}，只取有效（ok）的训练"""
    m = {}
    for r in csv.DictReader(open(os.path.join(RO, "T00_manifest.csv"), encoding="utf-8-sig")):
        if r["状态"] == "ok" and r["臂"] in NETS:
            m.setdefault((r["臂"], int(r["读点"])), {})[int(r["种子"])] = r["键"]
    return m


_cache = {}


def load(key):
    if key in _cache:
        return _cache[key]
    o = {k: [] for k in ("fm", "S", "cm", "al", "vx", "vy", "blk", "idx")}
    for b, bl in enumerate(BL):
        p = next(q for q in (os.path.join(d, f"G1W_{key}_{bl}.npz") for d in DIRS) if os.path.exists(q))
        z = np.load(p)
        S = (z["dep_surv"] > 0.5) & (z["dep_up998"] > 0.5) & (z["dep_tb_tevalfall"] < 0)
        L = float(z["p0_w0_ab"][1] - z["p0_w0_ab"][0])
        for k, v in dict(fm=z["fmask"].astype(bool), S=S, cm=z["dep_p0_w0_cmd"] / L, al=z["dep_p0_w0_along"] / L, vx=z["dep_cmd_orig"][:, 0],
                         vy=z["dep_cmd_orig"][:, 1], blk=np.full(len(S), b), idx=np.arange(len(S))).items():
            o[k].append(v)
    d = {k: np.concatenate(v) for k, v in o.items()}
    d["D"] = d["S"] & ((d["cm"] < 0.2) | (d["al"] >= 0.5 * d["cm"]))
    d["code"] = (d["fm"] * (1 << np.arange(16))).sum(1)
    d["k"] = d["fm"].sum(1)
    _cache[key] = d
    return d


def decode(code):
    return tuple(i for i in range(16) if code >> i & 1)


def class_means(d, f="D"):
    u, inv = np.unique(d["code"], return_inverse=True)
    v = np.bincount(inv, weights=d[f].astype(float)) / np.bincount(inv)
    return {decode(int(c)): float(x) for c, x in zip(u, v)}


def table(rp, f="D"):
    """classes(list), {网络: (种子数 x 类数)}"""
    m = manifest(); out, cls = {}, None
    for n in NETS:
        rows = [class_means(load(k), f) for s, k in sorted(m[(n, rp)].items())]
        cls = cls or sorted(rows[0], key=lambda c: (len(c), c))
        assert all(set(r) == set(cls) for r in rows)
        out[n] = np.array([[r[c] for c in cls] for r in rows])
    return cls, out


def mujoco(stage="dev"):
    out, cls = {}, None
    for n, seeds in (("LSC", (1, 2, 3, 4)), ("MSYM", (1, 2, 3, 4)), ("PHC", (1, 2, 4))):
        rows = []
        for s in seeds:
            r = json.load(open(os.path.join(MJ, f"{n.lower()}_s{s}_{stage}.json"), encoding="utf-8"))
            rows.append({tuple(sorted(c["dead"])): c["success"] for c in r["classes"]})
        cls = cls or sorted(rows[0], key=lambda c: (len(c), c))
        out[n] = np.array([[r[c] for c in cls] for r in rows])
    return cls, out
