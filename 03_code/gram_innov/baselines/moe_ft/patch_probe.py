"""12-10 S7.43 split diagnosis (coordinator): default-off probe MOEFT_PROBE_STEPS=<n> in MoeFtVecEnv.step.
Over the first n env steps of training (n = 100 -> 2 s) it records
  * per env, whether its FIRST episode end within the window was a base-contact termination (termination_manager term
    "base_contact"), and how many envs ended at all;
  * the leg joint-position targets the env actually commanded (action term "joint_pos" processed_actions = scale * a + default)
    against the robot's soft joint limits: share of target entries outside the limits, and per joint the min / max target
    next to the limits.
Printed once at step n as '[PROBE] ...'. Nothing else changes; off by default.
Usage: python patch_probe.py <moe_ft_env.py>   (backup .bak_1210probe, atomic replace)."""
import os
import shutil
import sys

p = sys.argv[1]
s = open(p).read()
old = "        self._last = self._build(obs, dones.bool())\n        self.nstep += 1\n"
new = ("        self._last = self._build(obs, dones.bool())\n"
       "        if self.nstep < int(os.environ.get(\"MOEFT_PROBE_STEPS\", \"0\")):   # 12-10 S7.43 split probe (default off)\n"
       "            try:\n"
       "                self._probe(dones.bool())\n"
       "            except Exception as ex_:\n"
       "                print(\"[PROBE] failed:\", repr(ex_), flush=True); os.environ[\"MOEFT_PROBE_STEPS\"] = \"0\"\n"
       "        self.nstep += 1\n")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
old2 = "    def _guard(self, obs, rew, dones, extras):\n"
new2 = '''    def _probe(self, dn):
        u = self.unwrapped; r = u.scene["robot"].data; n_ = int(os.environ["MOEFT_PROBE_STEPS"])
        if not hasattr(self, "_pb"):
            tj = u.action_manager.get_term("joint_pos"); ids = tj._joint_ids
            ids = list(range(r.joint_pos.shape[1])) if isinstance(ids, slice) else [int(x) for x in ids]
            lim = r.soft_joint_pos_limits[0, ids].clone()
            self._pb = dict(tj=tj, lim=lim, names=[u.scene["robot"].joint_names[i] for i in ids],
                            ended=torch.zeros(self.num_envs, dtype=torch.bool, device=self.device),
                            bc=torch.zeros(self.num_envs, dtype=torch.bool, device=self.device),
                            out=0.0, tot=0.0, mn=None, mx=None)
        pb = self._pb
        dn = dn.to(self.device); first = dn & ~pb["ended"]
        bc_ = u.termination_manager.get_term("base_contact").to(self.device)
        pb["bc"] |= first & bc_; pb["ended"] |= dn
        t_ = pb["tj"].processed_actions[:, :pb["lim"].shape[0]]
        lo, hi = pb["lim"][:, 0], pb["lim"][:, 1]
        pb["out"] += float(((t_ < lo) | (t_ > hi)).sum()); pb["tot"] += t_.numel()
        mn_, mx_ = t_.min(0).values, t_.max(0).values
        pb["mn"] = mn_ if pb["mn"] is None else torch.minimum(pb["mn"], mn_)
        pb["mx"] = mx_ if pb["mx"] is None else torch.maximum(pb["mx"], mx_)
        if self.nstep == n_ - 1:
            print(f"[PROBE] first {n_} env steps ({n_ * u.step_dt:.2f} s): envs whose first episode end was base contact "
                  f"{int(pb['bc'].sum())} / {self.num_envs} = {float(pb['bc'].float().mean()):.3f}; envs that ended at all "
                  f"{int(pb['ended'].sum())}; leg targets outside soft limits {pb['out'] / max(pb['tot'], 1):.3f} of entries", flush=True)
            for j_, nm_ in enumerate(pb["names"]):
                print(f"[PROBE] {nm_}: target min {float(pb['mn'][j_]):+.2f} max {float(pb['mx'][j_]):+.2f} | soft limits "
                      f"[{float(pb['lim'][j_, 0]):+.2f}, {float(pb['lim'][j_, 1]):+.2f}]", flush=True)

    def _guard(self, obs, rew, dones, extras):
'''
assert s.count(old2) == 1
s = s.replace(old2, new2)
shutil.copy2(p, p + ".bak_1210probe")
open(p + ".tmp", "w").write(s)
os.replace(p + ".tmp", p)
print("patched", p)
