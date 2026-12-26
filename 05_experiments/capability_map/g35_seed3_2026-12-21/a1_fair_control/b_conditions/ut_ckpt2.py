"""B3(b): mid-run checkpoint vs final checkpoint of the 60-iteration smoke: keys, normaliser update, validation-phase writes."""  # 运行前需自行设置：把占位符 /path/to/ws 换成自己的值
import glob
import torch

d = glob.glob("/path/to/ws/gram_innov/runs/unitree_go2w_custom/*_go2w_a1_smoke60")[0]
a = torch.load(d + "/model_50.pt", map_location="cpu"); b = torch.load(d + "/model_59.pt", map_location="cpu")
print("top-level keys mid:", sorted(a), "| final:", sorted(b))
print("model_state_dict key sets equal:", list(a["model_state_dict"]) == list(b["model_state_dict"]), len(a["model_state_dict"]))
print("iter mid / final:", a.get("iter"), b.get("iter"))
for k in a["model_state_dict"]:
    x, y = a["model_state_dict"][k], b["model_state_dict"][k]
    if k.startswith("validation_") or k.startswith("history_epinet"):
        print("  validation/epinet entry", k, tuple(x.shape), "equal mid/final:", bool(torch.equal(x, y)), "| final nonzero:", bool((y != 0).any()), "| mid nonzero:", bool((x != 0).any()))
na, nb = a["obs_norm_state_dict"], b["obs_norm_state_dict"]
print("obs_norm keys:", list(nb))
for k in nb:
    if "count" in k:
        print("  ", k, "mid", float(na[k]), "final", float(nb[k]), "-> per iteration (512 envs x 24 steps = 12288 samples):", float(na[k]) / 12288, float(nb[k]) / 12288)
for p in sorted(glob.glob(d + "/model_*.pt"), key=lambda s: int(s.split("_")[-1][:-3])):
    s = torch.load(p, map_location="cpu")
    print(p.split("/")[-1], "obs count", float(s["obs_norm_state_dict"]["count"]) if "count" in s["obs_norm_state_dict"] else "-", "| quantiles_saved", bool(s["model_state_dict"]["validation_quantiles_saved"]))
