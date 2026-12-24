"""12-10 S7.38: TOPPO (Li et al., arXiv 2605.11473) steps used here: per-task advantage normalisation + LayerNorm in the critic.
Installed as code/gram_wfam/source/algs/gram/pan.py; runner switch GRAM_PAN=1 (default off), GRAM_PAN_LN (default 1).
Task of a sample = class of its EPISODE's fault draw (FaultFamily.kmask, set at reset, so also before the onset):
0 no fault, 1..4 k dead, 5 whole leg (the 4 actuators of one leg).
Normalisation: within each task, (A - mean_task) / (std_task + 1e-8) over the whole rollout batch (our PPO normalises over the
whole batch in storage.compute_returns; TOPPO does it inside each minibatch's task slice -> deviation, see S7.38). std is the
unbiased std as in the original code; a task with fewer than 2 samples in the batch keeps the batch-wide normalised value.
Critic LayerNorm: F.layer_norm (no affine parameters) on the output of every hidden Linear of actor_critic.critic, before
the activation, via forward hooks (state_dict / optimiser parameter set unchanged; the actor is untouched)."""
from __future__ import annotations

import os

import torch
import torch.nn.functional as F

NT = 6


def task_of(kmask):
    """kmask (N, 16) bool -> task (N,) long."""
    k = kmask.sum(-1)
    t = k.long().clone()
    for i in range(4):
        t[kmask[:, [i, 4 + i, 8 + i, 12 + i]].all(-1) & (k == 4)] = 5
    return t


def pan_normalize(adv_batchnorm, task, robust_masks):
    """adv_batchnorm (T, N, 1): advantages as our storage left them (batch-normalised; per-task normalisation is affine-
    invariant, so starting from them equals starting from the raw ones). task (T, N). Returns new advantages and stats."""
    assert bool((robust_masks == 0).all()), "GRAM_PAN only wired for contextual_rl (robust masks 0)"
    a = adv_batchnorm.clone()
    t = task.reshape(a.shape)
    st = []
    for c in range(NT):
        m = t == c
        n = int(m.sum())
        if n >= 2:
            x = a[m]
            mu, sd = x.mean(), x.std()
            a[m] = (x - mu) / (sd + 1e-8)
            st.append((n, float(mu), float(sd)))
        else:
            st.append((n, float("nan"), float("nan")))
    return a, st


def ln_hook(mod, inp, out):
    return F.layer_norm(out, out.shape[-1:])


class PAN:
    def __init__(self, runner, ff):
        assert ff is not None and ff.mode == "kdead", "GRAM_PAN needs GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead"
        self.ff, self.r = ff, runner
        self.ln = os.environ.get("GRAM_PAN_LN", "1") == "1"
        ac = runner.alg.actor_critic
        self.hooks = []
        if self.ln:
            lins = [m for m in ac.critic.modules() if isinstance(m, torch.nn.Linear)]
            for m in lins[:-1]:
                self.hooks.append(m.register_forward_hook(ln_hook))
        print(f"[PAN] GRAM_PAN=1: per-task advantage normalisation over the batch, tasks = episode fault draw (none / 1-4 dead / "
              f"whole leg); critic LayerNorm {self.ln} on {len(self.hooks)} hidden Linear outputs of {type(ac.critic).__name__}", flush=True)

    def record(self, storage):
        if getattr(storage, "pan_task", None) is None:
            storage.pan_task = torch.zeros(storage.num_transitions_per_env, storage.num_envs, dtype=torch.long, device=storage.device)
        storage.pan_task[storage.step] = task_of(self.ff.kmask).to(storage.device)

    def report(self, it):
        st = getattr(self.r.alg.storage, "pan_stats", None)
        if st:
            print(f"[PAN] it {it}: per task (none/1/2/3/4/whole leg) samples, mean and std of the batch-normalised advantage "
                  f"before the per-task step: " + "; ".join(f"{n} {m:+.3f} {s:.3f}" for n, m, s in st), flush=True)


def pan_mb_normalize(adv, task, eps=1e-8):   # 12-11 S7.47 E4: TOPPO multitask_ppo.py _update_with_batch, per minibatch
    """adv (B, 1) or (B,), task (B,) long -> new tensor; tasks with > 1 samples: (A - mean) / (std + eps), unbiased std;
    a task with 1 sample keeps its value (official comment: zeroing it would kill the gradient)."""
    a = adv.clone(); t = task.reshape(-1)
    for c in range(NT):
        m = t == c
        if int(m.sum()) > 1:
            x = a[m]
            a[m] = (x - x.mean()) / (x.std() + eps)
    return a
