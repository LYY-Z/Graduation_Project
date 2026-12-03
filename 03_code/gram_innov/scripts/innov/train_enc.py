"""Offline re-training of the history encoder (7.24). Policy stays frozen; only history_encoder is fine-tuned to regress
the teacher latent encode_context(true context) on collected histories.
Usage: python train_enc.py <ckpt model_xxx.pt> <out.pt> <epochs> <npz> [<npz> ...]
Each npz gets equal weight. 10% of envs per file held out for validation."""
import json
import sys

import numpy as np
import torch
import torch.nn as nn

ck, out, epochs, files = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
torch.manual_seed(0); np.random.seed(0)
import os; dev = os.environ.get("DEV", "cuda")
sd = torch.load(ck, map_location="cpu")["model_state_dict"]
enc = nn.Sequential(nn.Flatten(), nn.Linear(720, 512), nn.ELU(), nn.Linear(512, 256), nn.ELU(),
                    nn.Linear(256, 128), nn.ELU(), nn.Linear(128, 8))
enc.load_state_dict({k[len("history_encoder."):]: v for k, v in sd.items() if k.startswith("history_encoder.")})
enc = enc.to(dev)
tr, va = [], []
for f in files:
    z = np.load(f)
    h = torch.tensor(z["hist"].astype(np.float32)); y = torch.tensor(z["tgt"]); e = z["env"]
    m = torch.tensor(e % 10 == 0)
    tr.append((h[~m], y[~m])); va.append((f.split("/")[-1], h[m].to(dev), y[m].to(dev)))
    print(f"{f}: {len(e)} samples", flush=True)


def evaluate():
    enc.eval(); r = {}
    with torch.no_grad():
        for name, h, y in va:
            r[name] = float(sum(((enc(h[i:i + 8192]) - y[i:i + 8192]) ** 2).sum(-1).sum() for i in range(0, len(h), 8192)) / len(h))
    enc.train(); return r


print("before", json.dumps(evaluate()), flush=True)
opt = torch.optim.Adam(enc.parameters(), lr=3e-4)
nb = max(len(x[0]) for x in tr) // 1024
for ep in range(epochs):
    perms = [torch.randperm(len(x[0])) for x in tr]
    for b in range(nb):
        loss = 0
        for (h, y), p in zip(tr, perms):
            i = p[(b * 1024) % len(p):(b * 1024) % len(p) + 1024]
            loss = loss + ((enc(h[i].to(dev)) - y[i].to(dev)) ** 2).sum(-1).mean()
        opt.zero_grad(); (loss / len(tr)).backward(); opt.step()
    print(f"epoch {ep}", json.dumps(evaluate()), flush=True)
torch.save({"state_dict": enc.cpu().state_dict(), "files": files, "ckpt": ck}, out)
print("saved", out)
