"""7.21: what does the student explain each confounder as? Uses the 7.14 gate decoder (trained on training scenarios only).
Per scenario: decoded 12 motor strengths from the student latent -> 'actuator-fault explanation' if min decoded < 0.7;
global-weakness score = mean decoded strength; plausibility distance and fraction above the gate threshold.
Usage: python explain_conf.py <npz dir> <gate .pt> <out json>"""
import glob, json, os, sys
import numpy as np, torch, torch.nn as nn
D, G, OUT = sys.argv[1:4]
g = torch.load(G, map_location="cpu", weights_only=False)
net = nn.Sequential(nn.Linear(8, 128), nn.ELU(), nn.Linear(128, 128), nn.ELU(), nn.Linear(128, 12))
sdict = g["state_dict"] if "state_dict" in g else g["net"].state_dict()
net.load_state_dict(sdict)
mu, sd = [torch.as_tensor(np.asarray(g[k]), dtype=torch.float32) for k in ("mu", "sd")]
ref = torch.as_tensor(np.asarray(g["ref"]), dtype=torch.float32)
res = {}
for f in sorted(glob.glob(os.path.join(D, "*.npz"))):
    sc = os.path.basename(f)[:-4]; z = np.load(f)
    lat = torch.tensor(z["lat"][:, :8], dtype=torch.float32)
    with torch.no_grad():
        m = net((lat - mu) / sd)
        dist = torch.cdist(m, ref).topk(int(g["k"]), largest=False).values.mean(1)
    mn = m.min(1).values
    res[sc] = {"n": len(lat), "frac_min_decoded_lt_0.7": float((mn < 0.7).float().mean()),
               "frac_min_decoded_lt_0.5": float((mn < 0.5).float().mean()),
               "mean_min_decoded": float(mn.mean()), "mean_decoded_all": float(m.mean()),
               "true_min_strength": float(np.asarray(z["mstr"]).min(1).mean()) if "mstr" in z else None,
               "dist_mean": float(dist.mean()), "frac_dist_gt_thr": float((dist > float(g["thr"])).float().mean())}
    print(sc, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[sc].items()}, flush=True)
json.dump(res, open(OUT, "w"), indent=1)
