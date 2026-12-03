"""7.24 mechanism probe. (1) fault probe: logistic probe on the TEACHER latent (base data) predicting 'one motor dead';
applied to each encoder's output on test scenarios -> fraction read as fault. (2) history-space nearest neighbour:
for test histories, is the nearest training-distribution history (base) from a faulty env?
Usage: python probe_enc.py <ckpt> <base.npz> <test_dir> <enc_dir> <out.json>"""
import glob
import json
import os
import sys

import numpy as np
import torch
import torch.nn as nn

ck, basef, tdir, edir, out = sys.argv[1:6]
import os; dev = os.environ.get("DEV", "cuda")
torch.manual_seed(0); np.random.seed(0)


def make_enc(sd):
    e = nn.Sequential(nn.Flatten(), nn.Linear(720, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(),
                      nn.Linear(256, 128), nn.ELU(), nn.Linear(128, 8))
    e.load_state_dict(sd); return e.to(dev).eval()


sd0 = torch.load(ck, map_location="cpu")["model_state_dict"]
encs = {"orig": make_enc({k[16:]: v for k, v in sd0.items() if k.startswith("history_encoder.")})}
for f in sorted(glob.glob(f"{edir}/E_*.pt")):
    encs[os.path.basename(f)[:-3]] = make_enc(torch.load(f, map_location="cpu")["state_dict"])

b = np.load(basef)
m = b["ctx"][:, 14:26].min(1)
thr = (m.min() + m.max()) / 2
yb = (m < thr).astype(np.float32)
print("base fault fraction", yb.mean(), "motor ctx min range", m.min(), m.max(), "thr", thr)
Xt = torch.tensor(b["tgt"], device=dev); Y = torch.tensor(yb, device=dev)
probe = nn.Linear(8, 1).to(dev); opt = torch.optim.Adam(probe.parameters(), lr=1e-2)
for it in range(2000):
    loss = nn.functional.binary_cross_entropy_with_logits(probe(Xt).squeeze(-1), Y)
    opt.zero_grad(); loss.backward(); opt.step()
with torch.no_grad():
    acc_t = ((probe(Xt).squeeze(-1) > 0).float() == Y).float().mean().item()
print("probe acc on teacher latent", acc_t)

# history-space NN reference: subsample base histories
ri = np.random.choice(len(yb), min(60000, len(yb)), replace=False)
H = torch.tensor(b["hist"][ri].astype(np.float32), device=dev); mu, sdv = H.mean(0), H.std(0) + 1e-6
H = (H - mu) / sdv; yH = torch.tensor(yb[ri], device=dev)


def nn_fault(h):
    h = (torch.tensor(h.astype(np.float32), device=dev) - mu) / sdv
    res = []
    for i in range(0, len(h), 2048):
        d = torch.cdist(h[i:i + 2048], H)
        idx = d.topk(10, largest=False).indices
        res.append(yH[idx].mean(1))
    return torch.cat(res).mean().item()


R = {"probe_acc_teacher": acc_t}
for tf in sorted(glob.glob(f"{tdir}/*.npz")):
    name = os.path.basename(tf)[:-4]; z = np.load(tf)
    sel = np.random.choice(len(z["env"]), min(40000, len(z["env"])), replace=False)
    h = z["hist"][sel]
    r = {"n": int(len(z["env"])), "nn10_fault_frac": nn_fault(h)}
    with torch.no_grad():
        ht = torch.tensor(h.astype(np.float32), device=dev)
        for en, e in encs.items():
            lat = torch.cat([e(ht[i:i + 8192]) for i in range(0, len(ht), 8192)])
            r[f"read_as_fault_{en}"] = (probe(lat).squeeze(-1) > 0).float().mean().item()
        r["read_as_fault_teacher"] = (probe(torch.tensor(z["tgt"][sel], device=dev)).squeeze(-1) > 0).float().mean().item()
    R[name] = r
    print(name, json.dumps({k: round(v, 3) for k, v in r.items()}), flush=True)
json.dump(R, open(out, "w"), indent=1)
