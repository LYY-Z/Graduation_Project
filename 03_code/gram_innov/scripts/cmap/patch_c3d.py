"""12-10 S7.33 C3d (GSL as the official code SeanJia/GSL): two default-off switches in gram_ppo.py (backup .bak_1210c3d).
  GRAM_GSL_RAWADV=1   max_adv = max of the RAW advantages (returns - values, before rsl_rl's batch normalisation), as the
                      official MT-10 script (center_adv=False, fine_tune_mt10.py:103; max_adv = advs.max().detach()).
  GRAM_GSL_MAXSTD=<s> upper bound on sigma (official policy max_std=1.5; garage clamps log_std, gaussian_mlp_module.py:171-174),
                      applied like the existing GRAM_GSL_MINSTD floor: log_std clamped after every optimizer step (the whole
                      policy, PPO term included). On the first update the sigma before / after the clamp is printed.
Usage: python patch_c3d.py <gram_ppo.py>   (atomic replace; asserts every anchor occurs exactly once)"""
import os, shutil, sys

p = sys.argv[1]
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:90], s.count(old))
    s = s.replace(old, new)


rep('''        self.gradchk = os.environ.get("GRAM_GSL_GRADCHK", "0") == "1"; self.nupd = 0; self.chk_done = 0
''', '''        self.gradchk = os.environ.get("GRAM_GSL_GRADCHK", "0") == "1"; self.nupd = 0; self.chk_done = 0
        # 12-10 S7.33 C3d (official code): raw advantages for max_adv, sigma upper bound (both default off)
        self.rawadv = os.environ.get("GRAM_GSL_RAWADV", "0") == "1"
        self.maxstd = float(os.environ["GRAM_GSL_MAXSTD"]) if os.environ.get("GRAM_GSL_MAXSTD", "") else None
        print(f"[GSL] C3d switches: raw-advantage max_adv {self.rawadv}; sigma bounds min {minstd} max {self.maxstd}", flush=True)
''')
rep('''            _GS_.begin(self.storage.advantages)
''', '''            if _GS_.rawadv:   # 12-10 S7.33 C3d: un-normalised advantages (official center_adv=False)
                _raw_ = (self.storage.returns - self.storage.values).detach()
                if _GS_.nupd == 0:
                    print(f"[GSL] first update: max raw advantage {float(_raw_.max()):.4f} vs max normalised {float(self.storage.advantages.max()):.4f}", flush=True)
                _GS_.begin(_raw_)
            else:
                _GS_.begin(self.storage.advantages)
            if _GS_.maxstd is not None and _GS_.nupd == 1:
                with torch.no_grad():
                    _b_ = self.actor_critic.log_std.exp().tolist()
                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd) if _GS_.minstd is not None else -1e9, max=math.log(_GS_.maxstd))
                    print(f"[GSL] sigma before clamp {[round(x, 4) for x in _b_]} -> after {[round(x, 4) for x in self.actor_critic.log_std.exp().tolist()]}", flush=True)
''')
rep('''                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd))
''', '''                    self.actor_critic.log_std.data.clamp_(min=math.log(_GS_.minstd))
                if _GS_ is not None and _GS_.maxstd is not None:   # 12-10 S7.33 C3d: std ceiling (garage max_std)
                    self.actor_critic.log_std.data.clamp_(max=math.log(_GS_.maxstd))
''')
shutil.copy2(p, p + ".bak_1210c3d")
open(p + ".tmp_c3d", "w").write(s)
os.replace(p + ".tmp_c3d", p)
print("patched", p)
