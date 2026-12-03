"""E3 (cheap, analysis only): is decoding into motor strengths better than a plain kNN distance on the student latent?
Same data (results/plaus/*.npz, gram_group s1), same split (env % 5 != 0 train refs, == 0 held-out), same window (10 records = 1 s),
same metric as 7.13 (AUC unseen load vs held-out actuator faults fault0+weak03; detection at 10% fault false-alarm per record-window).
Signals: dec = 7.14 gate decoder space kNN (k=10) to decoded single-fault training samples (the gate's ref);
         lat8 = standardized 8-d latent kNN to single-fault training latents; lat4 = actuator half only; epi = epinet var if present."""
import sys, numpy as np, torch, torch.nn as nn
D, G = sys.argv[1], sys.argv[2]
torch.manual_seed(0); np.random.seed(0)
g = torch.load(G, map_location="cpu", weights_only=False)
net = nn.Sequential(nn.Linear(8,128), nn.ELU(), nn.Linear(128,128), nn.ELU(), nn.Linear(128,12)); net.load_state_dict(g["state_dict"])
mu = torch.as_tensor(np.asarray(g["mu"]), dtype=torch.float32); sd = torch.as_tensor(np.asarray(g["sd"]), dtype=torch.float32)
ref_dec = torch.as_tensor(np.asarray(g["ref"]), dtype=torch.float32)
L = {s: np.load(f"{D}/{s}.npz") for s in ["id","fault0","weak03","mass6","mass9","slope10","fric003","mass03"]}
tr = lambda z: (z["env"] % 5) != 0
reflat = np.concatenate([L[s]["lat"][tr(L[s])] for s in ["fault0","weak03"]])
rng = np.random.default_rng(0); reflat = reflat[rng.choice(len(reflat), min(20000, len(reflat)), replace=False)]
lmu, lsd = reflat.mean(0), reflat.std(0) + 1e-6
R8 = torch.tensor((reflat - lmu) / lsd, dtype=torch.float32)
def knn(x, ref, k=10):
    out = []
    for i in range(0, len(x), 8192): out.append(torch.cdist(x[i:i+8192], ref).topk(k, largest=False).values.mean(1))
    return torch.cat(out).numpy()
def signals(z):
    lat = torch.tensor(z["lat"][:, :8], dtype=torch.float32)
    with torch.no_grad(): dec = knn(net((lat - mu) / sd), ref_dec)
    x = torch.tensor((z["lat"][:, :8] - lmu) / lsd, dtype=torch.float32)
    s = {"dec": dec, "lat8": knn(x, R8), "lat4": knn(x[:, 4:], R8[:, 4:])}
    if "var" in z.files: v = z["var"]; s["epi"] = v.reshape(len(v), -1).sum(1)
    return s
def window(sig, z, w=10):
    out = np.empty_like(sig); env, step = z["env"], z["step"]
    order = np.lexsort((step, env)); e, sg = env[order], sig[order]
    res = np.empty_like(sg); start = 0
    for i in range(1, len(e) + 1):
        if i == len(e) or e[i] != e[start]:
            c = np.cumsum(np.insert(sg[start:i], 0, 0.0)); n = i - start
            idx = np.arange(n); lo = np.maximum(0, idx - w + 1)
            res[start:i] = (c[idx + 1] - c[lo]) / (idx + 1 - lo); start = i
    out[order] = res; return out
def auc(pos, neg):
    a = np.concatenate([pos, neg]); r = a.argsort().argsort() + 1
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))
S = {s: {k: window(v, L[s]) for k, v in signals(L[s]).items()} for s in L}
ho = lambda s: (L[s]["env"] % 5) == 0
print("signal | AUC load(6+9)vsFault | AUC 9kg | AUC 6kg | det9 | det6 | slope | fric | FA id | FA 0-3kg")
for k in S["id"]:
    neg = np.concatenate([S[s][k][ho(s)] for s in ["fault0","weak03"]]); thr = np.quantile(neg, 0.9)
    m6, m9 = S["mass6"][k], S["mass9"][k]
    print(f"{k:5s} | {auc(np.concatenate([m6,m9]),neg):.3f} | {auc(m9,neg):.3f} | {auc(m6,neg):.3f} | {(m9>thr).mean():.3f} | {(m6>thr).mean():.3f} | "
          f"{(S['slope10'][k]>thr).mean():.3f} | {(S['fric003'][k]>thr).mean():.3f} | {(S['id'][k][ho('id')]>thr).mean():.3f} | {(S['mass03'][k][ho('mass03')]>thr).mean():.3f}")
