"""Shared helpers for the A1 unit tests (CPU only). Run with cwd = a code tree (gram_wfam or gram_wfam_c) and
PYTHONNOUSERSITE=1, CUDA_VISIBLE_DEVICES= . The AC reads its switches from os.environ at construction time."""
import os
from types import SimpleNamespace

import sys
import torch
sys.path.insert(0, os.getcwd())

torch.set_num_threads(1)
SWITCHES = ["GRAM_LEGSHARE", "GRAM_MIRROR_AVG", "GRAM_SIGMA_TIE", "GRAM_ACT_RAW30", "GRAM_SIGMA_TYPE", "GRAM_LS_FIXED", "GRAM_LS_NOBIT",
            "GRAM_LEGSHARE_FR", "GRAM_RJF_CTX", "GRAM_RJF_HPREV", "GRAM_PAN_OFFICIAL"]
NETS = {"plain": {}, "msym": {"GRAM_MIRROR_AVG": "1", "GRAM_SIGMA_TIE": "1"}, "lsc": {"GRAM_LEGSHARE": "1"},
        "mavg": {"GRAM_MIRROR_AVG": "1"},
        "a1": {"GRAM_MIRROR_AVG": "1", "GRAM_ACT_RAW30": "1", "GRAM_SIGMA_TYPE": "1"},
        "a1_in": {"GRAM_MIRROR_AVG": "1", "GRAM_ACT_RAW30": "1"},
        "a1_sig": {"GRAM_MIRROR_AVG": "1", "GRAM_SIGMA_TYPE": "1"}}
N, NO, NC, NA, H = 64, 53, 30, 16, 16


def build(net, seed=123, extra=None, kw=None):
    from source.algs.gram.gram_actor_critic import GRAMActorCritic
    for k in SWITCHES:
        os.environ.pop(k, None)
    env = dict(NETS[net]); env.update(extra or {})
    os.environ.update(env)
    torch.manual_seed(seed)
    cfg = dict(robust_as_zeros=False, history_epinet=False)   # as update_agent_cfg_by_alg for contextual_rl (real training / eval config)
    cfg.update(kw or {})
    ac = GRAMActorCritic(NO, NO, NA, NC, 8, H, **cfg)
    g = torch.Generator().manual_seed(5)
    mean = torch.randn(1, NO, generator=g) * 0.5
    std = torch.rand(1, NO, generator=g) + 0.5
    nrm = SimpleNamespace(_mean=mean, _std=std, eps=1e-2)
    if getattr(ac, "legshare", False):
        ac.actor._norm[0] = nrm
    if getattr(ac, "mirror_avg", False):
        ac._ma_norm[0] = nrm
    return ac, nrm


def inputs(seed=7, n=N):
    g = torch.Generator().manual_seed(seed)
    obs = torch.randn(n, NO, generator=g)
    ctx = torch.randn(n, NC, generator=g)
    ctx[:, 14:] = torch.where(torch.rand(n, 16, generator=g) < 0.15, torch.tensor(-2.0), torch.tensor(1.0))   # per-motor flags: -2 dead, 1 healthy
    hist = torch.randn(n, H, NO, generator=g)
    rm = torch.zeros(n, 1)
    act = torch.randn(n, NA, generator=g) * 0.3
    adv = torch.randn(n, generator=g)
    ret = torch.randn(n, 1, generator=g)
    return obs, ctx, hist, rm, act, adv, ret
