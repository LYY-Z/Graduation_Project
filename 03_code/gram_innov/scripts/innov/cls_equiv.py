"""7.21: observation-level equivalence test. Can a small MLP separate 'all motors x0.62' from '+9 kg' (and controls)
from a 16-step proprioceptive history? Same classifier/protocol as train_cls.py (identifiability check, 99%).
Split by env id (env % 5 == 0 held out). Usage: python cls_equiv.py <npz dir> <out json>"""
import json, sys
import numpy as np, torch, torch.nn as nn
D, OUT = sys.argv[1:3]
torch.manual_seed(0); np.random.seed(0)
dev = "cuda" if torch.cuda.is_available() else "cpu"
TASKS = {"allweak062_vs_mass9": ["allweak062", "mass9"], "allweak05_vs_mass9": ["allweak05", "mass9"],
         "id_vs_allweak062": ["id", "allweak062"], "id_vs_mass9": ["id", "mass9"]}
res = {}
for name, scs in TASKS.items():
    Xs, Ys, Es = [], [], []
    for lab, sc in enumerate(scs):
        z = np.load(f"{D}/{sc}.npz"); h = z["hist"]
        Xs.append(h.reshape(len(h), -1)); Ys.append(np.full(len(h), lab)); Es.append(z["env"])
    X = np.concatenate(Xs).astype(np.float32); Y = np.concatenate(Ys); E = np.concatenate(Es)
    te = (E % 5) == 0; mu, sd = X[~te].mean(0), X[~te].std(0) + 1e-6
    Xt = torch.tensor((X - mu) / sd, device=dev); Yt = torch.tensor(Y, device=dev)
    net = nn.Sequential(nn.Linear(X.shape[1], 256), nn.ELU(), nn.Linear(256, 256), nn.ELU(), nn.Linear(256, 2)).to(dev)
    opt = torch.optim.Adam(net.parameters(), 1e-3); tri = np.where(~te)[0]
    for ep in range(30):
        np.random.shuffle(tri)
        for i in range(0, len(tri), 2048):
            b = torch.tensor(tri[i:i + 2048], device=dev)
            loss = nn.functional.cross_entropy(net(Xt[b]), Yt[b]); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        acc = (net(Xt[torch.tensor(np.where(te)[0], device=dev)]).argmax(1) == Yt[torch.tensor(np.where(te)[0], device=dev)]).float().mean().item()
    res[name] = {"heldout_acc": acc, "n": int(len(X))}; print(name, round(acc, 4), flush=True)
json.dump(res, open(OUT, "w"), indent=1)
