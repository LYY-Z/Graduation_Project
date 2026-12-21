"""复现检查：按主指标口径重算三种网络种子 1、2 在 10000 轮（普通网络 9999）的 none/k1–k4，与 ch5 表 5-1 对照。"""
import sys; sys.path.insert(0, ".")
from lib import *
tab = {("PHC",1):[.968,.863,.611,.284,.105],("PHC",2):[.972,.865,.627,.314,.116],("MSYM",1):[.979,.902,.739,.443,.181],("MSYM",2):[.983,.897,.732,.394,.149],("LSC",1):[.974,.945,.839,.540,.256],("LSC",2):[.949,.918,.798,.523,.246]}
rd = {"LSC":10000,"MSYM":10000,"PHC":9999}
NM = {"LSC": "四腿共用", "MSYM": "对称普通", "PHC": "普通"}
allok = True; rows = []
for (n, s), ref in tab.items():
    d = load(KEYS[(n, s)][rd[n]]); m, nc = class_mean(d, drv(d)); row = [m[k] for k in KS]
    ok = all(round(a, 3) == b for a, b in zip(row, ref)); allok &= ok
    rows.append(f"| {NM[n]} | {s} | G1W_{KEYS[(n,s)][rd[n]]} | " + " | ".join(f"{a:.4f}（{b:.3f}）" for a, b in zip(row, ref)) + f" | {'逐位一致' if ok else '不一致'} |")
hdr = "| 网络 | 种子 | 数据文件前缀 | 无故障 本次（表5-1） | k=1 | k=2 | k=3 | k=4 | 结论 |\n|---|---|---|---|---|---|---|---|---|\n"
open("out/tbl_repro.md", "w", encoding="utf8").write(hdr + "\n".join(rows) + "\n")
print("ALL 30 MATCH" if allok else "MISMATCH")
