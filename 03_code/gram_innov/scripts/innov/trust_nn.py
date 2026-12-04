"""7.26 screening (offline, CPU): neighbour-consistency trust signal.
For a history h: parametric estimate z_s = student(h) (recorded 'slat'); non-parametric estimate z_nn = mean teacher latent
of the k nearest TRAINING-distribution histories (base.npz, reference envs). Signal D = ||z_s - z_nn||.
Compared with: N = mean kNN distance in history space (pure novelty).  1 s window (10 samples per env).
Negatives: held-out base envs (training distribution incl. 50% dead-motor), test nominal, test fault0."""
import glob, json, os, sys
import numpy as np, torch
base, tdir, out = sys.argv[1:4]
torch.manual_seed(0); np.random.seed(0); torch.set_num_threads(32)
b = np.load(base); env = b["env"]; ref = env % 5 != 0; hold = ~ref
ri = np.random.choice(np.where(ref)[0], 50000, replace=False)
H = torch.tensor(b["hist"][ri].astype(np.float32)); mu, sd = H.mean(0), H.std(0) + 1e-6; H = (H - mu) / sd
Zt = torch.tensor(b["tgt"][ri])
def sig(h, slat, k=10):
    h = (torch.tensor(h.astype(np.float32)) - mu) / sd; D, N = [], []
    for i in range(0, len(h), 1024):
        d = torch.cdist(h[i:i+1024], H); v, ix = d.topk(k, largest=False)
        znn = Zt[ix].mean(1); D.append((torch.tensor(slat[i:i+1024]) - znn).norm(dim=-1)); N.append(v.mean(1))
    return torch.cat(D).numpy(), torch.cat(N).numpy()
def win(s, e, st, k=10):
    o = np.lexsort((st, e)); s2, e2 = s[o], e[o]; r = np.empty_like(s2); a = 0
    for i in range(1, len(s2)+1):
        if i == len(s2) or e2[i] != e2[a]:
            c = np.cumsum(s2[a:i]); j = np.arange(i-a); lo = np.maximum(0, j-k+1)
            r[a:i] = (c - np.where(lo > 0, c[lo-1], 0)) / (j-lo+1); a = i
    res = np.empty_like(r); res[o] = r; return res
def auc(p, n):
    a = np.concatenate([p, n]); r = a.argsort().argsort() + 1
    return float((r[:len(p)].sum() - len(p)*(len(p)+1)/2) / (len(p)*len(n)))
S = {}
hi = np.where(hold)[0]; hi = hi[np.random.choice(len(hi), min(30000, len(hi)), replace=False)]
D, N = sig(b["hist"][hi], b["slat"][hi]); S["base_holdout"] = (win(D, env[hi], b["step"][hi]), win(N, env[hi], b["step"][hi]))
for f in sorted(glob.glob(f"{tdir}/*.npz")):
    z = np.load(f); n = os.path.basename(f)[:-4]
    e = z["env"]; keep = np.isin(e, np.unique(e)[:400]); 
    D, N = sig(z["hist"][keep], z["slat"][keep]); S[n] = (win(D, e[keep], z["step"][keep]), win(N, e[keep], z["step"][keep]))
    print(n, "D mean %.3f  N mean %.3f" % (S[n][0].mean(), S[n][1].mean()), flush=True)
neg = ["base_holdout", "nominal", "fault0"]; R = {}
for j, nm in enumerate(["D_consistency", "N_novelty"]):
    ng = np.concatenate([S[x][j] for x in neg]); thr = np.quantile(ng, 0.95)
    R[nm] = {"thr_FA5": float(thr), "FA": {x: float((S[x][j] > thr).mean()) for x in neg}}
    for x in S:
        if x not in neg: R[nm][x] = {"auc": auc(S[x][j], ng), "det_at_FA5": float((S[x][j] > thr).mean())}
    print(nm, json.dumps(R[nm], indent=None, default=lambda v: round(v, 3)))
json.dump(R, open(out, "w"), indent=1)
