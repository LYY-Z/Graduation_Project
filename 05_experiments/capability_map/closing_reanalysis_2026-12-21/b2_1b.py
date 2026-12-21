"""B2-1 补充核对：指令分布、重复指令、steps=0 回合、速度短缺、指令重采样、评测环境变量。"""
import sys, json, glob; sys.path.insert(0, ".")
from lib import *
out = {}
d = load("R18LSC10000")
c = np.round(np.stack([d["cmdx"], d["cmdy"]], 1), 4)
out["n_robots"] = int(len(c)); out["n_unique_cmd"] = int(len(np.unique(c, axis=0)))
out["n_low_lt0.2"] = int((d["cmdn"] < 0.2).sum()); out["frac_low"] = float((d["cmdn"] < 0.2).mean())
out["n_exact_zero_cmd"] = int((d["cmdn"] == 0).sum()); out["n_steps0"] = int((d["steps"] == 0).sum()); out["exact_zero_are_steps0"] = bool(((d["cmdn"] == 0) == (d["steps"] == 0)).all())
out["max_abs_vx_vy"] = [float(np.abs(d["cmdx"]).max()), float(np.abs(d["cmdy"]).max())]
out["low_by_k"] = {}
for k in range(5):
    s = (d["k"] == k) & (d["cmdn"] < 0.2)
    out["low_by_k"][klabel(k)] = {"robots": int(s.sum()), "unique_cmds": int(len(np.unique(c[s], axis=0))), "classes_covered": int(len(np.unique(d["cls"][s]))), "classes_total": int(len(np.unique(d["cls"][d["k"] == k])))}
# 无故障/k2/k4 存活者沿指令方向速度短缺 (cm - al)
sf = {}
ok = d["up"] & (d["cm"] >= 0.05)
for lo, hi in [(0.05, 0.2), (0.2, 0.5), (0.5, 1.0), (1.0, 2.0)]:
    for k in (0, 2, 4):
        s = ok & (d["k"] == k) & (d["cmdn"] >= lo) & (d["cmdn"] < hi)
        sh = d["cm"][s] - d["al"][s]
        sf[f"k{k}|{lo}-{hi}"] = {"n": int(s.sum()), "shortfall_median": float(np.median(sh)), "shortfall_p90": float(np.percentile(sh, 90)), "ratio_median": float(np.median(d["al"][s] / d["cm"][s]))}
out["shortfall_LSC_seed1_10000"] = sf
# 所有 9 个模型：指令是否重采样、环境变量是否含 W_CMD*
chk = {}
for net, seed, ro in [("LSC", 1, 10000), ("LSC", 2, 10000), ("MSYM", 1, 10000), ("MSYM", 2, 10000), ("PHC", 1, 9999), ("PHC", 2, 9999), ("LSC", 2, 23499), ("MSYML", 1, 23499), ("PHCL", 1, 23499)]:
    key = KEYS[(net, seed)][ro]; nchg = 0; cmdenv = []
    for b in BL:
        z = np.load(f"{RD}/G1W_{key}_{b}.npz"); nchg += int(z["dep_p0_cmdchg_n"].sum())
        j = json.load(open(f"{RD}/G1W_{key}_{b}.json")); cmdenv += [k for k in j["cmap_env"] if k.startswith("W_CMD") or k in ("W_RANDSCEN", "W_TLIM")]
    chk[key] = {"total_cmd_changes_over_9_blocks": nchg, "W_CMD*_env_vars": sorted(set(cmdenv))}
out["resample_and_env_check"] = chk
json.dump(out, open("out/b2_1b.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "shortfall_LSC_seed1_10000"}, ensure_ascii=False)[:1800])
for k, v in sf.items(): print(k, {a: round(b, 3) for a, b in v.items()})
