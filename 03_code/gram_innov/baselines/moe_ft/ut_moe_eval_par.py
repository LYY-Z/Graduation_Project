"""12-10 unit check: moe_eval.py parity with the MoE-FT training adapter (moe_ft_env.py).
Usage: python ut_moe_eval_par.py <generated moe_eval.py> <moe_ft dir>
Extracts the code the generator inserted into moe_eval.py and runs it against the training adapter's functions:
 (1) routing moe_idx == expert_index(legs_down_from_health) for 6 and 4 experts on random health masks (plus all 1-2 leg cases);
 (2) action pipeline: clamp -> EMA over 5 steps == author_action_pipeline; env gets the filtered action, the next frame shows the
     clamped one; (3) linvel is prepended in front of the 53 obs, last 16 replaced by the clamped previous action."""
import os
import re
import sys
import textwrap
import types

import torch

src = open(sys.argv[1]).read()
sys.path.insert(0, sys.argv[2])
os.environ.setdefault("GRAM_FAULT_FAMILY", "1")
import moe_ft_env as M   # noqa: E402

E = lambda k, d="": os.environ.get(k, d)   # noqa: E731
m = re.search(r"\n( *)def moe_idx\(health_, act_leg_\):\n(.*?\n)\1    return ix\n", src, re.S)
assert m, "moe_idx not found"
fsrc = textwrap.dedent(m.group(0).strip("\n"))
ns = {"torch": torch, "E": E}
exec(fsrc, ns)
act_leg = torch.tensor([0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3])
g = torch.Generator().manual_seed(0)
h = (torch.rand((20000, 16), generator=g) > 0.15).float()
for ne in ("6", "4"):
    os.environ["MOEFT_NUM_EXPERTS"] = ne
    a = ns["moe_idx"](h, act_leg); b = M.expert_index(M.legs_down_from_health(h, act_leg))
    assert torch.equal(a, b), ne
    print(f"(1) routing, {ne} experts: moe_idx == training expert_index on 20000 masks; classes used {sorted(set(a.tolist()))}")

# (2)/(3): exec the inserted frame and pipeline blocks
blk1 = re.search(r"\n( *)o_ = obs_raw\.to\(dev\)\.float\(\)\n(.*?)\n\1fr_ = torch\.cat\(\[o_\.clamp\(-100\.0, 100\.0\), hl_\], -1\)", src, re.S)
blk2 = re.search(r"\n( *)if moe_pipe:   # 12-10 parity: authors' order(.*?)moe_lc = a_c_\.clone\(\); a = moe_f\.clone\(\)", src, re.S)
assert blk1 and blk2
c1 = textwrap.dedent(blk1.group(0).strip("\n")); c2 = textwrap.dedent(blk2.group(0).strip("\n"))
n, nact = 3, 16
robot = types.SimpleNamespace(data=types.SimpleNamespace(root_lin_vel_b=torch.tensor([[0.1, 0.2, 0.3]] * n)))
env_ns = dict(torch=torch, n=n, nact=nact, dev="cpu", robot=robot, MOE_CLIP=3.0, MOE_EMA=0.8, MOE_LV=True,
              moe_lc=None, moe_f=None, hl_=torch.ones((n, 16)))
filt = torch.zeros((n, nact)); prev_c = torch.zeros((n, nact))
for step in range(5):
    obs_raw = torch.randn((n, 53)) ; env_ns["obs_raw"] = obs_raw
    exec(c1, env_ns)
    o_ = env_ns["o_"]
    assert o_.shape[1] == 56 and torch.allclose(o_[:, :3], robot.data.root_lin_vel_b)
    assert torch.allclose(o_[:, -nact:], prev_c), "last-action obs must be the clamped previous action"
    assert torch.allclose(o_[:, 3:-nact], obs_raw[:, :-nact])
    a = torch.randn((n, nact)) * 4.0
    env_ns["a"] = a.clone()
    exec(c2, env_ns)
    a_c, filt = M.author_action_pipeline(a, filt, 3.0, 0.8)
    assert torch.allclose(env_ns["a"], filt) and torch.allclose(env_ns["moe_lc"], a_c)
    prev_c = a_c
print("(2) clamp 3 -> EMA 0.8 over 5 steps == author_action_pipeline; env gets the filtered action")
print("(3) frame = [linvel 3, obs 53 with last 16 = clamped previous action] (56), as moe_ft_env._build + step")
print("ALL PASS")
