"""B2-1 低指令异常。真实指令速度（cmd_orig 的范数，回合内恒定）vs 窗口均值（p0_w0_cmd / 699，会随摔倒变小）。"""
import sys, json; sys.path.insert(0, ".")
from lib import *
BINS = [0, 0.2, 0.5, 1.0, 2.0]; BL_ = ["<0.2", "0.2–0.5", "0.5–1.0", ">1.0"]
MODELS = [("LSC", 1, 10000), ("LSC", 2, 10000), ("MSYM", 1, 10000), ("MSYM", 2, 10000), ("PHC", 1, 9999), ("PHC", 2, 9999)]
LONG = [("LSC", 2, 23499), ("MSYML", 1, 23499), ("PHCL", 1, 23499)]
out = {}

def weights(d):
    u, inv, cnt = np.unique(d["cls"], return_inverse=True, return_counts=True)
    return 1.0 / cnt[inv]

def rate(x, w, s):
    return float((x[s] * w[s]).sum() / w[s].sum()) if s.any() else float("nan")

def wlegs(fm):
    """失效电机所在腿的个数（电机序号 j 的腿 = j%4）"""
    legs = np.zeros((len(fm), 4), bool)
    for j in range(16):
        legs[:, j % 4] |= fm[:, j]
    return legs.sum(1)

for net, seed, ro in MODELS + LONG:
    key = KEYS[(net, seed)][ro]
    d = load(key); w = weights(d); D = drv(d)
    cmdbin = {"真实指令": d["cmdn"], "窗口均值(旧口径)": d["cm"]}
    r = {"key": key}
    # 1) 机理核对：cm * 699 = cmdn * (窗口内存活步数)
    n_w = np.load(f"{RD}/G1W_{key}_main0.npz")["dep_p0_w0_n"]   # 仅核对用的第 1 块
    z0 = np.load(f"{RD}/G1W_{key}_main0.npz")
    cmdn0 = np.linalg.norm(z0["dep_cmd_orig"][:, :2], axis=1)
    m = z0["dep_p0_w0_n"] > 0
    r["check_cm_eq_cmdn_times_n_over_L"] = float(np.abs(z0["dep_p0_w0_cmd"][m] - cmdn0[m] * z0["dep_p0_w0_n"][m]).max())
    r["frac_up_have_full_window"] = float((np.load(f"{RD}/G1W_{key}_main0.npz")["dep_p0_w0_n"][((z0["dep_surv"] > .5) & (z0["dep_up998"] > .5) & (z0["dep_tb_tevalfall"] < 0))] == 699).mean())
    # 2) 分档表：每个 k、每档 的 n、S、仅被终止、D、接触（髋/大腿/头触地但未终止）比例
    tab = {}
    contact_only = d["surv"] & d["up998"] & (d["tev"] >= 0)   # 没被终止，但髋/大腿/头触过地
    for mname, v in cmdbin.items():
        for k in range(5):
            for bi in range(4):
                s = (d["k"] == k) & (v >= BINS[bi]) & (v < BINS[bi + 1])
                tab[f"{mname}|k{k}|{BL_[bi]}"] = {"n": int(s.sum()), "S": rate(d["up"].astype(float), w, s), "surv": rate(d["surv"].astype(float), w, s),
                    "up998": rate(d["up998"].astype(float), w, s),
                    "contact_only": rate(contact_only.astype(float), w, s), "D": rate(D.astype(float), w, s)}
    r["tab"] = tab
    # 3) 窗口均值 <0.2 档里：真实指令 >=0.2 的回合占比、其中不满足存活的比例
    for k in (2, 3, 4):
        s = (d["k"] == k) & (d["cm"] < 0.2)
        r[f"cmlow_k{k}"] = {"n": int(s.sum()), "frac_true_cmd_ge_0.2": float((d["cmdn"][s] >= 0.2).mean()),
                            "S_among_true_ge_0.2": float(d["up"][s & (d["cmdn"] >= 0.2)].mean()) if (s & (d["cmdn"] >= 0.2)).any() else None,
                            "S_among_true_lt_0.2": float(d["up"][s & (d["cmdn"] < 0.2)].mean()),
                            "steps_median": float(np.median(d["steps"][s]))}
    # 4) 控制变量：偏航指令幅度（cmdwz 的平均，回合内取存活步均值）、跨腿数、是否含轮；真实指令 低(<0.2) vs 高(>=0.5)
    ywz = np.abs(d["cmdwz"]); q = np.quantile(ywz[d["k"] >= 2], [1 / 3, 2 / 3])
    nl = wlegs(d["fm"]); wheel = d["fm"][:, 12:].any(1)
    strata = {"偏航指令小": ywz < q[0], "偏航指令中": (ywz >= q[0]) & (ywz < q[1]), "偏航指令大": ywz >= q[1],
              "跨1腿": nl == 1, "跨2腿": nl == 2, "跨3腿": nl == 3, "跨4腿": nl == 4, "含轮": wheel, "不含轮": ~wheel}
    st = {}
    for k in (2, 3, 4):
        for nm, mk in strata.items():
            s0 = (d["k"] == k) & mk
            lo = s0 & (d["cmdn"] < 0.2); hi = s0 & (d["cmdn"] >= 0.5)
            if lo.sum() >= 20:
                st[f"k{k}|{nm}"] = {"n_lo": int(lo.sum()), "S_lo": rate(d["up"].astype(float), w, lo), "n_hi": int(hi.sum()), "S_hi": rate(d["up"].astype(float), w, hi)}
    r["strata"] = st
    r["wz_quantiles"] = q.tolist()
    # 5) 低指令中的指令构成：|vx|,|vy| 与 wz 的关系（真实指令<0.2 时偏航指令平均幅度 vs 全体）
    r["wz_abs_mean_low"] = float(ywz[(d["cmdn"] < 0.2)].mean()); r["wz_abs_mean_all"] = float(ywz.mean())
    r["n_exact_zero"] = int((d["cmdn"] == 0).sum()); r["n_lt_0.01"] = int((d["cmdn"] < 0.01).sum()); r["n_total"] = int(len(d["cmdn"]))
    # 6) 精确：真实指令 <0.2 与 >=0.5 的 S 差 及二项标准误（机器人级，类等权）
    diff = {}
    for k in (1, 2, 3, 4):
        lo = (d["k"] == k) & (d["cmdn"] < 0.2); hi = (d["k"] == k) & (d["cmdn"] >= 0.5)
        pl, ph = rate(d["up"].astype(float), w, lo), rate(d["up"].astype(float), w, hi)
        se = np.sqrt(pl * (1 - pl) / lo.sum() + ph * (1 - ph) / hi.sum())
        # 窗口均值口径
        lo2 = (d["k"] == k) & (d["cm"] < 0.2); hi2 = (d["k"] == k) & (d["cm"] >= 0.5)
        pl2, ph2 = rate(d["up"].astype(float), w, lo2), rate(d["up"].astype(float), w, hi2)
        diff[f"k{k}"] = {"S_lo_true": pl, "S_hi_true": ph, "diff_true": pl - ph, "se": float(se), "n_lo_true": int(lo.sum()),
                         "S_lo_cm": pl2, "S_hi_cm": ph2, "diff_cm": pl2 - ph2, "n_lo_cm": int(lo2.sum())}
    r["diff"] = diff
    out[f"{net}|{seed}|{ro}"] = r
    print(net, seed, ro, "ok", r["check_cm_eq_cmdn_times_n_over_L"], r["frac_up_have_full_window"])
json.dump(out, open("out/b2_1.json", "w"), ensure_ascii=False, indent=1)
