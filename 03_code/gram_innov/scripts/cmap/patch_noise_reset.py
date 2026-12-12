# 12-12 P1-10: insert the default-off GRAM_NOISE_RESET block into gram_on_policy_runner.py learn(), before the D1 block.
import sys, shutil
F = sys.argv[1]; s = open(F).read()
A = '        _fd = None   # 12-12 D1 / branch B'
assert s.count(A) == 1 and "GRAM_NOISE_RESET" not in s
B = '''        if os.environ.get("GRAM_NOISE_RESET", "0") == "1":   # 12-12 P1-10 (default off): one-time action-noise reset at fine-tune start
            from source.algs.gram.noise_reset import reset_noise
            _s0 = float(self.policy_cfg.get("init_noise_std", 1.0)); _fr = float(os.environ.get("GRAM_NOISE_RESET_FRAC", "1.0"))
            _b, _n, _st = reset_noise(self.alg.actor_critic, _s0, _fr, self.alg.optimizer, os.environ.get("GRAM_NOISE_RESET_ADAM", "keep") == "clear")
            print(f"[NOISE-RESET] GRAM_NOISE_RESET=1: std {[round(x, 4) for x in _b]} -> {[round(x, 4) for x in _n]} (init {_s0}, frac {_fr}); "
                  f"Adam state of the noise parameter {_st}", flush=True)
'''
shutil.copy(F, F + ".bak_20261212nr")
open(F, "w").write(s.replace(A, B + A))
print("patched", F)
