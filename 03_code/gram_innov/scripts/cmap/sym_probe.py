# -*- coding: utf-8 -*-
"""12-11 §7.47 item 4 D1 (X1c) probe helper, installed as source/algs/gram/sym_probe.py. Used by gram_ppo.py only when
GRAM_SYM_RATIO_PROBE=<every N updates> (default off). Unit test: scripts/cmap/ut_symprobe.py."""
import torch


def half_stats(logp, old_logp, adv, B, clip):
    """logp, old_logp, adv: (2B,) or (2B,1) tensors of the augmented minibatch (original half first, mirrored half second).
    Returns {'orig': (...), 'mirr': (...)} with (ratio mean, ratio 5 %, ratio 95 %, mean clipped PPO surrogate) per half,
    surrogate per sample = max(-A r, -A clamp(r, 1-clip, 1+clip)) (the loss gram_ppo minimises)."""
    r = (logp.reshape(-1) - old_logp.reshape(-1)).exp().float()
    a = adv.reshape(-1).float()
    out = {}
    for nm, sl in (("orig", slice(0, B)), ("mirr", slice(B, 2 * B))):
        rr, aa = r[sl], a[sl]
        sur = torch.max(-aa * rr, -aa * rr.clamp(1 - clip, 1 + clip))
        q = torch.quantile(rr, torch.tensor([0.05, 0.95], device=rr.device))
        out[nm] = (rr.mean().item(), q[0].item(), q[1].item(), sur.mean().item())
    return out
