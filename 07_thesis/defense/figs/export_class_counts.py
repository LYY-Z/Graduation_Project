# -*- coding: utf-8 -*-
"""从逐回合评测文件统计每类失效组合的行驶成功回合数（整数），写 figs/class_counts_10000.csv，供 read_readout.py 作精确比较。
逐回合文件较大、不在仓库中；只有读数更新时才需要重跑本脚本。"""
import csv, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "05_experiments", "final_results", "favourable_analysis"))
import numpy as np
from fa_lib import NETS, decode, load, manifest
EN = {"LSC": "leg", "MSYM": "sym", "PHC": "plain"}
tot = {}
for n in NETS:
    for seed, key in sorted(manifest()[(n, 10000)].items()):
        d = load(key)
        u, inv = np.unique(d["code"], return_inverse=True)
        for c, s, e in zip(u, np.bincount(inv, weights=d["D"].astype(int)), np.bincount(inv)):
            r = tot.setdefault(decode(int(c)), {})
            r[EN[n] + "_ok"] = r.get(EN[n] + "_ok", 0) + int(round(s))
            r[EN[n] + "_n"] = r.get(EN[n] + "_n", 0) + int(e)
F = ["class", "k"] + [a + b for a in ("leg", "sym", "plain") for b in ("_ok", "_n")]
with io.open(os.path.join(HERE, "class_counts_10000.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, F, lineterminator="\n"); w.writeheader()
    for c in sorted(tot, key=lambda c: (len(c), c)):
        if c: w.writerow(dict(tot[c], **{"class": "+".join(map(str, c)), "k": len(c)}))
print("classes", len(tot) - 1)
