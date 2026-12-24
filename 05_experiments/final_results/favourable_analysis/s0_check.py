"""核对：由逐回合文件重算的分层均值与读数表 T03 / 报告 json 一致；三种网络逐机器人配对；机器人编号与录像清单一致。"""
from fa_lib import *
m = manifest(); bad = 0; n = 0
ref = {r["数据键"]: r for r in csv.DictReader(open(os.path.join(RO, "T03_long_values.csv"), encoding="utf-8-sig"))}
for (net, rp), ss in m.items():
    cls, T = table(rp)
    for i, (s, key) in enumerate(sorted(ss.items())):
        for k in range(5):
            v = T[net][i][[len(c) == k for c in cls]].mean(); t = float(ref[key]["none" if k == 0 else f"k{k}"]); n += 1
            if abs(v - t) > 2e-6: bad += 1; print("DIFF", key, k, v, t)
print("cells", n, "bad", bad, "classes", {k: sum(len(c) == k for c in cls) for k in range(5)})
base = load(m[("LSC", 10000)][1])
for net in NETS:
    for s, key in m[(net, 10000)].items():
        d = load(key); print(net, s, key, "same fmask", bool((d["code"] == base["code"]).all()), "max cmd diff", float(np.abs(d["vx"] - base["vx"]).max()), "n", len(d["S"]))
sel = np.nonzero((base["code"] == 1 + 256 + 1024) & (np.abs(base["vx"] - 0.58) < .01) & (np.abs(base["vy"] + 0.84) < .01))[0]
print("0+8+10 cmd(0.58,-0.84): block, idx", [(BL[base["blk"][i]], int(base["idx"][i])) for i in sel], "class rows", int((base["code"] == 1281).sum()))
c, M = mujoco(); print("mujoco", {n: [round(float(M[n][:, [len(x) == k for x in c]].mean()), 4) for k in (1, 2, 3, 4)] for n in NETS})
