"""U1 helper: python ut_dump.py <net> <out.pt>   (cwd = code tree). Builds the net, records forward outputs and trains 30 PPO-style
minibatch steps (same AC call sequence as gram_ppo.py lines 646-652: act -> log_prob -> evaluate -> entropy; enforce_minimum_std)."""
import sys

import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ut_common import build, inputs  # noqa: E402

net, out = sys.argv[1], sys.argv[2]
ac, nrm = build(net)
obs, ctx, hist, rm, act, adv, ret = inputs()
rec = {"sd0": {k: v.clone() for k, v in ac.state_dict().items()}, "n_params": sum(p.numel() for p in ac.parameters()),
       "n_actor": sum(p.numel() for p in ac.actor.parameters())}
with torch.no_grad():
    ac.act(obs, ctx, hist, rm)
    rec["mean0"], rec["std0"], rec["ent0"] = ac.action_mean.clone(), ac.action_std.clone(), ac.entropy.clone()
    rec["lp0"] = ac.get_actions_log_prob(act).clone()
    rec["val0"] = ac.evaluate(obs, ctx, hist, rm).clone()
    rec["inf0"] = ac.act_inference_from_mask(obs, ctx, hist, rm, deterministic=True).clone()
opt = torch.optim.Adam([p for p in ac.parameters() if p.requires_grad], lr=1e-3)
losses, gnorms = [], []
for it in range(30):
    sl = slice((it % 4) * 16, (it % 4) * 16 + 16)
    ac.act(obs[sl], ctx[sl], hist[sl], rm[sl])
    lp = ac.get_actions_log_prob(act[sl])
    val = ac.evaluate(obs[sl], ctx[sl], hist[sl], rm[sl])
    ent = ac.entropy
    loss = -(lp * adv[sl]).mean() + 0.5 * (val - ret[sl]).pow(2).mean() - 0.01 * ent.mean()
    opt.zero_grad()
    loss.backward()
    gn = torch.nn.utils.clip_grad_norm_(ac.parameters(), 1.0)
    opt.step()
    ac.enforce_minimum_std()
    losses.append(loss.detach().clone()); gnorms.append(gn.detach().clone())
rec["losses"], rec["gnorms"] = torch.stack(losses), torch.stack(gnorms)
rec["sd30"] = {k: v.clone() for k, v in ac.state_dict().items()}
torch.save(rec, out)
print("dumped", net, out, "params", rec["n_params"], "actor", rec["n_actor"])
