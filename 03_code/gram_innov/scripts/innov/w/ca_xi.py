"""12-07 EXP-I: can the dead actuators be identified directly from recent proprioception + actions?
Data: results/xi/XI_<policy>_<run>.npz written by ca_eval.py (W_DUMP): obs (R, T, D) raw policy observation, act (R, T, 16) action sent,
alive (R, T), health (R, 16) 1 ok / 0 dead from onset (index `pre` in the window), window = steps [onset - pre, onset + post).
Train: runs mix21, mix22, leg of both policies (M3, M4s1), 80 % of the robots (split by robot). Test: the other 20 %, and the
disturbed runs (scen: random pushes / constant forces / commands outside the training range) of all robots, never seen in training.
Classifier: MLP (512-256, ELU) on the last H steps of [obs, previous action], 16 sigmoid outputs (P(dead)), BCE loss.
Label at time t: health if t >= onset else all ok. Samples: alive robots, t in [onset - 50, onset + post).
Usage: python ca_xi.py results/xi [H list, default 1,4,16,50] > results/xi/ca_xi.md"""
import glob
import os
import sys

import numpy as np
import torch
import torch.nn as nn

D = sys.argv[1]
HS = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,4,16,50").split(",")]
dev = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0); np.random.seed(0)
KIND = ["hip"] * 4 + ["thigh"] * 4 + ["calf"] * 4 + ["wheel"] * 4


def load(names):
    O, A, AL, HL, SRC = [], [], [], [], []
    for nm in names:
        p = os.path.join(D, nm + ".npz")
        if not os.path.exists(p):
            print(f"(missing {nm})"); continue
        z = np.load(p)
        o = z["obs"]; a = z["act"]
        ap = np.concatenate([np.zeros_like(a[:, :1]), a[:, :-1]], 1)        # previous action (the one already sent)
        O.append(o); A.append(ap); AL.append(z["alive"]); HL.append(z["health"]); SRC += [nm] * len(o)
        pre, post = int(z["pre"]), int(z["post"])
    return (torch.tensor(np.concatenate(O)), torch.tensor(np.concatenate(A)), torch.tensor(np.concatenate(AL)),
            torch.tensor(np.concatenate(HL)).float(), np.array(SRC), pre, post)


TR = os.environ.get("XI_TRAIN", "").split(",") if os.environ.get("XI_TRAIN") else [f"XI_{m}_{r}" for m in ("M3", "M4s1") for r in ("mix21", "mix22", "leg")]
TE2 = os.environ.get("XI_TEST2", "XI_M3_scen,XI_M4s1_scen").split(",")
O, A, AL, HL, SRC, PRE, POST = load(TR)
X = torch.cat([O, A], -1).to(dev)                      # (R, T, F) fp16
AL = AL.to(dev); HL = HL.to(dev)
R, T, F = X.shape
perm = torch.tensor(np.random.permutation(R), device=dev)
ntr = int(0.8 * R); tr_r, te_r = perm[:ntr], perm[ntr:]
T0 = PRE - 50                                           # earliest sample time (so H = 50 fits)
xf = X[tr_r].float().reshape(-1, F); mu = xf.mean(0); sd = xf.std(0) + 1e-3; del xf
print(f"# EXP-I: direct identification of dead actuators\n\nrobots {R} ({len(TR)} runs; train {ntr}, test {R - ntr}), window {T} steps "
      f"(onset at index {PRE}), features per step {F} (obs {O.shape[-1]} + previous action {A.shape[-1]}), device {dev}\n")


def label(r, t):
    h = HL[r]
    return torch.where((t >= PRE)[:, None], h, torch.ones_like(h))


def window(Xs, r, t, H):
    idx = t[:, None] - H + 1 + torch.arange(H, device=dev)[None]
    w = Xs[r[:, None], idx].float()
    return ((w - mu) / sd).reshape(len(r), -1)


def pool(rr, ALs):
    """all (robot, time) pairs with the robot alive, t in [T0, T)"""
    tt = torch.arange(T0, T, device=dev)
    r2 = rr[:, None].expand(-1, len(tt)).reshape(-1); t2 = tt[None].expand(len(rr), -1).reshape(-1)
    ok = ALs[r2, t2]
    return r2[ok], t2[ok]


ptr_r, ptr_t = pool(tr_r, AL)
print(f"training samples (alive robot-steps): {len(ptr_r)}\n")


ITERS = int(os.environ.get("XI_ITERS", "4000")); WID = int(os.environ.get("XI_WIDTH", "512"))


