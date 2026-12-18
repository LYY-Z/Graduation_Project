"""12-13 plan item 23 (coordinator): two switches for GRAMPPO.update(), both default off (code path unchanged when off).

GRAM_CLIP_FIX=1
    The original update() calls clip_grad_norm_ on actor_critic.ac_adapt_params / ac_robust_params / context_params. Those
    attributes are one-shot iterators (itertools.chain / Module.parameters() generators built once in GRAMActorCritic.__init__),
    so only the first minibatch after process start is clipped; every later call receives an empty list. With the switch on,
    the three groups are rebuilt once as lists from the same modules, in the same composition as the constructor
    (adapt = actor + std + critic; robust = robust_actor + robust std + robust_critic, only if not robust_as_zeros;
    context = context_encoder), and each group is clipped separately on every minibatch with the existing max_grad_norm
    (upstream intent: three calls, one group each).

GRAM_GRADNORM_LOG=1 (read only; does not change any tensor used by training)
    Every GRAM_GRADNORM_EVERY (default 100) calls of update() (counted from process start, the first call included), prints one
    [GRADNORM] line: per group the L2 norm of the gradients before clipping (after backward, before the clip calls), mean / max /
    first minibatch over the update's minibatches, and the share of minibatches above max_grad_norm.
"""
import os

import torch


def _std(ac, robust):
    if ac.use_log_std:
        return [ac.robust_log_std if robust else ac.log_std]
    return [ac.robust_std if robust else ac.std]


def groups(alg):
    """[(name, [params])] built once from the modules (not from the consumed iterators), cached on alg."""
    g = getattr(alg, "_clipfix_groups", None)
    if g is None:
        ac = alg.actor_critic
        g = [("adapt", list(ac.actor.parameters()) + _std(ac, False) + list(ac.critic.parameters()))]
        if not ac.robust_as_zeros:
            g.append(("robust", list(ac.robust_actor.parameters()) + _std(ac, True) + list(ac.robust_critic.parameters())))
        g.append(("context", list(ac.context_encoder.parameters())))
        alg._clipfix_groups = g
    return g


def max_norm(alg):
    """GRAM_CLIP_MAXNORM (only read with GRAM_CLIP_FIX=1): the clip bound; default = the existing max_grad_norm of the config."""
    v = os.environ.get("GRAM_CLIP_MAXNORM", "")
    m = float(v) if v else float(alg.max_grad_norm)
    assert m > 0 and m == m and m != float("inf"), f"GRAM_CLIP_MAXNORM must be a finite positive number, got {v!r}"
    return m


def clip_all(alg):
    """GRAM_CLIP_FIX=1: each group clipped on every minibatch; returns the pre-clip total norms (as clip_grad_norm_ returns)."""
    g = groups(alg); m = max_norm(alg)
    if not getattr(alg, "_clipfix_said", False):
        alg._clipfix_said = True
        print(f"[CLIPFIX] GRAM_CLIP_FIX=1: every minibatch, each group clipped separately to max norm {m:g} "
              f"(GRAM_CLIP_MAXNORM {os.environ.get('GRAM_CLIP_MAXNORM', '') or 'unset'}, config max_grad_norm {alg.max_grad_norm}); "
              + ", ".join(f"{n} {len(p)} tensors" for n, p in g), flush=True)
    return [torch.nn.utils.clip_grad_norm_(p, m) for _, p in g]


def _gnorm(params):
    gs = [p.grad.detach() for p in params if p.grad is not None]
    if not gs:
        return 0.0
    return float(torch.linalg.vector_norm(torch.stack([torch.linalg.vector_norm(x, 2.0) for x in gs]), 2.0))


class GradNormLog:
    def __init__(self):
        self.every = int(os.environ.get("GRAM_GRADNORM_EVERY", "100")); self.n = -1; self.on = False; self.rec = []

    def begin(self, alg):
        self.n += 1; self.on = self.n % self.every == 0; self.rec = []

    def record(self, alg):
        if self.on:
            self.rec.append([_gnorm(p) for _, p in groups_view(alg)])

    def end(self, alg):
        if not self.on or not self.rec:
            return
        names = [n for n, _ in groups_view(alg)]; m = alg.max_grad_norm; parts = []
        for j, n in enumerate(names):
            v = [r[j] for r in self.rec]
            parts.append(f"{n} mean {sum(v) / len(v):.4g} max {max(v):.4g} first {v[0]:.4g} share>{m:g} {sum(x > m for x in v) / len(v):.2f}")
        print(f"[GRADNORM] update {self.n} (counted from process start): {len(self.rec)} minibatches, pre-clip L2 norms: "
              + "; ".join(parts) + f"; clip_fix {os.environ.get('GRAM_CLIP_FIX', '0') == '1'}", flush=True)


def groups_view(alg):
    """Same composition as groups(), without caching (the logger must not create state used by the switch-off path)."""
    g = getattr(alg, "_clipfix_groups", None)
    return g if g is not None else _build_view(alg)


def _build_view(alg):
    ac = alg.actor_critic
    g = [("adapt", list(ac.actor.parameters()) + _std(ac, False) + list(ac.critic.parameters()))]
    if not ac.robust_as_zeros:
        g.append(("robust", list(ac.robust_actor.parameters()) + _std(ac, True) + list(ac.robust_critic.parameters())))
    g.append(("context", list(ac.context_encoder.parameters())))
    return g
