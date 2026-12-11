# -*- coding: utf-8 -*-
"""12-11 §7.47 E3 (PAVr = PAV + ReLimb's two stated items) patch, two default-off switches:
  GRAM_SIGMA_TIE=1 (needs GRAM_MIRROR_AVG=1, plain actor): "mirrored joint pairs share the standard deviation sigma" (ReLimb §IV).
     Implemented as a gradient hook on the 16-dim log_std: grad_i <- grad_i + grad_M(i) (M = the mirror-average action permutation
     ma_ap). With equal initial values every pair then gets identical gradients, identical Adam moments and identical clamps, so it
     follows exactly the trajectory of one shared parameter (whose gradient is the sum of its two uses). Only difference: the global
     grad-norm clip counts the pair's gradient twice (16 of ~0.6 M entries).
  GRAM_CRITIC_PRIV=1: critic observation group = the policy group as configured BEFORE base_lin_vel is removed from it, with
     corruption (noise) off -> critic gets true base linear velocity (3) and noise-free observations; actor unchanged (53).
     (ReLimb §IV only says "a privileged critic"; what it contains is 原文未给出. Our actor already reads the whole 30-dim context
     (mass, friction, joint bias, motor strength), so the remaining simulator quantities the actor lacks are these.)
Usage: patch_pavr.py <unitree_go2_custom_env.py> <gram_actor_critic.py>"""
import sys

EA = """            self.observations.policy.base_lin_vel = None
"""
EB = """            import os as _os_cp   # 12-11 S7.47 E3 GRAM_CRITIC_PRIV (default off): privileged critic group
            if _os_cp.environ.get("GRAM_CRITIC_PRIV", "0") == "1":
                import copy as _cp_cp
                self.observations.critic = _cp_cp.deepcopy(self.observations.policy)   # still has base_lin_vel here
                self.observations.critic.enable_corruption = False
                print("[CPRIV] GRAM_CRITIC_PRIV=1: critic obs group = policy terms incl. true base_lin_vel, noise off", flush=True)
""" + EA
AA = """        else:
            self.std = nn.Parameter(init_noise_std * torch.ones(num_actions))
"""
AB = AA + """        if os.environ.get("GRAM_SIGMA_TIE", "0") == "1":   # 12-11 S7.47 E3: ReLimb, mirrored joint pairs share sigma
            assert getattr(self, "mirror_avg", False) and not self.legshare and self.use_log_std, "GRAM_SIGMA_TIE needs GRAM_MIRROR_AVG=1, plain actor"
            _ap = self.ma_ap.clone()
            assert sorted(_ap.tolist()) == list(range(num_actions)) and all(int(_ap[int(_ap[i])]) == i and int(_ap[i]) != i for i in range(num_actions))
            self.log_std.register_hook(lambda g, _ap=_ap: g + g[_ap.to(g.device)])
            print(f"[STIE] GRAM_SIGMA_TIE=1: log_std pairs (i, M(i)) {[(i, int(_ap[i])) for i in range(num_actions) if i < int(_ap[i])]} "
                  f"get the summed gradient (= one shared parameter per pair)", flush=True)
"""


def apply(E, A):
    e = open(E, encoding="utf-8").read(); a = open(A, encoding="utf-8").read()
    assert e.count(EA) == 1 and a.count(AA) == 1 and "GRAM_CRITIC_PRIV" not in e and "GRAM_SIGMA_TIE" not in a, (e.count(EA), a.count(AA))
    open(E, "w", encoding="utf-8").write(e.replace(EA, EB))
    open(A, "w", encoding="utf-8").write(a.replace(AA, AB))


if __name__ == "__main__":
    apply(sys.argv[1], sys.argv[2]); print("patched", sys.argv[1], sys.argv[2])
