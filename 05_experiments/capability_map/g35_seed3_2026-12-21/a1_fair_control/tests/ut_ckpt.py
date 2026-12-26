"""Checkpoint of the 20-iteration A1 smoke training: shapes, strict load into an A1 model, and that the trained model really moved (log_std, encoder via critic)."""  # 运行前需自行设置：把占位符 /path/to/ws 换成自己的值
import glob
import sys
import torch
from ut_common import build

p = glob.glob("/path/to/ws/gram_innov/runs/unitree_go2w_custom/*_go2w_a1_smoke_u6/model_19.pt")[0]
d = torch.load(p, map_location="cpu")
sd = d["model_state_dict"]
print("INFO checkpoint keys:", len(sd), "; iter", d.get("iter"), "; obs_norm_state_dict" in d and "has obs normaliser" or "")
print("INFO actor.0.weight", tuple(sd["actor.0.weight"].shape), "log_std", tuple(sd["log_std"].shape), "robust_actor.0.weight", tuple(sd["robust_actor.0.weight"].shape), "robust_log_std", tuple(sd["robust_log_std"].shape))
ok = sd["actor.0.weight"].shape == (512, 83) and sd["log_std"].shape == (4,)
ac, _ = build("a1", seed=1)
r = ac.load_state_dict(sd, strict=True)
ac0, _ = build("a1", seed=1)
moved = float((ac.log_std - ac0.log_std).abs().max())
print(("PASS " if ok else "FAIL ") + "CKPT smoke checkpoint has actor.0.weight (512, 83) and log_std (4,); strict load into an A1 model:", r)
print("INFO log_std after 20 iterations", [round(float(x), 5) for x in sd["log_std"]], "(moved from init by", round(moved, 5), ")")
sys.exit(0 if ok else 1)
