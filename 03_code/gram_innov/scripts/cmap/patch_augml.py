# -*- coding: utf-8 -*-
"""12-11 §7.47 item 4 X1e patch (default off): augmentation + mirror loss together, as rsl-rl-lib 5.5.1 Symmetry with
use_data_augmentation=True and use_mirror_loss=True (extensions/symmetry.py:90-119: loss = MSE(mu(M o), M mu(o).detach()) on the
original slice of the augmented batch).
  GRAM_SYM_AUG_MLOSS=1 (needs GRAM_SYM_AUG=1 and GRAM_MIRROR_LOSS=<w>): lifts the runner assert that forbade both; in gram_ppo the
  mirror-loss block uses the ORIGINAL half (first B_ rows) of obs / context / history / masks when the augmentation is on
  (mu_batch is already the original half there). Without the switch the assert stays, so the code path is unchanged.
Usage: patch_augml.py <gram_on_policy_runner.py> <gram_ppo.py>"""
import sys

RA = """            assert os.environ.get("GRAM_SYM_AUG", "0") != "1" and not getattr(self.alg.actor_critic, "legshare", False)
"""
RB = """            assert (os.environ.get("GRAM_SYM_AUG", "0") != "1" or os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1") and not getattr(self.alg.actor_critic, "legshare", False)   # 12-11 S7.47 X1e
            if os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1":
                print("[SYM-MLOSS] GRAM_SYM_AUG_MLOSS=1: augmentation + mirror loss together (rsl-rl Symmetry both on); mirror loss on the original half", flush=True)
"""
RC = """        elif os.environ.get("GRAM_MIRROR_LOSS_NODETACH", "0") == "1":
            raise RuntimeError("GRAM_MIRROR_LOSS_NODETACH requires GRAM_MIRROR_LOSS")
"""
RD = RC + """        if os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1" and not (os.environ.get("GRAM_SYM_AUG", "0") == "1" and float(os.environ.get("GRAM_MIRROR_LOSS", "0")) > 0):
            raise RuntimeError("GRAM_SYM_AUG_MLOSS requires GRAM_SYM_AUG=1 and GRAM_MIRROR_LOSS > 0")   # 12-11 S7.47 X1e
"""
PA = """                self.actor_critic.act(_ML.obs(obs_batch, "a"), _ML.ctx(context_batch), obs_history_batch, robust_masks_batch)
                _mdt = (lambda x: x) if getattr(_ML, "nodetach", False) else (lambda x: x.detach())   # 12-10 S7.33 C2
                _mlv = (self.actor_critic.action_mean - _mdt(_ML.act(mu_batch))).pow(2).mean()
                for _g in getattr(self, "mloss_extra", []):   # 12-09 S7.28 v2 GRAM_MIRROR_LOSS_GROUP=4: S and MS terms
                    self.actor_critic.act(_g.obs(obs_batch, "a"), _g.ctx(context_batch), obs_history_batch, robust_masks_batch)
"""
PB = """                _ob, _cbm, _hbm, _mbm = obs_batch, context_batch, obs_history_batch, robust_masks_batch
                if _SYM is not None:   # 12-11 S7.47 X1e (only reachable with GRAM_SYM_AUG_MLOSS=1): original half of the augmented batch
                    _ob, _cbm, _hbm, _mbm = obs_batch[:B_], context_batch[:B_], obs_history_batch[:B_], robust_masks_batch[:B_]
                self.actor_critic.act(_ML.obs(_ob, "a"), _ML.ctx(_cbm), _hbm, _mbm)
                _mdt = (lambda x: x) if getattr(_ML, "nodetach", False) else (lambda x: x.detach())   # 12-10 S7.33 C2
                _mlv = (self.actor_critic.action_mean - _mdt(_ML.act(mu_batch))).pow(2).mean()
                for _g in getattr(self, "mloss_extra", []):   # 12-09 S7.28 v2 GRAM_MIRROR_LOSS_GROUP=4: S and MS terms
                    self.actor_critic.act(_g.obs(_ob, "a"), _g.ctx(_cbm), _hbm, _mbm)
"""


def apply(R, P):
    r = open(R, encoding="utf-8").read(); p = open(P, encoding="utf-8").read()
    assert r.count(RA) == 1 and r.count(RC) == 1 and p.count(PA) == 1 and "GRAM_SYM_AUG_MLOSS" not in r, (r.count(RA), r.count(RC), p.count(PA))
    open(R, "w", encoding="utf-8").write(r.replace(RA, RB).replace(RC, RD))
    open(P, "w", encoding="utf-8").write(p.replace(PA, PB))


if __name__ == "__main__":
    apply(sys.argv[1], sys.argv[2]); print("patched", sys.argv[1], sys.argv[2])