def train(H, iters=None, bs=4096):
    iters = iters or ITERS
    net = nn.Sequential(nn.Linear(H * F, WID), nn.ELU(), nn.Linear(WID, WID // 2), nn.ELU(), nn.Linear(WID // 2, 16)).to(dev)
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, iters)
    lf = nn.BCEWithLogitsLoss()
    for i in range(iters):
        j = torch.randint(0, len(ptr_r), (bs,), device=dev)
        r, t = ptr_r[j], ptr_t[j]
        y = 1 - label(r, t)                               # 1 = dead
        loss = lf(net(window(X, r, t, H)), y)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    net.eval()
    return net


@torch.no_grad()
def predict(net, Xs, r, t, H):
    out = []
    for k in range(0, len(r), 16384):
        out.append(torch.sigmoid(net(window(Xs, r[k:k + 16384], t[k:k + 16384], H))) > 0.5)
    return torch.cat(out) if out else torch.zeros((0, 16), dtype=torch.bool, device=dev)


def evaluate(net, H, Xs, ALs, HLs, SRCs, rr, title):
    rows = []
    hl = HLs[rr]; ndead = (hl == 0).sum(-1)
    wl = torch.tensor([s.endswith("_leg") for s in SRCs[rr.cpu().numpy()]], device=dev)
    grp = {"0 dead (no fault)": (ndead == 0), "1 dead": (ndead == 1), "2 dead": (ndead == 2), "3 dead": (ndead == 3),
           "4 dead (random)": (ndead == 4) & ~wl, "whole leg": wl}
    res = {}
    for dt in (5, 10, 25, 50):
        t = torch.full((len(rr),), PRE + dt, device=dev)
        ok = ALs[rr, t]
        p = predict(net, Xs, rr, t, H); y = (hl == 0)
        exact = (p == y).all(-1)
        hit = (p | ~y).all(-1); clean = ~(p & ~y).any(-1)
        res[dt] = {g: (exact[m & ok].float().mean().item() if (m & ok).any() else float("nan"), int((m & ok).sum()),
                       hit[m & ok].float().mean().item() if (m & ok).any() else float("nan"),
                       clean[m & ok].float().mean().item() if (m & ok).any() else float("nan")) for g, m in grp.items()}
        acc = (p == y)[ok].float().mean().item()
        rec = {kd: ((p & y)[ok][:, [i for i in range(16) if KIND[i] == kd]].sum() / y[ok][:, [i for i in range(16) if KIND[i] == kd]].sum().clamp(min=1)).item()
               for kd in ("hip", "thigh", "calf", "wheel")}
        res[dt]["_acc"] = acc; res[dt]["_rec"] = rec
    # false alarms: robots without fault at all times, and every robot before onset
    tt = torch.arange(T0, PRE, device=dev)
    r2 = rr[:, None].expand(-1, len(tt)).reshape(-1); t2 = tt[None].expand(len(rr), -1).reshape(-1)
    ok = ALs[r2, t2]
    fa_pre = predict(net, Xs, r2[ok], t2[ok], H).any(-1).float().mean().item()
    h0 = rr[ndead == 0]
    tt = torch.arange(PRE, T, device=dev)
    r3 = h0[:, None].expand(-1, len(tt)).reshape(-1); t3 = tt[None].expand(len(h0), -1).reshape(-1)
    ok3 = ALs[r3, t3]
    fa_post = predict(net, Xs, r3[ok3], t3[ok3], H).any(-1).float().mean().item() if ok3.any() else float("nan")
    print(f"\n### H = {H} steps ({H * 0.02:.2f} s), {title}\n")
    print("exact match of the whole 16-dim health vector (all 16 right), at 0.1 / 0.2 / 0.5 / 1.0 s after onset (n at 0.1 s):\n")
    print("| group | 0.1 s | 0.2 s | 0.5 s | 1.0 s | n |"); print("|---|---|---|---|---|---|")
    for g in grp:
        print(f"| {g} | " + " | ".join(f"{res[dt][g][0]:.2f}" for dt in (5, 10, 25, 50)) + f" | {res[5][g][1]} |")
    print("\nsame groups, split of the errors: all dead actuators found / no healthy actuator called dead (0.1 / 0.2 / 0.5 / 1.0 s)\n")
    print("| group | " + " | ".join(f"found {d} s / no false flag" for d in ("0.1", "0.2", "0.5", "1.0")) + " |"); print("|---|---|---|---|---|")
    for g in grp:
        print(f"| {g} | " + " | ".join(f"{res[dt][g][2]:.2f} / {res[dt][g][3]:.2f}" for dt in (5, 10, 25, 50)) + " |")
    print(f"| per-actuator accuracy (all groups) | " + " | ".join(f"{res[dt]['_acc']:.3f}" for dt in (5, 10, 25, 50)) + " | |")
    for kd in ("hip", "thigh", "calf", "wheel"):
        print(f"| dead {kd} detected (recall) | " + " | ".join(f"{res[dt]['_rec'][kd]:.2f}" for dt in (5, 10, 25, 50)) + " | |")
    print(f"\nfalse alarm (any actuator called dead when none is): before onset {fa_pre:.3f}; robots never faulted, after onset time {fa_post:.3f}\n")
    return res


SUM = {}
Xs2 = None
for H in HS:
    net = train(H)
    SUM[H] = evaluate(net, H, X, AL, HL, SRC, te_r, "held-out robots (no extra disturbance)")
    if TE2 == ["none"]:
        pass
    elif Xs2 is None:
        O2, A2, AL2, HL2, SRC2, _, _ = load(TE2)
        Xs2 = torch.cat([O2, A2], -1).to(dev); AL2 = AL2.to(dev); HL2 = HL2.to(dev)
    if TE2 != ["none"]:
        evaluate(net, H, Xs2, AL2, HL2, SRC2, torch.arange(len(Xs2), device=dev), "disturbed runs (pushes, constant forces, commands outside the training range; never in training)")
    torch.save({"net": net.state_dict(), "mu": mu, "sd": sd, "H": H, "F": F, "W": WID}, os.path.join(D, f"xi_clf_H{H}{os.environ.get('XI_TAG', '')}.pt"))
print("\n## summary: exact match at 0.2 s after onset, held-out robots\n")
print("| H | 1 dead | 2 dead | 3 dead | 4 dead | whole leg | no fault |"); print("|---|---|---|---|---|---|---|")
for H in HS:
    s = SUM[H][10]
    print(f"| {H} | " + " | ".join(f"{s[g][0]:.2f}" for g in ("1 dead", "2 dead", "3 dead", "4 dead (random)", "whole leg", "0 dead (no fault)")) + " |")
