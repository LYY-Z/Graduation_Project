# -*- coding: utf-8 -*-
# 12-08 P7: GRU classifier (last 50 steps of [raw policy obs, previous action] -> 16 x P(dead)), DAgger rounds for the closed loop.
# Same data handling as ca_xi2.py (window ends at t >= 49, labels dead only from onset on, normalisation mu/sd of xi_clf_H16_d3).
# Usage (in results/xi): XG_TRAIN=run1,run2,... XG_OUT=xi_gru_g0.pt [XG_ITERS=20000] python ca_xg.py
# Held-out check: 20 % of robots (seed 0 permutation over the concatenated runs), exact 16-dim match 0.2 / 0.5 s after onset.
import os
import numpy as np
import torch
import torch.nn as nn

np.random.seed(0); torch.manual_seed(0)
dev = "cuda:0"; D = "."
RUNS = os.environ["XG_TRAIN"].split(","); OUT = os.environ["XG_OUT"]; ITERS = int(os.environ.get("XG_ITERS", "20000")); H = 50
O, A, AL, HL, SRC = [], [], [], [], []
for nm in RUNS:
    z = np.load(os.path.join(D, nm + ".npz"))
    a = z["act"]; ap = np.concatenate([np.zeros_like(a[:, :1]), a[:, :-1]], 1)
    O.append(z["obs"].astype(np.float16)); A.append(ap.astype(np.float16)); AL.append(z["alive"]); HL.append(z["health"]); SRC += [nm] * len(a)
    PRE = int(z["pre"])
X = torch.tensor(np.concatenate([np.concatenate(O), np.concatenate(A)], -1)).to(dev); del O, A
AL = torch.tensor(np.concatenate(AL)).to(dev); HL = torch.tensor(np.concatenate(HL)).float().to(dev); SRC = np.array(SRC)
R, T, F = X.shape
perm = torch.tensor(np.random.permutation(R), device=dev)
ntr = int(0.8 * R); tr_r, te_r = perm[:ntr], perm[ntr:]
ck = torch.load(os.path.join(D, "xi_clf_H16_d3.pt"), map_location=dev, weights_only=False)
mu, sd = ck["mu"].to(dev).float(), ck["sd"].to(dev).float()
dead = HL == 0; wl = torch.tensor([s.endswith("_leg") for s in SRC], device=dev); nd = dead.sum(-1)


def lab(r, t):
    return dead[r] & (t >= PRE)[:, None]


def win(r, t):
    idx = t[:, None] - H + 1 + torch.arange(H, device=dev)[None]
    return (X[r[:, None], idx].float() - mu) / sd


tt = torch.arange(H - 1, T, device=dev)
r2 = tr_r[:, None].expand(-1, len(tt)).reshape(-1); t2 = tt[None].expand(len(tr_r), -1).reshape(-1)
ok = AL[r2, t2]; pr, pt = r2[ok], t2[ok]


class GRU(nn.Module):
    def __init__(s, F):
        super().__init__(); s.g = nn.GRU(F, 256, batch_first=True); s.h = nn.Linear(256, 16)

    def forward(s, x):
        return s.h(s.g(x)[0][:, -1])


net = GRU(F).to(dev); opt = torch.optim.Adam(net.parameters(), lr=1e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, ITERS)
bce = nn.BCEWithLogitsLoss()
for i in range(ITERS):
    j = torch.randint(0, len(pr), (2048,), device=dev); r, t = pr[j], pt[j]
    loss = bce(net(win(r, t)), lab(r, t).float())
    opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    if i % 5000 == 0:
        print(f"it {i} loss {loss.item():.4f}", flush=True)
net.eval()
torch.save({"net": net.state_dict(), "mu": mu, "sd": sd, "H": H, "F": F, "kind": "gru", "train": RUNS}, OUT)
GR = {"1 dead": (nd == 1) & ~wl, "2 dead": (nd == 2) & ~wl, "3 dead": (nd == 3) & ~wl, "4 dead": (nd == 4) & ~wl, "whole leg": wl}
cells = []
with torch.no_grad():
    for g, m in GR.items():
        rr = te_r[m[te_r]]; c = []
        for dt in (10, 25):
            t = torch.full((len(rr),), PRE + dt, device=dev); ok = AL[rr, t]; ra, ta = rr[ok], t[ok]
            if len(ra) == 0:
                c.append(float("nan")); continue
            p = torch.cat([torch.sigmoid(net(win(ra[k:k + 8192], ta[k:k + 8192]))) for k in range(0, len(ra), 8192)])
            c.append(((p > 0.5) == lab(ra, ta)).all(-1).float().mean().item())
        cells.append(f"{c[0]:.2f} / {c[1]:.2f}")
    rr = te_r[(nd == 0)[te_r]]; fa = []
    for t0 in range(H - 1, T, 25):
        t = torch.full((len(rr),), t0, device=dev); ok = AL[rr, t]
        fa.append((torch.sigmoid(net(win(rr[ok], t[ok]))) > 0.5).any(-1).float().mean().item())
print(f"| {OUT} ({len(RUNS)} runs, {R} robots) | " + " | ".join(cells) + f" | {np.mean(fa):.3f} |")
