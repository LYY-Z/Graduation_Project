"""12-12 §7.55.3 Part A (existing logs / checkpoints only): A3-d, method s1, control s1 at continuation its 0/100/300/500/1000/1500.
TB scalars (all logged tags listed; value at the step nearest base+k), action-noise std per joint type from checkpoints' log_std,
[TEACH] console lines (teacher loss mean unweighted, beta, PPO surrogate mean over the 100-it window) -> beta*loss/|surrogate|."""
import glob, json, re, sys, torch
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
R = "runs/unitree_go2w_custom/"; B0 = 14497; KS = [0, 100, 300, 500, 1000, 1500]; out = {}
for tag in ("go2w_p1a3d_s1", "go2w_p1m_s1", "go2w_p1c_s1"):
    d = glob.glob(R + "*_" + tag)[0]; o = out[tag] = {"tb": {}, "ckpt": {}, "teach": []}
    ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload(); tags = ea.Tags()["scalars"]
    if tag == "go2w_p1a3d_s1": print("TB scalar tags:", tags)
    for t in tags:
        if not any(s in t for s in ("Loss/", "Policy/", "Train/mean_reward")): continue
        ev = ea.Scalars(t)
        o["tb"][t] = {k: min(ev, key=lambda e: abs(e.step - (B0 + k))).value for k in KS}
        o["tb"][t]["steps"] = [ev[0].step, ev[-1].step]
    for ck in sorted(glob.glob(d + "/model_*.pt"), key=lambda p: int(p.split("_")[-1][:-3])):
        it = int(ck.split("_")[-1][:-3]) - B0
        sd = torch.load(ck, map_location="cpu", weights_only=False)["model_state_dict"]
        o["ckpt"][it] = [round(x, 4) for x in sd["log_std"].exp().tolist()]
    for l in open(f"runs/_console/{tag}.log", errors="replace"):
        m = re.search(r"\[TEACH\] it (\d+): teacher loss .*? mean ([\d.]+) x beta ([\d.e-]+) \| PPO surrogate mean ([-\d.e]+)", l)
        if m:
            it, lo, be, su = int(m[1]), float(m[2]), float(m[3]), float(m[4]); o["teach"].append([it - B0, lo, be, su, lo * be / abs(su) if su else None])
sd = torch.load(glob.glob(R + "*_go2w_bbasex_s1")[0] + "/model_14497.pt", map_location="cpu", weights_only=False)["model_state_dict"]
out["base_noise_it0"] = [round(x, 4) for x in sd["log_std"].exp().tolist()]
print("base (it 0) noise std hip/thigh/calf/wheel", out["base_noise_it0"])
for tag, o in out.items():
    if tag == "base_noise_it0": continue
    print("==", tag)
    for t, v in o["tb"].items():
        print(f"  {t:32s} " + " ".join(f"{k}:{v[k]:.4g}" for k in KS) + f"  (steps {v['steps']})")
    print("  ckpt noise std (it: hip/thigh/calf/wheel): " + "; ".join(f"{k}: {v}" for k, v in o["ckpt"].items() if k in (3, 103, 303, 503, 1003, 1499)))
    print("  [TEACH] (it: loss x beta | surrogate | beta*loss/|sur|): " + "; ".join(f"{a}: {b:.3f}x{c:.3f} | {d:+.4f} | {e:.1f}" for a, b, c, d, e in o["teach"] if a in (3, 103, 303, 503, 1003, 1403)))
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], "w"), indent=1)
