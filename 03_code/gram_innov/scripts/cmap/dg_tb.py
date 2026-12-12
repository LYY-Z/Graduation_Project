"""12-12 diagnostic (read-only): per-joint-type action noise std from checkpoints and TB scalars (value loss, mean noise std,
surrogate, reward) of method s1 / control s1 at continuation its 400 / 500 / 600 / 800 / 1000 (mean over +-10 its for TB)."""
import glob, torch
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
R = "runs/unitree_go2w_custom/"
for tag in ("go2w_p1m_s1", "go2w_p1c_s1"):
    d = glob.glob(R + "*_" + tag)[0]
    ea = EventAccumulator(d, size_guidance={"scalars": 0}); ea.Reload()
    print("==", tag, [t for t in ea.Tags()["scalars"] if "noise" in t or "value" in t.lower()])
    for t in ("Loss/value_function", "Policy/mean_noise_std", "Loss/surrogate", "Train/mean_reward"):
        if t not in ea.Tags()["scalars"]:
            print(t, "not logged"); continue
        ev = ea.Scalars(t); s0 = ev[0].step
        out = []
        for k in (400, 500, 600, 800, 1000):
            v = [e.value for e in ev if abs(e.step - s0 - k) <= 10]
            out.append(f"{k}: {sum(v) / len(v):.4f}" if v else f"{k}: -")
        print(f"{t:24s} " + " | ".join(out))
    for ck in sorted(glob.glob(d + "/model_*.pt"), key=lambda p: int(p.split("_")[-1][:-3])):
        it = int(ck.split("_")[-1][:-3]) - 14497
        if it in (3, 403, 503, 603, 803, 1003, 1499) or ck.endswith("model_15000.pt") or ck.endswith("model_15500.pt"):
            sd = torch.load(ck, map_location="cpu", weights_only=False)["model_state_dict"]
            print(f"  ckpt {ck.split('/')[-1]} (it {it}): noise std hip/thigh/calf/wheel {[round(x, 3) for x in sd['log_std'].exp().tolist()]}")
