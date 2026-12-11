# -*- coding: utf-8 -*-
"""12-11 §7.47 E4 (PANo) patch: TOPPO's two components as in the OFFICIAL code (NAIVlab/TOPPO, experiments/metaworld_ppo):
  GRAM_PAN_OFFICIAL=1 (default off; use with GRAM_PAN=1 GRAM_PAN_LN=0):
  (a) per-task advantage normalisation inside EACH MINIBATCH (mtrl/algos/multitask_ppo.py, _update_with_batch: for each task with
      mask.sum() > 1: (A - mean) / (std + eps), torch default unbiased std; a task with one sample keeps its value). Our storage
      keeps its whole-batch normalisation (affine, so it does not change the per-task result of tasks with >= 2 samples) and does
      NOT apply the old whole-batch per-task step (stats are still computed for the [PAN] report).
  (b) critic hidden layers Linear(bias=False) -> nn.LayerNorm(h) (elementwise affine, PyTorch default) -> activation; output Linear
      with bias (mtrl/models/networks.py build_mlp). Applied to actor_critic.critic (the adaptive critic used by contextual_rl).
Files: actor_critic (training copy gram_wfam AND eval copy gram_w, so checkpoints load), rollout storage (minibatch indices),
gram_ppo (per-minibatch step), pan.py (helper pan_mb_normalize). Usage: patch_pano.py <actor_critic> [<storage> <gram_ppo> <pan.py>]"""
import sys

AC_A = """        self.critic = nn.Sequential(*critic_layers)
"""
AC_B = AC_A + """        if os.environ.get("GRAM_PAN_OFFICIAL", "0") == "1":   # 12-11 S7.47 E4: TOPPO networks.py build_mlp with use_layer_norm
            _cl = []; _pd = mlp_input_dim_c
            for _h in critic_hidden_dims:
                _cl += [nn.Linear(_pd, _h, bias=False), nn.LayerNorm(_h), activation]   # same activation module object as the original critic
                _pd = _h
            _cl.append(nn.Linear(_pd, 1))
            self.critic = nn.Sequential(*_cl)
            print(f"[PANO] GRAM_PAN_OFFICIAL=1: critic = TOPPO build_mlp(use_layer_norm): {self.critic}", flush=True)
"""
ST_A = """                batch_idx = indices[start:end]
"""
ST_B = ST_A + """                self._last_idx = batch_idx   # 12-11 S7.47 E4 (read by gram_ppo only with GRAM_PAN_OFFICIAL=1)
"""
ST2_A = """            self.advantages, self.pan_stats = pan_normalize(self.advantages, self.pan_task, self.robust_masks)
"""
ST2_B = """            import os as _os_pano
            _adv_pt, self.pan_stats = pan_normalize(self.advantages, self.pan_task, self.robust_masks)
            if _os_pano.environ.get("GRAM_PAN_OFFICIAL", "0") != "1":   # 12-11 S7.47 E4: official = per minibatch (gram_ppo), not here
                self.advantages = _adv_pt
"""
PP_A = """            _SYM = getattr(self, "sym", None)
            if _SYM is not None:   # 12-08 S1: append the left-right mirrored copy (rsl-rl-lib 5.5.1 Symmetry.augment_batch)
"""
PP_B = """            if os.environ.get("GRAM_PAN_OFFICIAL", "0") == "1":   # 12-11 S7.47 E4: TOPPO per-task normalisation inside the minibatch
                from source.algs.gram.pan import pan_mb_normalize
                advantages_batch = pan_mb_normalize(advantages_batch, self.storage.pan_task.flatten(0, 1)[self.storage._last_idx])
""" + PP_A
PAN_ADD = '''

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
'''


def apply_ac(P):
    s = open(P, encoding="utf-8").read()
    assert s.count(AC_A) == 1 and "GRAM_PAN_OFFICIAL" not in s, s.count(AC_A)
    open(P, "w", encoding="utf-8").write(s.replace(AC_A, AC_B))


def apply_rest(S, PP, PN):
    s = open(S, encoding="utf-8").read(); p = open(PP, encoding="utf-8").read(); n = open(PN, encoding="utf-8").read()
    assert s.count(ST_A) == 1 and s.count(ST2_A) == 1 and p.count(PP_A) == 1 and "pan_mb_normalize" not in n, (s.count(ST_A), s.count(ST2_A), p.count(PP_A))
    open(S, "w", encoding="utf-8").write(s.replace(ST_A, ST_B).replace(ST2_A, ST2_B))
    open(PP, "w", encoding="utf-8").write(p.replace(PP_A, PP_B))
    open(PN, "w", encoding="utf-8").write(n + PAN_ADD)


if __name__ == "__main__":
    apply_ac(sys.argv[1])
    if len(sys.argv) > 4:
        apply_rest(sys.argv[2], sys.argv[3], sys.argv[4])
    print("patched", *sys.argv[1:])
