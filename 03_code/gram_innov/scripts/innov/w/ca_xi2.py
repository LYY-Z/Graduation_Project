"""12-08 step 6.6: offline identification variants on the DAgger round-3 data set (same 12 runs, same robot split as xi_clf_H16_d3).
(i)  coarse targets: which legs contain a dead actuator (4 bits) + how many dead (0..4, whole leg = 4) - MLP H=16
(ii) same 16-dim target: GRU over the last 50 steps, and MLP with H=50
(iii) confusions for 2 dead (round-3 classifier xi_clf_H16_d3.pt, held-out robots of the closed-loop runs, 0.5 s after onset)
(iv) detection (any actuator flagged) vs full identification speed, round-3 classifier on held-out closed-loop robots;
     false detections per robot without fault (rising edges of "any flagged" over the logged window, scaled to 20 s)
Usage: (cd results/xi && python ca_xi2.py .)"""
import os
import sys

import numpy as np
import torch
import torch.nn as nn

D = sys.argv[1]; dev = "cuda"
torch.manual_seed(0); np.random.seed(0)
ITERS = int(os.environ.get("XI2_ITERS", "6000"))
RUNS = [f"XI_PP{t}_{r}" for t in ("f", "d1", "d2", "d3") for r in ("mix21", "mix22", "leg")]
O, A, AL, HL, SRC = [], [], [], [], []
for nm in RUNS:
    z = np.load(os.path.join(D, nm + ".npz"))
    a = z["act"]; ap = np.concatenate([np.zeros_like(a[:, :1]), a[:, :-1]], 1)
    O.append(z["obs"]); A.append(ap); AL.append(z["alive"]); HL.append(z["health"]); SRC += [nm] * len(a)
    PRE = int(z["pre"])
X = torch.tensor(np.concatenate([np.concatenate(O), np.concatenate(A)], -1)).to(dev); del O, A
AL = torch.tensor(np.concatenate(AL)).to(dev); HL = torch.tensor(np.concatenate(HL)).float().to(dev); SRC = np.array(SRC)
R, T, F = X.shape
perm = torch.tensor(np.random.permutation(R), device=dev)            # identical to ca_xi.py (seed 0, same run order)
ntr = int(0.8 * R); tr_r, te_r = perm[:ntr], perm[ntr:]
ck = torch.load(os.path.join(D, "xi_clf_H16_d3.pt"), map_location=dev, weights_only=False)
mu, sd = ck["mu"].to(dev), ck["sd"].to(dev)
LEG = torch.tensor([i % 4 for i in range(16)], device=dev)
dead = HL == 0
wl = torch.tensor([s.endswith("_leg") for s in SRC], device=dev)
nd = dead.sum(-1)
T0 = 49


def lab_dead(r, t):
    return dead[r] & (t >= PRE)[:, None]


def win(r, t, H):
    idx = t[:, None] - H + 1 + torch.arange(H, device=dev)[None]
    return (X[r[:, None], idx].float() - mu) / sd


def pool(rr):
    tt = torch.arange(T0, T, device=dev)
    r2 = rr[:, None].expand(-1, len(tt)).reshape(-1); t2 = tt[None].expand(len(rr), -1).reshape(-1)
    ok = AL[r2, t2]
    return r2[ok], t2[ok]


pr, pt = pool(tr_r)


class GRU(nn.Module):
    def __init__(s, out):
        super().__init__(); s.g = nn.GRU(F, 256, batch_first=True); s.h = nn.Linear(256, out)

    def forward(s, x):
        return s.h(s.g(x)[0][:, -1])


