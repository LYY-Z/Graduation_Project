"""U1: compare dumps of the live tree and the copy tree bitwise. usage: ut_cmp.py <dir> <treeA> <treeB>"""
import sys
import torch

d, A, B = sys.argv[1:4]
bad = 0
for net in ("plain", "msym", "lsc"):
    a = torch.load(f"{d}/{A}_{net}.pt"); b = torch.load(f"{d}/{B}_{net}.pt")
    res = []
    res.append(("state_dict keys+shapes", list(a["sd0"]) == list(b["sd0"]) and all(a["sd0"][k].shape == b["sd0"][k].shape for k in a["sd0"])))
    res.append(("parameter count", a["n_params"] == b["n_params"] and a["n_actor"] == b["n_actor"]))
    res.append(("initial weights bitwise", all(torch.equal(a["sd0"][k], b["sd0"][k]) for k in a["sd0"])))
    for k in ("mean0", "std0", "ent0", "lp0", "val0", "inf0"):
        res.append((f"forward {k} bitwise", torch.equal(a[k], b[k])))
    res.append(("30 PPO-style steps: per-step losses bitwise", torch.equal(a["losses"], b["losses"])))
    res.append(("30 steps: per-step grad norms bitwise", torch.equal(a["gnorms"], b["gnorms"])))
    res.append(("weights after 30 steps bitwise", all(torch.equal(a["sd30"][k], b["sd30"][k]) for k in a["sd30"])))
    for n, ok in res:
        print(("PASS " if ok else "FAIL ") + f"U1[{net}] {A} vs {B}: {n}")
        bad += (not ok)
    print(f"INFO U1[{net}] params total {a['n_params']} actor {a['n_actor']}; loss[0] {a['losses'][0].item():.9g} loss[29] {a['losses'][29].item():.9g}")
print("U1 RESULT:", "ALL PASS" if not bad else f"{bad} FAIL")
sys.exit(1 if bad else 0)
