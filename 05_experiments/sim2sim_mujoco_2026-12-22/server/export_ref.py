"""Server side (CPU only). Reads seed-1/2 checkpoints read-only, exports the inference weights and reference actions
computed by the ORIGINAL training code on random inputs. Writes only into --out. usage: export_ref.py NET CKPT OUT"""
import os, sys
net, ck, out = sys.argv[1:4]
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ.pop("GRAM_LEGSHARE", None); os.environ.pop("GRAM_MIRROR_AVG", None)
if net == "lsc": os.environ["GRAM_LEGSHARE"] = "1"
if net == "msym": os.environ["GRAM_MIRROR_AVG"] = "1"
sys.path.insert(0, os.environ["GRAM_ROOT"] + "/code/gram_w")
import numpy as np, torch
torch.set_num_threads(2)
from source.algs.gram.gram_actor_critic import GRAMActorCritic
try:
    from rsl_rl.modules import EmpiricalNormalization
except ImportError:
    from rsl_rl.utils.utils import EmpiricalNormalization
c = torch.load(ck, map_location="cpu", weights_only=False)
sd = c["model_state_dict"]
ac = GRAMActorCritic(53, 53, 16, 30, 8, 16, robust_as_zeros=False, history_epinet=False, robust_use_latent_actor=False,
                     robust_use_latent_critic=True, activation="elu", use_log_std=True)
r = ac.load_state_dict(sd, strict=False)
bad = [k for k in r.missing_keys if k.startswith(("actor.", "context_encoder."))]
assert not bad, bad
norm = EmpiricalNormalization(shape=[53], until=None); norm.load_state_dict(c["obs_norm_state_dict"]); norm.eval(); ac.eval()
if net == "lsc": ac.actor._norm[0] = norm
if net == "msym": ac._ma_norm[0] = norm
g = torch.Generator().manual_seed(12345)
N = 2048
obs = norm._mean + norm._std * torch.randn(N, 53, generator=g) * 1.5
ctx = torch.zeros(N, 30)
ctx[:, 0] = -1 + 2 * (0.0 - (-1.0)) / 4.0
ctx[:, 1] = -1 + 2 * (1.0 - 0.05) / (4.5 - 0.05)
for i in range(N):
    k = i % 5
    idx = torch.randperm(16, generator=g)[:k]
    ctx[i, 14 + idx] = -5.0
with torch.inference_mode():
    o = norm(obs)
    ac._ls_ctx = ctx
    if net == "msym": ac._ma_ctx = ctx; ac._ma_fromctx = True
    z = ac.encode_context(ctx)
    ac.update_distribution(o, z, torch.zeros(N, 1))
    a = ac.action_mean
keep = {k: v.numpy() for k, v in sd.items() if k.startswith(("actor.", "context_encoder."))}
keep["norm_mean"] = c["obs_norm_state_dict"]["_mean"].numpy(); keep["norm_std"] = c["obs_norm_state_dict"]["_std"].numpy()
keep["norm_eps"] = np.float32(norm.eps)
keep["ref_obs"] = obs.numpy(); keep["ref_ctx"] = ctx.numpy(); keep["ref_act"] = a.numpy()
np.savez_compressed(out, **keep)
print(net, os.path.basename(os.path.dirname(ck)), os.path.basename(ck), "iter", c.get("iter"), "eps", norm.eps, "N", N, "|a|max", float(a.abs().max()))