def mlp(H, out):
    return nn.Sequential(nn.Linear(H * F, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(), nn.Linear(256, out)).to(dev)


def train(net, H, target, flat=True):
    opt = torch.optim.Adam(net.parameters(), lr=1e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, ITERS)
    for i in range(ITERS):
        j = torch.randint(0, len(pr), (2048,), device=dev); r, t = pr[j], pt[j]
        w = win(r, t, H); x = w.reshape(len(r), -1) if flat else w
        loss = target(net(x), r, t)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    net.eval(); return net


@torch.no_grad()
def pred(net, rr, t, H, flat=True):
    out = []
    for k in range(0, len(rr), 8192):
        w = win(rr[k:k + 8192], t[k:k + 8192], H)
        out.append(net(w.reshape(len(w), -1) if flat else w))
    return torch.cat(out)


GR = {"no fault": (nd == 0), "1 dead": (nd == 1) & ~wl, "2 dead": (nd == 2) & ~wl, "3 dead": (nd == 3) & ~wl, "4 dead": (nd == 4) & ~wl, "whole leg": wl}
bce = nn.BCEWithLogitsLoss(); ce = nn.CrossEntropyLoss()
P = print
P("# EXP-I offline variants on the DAgger round-3 data (12 runs, 49152 robots; held-out robots = same 20 % as xi_clf_H16_d3)\n")

# ---------------- (i) coarse targets
def tgt_i(o, r, t):
    d_ = lab_dead(r, t); legs = torch.zeros((len(r), 4), device=dev).index_add_(1, LEG, d_.float()).clamp(max=1)
    cnt = d_.sum(-1).clamp(max=4)
    return bce(o[:, :4], legs) + ce(o[:, 4:], cnt)


net_i = train(mlp(16, 9), 16, tgt_i)
P("## (i) coarse targets (MLP, last 16 steps): legs-with-a-dead-actuator exact / count exact, vs 16-actuator exact (round-3 classifier)\n")
P("| group | legs 0.2 s | legs 0.5 s | count 0.2 s | count 0.5 s | 16-dim 0.2 s | 16-dim 0.5 s | n |"); P("|---|---|---|---|---|---|---|---|")
net3 = mlp(16, 16); net3.load_state_dict(ck["net"]); net3.eval()
for g, m in GR.items():
    rr = te_r[m[te_r]]
    cells = []
    for kind in ("legs", "count", "full"):
        for dt in (10, 25):
            t = torch.full((len(rr),), PRE + dt, device=dev); ok = AL[rr, t]
            r2, t2 = rr[ok], t[ok]; d_ = lab_dead(r2, t2)
            if kind == "full":
                v = ((torch.sigmoid(pred(net3, r2, t2, 16)) > 0.5) == d_).all(-1)
            else:
                o = pred(net_i, r2, t2, 16)
                if kind == "legs":
                    legs = torch.zeros((len(r2), 4), device=dev).index_add_(1, LEG, d_.float()).clamp(max=1)
                    v = ((torch.sigmoid(o[:, :4]) > 0.5) == (legs > 0)).all(-1)
                else:
                    v = o[:, 4:].argmax(-1) == d_.sum(-1).clamp(max=4)
            cells.append(v.float().mean().item())
    P(f"| {g} | " + " | ".join(f"{c:.2f}" for c in cells) + f" | {len(rr)} |")

# ---------------- (ii) GRU / H=50 MLP, 16-dim target
def tgt16(o, r, t):
    return bce(o, lab_dead(r, t).float())


nets = {"MLP H=16 (round-3 classifier, reference)": (net3, 16, True), "MLP H=50": (train(mlp(50, 16), 50, tgt16), 50, True),
        "GRU over last 50 steps": (train(GRU(16).to(dev), 50, tgt16, flat=False), 50, False)}
P("\n## (ii) 16-dim target, exact match of the whole vector at 0.2 / 0.5 s; false alarm = any flag on fault-free robots (all logged steps)\n")
P("| classifier | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | false alarm |"); P("|---|---|---|---|---|---|---|")
for nm, (net, H, fl) in nets.items():
    cells = []
    for g in ("1 dead", "2 dead", "3 dead", "4 dead", "whole leg"):
        rr = te_r[GR[g][te_r]]; c2 = []
        for dt in (10, 25):
            t = torch.full((len(rr),), PRE + dt, device=dev); ok = AL[rr, t]; r2, t2 = rr[ok], t[ok]
            c2.append(((torch.sigmoid(pred(net, r2, t2, H, fl)) > 0.5) == lab_dead(r2, t2)).all(-1).float().mean().item())
        cells.append(f"{c2[0]:.2f} / {c2[1]:.2f}")
    h0 = te_r[GR["no fault"][te_r]][:300]; tt = torch.arange(T0, T, 5, device=dev)
    r3 = h0[:, None].expand(-1, len(tt)).reshape(-1); t3 = tt[None].expand(len(h0), -1).reshape(-1); ok = AL[r3, t3]
    fa = (torch.sigmoid(pred(net, r3[ok], t3[ok], H, fl)) > 0.5).any(-1).float().mean().item()
    P(f"| {nm} | " + " | ".join(cells) + f" | {fa:.3f} |")

# ---------------- (iii) confusions, 2 dead, closed-loop held-out robots, 0.5 s
NAME = [f"{l}_{k}" for k in ("hip", "thigh", "calf", "wheel") for l in ("FL", "FR", "RL", "RR")]
cl = torch.tensor([s.startswith("XI_PPd") for s in SRC], device=dev)
rr = te_r[(GR["2 dead"] & cl)[te_r]]
t = torch.full((len(rr),), PRE + 25, device=dev); ok = AL[rr, t]; rr, t = rr[ok], t[ok]
p_ = (torch.sigmoid(pred(net3, rr, t, 16)) > 0.5).cpu().numpy(); d_ = lab_dead(rr, t).cpu().numpy()
from collections import Counter

C = Counter(); kinds = Counter(); nwrong = 0
for i in range(len(rr)):
    if (p_[i] == d_[i]).all():
        continue
    nwrong += 1
    tr = tuple(np.nonzero(d_[i])[0]); pd = tuple(np.nonzero(p_[i])[0])
    C[(tr, pd)] += 1
    miss = [a for a in tr if a not in pd]; extra = [a for a in pd if a not in tr]
    if not extra:
        k = "missed one or both, nothing extra"
    elif not miss:
        k = "both found + extra flag(s)"
    else:
        same_leg = all(any(e % 4 == m % 4 for m in miss) for e in extra)
        mirror = all(any(e // 4 == m // 4 and e % 4 != m % 4 for m in miss) for e in extra)
        k = "swapped within the same leg" if same_leg else ("swapped to the same joint type on another leg" if mirror else "swapped elsewhere")
    kinds[k] += 1
P(f"\n## (iii) 2 dead, held-out closed-loop robots, 0.5 s after onset: {len(rr)} robots, {nwrong} not exactly right\n")
P("| error type | share of wrong |"); P("|---|---|")
for k, v in kinds.most_common():
    P(f"| {k} | {v / max(nwrong, 1):.2f} |")
P("\n| true dead pair | predicted dead | count |"); P("|---|---|---|")
for (tr, pd), v in C.most_common(10):
    P(f"| {' + '.join(NAME[a] for a in tr)} | {' + '.join(NAME[a] for a in pd) if pd else '(none)'} | {v} |")

# ---------------- (iv) detection vs identification speed, closed-loop held-out robots
P("\n## (iv) detection (any actuator flagged) vs full identification, round-3 classifier, held-out closed-loop robots\n")
P("| group | detected by 0.06 / 0.1 / 0.2 / 0.5 s | fully right by 0.06 / 0.1 / 0.2 / 0.5 s | n |"); P("|---|---|---|---|")
for g in ("1 dead", "2 dead", "3 dead", "4 dead", "whole leg"):
    rr = te_r[(GR[g] & cl)[te_r]]
    det, full = [], []
    first_d = torch.full((len(rr),), 10 ** 6, device=dev); first_f = torch.full((len(rr),), 10 ** 6, device=dev)
    for dt in range(0, 26):
        t = torch.full((len(rr),), PRE + dt, device=dev)
        pp = torch.sigmoid(pred(net3, rr, t, 16)) > 0.5
        first_d = torch.where((first_d > 10 ** 5) & pp.any(-1), torch.full_like(first_d, dt), first_d)
        first_f = torch.where((first_f > 10 ** 5) & (pp == lab_dead(rr, t)).all(-1), torch.full_like(first_f, dt), first_f)
    cells = [f"{(first_d <= k).float().mean().item():.2f}" for k in (3, 5, 10, 25)]
    cells2 = [f"{(first_f <= k).float().mean().item():.2f}" for k in (3, 5, 10, 25)]
    P(f"| {g} | {' / '.join(cells)} | {' / '.join(cells2)} | {len(rr)} |")
h0 = te_r[(GR["no fault"] & cl)[te_r]]
tt = torch.arange(16, T, device=dev); fl = []
for k in range(0, len(h0), 64):
    hh = h0[k:k + 64]; r3 = hh[:, None].expand(-1, len(tt)).reshape(-1); t3 = tt[None].expand(len(hh), -1).reshape(-1)
    pp = (torch.sigmoid(pred(net3, r3, t3, 16)) > 0.5).any(-1).reshape(len(hh), len(tt)) & AL[hh][:, 16:]
    fl.append(pp)
fl = torch.cat(fl).float()
edges = (fl[:, 1:] > fl[:, :-1]).sum(-1) + fl[:, 0]
win_s = (T - 16) * 0.02
P(f"\nfault-free closed-loop robots (n {len(h0)}): false detections (rising edges of 'any flagged') per robot per 20 s {edges.float().mean().item() * 20 / win_s:.2f};"
  f" robots with at least one false detection in the {win_s:.1f} s window {(edges > 0).float().mean().item():.3f}; flagged step fraction {fl.mean().item():.4f}")
