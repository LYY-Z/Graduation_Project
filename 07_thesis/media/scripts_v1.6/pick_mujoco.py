"""按 mujoco/SELECTION_RULE.md“追加”一节选回合，在正式评测所在的机器上、评测代码目录内运行（只读正式结果）。
用法：python pick_mujoco.py <评测代码目录> <V7|V6> <输出 pick.json>；随后用 record_episode.py 重跑并核对逐位一致。"""
import json, os, sys
from collections import Counter
import numpy as np

CODE, tag, out = sys.argv[1:4]; sys.path.insert(0, CODE)
from run_eval import parse_classes                                # noqa: E402
from sim import scenario                                          # noqa: E402

CLS, MOD = {"V7": (29, dict(phc=2, msym=2, lsc=3)), "V6": (318, dict(phc=2, msym=4, lsc=4))}[tag]
dead = parse_classes(os.path.join(CODE, "dev_classes.txt"))[CLS]; assert dead == {"V7": (2, 15), "V6": (4, 12, 14, 15)}[tag]
oc, rate = {}, {}
for n, s in MOD.items():
    z = np.load(os.path.join(CODE, "results", "formal", f"{n}_s{s}_dev.npz")); k = z["env_id"] // 100000 == CLS
    assert np.array_equal(z["env_id"][k], CLS * 100000 + np.arange(100))
    ok, up = z["success"][k], z["upright_nocontact"][k]
    oc[n] = np.where(ok, "ok", np.where(up, "slow", "fall")); rate[n] = round(float(ok.mean()), 4)
cmd = np.array([scenario(1, CLS * 100000 + i, True)["cmd"] for i in range(100)])
full = z["cmd"][z["env_id"] // 100000 == CLS]
assert np.all((np.abs(np.linalg.norm(cmd, axis=1) - full) < 1e-6) | (oc["lsc"] == "fall"))   # 指令与正式结果一致
vx, nm = cmd[:, 0] >= 0.5, np.linalg.norm(cmd, axis=1) >= 0.5
L = oc["lsc"] == "ok"; A = L & (oc["phc"] == "slow") & (oc["msym"] == "slow"); B = L & ((oc["phc"] != "ok") | (oc["msym"] != "ok"))
for lv, c in enumerate((vx & A, nm & A, vx & B, nm & B), 1):
    i = np.nonzero(c)[0]
    if len(i):
        break
else:
    sys.exit("各级均无候选，该段不做")
r = int(i[0])
P = dict(class_index=CLS, dead=list(dead), robot=r, env_id=CLS * 100000 + r, rule_level=lv, candidates=len(i), models=MOD, cmd=[float(x) for x in cmd[r]],
         outcome={n: str(oc[n][r]) for n in MOD}, class_success=rate, n_vx=int(vx.sum()),
         counts_vx=dict(Counter("/".join(str(oc[n][j]) for n in MOD) for j in np.nonzero(vx)[0]).most_common()))
json.dump(P, open(out, "w", encoding="utf-8"), indent=1); print(json.dumps(P))
