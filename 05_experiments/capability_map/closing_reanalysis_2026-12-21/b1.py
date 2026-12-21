"""B1：存活 / 行驶拆分 + 速度线敏感性。输出 out/b1_*.json 与 tables。"""
import sys, json; sys.path.insert(0, ".")
from lib import *
os.makedirs("out", exist_ok=True)
THR = [0.3, 0.4, 0.5, 0.6, 0.7]
res = {}   # (net,seed,readout) -> dict
avail = {}
for (net, seed), rp in KEYS.items():
    for ro, key in rp.items():
        if not exists(key):
            avail[(net, seed, ro)] = False; continue
        avail[(net, seed, ro)] = True
        d = load(key)
        r = {"key": key, "n": int(len(d["up"]))}
        r["S"], r["ncls"] = class_mean(d, d["up"])
        r["surv_only"], _ = class_mean(d, d["surv"])           # 只看是否被终止（机身触地）
        for t in THR:
            r[f"D{t}"], _ = class_mean(d, drv(d, thr=t))
        for ex in (0.1, 0.2, 0.3):
            r[f"Dex{ex}"], _ = class_mean(d, drv(d, 0.5, ex))
        # 存活者中的速度比中位数（al/cm，限 cm>=0.2 的存活者），按 k 汇总（机器人级，非类均值）
        sp = {}
        ok = d["up"] & (d["cm"] >= 0.2)
        for k in range(5):
            s = ok & (d["k"] == k)
            sp[klabel(k)] = float(np.median(d["al"][s] / d["cm"][s])) if s.any() else None
        r["ratio_med"] = sp
        res[f"{net}|{seed}|{ro}"] = r
json.dump(res, open("out/b1_all.json", "w"), ensure_ascii=False, indent=1)
print("missing:", [k for k, v in avail.items() if not v])
print(len(res), "readouts computed")
